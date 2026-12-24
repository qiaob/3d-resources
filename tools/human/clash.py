"""穿模检查：手持道具有没有插进身体，左右手的道具有没有互相插进去。
用法：python clash.py [--style anime] [--pack combat,work,daily] [动作名 ...]，只列出深度超过 1.5 厘米的"""
import argparse,importlib,json,math
import numpy as np,trimesh
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
import make,bodies,pose
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; PACKS=dict(daily=('HumanDaily','acts_daily'),combat=('HumanCombat','acts_combat'),work=('HumanWork','acts_work')); F={m['id']:m['file'] for m in json.loads((ROOT/'catalog.json').read_text('utf8'))}; _m={}
def mesh(p):
    k=(p.id,p.scale)
    if k not in _m:
        q=trimesh.load(ROOT/F[p.id],force='scene'); g=[x for n,x in q.geometry.items() if 'utline' not in n]; g=trimesh.util.concatenate([x for x in q.dump() if len(x.faces)]) if g else None
        np.random.seed(1); pts,_=trimesh.sample.sample_surface(g,1400,seed=1); h=F[p.id].replace('.glb','_Collision.glb'); H=[]
        if (ROOT/h).exists():
            for x in trimesh.load(ROOT/h,force='scene').dump():
                try: c=x.convex_hull; H.append((c.face_normals.copy()*1.,(c.face_normals*c.triangles[:,0]).sum(1)))
                except Exception: pass
        _m[k]=(np.array(pts)*p.scale,[(n,d*p.scale) for n,d in H])
    return _m[k]
class Skin:
    def __init__(s,m,b):
        s.b=b; s.nb=m['nb']; s.P=np.asarray(m['P'])[:s.nb]; s.W=np.asarray(m['W'])[:s.nb]; s.N=m['names']; F0=m['F0']; tr=np.array([t for f in F0 for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))]); n=np.zeros_like(s.P); fn=np.cross(s.P[tr[:,1]]-s.P[tr[:,0]],s.P[tr[:,2]]-s.P[tr[:,0]]); [np.add.at(n,tr[:,i],fn) for i in range(3)]; s.n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12); s.dom=np.array(s.N)[s.W.argmax(1)]
    def pose(s,q,h,i):
        G={}; J=s.b.J; V=np.zeros_like(s.P); N=np.zeros_like(s.P)
        for x in s.N:
            if x not in J or x not in q: G[x]=G['head']; o=J['head'][1]; w=s.W[:,s.N.index(x)]; k=w>1e-4; V[k]+=w[k,None]*(G[x][1]+G[x][0].apply(s.P[k]-o)); N[k]+=w[k,None]*G[x][0].apply(s.n[k]); continue
            p,o=J[x]; v=np.asarray(q[x]); r=R.from_quat(v[min(i,len(v)-1)]); G[x]=(r,h[i]) if p is None else (G[p][0]*r,G[p][1]+G[p][0].apply(o-J[p][1])); w=s.W[:,s.N.index(x)]; k=w>1e-4
            if k.any(): V[k]+=w[k,None]*(G[x][1]+G[x][0].apply(s.P[k]-o)); N[k]+=w[k,None]*G[x][0].apply(s.n[k])
        return V,N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
