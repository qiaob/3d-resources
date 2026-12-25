"""飞特 STS 系列总线舵机（ST3215、STS3032）。寄存器地址见官方内存表。"""

from .body import BodyError

PING, READ, WRITE, SYNC_READ, SYNC_WRITE = 1, 2, 3, 0x82, 0x83
ALL = 0xFE

ID, RETURN_DELAY = 5, 7
TORQUE, GOAL, TORQUE_LIMIT, LOCK = 40, 42, 48, 55
POSITION, VOLTAGE = 56, 62  # 63 是温度，和电压连着读
MIDDLE = 2048
COUNTS = 4096


def packet(servo, instruction, data=b""):
    body = bytes([servo, len(data) + 2, instruction]) + bytes(data)
    return b"\xff\xff" + body + bytes([~sum(body) & 0xFF])


def word(value):
    """带符号的 16 位数，最高位是符号。"""
    v = int(value)
    return ((-v) | 0x8000 if v < 0 else v).to_bytes(2, "little")


def unword(data):
    v = int.from_bytes(data, "little")
    return -(v & 0x7FFF) if v & 0x8000 else v


class Bus:
    """port 是打开好的串口（pyserial），要设好超时。"""

    def __init__(self, port):
        self.port, self.sent = port, b""

    @classmethod
    def open(cls, path, baud=1_000_000):
        import serial

        try:
            # 独占：误开第二个程序时在这里失败，不会让站着的机器人卸力
            port = serial.Serial(
                path, baud, timeout=0.004, write_timeout=0.02, exclusive=True
            )
        except (OSError, ValueError) as e:
            raise BodyError(f"打不开串口，是不是已经有程序在用：{e}") from e
        return cls(port)

    def _send(self, data):
        self.sent = data
        try:
            self.port.reset_input_buffer()
            self.port.write(data)
        except Exception as e:  # 拔掉线时可能抛 termios.error，不是 OSError
            raise BodyError(f"串口写不出去：{e}") from e

    def _packet(self):
        """收一个完整的包，前面的杂讯丢掉。"""
        head = self.port.read(4)
        while len(head) == 4 and head[:2] != b"\xff\xff":
            head = head[1:] + self.port.read(1)
        if len(head) < 4:
            return b""
        return head + self.port.read(head[3])

    def _receive(self, size):
        """收一个应答，返回 (编号, 错误位, 数据)。"""
        try:
            p = self._packet()
            if p and p == self.sent:  # 有的驱动板会把发出去的内容原样收回来
                p = self._packet()
        except Exception as e:
            raise BodyError(f"串口读不到：{e}") from e
        if not p:
            raise BodyError("舵机没有应答")
        if p[3] != size + 2 or len(p) != size + 6 or ~sum(p[2:-1]) & 0xFF != p[-1]:
            raise BodyError(f"{p[2]} 号舵机的应答校验不对")
        return p[2], p[4], p[5:-1]

    def ping(self, servo):
        self._send(packet(servo, PING))
        try:
            return self._receive(0)[0] == servo
        except BodyError:
            return False

    def read(self, servo, address, size):
        self._send(packet(servo, READ, bytes([address, size])))
        who, _, data = self._receive(size)
        if who != servo:
            raise BodyError(f"问 {servo} 号，答的是 {who} 号")
        return data

    def write(self, servo, address, data):
        self._send(packet(servo, WRITE, bytes([address]) + bytes(data)))
        if servo != ALL:
            self._receive(0)

    def sync_read(self, servos, address, size):
        """一条指令让多只舵机依次应答，返回 {编号: 数据}。缺一只就报错。"""
        servos = list(servos)
        self._send(packet(ALL, SYNC_READ, bytes([address, size, *servos])))
        out = {}
        for expected in servos:
            try:
                who, _, data = self._receive(size)
            except BodyError as e:
                raise BodyError(f"{expected} 号：{e}") from e
            out[who] = data
        missing = set(servos) - set(out)
        if missing:
            raise BodyError(f"缺少应答：{sorted(missing)}")
        return out

    def sync_write(self, address, values):
        """values：{编号: 数据}，数据一样长。没有应答。"""
        size = len(next(iter(values.values())))
        data = b"".join(bytes([i]) + bytes(v) for i, v in values.items())
        self._send(packet(ALL, SYNC_WRITE, bytes([address, size]) + data))

    def change_id(self, old, new):
        """改编号。总线上只能接这一只舵机。"""
        if not 1 <= new <= 253:
            raise ValueError("编号要在 1 到 253 之间")
        if new != old and self.ping(new):
            raise BodyError(f"总线上已经有 {new} 号了")
        self.write(old, LOCK, [0])
        self.write(old, RETURN_DELAY, [0])  # 出厂要等 500 微秒才答，太慢
        self.write(old, ID, [new])
        self.write(new, LOCK, [1])

    def close(self):
        self.port.close()
