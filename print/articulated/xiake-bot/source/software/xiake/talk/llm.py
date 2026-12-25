"""大模型的统一接口。

程序其余部分只认下面这套格式，换模型只改配置。要接新的一类接口，
写一个有 stream() 的类，加进 KINDS 就行。

对话记录是一个列表，每一项是：
  {"role": "user", "text": …}
  {"role": "assistant", "text": …, "calls": [Call…], "native": 该接口自己的原始内容}
  {"role": "tool", "results": [{"id", "name", "text", "error"}…]}
"""

import json
import re
import uuid
from dataclasses import dataclass, field


class ModelError(Exception):
    """模型调用失败，内容是给人看的原因。"""


@dataclass
class Tool:
    name: str
    description: str
    schema: dict


@dataclass
class Call:
    id: str
    name: str
    args: dict | None  # None 表示模型给的参数不是合法 JSON


@dataclass
class Reply:
    """一次回复的结果，stream() 最后给出。"""

    text: str = ""
    calls: list = field(default_factory=list)
    refused: bool = False
    cut: bool = False  # 没说完就断了，这时不执行动作
    leaked: bool = False  # 思考过程混在回答里了
    native: object = None


def parse_args(text):
    try:
        value = json.loads(text or "{}")
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


class HideThinking:
    """有些本地模型把思考过程写在 <think>…</think> 里，不能念出来。

    还有的模型只写结尾的 </think>。这种要先攒着，started 就是干这个的。
    """

    OPEN, CLOSE = "<think>", "</think>"

    def __init__(self, started=False):
        self.held, self.inside, self.started = "", started, started
        self.leaked = False  # 没有开头就来了结尾，前面的思考已经漏出去了

    def feed(self, piece):
        self.held += piece
        out = ""
        while True:
            if self.inside:
                i = self.held.find(self.CLOSE)
                if i < 0:
                    return out  # 先留着，万一根本没有结尾
                self.held = self.held[i + len(self.CLOSE) :]
                self.inside = self.started = False
                continue
            found = [(self.held.find(m), m) for m in (self.OPEN, self.CLOSE)]
            found = [x for x in found if x[0] >= 0]
            if found:
                i, mark = min(found)
                out += self.held[:i]
                self.held = self.held[i + len(mark) :]
                self.inside = mark == self.OPEN
                self.leaked = self.leaked or mark == self.CLOSE
                continue
            # 结尾可能是半个标记，先留着
            keep = 0
            for mark in (self.OPEN, self.CLOSE):
                for n in range(1, len(mark)):
                    if self.held.endswith(mark[:n]):
                        keep = max(keep, n)
            ready = self.held[: len(self.held) - keep]
            self.held = self.held[len(ready) :]
            return out + ready

    def finish(self):
        drop = self.inside and not self.started
        rest, self.held = ("" if drop else self.held), ""
        return rest


def merge(params, extra):
    """配置里的 extra 覆盖默认参数；写成空字符串表示去掉这一项。"""
    out = {**params, **extra}
    return {k: v for k, v in out.items() if v != ""}


class OpenAICompatible:
    """OpenAI 的 chat completions 接口。通义千问、DeepSeek、Kimi、Ollama 等都兼容。"""

    def __init__(self, config, key):
        import openai

        self.config, self.thinks_first = config, False
        self.client = openai.OpenAI(
            api_key=key or "none",
            base_url=config["base_url"] or None,
            timeout=config["timeout"],
            max_retries=1,
        )

    @staticmethod
    def messages(system, history):
        out = [dict(role="system", content=system)]
        for m in history:
            if m["role"] == "user":
                out.append(dict(role="user", content=m["text"]))
            elif m["role"] == "assistant":
                item = dict(role="assistant", content=m["text"] or None)
                item.update(m["native"] or {})
                if m["calls"]:
                    item["tool_calls"] = [
                        dict(
                            id=c.id,
                            type="function",
                            function=dict(
                                name=c.name,
                                arguments=json.dumps(c.args or {}, ensure_ascii=False),
                            ),
                        )
                        for c in m["calls"]
                    ]
                out.append(item)
            else:
                for r in m["results"]:
                    out.append(
                        dict(role="tool", tool_call_id=r["id"], content=r["text"])
                    )
        return out

    def stream(self, system, history, tools):
        params = dict(
            model=self.config["model"],
            messages=self.messages(system, history),
            max_tokens=self.config["max_tokens"],
        )
        if tools:
            params["tools"] = [
                dict(
                    type="function",
                    function=dict(
                        name=t.name, description=t.description, parameters=t.schema
                    ),
                )
                for t in tools
            ]
        extra = dict(self.config["extra"])
        body = extra.pop("extra_body", None)
        params = merge(params, extra)
        hide, reply = HideThinking(self.thinks_first), Reply()
        parts, stop, thought = [], None, ""
        try:
            chunks = self.client.chat.completions.create(
                **params, stream=True, extra_body=body
            )
            for chunk in chunks:
                if not chunk.choices:
                    continue
                choice = chunk.choices[0]
                stop = choice.finish_reason or stop
                delta = choice.delta
                if delta is None:
                    continue
                # DeepSeek、Kimi 要求下次把思考内容原样带回去，否则报错
                thought += (delta.model_extra or {}).get("reasoning_content") or ""
                if delta.content:
                    piece = hide.feed(delta.content)
                    if piece:
                        reply.text += piece
                        yield piece
                for c in delta.tool_calls or []:
                    self._collect(parts, c)
        except Exception as e:  # SDK 有些错误没有包装
            raise ModelError(f"大模型调用失败：{type(e).__name__} {e}") from e
        piece = hide.finish()
        if piece:
            reply.text += piece
            yield piece
        if not stop:
            raise ModelError("大模型说到一半断了")
        self.thinks_first = self.thinks_first or hide.leaked
        reply.leaked = hide.leaked
        reply.native = {"reasoning_content": thought} if thought else None
        reply.refused = stop == "content_filter"
        # 各家表示中断的词不一样，所以只认正常结束的
        reply.cut = stop not in (
            "stop",
            "tool_calls",
            "function_call",
            "content_filter",
        )
        if not (reply.cut or reply.refused):
            reply.calls = [
                Call(p["id"] or uuid.uuid4().hex, p["name"], parse_args(p["args"]))
                for p in parts
                if p["name"]
            ]
        yield reply

    @staticmethod
    def _collect(parts, c):
        """工具调用是一小段一小段来的。有的服务不给序号，有的几个调用用同一个序号。"""
        same = [p for p in parts if c.index is None or p["index"] == c.index]
        p = same[-1] if same else None
        name = (c.function and c.function.name) or ""
        if p is None or (c.id and p["id"] and c.id != p["id"] and name):
            p = dict(index=c.index, id="", name="", args="")
            parts.append(p)
        p["id"] = p["id"] or c.id or ""
        p["name"] = p["name"] or name
        p["args"] += (c.function and c.function.arguments) or ""


