"""换了模型或语音服务后，先查一遍能不能用。会产生很少的费用。"""

import re
import time

from .brain import Brain, tools
from .llm import ModelError, Reply
from .voice import VoiceError

CHINESE = re.compile("[\u4e00-\u9fff]")


class NoRobot:
    """检查时不动真身体。"""

    def run(self, call):
        return "做完了", False


def ask(model, text, offered):
    """问一句，返回 (结果, 多久出第一个字, 分了几段)。"""
    began, first, pieces = time.monotonic(), None, 0
    history = [dict(role="user", text=text)]
    system = "你是机器人小侠客。用口语简短回答。要做动作时必须调用工具。"
    for piece in model.stream(system, history, offered):
        if isinstance(piece, Reply):
            return piece, first, pieces
        first = first or time.monotonic() - began
        pieces += 1
    raise ModelError("没有收到完整的回复")


def check_model(model):
    """逐项给出 (名称, 是否通过, 说明)。"""
    offered = tools()
    try:
        reply, first, pieces = ask(model, "用两三句话介绍一下你自己。", offered)
        yield "中文回答", bool(CHINESE.search(reply.text)), reply.text[:40]
        said = f"分 {pieces} 段，{first:.1f} 秒出第一个字" if first else "没有文字"
        yield "边想边说", pieces > 1, said
        if first:
            yield "反应速度", first < 2, "2 秒内开口比较自然"
        reply, _, _ = ask(model, "给大家抱拳行个礼。", offered)
        right = [
            c for c in reply.calls if c.name == "perform" and c.args
        ] and reply.calls[0].args.get("action") == "BaoQuan"
        if reply.leaked:
            yield "思考过程", False, "混进了回答里，请在服务端打开思考解析"
        calls = [(c.name, c.args) for c in reply.calls]
        yield "会调用动作", bool(right), str(calls or "没有调用工具")
        # 带着上一轮的记录再问，有的服务在这一步才报错
        brain = Brain(model, NoRobot())
        said = ["".join(brain.answer(q)) for q in ("挥挥手。", "刚才做了什么动作？")]
        yield "接着聊", len(brain.history) > 3, said[-1][:40]
    except ModelError as e:
        yield "大模型", False, str(e)


def check_voice(asr, tts):
    text = "你好，我是小侠客。"
    try:
        began, first, sound = time.monotonic(), None, []
        for samples in tts.stream(text):
            first = first or time.monotonic() - began
            sound.append(samples)
        import numpy as np

        sound = np.concatenate(sound) if sound else np.zeros(0, np.int16)
        seconds = len(sound) / tts.rate
        said = f"{seconds:.1f} 秒，{first or 0:.1f} 秒开始"
        yield "文字转语音", 0.8 < seconds < 6, said
        if not len(sound):
            return
        from .ears import RATE

        at = np.arange(0, len(sound) - 1, tts.rate / RATE)
        speech = np.interp(at, np.arange(len(sound)), sound).astype(np.int16)
        began = time.monotonic()
        heard = asr.transcribe(speech)
        took = time.monotonic() - began
        yield "语音转文字", "你好" in heard, f"听成“{heard}”，{took:.1f} 秒"
    except VoiceError as e:
        yield "语音服务", False, str(e)
