import threading

import numpy as np
import pytest

from xiake.config import ConfigError, load, secret
from xiake.talk.brain import Turn
from xiake.talk.llm import ModelError
from xiake.talk.session import Session, is_stop, typed
from xiake.talk.sound import Speaker

QUIET = np.zeros(512, np.int16)


class Parts:
    """声音部分全用假的：step 时给什么词就听到什么。"""

    rate = 24000

    def __init__(self):
        self.word, self.speech, self.played = "", None, []
        self.speaking, self.text, self.flushed = False, "挥挥手", 0
        self.now = 0.0

    def feed(self, samples):  # 唤醒词
        word, self.word = self.word, ""
        return word

    def transcribe(self, speech):
        return self.text

    def stream(self, text):
        yield text

    def play(self, samples):
        self.played.append(samples if isinstance(samples, str) else "音")

    def flush(self):
        self.flushed += 1

    def wait(self):
        pass

    def reset(self):
        self.speech = None


class Ear:
    def __init__(self, parts):
        self.parts = parts

    speaking = False

    def reset(self):
        self.parts.speech = None

    def feed(self, samples):
        speech, self.parts.speech = self.parts.speech, None
        return speech


class FakeBrain:
    def __init__(self):
        self.asked, self.error = [], None

    def answer(self, text, turn=None):
        self.asked.append(text)
        if self.error:
            raise self.error
        yield "好嘞。"


class FakeRobot:
    stops = 0

    def stop(self):
        self.stops += 1
        return "停下了", False


@pytest.fixture
def talk():
    p, brain, robot = Parts(), FakeBrain(), FakeRobot()
    parts = dict(mic=p, speaker=p, keywords=p, utterance=Ear(p), asr=p, tts=p)
    return Session(brain, robot, load(), parts, clock=lambda: p.now), p


def hear(s, p, word="", speech=None):
    p.word, p.speech = word, speech
    s.step(QUIET)
    if s.worker:
        s.worker.join(2)


def test_wake_ask_answer_follow_up_sleep(talk):
    s, p = talk
    hear(s, p, speech=QUIET)
    assert s.brain.asked == []  # 没叫它，不理
    hear(s, p, word="小侠客")
    assert s.state == "listen"
    hear(s, p, speech=QUIET)
    assert s.brain.asked == ["挥挥手"] and p.played == ["音", "好嘞。"]
    hear(s, p)
    assert s.state == "listen"  # 不用再叫一次就能接着说
    hear(s, p, speech=QUIET)
    assert len(s.brain.asked) == 2
    hear(s, p)
    p.now += 9
    hear(s, p)
    assert s.state == "idle"


@pytest.mark.parametrize("state", ["idle", "listen", "busy"])
def test_stop_works_in_every_state_without_the_model(talk, state):
    s, p = talk
    if state != "idle":
        hear(s, p, word="小侠客")
    if state == "busy":
        hear(s, p, speech=QUIET)
    asked = len(s.brain.asked)
    hear(s, p, word="别动")
    assert s.robot.stops == 1 and s.turn.cancelled and p.flushed == 1
    assert len(s.brain.asked) == asked


def test_spoken_stop_is_handled_locally(talk):
    s, p = talk
    p.text = "快停下！"
    hear(s, p, word="小侠客")
    hear(s, p, speech=QUIET)
    assert s.robot.stops == 1 and s.brain.asked == []


def test_model_failure_beeps_and_keeps_listening(talk):
    s, p = talk
    s.brain.error = ModelError("没网")
    hear(s, p, word="小侠客")
    hear(s, p, speech=QUIET)
    assert p.played == ["音", "音"]
    s.brain.error = None
    hear(s, p)
    hear(s, p, speech=QUIET)
    assert p.played[-1] == "好嘞。"


def test_typed_chat():
    lines, out = iter(["你好", "", "停下。"]), []

    def read(_):
        try:
            return next(lines)
        except StopIteration:
            raise EOFError from None

    typed(FakeBrain(), FakeRobot(), {"停下"}, read, out.append)
    assert out == ["小侠客：好嘞。", "（停下了）"]


def test_config_mistakes_are_explained(tmp_path, monkeypatch):
    f = tmp_path / "c.toml"
    f.write_text('[llm]\nmodle = "x"\n')
    with pytest.raises(ConfigError, match="modle"):
        load(f)
    f.write_text("[llm\n")
    with pytest.raises(ConfigError, match="格式"):
        load(f)
    with pytest.raises(ConfigError, match="config.example"):
        load(tmp_path / "none.toml")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(ConfigError, match="LLM_API_KEY"):
        secret(load()["llm"])


def test_mentioning_stop_in_a_long_sentence_is_not_a_command():
    assert is_stop("停下来。", {"停下"}) and is_stop("别动", {"别动"})
    assert not is_stop("他停下来看了一眼", {"停下"})


def test_can_be_called_again_right_after_stop(talk):
    """喊停时大模型还卡着，不能跟着一起卡。"""
    s, p = talk
    hold = threading.Event()

    def stuck(text, turn):
        hold.wait(5)
        if not turn.cancelled:
            yield "不该说出来"

    s.brain.answer = stuck
    s.step(QUIET)
    p.word = "小侠客"
    s.step(QUIET)
    p.speech = QUIET
    s.step(QUIET)
    old = s.worker
    p.word = "停下"
    s.step(QUIET)
    p.word = "小侠客"
    s.step(QUIET)
    assert s.state == "listen" and old.is_alive()
    hold.set()
    old.join(2)
    assert "不该说出来" not in p.played


def test_speaker_waits_for_long_speech(monkeypatch):
    speaker = Speaker.__new__(Speaker)
    speaker.rate, speaker.lock = 100, threading.Condition()
    speaker.waiting = [np.zeros(100 * 200, np.int16)]
    waits = []
    monkeypatch.setattr(
        speaker.lock, "wait_for", lambda _, timeout: waits.append(timeout)
    )
    speaker.wait()
    assert waits[0] > 200


def test_late_failure_after_stop_makes_no_sound(talk):
    s, p = talk
    turn = Turn()

    def fail(text, turn):
        turn.cancelled = True
        raise ModelError("超时")
        yield

    s.brain.answer = fail
    before = len(p.played)
    s.respond(QUIET, turn)
    assert len(p.played) == before
