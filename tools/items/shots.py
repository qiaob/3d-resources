"""用统一光照渲染物品图。用法：python shots.py thumbs [id ...]  给 game/ 里的物品补缩略图
      python shots.py sheet 图.jpg id ...           拼一张合图。需要 playwright，环境变量 THREE_DIR 指向 three"""
import sys,os,json,base64,io,http.server,threading
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
PG=b'''<body style="margin:0"><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';import{GLTFLoader}from'/three/examples/jsm/loaders/GLTFLoader.js';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.append(r.domElement);const s=new T.Scene();s.background=new T.Color('#e9e4dc');s.add(new T.HemisphereLight('#fff','#d9cabd',2.1));const d=new T.DirectionalLight('#fff',1.9);d.position.set(-1.2,2.6,2);s.add(d);const c=new T.PerspectiveCamera(20,1,.01,500),L=new GLTFLoader();let g;
window.shot=async(u,w,h,yaw,pit,roll=0)=>{if(g)s.remove(g);g=(await L.loadAsync(u)).scene;g.rotation.z=roll;s.add(g);g.updateMatrixWorld(true);const b=new T.Box3();{const q=new T.Vector3();g.traverse(m=>{if(!m.isMesh)return;const a=m.geometry.attributes.position;for(let i=0;i<a.count;i++)b.expandByPoint(q.fromBufferAttribute(a,i).applyMatrix4(m.matrixWorld))})}const o=b.getCenter(new T.Vector3());c.aspect=w/h;r.setSize(w,h);const D=new T.Vector3(Math.sin(yaw)*Math.cos(pit),Math.sin(pit),Math.cos(yaw)*Math.cos(pit)),X=new T.Vector3(Math.cos(yaw),0,-Math.sin(yaw)),Y=new T.Vector3().crossVectors(D,X);let mx=0;for(let i=0;i<8;i++){const p=new T.Vector3(i&1?b.max.x:b.min.x,i&2?b.max.y:b.min.y,i&4?b.max.z:b.min.z).sub(o);const t=Math.tan(10*Math.PI/180);mx=Math.max(mx,Math.abs(p.dot(X))/t/c.aspect+p.dot(D),Math.abs(p.dot(Y))/t+p.dot(D))}c.position.copy(o).addScaledVector(D,mx*1.06);c.near=mx*.05;c.far=mx*4;c.lookAt(o);c.updateProjectionMatrix();r.render(s,c);return r.domElement.toDataURL('image/jpeg',.92)};window.ok=1</script>'''
THREE=os.environ.get('THREE_DIR','node_modules/three')
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p): p=p.split('?')[0]; return THREE+p[6:] if p.startswith('/three/') else p
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path=='/__t': s.send_response(200);s.send_header('Content-Type','text/html');s.end_headers();s.wfile.write(PG);return
        super().do_GET()
def sheet(P,fn,cols=8,w=240,h=230,yaw=-.5,pit=.3,txt=1,save=None):
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=sv.serve_forever,daemon=True).start();f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',13,index=2) if txt else None
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.on('pageerror',lambda e:print(e));g.goto(f'http://127.0.0.1:{sv.server_port}/__t');g.wait_for_function('window.ok');im=Image.new('RGB',(cols*w,-(-len(P)//cols)*h))
        for i,(n,t,*o) in enumerate(P):
            x=Image.open(io.BytesIO(base64.b64decode(g.evaluate('a=>shot(...a)',[n,w,h,*(o or (yaw,pit,0))]).split(',')[1])));
            if txt: ImageDraw.Draw(x).text((5,3),t,font=f,fill='#6b5a4a')
            if save: Path(t).parent.mkdir(parents=True,exist_ok=True); x.save(t,quality=88); continue
            im.paste(x,(i%cols*w,i//cols*h))
        if not save: im.save(fn)
        b.close()
def view(r,k=None):
    """每件的角度：长兵器斜着拍"""
    import math
    if r['origin']=='grip': return (0 if r['id'] in FLAT else -.35,.12,-math.radians(52))
    return (*r['kw'].get('cam',(-.5,.32)),0) if 'cam' in r['kw'] else (-.5,.32,0)
FLAT={'scythe'}
if __name__=='__main__':
    import build; from kit import REG; R=build.ROOT
    f=lambda i:str(R/'game'/REG[i]['cat']/i/'model'/f'{build.camel(i)}.glb')
    if sys.argv[1]=='thumbs':
        I=sys.argv[2:] or [i for i in REG if Path(f(i)).exists() and not (R/'game'/REG[i]['cat']/i/'preview/thumbs'/f'{i}.jpg').exists()]
        if I: sheet([(f(i),str(R/'game'/REG[i]['cat']/i/'preview/thumbs'/f'{i}.jpg'),*view(REG[i])) for i in I],None,1,480,360,txt=0,save=1)
        print('缩略图',len(I))
    else: sheet([(f(i),REG[i]['zh'],*view(REG[i])) for i in sys.argv[3:]],sys.argv[2],10,180,170)
