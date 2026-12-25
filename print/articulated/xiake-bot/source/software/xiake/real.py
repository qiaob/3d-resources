"""真机的身体：串口舵机、I2C 陀螺仪和手指小板。"""

import json
import time
from pathlib import Path

import numpy as np

from . import servo
from .body import Body, BodyError, Reading
from .model import CENTRE, FINGER_CLOSED, FINGERS, JOINTS, SERVOS

DEGREE = servo.COUNTS / 360


class Gyro:
    """MPU-6050 / MPU-6500 六轴陀螺仪，量程 ±500 度/秒、±4 g。"""

    def __init__(self, bus, address=0x68):
        self.bus, self.address = bus, address
        self.setup()

    def setup(self):
        self._write(0x6B, 1)  # 退出休眠，用陀螺仪时钟
        self._write(0x1A, 2)  # 低通约 94 Hz
        self._write(0x1B, 1 << 3)
        self._write(0x1C, 1 << 3)

    def _write(self, register, value):
        try:
            self.bus.write_byte_data(self.address, register, value)
        except OSError as e:
            raise BodyError(f"找不到陀螺仪：{e}") from e

    def read(self):
        """返回芯片坐标的 (角速度 度/秒, 加速度 g)。"""
        try:
            raw = bytes(self.bus.read_i2c_block_data(self.address, 0x3B, 14))
        except OSError as e:
            raise BodyError(f"陀螺仪没有应答：{e}") from e
        if not any(raw):  # 掉过电的芯片会回到休眠，读数全是零
            self.setup()
            raise BodyError("陀螺仪重启过，正在恢复")
        v = np.frombuffer(raw, ">i2").astype(float)
        return v[4:7] / 65.5, v[0:3] / 8192


class Hands:
    """PCA9685 小板，6 路手指舵机。舵机 0–180 度对应 500–2500 微秒。"""

    def __init__(self, bus, address=0x40, channels=range(6), limits=None):
        self.bus, self.address = bus, address
        self.channels = list(channels)
        # 每只舵机：手指伸直、握紧时的脉宽（微秒），由校准得到
        self.limits = limits or {}
        self.last = [None] * 6
        try:
            bus.write_byte_data(address, 0x00, 0x10)  # 睡眠时才能改频率
            bus.write_byte_data(address, 0xFE, 121)  # 25 MHz / 4096 / 50 Hz - 1
            bus.write_byte_data(address, 0x00, 0x20)
        except OSError as e:
            raise BodyError(f"找不到手指小板：{e}") from e

    def pulse(self, finger, micros):
        """直接发脉宽，0 表示不出力。"""
        count = round(micros * 4096 / 20000)
        if count == self.last[finger]:
            return
        base = 0x06 + 4 * self.channels[finger]
        off = [0, 0, 0, 0x10] if not count else [0, 0, count & 0xFF, count >> 8]
        try:
            self.bus.write_i2c_block_data(self.address, base, off)
        except OSError as e:
            raise BodyError(f"手指小板没有应答：{e}") from e
        self.last[finger] = count

    def write(self, angles):
        for i, name in enumerate(FINGERS):
            if name in self.limits:
                straight, closed = self.limits[name]
                part = min(1.0, max(0.0, angles[i] / FINGER_CLOSED[i]))
                self.pulse(i, straight + (closed - straight) * part)

    def off(self):
        for i in range(6):
            self.pulse(i, 0)


class Calibration:
    """校准结果，存成一个 JSON 文件。"""

    def __init__(self, path):
        self.path = Path(path)
        data = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.zero = data.get("zero", {})  # 关节在零位时的读数
        self.flip = data.get("flip", {})  # 转向和图纸推算的相反
        self.checked = data.get("checked", [])  # 已经确认过方向的关节
        self.mount = data.get("mount")  # 芯片坐标 → 躯干坐标
        self.drift = data.get("drift", [0, 0, 0])  # 陀螺仪零漂
        self.fingers = data.get("fingers", {})

    def save(self):
        data = {k: v for k, v in vars(self).items() if k != "path"}
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=1))
        temp.replace(self.path)

    def missing(self):
        """还差哪些校准，返回给人看的列表。"""
        out = []
        left = [n for n in JOINTS if n not in self.checked]
        if left:
            out.append(f"{len(left)} 个关节还没确认转向")
        if [n for n in JOINTS if n not in self.zero]:
            out.append("还没校零位")
        if self.mount is None:
            out.append("还没校陀螺仪")
        return out

    def signs(self):
        return np.array(
            [x["dir"] * (-1 if self.flip.get(x["name"]) else 1) for x in SERVOS]
        )

    def zeros(self):
        return np.array([self.zero.get(n, servo.MIDDLE) for n in JOINTS], float)


