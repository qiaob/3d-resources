"""渲染动作检查图。python actshot.py 图.png 动作包.glb [--char 角色.glb] [-n 帧数] 动作名..."""
import sys,json,io,base64,argparse,http.server,threading,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; THREE=Path(os.environ.get('THREE_DIR','node_modules/three')).resolve()
PG='''<body style="margin:0"><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';import{GLTFLoader}from'/three/examples/jsm/loaders/GLTFLoader.js';import{PropStage}from'/repo/gallery/props.js';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.append(r.domElement);const s=new T.Scene();s.background=new T.Color('#e9e4dc');s.add(new T.HemisphereLight('#fff','#ffe9de',1.7));const d=new T.DirectionalLight('#fff',1.75);d.position.set(-1.6,3,2.2);s.add(d);const c=new T.PerspectiveCamera(20,1,.05,50),L=new GLTFLoader(),P=new PropStage(L,'/repo/');const gr=new T.GridHelper(4,16,'#b8aa98','#d6cdc0');s.add(gr);
const gm=new T.DataTexture(new Uint8Array([196,255]),2,1,T.RedFormat);gm.minFilter=gm.magFilter=T.NearestFilter;gm.needsUpdate=true;let M,g,m,k,cur;
window.init=async(mu,cu)=>{M=await L.loadAsync(mu);if(g)s.remove(g);g=cu?(await L.loadAsync(cu)).scene:M.scene;g.traverse(x=>{x.frustumCulled=false;if(x.isMesh&&!x.name.includes('Outline'))x.material=new T.MeshToonMaterial({map:x.material.map,color:x.material.color,gradientMap:gm})});s.add(g);m=new T.AnimationMixer(g);const me=g.getObjectByName('hips').position.clone(),h0=M.scene.getObjectByName('hips').position.clone();k=me.y/h0.y;window.K=me.y/.976;for(const a of M.animations)for(const t of a.tracks)if(t.name=='hips.position')for(let i=0;i<t.values.length;i+=3){t.values[i]=me.x+(t.values[i]-h0.x)*k;t.values[i+1]=me.y+(t.values[i+1]-h0.y)*k;t.values[i+2]=me.z+(t.values[i+2]-h0.z)*k}g.updateMatrixWorld(true);window.H=new T.Box3().setFromObject(g).max.y};
window.clip=async j=>{cur=j;m.stopAllAction();const a=m.clipAction(M.animations.find(x=>x.name==j.name));a.setLoop(T.LoopOnce);a.clampWhenFinished=true;a.play();await P.set(j,g,K,s)};
window.shot=(t,w,h,yaw,zm,cy)=>{m.setTime(Math.min(t,cur.duration-1e-4));P.update(t);g.updateMatrixWorld(true);r.setSize(w,h);const sz=H*1.22*zm,z=sz/2/Math.tan(10*Math.PI/180),y=yaw*Math.PI/180,p=.14;c.aspect=w/h;const q=new T.Vector3(0,cy?H*cy:zm<.95?H*(.98-.5*zm):H*.5*Math.max(1,zm*.98),.12);c.position.set(q.x+z*Math.sin(y)*Math.cos(p),q.y+z*Math.sin(p),q.z+z*Math.cos(y)*Math.cos(p));c.lookAt(q);c.updateProjectionMatrix();r.render(s,c);return r.domElement.toDataURL('image/jpeg',.9)};window.ok=1</script>'''.encode()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path=='/__t': s.send_response(200);s.send_header('Content-Type','text/html');s.end_headers();s.wfile.write(PG);return
        super().do_GET()
    def translate_path(s,p):
        p=p.split('?')[0]
        for k,d in(('/three/',THREE),('/repo/',ROOT)):
            if p.startswith(k): return str(d/p[len(k):])
        return p
class Stage:
    def __enter__(s): s.sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.sv.serve_forever,daemon=True).start();s.pw=sync_playwright().start();s.b=s.pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']);s.g=s.b.new_page();s.g.on('pageerror',lambda e:print(e));s.g.goto(f'http://127.0.0.1:{s.sv.server_port}/__t');s.g.wait_for_function('window.ok');return s
    def __exit__(s,*a): s.b.close();s.pw.stop()
    def init(s,m,c=None): s.g.evaluate('a=>init(...a)',[str(Path(m).resolve()),str(Path(c).resolve()) if c else None])
    def clip(s,j): s.g.evaluate('j=>clip(j)',j)
    def shot(s,t,w,h,yaw,z,cy=0): return Image.open(io.BytesIO(base64.b64decode(s.g.evaluate('a=>shot(...a)',[t,w,h,yaw,z,cy]).split(',')[1])))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('glb'); ap.add_argument('names',nargs='*'); ap.add_argument('--char'); ap.add_argument('-n',type=int,default=6); ap.add_argument('--cols',type=int,default=2); ap.add_argument('-w',type=int,default=160); ap.add_argument('--yaw',type=float); ap.add_argument('-e',action='store_true',help='每个动作只画事件那几帧'); a=ap.parse_args(); J={j['name']:j for j in json.loads(Path(a.glb[:-3]+'json').read_text('utf8'))}; N=a.names or list(J); w,h=a.w,int(a.w*1.3); C=a.cols; im=Image.new('RGB',(C*a.n*w,-(-len(N)//C)*h)); D=ImageDraw.Draw(im); f=ImageFont.truetype(next(p for p in('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc') if os.path.exists(p)),13)
    with Stage() as S:
        S.init(a.glb,a.char)
        for i,n in enumerate(N):
            j=J[n]; S.clip(j)
            for x in range(a.n):
                t=j['duration']*(x/a.n if j['loop'] else x/max(1,a.n-1))
                if a.e: ev=sorted(j.get('events',{'':j['duration']*.4}).values()); t=ev[min(x,len(ev)-1)]
                im.paste(S.shot(t,w,h,a.yaw if a.yaw is not None else j['cam'][0],*j['cam'][1:]),((i%C*a.n+x)*w,i//C*h))
            D.text((i%C*a.n*w+4,i//C*h+2),f"{j['zh']} {n}",fill='#5a4636',font=f); D.line([(i%C*a.n*w,0),(i%C*a.n*w,im.height)],fill='#fff',width=2)
    im.save(a.out)
