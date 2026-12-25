"""装配前给舵机编号：每次只接一只，python -m xiake.ids 关节名。

写好编号后舵机转到装配姿势的角度，这时把舵盘按装配图装上。
"""

import argparse
import sys
import time

from . import servo
from .body import BodyError
from .model import INDEX, NAMES, SERVOS, ZERO_POSE


def assign(bus, joint):
    """返回 (原来的编号, 新编号, 转到的位置)。"""
    found = [i for i in range(1, 60) if bus.ping(i)]
    if len(found) != 1:
        raise BodyError(f"总线上要正好接一只舵机，现在有 {len(found)} 只：{found}")
    new, turn = SERVOS[INDEX[joint]]["id"], SERVOS[INDEX[joint]]["dir"]
    away = turn * ZERO_POSE.get(joint, 0.0) * servo.COUNTS / 360
    goal = round(servo.MIDDLE + away)
    bus.change_id(found[0], new)
    bus.write(new, servo.GOAL, servo.word(goal))
    bus.write(new, servo.TORQUE, [1])
    time.sleep(1.5)
    at = servo.unword(bus.read(new, servo.POSITION, 2))
    if abs(at - goal) > 20:
        raise BodyError(f"编号写好了，但没转到 {goal}，读到 {at}")
    return found[0], new, goal


def main():
    p = argparse.ArgumentParser(prog="xiake.ids", description="给舵机编号")
    p.add_argument("joint", nargs="?", help="关节名；不写就列出全部")
    p.add_argument("--port", default="/dev/serial0")
    a = p.parse_args()
    if a.joint not in INDEX:
        for s in SERVOS:
            print(f"{s['id']:3d}  {s['name']:8s} {s['servo']}  {NAMES[s['name']]}")
        return 0 if a.joint is None else 1
    try:
        bus = servo.Bus.open(a.port)
        try:
            old, new, at = assign(bus, a.joint)
        finally:
            bus.close()
    except (BodyError, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    print(f"{NAMES[a.joint]}：编号 {old} → {new}，已转到 {at}，可以装舵盘了")
    return 0


if __name__ == "__main__":
    sys.exit(main())
