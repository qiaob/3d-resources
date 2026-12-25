import json
import urllib.error
import urllib.request

import numpy as np
import pytest
from simtest import idle, run, start, walk

from xiake.body import Body, BodyError, Reading
from xiake.controller import UNSTABLE, Controller, Refused
from xiake.model import HIGH, JOINTS, LOW
from xiake.motion import DT
from xiake.server import serve
from xiake.talk.brain import Robot
from xiake.talk.llm import Call


class Puppet(Body):
    """完全听话、可以随意出故障的身体。"""

    def __init__(self):
        self.angles, self.on = np.zeros(len(JOINTS)), False
        self.volts, self.temps, self.accel = 12.0, {}, np.array([0.0, 1.0, 0.0])
        self.broken, self.sent = False, []

    def read(self):
        if self.broken:
            raise BodyError("断线")
        zero = np.zeros(3)
        return Reading(self.angles.copy(), zero, self.accel, self.volts, self.temps)

    def write(self, angles, fingers):
        self.sent.append(angles)
        if self.on:
            self.angles = np.array(angles)

    def torque(self, on):
        if self.broken:
            raise BodyError("断线")
        self.on = on


def ticks(c, seconds):
    for _ in range(round(seconds / DT)):
        c.tick()


@pytest.fixture
def ready():
    body = Puppet()
    c = Controller(body)
    ticks(c, 0.1)
    c.command("stand")
    ticks(c, 3.2)
    assert c.status.state == "stand"
    ticks(c, 0.5)
    return c, body


def test_stands_up_slowly_from_where_it_is():
    body = Puppet()
    body.angles = np.clip(np.full(len(JOINTS), 15.0), LOW, HIGH)
    c = Controller(body)
    ticks(c, 0.1)
    assert body.sent == [] and not body.on
    c.command("stand")
    assert np.allclose(body.sent[0], body.angles)
    ticks(c, 3.2)
    assert np.abs(np.diff(body.sent, axis=0)).max() < 3.5  # 约 175 度/秒


def test_never_exceeds_joint_limits_or_speed(ready):
    c, body = ready
    c.command("act", action="Wave")
    ticks(c, 20)
    sent = np.array(body.sent)
    # 站起来是从实际位置开始的，可能在限位外；只许往里走，进去就不再出来
    out = np.maximum(LOW - sent, sent - HIGH).clip(0)
    assert out[0].max() > 0 and (np.diff(out, axis=0) <= 1e-9).all()
    assert (out[100:] < 1e-9).all()
    assert np.abs(np.diff(sent, axis=0)).max() <= c.limits.speed * DT + 1e-9


@pytest.mark.parametrize(
    "name, args, why",
    [
        ("act", dict(action="Backflip"), "没有"),
        ("act", dict(action="SwordSlash1"), "要拿剑"),
        ("act", {}, "没有"),
        ("act", dict(action="Wave", speed=9), "参数"),
        ("walk", dict(steps="很多"), "数字"),
        ("walk", dict(steps=True), "数字"),
        ("walk", dict(steps=500), "1 到 40"),
        ("walk", dict(steps=float("nan")), "1 到 40"),
        ("hold_weapon", dict(weapon="gun"), "没有"),
        ("explode", {}, "没有"),
    ],
)
def test_bad_commands_are_refused(ready, name, args, why):
    with pytest.raises(Refused, match=why):
        ready[0].command(name, **args)
    assert ready[0].status.state == "stand" and not ready[0].job


def test_unstable_actions_need_permission(ready):
    c, _ = ready
    for name in UNSTABLE:
        assert name not in c.actions()
        c.status.weapon = c.clips[name].weapon
        with pytest.raises(Refused, match="摔倒"):
            c.command("act", action=name)


def test_only_one_action_at_a_time(ready):
    c, _ = ready
    c.command("act", action="Wave")
    with pytest.raises(Refused, match="还没做完"):
        c.command("walk", steps=4)
    ticks(c, 1)
    assert c.status.state == "act"
    with pytest.raises(Refused, match="还没做完"):
        c.command("act", action="BaoQuan")
    c.command("stop")
    ticks(c, 1.2)
    assert c.status.state == "stand" and not c.mix
    c.command("act", action="BaoQuan")


def test_stop_before_the_action_begins(ready):
    c, _ = ready
    c.command("walk", steps=10)
    ticks(c, 0.2)
    c.command("stop")
    ticks(c, 2)
    assert c.status.state == "stand" and c.job is None


def test_falling_releases_the_servos(ready):
    c, body = ready
    body.accel = np.array([0.0, 0.5, 0.866])
    ticks(c, 6)
    assert c.status.state == "limp" and not body.on
    with pytest.raises(Refused, match="扶正"):
        c.command("stand")


