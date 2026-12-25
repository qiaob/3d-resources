"""动作和步态的播放。"""

import numpy as np

from .model import CLIPS, DATA, FINGERS, JOINTS, LEGS

DT = 0.02


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (10 - 15 * u + 6 * u * u)


class Clip:
    def __init__(self, name, data):
        names = data["names"].tolist()
        x = data[name].astype(float)
        self.name = name
        self.angles = x[:, [names.index(n) for n in JOINTS]]
        self.fingers = x[:, [names.index(n) for n in FINGERS]]
        self.weapon = CLIPS[name]["weapon"]
        self.loop = CLIPS[name]["loop"]

    def __len__(self):
        return len(self.angles)


def load_clips():
    with np.load(DATA / "clips.npz") as data:
        return {n: Clip(n, data) for n in CLIPS}


class Gait:
    """起步 2 步 + 每次 2 步的循环 + 收步 2 步。步长 40 毫米，每步 0.5 秒。"""

    def __init__(self):
        with np.load(DATA / "gait.npz") as data:
            for k in ("legs", "ref", "contact"):
                parts = {p: data[f"{p}_{k}"] for p in ("start", "cycle", "stop")}
                setattr(self, k, parts)
        self.first = self.legs["start"][0].astype(float)

    @staticmethod
    def loops(steps):
        """步数取偶数，最少 4 步。返回中间循环几次。"""
        return max(0, (round(steps) - 4 + 1) // 2)


class Walk:
    """一次走路。随时可以要求停下，会走完当前两步再收步。"""

    def __init__(self, gait, steps):
        self.gait, self.left = gait, gait.loops(steps)
        self.part, self.i = "start", 0

    def stop(self):
        self.left = 0

    def next(self):
        """返回 (12 个腿部角度, 重心相对两脚的目标, 两脚是否着地)，走完返回 None。"""
        while self.i >= len(self.gait.legs[self.part]):
            self.i = 0
            if self.part == "stop":
                return None
            self.part = "cycle" if self.left > 0 else "stop"
            self.left -= 1
        g, p, i = self.gait, self.part, self.i
        self.i += 1
        return (
            g.legs[p][i].astype(float),
            g.ref[p][i].astype(float).reshape(2, 2),
            g.contact[p][i] > 0.5,
        )


def set_legs(angles, legs):
    out = np.array(angles, float)
    out[LEGS] = legs
    return out
