"""导出 GLB：每个连杆一个节点（原点在关节上），按材质分网格；可带动画。节点名 = 连杆名"""
import json,struct,numpy as np
import robot as B
def arrays(m,off,crease=32):
    """按折角拆法线：小于阈值的边平滑"""
    g=m.to_mesh(); v=np.asarray(g.vert_properties,float)[:,:3]; f=np.asarray(g.tri_verts,int); p=v[f]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); a=np.linalg.norm(fn,axis=1); k=a>1e-7; f,fn,a=f[k],fn[k],a[k]; un=fn/a[:,None]
    import scipy.sparse as sp
    n=len(f); c=np.arange(3*n); vi=f.ravel(); o=np.argsort(vi,kind='stable'); vs=vi[o]; st=np.r_[0,np.flatnonzero(np.diff(vs))+1,len(vs)]
    N=np.zeros((3*n,3)); ct=np.cos(np.radians(crease))
    for s,e in zip(st,st[1:]):
        id_=o[s:e]; fi=id_//3; u=un[fi]; w=(u@u.T>ct)*a[fi][None]; N[id_]=w@u
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    V=v[vi]-off; q=np.round(np.c_[V,N],3); uq,inv=np.unique(q,axis=0,return_inverse=True)
    return uq[:,:3].astype('f4'),uq[:,3:].astype('f4'),inv.reshape(-1).astype('u4')
class GLB:
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='xiake'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[],materials=[],animations=[]); s.m={}
    def acc(s,a,t,target=None,mm=False):
        while len(s.b)%4: s.b.append(0)
        a=np.ascontiguousarray(a); bv=dict(buffer=0,byteOffset=len(s.b),byteLength=a.nbytes); 
        if target: bv['target']=target
        s.b+=a.tobytes(); s.j['bufferViews'].append(bv); d=dict(bufferView=len(s.j['bufferViews'])-1,componentType={'f':5126,'u':5125}[a.dtype.kind],count=len(a),type=t)
        if mm: x=a.reshape(len(a),-1); d['min']=x.min(0).tolist(); d['max']=x.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def mat(s,n):
        if n not in s.m:
            h,mt,r=B.MAT[n]; c=[(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)]; d=dict(name=n,pbrMetallicRoughness=dict(baseColorFactor=c+[1],metallicFactor=mt,roughnessFactor=r))
            if n=='glow': d['emissiveFactor']=[.25,.85,1]
            s.j['materials'].append(d); s.m[n]=len(s.j['materials'])-1
        return s.m[n]
    def node(s,**k): s.j['nodes'].append(k); return len(s.j['nodes'])-1
    def mesh(s,name,mm,off):
        pr=[]
        for mt,ms in mm.items():
            pp=[arrays(m,off) for m in ms if not m.is_empty()]
            if not pp: continue
            V=np.concatenate([p[0] for p in pp]); N=np.concatenate([p[1] for p in pp]); k=0; I=[]
            for p in pp: I.append(p[2]+k); k+=len(p[0])
            pr.append(dict(attributes=dict(POSITION=s.acc(V/1000,'VEC3',34962,True),NORMAL=s.acc(N,'VEC3',34962)),indices=s.acc(np.concatenate(I).astype('u4'),'SCALAR',34963),material=s.mat(mt)))
        s.j['meshes'].append(dict(name='m-'+name,primitives=pr)); return len(s.j['meshes'])-1
    def anim(s,name,t,ch):
        """ch: [(节点, 'rotation'|'translation'|'scale', 数组)]"""
        ti=s.acc(np.array(t,'f4'),'SCALAR',mm=True); s.sh=getattr(s,'sh',{}); a=dict(name=name,samplers=[],channels=[])
        for n,p,v in ch: a['samplers'].append(dict(input=ti,output=s.out(v,p),interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=n,path=p)))
        s.j['animations'].append(a)
    def out(s,v,p):
        k=(id(v),p)
        if k not in s.sh: s.sh[k]=(s.acc(np.array(v,'f4'),'VEC4' if p=='rotation' else 'VEC3'),v)
        return s.sh[k][0]
    def save(s,f):
        s.j['buffers']=[dict(byteLength=len(s.b))]
        if not s.j['animations']: del s.j['animations']
        j=json.dumps(s.j,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); b=bytes(s.b)+b'\0'*(-len(s.b)%4)
        open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x004E4942)+b); return 28+len(j)+len(b)
