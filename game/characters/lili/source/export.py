import json,struct,os,numpy as np
from anim import *
import tex; tex.strips()
class G:
    def __init__(g): g.b=bytearray(); g.j=dict(asset=dict(version='2.0',generator='Lili builder'),scene=0,bufferViews=[],accessors=[],extensionsUsed=['KHR_materials_unlit'])
    def raw(g,b,**k):
        while len(g.b)%4:g.b.append(0)
        g.j['bufferViews'].append(dict(buffer=0,byteOffset=len(g.b),byteLength=len(b),**k)); g.b+=b; return len(g.j['bufferViews'])-1
    def acc(g,a,ty,ct=5126,mm=False,**k):
        a=np.asarray(a,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ct]); d=dict(bufferView=g.raw(a.tobytes(),**k),componentType=ct,count=len(a),type=ty)
        if mm: d['min']=np.atleast_1d(a.min(0)).tolist();d['max']=np.atleast_1d(a.max(0)).tolist()
        g.j['accessors'].append(d); return len(g.j['accessors'])-1
    def mats(g,face=True):
        im=[('body.png','Body')]+([('face.png','Face')] if face else [])
        g.j['images']=[dict(bufferView=g.raw(open(f,'rb').read()),mimeType='image/png',name=n) for f,n in im]; g.j['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]; g.j['textures']=[dict(source=i,sampler=0) for i in range(len(im))]
        pb=lambda i:dict(baseColorTexture=dict(index=i),metallicFactor=0,roughnessFactor=.9)
        g.j['materials']=[dict(name='Lili_Body',pbrMetallicRoughness=pb(0)),dict(name='Lili_Outline',pbrMetallicRoughness=dict(baseColorFactor=[.045,.014,.010,1],metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))]+([dict(name='Lili_Face',alphaMode='BLEND',pbrMetallicRoughness=pb(1))] if face else [])
    def mesh(g,m,name,mat,skin=True,off=0):
        at=dict(POSITION=g.acc(m.v-off,'VEC3',mm=True,target=34962),NORMAL=g.acc(m.nrm,'VEC3',target=34962),TEXCOORD_0=g.acc(m.uv,'VEC2',target=34962))
        if skin:
            o=np.argsort(-m.w,1)[:,:4];w=np.take_along_axis(m.w,o,1);w/=w.sum(1,keepdims=True); o=np.where(w>0,o,0); at.update(JOINTS_0=g.acc(o,'VEC4',5121,target=34962),WEIGHTS_0=g.acc(w,'VEC4',target=34962))
        g.j.setdefault('meshes',[]).append(dict(name=name,primitives=[dict(attributes=at,indices=g.acc(m.f.reshape(-1),'SCALAR',5125,target=34963),material=mat)])); return len(g.j['meshes'])-1
    def save(g,fn):
        while len(g.b)%4:g.b.append(0)
        g.j['buffers']=[dict(byteLength=len(g.b))]; j=json.dumps(g.j,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
        open(fn,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(g.b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(g.b),0x004E4942)+g.b); print(fn,os.path.getsize(fn)//1024,'KB')
def main(baobox=False):
    LIFT=.4695 if baobox else 0
    if baobox: import anim; anim.JH=.10
    A=bake()
    if baobox:
        for k,z in(('Table_Drink',-.30),('Table_Nap',-.30),('Sleep',-.12)): A[k][2][:,0,2]+=z
    for k,v in RES.items():
        if k!='_' and max(v)>.004: print('够不到',k,round(max(v),3))
    B,O,F,PR,PO=MESH; g=G();g.mats(); n=len(NAMES); nodes=[]
    for i,b in enumerate(NAMES):
        d=dict(name=b,translation=LOC[i].tolist()); ch=[j for j in range(n) if PAR[j]==i]
        if ch:d['children']=ch
        if b in HIDE:d['scale']=[.001]*3
        nodes.append(d)
    g.j['nodes']=nodes; ibm=np.tile(np.eye(4),(n,1,1)); ibm[:,3,:3]=-POS
    for i,b in enumerate(NAMES):
        if b.startswith(('Prop_','Spear_')): ibm[i,3,1]-=LIFT
    if baobox: PR.v=PR.v+[0,LIFT,0]; PO.v=PO.v+[0,LIFT,0]
    g.j['skins']=[dict(name='Lili_Armature',joints=list(range(n)),skeleton=0,inverseBindMatrices=g.acc(ibm.reshape(n,16),'MAT4'))]
    top=[0]
    for m,nm,mt in((B,'Body',0),(O,'Body_Outline',1),(F,'Face',2),(PR,'Props',0),(PO,'Props_Outline',1)): nodes.append(dict(name=nm,mesh=g.mesh(m,nm,mt),skin=0)); top.append(len(nodes)-1)
    g.j['nodes'].append(dict(name='Lili',children=top)); g.j['scenes']=[dict(nodes=[len(nodes)-1])]; an=[]
    mov=(['Root'] if baobox else [])+['Hips','Brow_L','Brow_R']+[x for x in NAMES if x.startswith('Prop_')]; scl=[x for x in NAMES if x.startswith(('Eye_','Mouth_','Prop_'))]
    for nm,(t,q,T,S,loop) in A.items():
        ti=g.acc(t,'SCALAR',mm=True); sa=[];ch=[]
        def tr(i,path,a,ty):
            c=a if np.ptp(a,0).max()>1e-6 else a[[0,-1]]; tt=ti if len(c)==len(a) else tr2
            sa.append(dict(input=tt,output=g.acc(c,ty),interpolation='STEP' if path=='scale' and not baobox else 'LINEAR')); ch.append(dict(sampler=len(sa)-1,target=dict(node=i,path=path)))
        tr2=g.acc(t[[0,-1]],'SCALAR',mm=True)
        for i,b in enumerate(NAMES):
            tr(i,'rotation',q[:,i],'VEC4')
            if b in mov: tr(i,'translation',T[:,i],'VEC3')
            if b in scl: tr(i,'scale',S[:,i],'VEC3')
        an.append(dict(name=nm,samplers=sa,channels=ch,extras=dict(loop=bool(loop))))
    g.j['animations']=an; os.makedirs('out/props',exist_ok=True)
    if baobox: os.makedirs('baobox/lili',exist_ok=True); return g.save('baobox/lili/model.glb')
    g.save('out/Lili.glb')
    for p in('Table','Cup','Spear','Cushion','Acorn'):
        h=G();h.mats(False); ids=[]
        for m,nm,mt in((PR,p,0),(PO,p+'_Outline',1)):
            js=[IDX['Prop_'+p]]+([IDX['Spear_Tassel1'],IDX['Spear_Tassel2']] if p=='Spear' else []); k=m.w[:,js].sum(1)>.5; mp=np.cumsum(k)-1; s=Mesh(); s.v=m.v[k];s.nrm=m.nrm[k];s.uv=m.uv[k];s.f=mp[m.f[k[m.f].all(1)]]; ids.append(dict(name=nm,mesh=h.mesh(s,nm,mt,False)))
        h.j['nodes']=ids;h.j['scenes']=[dict(nodes=[0,1])];h.save(f'out/props/{p}.glb')
    print('tris',len(B.f),len(F.f),len(PR.f),'bones',n)
import sys; main('baobox' in sys.argv)
