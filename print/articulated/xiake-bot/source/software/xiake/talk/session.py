"""主流程：等唤醒 → 听一句 → 想和说 → 再听几秒 → 回去等唤醒。

说话时不听对话，只听停止词；停止词在本机识别，不经过大模型。
"""

import re
import threading
import time

from .brain import Turn
from .llm import ModelError
from .sound import FAILED, HEARD, chime
from .voice import VoiceError

PUNCTUATION = re.compile(r"[\s，。！？,.!?、~～]+")


def is_stop(text, stop_words):
    """“停下”“停下来”“快停下”都算，长句子里提到的不算。"""
    text = PUNCTUATION.sub("", text)
    return any(w in text and len(text) <= len(w) + 2 for w in stop_words)


class Session:
    def __init__(self, brain, robot, config, parts, clock=time.monotonic):
        """parts：mic、speaker、keywords、utterance、asr、tts。"""
        self.brain, self.robot, self.clock = brain, robot, clock
        self.mic, self.speaker = parts["mic"], parts["speaker"]
        self.keywords, self.utterance = parts["keywords"], parts["utterance"]
        self.asr, self.tts = parts["asr"], parts["tts"]
        self.stop_words = set(config["wake"]["stop"])
        self.follow = config["talk"]["follow"]
        self.state, self.until = "idle", 0.0
        self.worker, self.turn, self.running = None, Turn(), True

    def say(self, *notes):
        self.speaker.play(chime(self.speaker.rate, *notes))

    def halt(self):
        """立刻停下动作和说话。"""
        self.turn.cancel()
        self.speaker.flush()
        text, bad = self.robot.stop()
        print(f"停：{text}", flush=True)
        self.say(*(FAILED if bad else HEARD))

    def respond(self, speech, turn):
        """在另一个线程里跑：转文字、问大模型、念出来。"""
        try:
            text = self.asr.transcribe(speech)
            if turn.cancelled or not PUNCTUATION.sub("", text):
                return
            print(f"你：{text}", flush=True)
            if is_stop(text, self.stop_words):
                self.halt()
                return
            for sentence in self.brain.answer(text, turn):
                print(f"小侠客：{sentence}", flush=True)
                for samples in self.tts.stream(sentence):
                    if turn.cancelled:
                        return
                    self.speaker.play(samples)
        except (ModelError, VoiceError) as e:
            print(f"出错：{e}", flush=True)
            if not turn.cancelled:
                self.say(*FAILED)
        finally:
            self.speaker.wait()

    def listen(self, seconds):
        self.utterance.reset()
        self.state, self.until = "listen", self.clock() + seconds

    def step(self, samples):
        """处理一小段麦克风声音。"""
        word = self.keywords.feed(samples)
        if word in self.stop_words:
            self.halt()
            self.state = "idle"  # 上一轮还没退出也不等它，马上能再叫
            return
        if self.state == "busy":
            if not self.worker.is_alive():
                self.listen(self.follow)
            return
        if word:
            self.say(*HEARD)
            self.listen(self.follow)
            return
        if self.state != "listen":
            return
        speech = self.utterance.feed(samples)
        if speech is not None:
            self.turn = Turn()
            self.worker = threading.Thread(
                target=self.respond, args=(speech, self.turn), daemon=True
            )
            self.state = "busy"
            self.worker.start()
        elif self.clock() > self.until and not self.utterance.speaking:
            self.state = "idle"

    def run(self):
        while self.running:
            samples = self.mic.read()
            if samples is not None:
                self.step(samples)


def typed(brain, robot, stop_words, read=input, write=print):
    """打字聊天，不用麦克风和喇叭。"""
    while True:
        try:
            text = read("你：").strip()
        except EOFError:
            return
        if not text:
            continue
        if is_stop(text, stop_words):
            write(f"（{robot.stop()[0]}）")
            continue
        try:
            for sentence in brain.answer(text):
                write(f"小侠客：{sentence}")
        except ModelError as e:
            write(f"出错：{e}")
