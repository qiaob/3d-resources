import json
import socket
import threading
import time

import numpy as np
import pytest
from fakes import FakeService, claude_reply, openai_reply

from xiake.config import DEFAULTS
from xiake.talk.brain import Brain, Robot, Turn, tools
from xiake.talk.llm import (
    Call,
    HideThinking,
    ModelError,
    Reply,
    Sentences,
    connect,
    speakable,
)
from xiake.talk.voice import SpeechToText, TextToSpeech, VoiceError


class FakeRobot:
    def __init__(self):
        self.done = []

    def run(self, call):
        self.done.append((call.name, call.args))
        return ("参数不是合法的 JSON", True) if call.args is None else ("好", False)


def talk(kind, *answers, **config):
    service = FakeService(*answers)
    url = service.url + ("/v1" if kind == "openai" else "")
    config = {**DEFAULTS["llm"], "type": kind, "base_url": url, "model": "m", **config}
    robot = FakeRobot()
    return Brain(connect(config, "秘钥".encode().hex()), robot), robot, service


def tool_answers(kind, args='{"action": "BaoQuan"}'):
    if kind == "openai":
        half = len(args) // 2
        call = (0, "c1", "perform", ["", args[:half], args[half:]])
        return openai_reply("好", "嘞。", calls=[call]), openai_reply("行礼了。")
    blocks = [("thinking", "sig"), ("text", ["好", "嘞。"])]
    blocks.append(("tool_use", "c1", "perform", args))
    return claude_reply(*blocks, stop="tool_use"), claude_reply(("text", ["行礼了。"]))


@pytest.mark.parametrize("kind", ["openai", "claude"])
def test_says_acts_and_reports_back(kind):
    brain, robot, service = talk(kind, *tool_answers(kind))
    assert list(brain.answer("抱个拳")) == ["好嘞。", "行礼了。"]
    assert robot.done == [("perform", {"action": "BaoQuan"})]
    first, second = (r[2] for r in service.requests)
    names = [t.get("name") or t["function"]["name"] for t in first["tools"]]
    assert names == [t.name for t in tools()]
    assert first["stream"] is True
    messages = second["messages"]
    if kind == "openai":
        assert [m["role"] for m in messages] == ["system", "user", "assistant", "tool"]
        assert messages[-1]["tool_call_id"] == "c1"
        sent = messages[-2]["tool_calls"][0]["function"]
        assert json.loads(sent["arguments"]) == {"action": "BaoQuan"}
    else:
        assert [m["role"] for m in messages] == ["user", "assistant", "user"]
        # 思考内容要带着签名原样送回
        assert messages[1]["content"][0]["type"] == "thinking"
        assert messages[1]["content"][0]["signature"] == "sig"
        assert messages[2]["content"][0]["tool_use_id"] == "c1"


@pytest.mark.parametrize("kind", ["openai", "claude"])
def test_remembers_the_conversation(kind):
    text = openai_reply if kind == "openai" else lambda t: claude_reply(("text", [t]))
    brain, _, service = talk(kind, text("我叫小侠客。"), text("刚说过啦。"))
    list(brain.answer("你叫什么"))
    list(brain.answer("再说一遍"))
    messages = [m for m in service.requests[1][2]["messages"] if m["role"] != "system"]
    assert [m["role"] for m in messages] == ["user", "assistant", "user"]


def test_openai_broken_arguments_reach_the_model_as_an_error():
    brain, robot, service = talk("openai", *tool_answers("openai", '{"action": "Ba'))
    list(brain.answer("抱个拳"))
    assert robot.done == [("perform", None)]
    assert "JSON" in service.requests[1][2]["messages"][-1]["content"]


def test_openai_without_index_keeps_calls_apart():
    calls = [(None, "a", "stop", ["{}"]), (None, "b", "walk", ['{"st', 'eps": 4}'])]
    brain, robot, _ = talk("openai", openai_reply(calls=calls), openai_reply("好。"))
    list(brain.answer("停，再走"))
    assert robot.done == [("stop", {}), ("walk", {"steps": 4})]


@pytest.mark.parametrize(
    "kind, answer",
    [
        ("openai", openai_reply("好", calls=[(0, "c", "stop", ["{}"])], stop="length")),
        (
            "claude",
            claude_reply(
                ("text", ["好"]), ("tool_use", "c", "stop", "{}"), stop="max_tokens"
            ),
        ),
        (
            "claude",
            claude_reply(
                ("text", ["好"]),
                ("tool_use", "c", "stop", "{}"),
                stop="schema_enforcement_failed",
            ),
        ),
    ],
)
def test_cut_replies_never_move_the_robot(kind, answer):
    after = (
        openai_reply("在。") if kind == "openai" else claude_reply(("text", ["在。"]))
    )
    brain, robot, service = talk(kind, answer, after)
    assert list(brain.answer("停")) == ["好"]
    assert robot.done == []
    assert list(brain.answer("在吗")) == ["在。"]
    assert "tool" not in json.dumps(service.requests[1][2]["messages"])


