"""测试用的假硬件和假服务：行为按官方文档写，不联网。"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from xiake.servo import ALL, SYNC_READ, SYNC_WRITE

FIRST = {5: 1, 7: 250, 48: 0xE8, 49: 0x03, 55: 1, 56: 0, 57: 8, 62: 120, 63: 30}


class FakeServo:
    def __init__(self, number):
        self.table = bytearray(80)
        for k, v in FIRST.items():
            self.table[k] = v
        self.table[5] = number

    def write(self, address, data):
        if address < 40 and self.table[55]:  # 锁着时改不了存储区
            return
        self.table[address : address + len(data)] = data
        if self.table[40] == 1:  # 出力时立刻到位
            self.table[56:58] = self.table[42:44]


class FakePort:
    """一条总线：收指令包，按飞特协议回应答包。"""

    def __init__(self, numbers):
        self.servos = [FakeServo(n) for n in numbers]
        self.out = b""
        self.dead = set()
        self.garble = self.echo = False
        self.lose = lambda who, kind, data: False  # 决定哪些包半路丢掉
        self.error = None

    def find(self, number):
        return next((s for s in self.servos if s.table[5] == number), None)

    def answer(self, number, data=b""):
        if number in self.dead:
            return
        body = bytes([number, len(data) + 2, 0]) + bytes(data)
        check = ~sum(body) & 0xFF
        self.out += b"\xff\xff" + body + bytes([check ^ self.garble])

    def write(self, p):
        assert p[:2] == b"\xff\xff" and p[3] == len(p) - 4
        assert ~sum(p[2:-1]) & 0xFF == p[-1]
        who, kind, data = p[2], p[4], p[5:-1]
        if self.error:
            raise self.error
        if self.echo:
            self.out += p
        if self.lose(who, kind, data):
            return
        if kind == SYNC_READ:
            for i in data[2:]:
                s = self.find(i)
                if s:
                    self.answer(i, s.table[data[0] : data[0] + data[1]])
        elif kind == SYNC_WRITE:
            n = data[1] + 1
            for k in range(2, len(data), n):
                s = self.find(data[k])
                if s:
                    s.write(data[0], data[k + 1 : k + n])
        elif who != ALL and self.find(who):
            s = self.find(who)
            if kind == 1:
                self.answer(who)
            elif kind == 2:
                self.answer(who, s.table[data[0] : data[0] + data[1]])
            elif kind == 3:
                s.write(data[0], data[1:])
                self.answer(who)

    def read(self, n):
        got, self.out = self.out[:n], self.out[n:]
        return got

    def reset_input_buffer(self):
        self.out = b""

    def close(self):
        pass


class FakeI2C:
    """陀螺仪和 PCA9685 的寄存器。"""

    def __init__(self, accel=(0, 0, 1), gyro=(0, 0, 0)):
        self.registers, self.accel, self.gyro = {}, accel, gyro
        self.broken = False

    def write_byte_data(self, address, register, value):
        if self.broken:
            raise OSError("没有应答")
        self.registers[address, register] = value

    def write_i2c_block_data(self, address, register, values):
        for i, v in enumerate(values):
            self.write_byte_data(address, register + i, v)

    def read_i2c_block_data(self, address, register, size):
        if self.broken:
            raise OSError("没有应答")
        assert (address, register, size) == (0x68, 0x3B, 14)
        v = [round(a * 8192) for a in self.accel] + [0]
        v += [round(g * 65.5) for g in self.gyro]
        return list(b"".join(int(x).to_bytes(2, "big", signed=True) for x in v))


class FakeService:
    """按顺序回放准备好的回答，并记下收到的请求。"""

    def __init__(self, *answers):
        self.answers, self.requests = list(answers), []
        service = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                if "json" in self.headers["Content-Type"]:
                    body = json.loads(body)
                service.requests.append((self.path, dict(self.headers), body))
                code, kind, data = service.answers.pop(0)
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def sse(events, named=False):
    out = ""
    for e in events:
        if named:
            out += f"event: {e['type']}\n"
        out += f"data: {json.dumps(e, ensure_ascii=False)}\n\n"
    if not named:
        out += "data: [DONE]\n\n"
    return 200, "text/event-stream", out.encode()


def openai_reply(*texts, calls=(), stop=None):
    """calls：(序号, 编号, 名字, [参数片段…])。"""
    deltas = [dict(content=t) for t in texts]
    for index, number, name, pieces in calls:
        for i, piece in enumerate(pieces):
            f = dict(arguments=piece)
            c = dict(function=f, type="function")
            if index is not None:
                c["index"] = index
            if i == 0:
                f["name"], c["id"] = name, number
            deltas.append(dict(tool_calls=[c]))
    base = dict(id="x", object="chat.completion.chunk", created=0, model="m")
    events = [
        {**base, "choices": [dict(index=0, delta=d, finish_reason=None)]}
        for d in deltas
    ]
    stop = stop or ("tool_calls" if calls else "stop")
    if stop != "断线":
        end = dict(index=0, delta={}, finish_reason=stop)
        events.append({**base, "choices": [end]})
    return sse(events)


def claude_reply(*blocks, stop="end_turn"):
    """blocks：("thinking", 签名)、("text", 文字)
    或 ("tool_use", 编号, 名字, 参数文本)。"""
    message = dict(
        id="msg",
        type="message",
        role="assistant",
        model="m",
        content=[],
        stop_reason=None,
        stop_sequence=None,
        usage=dict(input_tokens=1, output_tokens=1),
    )
    events = [dict(type="message_start", message=message)]
    for i, (kind, *rest) in enumerate(blocks):
        if kind == "thinking":
            start = dict(type="thinking", thinking="", signature="")
            deltas = [dict(type="signature_delta", signature=rest[0])]
        elif kind == "text":
            start = dict(type="text", text="")
            deltas = [dict(type="text_delta", text=c) for c in rest[0]]
        else:
            start = dict(type="tool_use", id=rest[0], name=rest[1], input={})
            deltas = [dict(type="input_json_delta", partial_json=rest[2])]
        events.append(dict(type="content_block_start", index=i, content_block=start))
        for d in deltas:
            events.append(dict(type="content_block_delta", index=i, delta=d))
        events.append(dict(type="content_block_stop", index=i))
    end = dict(stop_reason=stop, stop_sequence=None)
    usage = dict(output_tokens=5)
    events.append(dict(type="message_delta", delta=end, usage=usage))
    events.append(dict(type="message_stop"))
    return sse(events, named=True)
