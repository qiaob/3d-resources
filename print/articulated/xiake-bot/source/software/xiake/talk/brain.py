"""一轮对话：把话交给大模型，边收边念，执行它要的动作。"""

import http.client
import json
import threading
import urllib.error
import urllib.request

from ..controller import LABELS, UNSTABLE
from .llm import Reply, Sentences, Tool

PERSONA = """你是小侠客，一个五十多厘米高的桌面机器人，\
戴斗笠、背剑匣，性格爽朗、有点侠气。
你说的话会直接念出来，所以：
- 用口语，每次一到三句，不用列表、符号和表情。
- 数字、单位写成念得出来的样子。
你能做的动作都在工具里。别人让你动，就调用工具，同时简短应一句。
工具说做不了，就把原因告诉对方，不要假装做了。
你只能向前慢走，不能转弯、跑、跳，也看不见东西。不知道的事就说不知道。"""

MAX_ROUNDS = 4
EARLIER = "\n（以上是前情）\n"


def tools():
    actions = {n: t for n, t in LABELS.items() if n not in UNSTABLE}
    listing = "、".join(f"{n}（{t}）" for n, t in actions.items())
    empty = dict(type="object", properties={}, required=[], additionalProperties=False)
    return [
        Tool(
            "perform",
            f"做一个动作。可选：{listing}。带兵器的动作要先由人把兵器放到手里。",
            dict(
                type="object",
                properties=dict(action=dict(type="string", enum=list(actions))),
                required=["action"],
                additionalProperties=False,
            ),
        ),
        Tool(
            "walk",
            "向前慢走。每步约 4 厘米、半秒。桌面不大，不确定时少走几步。",
            dict(
                type="object",
                properties=dict(steps=dict(type="integer", minimum=4, maximum=20)),
                required=["steps"],
                additionalProperties=False,
            ),
        ),
        Tool("stop", "停止正在做的动作或走路。", empty),
        Tool("body_state", "查看电池电压、最热的舵机和现在的状态。", empty),
    ]


class Robot:
    """通过控制程序的接口指挥身体。"""

    def __init__(self, url):
        self.url = url.rstrip("/")

    def _ask(self, path, data=None):
        body = None if data is None else json.dumps(data).encode()
        request = urllib.request.Request(self.url + path, body)
        try:
            with urllib.request.urlopen(request, timeout=3) as r:
                return json.loads(r.read()), False
        except urllib.error.HTTPError as e:
            try:
                return json.loads(e.read()), True
            except ValueError:
                return dict(error=f"控制程序出错 {e.code}"), True
        except (OSError, ValueError, http.client.HTTPException):
            return dict(error="身体没有反应，控制程序可能没开"), True

    def command(self, name, **args):
        out, bad = self._ask("/command", dict(name=name, **args))
        return (out.get("error") if bad else out.get("text")) or "", bad

    def stop(self):
        return self.command("stop")

    def state(self):
        out, bad = self._ask("/state")
        if bad:
            return out["error"], True
        names = dict(
            limp="卸力", rise="正在站起", stand="站着", walk="在走路", act="在做动作"
        )
        text = (
            f"状态：{names.get(out['state'], '故障')}。"
            f"电压 {out['volts']} 伏（充满 12.6，低于 10.2 要充电）。"
            f"最热的舵机 {out['hottest'][1]} 度。{out['message']}"
        )
        return text, False

    def run(self, call):
        """执行大模型要的动作。参数在这里检查一遍，控制程序会再检查一遍。"""
        a = call.args
        if a is None:
            return "参数不是合法的 JSON", True
        if call.name == "perform" and isinstance(a.get("action"), str):
            if a["action"] in UNSTABLE:
                return "这个动作会摔倒，已禁用", True
            return self.command("act", action=a["action"])
        if call.name == "walk" and type(a.get("steps")) is int:
            if not 1 <= a["steps"] <= 20:
                return "一次最多走 20 步", True
            return self.command("walk", steps=a["steps"])
        if call.name == "stop":
            return self.stop()
        if call.name == "body_state":
            return self.state()
        return "没有这个动作，或者参数不对", True


class Turn:
    """一问一答。喊停以后，这一轮不会再说话、动作，也不进对话记录。"""

    def __init__(self):
        self.cancelled = False
        self.acting = threading.Lock()

    def cancel(self):
        self.cancelled = True
        with self.acting:  # 等正在发的动作指令发完，保证“停”最后到
            pass


class Brain:
    def __init__(self, model, robot, persona="", history=20):
        self.model, self.robot = model, robot
        self.system = persona or PERSONA
        self.tools, self.limit, self.history = tools(), max(1, history), []
        self.earlier = ""  # 换新对话时带过来的前情

    def _trim(self):
        """说太久就开一段新对话，只把最近三轮的文字带过去。

        不能直接删前面的记录：有的接口会检查思考内容和前文是否对得上。
        """
        turns = [i for i, m in enumerate(self.history) if m["role"] == "user"]
        if len(turns) < self.limit:
            return
        lines = [
            ("对方：" if m["role"] == "user" else "你：") + m["text"].split(EARLIER)[-1]
            for m in self.history[turns[-min(3, len(turns))] :]
            if m["role"] != "tool" and m["text"]
        ]
        self.history = []
        self.earlier = "刚才聊过：\n" + "\n".join(lines) + EARLIER

    def answer(self, text, turn=None):
        """给一句话，逐句产出要念的内容。出错时抛 ModelError，这一轮不进记录。"""
        turn = turn or Turn()
        self._trim()
        new = [dict(role="user", text=self.earlier + text)]
        spoken = False
        for _ in range(MAX_ROUNDS):
            if turn.cancelled:
                return
            reply, sentences = None, Sentences()
            for piece in self.model.stream(self.system, self.history + new, self.tools):
                if turn.cancelled:
                    return
                if isinstance(piece, Reply):
                    reply, ready = piece, sentences.finish()
                else:
                    ready = sentences.feed(piece)
                for s in ready:
                    spoken = True
                    yield s
                    if turn.cancelled:
                        return
            if reply.refused:
                yield "这个我不方便说，换个话题吧。"
                return
            if reply.text.strip() or reply.calls:
                new.append(
                    dict(
                        role="assistant",
                        text=reply.text,
                        calls=reply.calls,
                        native=reply.native,
                    )
                )
            if not reply.calls:
                if spoken:
                    self.history += new
                    self.earlier = ""
                else:
                    yield "我一时没想好怎么说，你再问一遍。"
                return
            results = []
            for c in reply.calls:
                with turn.acting:
                    if turn.cancelled:
                        return
                    said, bad = self.robot.run(c)
                results.append(dict(id=c.id, name=c.name, text=said, error=bad))
            new.append(dict(role="tool", results=results))
        yield "这件事有点绕，先到这里。"