def mount_from(still, forward):
    """由两次静止读数算安装方向：still 站直，forward 上身前倾 20 度以上。"""
    if min(np.linalg.norm(still), np.linalg.norm(forward)) < 0.5:
        raise ValueError("陀螺仪读数不对，查一下接线")
    up = np.asarray(still, float) / np.linalg.norm(still)
    lean = np.asarray(forward, float) / np.linalg.norm(forward)
    front = up * (lean @ up) - lean  # 前倾时重力读数往后偏
    front -= up * (front @ up)
    if np.linalg.norm(front) < 0.2:
        raise ValueError("前倾得不够，要 20 度以上")
    front /= np.linalg.norm(front)
    return np.array([np.cross(up, front), up, front])


class RealBody(Body):
    def __init__(self, bus, gyro, hands, calibration):
        self.bus, self.gyro, self.hands = bus, gyro, hands
        self.calibration = calibration
        self.ids = [x["id"] for x in SERVOS]
        self.turn, self.temps, self.volts = 0, {}, {}
        self.on = False
        self.reload()

    @classmethod
    def open(cls, config, calibration):
        from smbus2 import SMBus

        bus = servo.Bus.open(config["port"])
        i2c = SMBus(config["i2c"])
        hands = Hands(i2c, limits=calibration.fingers) if config["hands"] else None
        return cls(bus, Gyro(i2c), hands, calibration)

    def reload(self):
        c = self.calibration
        self.sign, self.zero = c.signs(), c.zeros()
        self.mount = np.eye(3) if c.mount is None else np.array(c.mount)
        self.drift = np.array(c.drift, float)

    def read(self):
        """陀螺仪读不到就抛 BodyError；舵机读不到时 angles 是 None，倾斜照样能查。"""
        gyro, accel = self.gyro.read()
        angles, fault = None, ""
        try:
            raw = self.bus.sync_read(self.ids, servo.POSITION, 2)
            counts = np.array([servo.unword(raw[i]) for i in self.ids], float)
            angles = self.sign * (counts - self.zero) / DEGREE
            # 编码器转过头会从 4095 跳回 0，按离限位中间最近的算
            angles = CENTRE + (angles - CENTRE + 180) % 360 - 180
        except BodyError as e:
            fault = str(e)
        # 电压和温度变化慢，每次只问一只，半秒多轮完一遍
        x = SERVOS[self.turn]
        self.turn = (self.turn + 1) % len(SERVOS)
        try:
            volts, temp = self.bus.read(x["id"], servo.VOLTAGE, 2)
            self.temps[x["name"]] = temp
            if x["servo"] == "ST3215":
                self.volts[x["name"]] = volts / 10
        except BodyError:
            pass  # 少一次不要紧
        return Reading(
            angles,
            self.mount @ (gyro - self.drift),
            self.mount @ accel,
            float(np.median([*self.volts.values()] or [0])),
            dict(self.temps),
            fault,
        )

    def write(self, angles, fingers):
        counts = np.round(self.zero + self.sign * np.asarray(angles) * DEGREE)
        counts = np.clip(counts, 0, servo.COUNTS - 1)
        goal = {i: servo.word(c) for i, c in zip(self.ids, counts, strict=True)}
        self.bus.sync_write(servo.GOAL, goal)
        if self.hands and self.on:
            self._fingers(self.hands.write, fingers)

    @staticmethod
    def _fingers(what, *args):
        """手指小板坏了不影响站立和卸力。"""
        try:
            what(*args)
        except BodyError:
            pass

    def torque(self, on):
        self.on = bool(on)
        if on:  # 试转时调低过扭矩上限
            self.bus.sync_write(
                servo.TORQUE_LIMIT, {i: servo.word(1000) for i in self.ids}
            )
        self.bus.sync_write(servo.TORQUE, {i: [int(on)] for i in self.ids})
        if on:
            return
        if self.hands:
            self._fingers(self.hands.off)
        # 群发的指令没有应答，读回来才知道收到没有
        still = self.bus.sync_read(self.ids, servo.TORQUE, 1)
        left = [i for i, v in still.items() if v[0]]
        if left:
            raise BodyError(f"还有舵机没卸力：{left}")

    def close(self):
        why = None
        try:
            for _ in range(10):
                try:
                    return self.torque(False)
                except BodyError as e:
                    why = e  # 先不打印：远程登录断开后打印会报错
                    time.sleep(0.05)
            print(f"卸力没有确认，请断开电源：{why}", flush=True)
        finally:
            self.bus.close()
