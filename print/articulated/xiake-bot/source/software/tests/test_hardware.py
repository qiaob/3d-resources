import os
import pty

import numpy as np
import pytest
from fakes import FakeI2C, FakePort

from xiake import servo
from xiake.body import BodyError
from xiake.controller import Controller, Refused
from xiake.ids import assign
from xiake.model import FINGERS, INDEX, JOINTS, NAMES, SERVOS
from xiake.real import Calibration, Gyro, Hands, RealBody, mount_from
from xiake.setup import Setup


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)


@pytest.fixture
def robot(tmp_path):
    port, i2c = FakePort(range(1, 28)), FakeI2C(accel=(0, 1, 0))
    hands = Hands(i2c)
    body = RealBody(servo.Bus(port), Gyro(i2c), hands, Calibration(tmp_path / "c.json"))
    return body, port, i2c


def test_packet_matches_the_manual():
    # 官方协议手册里的例子：查询 1 号舵机
    assert servo.packet(1, servo.PING) == bytes.fromhex("ffff010201fb")
    data = bytes([0x2A, 0x00, 0x08, 0, 0, 0xE8, 0x03])
    assert servo.packet(1, servo.WRITE, data) == bytes.fromhex(
        "ffff0109032a00080000e803d5"
    )


@pytest.mark.parametrize("v", [0, 5, -5, 2048, -30000])
def test_signed_numbers_survive(v):
    assert servo.unword(servo.word(v)) == v


def test_missing_servo_is_an_error():
    port = FakePort([1, 2, 3])
    bus = servo.Bus(port)
    assert set(bus.sync_read([1, 2, 3], servo.POSITION, 2)) == {1, 2, 3}
    port.dead = {2}
    with pytest.raises(BodyError):
        bus.sync_read([1, 2, 3], servo.POSITION, 2)


def test_corrupt_answer_is_an_error():
    port = FakePort([1])
    port.garble = True
    with pytest.raises(BodyError, match="校验"):
        servo.Bus(port).read(1, servo.POSITION, 2)


def test_echo_and_noise_are_skipped():
    port = FakePort([1])
    port.echo = True
    bus = servo.Bus(port)
    assert servo.unword(bus.read(1, servo.POSITION, 2)) == 2048
    assert bus.ping(1) and not bus.ping(9)
    assert set(bus.sync_read([1], servo.POSITION, 2)) == {1}


def test_pulled_cable_is_a_body_error():
    port = FakePort([1])
    port.error = RuntimeError("termios")
    with pytest.raises(BodyError):
        servo.Bus(port).read(1, servo.POSITION, 2)


def test_assign_writes_and_locks_the_new_id():
    port = FakePort([1])
    new = SERVOS[INDEX["Rankle"]]["id"]
    assert assign(servo.Bus(port), "Rankle") == (1, new, servo.MIDDLE)
    table = port.servos[0].table
    assert table[5] == SERVOS[INDEX["Rankle"]]["id"]
    assert table[servo.LOCK] == 1 and table[servo.RETURN_DELAY] == 0


def test_shoulder_horns_go_on_ten_degrees_out():
    for joint in ("LarmA", "RarmA"):
        assert abs(assign(servo.Bus(FakePort([1])), joint)[2] - servo.MIDDLE) == 114


@pytest.mark.parametrize("numbers", [[], [1, 2]])
def test_assign_needs_exactly_one_servo(numbers):
    port = FakePort(numbers)
    with pytest.raises(BodyError, match="正好接一只"):
        assign(servo.Bus(port), "Rankle")
    assert [s.table[5] for s in port.servos] == numbers


def test_angles_round_trip(robot):
    body, port, _ = robot
    body.torque(True)
    goal = np.linspace(-20, 20, len(JOINTS))
    body.write(goal, np.zeros(6))
    assert np.allclose(body.read().angles, goal, atol=0.05)


def test_flip_and_zero_change_the_command(robot):
    body, port, _ = robot
    body.torque(True)
    i = INDEX["Lshin"]
    goal = np.zeros(len(JOINTS))
    goal[i] = 10
    body.write(goal, np.zeros(6))
    before = servo.unword(port.find(SERVOS[i]["id"]).table[42:44]) - 2048
    body.calibration.flip["Lshin"] = True
    body.calibration.zero["Lshin"] = 2100
    body.reload()
    body.write(goal, np.zeros(6))
    after = servo.unword(port.find(SERVOS[i]["id"]).table[42:44]) - 2100
    assert before == -after != 0


def test_voltage_and_temperature_rotate(robot):
    body, *_ = robot
    for _ in JOINTS:
        r = body.read()
    assert r.volts == 12.0 and len(r.temps) == len(JOINTS)


def test_gyro_failure_is_a_body_error(robot):
    body, _, i2c = robot
    i2c.broken = True
    with pytest.raises(BodyError):
        body.read()