class Claude:
    """Anthropic 的 messages 接口。"""

    def __init__(self, config, key):
        import anthropic

        self.config = config
        options = dict(timeout=config["timeout"], max_retries=1)
        if key:
            options["api_key"] = key
        if config["base_url"]:
            options["base_url"] = config["base_url"]
        self.client = anthropic.Anthropic(**options)

    @staticmethod
    def messages(history):
        out = []
        for m in history:
            if m["role"] == "user":
                out.append(dict(role="user", content=m["text"]))
            elif m["role"] == "assistant":
                # 思考内容要原样带回去；接口不收空白的文字块
                content = [
                    b for b in m["native"] or [] if b.type != "text" or b.text.strip()
                ]
                if m["native"] is None:
                    content = [dict(type="text", text=m["text"])] if m["text"] else []
                    content += [
                        dict(type="tool_use", id=c.id, name=c.name, input=c.args or {})
                        for c in m["calls"]
                    ]
                if content:
                    out.append(dict(role="assistant", content=content))
            else:
                results = [
                    dict(
                        type="tool_result",
                        tool_use_id=r["id"],
                        content=r["text"],
                        is_error=r["error"],
                    )
                    for r in m["results"]
                ]
                out.append(dict(role="user", content=results))
        return out

    def stream(self, system, history, tools):
        params = dict(
            model=self.config["model"],
            max_tokens=self.config["max_tokens"],
            system=system,
            messages=self.messages(history),
            cache_control=dict(type="ephemeral"),
        )
        if tools:
            params["tools"] = [
                dict(name=t.name, description=t.description, input_schema=t.schema)
                for t in tools
            ]
        params = merge(params, self.config["extra"])
        try:
            with self.client.messages.stream(**params) as stream:
                yield from stream.text_stream
                message = stream.get_final_message()
        except Exception as e:  # SDK 有些错误没有包装
            raise ModelError(f"大模型调用失败：{type(e).__name__} {e}") from e
        stop = message.stop_reason
        whole = stop in ("end_turn", "tool_use", "stop_sequence")
        reply = Reply(
            text="".join(b.text for b in message.content if b.type == "text"),
            refused=stop == "refusal",
            cut=not whole and stop != "refusal",
            native=message.content if whole else None,
        )
        if stop == "tool_use":
            reply.calls = [
                Call(b.id, b.name, b.input if isinstance(b.input, dict) else None)
                for b in message.content
                if b.type == "tool_use"
            ]
        yield reply


KINDS = dict(openai=OpenAICompatible, claude=Claude)


def connect(config, key):
    kind = config["type"]
    if kind not in KINDS:
        raise ModelError(f"type 只能是 {'、'.join(KINDS)}，现在是“{kind}”")
    if not config["model"]:
        raise ModelError("配置里没写 model")
    return KINDS[kind](config, key)


SENTENCE = re.compile(r"[。！？!?；;\n]+[”’」』）)]*")
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
RANGE = re.compile(r"(?<=\d)\s*[~～]\s*(?=\d)")
MARKS = re.compile(r"^\s*(?:#+|>|[-*+])\s+|[`|~～]+|\*\*|__|(?<!\d)\*|\*(?!\d)", re.M)
EMOJI = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\ufe0f\u200d]")


def speakable(text):
    """去掉念不出来的符号。只剩标点时返回空。"""
    text = RANGE.sub("到", LINK.sub(r"\1", text))
    text = EMOJI.sub("", MARKS.sub("", text)).strip()
    return text if re.search(r"\w", text) else ""


class Sentences:
    """把一小段一小段的文字拼成句子，尽早开口。"""

    def __init__(self, first=8, later=30):
        self.held, self.enough, self.later = "", first, later

    def feed(self, piece):
        self.held += piece
        out = []
        while True:
            m = SENTENCE.search(self.held)
            end = m.end() if m else 0
            comma = self.held.find("，", self.enough)
            if comma >= 0 and (not end or comma < end):
                end = comma + 1  # 句子太长时在逗号处先断开
            if not end:
                return out
            text, self.held = speakable(self.held[:end]), self.held[end:]
            if text:
                out.append(text)
                self.enough = self.later

    def finish(self):
        text, self.held = speakable(self.held), ""
        return [text] if text else []
