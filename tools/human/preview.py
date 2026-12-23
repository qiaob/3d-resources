"""用卡通着色渲染预览图和缩略图。需要 playwright，并用环境变量 THREE_DIR 指向 three 的目录（npm install three）"""
import json,base64,io,os,http.server,threading,functools
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
THREE=Path(os.environ.get('THREE_DIR','node_modules/three')).resolve(); MOTION=Path(__file__).resolve().parents[2]/'game/animations/human-motion/model'
PG=b'''<body style="margin:0"><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';import{GLTFLoader}from'/three/examples/jsm/loaders/GLTFLoader.js';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.append(r.domElement);const s=new T.Scene();s.background=new T.Color('#e9e4dc');s.add(new T.HemisphereLight('#fff','#ffe9de',1.5));const d=new T.DirectionalLight('#fff',1.75);s.add(d);const c=new T.PerspectiveCamera(20,1,.01,50),L=new GLTFLoader(),K={};let g;
window.shot=async(o)=>{if(!K[o.u])K[o.u]=await L.loadAsync(o.u);const k=K[o.u];if(!k.tn){k.tn=1;const gm=new T.DataTexture(new Uint8Array([196,255]),2,1,T.RedFormat);gm.minFilter=gm.magFilter=T.NearestFilter;gm.needsUpdate=true;k.scene.traverse(x=>{if(x.isMesh&&!x.name.includes('Outline'))x.material=new T.MeshToonMaterial({map:x.material.map,color:x.material.color,gradientMap:gm})})}if(g)s.remove(g);g=k.scene;s.add(g);const m=new T.AnimationMixer(g);g.traverse(x=>{if(x.isBone&&!x.userData.p){x.userData.p=x.position.clone()}if(x.isBone){x.position.copy(x.userData.p);x.quaternion.identity()}if(x.isMesh){x.frustumCulled=false;if(x.name.includes('Outline'))x.visible=!o.nol;else{x.material.wireframe=!!o.wire}if(x.morphTargetInfluences){x.morphTargetInfluences.fill(0);for(const[a,b]of Object.entries(o.m||{}))x.morphTargetInfluences[x.morphTargetDictionary[a]]=b}}});
if(o.a){if(!window.MO)window.MO={};const mu='/motion/HumanMotion'+(o.u.includes('Chibi')?'_Chibi':'')+'.glb';if(!MO[mu])MO[mu]=await L.loadAsync(mu);const src=MO[mu].scene.getObjectByName('hips'),h0=src.userData.p||src.position.clone();src.userData.p=h0;const cl=MO[mu].animations.find(a=>a.name==o.a).clone(),me=g.getObjectByName('hips').userData.p;cl.tracks.forEach(t=>{if(t.name=='hips.position')for(let i=0;i<t.values.length;i+=3){const r=me.y/h0.y;t.values[i]=me.x+(t.values[i]-h0.x)*r;t.values[i+1]=me.y+(t.values[i+1]-h0.y)*r;t.values[i+2]=me.z+(t.values[i+2]-h0.z)*r}});m.clipAction(cl).play();m.setTime(o.t||0)}r.setSize(o.w,o.h);const z=o.s/2/Math.tan(10*Math.PI/180),y=o.yaw||0,p=o.pit||0,q=new T.Vector3(...o.c);c.aspect=o.w/o.h;c.position.set(q.x+z*Math.sin(y)*Math.cos(p),q.y+z*Math.sin(p),q.z+z*Math.cos(y)*Math.cos(p));c.lookAt(q);c.updateProjectionMatrix();d.position.set(q.x-Math.cos(y)*1-Math.sin(y)*-1.5,3+q.y,q.z+Math.cos(y)*1.5+Math.sin(y));d.position.set(-1.6+Math.sin(y)*1.2,3,1.2+Math.cos(y));r.render(s,c);return r.domElement.toDataURL('image/jpeg',.92)};window.ok=1</script>'''
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path=='/__t': s.send_response(200);s.send_header('Content-Type','text/html');s.end_headers();s.wfile.write(PG);return
        super().do_GET()
    def translate_path(s,p):
        for k,d in(('/three/',THREE),('/motion/',MOTION)):
            if p.startswith(k): return str(d/p[len(k):].split('?')[0])
        return p.split('?')[0]
def view(jobs,cols,w,h):
    """jobs: u 模型绝对路径, a 动作, t 秒, m 变形, yaw/pit 角度, c 看向的点, s 画面高度（米）"""
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=sv.serve_forever,daemon=True).start(); im=Image.new('RGB',(cols*w,-(-len(jobs)//cols)*h))
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page();g.on('pageerror',lambda e:print(e));g.goto(f'http://127.0.0.1:{sv.server_port}/__t');g.wait_for_function('window.ok')
        for i,o in enumerate(jobs): x=Image.open(io.BytesIO(base64.b64decode(g.evaluate('a=>shot(a)',dict(o)|dict(u=str(o['u']),w=w,h=h)).split(',')[1])));im.paste(x,(i%cols*w,i//cols*h))
        b.close()
    return im
