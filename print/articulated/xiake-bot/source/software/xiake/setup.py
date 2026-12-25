"""第一次装好后的校准：确认转向、校零位、校陀螺仪、校手指。

校准时机器人要架起来，脚离地。只在卸力状态下能用。
"""

import time

import numpy as np

from . import servo
from .controller import Refused
from .model import FINGERS, HIGH, INDEX, JOINTS, LOW, NAMES, SERVOS, ZERO_POSE
from .real import DEGREE, mount_from

NUDGE = 6.0  # 试转多少度
GENTLE = 250  # 试转时的扭矩上限，满是 1000


def guarded(f):
    def inner(self, *args, **kwargs):
        with self.controller.lock:
            if self.controller.status.state != "limp":
                raise Refused("先卸力再校准")
            return f(self, *args, **kwargs)

    return inner


class Setup:
    def __init__(self, controller):
        self.controller, self.body = controller, controller.body
        self.cal = self.body.calibration
        self.still = self.moved = None

    def state(self):
        return dict(
            missing=self.cal.missing(),
            checked=self.cal.checked,
            joints=JOINTS,
            fingers=FINGERS,
            zero=sorted(self.cal.zero),
        )

    def command(self, name, **args):
        table = dict(
            nudge=self.nudge,
            confirm=self.confirm,
            zero=self.zero,
            gyro_still=self.gyro_still,
            gyro_forward=self.gyro_forward,
            finger=self.finger,
            finger_save=self.finger_save,
        )
        if name not in table:
            raise Refused(f"没有“{name}”这个校准步骤")
        try:
            return table[name](**args)
        except TypeError:
            raise Refused(f"“{name}”的参数不对") from None

    def _joint(self, joint):
        if joint not in INDEX:
            raise Refused(f"没有“{joint}”这个关节")
        return INDEX[joint]

    @guarded
    def nudge(self, joint):
        """轻轻往正方向转几度再回来。"""
        i = self._joint(joint)
        who, sign = SERVOS[i]["id"], self.body.sign[i]
        bus = self.body.bus
        start = servo.unword(bus.read(who, servo.POSITION, 2))
        # 往离限位远的一边试
        now = sign * (start - self.body.zero[i]) / DEGREE
        way = 1 if now < (LOW[i] + HIGH[i]) / 2 else -1
        bus.write(who, servo.TORQUE_LIMIT, servo.word(GENTLE))
        try:
            bus.write(who, servo.GOAL, servo.word(start))
            bus.write(who, servo.TORQUE, [1])
            for k in list(range(1, 16)) + [15] * 10 + list(range(15, -1, -1)):
                step = way * sign * NUDGE * k / 15 * DEGREE
                bus.write(who, servo.GOAL, servo.word(round(start + step)))
                time.sleep(0.04)
        finally:
            self.controller.release()
        self.moved = joint
        return dict(joint=joint, way=way, axis=SERVOS[i]["axis"])

    @guarded
    def confirm(self, joint, right):
        """right：刚才的转向和提示的一致。"""
        self._joint(joint)
        if joint != self.moved:
            raise Refused("先试转这个关节")
        self.moved = None
        if not right:
            self.cal.flip[joint] = not self.cal.flip.get(joint, False)
            self.cal.zero.pop(joint, None)
        if joint not in self.cal.checked:
            self.cal.checked.append(joint)
        self.cal.save()
        self.body.reload()
        return "记下了"

    @guarded
    def zero(self, joints=None):
        """把现在的姿势记成零位。"""
        names = joints or JOINTS
        unknown = [n for n in names if n not in self.cal.checked]
        if unknown:
            raise Refused(f"先确认转向，还有 {len(unknown)} 个关节没试")
        ids = [SERVOS[self._joint(n)]["id"] for n in names]
        total = np.zeros(len(ids))
        for _ in range(20):
            raw = self.body.bus.sync_read(ids, servo.POSITION, 2)
            total += [servo.unword(raw[i]) for i in ids]
            time.sleep(0.01)
        at = np.array([ZERO_POSE.get(n, 0.0) for n in names])
        sign = np.array([self.body.sign[INDEX[n]] for n in names])
        value = total / 20 - sign * at * DEGREE
        far = [
            n for n, v in zip(names, value, strict=True) if abs(v - servo.MIDDLE) > 230
        ]
        if far:
            raise Refused(
                "离中位超过 20 度，舵盘可能装错了齿："
                + "、".join(NAMES[n] for n in far)
            )
        self.cal.zero.update(zip(names, value.round(1).tolist(), strict=True))
        self.cal.save()
        self.body.reload()
        return "零位记下了"

    def _gyro(self):
        g, a = [], []
        for _ in range(100):
            x, y = self.body.gyro.read()
            g.append(x)
            a.append(y)
            time.sleep(0.005)
        if np.std(g, 0).max() > 2:
            raise Refused("晃动了，放稳再试")
        return np.mean(g, 0), np.mean(a, 0)

    @guarded
    def gyro_still(self):
        """机器人站直不动。"""
        drift, self.still = self._gyro()
        self.cal.drift = drift.round(3).tolist()
        self.cal.save()
        self.body.reload()
        return "站直的读数记下了，下一步把上身前倾 30 度左右"

    @guarded
    def gyro_forward(self):
        """整个机器人前倾 30 度左右。"""
        if self.still is None:
            raise Refused("先记站直的读数")
        _, lean = self._gyro()
        try:
            self.cal.mount = mount_from(self.still, lean).round(5).tolist()
        except ValueError as e:
            raise Refused(str(e)) from None
        self.cal.save()
        self.body.reload()
        self.controller.tilt.up = None
        return "陀螺仪校好了"

    def _finger(self, finger):
        if finger not in FINGERS or not self.body.hands:
            raise Refused(f"没有“{finger}”这只手指舵机")
        return FINGERS.index(finger)

    @guarded
    def finger(self, finger, micros):
        """直接给脉宽，找到伸直和握紧的位置。0 是不出力。"""
        i = self._finger(finger)
        if micros and not 500 <= micros <= 2500:
            raise Refused("脉宽要在 500 到 2500 之间")
        self.body.hands.pulse(i, micros)
        return "好了"

    @guarded
    def finger_save(self, finger, straight, closed):
        """手指伸直和握紧时的脉宽。"""
        i = self._finger(finger)
        if not all(500 <= v <= 2500 for v in (straight, closed)):
            raise Refused("脉宽要在 500 到 2500 之间")
        self.cal.fingers[finger] = [straight, closed]
        self.body.hands.limits = self.cal.fingers
        self.body.hands.pulse(i, 0)
        self.cal.save()
        return "记下了"
