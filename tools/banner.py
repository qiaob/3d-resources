#!/usr/bin/env python3
"""渲染首页主视觉图 docs/images/banner.jpg。需要：pip install playwright pillow && playwright install chromium，以及一款中文字体"""
import base64, functools, http.server, io, os, subprocess, threading
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT))); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); g = b.new_page(); g.on('pageerror', lambda e: print(e)); local = os.environ.get('THREE_DIR')
    if local: g.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**', lambda r: r.fulfill(path=local + r.request.url.split('three@0.180.0')[1]))
    g.goto(f'http://127.0.0.1:{srv.server_port}/tools/banner.html'); g.wait_for_function('window.out', timeout=180000); png = g.evaluate('out'); b.close()
im = Image.open(io.BytesIO(base64.b64decode(png.split(',')[1]))).convert('RGB'); d = ImageDraw.Draw(im)
def font(size, bold):
    f = subprocess.run(['fc-match', '-f', '%{file}|%{index}', f'Noto Sans CJK SC:{"bold" if bold else "regular"}:lang=zh-cn'], capture_output=True, text=True).stdout.split('|'); return ImageFont.truetype(f[0], size, index=int(f[1]) & 0xffff)
d.text((90, 206), '3D Resources', font=font(76, True), fill='#4a2a1a'); d.text((93, 320), '可以直接用的 3D 模型库', font=font(34, True), fill='#4a2a1a'); d.text((93, 376), '游戏素材 · 3D 打印 · 免费商用', font=font(26, False), fill='#7a5238')
im.save(ROOT / 'docs/images/banner.jpg', quality=91); print(im.size)
