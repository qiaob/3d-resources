"""控制器：每 20 毫秒读一次传感器，算平衡，发一次指令。

状态：limp 卸力 → rise 站起 → stand 站立 →
walk 走路 / act 做动作；出故障时 hold 保持不动。
"""

import threading
import time
from dataclasses import dataclass, field

import numpy as np

from .body import BodyError
from .estimate import Balance, Rate, Tilt
from .model import (
    FINGER_HIGH,
    FINGER_LOW,
    FINGERS,
    HIGH,
    INDEX,
    JOINTS,
    LOW,
    NAMES,
)
from .motion import DT, Gait, Walk, load_clips, set_legs, smooth

# 仿真里站不住的动作，默认不许做
UNSTABLE = {"Kick"}
HOLD_POSE = {None: "Idle", "sword": "SwordIdle", "dao": "SwordBlock"}
HOLD_POSE.update(spear="SpearIdle", staff="StaffIdle")
WEAPONS = tuple(k for k in HOLD_POSE if k)
LABELS = dict(
    Wave="挥手",
    BaoQuan="抱拳行礼",
    Hands="活动手指",
    Punch="出拳",
    Dance="跳舞",
    Kick="踢腿",
    SwordSlash1="劈剑",
    SwordSlash2="反手斩",
    SwordStab="刺剑",
    AxeSwing="抡刀",
    SpearThrust="刺枪",
    SpearSweep="扫枪",
    StaffStrike="劈棍",
    StaffPass="倒手舞棍",
)
ANKLES = [INDEX["Lankle"], INDEX["Rankle"]]
FEET = [INDEX["Lfoot"], INDEX["Rfoot"]]
HIPS = [INDEX["LhipB"], INDEX["RhipB"]]


class Refused(Exception):
    """指令不能执行，内容是给人看的原因。"""


@dataclass
class Limits:
    speed: float = 300.0  # 单个关节最快，度/秒
    tilt: float = 35.0  # 倾斜超过多少度就卸力
    hot: float = 65.0  # 超过就不再做动作
    burning: float = 75.0  # 超过就卸力
    low_volts: float = 10.2  # 低于就不再做动作（每节 3.4 V）
    dead_volts: float = 9.6  # 连续 3 秒低于就卸力
    lost: int = 10  # 连续多少次读不到算断线


@dataclass
class Status:
    state: str = "limp"
    action: str = ""
    message: str = ""
    weapon: str | None = None
    volts: float = 0.0
    hottest: tuple = ("", 0.0)
    tilt: float = 0.0
    late: int = 0  # 有多少次没赶上 20 毫秒
    angles: list = field(default_factory=list)


