"""在仿真里反复试：
python tools/simtest.py walk 0,1,2 [zero=1 tilt=1 delay=20 push=3 mass=1.3]
或 python tools/simtest.py act 0,1,2 [动作名…]"""

import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from xiake.controller import LABELS, Controller
from xiake.model import LEGS
from xiake.motion import DT
from xiake.simulate import SimBody


def start(seed, weapon=None, **trouble):
    """从站姿开始，跳过站起的过程。"""
    body = SimBody(seed, weapon, **trouble)
    c = Controller(body, allow_unstable=True)
    c.status.weapon = weapon
    body.place(*c.rest(), 327)
    c.assume_standing()
    return c, body


def run(c, body, most, until=None, each=None):
    for i in range(round(most / DT)):
        c.tick()
        body.step()
        if each:
            each(i)
        if body.fallen or c.status.state == "limp":
            return False
        if until and until():
            return True
    return True


def idle(c):
    return lambda: c.status.state == "stand" and not c.mix and not c.job


def walk(seed, steps=14, push=0, film=None, **trouble):
    """film(c, body) 返回一个函数，每一步调用一次，用来录像。"""
    c, body = start(seed, **trouble)
    shoot = film(c, body) if film else lambda _: None
    ok = run(c, body, 1.0, each=shoot)
    angle = body.rng.uniform(0, 2 * np.pi)
    when = body.time + 3 + body.rng.uniform(0, 3)

    def each(i):
        shoot(i)
        on = push and when < body.time < when + 0.1
        body.push = push * np.array([np.sin(angle), 0, np.cos(angle)]) * bool(on)

    c.command("walk", steps=steps)
    errors = []

    def watch(i):
        each(i)
        if c.track:
            ref, contact = c.track
            com = body.d.subtree_com[body.pelvis] * 1000
            feet = [body.d.body(q + "foot").xpos * 1000 for q in "LR"]
            e = [(com - feet[k])[[0, 2]] - ref[k] for k in (0, 1) if contact[k]]
            errors.append(np.mean(e, 0))

    ok = ok and run(c, body, 30, idle(c), watch) and run(c, body, 1.5, each=shoot)
    rms = np.sqrt((np.clip(errors, -60, 60) ** 2).mean(0))
    x = body.d.body("pelvis").xpos
    load = np.sqrt((np.array(body.load)[:, LEGS] ** 2).mean(0)).max()
    return ok, body.time, x[2] * 100, x[0] * 100, load, *rms


def act(name, seed, **trouble):
    from xiake.model import CLIPS

    c, body = start(seed, CLIPS[name]["weapon"], **trouble)
    ok = run(c, body, 1.0)
    c.command("act", action=name)
    return ok and run(c, body, 30, idle(c)) and run(c, body, 1.5), body.time


def swap(weapon, seed, **trouble):
    """空手站着换上兵器，再换回来。"""
    c, body = start(seed, **trouble)
    ok = run(c, body, 1.0)
    for w in (weapon, None):
        c.command("hold_weapon", weapon=w)
        ok = ok and run(c, body, 30, idle(c)) and run(c, body, 1.5)
    return ok, body.time


if __name__ == "__main__":
    kind, seeds = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
    opts = {k: float(v) for k, v in (x.split("=") for x in sys.argv[3:] if "=" in x)}
    began = time.time()
    if kind == "walk":
        r = [walk(s, **opts) for s in seeds]
        good = [x for x in r if x[0]] or r
        print(
            "走路 %s 没摔 %d/%d" % (opts or "", sum(x[0] for x in r), len(r)),
            "摔倒时刻",
            [round(x[1], 1) for x in r if not x[0]],
            "前进 %.0f 厘米 偏 %.0f 厘米 腿部扭矩 %.0f%% "
            "重心误差 左右 %.1f 前后 %.1f 毫米"
            % tuple(np.mean([np.abs(x[2:]) for x in good], 0) * [1, 1, 100, 1, 1]),
            "%.0f 秒" % (time.time() - began),
        )
    else:
        for n in [x for x in sys.argv[3:] if "=" not in x] or LABELS:
            r = [act(n, s, **opts) for s in seeds]
            fell = [round(x[1], 1) for x in r if not x[0]]
            print(
                LABELS[n],
                n,
                "站住 %d/%d" % (len(r) - len(fell), len(r)),
                fell,
                flush=True,
            )
