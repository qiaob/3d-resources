"""基础动作。所有骨骼的静止旋转都是 0，所以同一段旋转可以直接用在任何体型上；只有胯部高度按腿长重算。"""
import numpy as np,math
from scipy.spatial.transform import Rotation as R
PI=math.pi
def q(*a):
    """依次给 (轴,角度°)，先写的在外层"""
    r=R.identity()
    for ax,d in a: r=r*R.from_euler(ax,d,degrees=True)
    return r
def arms(P,sw=(0,0),dn=72,el=(18,18),out=0):
    for sd,s,w,e in(('left',1,sw[0],el[0]),('right',-1,sw[1],el[1])):
        P[sd+'Shoulder']=q(('z',-s*4)); P[sd+'UpperArm']=q(('x',-w),('z',-s*dn)); P[sd+'LowerArm']=q(('y',-s*e)); P[sd+'Hand']=q(('z',-s*4))
def fingers(P,c=18,th=10):
    for sd,s in(('left',1),('right',-1)):
        for i,f in enumerate(('Index','Middle','Ring','Little')):
            for k,m in(('Proximal',.8),('Intermediate',1.2),('Distal',.7)): P[sd+f+k]=q(('z',-s*c*m*(1+.12*i)))
        P[sd+'ThumbMetacarpal']=q(('y',s*th),('z',-s*th)); P[sd+'ThumbProximal']=q(('y',s*th*.8)); P[sd+'ThumbDistal']=q(('y',s*th*.8))
def idle(t):
    P={}; b=math.sin(2*PI*t); arms(P,(2+b,2+b),74+b*.8); fingers(P,20+2*b); P['spine']=q(('x',.8*b)); P['chest']=q(('x',-1.2*b)); P['neck']=q(('x',.6*b)); P['head']=q(('y',4*math.sin(2*PI*t)),('x',1*b))
    for sd,s in(('left',1),('right',-1)): P[sd+'UpperLeg']=q(('z',s*2.5)); P[sd+'Foot']=q(('z',-s*2.5))
    P['hips']=q(('z',.6*math.sin(2*PI*t))); return P,(0,0),True
# ---------- 走和跑：先定脚步和胯的平滑轨迹，再反推腿的角度。落地的脚匀速后移，不打滑，胯不会跳
GAIT=dict(
 # 数值由程序按自然步态的膝盖弯曲曲线求出；hip 是胯骨高度占站立时的比例
 Walk=dict(T=1.08,duty=.62,stride=1.14,front=.418,zo=-.056,hip=.990,phi=([0,.10,.18,.32,.48,.62,.72,.85,.95],[-23.7,-4.7,0,7.5,18.6,53.7,55.8,-2.1,-19]),lift=.0887,liftc=.30,bob=.0134,bobc=.33,brake=.32,sway=.016,out=4),
 Run=dict(T=.70,duty=.36,stride=1.90,front=.395,zo=-.049,hip=.955,phi=([0,.06,.14,.20,.36,.50,.66,.84,.95],[-10,-2,0,2,47.2,85,41.5,3.9,-8]),lift=.234,liftc=.426,bob=.020,bobc=.19,brake=.2,sway=.006,out=2))
def loop_curve(k,v):
    """首尾相接、无过冲的平滑曲线"""
    from scipy.interpolate import PchipInterpolator
    k=np.array(k,float);v=np.array(v,float); return PchipInterpolator(np.r_[k-1,k,k+1],np.r_[v,v,v])
