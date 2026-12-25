"""控制程序的网页和接口。对话程序和浏览器都从这里发指令。"""

import hmac
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from .body import BodyError
from .controller import Refused, snapshot

PAGE = Path(__file__).with_name("panel.html")
LOCAL = ("127.0.0.1", "::1", "localhost")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def _send(self, code, body, kind="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        # 不许别的网页把控制台嵌进去骗人点
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def _allowed(self):
        """别的网页不能借浏览器发指令；从别的电脑访问要密码。"""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        origin = self.headers.get("Origin")
        if origin and origin.split("://")[-1] != self.headers.get("Host"):
            return False
        if host in LOCAL and self.client_address[0] in LOCAL:
            return True
        password = self.server.password
        given = unquote(self.headers.get("X-Password") or "")
        return bool(password) and hmac.compare_digest(given.encode(), password.encode())

    def do_GET(self):
        if self.path == "/":
            return self._send(200, PAGE.read_bytes(), "text/html")
        if not self._allowed():
            return self._send(403, dict(error="密码不对"))
        if self.path == "/state":
            state = snapshot(self.server.controller)
            state["setup"] = self.server.setup and self.server.setup.state()
            return self._send(200, state)
        self._send(404, dict(error="没有这个地址"))

    def do_POST(self):
        if not self._allowed():
            return self._send(403, dict(error="密码不对"))
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if size > 10000:
                raise ValueError
            args = json.loads(self.rfile.read(size) or b"{}")
            if not isinstance(args, dict):
                raise ValueError
        except ValueError:
            return self._send(400, dict(error="内容不是 JSON"))
        name = str(args.pop("name", ""))
        try:
            if self.path == "/command":
                text = self.server.controller.command(name, **args)
            elif self.path == "/setup" and self.server.setup:
                text = self.server.setup.command(name, **args)
            else:
                return self._send(404, dict(error="没有这个地址"))
        except (Refused, BodyError) as e:
            return self._send(409, dict(error=str(e)))
        self._send(200, dict(text=text))


def serve(controller, host, port, password="", setup=None):
    """在后台线程里开网页，返回 server。"""
    if host not in LOCAL and not password:
        raise ValueError("网页要给别的电脑用，必须先设密码")
    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    server.controller, server.password, server.setup = controller, password, setup
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
