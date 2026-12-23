#!/usr/bin/env python3
"""给每个模型渲染缩略图。用法：python tools/thumbs.py [模型 id ...]（不写 id 则只补缺少的）
需要：pip install playwright && playwright install chromium"""
import base64, functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path != '/__thumb': return super().do_GET()
        b = b'<!doctype html><style>body{margin:0}model-viewer{width:640px;height:480px}</style><script type="module" src="/gallery/model-viewer.min.js"></script>'
        self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(b)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_port}'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); pg = b.new_page(viewport=dict(width=640, height=480))
    pg.set_default_timeout(180000)
    for meta in sorted(ROOT.glob('*/*/*/meta.json')):
        m = json.loads(meta.read_text('utf8'))
        for x in m['models']:
            t = meta.parent / 'preview/thumbs' / (x['id'] + '.jpg')
            if (sys.argv[1:] and x['id'] not in sys.argv[1:]) or (not sys.argv[1:] and t.exists()): continue
            pg.goto(base + '/__thumb')
            src = '/' + (meta.parent / x['file']).relative_to(ROOT).as_posix()
            d = pg.evaluate('''async ([src,bg,anim,orbit,exposure])=>{await customElements.whenDefined('model-viewer');const v=document.createElement('model-viewer');
              Object.assign(v.style,{background:bg});v.setAttribute('camera-orbit',orbit);v.setAttribute('shadow-intensity','1');v.setAttribute('exposure',exposure);v.setAttribute('interaction-prompt','none');v.setAttribute('tone-mapping','neutral');
              if(anim)v.setAttribute('animation-name',anim);v.src=src;document.body.append(v);await new Promise((r,j)=>{v.addEventListener('load',r);v.addEventListener('error',e=>j(String(e.detail?.type)))});
              v.jumpCameraToGoal();await new Promise(r=>setTimeout(r,1200));const i=await createImageBitmap(await v.toBlob({mimeType:'image/png'}));const c=new OffscreenCanvas(480,360),g=c.getContext('2d');g.fillStyle=bg;g.fillRect(0,0,480,360);g.drawImage(i,0,0,480,360);
              const o=await c.convertToBlob({type:'image/jpeg',quality:.88});return btoa(String.fromCharCode(...new Uint8Array(await o.arrayBuffer())))}''', [src, m.get('backdrop', '#ddd'), x.get('animation', ''), x.get('orbit', '-30deg 72deg auto'), str(x.get('exposure', 1))])
            t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(base64.b64decode(d)); print(t.relative_to(ROOT))
    b.close()