def check(b,sk,c,res,atr,step=2,vec=None):
    """vec 传入字典时，顺便记下每一帧该往外推多少：{手: (帧数,3)}"""
    t,q,h=res; out={}; T=(0,99); fing=np.array([any(k in d for k in('Hand','Thumb','Index','Middle','Ring','Little','LowerArm')) for d in sk.dom]); hnd=fing&~np.array(['LowerArm' in d for d in sk.dom]); trunk=~np.array([any(k in d for k in('Arm','Hand','Thumb','Index','Middle','Ring','Little','Shoulder')) for d in sk.dom])
    def note(e,d,i,key,w):
        out[e]=max(out.get(e,(0,0)),(round(float(d*100),1),round(float(t[i]),2)))
        if vec is not None: a=vec.setdefault(key,np.zeros((len(t),3))); a[i]=w if np.linalg.norm(w)>np.linalg.norm(a[i]) else a[i]
    for i in range(0,len(t),step):
        L=[]
        for p in c.props:
            if p.hand not in 'RLO' or p.hand not in atr[i]: continue
            if p.show and not(p.show[0]<=t[i]<=p.show[1]): continue
            pts,H=mesh(p); o,r=atr[i][p.hand]
            if p.hand=='O': o=o+r.apply(np.array(p.pos,float)); a=pose.I3
            else: v,a=p.grip(); o=o+r.apply(v)
            L.append((p,pts,H,o*b.k,r*a))
        V,N=sk.pose(q,h,i); ti=np.nonzero(trunk)[0]
        if not c.touch:   # 空着的手有没有陷进身体
            tr_=cKDTree(V[ti])
            for sd,key in(('left','L'),('right','R')):
                hi=np.nonzero(hnd&np.array([d.startswith(sd) for d in sk.dom]))[0]; D,j=tr_.query(V[hi]); j=ti[j]; dep=.012-((V[hi]-V[j])*N[j]).sum(1); k=(dep>.027)&(D<.12)&(D<dep*2.2+.02)
                if k.any(): m=int(np.argmax(np.where(k,dep,0))); note(sd+'手×'+sk.dom[j[m]],dep[m]-.012,i,key if 'O' not in atr[i] else 'O',N[j[m]]*dep[m])
        if not L: continue
        for p,pts,H,o,r in L:
            X=o+r.apply(pts*b.k); hs=('left','right') if p.hand=='O' else ('left',) if p.hand=='L' else ('right',)
            two=any((not callable(v)) and k in 'RL' and v[0] in 'RLO' for _,d in c.keys for k,v in d.items() if k in 'RL'); hs=('left','right') if two else hs
            ok=~(fing&np.array([d.startswith(hs) for d in sk.dom])); vi=np.nonzero(ok)[0]; D,j=cKDTree(V[vi]).query(X); j=vi[j]; dep=-((X-V[j])*N[j]).sum(1); k=(dep>.015)&(D<.11)&(D<dep*2.2+.01)
            if k.any(): m=int(np.argmax(np.where(k,dep,0))); note(p.id+'×'+sk.dom[j[m]],dep[m],i,p.hand,N[j[m]]*(dep[m]+.006))
            for p2,_,H2,o2,r2 in L:
                if p2 is p or p2.hand==p.hand: continue
                Y=r2.inv().apply(X-o2)/b.k
                for n,d in H2:
                    z=(d-Y@n.T).min(1); m=int(z.argmax())
                    if z[m]>.008: e=p.id+' 插进 '+p2.id; out[e]=max(out.get(e,(0,0)),(round(float(z[m]*100),1),round(float(t[i]),2)))
    return out
def clean(b,sk,c,rounds=4):
    """求解，再把插进身体的手和道具往外推，直到不穿"""
    from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mf
    c.push={}; res,rep,atr=pose.solve(b,c); best=None
    for it in range(rounds+1):
        vec={}; o=check(b,sk,c,res,atr,1 if it<rounds else 2,vec); sc=sum(v[0] for v in o.values())
        if best is None or sc<best[0]: best=(sc,res,rep,atr,o)
        if not vec or it==rounds: break
        dep={k:v for k,v in vec.items() if not(k=='L' and any((not callable(x)) and x[0]=='R' for _,d in c.keys for n,x in d.items() if n=='L'))} or vec
        for k,v in dep.items():
            mode='wrap' if c.loop else 'nearest'; m=np.linalg.norm(v,axis=1); u=gf(v,4,axis=0,mode=mode); u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9; a=u*gf(mf(m,9,mode=mode),2.2,mode=mode)[:,None]
            if c.loop: a[-1]=a[0]
            c.push[k]=c.push.get(k,0)+a
        res,rep,atr=pose.solve(b,c)
    c.push={}; return best[1:]
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('names',nargs='*'); ap.add_argument('--style',default='anime'); ap.add_argument('--pack',default='combat,work,daily'); a=ap.parse_args()
    B=bodies.get('adult-male',None,0,a.style); m=make.assemble(B); b=pose.Body(m,B); sk=Skin(m,b)
    for pk in a.pack.split(','):
        for c in importlib.import_module(PACKS[pk][1]).C:
            if a.names and c.name not in a.names: continue
            res,rep,atr,o=clean(b,sk,c)
            if o: print(c.name,c.zh,'；'.join(f'{k} {v[0]}cm@{v[1]}s' for k,v in sorted(o.items(),key=lambda x:-x[1][0])[:5]),flush=True)
