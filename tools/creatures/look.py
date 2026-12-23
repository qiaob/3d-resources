"""预览：python look.py 图.png <GLB> [动作:时间,...]   或   python look.py 图.png --sheet GLB..."""
import sys,os,io,base64,threading,http.server
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
THREE=os.environ.get('THREE_DIR','node_modules/three')
PG=b'''<body style="margin:0"><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';import{GLTFLoader}from'/three/examples/jsm/loaders/GLTFLoader.js';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.append(r.domElement);const s=new T.Scene();s.background=new T.Color('#e9e4dc');s.add(new T.HemisphereLight('#fff','#d9cabd',2.1));const d=new T.DirectionalLight('#fff',1.9);d.position.set(-1.2,2.6,2);s.add(d);const c=new T.PerspectiveCamera(20,1,.01,500),L=new GLTFLoader();let g,m,A,box,gr;
window.load=async u=>{if(g)s.remove(g);const G=await L.loadAsync(u);g=G.scene;A=G.animations;s.add(g);m=new T.AnimationMixer(g);g.updateMatrixWorld(true);box=new T.Box3().setFromObject(g);g.traverse(o=>{if(o.isMesh)o.frustumCulled=false});if(gr)s.remove(gr);const S=box.getSize(new T.Vector3()).length();gr=new T.GridHelper(S*3,24,'#b8aa98','#d2c8ba');s.add(gr);return A.map(a=>[a.name,a.duration])};
window.shot=(clip,t,w,h,yaw,pit,k,grid)=>{gr.visible=grid;m.stopAllAction();if(clip){const a=A.find(x=>x.name==clip);m.clipAction(a).setLoop(T.LoopOnce).play();m.clipAction(a).clampWhenFinished=true;m.setTime(Math.min(t*a.duration,a.duration-1e-4))}g.updateMatrixWorld(true);g.traverse(q=>{if(q.isSkinnedMesh)q.computeBoundingBox()});const nb=new T.Box3().setFromObject(g),o=box.getCenter(new T.Vector3());{const q=nb.getCenter(new T.Vector3());if(Math.abs(q.y-o.y)>box.getSize(new T.Vector3()).length()*.35)o.copy(q)}const S=box.getSize(new T.Vector3()).length()/2;c.aspect=w/h;r.setSize(w,h);const D=new T.Vector3(Math.sin(yaw)*Math.cos(pit),Math.sin(pit),Math.cos(yaw)*Math.cos(pit));c.position.copy(o).addScaledVector(D,S/Math.sin(10*Math.PI/180)*k);c.near=S*.05;c.far=S*40;c.lookAt(o);c.updateProjectionMatrix();r.render(s,c);return r.domElement.toDataURL('image/jpeg',.92)};window.ok=1</script>'''
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p): p=p.split('?')[0]; return THREE+p[6:] if p.startswith('/three/') else p
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path=='/__t': s.send_response(200);s.send_header('Content-Type','text/html');s.end_headers();s.wfile.write(PG);return
        super().do_GET()
class Stage:
    def __enter__(s): s.sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.sv.serve_forever,daemon=True).start(); s.pw=sync_playwright().start(); s.b=s.pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']); s.g=s.b.new_page(); s.g.on('pageerror',lambda e:print(e)); s.g.goto(f'http://127.0.0.1:{s.sv.server_port}/__t'); s.g.wait_for_function('window.ok'); return s
    def __exit__(s,*a): s.b.close();s.pw.stop()
    def load(s,f): return s.g.evaluate('u=>load(u)',str(f))
    def shot(s,clip=None,t=0,w=240,h=220,yaw=-.7,pit=.16,k=1.,grid=True): return Image.open(io.BytesIO(base64.b64decode(s.g.evaluate('a=>shot(...a)',[clip,t,w,h,yaw,pit,k,grid]).split(',')[1])))
if __name__=='__main__':
    out=sys.argv[1]
    with Stage() as S:
        if sys.argv[2]=='--sheet':
            F=sys.argv[3:]; C=8; im=Image.new('RGB',(C*240,-(-len(F)//C)*220))
            for i,f in enumerate(F): S.load(f); x=S.shot(None,0,grid=False,k=.92); ImageDraw.Draw(x).text((5,3),os.path.basename(f)[:-4],fill='#6b5a4a'); im.paste(x,(i%C*240,i//C*220))
        else:
            f=sys.argv[2]; CL=S.load(f); N=8; names=sys.argv[3].split(',') if len(sys.argv)>3 else [n for n,_ in CL]; im=Image.new('RGB',(N*240,len(names)*200))
            for j,n in enumerate(names):
                for i in range(N): x=S.shot(n,i/(N-(n in('attack','jump','death','hit','bite'))),240,200,yaw=-1.25,pit=.10,k=1.12); (ImageDraw.Draw(x).text((5,3),f'{n} {i}/{N}',fill='#6b5a4a')); im.paste(x,(i*240,j*200))
        im.save(out)
