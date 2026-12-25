"""仿真的身体：同一套控制程序不接真机也能跑。需要安装 mujoco。

舵机模型和 source/sim.py 相同；另外加上真机会有的毛病：
零位误差、编码器分辨率、陀螺仪零漂和噪声、指令延迟。
"""

import mujoco
import numpy as np

from .body import Body, Reading
from .model import DATA, FINGERS, JOINTS, SERVOS, Pose

BIG = dict(kt=2.226, r=4.062, volts=12.0, limit=2.94, full=5.0)
SMALL = dict(kt=6 / 11.6, r=(6 / 11.6) * 6 / 0.44, volts=6.0, limit=0.44, full=4.0)
FINGER = dict(kt=6 / 17, r=(6 / 17) * 6 / 0.0108, volts=6.0, limit=0.0108, full=4.0)


class SimBody(Body):
    def __init__(self, seed=0, weapon=None, dt=0.02, **trouble):
        """trouble：zero 零位误差（度）、tilt 陀螺仪安装误差（度）、delay 延迟（毫秒）、
        mass 重量倍数、push 推力（牛）。"""
        self.rng = rng = np.random.default_rng(seed)
        self.dt, self.trouble = dt, trouble
        text = (DATA / f"model-{weapon or 'none'}.xml").read_text()
        self.m = m = mujoco.MjModel.from_xml_string(text)
        m.body_mass[:] *= trouble.get("mass", 1)
        m.body_inertia[:] *= trouble.get("mass", 1)
        self.d = mujoco.MjData(m)
        names = JOINTS + FINGERS
        self.qa = np.array([m.joint(n).qposadr[0] for n in names])
        self.va = np.array([m.joint(n).dofadr[0] for n in names])
        self.act = np.array([m.actuator(n).id for n in names])
        kinds = [BIG if x["servo"] == "ST3215" else SMALL for x in SERVOS]
        kinds += [FINGER] * len(FINGERS)
        for k in BIG:
            setattr(self, k, np.array([x[k] for x in kinds]))
        self.bias = rng.uniform(-1, 1, len(JOINTS)) * trouble.get("zero", 1.0)
        tilt = np.radians(rng.uniform(-1, 1, 3) * trouble.get("tilt", 1.0))
        self.mount = np.eye(3) + np.cross(np.eye(3), tilt)
        self.drift = rng.normal(0, 0.3, 3)  # 开机校过零漂后剩下的，度/秒
        self.wait = round(trouble.get("delay", 20) / 1000 / m.opt.timestep)
        self.queue, self.goal, self.on = [], None, False
        self.pelvis = m.body("pelvis").id
        self.push = np.zeros(3)
        self.time, self.load, self.frames = 0.0, [], []

    def place(self, angles, fingers, height):
        """把机器人摆成某个姿势，放在地上。"""
        self.d.qpos[:] = 0
        self.d.qpos[1], self.d.qpos[3] = height / 1000, 1
        self.d.qpos[self.qa] = np.radians(np.r_[angles, fingers])
        up = np.sum([r[:, 1] for r in Pose(angles).feet_turn], 0)
        up /= np.linalg.norm(up)  # 转动骨盆，让脚底放平
        turn = np.r_[1 + up[1], -up[2], 0, up[0]]
        self.d.qpos[3:7] = turn / np.linalg.norm(turn)
        mujoco.mj_forward(self.m, self.d)
        feet = min(self.d.body(s + "foot").xpos[1] for s in "LR")
        self.d.qpos[1] += 0.0215 - feet
        mujoco.mj_forward(self.m, self.d)

    def read(self):
        n = len(JOINTS)
        q = np.degrees(self.d.qpos[self.qa[:n]]) - self.bias
        q = np.round(q / 360 * 4096) * 360 / 4096
        accel = self.mount @ self.d.sensordata[:3] / 9.81
        gyro = self.mount @ np.degrees(self.d.sensordata[3:6])
        accel = accel + self.rng.normal(0, 0.01, 3)
        gyro = gyro + self.drift + self.rng.normal(0, 0.1, 3)
        return Reading(q, gyro, accel, 12.0, {})

    def write(self, angles, fingers):
        goal = np.r_[np.asarray(angles) + self.bias, fingers]
        self.queue.append((round(self.time / self.m.opt.timestep) + self.wait, goal))

    def torque(self, on):
        self.on = on

    def step(self):
        """往前走一个控制周期。"""
        h = self.m.opt.timestep
        for _ in range(round(self.dt / h)):
            now = round(self.time / h)
            while self.queue and self.queue[0][0] <= now:
                self.goal = np.radians(self.queue.pop(0)[1])
            tau = np.zeros(len(self.qa))
            if self.on and self.goal is not None:
                error = np.degrees(self.goal - self.d.qpos[self.qa])
                duty = np.clip(error / self.full, -1, 1)
                speed = self.d.qvel[self.va]
                tau = self.kt / self.r * (self.volts * duty - self.kt * speed)
                tau = np.clip(tau, -self.limit, self.limit)
            self.d.ctrl[self.act] = tau
            self.d.xfrc_applied[self.pelvis, :3] = self.push
            mujoco.mj_step(self.m, self.d)
            self.time += h
        self.load.append(np.abs(tau) / self.limit)

    @property
    def fallen(self):
        pelvis = self.d.body("pelvis")
        return pelvis.xpos[1] < 0.2 or pelvis.xmat.reshape(3, 3)[1, 1] < 0.5
