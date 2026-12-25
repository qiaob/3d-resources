"""录下控制程序在仿真里的真实运动，给 source/video/software.html 渲染：
python tools/film.py walk <目录> <随机种子>        # 20 和 40 毫秒延迟各走一次
python tools/film.py talk <目录> <声音目录> <语音模型目录>

talk 跑完整的过程：叫名字 → 说一句 → 做动作 → 喊停。唤醒词、断句、对话程序和
控制程序都是真的，大模型和云端语音用 tests/fakes.py 的本地假服务代替。
声音目录里要有 name、bow、walk、stop 四个 16 kHz 单声道 wav，
内容是“小侠客”“给大家抱个拳”“往前走几步”“别动”。"""

import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
import wave
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "tools")]
import simtest

from xiake.simulate import SimBody

RATE = 16000


class Recorder:
    """记下每一刻骨盆的位置、朝向和每个关节的角度。"""

    def __init__(self, model):
        hinge = mujoco.mjtJoint.mjJNT_HINGE
        joints = [j for j in range(model.njnt) if model.jnt_type[j] == hinge]
        self.names = [model.joint(j).name for j in joints]
        self.at, self.t, self.rows = model.jnt_qposadr[joints], [], []

    def add(self, t, d):
        self.t.append(round(t, 3))
        self.rows.append(np.r_[d.qpos[:7], d.qpos[self.at]].round(4).tolist())

    def save(self, path, **more):
        data = dict(names=self.names, t=self.t, rows=self.rows, **more)
        Path(path).write_text(json.dumps(data, ensure_ascii=False))


def walk(out, seed):
    for delay in (20, 40):
        cast = []

        def film(c, body, cast=cast):
            cast[:] = c, body, Recorder(body.m)
            return lambda _: cast[2].add(body.time, body.d)

        ok = simtest.walk(seed, film=film, delay=delay)[0]
        c, body, recorder = cast
        for _ in range(60):  # 摔倒以后接着录
            c.tick()
            body.step()
            recorder.add(body.time, body.d)
        recorder.save(out / f"walk-{delay}.json", fell=not ok)
        print(f"延迟 {delay} 毫秒，{'没摔' if ok else '摔了'}，{body.time:.1f} 秒")


def body_process(path):
    """控制程序本身，只是多录一份像。"""
    from xiake import __main__ as main

    films, step, close = [], SimBody.step, SimBody.close

    def recorded(self):
        step(self)
        films[:] = films or [Recorder(self.m)]
        films[0].add(time.time(), self.d)

    def closed(self):
        films[0].save(path)
        close(self)

    SimBody.step, SimBody.close = recorded, closed
    sys.argv = ["xiake", "--sim"]
    return main.main()


def talk(out, sounds, models):
    from fakes import FakeService, openai_reply

    from xiake.config import load
    from xiake.talk.brain import Brain, Robot
    from xiake.talk.ears import Keywords, Utterance
    from xiake.talk.llm import connect
    from xiake.talk.session import Session
    from xiake.talk.voice import SpeechToText, TextToSpeech

    said = dict(name="小侠客", bow="给大家抱个拳", walk="往前走几步", stop="别动")
    events, track, at = [], [], 0

    def pause(seconds):
        nonlocal at
        track.append(np.zeros(int(RATE * seconds), np.int16))
        at += len(track[-1])

    def say(key):
        nonlocal at
        with wave.open(str(Path(sounds) / f"{key}.wav")) as w:
            track.append(np.frombuffer(w.readframes(w.getnframes()), "<i2"))
        end = at + len(track[-1])
        events.append(dict(t=at / RATE, end=end / RATE, who="你", text=said[key]))
        at = end

    for key, wait in (("name", 2), ("bow", 0.8), ("name", 9), ("walk", 0.8)):
        pause(wait)
        say(key)
    pause(5)
    say("stop")
    pause(5)
    sound = np.concatenate(track)
    noise = np.random.default_rng(1).normal(0, 30, len(sound))
    sound = (sound + noise).astype(np.int16)

    def text(t):
        return 200, "application/json", json.dumps({"text": t}).encode()

    tone = (np.sin(np.arange(12000) / 8) * 3000).astype("<i2").tobytes()
    asr = FakeService(text(said["bow"]), text(said["walk"]))
    tts = FakeService(*[(200, "audio/pcm", tone)] * 4)
    bow = (0, "a", "perform", ['{"action":', '"BaoQuan"}'])
    steps = (0, "b", "walk", ['{"steps": 20}'])
    llm = FakeService(
        openai_reply("好嘞，", "看我的。", calls=[bow]),
        openai_reply("献丑了。"),
        openai_reply("走起。", calls=[steps]),
        openai_reply("我来了。"),
    )
    config = load()
    config["wake"]["models"] = models

    class Speaker:
        rate, left = 24000, 0

        def play(self, samples):
            self.left += len(samples)

        def flush(self):
            self.left = 0

        def wait(self):
            time.sleep(min(self.left / self.rate, 3))
            self.left = 0

    class Mic:
        began, i = None, 0

        def read(self):
            self.began = self.began or time.time()
            self.i += 512
            time.sleep(max(0, self.began + self.i / RATE - time.time()))
            if self.i >= len(sound):
                session.running = False
            return sound[self.i - 512 : self.i]

    class Notes:
        """对话程序打印的每一行都记下时刻。"""

        def write(self, line):
            who, _, words = line.strip().partition("：")
            if who == "小侠客":
                events.append(dict(t=time.time() - mic.began, who=who, text=words))
            sys.__stdout__.write(line)

        def flush(self):
            sys.__stdout__.flush()

    path = out / "talk.json"
    child = subprocess.Popen([sys.executable, __file__, "body", str(path)], cwd=ROOT)
    url = "http://127.0.0.1:8800"
    for _ in range(100):
        try:
            urllib.request.urlopen(url + "/state", timeout=2).close()
            break
        except OSError:
            time.sleep(0.2)
    model = connect({**config["llm"], "base_url": llm.url + "/v1", "model": "m"}, "x")
    robot, mic = Robot(url), Mic()
    parts = dict(
        mic=mic,
        speaker=Speaker(),
        keywords=Keywords(config["wake"]),
        utterance=Utterance(config["wake"]),
        asr=SpeechToText({**config["asr"], "base_url": asr.url, "model": "m"}, "x"),
        tts=TextToSpeech(
            {**config["tts"], "base_url": tts.url, "model": "m", "voice": "v"}, "x"
        ),
    )
    session = Session(Brain(model, robot), robot, config, parts)
    sys.stdout = Notes()
    try:
        session.run()
    finally:
        sys.stdout = sys.__stdout__
        child.send_signal(signal.SIGTERM)
        child.wait(20)
    data = json.loads(path.read_text())
    data["t"] = [round(t - mic.began, 3) for t in data["t"]]
    data["events"] = sorted(events, key=lambda e: e["t"])
    path.write_text(json.dumps(data, ensure_ascii=False))
    for e in data["events"]:
        print("%5.1f %s：%s" % (e["t"], e["who"], e["text"]))


if __name__ == "__main__":
    kind, target, *rest = sys.argv[1:]
    if kind == "body":
        sys.exit(body_process(target))
    os.makedirs(target, exist_ok=True)
    if kind == "walk":
        walk(Path(target), int(rest[0]))
    else:
        talk(Path(target), *rest)
