"""带骨骼的动物：网格用 tools/items/kit.py 建，这里负责骨骼、蒙皮、IK 和动作导出。
所有骨骼的静止旋转都是 0，动作只写局部旋转；根和身体另有位移，眼睛和史莱姆另有缩放"""
import sys,math,struct,json,io
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'items'))
import numpy as np
import kit
from kit import *
FPS=30
def R(ax,d):
    a=math.radians(d);c,s=math.cos(a),math.sin(a); return np.array(dict(x=[[1,0,0],[0,c,-s],[0,s,c]],y=[[c,0,s],[0,1,0],[-s,0,c]],z=[[c,-s,0],[s,c,0],[0,0,1]])[ax],float)
def E3(x=0,y=0,z=0): return R('y',y)@R('x',x)@R('z',z)
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
wv=lambda t,p=0:math.sin(TAU*(t+p))
def keys(t,K):
    """平滑关键帧 K=[(时间,值)]"""
    if t<=K[0][0]: return K[0][1]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<=b: return x+(y-x)*float(sm((t-a)/(b-a)))
    return K[-1][1]
def frame(d,n):
    d=d/np.linalg.norm(d); n=n-d*(n@d); n/=np.linalg.norm(n); return np.stack([d,n,np.cross(d,n)],1)
class Pose:
    def __init__(s,c): s.c=c;s.r={};s.t={};s.s={};s._w=None
    def rot(s,b,x=0,y=0,z=0): s.r[b]=s.r.get(b,np.eye(3))@E3(x,y,z);s._w=None;return s
    def mov(s,b,x=0,y=0,z=0): s.t[b]=s.t.get(b,np.zeros(3))+V(x,y,z);s._w=None;return s
    def scl(s,b,x=1,y=1,z=1): s.s[b]=V(x,y,z);s._w=None;return s
    def world(s,b):
        if s._w is None: s._w={}
        if b in s._w: return s._w[b]
        p,h=s.c.bones[b]; o=h-(s.c.bones[p][1] if p else 0)+s.t.get(b,0); r=s.r.get(b,np.eye(3))
        if p: Rp,Tp,Sp=s.world(p); w=(Rp@r,Rp@(o*Sp)+Tp,Sp*s.s.get(b,1.))
        else: w=(r,o,s.s.get(b,np.ones(3)))
        s._w[b]=w; return w
    def ik(s,u,l,f,tgt,pole,fr=None):
        """两段 IK：脚踝到 tgt，膝盖朝 pole；fr 是脚的世界旋转"""
        B=s.c.bones; H0,K0,A0=B[u][1],B[l][1],B[f][1]; l1,l2=np.linalg.norm(K0-H0),np.linalg.norm(A0-K0); Rp=s.world(B[u][0])[0]; H=s.world(u)[1]; d=np.array(tgt,float)-H; D=np.linalg.norm(d); D2=min(D,(l1+l2)*.9995); d/=D; pole=np.array(pole,float); pole=pole-d*(pole@d); pole/=np.linalg.norm(pole)
        ca=np.clip((l1*l1+D2*D2-l2*l2)/(2*l1*D2),-1,1); K=H+d*l1*ca+pole*l1*math.sqrt(1-ca*ca); A=H+d*D2; n=np.cross(d,pole)
        d0=(A0-H0)/np.linalg.norm(A0-H0); p0=(K0-H0)-d0*((K0-H0)@d0); p0=p0 if np.linalg.norm(p0)>1e-6 else pole-d0*(pole@d0); n0=np.cross(d0,p0/np.linalg.norm(p0)); n0=n0 if n0@n>0 or np.linalg.norm(p0)<1e-5 else n0
        R1=frame(K-H,n)@frame(K0-H0,n0).T; R2=frame(A-K,n)@frame(A0-K0,n0).T; s.r[u]=Rp.T@R1; s.r[l]=R1.T@R2; s.r[f]=R2.T@(np.eye(3) if fr is None else fr); s._w=None; return D/(l1+l2)
