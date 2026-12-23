"""蔬果建模工具：旋转体 / 管 / 叶片 / 薄片 + 贴图绘制 + GLB 导出。单位厘米，导出为米，Y 朝上。"""
import numpy as np, math, json, struct, io
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
from PIL import Image
PI=np.pi; TAU=2*PI
V=lambda *a: np.array(a,float)
def hx(h): return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def st(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def mix(a,b,m):
    a=hx(a) if isinstance(a,str) else a; b=hx(b) if isinstance(b,str) else b; return a+(b-a)*np.asarray(m)[...,None]
def grad(x,stops):
    xs=[s[0] for s in stops]; c=np.array([hx(s[1]) for s in stops]); return np.stack([np.interp(x,xs,c[:,k]) for k in range(3)],-1)
def noise(P,f=1.,seed=0,n=14):
    r=np.random.default_rng(seed); k=r.normal(size=(n,3)); k/=np.linalg.norm(k,axis=1,keepdims=True); k*=r.uniform(.6,1.5,(n,1))*f; ph=r.uniform(0,TAU,n)
    return sum(np.sin(P@k[i]+ph[i]) for i in range(n))/math.sqrt(n/2)
def fib(n,jit=0,seed=1):
    r=np.random.default_rng(seed); i=np.arange(n)+.5; y=1-2*i/n; a=i*PI*(3-5**.5); return np.stack([a%TAU,(1-y)/2],1)+r.normal(size=(n,2))*jit
class Rev:
    """绕 Y 轴的旋转体。prof: [(半径,高度)] 从下到上; disp(T,S) 半径倍率增量; dy(T,S) 高度增量; warp(P) 整体变形"""
    def __init__(s,prof,disp=None,dy=None,warp=None,smooth=True):
        p=np.array(prof,float); k=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; k/=k[-1]; F=CubicSpline if smooth else PchipInterpolator
        s.r,s.y=F(k,p[:,0]),F(k,p[:,1]); s.disp,s.dy,s.warp=disp,dy,warp
    def __call__(s,T,S):
        T,S=np.broadcast_arrays(np.asarray(T,float),np.asarray(S,float)); r=np.maximum(s.r(S),0)*(1+(s.disp(T,S) if s.disp else 0)); y=s.y(S)+(s.dy(T,S) if s.dy else 0)
        P=np.stack([r*np.sin(T),y,r*np.cos(T)],-1); return s.warp(P) if s.warp else P
def egg(R,H,a=1.,b=1.,n=40,p=.5):
    """椭球类轮廓。a>1 下端更尖, b>1 上端更尖"""
    t=(1-np.cos(np.linspace(0,PI,n)))/2; r=(t**(p*a))*((1-t)**(p*b)); return np.stack([r/r.max()*R,t*H],1)
def bend(L,ang,ax=0):
    def f(P):
        R=L/ang; q=P.copy(); ph=(P[...,1]-L/2)/L*ang; d=R-P[...,ax]; q[...,ax]=R-d*np.cos(ph); q[...,1]=L/2+d*np.sin(ph); return q
    return f
W,H=1024,1024; BH=640; PAD=5
REG={'body':(0,0,W,BH)}; REG.update({i:(i*256,BH,256,H-BH) for i in range(4)})
class Asset:
    def __init__(s): s.tex=np.ones((H,W,3)); s.v=[];s.n=[];s.uv=[];s.f=[];s.c=0;s.info={};s.soft=set()
    def fill(s,reg,fn):
        x,y,w,h=REG[reg]; U,Vv=np.meshgrid((np.arange(w)+.5-PAD)/(w-2*PAD),(np.arange(h)+.5-PAD)/(h-2*PAD)); s.tex[y:y+h,x:x+w]=np.clip(fn(np.clip(U,0,1),np.clip(Vv,0,1)),0,1)
    def swatch(s,i,stops,fn=None): s.fill(i,lambda U,Vv:(lambda c:fn(c,U,Vv) if fn else c)(grad(Vv,stops)))
    def uvmap(s,reg,u,v): x,y,w,h=REG[reg]; return np.stack([(x+PAD+u*(w-2*PAD))/W,(y+PAD+v*(h-2*PAD))/H],-1)
    def add(s,v,f,uv,xf=None):
        v=np.asarray(v,float); f=np.asarray(f); v=xf(v) if xf else v
        _,iv=np.unique(np.round(v,5),axis=0,return_inverse=True); iv=iv.ravel(); a,b,c=(v[f[:,i]] for i in range(3)); fn=np.cross(b-a,c-a); g=np.zeros((iv.max()+1,3))
        ok=np.linalg.norm(fn,axis=1)>1e-9; f=f[ok];fn=fn[ok]
        if np.einsum('ij,ij->i',a[ok]-v.mean(0),fn).sum()<0: f=f[:,::-1];fn=-fn
        for i in range(3): np.add.at(g,iv[f[:,i]],fn)
        n=g[iv];L=np.linalg.norm(n,axis=1,keepdims=True); n=np.where(L>1e-12,n/np.maximum(L,1e-12),[0,1,0]); s.v.append(v);s.n.append(n);s.uv.append(uv);s.f.append(f+s.c);s.c+=len(v); return v
    @staticmethod
    def grid(nu,nv): # nu 列(含接缝列) nv 行
        i,j=np.meshgrid(np.arange(nv-1),np.arange(nu-1),indexing='ij'); a=(i*nu+j).ravel(); return np.r_[np.stack([a,a+1,a+nu+1],1),np.stack([a,a+nu+1,a+nu],1)]
    def rev(s,R,seg=32,rings=24,reg='body',paint=None,xf=None,ur=(0,1),s0=0,s1=1,tag=None):
        t=np.linspace(0,1,rings); S=s0+(s1-s0)*(.55*t+.45*(1-np.cos(PI*t))/2); T=np.linspace(0,TAU,seg+1); TT,SS=np.meshgrid(T,S); P=R(TT,SS)
        if paint: s.fill(reg,lambda U,Vv:paint(R(U*TAU,s0+(1-Vv)*(s1-s0)),U*TAU,s0+(1-Vv)*(s1-s0)))
        uv=s.uvmap(reg,ur[0]+(ur[1]-ur[0])*TT/TAU,1-(SS-s0)/(s1-s0)); v=s.add(P.reshape(-1,3),s.grid(seg+1,rings),uv.reshape(-1,2),xf)
        if tag: s.info[tag]=np.ptp(v,0)
        return v
    def tube(s,P,rb,rn=None,reg=0,N=(0,0,1),seg=8,n=10,vr=(0,1),xf=None,power=1.):
        P=np.array(P,float); k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k/=k[-1]; t=np.linspace(0,1,n); cs=CubicSpline(k,P) if len(P)>2 else PchipInterpolator(k,P); c=cs(t);T=cs(t,1);T/=np.linalg.norm(T,axis=1,keepdims=True)
        g=lambda r:PchipInterpolator(np.linspace(0,1,len(r)),np.array(r,float))(t); rn=rb if rn is None else rn; rb,rn=g(rb),g(rn)
        N=np.broadcast_to(np.array(N,float),c.shape); B=np.cross(T,N);B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-9;M=np.cross(B,T); th=np.linspace(0,TAU,seg+1); cc,ss=np.cos(th),np.sin(th); ss=np.sign(ss)*abs(ss)**power
        v=(c[:,None]+rb[:,None,None]*cc[None,:,None]*B[:,None]+rn[:,None,None]*ss[None,:,None]*M[:,None]).reshape(-1,3); vv=vr[0]+(vr[1]-vr[0])*np.repeat(t,seg+1); uu=np.tile(.5+.49*cc,n)
        f=s.grid(seg+1,n); m=len(v); v=np.r_[v,c[:1],c[-1:]]; uu=np.r_[uu,.5,.5];vv=np.r_[vv,vr[0],vr[1]]; j=np.arange(seg); f=np.r_[f,np.stack([np.full(seg,m),j+1,j],1),np.stack([np.full(seg,m+1),(n-1)*(seg+1)+j,(n-1)*(seg+1)+j+1],1)]
        return s.add(v,f,s.uvmap(reg,uu,vv),xf)
    def sheet(s,fn,nu,nv,thick,reg=0,xf=None):
        """fn(U,V)->P 曲面, 加厚成封闭薄片; V=0 叶根"""
        U,Vv=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); P=fn(U,Vv); du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
        e=np.minimum(np.minimum(U,1-U)*6,np.minimum(Vv*8,(1-Vv)*6)).clip(.15,1)[...,None]; a=(P+n*thick/2*e).reshape(-1,3); b=(P-n*thick/2*e).reshape(-1,3); g=s.grid(nu,nv); m=nu*nv; f=[g,g[:,::-1]+m]
        rim=np.r_[np.arange(nu),np.arange(1,nv)*nu+nu-1,(nv-1)*nu+np.arange(nu-2,-1,-1),np.arange(nv-2,0,-1)*nu]; q=np.roll(rim,-1); f+=[np.stack([rim,rim+m,q+m],1),np.stack([rim,q+m,q],1)]; uv=s.uvmap(reg,U,Vv).reshape(-1,2)
        f=np.concatenate(f); v=np.r_[a,b]
        # 边缘朝向按体积统一
        x=v[f]; vol=np.einsum('ij,ij->i',x[:,0],np.cross(x[:,1],x[:,2])); 
        return s.add2(v,f,np.r_[uv,uv],xf,len(g))
    def add2(s,v,f,uv,xf,ng):
        v=xf(v) if xf else v; k=len(v)//2; mid=(v[:k]+v[k:])/2; a,b,c=(v[f[:,i]] for i in range(3)); fn=np.cross(b-a,c-a); cen=(a+b+c)/3
        ref=v.copy(); ref[:k]-=mid;ref[k:]-=mid; r=(ref[f[:,0]]+ref[f[:,1]]+ref[f[:,2]]); fl=np.einsum('ij,ij->i',fn,r); 
        if fl[:ng].sum()<0: f[:2*ng]=f[:2*ng,::-1]
        # 侧边: 法线应背离薄片中心
        side=slice(2*ng,None); ctr=mid.mean(0); d=np.einsum('ij,ij->i',fn[side],cen[side]-ctr); 
        if d.sum()<0: f[side]=f[side][:,::-1]
        a,b,c=(v[f[:,i]] for i in range(3)); fn=np.cross(b-a,c-a); g=np.zeros_like(v)
        for i in range(3): np.add.at(g,f[:2*ng,i],fn[:2*ng])
        L=np.linalg.norm(g,axis=1,keepdims=True); n=np.where(L>1e-12,g/np.maximum(L,1e-12),[0,1,0]); s.v.append(v);s.n.append(n);s.uv.append(uv);s.f.append(f+s.c);s.c+=len(v); return v
    def done(s,lay=False,tilt=0,out=None,name='X',q=93,sc=1):
        v,n,uv,f=(np.concatenate(x) for x in(s.v,s.n,s.uv,s.f)); v=v*sc; s.info={k:x*sc for k,x in s.info.items()}
        def rot(M): return v@M.T,n@M.T
        if lay: v,n=rot(np.array([[0,1,0],[-1,0,0],[0,0,1.]]))
        if tilt: a=math.radians(tilt); v,n=rot(np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]))
        lo,hi=v.min(0),v.max(0); v=v-V((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2); d=hi-lo; s.parts=np.split(v*.01,np.cumsum([len(x) for x in s.v])[:-1]); s.part_f=[f-c for f,c in zip(s.f,np.r_[0,np.cumsum([len(x) for x in s.v])[:-1]])]; o=(np.prod(d)**(1/3)*.0085) if out is None else out; s.dims=d; s.tris=len(f)
        im=Image.fromarray((s.tex*255+.5).astype(np.uint8)); b=io.BytesIO(); im.save(b,'JPEG',quality=q,subsampling=0); s.jpg=b.getvalue()
        return glb(name,v*.01,n,uv,f,(v+n*o)*.01,s.jpg)
def glb(name,v,n,uv,f,vo,jpg):
    B=bytearray(); J=dict(asset=dict(version='2.0',generator='3d-resources produce'),scene=0,scenes=[dict(nodes=[0,1])],bufferViews=[],accessors=[],extensionsUsed=['KHR_materials_unlit'],
      samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0)],
      materials=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75)),dict(name=name+'_Outline',pbrMetallicRoughness=dict(baseColorFactor=[.045,.014,.010,1],metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))])
    def raw(b,**k):
        while len(B)%4:B.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),**k)); B.extend(b); return len(J['bufferViews'])-1
    def acc(a,ty,dt,ct,mm=0,t=34962):
        a=np.asarray(a,dt); d=dict(bufferView=raw(a.tobytes(),target=t),componentType=ct,count=len(a),type=ty)
        if mm: d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        J['accessors'].append(d); return len(J['accessors'])-1
    nn=acc(n,'VEC3','<f4',5126); tt=acc(uv,'VEC2','<f4',5126); small=len(v)<65535; ix=lambda f:acc(f.reshape(-1),'SCALAR','<u2' if small else '<u4',5123 if small else 5125,t=34963)
    J['meshes']=[dict(name=name,primitives=[dict(attributes=dict(POSITION=acc(v,'VEC3','<f4',5126,1),NORMAL=nn,TEXCOORD_0=tt),indices=ix(f),material=0)]),
      dict(name=name+'_Outline',primitives=[dict(attributes=dict(POSITION=acc(vo,'VEC3','<f4',5126,1),NORMAL=nn),indices=ix(f[:,::-1]),material=1)])]
    J['nodes']=[dict(name=name,mesh=0),dict(name=name+'_Outline',mesh=1)]; J['images']=[dict(bufferView=raw(jpg),mimeType='image/jpeg',name=name)]
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    return struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B)
# ---------- 贴图小工具
def dots(P,pts,r,soft=.35):
    d,i=cKDTree(pts).query(P.reshape(-1,3),workers=-1); d=d.reshape(P.shape[:-1]); return 1-st(r*(1-soft),r*(1+soft),d),i.reshape(P.shape[:-1])
