import bpy
import re,sys,json,struct,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=open('build.py').read().rsplit('\nif __name__',1)[0]
s=s.replace("TILE=dict(stone=4,stone_dark=4,trim=4,roof=3,rock=9,grass=6,paving=4)","TILE=dict(stone=5,stone_dark=4,trim=4,roof=4,rock=11,grass=7,paving=5)")
# painted window already has its bars; doors, banners and lamps get their own art
s=s.replace("    P.box(f(0,0,.08)[:2],pos[2],.1,.09,h*.96,'trim',a)\n","")
s=s.replace("2.6,4.6,.4,'wood')","2.6,4.6,.4,'door')")
s=s.replace("(x-.55,-27.75,8.4)],(0,-1,0),'flag')","(x-.55,-27.75,8.4)],(0,-1,0),'banner')")
s=s.replace("P.box(c,1.95,.5,.5,.7,'glass')","P.box(c,1.95,.5,.5,.7,'lamp')")
s=s.replace("P.poly([A[i] for i in tri],(0,-1,0),'flag')","P.poly([A[i] for i in tri],(0,-1,0),'flag'); P.poly([A[i] for i in tri],(0,1,0),'flag')")
exec(s)
from skin import CELL
_raw=Part.raw; TREE=[1]; _tree=tree
def tree(P,c,h,s): TREE[0]=h; _tree(P,c,h,s)
def raw(S,P,N,U,mat):
    if mat in CELL:
        U=np.array(U,float); lo,hi=U.min(0),U.max(0); d=np.where(hi-lo<1e-6,1,hi-lo); q=np.where(hi-lo<1e-6,.5,(U-lo)/d)
        if mat=='gold': q[:,1]=[.5+.42*float(n[2]/np.linalg.norm(n)) for n in N]
        if mat=='leaf': q[:,1]=np.clip([p[2]/TREE[0]*1.05-.12 for p in P],.02,.98)
        x,y,w,h=CELL[mat]; g=4; U=[((x+g+a*(w-2*g))/1024,-(y+g+(1-b)*(h-2*g))/1024) for a,b in q]; mat='props'
    _raw(S,P,N,U,'wall' if mat=='stone_dark' else mat)
Part.raw=raw
def ao(D):
    V=[];T=[]
    for d in D.values(): b=len(V);V+=[Vector(p) for p in d[0]];T+=[(a+b,c+b,e+b) for a,c,e in d[3]]
    bvh=BVHTree.FromPolygons(V,T); r=np.random.default_rng(1); out={}
    n=28; k=np.arange(n)+.5; ph=k*2.39996; ct=np.sqrt(1-k/n); st=np.sqrt(k/n); H=np.c_[st*np.cos(ph),st*np.sin(ph),ct]
    for m,(P,N,U,I,_) in D.items():
        P=np.array(P);N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True)
        cen=np.zeros_like(P);cnt=np.zeros(len(P))
        for t in I:
            c=P[list(t)].mean(0)
            for i in t: cen[i]+=c;cnt[i]+=1
        cen/=np.maximum(cnt,1)[:,None]; a=np.ones(len(P)); cache={}
        for i in range(len(P)):
            key=tuple(np.round(np.r_[P[i],N[i],cen[i]],2))
            if key in cache: a[i]=cache[key];continue
            nn=N[i]; t=np.cross(nn,[0,0,1] if abs(nn[2])<.9 else [1,0,0]); t/=np.linalg.norm(t); b=np.cross(nn,t)
            dv=cen[i]-P[i]; L=np.linalg.norm(dv); o=Vector(P[i]+dv/max(L,1e-6)*min(.35,L*.4)+nn*.06); occ=0;back=0
            for h in H:
                w=Vector(t*h[0]+b*h[1]+nn*h[2]); q=bvh.ray_cast(o,w,9)
                if q[0] is not None:
                    if q[1].dot(w)>0: back+=1
                    else: occ+=1-(q[3]/9)**.7
            v=.80 if back>n*.35 else 1-.75*occ/(n-back+1e-6); cache[key]=a[i]=v
        out[m]=a
    return out