def test_overheating_first_refuses_then_releases(ready):
    c, body = ready
    body.temps = {"Lshin": 68.0}
    ticks(c, 0.1)
    with pytest.raises(Refused, match="左膝"):
        c.command("walk", steps=4)
    assert body.on
    body.temps = {"Lshin": 76.0}
    ticks(c, 0.1)
    assert not body.on


def test_a_voltage_dip_is_ignored_but_a_flat_battery_is_not(ready):
    c, body = ready
    body.volts = 9.0
    ticks(c, 1)
    body.volts = 11.0
    ticks(c, 0.1)
    assert body.on
    body.volts = 9.0
    ticks(c, 3.2)
    assert not body.on


def test_lost_servos_hold_still_then_recover(ready):
    c, body = ready
    c.command("act", action="Wave")
    ticks(c, 2)
    body.broken = True
    ticks(c, 0.1)
    assert c.status.state == "act"  # 偶尔丢几次不管
    ticks(c, 0.3)
    assert c.status.state == "hold" and body.on
    body.broken = False
    ticks(c, 1)
    assert c.status.state == "hold"  # 不会自己动起来
    c.command("stand")
    ticks(c, 3.2)
    assert c.status.state == "stand"


def test_release_is_retried_until_it_gets_through(ready):
    c, body = ready
    body.broken = True
    c.command("relax")
    ticks(c, 1)
    assert body.on and c.status.state == "limp"
    body.broken = False
    ticks(c, 0.02)
    assert not body.on


def test_recovery_starts_from_the_real_pose(ready):
    c, body = ready
    body.broken = True
    ticks(c, 0.4)
    body.broken, body.on = False, False  # 舵机断过电，手臂垂下来了
    body.angles = np.clip(np.full(len(JOINTS), 8.0), LOW, HIGH)
    ticks(c, 0.1)
    before = len(body.sent)
    c.command("stand")
    assert body.on and np.allclose(body.sent[before], body.angles)


def test_walks_in_simulation():
    ok, _, forward, *_ = walk(1, steps=6)
    assert ok and 15 < forward < 30


def test_stop_ends_a_walk_early_without_falling():
    c, body = start(2)
    assert run(c, body, 1)
    c.command("walk", steps=20)
    assert run(c, body, 3.5)
    c.command("stop")
    assert run(c, body, 5, idle(c)) and c.status.state == "stand"
    assert body.d.body("pelvis").xpos[2] < 0.3


@pytest.fixture
def web(ready):
    server = serve(ready[0], "127.0.0.1", 0, "口令")
    yield ready[0], f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


def fetch(url, data=None, **headers):
    r = urllib.request.Request(
        url, data, {k.replace("_", "-"): v for k, v in headers.items()}
    )
    try:
        with urllib.request.urlopen(r, timeout=5) as f:
            return f.status, f.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_talk_program_commands_the_robot(web):
    c, url = web
    robot = Robot(url)
    said, bad = robot.run(Call("1", "perform", {"action": "BaoQuan"}))
    assert "抱拳" in said and not bad
    said, bad = robot.run(Call("2", "walk", {"steps": 4}))
    assert "还没做完" in said and bad
    said, bad = robot.run(Call("3", "body_state", {}))
    assert "12.0" in said and not bad
    for args in ({"steps": 999}, {"steps": "4"}, {}, None):
        assert robot.run(Call("4", "walk", args))[1]
    assert robot.run(Call("5", "relax", {}))[1]  # 大模型不能让它卸力
    assert c.body.on


def test_body_offline_is_reported():
    assert (
        "控制程序可能没开" in Robot("http://127.0.0.1:9").run(Call("1", "stop", {}))[0]
    )


def test_web_rejects_strangers(web):
    c, url = web
    stop = json.dumps(dict(name="relax")).encode()
    assert fetch(url + "/command", stop, Origin="http://evil.example")[0] == 403
    assert fetch(url + "/state", Host="evil.example")[0] == 403
    assert fetch(url + "/state", Host="evil.example", X_Password="x")[0] == 403
    right = "%E5%8F%A3%E4%BB%A4"
    assert fetch(url + "/state", Host="robot.local", X_Password=right)[0] == 200
    assert c.body.on


def test_web_survives_garbage(web):
    _, url = web
    for data in (b"[1]", b"{", b"\xff", b'{"name": ["x"]}'):
        assert fetch(url + "/command", data)[0] in (400, 409)
    with urllib.request.urlopen(url) as page:
        assert page.headers["X-Frame-Options"] == "DENY"
    assert fetch(url + "/")[0] == 200 and fetch(url + "/nope")[0] == 404


def test_open_network_needs_a_password(ready):
    with pytest.raises(ValueError, match="密码"):
        serve(ready[0], "0.0.0.0", 0)