def gloss(c,P,R,T0,Sa,Sb,r,k=.55,col='#ffffff'):
    a,b=(R(np.array(T0),np.array(x)) for x in(Sa,Sb)); ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab+1e-9),0,1); d=np.linalg.norm(P-a-t[...,None]*ab,axis=-1); return mix(c,col,(1-st(r*.55,r*1.2,d))*k)
def leafpaint(dark,mid,light,veins=6):
    def f(U,Vv):
        x=abs(U-.5)*2; c=mix(mix(hx(mid)+0*U[...,None],light,st(.2,1,Vv)*.5),dark,(1-Vv)*.35); vn=abs(((Vv*veins-x*1.3)%1)-.5); c=mix(c,light,(1-st(.03,.09,vn))*.45*st(.05,.2,x)); return mix(c,light,(1-st(.05,.13,x))*.8)
    return f
def stem(a,h0,h,r,reg=1,lean=.3,flare=1.5,seg=8,n=8,z=0): return a.tube([(0,h0,z),(lean*.3,h0+h*.5,z),(lean,h0+h,z)],[r*flare,r,r*.9,r*1.15],reg=reg,seg=seg,n=n)
def leaf(a,base,dr,L,wd,reg=2,up=.4,droop=.5,th=.06,n=9,seg=8,N=None,wp=(.12,.75,1,.72,.06)):
    d=np.array(dr,float);d/=np.linalg.norm(d); b=np.array(base,float); u=V(0,1,0); P=[b,b+d*L*.35+u*up*L*.35,b+d*L*.7+u*(up*.55)*L*.6,b+d*L+u*(up-droop)*L*.6]; N=np.cross(np.cross(d,u),d) if N is None else N
    a.soft.add(len(a.v)); return a.tube(P,[wd*x for x in wp],[th*x for x in(1,1,1,.8,.3)],reg=reg,N=N,seg=seg,n=n)