class Cr(Item):
    def __init__(s): super().__init__(); s.bones={}; s.spec={}; s.clips={}; s.info={}
    def bone(s,n,p,*pos): s.bones[n]=(p,V(*pos)); return n
    def bind(s,m,*b,r=None,hull=None):
        key='+'.join(b)+(f'@{r}' if r else ''); s.spec[key]=(b,r); s.parts[key]=V(0,0,0); s.of[len(s.p)]=key; return s.add(m,b[0] if hull is None else hull)
    def weights(s,key,P):
        b,r=s.spec[key]; W=np.zeros((len(P),len(b))); H=[s.bones[x][1] for x in b]; n=len(b)
        if n==1: W[:]=1; return b,W
        if isinstance(r,tuple):   # 衣摆：b=(Hips,左大腿,右大腿)，r=(腰高,下沿高)，越靠下越跟着同侧大腿走
            t=sm(np.clip(1.5*(r[0]-P[:,1])/(r[0]-r[1]),0,1)); q=sm(P[:,0]/.14+.5); W[:,0]=1-t; W[:,1]=t*q; W[:,2]=t*(1-q); return b,W
        T=[np.ones(len(P))]
        for i in range(1,n):
            a=H[i]-H[i-1]; a/=np.linalg.norm(a); c=(H[i+1]-H[i]) if i+1<n else a; c=c/np.linalg.norm(c); d=a+c; d=d/np.linalg.norm(d) if np.linalg.norm(d)>.3 else a; w=r or .38*np.linalg.norm(H[i]-H[i-1]); T.append(sm(((P-H[i])@d)/(2*w)+.5))
        T.append(np.zeros(len(P))); T=[np.minimum.reduce(T[:i+1]) for i in range(n+1)]
        for i in range(n): W[:,i]=T[i]-T[i+1]
        return b,W
    def clip(s,name,dur,fn,loop=True,note=''): s.clips[name]=(dur,fn,loop,note)
    def sample(s,name):
        dur,fn,loop,_=s.clips[name]; n=max(2,round(dur*FPS)); return np.arange(n+1)*dur/n,[fn((i%n)/n if loop else i/n) for i in range(n+1)]
    def skin(s,pose,P,J,W):
        out=np.zeros_like(P)
        for bi,b in enumerate(s.bones):
            w=(W*(J==bi)).sum(1); m=w>0
            if m.any(): Rm,T,S=pose.world(b); out[m]+=w[m,None]*(((P[m]-s.bones[b][1])*S)@Rm.T+T)
        return out
def quat(m):
    t=np.trace(m)
    if t>0: q=math.sqrt(t+1)*2; r=[(m[2,1]-m[1,2])/q,(m[0,2]-m[2,0])/q,(m[1,0]-m[0,1])/q,q/4]
    else:
        i=int(np.argmax(np.diag(m)));j=(i+1)%3;k=(i+2)%3; q=math.sqrt(max(1e-12,1+m[i,i]-m[j,j]-m[k,k]))*2; r=[0]*4; r[i]=q/4;r[j]=(m[j,i]+m[i,j])/q;r[k]=(m[k,i]+m[i,k])/q;r[3]=(m[k,j]-m[j,k])/q
    r=np.array(r); return r/np.linalg.norm(r)
