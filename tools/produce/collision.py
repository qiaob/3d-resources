"""给模型生成碰撞体：低面数凸包，写成 <名称>_Collision.glb。需要 pip install coacd numpy scipy
用法：python collision.py                 全部蔬果和道具
      python collision.py apple mug       只做指定的
规则：细叶、须根、细果柄不算进碰撞；弯曲或分叉的拆成多个凸包；整把的叶菜按整体算。"""
import sys,json,struct,coacd
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.spatial import ConvexHull
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
WHOLE={'spinach','celery','bok-choy','lettuce','scallion','pineapple'}  # 叶子也算进去
ONE={'pea','lotus-root','brussels-sprout','spinach','lettuce','grapes','raspberry','blackberry','mulberry','blueberry','bok-choy','cauliflower','artichoke','jackfruit','durian','dragon-fruit','pineapple','napa-cabbage','cabbage','lychee','rambutan','asparagus','green-bean','bamboo-shoot'}  # 直接用一个凸包
def fib(n):
    i=np.arange(n)+.5; z=1-2*i/n; t=i*2.399963; r=np.sqrt(1-z*z); return np.r_[np.stack([r*np.cos(t),z,r*np.sin(t)],1),np.eye(3),-np.eye(3)]
def hull(P,n=42):
    """从真实顶点里挑出各方向最外侧的点做凸包，凸包不会超出模型，六个轴向的尺寸和模型一致"""
    Q=P-P.mean(0); s=np.maximum(np.ptp(Q,0),1e-9); D=fib(n); I=np.unique(np.argmax((Q/s)@D.T,0)); q=P[I]
    try: h=ConvexHull(q)
    except Exception: h=ConvexHull(q,qhull_options='QJ')
    k=np.unique(h.simplices); m=np.full(len(q),-1); m[k]=np.arange(len(k)); v=q[k]; f=m[h.simplices]; a,b,c=(v[f[:,i]] for i in range(3)); fl=np.einsum('ij,ij->i',np.cross(b-a,c-a),(a+b+c)/3-v.mean(0))<0; f[fl]=f[fl][:,::-1]; return v,f,h.volume