@pytest.mark.parametrize(
    "kind, answer",
    [
        ("openai", openai_reply("说到一半", stop="断线")),
        ("openai", (401, "application/json", b'{"error": {"message": "bad key"}}')),
        ("claude", (401, "application/json", b'{"error": {"message": "bad key"}}')),
    ],
)
def test_failures_leave_no_trace(kind, answer):
    brain, robot, _ = talk(kind, answer)
    with pytest.raises(ModelError):
        list(brain.answer("你好"))
    assert brain.history == [] and robot.done == []


@pytest.mark.parametrize(
    "kind, answer",
    [
        ("openai", openai_reply(stop="content_filter")),
        ("claude", claude_reply(stop="refusal")),
    ],
)
def test_refusal_is_spoken_and_forgotten(kind, answer):
    brain, _, _ = talk(kind, answer)
    assert "换个话题" in list(brain.answer("……"))[0]
    assert brain.history == []


@pytest.mark.parametrize("kind", ["openai", "claude"])
def test_extra_settings_override_and_remove(kind):
    text = (
        openai_reply("好。") if kind == "openai" else claude_reply(("text", ["好。"]))
    )
    extra = dict(max_tokens="", top_p=0.5)
    if kind == "claude":
        extra = dict(output_config=dict(effort="low"))
    brain, _, service = talk(kind, text, extra=extra)
    list(brain.answer("你好"))
    sent = service.requests[0][2]
    if kind == "openai":
        assert "max_tokens" not in sent and sent["top_p"] == 0.5
    else:
        assert sent["output_config"] == {"effort": "low"} and sent["max_tokens"]


def test_empty_answer_still_says_something():
    brain, _, _ = talk("openai", openai_reply())
    assert len(list(brain.answer("你好"))) == 1
    assert brain.history == []


class Scripted:
    """按脚本回答的模型。"""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.seen = []

    def stream(self, system, history, tools):
        self.seen.append([dict(m) for m in history])
        r = self.replies.pop(0)
        yield from r.text
        yield r


def test_endless_tool_calls_are_stopped():
    loop = [Reply(calls=[Call(str(i), "stop", {})]) for i in range(9)]
    robot = FakeRobot()
    brain = Brain(Scripted(*loop), robot)
    assert len(list(brain.answer("转圈"))) == 1
    assert len(robot.done) == 4 and brain.history == []


def test_cancel_stops_speech_and_actions():
    robot, turn = FakeRobot(), Turn()
    reply = Reply(text="第一句。第二句。", calls=[Call("1", "walk", {"steps": 4})])
    brain = Brain(Scripted(reply), robot)
    said = brain.answer("走", turn)
    assert next(said) == "第一句。"
    turn.cancel()
    assert list(said) == []
    assert robot.done == [] and brain.history == []


def test_stop_always_arrives_after_an_action_in_flight():
    turn, order, sending = Turn(), [], threading.Event()

    class Slow(FakeRobot):
        def run(self, call):
            sending.set()
            time.sleep(0.1)
            order.append(call.name)
            return "好", False

    calls = [Call("1", "walk", {"steps": 9}), Call("2", "perform", {})]
    model = Scripted(Reply(calls=calls), Reply(text="好。"))
    brain = Brain(model, Slow())
    t = threading.Thread(target=lambda: list(brain.answer("走", turn)))
    t.start()
    sending.wait(2)
    turn.cancel()
    order.append("stop")
    t.join(2)
    assert order == ["walk", "stop"] and len(model.replies) == 1


@pytest.mark.parametrize("limit", [0, 1, 6])
def test_long_talk_starts_afresh_with_recent_text(limit):
    replies = [Reply(text=f"答{i}。", native={"x": i}) for i in range(8)]
    model = Scripted(*replies)
    brain = Brain(model, FakeRobot(), history=limit)
    for i in range(8):
        list(brain.answer(f"问{i}"))
    last = model.seen[-1]
    assert last[-1]["text"].endswith("问7")
    assert sum(m["role"] == "user" for m in last) <= max(1, limit)
    text = "".join(m["text"] for m in last)
    assert "答6" in text and text.count("以上是前情") <= 1
    # 前文没变时，思考内容一直跟着
    assert all(m.get("native") for m in last if m["role"] == "assistant")