def export(c,name):
    """单个蒙皮网格 + 蒙皮描边 + 全部动作"""
    got={}
    def grab(nm,P,N,uv,G,PO,piv,im): got.update(P=P,N=N,uv=uv,G=G,PO=PO,im=im); return b''
    old=kit.write; kit.write=grab
    try: Item.build(c,name,'keep',maxh=c.info.get('maxh',10),q=c.info.get('q',.0020))
    finally: kit.write=old
    P,N,uv,G,PO,im=(got[k] for k in('P','N','uv','G','PO','im')); names=list(c.bones); J=np.zeros((len(P),4),int);W=np.zeros((len(P),4)); T=dict(o=[],e=[],g=[],out=[])
    for key,g in G.items():
        if not g['vs']: continue
        vs=np.array(g['vs']); b,w=c.weights(key,P[vs]); o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True); J[vs[:,None],np.arange(o.shape[1])]=np.array([names.index(x) for x in b])[o]; W[vs[:,None],np.arange(o.shape[1])]=ww
        for q in T: T[q]+=g[q]
    J[W<=1e-5]=0; W[W<=1e-5]=0; W/=W.sum(1,keepdims=True); c.P,c.J,c.W=P,J,W
    B=bytearray(); D=dict(asset=dict(version='2.0',generator='3d-resources creatures'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0])],nodes=[],accessors=[],bufferViews=[],samplers=[dict(magFilter=9729,minFilter=9729,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0)],materials=[],meshes=[],skins=[],animations=[])
    def raw(b,**k):
        while len(B)%4:B.append(0)
        D['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),**k));B.extend(b);return len(D['bufferViews'])-1
    def acc(a,ty,mm=0,t=34962):
        ct={'f4':5126,'u2':5123,'u4':5125,'u1':5121}[a.dtype.str[1:]]; a=np.ascontiguousarray(a); d=dict(bufferView=raw(a.tobytes(),**({'target':t} if t else {})),componentType=ct,count=len(a),type=ty)
        if mm: d.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
        D['accessors'].append(d);return len(D['accessors'])-1
    f4=lambda a:np.asarray(a,'<f4'); it='<u2' if len(P)<65535 else '<u4'; ja,wa=acc(J.astype('u1'),'VEC4'),acc(f4(W),'VEC4'); at=dict(POSITION=acc(f4(P),'VEC3',1),NORMAL=acc(f4(N),'VEC3'),TEXCOORD_0=acc(f4(uv),'VEC2'),JOINTS_0=ja,WEIGHTS_0=wa); pr=[]
    for k in'oeg':
        if not T[k]: continue
        m=dict(name=name+dict(o='',e='_Glow',g='_Glass')[k],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75 if k!='g' else .2))
        if k=='e': m.update(emissiveTexture=dict(index=0),emissiveFactor=[.9,.9,.9])
        if k=='g': m['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,c.info.get('alpha',.6)]; m.update(alphaMode='BLEND')
        D['materials'].append(m); pr.append(dict(attributes=at,indices=acc(np.array(T[k],it).reshape(-1),'SCALAR',t=34963),material=len(D['materials'])-1))
    D['materials'].append(dict(name=name+'_Outline',pbrMetallicRoughness=dict(baseColorFactor=[.045,.014,.010,1],metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={})))
    D['meshes']=[dict(name=name,primitives=pr),dict(name=name+'_Outline',primitives=[dict(attributes=dict(POSITION=acc(f4(PO),'VEC3',1),JOINTS_0=ja,WEIGHTS_0=wa),indices=acc(np.array(T['out'],it).reshape(-1),'SCALAR',t=34963),material=len(D['materials'])-1)])]
    D['nodes']=[dict(name=name+'_Rig',children=[1,2,3]),dict(name=name,mesh=0,skin=0),dict(name=name+'_Outline',mesh=1,skin=0)]; idx={b:3+i for i,b in enumerate(names)}
    for b in names:
        p,h=c.bones[b]; o=h-(c.bones[p][1] if p else 0); nd=dict(name=b,translation=[float(x) for x in o]); ch=[idx[q] for q in names if c.bones[q][0]==b]; nd.update(children=ch) if ch else None; D['nodes'].append(nd)
    ib=np.tile(np.eye(4),(len(names),1,1)); ib[:,3,:3]=-np.array([c.bones[b][1] for b in names]); D['skins']=[dict(name=name,inverseBindMatrices=acc(f4(ib.reshape(-1,16)),'MAT4',t=0),joints=[idx[b] for b in names],skeleton=3)]
    sc_b=c.info.get('scale',[]); tr_b=c.info.get('move',[names[0]]); c.lift={}
    for cn in c.clips:
        ts,PZ=c.sample(cn); ti=acc(f4(ts),'SCALAR',1,t=0); t2=acc(f4(ts[[0,-1]]),'SCALAR',1,t=0); A=dict(name=cn,samplers=[],channels=[])
        def ch(b,path,v,ty):
            same=np.abs(v-v[0]).max()<1e-6; A['samplers'].append(dict(input=t2 if same else ti,output=acc(f4(v[[0,-1]] if same else v),ty,t=0),interpolation='LINEAR')); A['channels'].append(dict(sampler=len(A['samplers'])-1,target=dict(node=idx[b],path=path)))
        for b in names:
            q=np.array([quat(p.r.get(b,np.eye(3))) for p in PZ])
            for i in range(1,len(q)):
                if q[i]@q[i-1]<0: q[i]=-q[i]
            ch(b,'rotation',q,'VEC4')
            p0,h=c.bones[b]; o=h-(c.bones[p0][1] if p0 else 0)
            if b in tr_b: ch(b,'translation',np.array([o+p.t.get(b,0) for p in PZ]),'VEC3')
            if b in sc_b: ch(b,'scale',np.array([p.s.get(b,np.ones(3)) for p in PZ]),'VEC3')
            assert b in tr_b or not any(b in p.t for p in PZ),('位移没有登记',cn,b); assert b in sc_b or not any(b in p.s for p in PZ),('缩放没有登记',cn,b)
        D['animations'].append(A); low=[c.skin(p,P[::3],J[::3],W[::3])[:,1].min() for p in PZ[::3]]; c.lift[cn]=(min(low),max(low))
    b=io.BytesIO();im.save(b,'PNG');D['images']=[dict(bufferView=raw(b.getvalue()),mimeType='image/png',name=name)]
    while len(B)%4:B.append(0)
    D['buffers']=[dict(byteLength=len(B))];j=json.dumps(D,separators=(',',':')).encode();j+=b' '*(-len(j)%4); return struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x4E4942)+bytes(B)
CR={}
def creature(id,zh,en,desc,themes=('动物',),**kw):
    def d(fn): assert id not in CR,id; CR[id]=dict(id=id,zh=zh,en=en,desc=desc,themes=list(themes),fn=fn,kw=kw); return fn
    return d
def paint(m,fn):
    """按面中心和法线改颜色：fn(中心,法线,原色)"""
    o=[]
    for f,c in zip(m.f,m.c if isinstance(m.c,list) else [m.c]*len(m.f)):
        p=m.v[list(f)]; n=np.cross(p[1]-p[0],p[2]-p[0]); L=np.linalg.norm(n); o.append(fn(p.mean(0),n/L if L>1e-12 else n,c))
    m.c=o; return m