def test_mount_from_two_poses():
    # 芯片任意装法：真实的 上、前、左 换到芯片坐标，再推回来
    turn, _ = np.linalg.qr(np.random.default_rng(3).normal(size=(3, 3)))
    turn *= np.sign(np.linalg.det(turn))
    a = np.radians(30)
    still = turn.T @ [0, 1, 0]  # 躯干坐标 → 芯片坐标
    lean = turn.T @ [0, np.cos(a), -np.sin(a)]  # 前倾时“上”偏向身后
    assert np.allclose(mount_from(still, lean), turn, atol=1e-6)
    with pytest.raises(ValueError):
        mount_from(still, still)


def test_fingers_are_silent_until_calibrated(robot):
    body, _, i2c = robot
    body.torque(True)
    body.write(np.zeros(len(JOINTS)), np.zeros(6))
    assert not [k for k in i2c.registers if k[0] == 0x40 and 6 <= k[1] < 70]
    for hand in (0, 3):  # 左右手角度相反
        Setup(Controller(body)).command(
            "finger_save", finger=FINGERS[hand], straight=1000, closed=2000
        )

    def micros(hand):
        low, high = (i2c.registers[0x40, 8 + 4 * hand + k] for k in (0, 1))
        return (low + high * 256) * 20000 / 4096

    for angle, want in ((0, 1000), (95, 2000), (47.5, 1500), (-20, 1000)):
        turn = np.array([angle, 0, 0, -angle, 0, 0], float)
        body.write(np.zeros(len(JOINTS)), turn)
        assert micros(0) == pytest.approx(want, abs=5)
        assert micros(3) == pytest.approx(want, abs=5)


def test_full_calibration_then_stand(robot):
    body, port, i2c = robot
    c = Controller(body)
    setup = Setup(c)
    c.missing = body.calibration.missing
    c.tick()
    with pytest.raises(Refused, match="还没校准"):
        c.command("stand")
    with pytest.raises(Refused, match="先确认转向"):
        setup.command("zero")
    for j in JOINTS:
        assert setup.command("nudge", joint=j)["joint"] == j
        setup.command("confirm", joint=j, right=True)
    setup.command("zero")
    # 校零位时手臂往外张着 10 度
    assert np.allclose(body.read().angles[INDEX["LarmA"]], 10, atol=0.1)
    assert np.allclose(body.read().angles[INDEX["Lshin"]], 0, atol=0.1)
    setup.command("gyro_still")
    a = np.radians(30)
    i2c.accel = (0, np.cos(a), -np.sin(a))
    setup.command("gyro_forward")
    i2c.accel = (0, 1, 0)
    assert body.calibration.missing() == []
    assert Calibration(body.calibration.path).missing() == []
    c.tick()
    c.command("stand")
    with pytest.raises(Refused, match="先卸力"):
        setup.command("zero")


def test_confirm_needs_the_same_joint(robot):
    setup = Setup(Controller(robot[0]))
    with pytest.raises(Refused):
        setup.command("confirm", joint="Lshin", right=True)
    setup.command("nudge", joint="Lshin")
    setup.command("confirm", joint="Lshin", right=False)
    assert robot[0].calibration.flip == {"Lshin": True}


def test_zero_rejects_a_misplaced_horn(robot):
    body, port, _ = robot
    port.find(SERVOS[3]["id"]).table[56:58] = servo.word(2048 + 400)
    body.calibration.checked = list(JOINTS)
    with pytest.raises(Refused, match=NAMES[JOINTS[3]]):
        Setup(Controller(body)).command("zero")
    assert body.calibration.zero == {}


def test_nudge_always_releases(robot, monkeypatch):
    body, port, _ = robot
    s = port.find(SERVOS[0]["id"])
    real, count = body.bus.write, []

    def flaky(who, address, data):
        if address == servo.GOAL:
            count.append(1)
            if len(count) == 5:
                raise BodyError("断了")
        real(who, address, data)

    monkeypatch.setattr(body.bus, "write", flaky)
    with pytest.raises(BodyError):
        Setup(Controller(body)).command("nudge", joint=JOINTS[0])
    assert s.table[servo.TORQUE] == 0
    body.torque(True)  # 正式出力时恢复扭矩上限
    assert servo.unword(s.table[48:50]) == 1000


def powered(port):
    return [s.table[5] for s in port.servos if s.table[servo.TORQUE]]


@pytest.fixture
def standing(robot):
    body, port, i2c = robot
    c = Controller(body)
    for _ in JOINTS:
        c.tick()
    c.command("stand")
    for _ in range(200):
        c.tick()
    assert c.status.state == "stand"
    return c, port, i2c


def test_lost_release_packet_is_noticed_and_resent(standing):
    c, port, _ = standing
    drop = [True] * 3
    port.lose = lambda who, kind, data: (
        kind == servo.SYNC_WRITE and data[0] == servo.TORQUE and drop and drop.pop()
    )
    c.command("relax")
    assert len(powered(port)) == 27 and c.held
    with pytest.raises(Refused, match="确认卸力"):
        c.command("stand")
    for _ in range(4):
        c.tick()
    assert powered(port) == [] and not c.held