def test_deepseek_style_reasoning_is_sent_back_but_not_spoken():
    code, kind, data = openai_reply("好。")
    thought = {"choices": [{"index": 0, "delta": {"reasoning_content": "想想"}}]}
    data = f"data: {json.dumps(thought)}\n\n".encode() + data
    brain, _, service = talk("openai", (code, kind, data), openai_reply("嗯。"))
    assert list(brain.answer("你好")) == ["好。"]
    list(brain.answer("再来"))
    sent = service.requests[1][2]["messages"][2]
    assert sent["reasoning_content"] == "想想" and sent["content"] == "好。"


@pytest.mark.parametrize("stop", ["insufficient_system_resource", "abort", "error"])
def test_unknown_endings_never_move_the_robot(stop):
    call = (0, "c", "walk", ['{"steps": 20}'])
    brain, robot, _ = talk("openai", openai_reply("好。", calls=[call], stop=stop))
    list(brain.answer("走"))
    assert robot.done == []


def test_two_calls_sharing_an_index_stay_apart():
    calls = [(0, "a", "stop", ["{}"]), (0, "b", "walk", ['{"st', 'eps": 4}'])]
    brain, robot, _ = talk("openai", openai_reply(calls=calls), openai_reply("好。"))
    list(brain.answer("停，再走"))
    assert robot.done == [("stop", {}), ("walk", {"steps": 4})]


@pytest.mark.parametrize("kind", ["openai", "claude"])
@pytest.mark.parametrize(
    "answer",
    [
        (200, "text/event-stream", b"data: <html>\n\n"),
        (200, "text/html", b"<html></html>"),
        (200, "text/event-stream", b""),
    ],
)
def test_nonsense_answers_become_model_errors(kind, answer):
    brain, _, _ = talk(kind, answer)
    with pytest.raises(ModelError):
        list(brain.answer("你好"))


def test_voice_failures_become_voice_errors():
    page = (200, "text/html", b"<html></html>")
    service = FakeService(page, (500, "text/plain", b"x"), (500, "text/plain", b"x"))
    base = dict(base_url=service.url, model="m")
    asr = SpeechToText({**DEFAULTS["asr"], **base}, "x")
    tts = TextToSpeech({**DEFAULTS["tts"], **base, "voice": "v"}, "x")
    with pytest.raises(VoiceError):
        asr.transcribe(np.zeros(100, np.int16))
    with pytest.raises(VoiceError):
        list(tts.stream("你好"))


def test_robot_dying_mid_answer_is_not_a_crash():
    with socket.create_server(("127.0.0.1", 0)) as s:

        def half():
            c, _ = s.accept()
            c.recv(1000)
            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 99\r\n\r\n{")
            c.close()

        threading.Thread(target=half, daemon=True).start()
        said, bad = Robot(f"http://127.0.0.1:{s.getsockname()[1]}").stop()
    assert bad and "没有反应" in said


@pytest.mark.parametrize("size", [1, 3, 50])
def test_thinking_is_never_spoken(size):
    def hide(text, started=False):
        h = HideThinking(started)
        out = "".join(h.feed(text[i : i + size]) for i in range(0, len(text), size))
        return out + h.finish(), h.leaked

    assert hide("<think>先想想</think>你好<b>。") == ("你好<b>。", False)
    assert hide("<think>没想完") == ("", False)
    # 只有结尾标记：第一次会漏，之后就知道要先攒着
    assert hide("想想</think>你好") == ("想想你好", True)
    assert hide("想想</think>你好", True) == ("你好", False)
    assert hide("你好", True) == ("你好", False)


def test_sentences_start_early_and_lose_nothing():
    s = Sentences()
    text = "好，我这就给大家表演一段剑法，看好了！**第一招**🗡️，白鹤亮翅。完"
    out = [x for c in text for x in s.feed(c)] + s.finish()
    assert out[0] == "好，我这就给大家表演一段剑法，"
    assert "".join(out) == "好，我这就给大家表演一段剑法，看好了！第一招，白鹤亮翅。完"


def test_lone_punctuation_is_not_sent_to_speech():
    s = Sentences()
    assert [x for c in "他说“好！”" for x in s.feed(c)] + s.finish() == ["他说“好！"]


@pytest.mark.parametrize(
    "text, said",
    [
        ("- **你好** [链接](http://a.b) `x`", "你好 链接 x"),
        ("## 标题", "标题"),
        ("走3~5分钟，20～30度", "走3到5分钟，20到30度"),
        ("3*4=12，-5度", "3*4=12，-5度"),
        ("*强调*一下", "强调一下"),
        ("……！", ""),
    ],
)
def test_symbols_are_not_read_out(text, said):
    assert speakable(text) == said
