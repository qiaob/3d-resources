import sys,re,json,itertools,collections,time
from fk9b import *
import multiprocessing as mp
F=sys.argv[1];MODE=sys.argv[2];OUT=sys.argv[3];RULE=len(sys.argv)<5
r=Rob(F);SK=re.compile(r'^(lever|link|nut)_');ids=[k for k,n in enumerate(r.n) if not SK.match(n)]
obj={}
def init():
    for k in ids:
        P,I=r.mesh[r.shape[k]];b=fcl.BVHModel();b.beginModel(len(P),len(I));b.addSubModel(P,I);b.endModel();o=fcl.CollisionObject(b,fcl.Transform());obj[k]=o
    global rev,man
    rev={id(o.collision_geometry if hasattr(o,'collision_geometry') else o):k for k,o in obj.items()};man=None
def boxes(T):
    B={}
    for k in ids:
        lo,hi=r.bb[k];c=(lo+hi)/2;h=(hi-lo)/2;M=T[k][:3,:3];cc=M@c+T[k][:3,3];hh=np.abs(M)@h;B[k]=(cc-hh,cc+hh)
    return B
r.bb=[(r.mesh[s][0].min(0),r.mesh[s][0].max(0)) for s in r.shape]
def hits(v,skip=frozenset()):
    T=r.fk(v);B=boxes(T);lo=np.array([B[k][0] for k in ids]);hi=np.array([B[k][1] for k in ids]);out=[]
    ov=np.all((lo[:,None]<hi[None])&(hi[:,None]>lo[None]),2);A,Bb=np.where(np.triu(ov,1))
    for x,y in zip(A,Bb):
        a,b=ids[x],ids[y]
        if r.g[a]==r.g[b] or (a,b) in skip:continue
        for k in(a,b):obj[k].setTransform(fcl.Transform(T[k][:3,:3],T[k][:3,3]))
        if fcl.collide(obj[a],obj[b],fcl.CollisionRequest(num_max_contacts=1),fcl.CollisionResult()):out.append((a,b))
    return out
def parse(s):
    v=dict(r.val0)
    for x in s.split(','):
        n,q=x.split('=');v[n]=float(re.sub('(deg|mm)$','',q))
    fol(v);return v
def fol(v):
    for a in'rl':
        for t,u in(('upper','upper_out'),('fore','fore_out')):v[f'{a}_{t}_trip']=min(7,v[f'{a}_{u}'])
        v[f'{a}_lock']=6 if v[f'{a}_upper_out']+v[f'{a}_fore_out']<.5 else 0
    v['mast_trip']=min(7,v['lift']);return v
POS=collections.OrderedDict((l.split('|')[0],parse(l.strip().split('|')[1])) for l in open('poses.txt') if '|' in l)
def path(vs):
    out=[]
    for a,b in zip(vs,vs[1:]):
        n=max([1]+[int(np.ceil(abs(b[k]-a[k])/((3 if ('lift' in k or 'out' in k or 'up' in k and 'neck' not in k) else 2) if k!='waist' else 3))) for k in a if k in b and not re.match('link|nut|press_(front|rear)_left',k)])
        for i in range(n+1):
            out.append(fol({k:a[k]+(b[k]-a[k])*i/n for k in a}))
    return out
ARM=['shoulder','spread','elbow','wrist','turn','grip','release','upper_out','fore_out']
S=POS['stowed']
for P in POS.values():
    for a in'rl':
        if P[a+'_elbow']>150 and P[a+'_shoulder']<-150:
            for k in('turn','grip','wrist'):P[a+'_'+k]=S[a+'_'+k]
def w(v,**k):q=dict(v);q.update(k);return q
def armof(v,P,out=True,keys=None):
    q=dict(v)
    for a in'rl':
        for k in ARM:
            if out or k not in('upper_out','fore_out'):q[f'{a}_{k}']=P[f'{a}_{k}']
            else:q[f'{a}_{k}']=0
    return q
def seq(P):
    s=[S];s.append(w(s[-1],lift=12.));s.append(w(s[-1],basket_out=72.));s.append(w(s[-1],neck_up=90.));s.append(w(s[-1],head_pan=P['head_pan']))
    s.append(w(s[-1],legs_front=P['legs_front'],legs_rear=P['legs_rear']));s.append(w(s[-1],press_front=P['press_front'],press_rear=P['press_rear']))
    s.append(w(s[-1],lift=max(60.,P['lift'])));s.append(w(s[-1],waist=P['waist']));s.append(w(s[-1],basket_up=P['basket_up'],head_tilt=P['head_tilt']))
    s.append(w(s[-1],lift=max(P['lift'],50.)));up=min(137.,P['lift']+(40 if P['waist'] else 0)) if RULE else s[-1]['lift'];s.append(w(s[-1],lift=max(up,50.)));t0=s[-1];q=armof(t0,P,False)
    if RULE:
        for a in'rl':q[a+'_turn']=t0[a+'_turn'];q[a+'_grip']=min(P[a+'_grip'],14.)
        s.append(q);s.append(armof(q,P,False))
    else:s.append(q)
    s.append(armof(s[-1],P));s.append(w(s[-1],lift=P['lift']));return s
WORK=['grips 60 and -2','shoe rack, elbow in front','cup at 1.5 m','floor at the side','bin, 0.6 m rim','bed, 750 mm in from the edge','sofa crease','basket, both hands from above','basket slots, walls down','basket lifted 60','basket tipped over the floor','behind','two_heights','both_sides']
def job(t):
    name,vs,skip=t;res={};n=0;p=path(vs)
    for i,v in enumerate(p):
        for a,b in hits(v,skip):
            k=r.n[a]+' x '+r.n[b];e=res.setdefault(k,[0,i,v]);e[0]+=1;e[1]=i
        n+=1
    return name,n,res
if __name__=='__main__':
    t0=time.time()
    with mp.Pool(6,init) as pool:
        clean=[n for n in POS if n!='grips 60 and -2'];base=set()
        for h in pool.map(hits,[POS[n] for n in clean]):base|=set(h)
        print('pairs that touch in the CAD-clean poses, left out:',len(base),[r.n[a]+' x '+r.n[b] for a,b in sorted(base)],flush=True)
        jobs=[]
        if MODE=='seq':
            for n in WORK:jobs.append((n,seq(POS[n]),base))
        else:
            for a,b in itertools.permutations(WORK,2):
                P,Q=POS[a],POS[b]
                if P['waist']!=Q['waist'] or P['legs_front']!=Q['legs_front']:continue
                jobs.append((a+' -> '+b,[P,armof(P,P,False),armof(Q,Q,False),Q],base))
        tot=0;al=collections.defaultdict(list)
        for name,n,res in pool.imap_unordered(job,jobs):
            tot+=n;print(('CLEAN ' if not res else 'HITS  ')+name,n,{k:e[0] for k,e in res.items()},flush=True)
            for k,e in res.items():al[k].append((name,e[0],{q:round(x,1) for q,x in e[2].items() if q[:2] in('r_','l_') and q.split('_',1)[1] in ARM[:8] or q in('lift','waist','legs_front','legs_rear','press_front','press_rear','basket_out','basket_up')}))
        print('poses',tot,'time %.0f s'%(time.time()-t0));json.dump(al,open(OUT,'w'))