def model(clips=None,inner=True):
    P,SO,SVS,W=B.build(); g=GLB(); I={}
    for n,p,pos,ax,lo,hi in B.JOINTS:
        o=np.array(pos,float); po=np.array(B.JD[p][2],float) if p else np.zeros(3)
        I[n]=g.node(name=n,translation=((o-po)/1000).round(6).tolist(),mesh=g.mesh(n,P.get(n,{}),o) if P.get(n) else None,children=[])
        if g.j['nodes'][-1]['mesh'] is None: del g.j['nodes'][-1]['mesh']
        if p: g.j['nodes'][I[p]]['children'].append(I[n])
        else: g.j['scenes'][0]['nodes'].append(I[n])
        ex=[]
        if n in SO: ex.append(('soft_'+n,SO[n]))
        if inner:
            d={}
            for l,b,h,k,j in SVS:
                if l==n: d.setdefault('servo',[]).append(b); d.setdefault('horn',[]).append(h)
            for l,m,s in B.ELEC:
                if l==n: d.setdefault(m,[]).append(s)
            if d: ex.append(('inner_'+n,d))
        for nm,mm in ex: c=g.node(name=nm,mesh=g.mesh(nm,mm,o)); g.j['nodes'][I[n]]['children'].append(c)
    # 兵器：右手一套；剑匣里插一对剑
    H=np.array(B.JD['Rhand'][2],float); gp=np.array([-(B.SX-B.HX),B.Y_HAND,0]); a=np.radians(B.GT)/2; q=[float(np.sin(a)),0,0,float(np.cos(a))]
    WI={}
    for k,mm in W.items():
        c=g.node(name='weapon_'+k,mesh=g.mesh('weapon_'+k,mm,np.zeros(3)),translation=((gp-H)/1000).tolist(),rotation=q); WI[k]=c; g.j['nodes'][I['Rhand']]['children'].append(c)
    for i,k in((1,'sword'),(-1,'sword')):
        s=np.sin(np.pi/4); c=g.node(name='stowed_'+('L' if i>0 else 'R'),mesh=g.j['nodes'][WI[k]]['mesh'],translation=[i*.021,(418-B.Y_W)/1000,-.074],rotation=[float(s),0,0,float(s)]); g.j['nodes'][I['torso']]['children'].append(c)
    WI['free']=g.node(name='weapon_free',mesh=g.j['nodes'][WI['staff']]['mesh']); g.j['scenes'][0]['nodes'].append(WI['free'])
    for n in g.j['nodes']:
        if not n.get('children',1): del n['children']
    return g,I,WI,(P,SO,SVS,W)
if __name__=='__main__':
    import time,pickle,motion as M; from scipy.spatial.transform import Rotation as R; t=time.time(); g,I,WI,_=model(); C=pickle.load(open('/out/clips.pkl','rb')); sf='/out/simclips.pkl'; C+=pickle.load(open(sf,'rb')) if __import__('os').path.exists(sf) else []; info=[]
    for c in C:
        ch=[(I['pelvis'],'rotation',c['PE']),(I['pelvis'],'translation',c['root']/1000)]
        for k,n in enumerate(c['names']): v=np.zeros((len(c['X']),3)); v[:,M.AX[B.JD[n][3]]]=np.radians(c['X'][:,k]); ch.append((I[n],'rotation',R.from_rotvec(v).as_quat()))
        if c.get('wpose'): ch+=[(WI['free'],'rotation',np.array([R.from_matrix(r).as_quat() for r,_ in c['wpose']])),(WI['free'],'translation',np.array([t for _,t in c['wpose']])/1000)]
        g.anim(c['name'],c['ts'],ch); c.get('sim') or g.anim(c['name']+'@real',c['rt'],ch)
        info.append(dict(name=c['name'],**(dict(sim=1,fell=bool(c['fell'])) if c.get('sim') else {}),weapon='free' if c.get('wpose') else c['wp'],loop=bool(c['loop']),t0=round(float(c['ts'][-1]),2),t1=round(float(c['rt'][-1]),2),vmax=round(c['vmax']),joint=c['vj'],hit=round(c['hitframes'],3),hits={k:round(v) for k,v in c['hits'].items()},stable=round(float((c['stab']>0).mean()),2),err=round(float(np.median(c['err'])),1) if len(c['err']) else None))
    json.dump(info,open('/out/info.json','w'),ensure_ascii=False); print('glb',g.save('/out/robot.glb')//1024,'KB %.1fs'%(time.time()-t))