def glb(name,H):
    B=bytearray(); J=dict(asset=dict(version='2.0',generator='3d-resources collision'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,children=list(range(1,len(H)+1)))],meshes=[],accessors=[],bufferViews=[])
    def acc(x,ty,ct,t,**k):
        while len(B)%4:B.append(0)
        b=x.tobytes(); J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),target=t)); B.extend(b); J['accessors'].append(dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(x),type=ty,**k)); return len(J['accessors'])-1
    for i,(v,f,_) in enumerate(H):
        v=v.astype('<f4'); n=v-v.mean(0); n/=np.linalg.norm(n,axis=1,keepdims=True); p=acc(v,'VEC3',5126,34962,min=v.min(0).tolist(),max=v.max(0).tolist()); nn=acc(n.astype('<f4'),'VEC3',5126,34962); ix=acc(f.reshape(-1).astype('<u2'),'SCALAR',5123,34963)
        J['meshes'].append(dict(name=f'COL_{i:02d}',primitives=[dict(attributes=dict(POSITION=p,NORMAL=nn),indices=ix)])); J['nodes'].append(dict(name=f'COL_{i:02d}',mesh=i))
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); return struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B)
def load(path):
    """读 GLB 里除描边外的网格，返回 [(顶点,面)]，按连通块拆开"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    b=path.read_bytes(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); D=b[28+n:]; out=[]
    def rd(i): a=j['accessors'][i]; w=j['bufferViews'][a['bufferView']]; dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; c={'VEC3':3,'SCALAR':1}[a['type']]; assert 'byteStride' not in w or w['byteStride']==c*np.dtype(dt).itemsize; return np.frombuffer(D,dt,a['count']*c,w.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    for nd in j['nodes']:
        assert not any(k in nd for k in('translation','rotation','scale','matrix')),nd
        if 'mesh' not in nd or 'outline' in nd.get('name','').lower(): continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            if 'outline' in j['materials'][p.get('material',0)].get('name','').lower(): continue
            v=rd(p['attributes']['POSITION']).astype(float); f=rd(p['indices']).reshape(-1,3).astype(int); u,iv=np.unique(np.round(v,6),axis=0,return_inverse=True); f=iv.ravel()[f]; k,l=cc(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(u),)*2),directed=False)
            for q in range(k): g=f[l[f[:,0]]==q]; w,g2=np.unique(g,return_inverse=True); out.append((u[w],g2.reshape(-1,3)))
    return out
def vol(v):
    try: return ConvexHull(v).volume
    except Exception: return 0.
def solve(i,parts,allv):
    vs=np.array([vol(v) for v,_ in parts]); big=[k for k in range(len(parts)) if vs[k]>.012*vs.max()]
    if i in FULL or vs[big].sum()<.6*vs.sum(): big=list(range(len(parts)))
    small=[k for k in range(len(parts)) if vs[k]>.25*vs.max()]
    if i=='goldenberry': return [hull(parts[int(vs.argmax())][0])]  # 干萼片很软，只算果子
    P=[parts[k] for k in big]; pts=np.concatenate([v for v,_ in P]); one=vol(pts)
    if i in GROUP:
        lo,hi=allv[:,1].min(),allv[:,1].max(); up=[(v[:,1].min()+v[:,1].max())/2>lo+(hi-lo)*GROUP[i] for v,_ in P]; return [hull(np.concatenate([v for (v,_),u in zip(P,up) if u==q])) for q in(True,False)]
    if i in ONE or i in FULL or (one<1.10*vs.max() and i not in TH): return [hull(pts)]
    # 几个分开的果子各用一个凸包
    if i in SPLIT: return [hull(parts[k][0]) for k in small]
    c=np.cumsum([0]+[len(v) for v,_ in P]); V=pts*1.; F=np.concatenate([f+o for (_,f),o in zip(P,c)]); s=np.ptp(V,0).max()
    coacd.set_log_level('error'); R=coacd.run_coacd(coacd.Mesh(V/s,F),threshold=TH.get(i,.07),max_convex_hull=MAX.get(i,5),preprocess_mode='on',preprocess_resolution=60,resolution=2000,mcts_nodes=16,mcts_iterations=100,seed=1)
    return [hull(np.asarray(v)*s) for v,_ in R]
FULL={'rambutan','durian','jackfruit','asparagus','yam','cucumber','onion','garlic'}  # 刺、毛、须根撑着地面，凸包要包住它们

TAIL={'carrot','daikon'}  # 叶子撑着地面，另加一个凸包
SPLIT={'cherry','longan','loquat','kumquat','cranberry','jujube','hawthorn','shallot'}
GROUP={'broccoli':.45,'shiitake':.4,'button-mushroom':.38}  # 按部件中心高度分成上下两块
TH={'banana':.03,'red-tassel-spear':.015,'low-table':.04,'mug':.06}; MAX={'banana':3,'red-tassel-spear':4,'low-table':8,'mug':10,'shiitake':3,'corn':4,'enoki':3,'celery':3,'broccoli':4,'ginger':6}
def job(a):
    kind,i=a
    if kind=='props': d=ROOT/'game/props'/i; src=next(p for p in (d/'model').glob('*.glb') if '_Collision' not in p.name); parts=load(src); n=src.stem; allv=np.concatenate([v for v,_ in parts])
    else:
        import build; A,_=build.make(i); n=build.camel(i); d=ROOT/'game'/kind/i; allv=np.concatenate(A.parts); parts=[(v,f) for k,(v,f) in enumerate(zip(A.parts,A.part_f)) if i in WHOLE or k not in A.soft]
    H=solve(i,parts,allv)
    if i in TAIL: k=int(np.argmax([vol(v) for v in A.parts])); H.append(hull(np.concatenate([v for q,v in enumerate(A.parts) if q!=k])))
    lo,hi=allv.min(0),allv.max(0); H=[(np.clip(v,lo,hi),f,q) for v,f,q in H]; (d/'model').mkdir(parents=True,exist_ok=True); (d/'model'/f'{n}_Collision.glb').write_bytes(glb(n+'_Collision',H)); lo=min(h[0][:,1].min() for h in H); return i,len(H),sum(len(h[1]) for h in H),lo/np.ptp(allv[:,1])
if __name__=='__main__':
    import build
    jobs=[('fruits',i) for i in build.F]+[('vegetables',i) for i in build.G]+[('props',p.name) for p in sorted((ROOT/'game/props').iterdir()) if (p/'model').is_dir()]
    if sys.argv[1:]: jobs=[j for j in jobs if j[1] in sys.argv[1:]]
    with ProcessPoolExecutor(2) as ex:
        for i,n,t,g in ex.map(job,jobs): print(f'{i:22s} {n:2d} 个凸包 {t:4d} 面  底部离地 {g*100:.1f}%',flush=True)
