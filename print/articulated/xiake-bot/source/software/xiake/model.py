"""机器人本体数据和运动学。单位：毫米、度、千克；Y 朝上，正面朝 +Z。"""

import json
import math
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data"
_info = json.loads((DATA / "robot.json").read_text())
LINKS = _info["links"]
CLIPS = _info["clips"]
_by_name = {x["name"]: x for x in LINKS}

# 27 只总线舵机，按编号排列；数组里的下标 = 编号 - 1
SERVOS = sorted((x for x in LINKS if "id" in x), key=lambda x: x["id"])
JOINTS = [x["name"] for x in SERVOS]
INDEX = {n: i for i, n in enumerate(JOINTS)}
LOW = np.array([x["limit"][0] for x in SERVOS], float)
HIGH = np.array([x["limit"][1] for x in SERVOS], float)
CENTRE = (LOW + HIGH) / 2
# 舵机一圈只有 4096 格，中位在关节 0 度，转过 180 度读数会跳。肩膀的图纸限位是 -190 度
LOW, HIGH = np.maximum(LOW, -175), np.minimum(HIGH, 175)

# 6 只手指舵机。第二节手指由连杆带动，不单独控制
FINGERS = ["RfA1", "RfB1", "Rth1", "LfA1", "LfB1", "Lth1"]
FINGER_LOW = np.array([_by_name[n]["limit"][0] for n in FINGERS], float)
FINGER_HIGH = np.array([_by_name[n]["limit"][1] for n in FINGERS], float)

# 给人看的名字，和 ASSEMBLY.md 的编号表一致
NAMES = dict(torso="腰", neck="转头", head="点头")
for _side, _word in (("L", "左"), ("R", "右")):
    for _name, _part in dict(
        hipA="胯转",
        hipB="胯横滚",
        thigh="胯俯仰",
        shin="膝",
        ankle="踝俯仰",
        foot="踝横滚",
        shoulder="肩俯仰",
        armA="肩横滚",
        armB="上臂转",
        forearm="肘",
        wrist="腕转",
        hand="腕俯仰",
        fA1="食中指",
        fB1="无名小指",
        th1="拇指",
    ).items():
        NAMES[_side + _name] = _word + _part

# 握紧时的角度，伸直是 0。左右手方向相反
FINGER_CLOSED = np.where(-FINGER_LOW > FINGER_HIGH, FINGER_LOW, FINGER_HIGH)

LEG = ["hipA", "hipB", "thigh", "shin", "ankle", "foot"]
LEGS = np.array([INDEX[s + n] for s in "LR" for n in LEG])
# 装舵盘和校零位时，手臂往外张 10 度（完全垂下会碰到胯），其余关节都在 0 度
ZERO_POSE = {"LarmA": 10.0, "RarmA": -10.0}
MASS = sum(x["mass"] for x in LINKS)


def _chain():
    """整理成适合快速计算的表：手指按伸直并进手掌，只留 27 个关节和骨盆。"""
    bodies, where = [], {}
    for x in LINKS:
        origin, com = np.array(x["pos"], float), np.array(x["com"], float)
        if x["parent"] and "id" not in x:
            b = where[x["name"]] = where[x["parent"]]
            b["parts"].append((x["mass"], origin - b["origin"] + com))
            continue
        b = dict(
            name=x["name"],
            origin=origin,
            parent=x["parent"],
            axis="xyz".find(x["axis"] or "-"),
            parts=[(x["mass"], com)],
        )
        where[x["name"]] = b
        bodies.append(b)
    order = {b["name"]: i for i, b in enumerate(bodies)}
    rows = []
    for b in bodies[1:]:
        mass = sum(m for m, _ in b["parts"])
        com = sum(m * c for m, c in b["parts"]) / mass
        offset = b["origin"] - where[b["parent"]]["origin"]
        rows.append(
            (
                order[b["parent"]],
                offset.tolist(),
                b["axis"],
                INDEX[b["name"]],
                mass / MASS,
                com.tolist(),
            )
        )
    m, c = bodies[0]["parts"][0]
    return rows, order, (c * m / MASS).tolist()


_ROWS, _ORDER, _PELVIS = _chain()
_TORSO, _FEET = _ORDER["torso"], (_ORDER["Lfoot"], _ORDER["Rfoot"])
_START = ((1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0))


class Pose:
    """给定关节角，算出骨盆坐标系里的重心、躯干朝向和两脚位置。

    每个关节只绕一根坐标轴转，所以直接用浮点数算，比 numpy 的小矩阵快得多，
    树莓派上每 20 毫秒要算一次。
    """

    def __init__(self, angles):
        out = [_START]
        cx, cy, cz = _PELVIS
        for parent, (ox, oy, oz), axis, joint, share, (mx, my, mz) in _ROWS:
            (a, b, c, d, e, f, g, h, i), (x, y, z) = out[parent]
            x += a * ox + b * oy + c * oz
            y += d * ox + e * oy + f * oz
            z += g * ox + h * oy + i * oz
            t = math.radians(angles[joint])
            k, s = math.cos(t), math.sin(t)
            if axis == 0:
                b, c = b * k + c * s, c * k - b * s
                e, f = e * k + f * s, f * k - e * s
                h, i = h * k + i * s, i * k - h * s
            elif axis == 1:
                a, c = a * k - c * s, c * k + a * s
                d, f = d * k - f * s, f * k + d * s
                g, i = g * k - i * s, i * k + g * s
            else:
                a, b = a * k + b * s, b * k - a * s
                d, e = d * k + e * s, e * k - d * s
                g, h = g * k + h * s, h * k - g * s
            out.append(((a, b, c, d, e, f, g, h, i), (x, y, z)))
            cx += share * (x + a * mx + b * my + c * mz)
            cy += share * (y + d * mx + e * my + f * mz)
            cz += share * (z + g * mx + h * my + i * mz)
        self.com = np.array([cx, cy, cz])
        self.torso = np.array(out[_TORSO][0]).reshape(3, 3)
        self.feet = [np.array(out[i][1]) for i in _FEET]
        self.feet_turn = [np.array(out[i][0]).reshape(3, 3) for i in _FEET]