def feet(g,J,fs,sd,s,L,n=400):
    """一个循环里脚踝的位置和脚掌俯仰，n 等分"""
    an=J[sd+'Foot'][1]; heel=np.array([0,-an[1],-.045*fs-an[2]]); ball=np.array([0,-an[1],J[sd+'Toes'][1][2]-an[2]]); ph=loop_curve(*g['phi']); k=L/.83; d=g['duty']; tr=g['stride']*k*d
    def stance(u):
        f=float(ph(u%1)); z=tr*(g['front']-u/d)+g.get('zo',-.02)*k; p=ball if f>0 else heel; q=R.from_euler('x',f,degrees=True).apply(-p); return np.array([0,0,z])+p+q+np.array([0,an[1],an[2]]),f
    e=1e-3; a,b=stance(d)[0],stance(0)[0]; va=(stance(d)[0]-stance(d-e)[0])/e; vb=(stance(e)[0]-stance(0)[0])/e*g.get('brake',.45); w=1-d; P=[];F=[]
    for i in range(n):
        u=i/n
        if u<=d: p,f=stance(u)
        else:
            t=(u-d)/w; h=(2*t**3-3*t**2+1,t**3-2*t**2+t,-2*t**3+3*t**2,t**3-t**2); p=h[0]*a+h[1]*w*va+h[2]*b+h[3]*w*vb; c=g['liftc']; x=t**(math.log(.5)/math.log(c)); p=p+np.array([0,g['lift']*k*math.sin(PI*x)**2,0]); f=float(ph(u))
        P.append(p);F.append(f)
    from scipy.ndimage import gaussian_filter1d as gf  # 抹掉落地、离地瞬间的折角
    return gf(np.array(P),.016*n,axis=0,mode='wrap'),gf(np.array(F),.016*n,mode='wrap')