def color(m,P,N,a):
    P=np.array(P);z=P[:,2]; lo=np.array([.50,.44,.66]); a=np.clip(a,.12,1)[:,None]; c=lo*(1-a)*.95+a   # cool painted shadows
    if m in('stone','wall'): h=np.clip(z/34,0,1)[:,None]; c=c*(np.array([.86,.82,.95])*(1-h)+np.array([1,.99,.96])*h)
    if m=='rock': h=np.clip((z+18)/18,0,1)[:,None]; c=c*(np.array([.55,.55,.80])*(1-h)+h)
    return np.clip(c,0,1)
MATS=dict(stone='stone',wall='wall',roof='roof',props='props',paving='paving',grass='grass',rock='rock')
def write(path,nodes):
    B=bytearray(); J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],images=[],textures=[],materials=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
    def view(b,t=None):
        while len(B)%4:B.append(0)
        d=dict(buffer=0,byteOffset=len(B),byteLength=len(b)); d.update(dict(target=t) if t else {}); B.extend(b);J['bufferViews'].append(d);return len(J['bufferViews'])-1
    def tex(n): J['images'].append(dict(name='tex_'+n,mimeType='image/png',bufferView=view(open(f'm/tex_{n}.png','rb').read())));J['textures'].append(dict(source=len(J['images'])-1,sampler=0));return dict(index=len(J['textures'])-1)
    def acc(a,ct,ty,t,mm=False,norm=False):
        d=dict(bufferView=view(a.tobytes(),t),componentType=ct,count=len(a),type=ty)
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        if norm:d['normalized']=True
        J['accessors'].append(d);return len(J['accessors'])-1
    mi={};tr=vt=0
    for k,t in MATS.items():
        m=dict(name='M_'+k,pbrMetallicRoughness=dict(baseColorTexture=tex(t),metallicFactor=0,roughnessFactor=.6 if k=='roof' else .85))
        if k=='props': m['emissiveTexture']=tex('props_emissive');m['emissiveFactor']=[.6,.6,.6]
        mi[k]=len(J['materials']);J['materials'].append(m)
    for name,D in nodes:
        pr=[]
        for m,(P,N,U,I,C) in D.items():
            P=np.array(P)[:,[0,2,1]]*[1,1,-1];N=np.array(N)[:,[0,2,1]]*[1,1,-1];N=N/np.linalg.norm(N,axis=1,keepdims=True);U=np.array(U)*[1,-1]
            K,inv=np.unique(np.round(np.hstack([P,N,U,np.round(C*255)]),4),axis=0,return_inverse=True);I=inv.reshape(-1)[np.array(I)]
            assert len(K)<65535
            n=K[:,3:6]/np.linalg.norm(K[:,3:6],axis=1,keepdims=True); c=np.c_[K[:,8:11],np.full(len(K),255)].astype('u1')
            pr.append(dict(material=mi[m],indices=acc(I.astype('<u2').ravel(),5123,'SCALAR',34963),attributes=dict(POSITION=acc(K[:,:3].astype('<f4'),5126,'VEC3',34962,True),NORMAL=acc(n.astype('<f4'),5126,'VEC3',34962),TEXCOORD_0=acc(K[:,6:8].astype('<f4'),5126,'VEC2',34962),COLOR_0=acc(c,5121,'VEC4',34962,False,True))))
            tr+=len(I);vt+=len(K)
        J['meshes'].append(dict(name=name,primitives=pr));J['nodes'].append(dict(name=name,mesh=len(J['meshes'])-1));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)
    print(path,'tris',tr,'verts',vt,'drawcalls',sum(len(m['primitives']) for m in J['meshes']))
for LOD in(0,1):
    build(); D={}
    for p in parts.values():
        for m,d in p.d.items():
            e=D.setdefault(m,[[],[],[],[],0]);b=e[4];e[0]+=d[0];e[1]+=d[1];e[2]+=d[2];e[3]+=[(x+b,y+b,z+b) for x,y,z in d[3]];e[4]+=d[4]
    A=ao(D); G={m:(d[0],d[1],d[2],d[3],color(m,d[0],d[1],A[m])) for m,d in D.items()}
    for m in('grass','paving'): 
        if m=='grass': G[m]=G[m][:4]+(np.ones((len(G[m][0]),3)),)
    write(f'out/mobile_LOD{LOD}.glb',[('Castle',{m:G[m] for m in('stone','wall','roof','props','paving')}),('Terrain',{m:G[m] for m in('grass','rock')})])