class Controller:
    def __init__(self, body, limits=None, allow_unstable=False):
        self.body, self.limits = body, limits or Limits()
        self.allow_unstable = allow_unstable
        self.clips, self.gait = load_clips(), Gait()
        self.tilt, self.balance = Tilt(), Balance()
        self.rate, self.foot_rate = Rate(), [Rate(), Rate()]
        self.lock = threading.RLock()
        self.status = Status()
        self.goal = self.fingers = self.track = None  # 上一次发出的目标
        self.base = None  # 这一刻的姿势，不含平衡修正
        self.walk = self.clip = self.job = None
        # 连续多少次：读不到舵机、读不到陀螺仪、指令没发出去、电压过低
        self.lost = self.blind = self.unsent = self.dead = 0
        self.gap = DT  # 离上一次读到舵机多久
        self.reading = None
        self.running = self.held = False
        self.missing = lambda: []  # 真机还差哪些校准
        self.blend(None, 0)

    # ---- 指令，可以从别的线程调用 ----

    def actions(self):
        """现在能做的动作：{名字: 中文}。手里的兵器不对、会摔的都不列。"""
        w = self.status.weapon
        return {
            n: t
            for n, t in LABELS.items()
            if self.clips[n].weapon == w and (self.allow_unstable or n not in UNSTABLE)
        }

    def command(self, name, **args):
        """执行一条指令，返回一句中文说明。不能执行时抛 Refused。"""
        with self.lock:
            table = dict(
                stand=self._stand,
                walk=self._walk,
                act=self._act,
                stop=self._stop,
                relax=self._relax,
                hold_weapon=self._hold_weapon,
            )
            if name not in table:
                raise Refused(f"没有“{name}”这个指令")
            try:
                return table[name](**args)
            except TypeError:
                raise Refused(f"“{name}”的参数不对：{args}") from None

    def _stand(self):
        s = self.status
        if s.state in ("limp", "hold"):
            if self.missing():
                raise Refused("还没校准：" + "，".join(self.missing()))
            if self.held:
                raise Refused("还有舵机没有确认卸力，不能站起")
            # 现读一次，不用旧数据：这之前关节可能被人动过
            r = self.body.read()
            if r.angles is None:
                raise Refused(f"读不到舵机：{r.fault}")
            self.tilt.up = None
            self.tilt.update(r.gyro, r.accel, DT)
            if self.tilt.degrees() > 15:
                raise Refused("身体没有扶正，不能站起")
            self._healthy()
            # 从现在的实际姿势开始：故障期间舵机可能断过电
            self.goal, self.base = np.array(r.angles, float), None
            if s.state == "limp":
                self.fingers = np.zeros(len(FINGERS))
            try:
                self.body.write(self.goal, self.fingers)
                self.body.torque(True)
            except BodyError:
                self._limp("没能站起来，已卸力")
                raise
            self.lost = self.blind = self.unsent = self.dead = 0
            self._enter("rise")
            self.blend(self.rest(), 3.0)
            return "正在站起来"
        return "已经站着了"

    def _walk(self, steps=6):
        if isinstance(steps, bool) or not isinstance(steps, (int, float)):
            raise Refused("步数要是数字")
        if not 1 <= steps <= 40:
            raise Refused("一次走 1 到 40 步")
        self._ready()
        if self.status.weapon in ("spear", "staff"):
            raise Refused("拿着长兵器不能走路")
        walk = Walk(self.gait, steps)
        self.job = lambda: self._enter("walk", walk=walk)
        a, f = self.rest()
        self.blend((set_legs(a, self.gait.first), f), 1.0)
        return f"向前走 {4 + 2 * walk.left} 步，大约 {(3 + 2 * walk.left) * 4} 厘米"

    def _act(self, action=None):
        if action not in LABELS:
            raise Refused(f"没有“{action}”这个动作")
        clip = self.clips[action]
        if clip.weapon != self.status.weapon:
            need = {"sword": "剑", "dao": "刀", "spear": "枪", "staff": "棍"}
            raise Refused(
                f"这个动作要拿{need[clip.weapon]}"
                if clip.weapon
                else "这个动作要空手做"
            )
        if action not in self.actions():
            raise Refused(f"{LABELS[action]}在仿真里会摔倒，已禁用")
        self._ready()
        self.job = lambda: self._enter("act", clip=clip, action=action)
        self.blend((clip.angles[0], clip.fingers[0]), 0.8)
        return f"开始{LABELS[action]}"

    def _stop(self):
        s = self.status
        if s.state == "walk":
            self.walk.stop()
            return "走完这两步就停"
        if s.state == "act" or self.job:
            self.job = None
            self._enter("stand")
            self.blend(self.rest(), 1.0)
            return "停下了"
        return "已经停着了"

    def _relax(self):
        self._limp("手动卸力")
        return "已卸力"

    def _hold_weapon(self, weapon=None):
        weapon = weapon or None
        if weapon not in HOLD_POSE:
            raise Refused(f"没有“{weapon}”这种兵器")
        if self.status.state not in ("limp", "stand") or self.job:
            raise Refused("先停下来再换兵器")
        self.status.weapon = weapon
        if self.status.state == "stand":
            self.blend(self.rest(), 1.5)
        return "好了"

    # ---- 内部 ----

    def _healthy(self):
        s, m = self.status, self.limits
        if s.volts and s.volts < m.low_volts:
            raise Refused(f"电压只有 {s.volts:.1f} V，该充电了")
        if s.hottest[1] > m.hot:
            raise Refused(
                f"{NAMES[s.hottest[0]]}舵机 {s.hottest[1]:.0f} 度，要先凉一凉"
            )

    def _ready(self):
        if self.status.state != "stand" or self.job:
            busy = dict(limp="还没站起来", rise="正在站起来", hold="出了故障")
            raise Refused(busy.get(self.status.state, "上一个动作还没做完"))
        self._healthy()

    def rest(self):
        c = self.clips[HOLD_POSE[self.status.weapon]]
        return c.angles[0], c.fingers[0]

    def assume_standing(self):
        """仿真里直接从站好的姿势开始。"""
        a, f = self.rest()
        self.body.torque(True)
        self.body.write(a, f)
        self.goal, self.fingers, self.base = a, f, (a, f)
        self._enter("stand")

    def _enter(self, state, action="", walk=None, clip=None):
        self.status.state, self.status.action = state, action
        self.walk, self.clip, self.frame = walk, clip, 0
        self.job = None
        self.rate = Rate()
        self.foot_rate = [Rate(), Rate()]

    def _limp(self, why):
        self.job = None
        self._enter("limp")
        self.status.message = why
        self.blend(None, 0)
        self.base = None
        self.release()

    def release(self):
        """卸力。指令没发出去就记着，下一拍再试。"""
        try:
            self.body.torque(False)
            self.held = False
        except BodyError as e:
            self.held = True
            self.status.message = f"卸力指令没发出去，正在重试：{e}"

    def blend(self, target, seconds):
        """用 seconds 秒平滑过渡到一个姿势。"""
        self.mix = target and dict(to=target, start=self.base, t=0.0, total=seconds)

    def _pose(self):
        """这一拍的姿势、走路时的重心目标和着地的脚。"""
        if self.mix:
            m = self.mix
            m["t"] += DT
            if m["start"] is None:
                m["start"] = (self.goal, self.fingers)
            u = smooth(m["t"] / m["total"])
            pose = tuple(
                a + (b - a) * u for a, b in zip(m["start"], m["to"], strict=True)
            )
            if u >= 1:
                self.mix = None
                if self.status.state == "rise":
                    self._enter("stand")
                    self.status.message = ""
                if self.job:
                    self.job()
            return pose, None, None
        if self.walk:
            step = self.walk.next()
            if step:
                legs, ref, contact = step
                return (set_legs(self.base[0], legs), self.base[1]), ref, contact
            self._enter("stand")
            self.blend(self.rest(), 1.0)
        elif self.clip:
            i, self.frame = self.frame, self.frame + 1
            if i < len(self.clip):
                return (self.clip.angles[i], self.clip.fingers[i]), None, None
            self._enter("stand")
            self.blend(self.rest(), 1.0)
        return self.base, None, None

    def _stand_balance(self, goal):
        x, z = self.balance.from_middle()
        vx, vz = self.rate.update(np.array([x, z]), self.gap)
        z -= 3
        pitch = np.degrees(z * 4.5 + vz * 0.55) / 1000
        roll = np.degrees(x * 3.0 + vx * 0.4) / 1000
        goal[ANKLES] += np.clip(pitch, -18, 18)
        goal[FEET] += np.clip(-roll, -12, 12)
        goal[HIPS] += np.clip(-roll * 0.4, -8, 8)

    def _walk_balance(self, goal, ref, contact):
        errors, rates = [], []
        for side in (0, 1):
            e = self.balance.from_foot(side) - ref[side]
            v = self.foot_rate[side].update(e, self.gap)
            if contact[side]:
                errors.append(e)
                rates.append(v)
        if not errors:
            return
        (x, z), (vx, vz) = np.mean(errors, 0), np.mean(rates, 0)
        pitch = np.clip(np.degrees(z * 2.8 + vz * 0.35) / 1000, -14, 14)
        roll = np.clip(np.degrees(x * 1.75 + vx * 0.42) / 1000, -9, 9)
        for side in (0, 1):
            if contact[side]:
                goal[ANKLES[side]] += pitch
                goal[FEET[side]] -= roll

    def _watch(self, r):
        """检查电压、温度和倾斜。需要卸力时返回 True。"""
        s, m = self.status, self.limits
        s.volts, s.tilt = r.volts, self.tilt.degrees()
        if r.temps:
            s.hottest = max(r.temps.items(), key=lambda x: x[1])
        self.dead = self.dead + 1 if 0 < r.volts < m.dead_volts else 0
        if s.state == "limp":
            return False
        if s.tilt > m.tilt:
            self._limp("倒了，已卸力")
        elif s.hottest[1] > m.burning:
            self._limp(f"{NAMES[s.hottest[0]]}舵机过热，已卸力")
        elif self.dead * DT > 3:
            self._limp("电池快没电了，已卸力")
        else:
            return False
        return True

    def tick(self):
        """一个控制周期。"""
        with self.lock:
            if self.held:
                self.release()
            try:
                r = self.body.read()
            except BodyError as e:
                self.blind += 1
                self._lost(e)
                return
            up = self.tilt.update(r.gyro, r.accel, DT * min(self.blind + 1, 10))
            self.blind = 0
            stop = self._watch(r)  # 舵机读不到时也要查倾斜和温度
            if r.angles is None:
                self._lost(r.fault)
                return
            if self.lost >= self.limits.lost and self.status.state == "limp":
                self.status.message = ""
            self.gap, self.lost = DT * min(self.lost + 1, 10), 0
            self.reading, self.status.angles = r, r.angles
            if stop or self.status.state in ("limp", "hold"):
                return
            pose, ref, contact = self._pose()
            self.track = None if ref is None else (ref, contact)
            self.base = pose
            goal = np.array(pose[0], float)
            if self.status.state != "rise":
                self.balance.update(r.angles, up)
                if ref is None:
                    self._stand_balance(goal)
                else:
                    self._walk_balance(goal, ref, contact)
            goal = np.clip(goal, LOW, HIGH)
            most = self.limits.speed * DT
            goal = self.goal + np.clip(goal - self.goal, -most, most)
            fingers = np.clip(pose[1], FINGER_LOW, FINGER_HIGH)
            try:
                self.body.write(goal, fingers)
            except BodyError as e:
                self.unsent += 1
                if self.unsent == self.limits.lost:
                    self._hold(e)
                return
            self.goal, self.fingers, self.unsent = goal, fingers, 0

    def _lost(self, why):
        self.lost += 1
        if self.lost != self.limits.lost:
            return
        if self.status.state == "limp":
            self.status.message = f"读不到传感器：{why}"
        else:
            self._hold(why)

    def _hold(self, why):
        self._enter("hold")  # 舵机会自己保持最后的目标
        self.blend(None, 0)
        self.status.message = f"通信中断，保持不动：{why}"

    def run(self):
        """真机主循环。"""
        self.running = True
        due = time.monotonic()
        while self.running:
            self.tick()
            self.body.step()
            due += DT
            left = due - time.monotonic()
            if left > 0:
                time.sleep(left)
            else:
                self.status.late += 1
                due = time.monotonic()


def snapshot(controller):
    """给网页和对话程序看的状态。"""
    with controller.lock:
        s = controller.status
        return dict(
            state=s.state,
            action=s.action,
            message=s.message,
            weapon=s.weapon,
            volts=round(s.volts, 1),
            hottest=[NAMES.get(s.hottest[0], ""), round(s.hottest[1])],
            names=NAMES,
            tilt=round(s.tilt, 1),
            late=s.late,
            actions=controller.actions(),
            angles=dict(zip(JOINTS, np.round(s.angles, 1).tolist(), strict=False)),
        )