def gait(name,m,B,fps=60):
    g=GAIT[name]; J=m['J']; N=m['names']; fs=B['foot']*m.get('sc',1); x={k:v[1] for k,v in J.items()}; L=x['leftUpperLeg'][1]-x['leftFoot'][1]; k=L/.83; T=g['T']*math.sqrt(k); n=int(round(T*fps)); T=n/fps; t=np.arange(n+1)/n; run=name=='Run'
    TR={sd:feet(g,J,fs,sd,s,L,n) for sd,s in(('left',1),('right',-1))}; wd=.62 if not run else .40; wv=np.cos(2*PI*(t-.02))
    def upper(i):
        w=wv[i]; sn=math.sin(2*PI*t[i]); P={}
        if run:
            arms(P,(-36*w,36*w),70,(82+8*w,82-8*w)); fingers(P,48,22); P['hips']=q(('x',8),('y',-7*w)); P['spine']=q(('x',4),('y',6*w)); P['chest']=q(('y',6*w)); P['upperChest']=q(('y',5*w)); P['neck']=q(('x',-6)); P['head']=q(('x',-6),('y',-10*w))
        else:
            arms(P,(-19*w,19*w),75,(17-8*w,17+8*w)); fingers(P,24); P['hips']=q(('y',-5*w),('z',-2.*sn)); P['spine']=q(('y',4*w),('x',2),('z',1.2*sn)); P['chest']=q(('y',4*w),('z',.8*sn)); P['upperChest']=q(('y',3*w)); P['head']=q(('y',-6*w),('x',1))
        return P
    bob=-g['bob']*k*np.cos(4*PI*(t-g['bobc']))*(-1 if not run else 1); side=g['sway']*k*np.sin(2*PI*(t-.06))
    # 胯高是一个常数加平滑起伏，不逐帧修正
    def legs(i,H,P,only=False):
        out=[]; hr=P['hips']; hp=np.array([side[i],H+bob[i],0])+0*x['hips']
        for sd,s,o in(('left',1,0),('right',-1,n//2 if n%2==0 else n/2)):
            pa,fa=TR[sd]; ii=(i+o)%n; i0=int(ii); fr=ii-i0; an=pa[i0]*(1-fr)+pa[(i0+1)%n]*fr; f=fa[i0]*(1-fr)+fa[(i0+1)%n]*fr
            an=an+np.array([s*x['leftUpperLeg'][0]*wd,0,0]); hj=hp+hr.apply(x[sd+'UpperLeg']-x['hips']); a=x[sd+'LowerLeg']-x[sd+'UpperLeg']; b=x[sd+'Foot']-x[sd+'LowerLeg']; d=an-hj; D=np.linalg.norm(d)
            if only: out.append(D/np.linalg.norm(a+b)); continue
            lo,hi=0.,2.6
            for _ in range(40):
                mid=(lo+hi)/2; r=np.linalg.norm(a+R.from_euler('x',mid).apply(b)); lo,hi=(mid,hi) if r>D else (lo,mid)
            kn=R.from_euler('x',lo); v=a+kn.apply(b); vx=np.array([math.cos(math.radians(g['out'])),0,-s*math.sin(math.radians(g['out']))]); th=align(v,np.array([1.,0,0]),d,vx)
            P[sd+'UpperLeg']=hr.inv()*th; P[sd+'LowerLeg']=kn; ft=R.from_euler('y',s*g['out'],degrees=True)*R.from_euler('x',f,degrees=True); P[sd+'Foot']=(th*kn).inv()*ft
            u=ii/n; P[sd+'Toes']=q(('x',-max(0,f)*float(1-st_(g['duty']-.02,g['duty']+.24,u))))
        return out,hp
    H=x['hips'][1]-x['leftUpperLeg'][1]*(1-g['hip'])
    mx=max(max(legs(i,H,upper(i),True)[0]) for i in range(n))
    if mx>.998: H-=(mx-.998)*L*1.05
    Q={b:[] for b in N}; hp=[]
    for i in range(n+1):
        P=upper(i%n); _,h=legs(i%n,H,P); hp.append(h)
        for b in N: Q[b].append(P.get(b,R.identity()).as_quat())
    return t*T,Q,np.array(hp),g['stride']*k/T
def st_(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def align(v,vx,d,dx):
    """把 v 转到 d，同时让膝盖轴 vx 尽量朝 dx"""
    def fr(a,b): a=a/np.linalg.norm(a); c=np.cross(b,a); c/=np.linalg.norm(c); return np.stack([a,np.cross(a,c),c],1)
    return R.from_matrix(fr(d,dx)@fr(v,vx).T)
def sit(t):
    P={}; b=math.sin(2*PI*t); arms(P,(24,24),78,(40,40)); fingers(P,14); P['spine']=q(('x',2+.7*b)); P['chest']=q(('x',-1*b)); P['head']=q(('x',2),('y',3*b))
    for sd,s in(('left',1),('right',-1)): P[sd+'UpperLeg']=q(('y',s*7),('x',-88)); P[sd+'LowerLeg']=q(('x',88)); P[sd+'Foot']=q(('x',0)); P[sd+'LowerArm']=q(('y',-s*40),('x',72)); P[sd+'Hand']=q(('z',s*8))
    return P,(0,0),True
def wave(t):
    P,_,_=idle(t); w=math.sin(6*PI*t); P['rightShoulder']=q(('z',-10)); P['rightUpperArm']=q(('z',-18),('x',-88)); P['rightLowerArm']=q(('y',72+16*w)); P['rightHand']=q(('y',8*w))
    for f in('Index','Middle','Ring','Little'):
        for k in('Proximal','Intermediate','Distal'): P['right'+f+k]=q(('z',4))
    P['head']=q(('z',-4),('y',-4)); return P,(0,0),True
CL=dict(Idle=(idle,4.),Walk=None,Run=None,Sit=(sit,4.),Wave=(wave,2.))
def fk(J,names,P,hip):
    G={}
    for n in names:
        p,x=J[n]; r=P.get(n,R.identity()); G[n]=(r,hip) if p is None else (G[p][0]*r,G[p][1]+G[p][0].apply(x-J[p][1]))
    return G
def clips(m,B,fps=30):
    J=m['J']; N=m['names']; out={}; fs=B['foot']*m.get('sc',1); hip0=J['hips'][1]
    sole=[(sd+b,np.array([J[sd+'Foot'][1][0],0,z*fs])) for sd in('left','right') for b,z in(('Foot',-.045),('Foot',.12),('Toes',.12),('Toes',.19))]
    for k,c in CL.items():
        if not c:
            tt,Q,hp,spd=gait(k,m,B); out[k]=(tt,pack(Q),hp); m.setdefault('speed',{})[k]=spd; continue
        fn,T=c
        n=int(round(T*fps)); t=np.arange(n+1)/n; Q={x:[] for x in N}; hp=[]
        for u in t:
            P,off,gr=fn(u%1); G=fk(J,N,P,hip0); lo=min((G[b][1]+G[b][0].apply(s-J[b][1]))[1] for b,s in sole); hp.append(hip0+np.array([0,off[1]-lo,off[0]]))
            for x in N: Q[x].append(P.get(x,R.identity()).as_quat())
        rot=pack(Q)
        out[k]=(t*T,rot,np.array(hp))
    return out
def pack(Q):
    rot={}
    for x,v in Q.items():
        v=np.array(v)
        for i in range(1,len(v)):
            if v[i]@v[i-1]<0: v[i]=-v[i]
        if x.endswith('Eye'): continue  # 眼睛留给视线控制
        rot[x]=v if abs(v-v[0]).max()>1e-6 else v[:1]  # 不动的骨骼也要写，否则切换动作后会停在上一个姿势
    return rot