def test_exit_keeps_trying_to_release(standing):
    c, port, _ = standing
    drop = [True] * 3
    port.lose = lambda who, kind, data: kind == servo.SYNC_WRITE and drop and drop.pop()
    c.body.close()
    assert powered(port) == []


def test_fall_is_caught_even_with_a_dead_servo(standing):
    c, port, i2c = standing
    port.dead = {5}
    for _ in range(20):
        c.tick()
    assert c.status.state == "hold" and len(powered(port)) == 27
    i2c.accel = (0, 0, 1)
    for _ in range(400):
        c.tick()
    assert c.status.state == "limp" and powered(port) == []


def test_restarted_gyro_is_set_up_again(standing):
    c, _, i2c = standing
    good, i2c.accel = i2c.accel, (0, 0, 0)
    i2c.registers[0x68, 0x6B] = 0x40  # 休眠
    for _ in range(12):
        c.tick()
    assert c.status.state == "hold" and i2c.registers[0x68, 0x6B] == 1
    i2c.accel = good
    c.tick()
    c.command("stand")


def test_calibration_refuses_a_silent_gyro(robot):
    body, _, i2c = robot
    i2c.accel = (0, 0, 0)
    setup = Setup(Controller(body))
    with pytest.raises(BodyError):
        setup.command("gyro_still")
    with pytest.raises(ValueError):
        mount_from([0, 0, 0], [0, 1, 0])
    assert body.calibration.mount is None


def test_stand_reads_the_pose_again(robot):
    body, port, _ = robot
    c = Controller(body)
    c.tick()
    i = INDEX["Lshin"]
    s = port.find(SERVOS[i]["id"])
    moved = 2048 + round(body.sign[i] * 60 * 4096 / 360)
    s.table[56:58] = servo.word(moved)  # 上一拍以后被人掰弯了
    c.command("stand")
    assert abs(servo.unword(s.table[42:44]) - moved) <= 1


def test_encoder_wrap_is_not_a_jump(robot):
    body, port, _ = robot
    i = INDEX["Rshoulder"]
    s = port.find(SERVOS[i]["id"])
    for angle in (-170, -179, -181, -185, 60):
        s.table[56:58] = servo.word(
            round(2048 + body.sign[i] * angle * 4096 / 360) % 4096
        )
        assert body.read().angles[i] == pytest.approx(angle, abs=0.1)


def test_broken_finger_board_does_not_matter(standing):
    c, port, i2c = standing
    write = i2c.write_byte_data

    def broken(address, *args):
        if address == 0x40:
            raise OSError("没有应答")
        write(address, *args)

    i2c.write_byte_data = broken
    c.body.hands.limits = {FINGERS[0]: [1000, 2000]}
    c.command("act", action="Hands")
    for _ in range(100):
        c.tick()
    assert c.status.state == "act"
    c.command("relax")
    assert powered(port) == [] and not c.held


def test_lost_commands_do_not_add_up_to_a_jump(standing):
    c, port, _ = standing
    c.command("act", action="Wave")
    sent = []
    real = c.body.bus.sync_write

    def flaky(address, values):
        if address == servo.GOAL:
            if len(sent) % 5 == 4:
                sent.append(None)
                raise BodyError("没发出去")
            sent.append([servo.unword(v) for v in values.values()])
        real(address, values)

    c.body.bus.sync_write = flaky
    for _ in range(150):
        c.tick()
    got = np.array([x for x in sent if x])
    assert np.abs(np.diff(got, axis=0)).max() * 360 / 4096 <= 6.2


def test_writes_that_never_get_through_end_in_hold(standing):
    c, _, _ = standing

    def fail(*_):
        raise BodyError("没发出去")

    c.body.bus.sync_write = fail
    for _ in range(12):
        c.tick()
    assert c.status.state == "hold"


def test_one_wrong_voltage_does_not_hide_a_flat_battery(standing):
    c, port, _ = standing
    for s in port.servos:
        s.table[servo.VOLTAGE] = 93
    port.find(2).table[servo.VOLTAGE] = 97
    for _ in range(250):
        c.tick()
    assert c.status.state == "limp" and powered(port) == []


def test_second_copy_cannot_touch_the_servos():
    """误开第二个程序时，不能让站着的机器人卸力。"""
    ours, theirs = pty.openpty()
    try:
        first = servo.Bus.open(os.ttyname(theirs))
        with pytest.raises(BodyError):
            servo.Bus.open(os.ttyname(theirs))
        assert first.port.is_open
        first.close()
        servo.Bus.open(os.ttyname(theirs)).close()
    finally:
        os.close(ours)
        os.close(theirs)
