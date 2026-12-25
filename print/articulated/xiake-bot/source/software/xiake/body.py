"""控制程序和身体之间的接口。真机和仿真各实现一份。"""

from dataclasses import dataclass, field

import numpy as np


class BodyError(Exception):
    """读写舵机或陀螺仪失败。"""


@dataclass
class Reading:
    angles: np.ndarray | None  # 27 只总线舵机，度；有舵机没应答时是 None
    gyro: np.ndarray  # 躯干坐标，度/秒
    accel: np.ndarray  # 躯干坐标，g，静止站直时是 (0, 1, 0)
    volts: float = 12.0  # 大舵机的电压
    temps: dict = field(default_factory=dict)  # 关节名 → 摄氏度
    fault: str = ""  # 哪里坏了，给人看


class Body:
    def read(self) -> Reading:
        raise NotImplementedError

    def write(self, angles, fingers):
        """发目标角度。angles 27 个，fingers 6 个，单位度。"""
        raise NotImplementedError

    def torque(self, on):
        """卸力（on=False）要确认每只舵机都收到了，没有就抛 BodyError。"""
        raise NotImplementedError

    def step(self):
        """仿真在这里往前走一个控制周期，真机什么都不用做。"""

    def close(self):
        pass
