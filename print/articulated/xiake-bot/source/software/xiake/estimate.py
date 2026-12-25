"""用陀螺仪和舵机角度推算倾角和重心。真机没有传感器能直接测重心。"""

import math

import numpy as np

from .model import Pose


class Tilt:
    """互补滤波：短时间信角速度，长时间信重力方向。结果是躯干坐标里的“上”。

    settle 是加速度计起作用的快慢（秒）。太小时，走路的晃动会被当成倾斜。
    """

    def __init__(self, settle=3.0):
        self.settle = settle
        self.up = None

    def update(self, gyro, accel, dt):
        """gyro 单位 度/秒，accel 单位 g，都已换到躯干坐标。"""
        size = float(np.linalg.norm(accel))
        if self.up is None:
            self.up = accel / size if size > 0.5 else np.array([0.0, 1.0, 0.0])
            return self.up
        up = self.up - np.cross(np.radians(gyro), self.up) * dt
        trust = max(0.0, 1 - abs(size - 1) / 0.25)  # 晃得厉害时不信加速度
        if size > 0.5:
            up = up + (accel / size - up) * min(1.0, dt / self.settle * trust)
        self.up = up / np.linalg.norm(up)
        return self.up

    def degrees(self):
        return math.degrees(math.acos(max(-1.0, min(1.0, float(self.up[1])))))


class Balance:
    """重心相对两只脚的水平位置。x 向左，z 向前。"""

    def __init__(self):
        self.pose = None

    def update(self, angles, up):
        self.pose = pose = Pose(angles)
        self.up = pose.torso @ up  # 换到骨盆坐标
        self.height = [float(-f @ self.up) for f in pose.feet]
        return self

    def _axes(self, forward):
        z = forward - self.up * (forward @ self.up)
        z = z / np.linalg.norm(z)
        return np.cross(self.up, z), z

    def from_foot(self, side):
        """重心相对某只脚，方向按脚尖。"""
        x, z = self._axes(self.pose.feet_turn[side][:, 2])
        d = self.pose.com - self.pose.feet[side]
        return np.array([d @ x, d @ z])

    def from_middle(self):
        """重心相对两脚中点，方向按骨盆；抬起的脚不算。"""
        low = max(self.height)
        w = np.array([max(0.05, 1 - (low - h) / 50) for h in self.height])
        middle = (self.pose.feet[0] * w[0] + self.pose.feet[1] * w[1]) / w.sum()
        x, z = self._axes(np.array([0.0, 0.0, 1.0]))
        d = self.pose.com - middle
        return np.array([d @ x, d @ z])


class Rate:
    """带滤波的变化率。"""

    def __init__(self, keep=0.4):
        self.keep = keep
        self.last = None
        self.value = np.zeros(2)

    def update(self, x, dt):
        if self.last is not None:
            self.value = self.keep * self.value + (1 - self.keep) * (x - self.last) / dt
        self.last = x
        return self.value
