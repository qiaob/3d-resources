"""从设计脚本导出机器人程序要用的数据：关节、重量、步态、动作和仿真模型。

在 source/ 目录、xiake-sim 镜像里运行，见 README 的“重新生成数据”。
"""

import glob
import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
import bot
import motion
import t_stress
from sim import comps, inert, xml

OUT = Path(__file__).resolve().parent.parent / "data"
STEP = 5  # 规划是 4 ms 一格，程序 20 ms 一格
LEG = motion.LEG
IDS = {}  # 关节 → 总线编号，和 ASSEMBLY.md 一致
for start, side in ((1, "L"), (7, "R")):
    IDS.update({side + n: start + i for i, n in enumerate(LEG)})
IDS["torso"] = 13
for start, side in ((14, "R"), (20, "L")):
    IDS.update({side + n: start + i for i, n in enumerate(motion.ARM)})
IDS.update(neck=26, head=27)


def servo_direction(joint):
    """舵盘朝向和关节转轴同向为 1，反向为 -1。"""
    for link, moves, kind, frame, mirrored in bot.ST.values():
        if moves == joint and kind != "FS0307":
            z = np.array(frame)[:, 2].copy()
            if mirrored:
                z[0] *= -1
            axis = np.eye(3)["xyz".index(bot.JD[joint][3])]
            value = float(z @ axis)
            if link == joint:  # 机身装在被带动的那一节上，转向相反
                value = -value
            assert abs(abs(value) - 1) < 1e-6, (joint, value)
            return int(round(value)), kind
    raise KeyError(joint)


def robot(parts):
    links = []
    for name, parent, _, axis, lo, hi in bot.JOINTS:
        mass, com, _ = inert(parts[name], motion.POS[name])
        item = dict(
            name=name,
            parent=parent,
            pos=np.round(motion.POS[name], 2).tolist(),
            axis=axis,
            limit=[lo, hi],
            mass=round(float(mass), 5),
            com=np.round(com * 1000, 2).tolist(),
        )
        if name in IDS:
            direction, kind = servo_direction(name)
            item.update(id=IDS[name], servo=kind, dir=direction)
        links.append(item)
    return dict(links=links)


def gait():
    """把 14 步的规划拆成起步、循环两步、收步三段，走多少步都能拼。"""
    ts, n = 0.5, 14
    t, cx, cz, foot, crouch, q = t_stress.gait(ts, 40, n, 12, 0.2, 24, 0.06, 0.95)
    legs = np.hstack([q["L"], q["R"]])
    ref = np.hstack(
        [np.c_[cx - motion.POS[s + "foot"][0], cz - foot[s][:, 2]] for s in "LR"]
    )
    contact = np.c_[foot["L"][:, 1] < 1, foot["R"][:, 1] < 1]
    a = round((1.2 + 2 * ts) / 0.004)
    c = round(2 * ts / 0.004)
    e = round((1.2 + 12 * ts) / 0.004)
    drift = np.abs(legs[a : a + c] - legs[e - c : e]).max()
    assert drift < 0.5, drift  # 中间的步子必须是周期的
    cut = dict(start=slice(0, a), cycle=slice(a, a + c), stop=slice(e, len(t)))
    out = {}
    for k, s in cut.items():
        out[k + "_legs"] = legs[s][::STEP]
        out[k + "_ref"] = ref[s][::STEP]
        out[k + "_contact"] = contact[s][::STEP]
    seam = [
        np.abs(legs[a - STEP] - legs[a + c - STEP]).max(),
        np.abs(legs[a] - legs[e]).max(),
    ]
    print("步态接缝最大差 %.2f°，周期误差 %.2f°" % (max(seam), drift))
    out["steps"] = np.array([2, 2, 2])  # 三段各走几步
    np.savez_compressed(OUT / "gait.npz", **{k: np.float32(v) for k, v in out.items()})


def clips(folder):
    out, meta = {}, {}
    names = [j[0] for j in bot.JOINTS if j[1]]
    for f in sorted(glob.glob(folder + "/*.pkl")):
        c = pickle.load(open(f, "rb"))
        if c["name"] == "Walk":
            continue  # 走路用步态控制，不照放动作
        assert c["names"] == names, f
        rt = np.asarray(c["rt"], float)
        t = np.arange(0, rt[-1] + 1e-6, 0.02)
        x = np.array([np.interp(t, rt, c["X"][:, i]) for i in range(len(names))]).T
        out[c["name"]] = np.float32(x)
        meta[c["name"]] = dict(weapon=c["wp"], loop=bool(c["loop"]))
    out["names"] = np.array(names)
    print("动作", {k: round(len(out[k]) * 0.02, 1) for k in meta})
    return out, meta


