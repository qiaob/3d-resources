import numpy as np, math
from scipy.spatial.transform import Rotation as Ro
from model import *
FPS=30; JH=.30; LOC=np.array([POS[i]-(POS[p] if p>=0 else 0) for i,p in enumerate(PAR)])
EU=lambda x=0,y=0,z=0: Ro.from_euler('XYZ',[x,y,z],degrees=True)   # R=Rx·Ry·Rz
s=lambda x:math.sin(2*math.pi*x); c=lambda x:math.cos(2*math.pi*x)
def ss(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def kf(t,K):
    if t<=K[0][0]: return np.array(K[0][1],float)
    for (a,va),(b,vb) in zip(K,K[1:]):
        if t<=b: return np.array(va,float)+(np.array(vb,float)-np.array(va,float))*ss((t-a)/(b-a))
    return np.array(K[-1][1],float)
class P:
    def __init__(p): p.r={};p.hip=np.zeros(3);p.hand={};p.prop={};p.eye='open';p.lid=1.;p.mouth='Smile';p.mscale=1.;p.ground=True;p.flat=True;p.brow=0;p.attach={}
    def arms(p,down=38,swL=0,swR=0,elL=12,elR=12):
        p.r['UpperArm_L']=(swL,0,-down);p.r['UpperArm_R']=(swR,0,down);p.el={'L':elL,'R':elR};return p
def mix(a,b,w):
    q=P();
    if w<=0:return a
    if w>=1:return b
    for k in set(a.r)|set(b.r): q.r[k]=tuple(np.array(a.r.get(k,(0,0,0)),float)*(1-w)+np.array(b.r.get(k,(0,0,0)),float)*w)
    q.hip=a.hip*(1-w)+b.hip*w; h=b if w>.5 else a
    for k in('eye','lid','mouth','mscale','ground','flat','attach'): setattr(q,k,getattr(h,k))
    q.brow=a.brow*(1-w)+b.brow*w; q.el={k:a.el[k]*(1-w)+b.el[k]*w for k in'LR'}
    for k in a.hand: q.hand[k]=(np.array(a.hand[k][0])*(1-w)+np.array(b.hand[k][0])*w,np.array(a.hand[k][1])*(1-w)+np.array(b.hand[k][1])*w)
    for k in a.prop:
        ra,rb=a.prop[k][1],b.prop[k][1]; q.prop[k]=(np.array(a.prop[k][0])*(1-w)+np.array(b.prop[k][0])*w,ra*Ro.from_rotvec((ra.inv()*rb).as_rotvec()*w))
    return q
def blink(p,t,times):
    for b in times:
        x=(t-b)/.2
        if 0<=x<=1: p.lid=max(.1,abs(2*x-1)); p.eye='closed' if p.lid<.35 else 'open'
MESH=build(); M=MESH[0]
BOOT={k:M.v[(M.tag=='boot')&(M.w[:,IDX['Foot_'+k]]>.99)]-POS[IDX['Foot_'+k]] for k in'LR'}
def fk(Q,T):
    n=len(NAMES);R=[None]*n;X=np.zeros((n,3))
    for i,pa in enumerate(PAR):
        if pa<0: R[i]=Q[i];X[i]=T[i]
        else: R[i]=R[pa]*Q[i];X[i]=X[pa]+R[pa].apply(T[i])
    return R,X
I0=Ro.identity(); RES={}
HC_=V(1,-1,0)/2**.5*.040
def solve(p,name):
    Q=[I0]*len(NAMES);T=LOC.copy();S=np.ones((len(NAMES),3))
    for k,v in p.r.items(): Q[IDX[k]]=EU(*v)
    for sd,k in(('L',1),('R',-1)): Q[IDX['LowerArm_'+sd]]=Ro.from_rotvec(np.array([-.7071,-.7071*k,0])*math.radians(p.el[sd]))
    T[1]+=p.hip
    for k,(x,r) in p.prop.items(): T[IDX[k]]=x;Q[IDX[k]]=r
    R,X=fk(Q,T)
    if p.flat:
        for sd in'LR':
            l,f=IDX['LowerLeg_'+sd],IDX['Foot_'+sd]; fw=R[f].apply([0,0,1]); yaw=math.atan2(fw[0],fw[2]); e=p.r.get('Foot_'+sd,(0,0,0)); Q[f]=R[l].inv()*Ro.from_euler('y',yaw)*EU(*e)
        R,X=fk(Q,T)
    if p.ground:
        T[1][1]-=min((R[IDX['Foot_'+k]].apply(BOOT[k])[:,1]+X[IDX['Foot_'+k],1]).min() for k in'LR'); T[1][1]+=p.hip[1]; R,X=fk(Q,T)
    for sd,k in(('L',1),('R',-1)):
        if sd not in p.hand: continue
        tg,pole=p.hand[sd]; tg=np.array(tg(R,X) if callable(tg) else tg,float); u,l=IDX['UpperArm_'+sd],IDX['LowerArm_'+sd]; d0=V(k,-1,0)/2**.5; h0=np.cross(d0,[0,0,1])
        l1=np.linalg.norm(POS[l]-POS[u]);l2=np.linalg.norm(POS[IDX['Hand_'+sd]]-POS[l])+.04; Sx=X[u]; D=tg-Sx; L=np.linalg.norm(D); e=D/L; L2=min(max(L,.09),.985*(l1+l2))
        RES.setdefault(name,[]).append(L-L2); ca=(l1*l1+L2*L2-l2*l2)/(2*l1*L2); sa=math.sqrt(max(0,1-ca*ca)); po=np.array(pole,float)*V(k,1,1); po-=e*(po@e); po/=np.linalg.norm(po)
        E=Sx+e*l1*ca+po*l1*sa; H=Sx+e*L2; ua=(E-Sx)/l1; fa=(H-E)/l2; h=np.cross(ua,fa); h/=np.linalg.norm(h)
        A0=np.stack([d0,h0,np.cross(d0,h0)],1); wr=lambda a:Ro.from_matrix(np.stack([a,h,np.cross(a,h)],1)@A0.T)
        Ru,Rl=wr(ua),wr(fa); pa=PAR[u]; Q[u]=R[pa].inv()*Ru; Q[l]=Ru.inv()*Rl
        if p.attach.get('by')==sd: T[IDX[p.attach['prop']]]=T[IDX[p.attach['prop']]]+(H-tg)
    # 表情
    for a in('Open','Closed','Happy'):
        on=a.lower()==p.eye
        for k in'LR': S[IDX[f'Eye_{a}_{k}']]=(1,p.lid if a=='Open' else 1,1) if on else (.001,)*3
    for a in('Smile','Open','O'): S[IDX['Mouth_'+a]]=(p.mscale,p.mscale if a=='Smile' else p.mscale,1) if a==p.mouth else (.001,)*3
    for k in'LR': T[IDX['Brow_'+k]]=T[IDX['Brow_'+k]]+V(0,p.brow,0)
    for k in NAMES:
        if k.startswith('Prop_') : S[IDX[k]]=(1,)*3 if k in p.prop else (.001,)*3
    return Q,T,S
# ---------- 次级运动: 弹簧(尾巴/耳朵/头发/枪缨)
SPR={}
for i in range(2,8): SPR[f'Tail{i}']=(.10,8,.35)
for k in'LR': SPR.update({f'Ear_{k}':(.05,20,.3),f'EarTip_{k}':(.14,17,.25),f'HairSide1_{k}':(.22,14,.3),f'HairSide2_{k}':(.25,12,.3)})
SPR.update({'HairBack':(.12,14,.35),'HairFront':(.06,16,.4),'Ahoge1':(.16,18,.18),'Ahoge2':(.25,16,.18),'Spear_Tassel1':(.45,13,.25),'Spear_Tassel2':(.45,11,.25)})
def spring(fr,loop):
    n=len(fr);RX=[fk(q,t) for q,t,_ in fr]; dt=1/FPS
    for b,(gain,w,z) in SPR.items():
        i=IDX[b]; ch=[j for j,p in enumerate(PAR) if p==i and NAMES[j].split('_')[0][:4]==b.split('_')[0][:4]]
        d=POS[ch[0]]-POS[i] if ch else V(0,-1,0) if b[0]!='A' and b[:3]!='Ear' else V(0,1,0); d=d/np.linalg.norm(d)
        X=np.array([x[i] for _,x in RX]); A=(np.roll(X,-1,0)-2*X+np.roll(X,1,0))/dt**2
        if not loop: A[0]=A[-1]=0
        A=np.clip(A,-30,30); F=np.array([RX[j][0][PAR[i]].inv().apply(-A[j]-V(0,9.8,0)) for j in range(n)])+V(0,9.8,0)
        tq=np.cross(d,F)/9.8*gain; th=np.zeros(3) ;om=np.zeros(3); 
        if not loop: th=tq[0].copy()
        out=np.zeros((n,3)); sub=8
        for cyc in range(6 if loop else 1):
            for j in range(n):
                out[j]=th
                nx=tq[(j+1)%n] if loop else tq[min(j+1,n-1)]
                for q in range(sub): f=tq[j]+(nx-tq[j])*q/sub; om+=(w*w*(f-th)-2*z*w*om)*dt/sub; th=th+om*dt/sub
        for j in range(n):
            m=np.linalg.norm(out[j]); v=out[j]*(math.tanh(m/.6)*.6/m if m>1e-9 else 1); fr[j][0][i]=fr[j][0][i]*Ro.from_rotvec(v)
# ---------- 动作
def tail(p,t,f=1,a=7,base=(0,0,0),ph=.09):
    p.r['Tail1']=(base[0]+a*.4*s(f*t),base[1]+a*.7*s(f*t),base[2])
    for i in range(2,8): p.r[f'Tail{i}']=(a*.45*s(f*t-ph*i),a*.5*s(f*t-ph*i),a*.35*c(f*t-ph*i))
def idle(t,D=4):
    p=P();u=t/D;b=s(2*u); p.arms(36+1.5*b,2*b,2*b,14+2*b,14+2*b); p.r.update(Hips=(0,0,1.6*s(u)),Spine=(1.2*b,0,-1.2*s(u)),Chest=(1.5*b,0,-1*s(u)),Head=(-1.5*b,3*s(u),2.5*s(u-.08)))
    p.r['UpperLeg_L']=(0,4,2-1.6*s(u));p.r['UpperLeg_R']=(0,-4,-2-1.6*s(u)); p.hip=V(.006*s(u),0,0); tail(p,u,1,8); blink(p,t,[1.1,2.9,3.15]); return p
def look(t):
    p=idle(t);h=kf(t,[(0,(0,0,0)),(.5,(2,38,6)),(1.4,(2,38,6)),(2,(-4,-36,-6)),(2.9,(-4,-36,-6)),(3.5,(0,0,0)),(4,(0,0,0))]); p.r['Head']=tuple(h); p.r['Chest']=(0,h[1]*.25,0); p.eye='open';p.lid=1;blink(p,t,[.3,1.65,3.2]); p.brow=.004*ss(t*2)*ss((4-t)*2)
    for k,q in(('L',.9),('R',2.4)): x=(t-q); p.r['Ear_'+k]=(0,0,10*math.sin(x*30)*math.exp(-x*7) if x>0 else 0)
    return p
def walk(t,D=.8,run=False):
    p=P();u=t/D;A=(48 if run else 27); L,R=s(u),s(u+.5)
    p.arms(40 if not run else 22,A*.9*L,A*.9*R,20 if not run else 75,20 if not run else 75)
    for k,x,ph in(('L',L,u),('R',R,u+.5)):
        kn=max(0,c(ph+.5))*(75 if run else 42)+6; p.r['UpperLeg_'+k]=(-A*x-(12 if run else 4),0,0); p.r['LowerLeg_'+k]=(kn,0,0); p.r['Foot_'+k]=(-14*max(0,x)*(1 if not run else .6)+(32 if run else 18)*max(0,-x),0,0)
    p.r.update(Hips=(10 if run else 3,-6*L,2.5*c(u)),Spine=(5 if run else 1,4*L,-1.5*c(u)),Chest=(0,7*L,-1.5*c(u)),Head=(-10 if run else -3,-4*L,1.5*c(u-.1)))
    if run: p.hip=V(0,.045*abs(s(u+.06))**1.2,0); p.mouth='Open'; tail(p,u,1,10,(-18,0,0))
    else: p.hip=V(0,.006*abs(s(u)),0); tail(p,u,1,9)
    return p
run=lambda t: walk(t,16/30,True)
def crouch(p,a):
    for k in'LR': p.r['UpperLeg_'+k]=(-a,5 if k=='L' else -5,3 if k=='L' else -3); p.r['LowerLeg_'+k]=(a*1.9,0,0)
def jump(t):
    p=P(); cr=float(kf(t,[(0,0),(.25,48),(.38,0),(.5,25),(.7,18),(.82,4),(.95,46),(1.2,0)])); crouch(p,cr); y=0
    if .36<t<.86: x=(t-.36)/.5; y=JH*4*x*(1-x)
    p.hip=V(0,y,0); arm=float(kf(t,[(0,36),(.25,25),(.42,-62),(.7,-50),(.92,20),(1.2,36)])); sw=float(kf(t,[(0,0),(.25,45),(.42,-10),(.9,10),(1.2,0)])); p.arms(arm,sw,sw,14,14)
    p.r.update(Hips=(cr*.25,0,0),Spine=(cr*.15,0,0),Head=(-cr*.25,0,0)); tail(p,0,1,7)
    p.eye='happy' if .36<t<.9 else 'open'; p.mouth='Open' if .36<t<.95 else 'Smile'; p.flat=y==0 
    if y>0:
        for k in'LR':p.r['Foot_'+k]=(22,0,0)
    return p
def wave(t):
    p=idle(0);e=ss(t/.35)*ss((2-t)/.35); p.arms(36,0,0,14,14); w=s(t*2.2); p.r['Head']=(0,0,-7*e+2*w*e);p.r['Spine']=(0,0,-3*e);p.r['Chest']=(0,0,-3*e)
    S0=np.array([-.165,.33,.03]); S1=np.array([-.262+.045*w,.60-.012*abs(w),.085]); p.hand['R']=(S0*(1-e)+S1*e,(1,-.5,.1)); p.eye='happy' if e>.5 else 'open'; p.mouth='Open' if e>.5 else 'Smile'; tail(p,t,1,9); return p
def dance(t,D=2):
    p=P();u=t/D;b=s(2*u);h=s(u); q=abs(c(2*u)); crouch(p,10+16*q); p.hip=V(.028*b,0,0)
    p.r.update(Hips=(0,10*b,6*b),Spine=(0,-6*b,-6*b),Chest=(0,-6*b,-5*b),Head=(3*c(4*u),0,9*b)); p.r['UpperLeg_L']=(-10-16*q,5,4-6*b);p.r['UpperLeg_R']=(-10-16*q,-5,-4-6*b); p.arms()
    up=lambda k,w:V(k*(.255),.50+.09*w,.10+.03*c(4*u)); p.hand={'L':(up(1,b),(1,-.6,-.1)),'R':(up(-1,-b),(1,-.6,-.1))}; p.eye='happy';p.mouth='Open' if h>-.2 else 'Smile'; tail(p,u,2,14); return p
def sitbase(t,D,y=-.205,spread=9):
    p=P();b=s(t/D);p.ground=False;p.flat=False;p.hip=V(0,y,0); p.arms(30,0,0,20,20)
    for k,q in(('L',1),('R',-1)): p.r['UpperLeg_'+k]=(-86,0,0+q*spread);p.r['LowerLeg_'+k]=(5,0,0);p.r['Foot_'+k]=(-6,0,-q*4)
    tail(p,t/D,1,6,(24,0,0)); return p
def sit(t,D=4):
    p=sitbase(t,D);b=s(t/D*2); p.r.update(Hips=(-6,0,0),Spine=(2+b,0,0),Chest=(3+b,0,0),Head=(1-b,4*s(t/D),4*s(t/D)))
    for k,q in(('L',1),('R',-1)): w=max(0,s(t/D*2+(0 if q>0 else .5))); p.r['UpperLeg_'+k]=(-80,0,q*9); p.r['Foot_'+k]=(-6+20*w,0,q*-8*w)
    p.hand={'L':((.07,.115,.105),(1,-.2,-.6)),'R':((-.07,.115,.105),(1,-.2,-.6))}; blink(p,t,[1,2.8]); return p
def sleep(t,D=4):
    p=P();b=s(t/D);p.ground=p.flat=False;p.hip=V(0,-.150,-.20); p.arms()
    p.r.update(Hips=(88,0,0),Spine=(2+1.5*b,0,0),Chest=(-4+1.5*b,0,0),Neck=(-22,0,0),Head=(-66-1.5*b,0,9+1.5*b))
    for k,q in(('L',1),('R',-1)): p.r['UpperLeg_'+k]=(0,0,q*7);p.r['LowerLeg_'+k]=(4,0,0);p.r['Foot_'+k]=(62,0,0)
    p.hand={'L':((.115,.036,.17),(1,-.1,.1)),'R':((-.115,.036,.17),(1,-.1,.1))}; tail(p,t/D,1,4,(-62,0,0)); p.eye='closed';p.mouth='O' ;p.mscale=.6+.15*b; return p
def tow(bone,rest): return lambda R,X:X[IDX[bone]]+R[IDX[bone]].apply(np.array(rest)-POS[IDX[bone]])
def eat(t,D=2):
    p=idle(0);u=t/D;n=abs(s(3*u)); p.eye='happy' if u>.5 else 'open'; p.arms(); p.r.update(Spine=(4,0,0),Chest=(3,0,0),Head=(9+4*n,0,4*s(u))); a=V(0,.515+.012*n,.195)
    p.prop['Prop_Acorn']=(a,EU(-14,0,5*s(u))); p.hand={'L':(a+V(.040,-.012,-.004),(1,-.7,0)),'R':(a+V(-.040,-.012,-.004),(1,-.7,0))}; p.attach={'by':'R','prop':'Prop_Acorn'}; p.mouth='O' if n>.5 else 'Smile'; p.mscale=.8 if n>.5 else 1; tail(p,u,1,9); return p
def dragged(t,D=1.6):
    p=P();u=t/D;w=s(u);p.ground=p.flat=False; p.hip=V(0,.12,0); p.arms(-18,10*s(2*u),-10*s(2*u),25,25)
    p.r.update(Root=(0,0,0),Hips=(0,0,9*w),Spine=(0,0,4*s(u-.08)),Chest=(0,0,-5*w),Head=(6,0,-6*w))
    for k,q,ph in(('L',1,0),('R',-1,.5)): p.r['UpperLeg_'+k]=(-18+22*s(2*u+ph),0,q*5+5*s(u-.15));p.r['LowerLeg_'+k]=(28-18*s(2*u+ph-.12),0,0);p.r['Foot_'+k]=(28,0,0)
    tail(p,u,1,12,(-20,0,0)); p.mouth='O';p.brow=.006; blink(p,t,[.7]); return p
def poked(t):
    p=P();e=float(kf(t,[(0,0),(.08,1),(.5,.8),(1.0,0),(1.2,0)]));y=.10*max(0,1-((t-.17)/.15)**2); p.hip=V(0,y,0); crouch(p,16*ss((t-.28)/.06)*ss((.55-t)/.15)); p.arms(36-70*e,-12*e,-12*e,14+20*e,14+20*e); p.r.update(Spine=(-6*e,0,0),Chest=(-4*e,0,0),Head=(-5*e,0,3*s(t*6)*e)); p.flat=y<=0
    p.mouth='O' if .03<t<.75 else 'Smile'; p.brow=.010*e; blink(p,t,[.75]); tail(p,0,1,7,(18*e,0,0)); return p
# 桌椅
TZ=.345
def table(p): p.prop['Prop_Table']=(V(0,0,TZ),EU()); p.prop['Prop_Cushion']=(V(0,0,-.015),EU())
def drink(t,D=5):
    p=sitbase(t,D,-.175,6);table(p); k=float(kf(t,[(0,0),(.7,0),(1.5,1),(3.1,1),(3.9,0),(5,0)])); g=float(kf(t,[(0,0),(.55,1),(4.0,1),(4.7,0),(5,0)])); tip=float(kf(t,[(1.4,0),(1.8,1),(2.8,1),(3.15,0)]))
    b=s(t/D*2); p.r.update(Hips=(2,0,0),Spine=(6-3*k+b,0,0),Chest=(8-4*k,0,0),Head=(-6+10*(1-k)*g-4*tip*k,0,0))
    c0=V(0,TOP+.001,.255)
    def cp(R,X): m=tow('Head',(0,.590,.212))(R,X); return c0*(1-k)+(m+V(0,-.052+.004*tip,.026))*k+V(0,.02*math.sin(math.pi*k),0)
    tilt=-24*k-26*tip; rest={'L':V(.085,TOP+.030,.225),'R':V(-.085,TOP+.030,.225)}
    p._cup=(cp,EU(tilt,-90*0,0)); 
    for sd,q in(('L',1),('R',-1)): p.hand[sd]=((lambda R,X,sd=sd,q=q: rest[sd]*(1-g)+(cp(R,X)+EU(tilt).apply([q*.044,.028,-.006]))*g),(1,-.5,-.1))
    p.prop['Prop_Cup']=(c0,EU(tilt)); 
    if g>.98: p.attach={'by':'R','prop':'Prop_Cup'}
    p.eye='closed' if 1.7<t<3.0 else 'happy' if 3.3<t<4.6 else 'open'; p.mouth='O' if 1.45<t<3.1 else 'Open' if 3.3<t<4.1 else 'Smile'; p.mscale=.6 if p.mouth=='O' else 1
    if p.eye=='open': blink(p,t,[.4])
    return p
def nap(t,D=4):
    p=sitbase(t,D,-.175,6);table(p);b=s(t/D); p.r.update(Hips=(10,0,0),Spine=(20+1.2*b,0,0),Chest=(18+1.2*b,0,0),Neck=(8,0,0),Head=(-28-1.5*b,8,20+b)); p.prop['Prop_Cup']=(V(-.19,TOP+.001,.40),EU(0,150,0))
    p.hand={'L':((.085,TOP+.034,.245),(1,-.1,.2)),'R':((-.085,TOP+.034,.245),(1,-.1,.2))}; p.r['Tail1']=(p.r['Tail1'][0]-26,0,0); p.eye='closed';p.mouth='O';p.mscale=.55+.15*b; return p
# 红缨枪
def spidle(t,D=3):
    p=idle(0);u=t/D;b=s(u); p.lid=1;p.eye='open'; p.r.update(Hips=(0,0,-1),Spine=(1.2*b,0,0),Chest=(1.5*b,0,1),Head=(-1.5*b,-3,2*b)); p.r['UpperLeg_L']=(0,10,8);p.r['UpperLeg_R']=(0,-10,-6); x=V(-.245,.470,.10)
    p.prop['Prop_Spear']=(x,EU(0,0,0)); p.hand={'R':(x+V(.0,-.045,0),(1,-.6,-.3)),'L':(V(.142,.300,.055),(1,.1,-.5))}; tail(p,u,1,7); blink(p,t,[1.9]); return p
def aim(d): # +Y -> d
    d=np.array(d,float)/np.linalg.norm(d); return Ro.align_vectors([d,[0,0,1]],[[0,1,0],[0,0,1]],weights=[1000,1])[0]
def guard(x,lunge):
    p=P();p.arms(); yaw=52+14*lunge
    p.r.update(Hips=(4*lunge,yaw,0),Spine=(6*lunge,4*lunge,0),Chest=(4*lunge,6*lunge,0),Head=(-6*lunge,-26-10*lunge,0)); p.hip=V(x*.75,0,0)
    f=22+22*lunge; bk=20+18*lunge; p.r['UpperLeg_L']=(-f,0,3);p.r['LowerLeg_L']=(f*.95,0,0);p.r['UpperLeg_R']=(bk,-25,-3);p.r['LowerLeg_R']=(16-10*lunge,0,0)
    d=V(1,.10-.05*lunge,.10); d/=np.linalg.norm(d); o=V(-.02+x*1.65,.345,.165); p.prop['Prop_Spear']=(o,aim(d)); p.hand={'L':(o+d*(.15-x*.6),(.3,-1,.2)),'R':(o+d*(-.10-x*.15),(1,-.6,-.6))}
    tail(p,0,1,6); p.brow=-.006; return p
def thrust(t):
    e=ss(t/.35)*ss((1.6-t)/.4); x=float(kf(t,[(.35,0),(.55,-.05),(.66,.13),(.88,.13),(1.15,0)])); l=float(kf(t,[(.35,0),(.55,-.1),(.66,1),(.88,1),(1.15,0)])); p=mix(spidle(0),guard(x,l),e); p.eye='open';p.lid=1; p.mouth='Open' if .58<t<1.0 else 'Smile'; return p
def spin(t):
    e=ss(t/.35)*ss((2.3-t)/.35); q=P();q.arms(); a=float(np.interp(t,[0,.3,1.95,2.3],[0,0,3*360,3*360])); cc=V(-.045,.485,.262); w=s(t*1.8); crouch(q,14); q.r['UpperLeg_L']=(-14,10,12);q.r['UpperLeg_R']=(-14,-10,-12)
    q.r.update(Hips=(0,10*w,0),Spine=(2,4*w,0),Chest=(0,14,0),Head=(-6,-10,5*w)); r=EU(0,0,-a); o=cc-r.apply([0,.04,0]); q.prop['Prop_Spear']=(o,r); q.hand={'R':(cc,(1,-.8,0)),'L':(V(.25,.50+.02*w,.05),(1,-.6,-.2))}; tail(q,t,1.8,10)
    p=mix(spidle(0),q,e); 
    if .35<=t<=1.95: p=q
    elif e>0: # 进出时枪保持与旋转起止角一致
        z=spidle(0).prop['Prop_Spear'][0]; p.prop['Prop_Spear']=(z*(1-e)+(cc-V(0,.04,0))*e,EU(0,0,-(a%360)))
    p.eye='happy' if 1.0<t<2.2 else 'open'; p.lid=1; p.mouth='Open' if .4<t<2.1 else 'Smile'; return p
CL=[('Idle',idle,4,1),('LookAround',look,4,1),('Walk',walk,.8,1),('Run',run,16/30,1),('Jump',jump,1.2,0),('Wave',wave,2,0),('Dance',dance,2,1),('Sit',sit,4,1),('Sleep',sleep,4,1),('EatAcorn',eat,2,1),('Dragged',dragged,1.6,1),('Poked',poked,1.2,0),('Table_Drink',drink,5,1),('Table_Nap',nap,4,1),('Spear_Idle',spidle,3,1),('Spear_Thrust',thrust,1.6,0),('Spear_Spin',spin,2.3,0)]
def bake():
    out={}
    for n,f,D,loop in CL:
        N=round(D*FPS);fr=[]
        for i in range(N if loop else N+1):
            p=f(i/FPS)
            if hasattr(p,'_cup'): # 杯子跟随头部位置, 先解一次身体
                fn,r=p._cup; Q,T,S=solve(p,'_'); R,X=fk(Q,T); p.prop['Prop_Cup']=(fn(R,X),r)
            fr.append(solve(p,n))
        spring(fr,loop)
        if loop: fr.append(fr[0])
        q=np.array([[r.as_quat() for r in a[0]] for a in fr])
        for i in range(1,len(q)): q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1,1)
        out[n]=(np.arange(len(fr))/FPS,q,np.array([a[1] for a in fr]),np.array([a[2] for a in fr]),loop)
    return out
