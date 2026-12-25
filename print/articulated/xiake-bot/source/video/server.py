import http.server,os,re
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):
        p=p.split('?')[0]; return '/three/'+p[7:] if p.startswith('/three/') else '/out/'+p.lstrip('/')
    def do_POST(s):
        m=re.fullmatch(r'/frame/([a-z0-9_]{1,24})',s.path); b=s.rfile.read(int(s.headers['Content-Length'])); m and open('/out/video/frames/%s.jpg'%m[1],'wb').write(b); s.send_response(200 if m else 404); s.end_headers()
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('',80),H).serve_forever()