def steady(out, meta):
    """让动作站得稳：两脚固定在站立的位置，再转脚踝和胯，让重心一直在两脚中间。

    原动画里两只脚会在地上滑，重心也晃得大，照放会摔。踢腿要抬脚，不处理。
    """
    from xiake.controller import HOLD_POSE, LABELS, UNSTABLE
    from xiake.model import FINGERS, INDEX, JOINTS, LEGS
    from xiake.simulate import SimBody

    names = out["names"].tolist()
    order = [names.index(n) for n in JOINTS]
    fingers = [names.index(n) for n in FINGERS]
    pitch, roll = np.zeros(len(JOINTS)), np.zeros(len(JOINTS))
    for side in "LR":
        pitch[INDEX[side + "ankle"]] = 1
        roll[INDEX[side + "hipB"]] = 1
        roll[INDEX[side + "foot"]] = -1
    bodies = {w: SimBody(0, w) for w in HOLD_POSE}

    def centre(body, angles, hand):
        """重心相对两脚中点的位置（毫米），手里的兵器也算在内。"""
        body.place(angles, hand, 327)
        d = body.d
        middle = (d.body("Lfoot").xpos + d.body("Rfoot").xpos) / 2
        away = (d.subtree_com[body.pelvis] - middle) * 1000
        front = d.body("pelvis").xmat.reshape(3, 3)[:, 2] * [1, 0, 1]
        front /= np.linalg.norm(front)
        left = np.array([front[2], 0, -front[0]])
        return np.array([away @ left, away @ front])

    def solve(body, angles, hand, guess):
        turn = guess
        for _ in range(4):
            q = angles + pitch * turn[0] + roll * turn[1]
            now = centre(body, q, hand) - [0, 3]
            if np.abs(now).max() < 0.2:
                break
            slope = [
                centre(body, q + way, hand) - [0, 3] - now for way in (pitch, roll)
            ]
            turn = turn - np.linalg.solve(np.array(slope).T, now)
        assert np.abs(now).max() < 1, now
        return q, turn

    # 所有兵器共用空手时的脚位，换兵器时脚不用动
    stance = out[HOLD_POSE[None]][0].astype(float)[order][LEGS]
    rest = {}
    for weapon, name in HOLD_POSE.items():
        x = out[name][0].astype(float)
        q = x[order]
        q[LEGS] = stance
        rest[weapon], _ = solve(bodies[weapon], q, x[fingers], np.zeros(2))
    for name in sorted({*LABELS, *HOLD_POSE.values()} - UNSTABLE):
        weapon, x = meta[name]["weapon"], out[name].astype(float)
        x[:, [order[i] for i in LEGS]] = rest[weapon][LEGS]
        turn = np.zeros(2)
        for row in x:
            row[order], turn = solve(bodies[weapon], row[order], row[fingers], turn)
        out[name] = np.float32(x)


def model(parts, weapons, wp=None):
    """仿真用的模型：加上陀螺仪。"""
    x = xml(parts, weapons, fixed=False, wp=wp)
    site = '<site name="imu" pos="0 .055 -.04"/>'
    x, n = re.subn(r'(<body name="torso"[^>]*>)', r"\1" + site, x)
    assert n == 1
    sensors = '<sensor><accelerometer site="imu"/><gyro site="imu"/></sensor>'
    x = x.replace("</mujoco>", sensors + "</mujoco>")
    return re.sub(r"(?<=[\d]\.\d{6})\d+", "", x)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    parts, weapons = comps()
    data = robot(parts)
    gait()
    moves, data["clips"] = clips(sys.argv[1])
    text = json.dumps(data, ensure_ascii=False, indent=1)
    (OUT / "robot.json").write_text(text + "\n")
    for wp in (None, "sword", "dao", "spear", "staff"):
        (OUT / f"model-{wp or 'none'}.xml").write_text(model(parts, weapons, wp))
    # 上面的数据写好以后才能用机器人自己的程序
    sys.path.insert(0, str(OUT.parent))
    steady(moves, data["clips"])
    np.savez_compressed(OUT / "clips.npz", **moves)
    print("总重 %.2f kg" % sum(x["mass"] for x in data["links"]))
    print({x["name"]: x["dir"] for x in data["links"] if "dir" in x})
