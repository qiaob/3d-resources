"""把素材库的人体动作映射到机器人的 25 个关节：肢体方向 + 兵器方向做最小二乘，关节有限位。再逐帧查碰撞、转速、重心。"""
import json,struct,sys,time,numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
import bot as B
A='/r/game/animations/'
CL=[('Idle','motion',None,1),('Walk','motion',None,1),('Wave','motion',None,1),('BaoQuan','daily',None,0),('Dance','daily',None,1),('Kick','combat',None,0),('Punch','combat',None,0),('SwordIdle','combat','sword',1),('SwordSlash1','combat','sword',0),('SwordSlash2','combat','sword',0),('SwordStab','combat','sword',0),('SwordBlock','combat','dao',1),('AxeSwing','combat','dao',0),('SpearIdle','combat','spear',1),('SpearThrust','combat','spear',0),('SpearSweep','combat','spear',0),('StaffStrike','combat','staff',0),('StaffIdle','combat','staff',1),('Hands','own',None,1),('StaffPass','own','staff',1)]
TWO={'SpearIdle','SpearThrust','SpearSweep','StaffStrike','StaffIdle'}
FPS=30; REG=np.array([.0035,.0035,.005,.0035,.0025,.002]); VMAX=200.
class Src:
    def __init__(s,k):
        n=dict(motion='human-motion/model/HumanMotion',daily='human-daily/model/HumanDaily',combat='human-combat/model/HumanCombat')[k]; b=open(A+n+'.glb','rb').read(); m=struct.unpack('<I',b[12:16])[0]; s.j=j=json.loads(b[20:20+m]); s.B=b[28+m:]; s.N=j['nodes']; s.par={c:i for i,x in enumerate(s.N) for c in x.get('children',[])}; s.I={x.get('name'):i for i,x in enumerate(s.N)}
        try: s.pr={x['name']:x for x in json.load(open(A+n+'.props.json'))}
        except FileNotFoundError: s.pr={}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; assert a['componentType']==5126 and 'byteStride' not in v
        return np.frombuffer(s.B,'<f4',a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype(float)
    def clip(s,name):
        a=next(x for x in s.j['animations'] if x['name']==name); D={}; T=0
        for c in a['channels']:
            p=a['samplers'][c['sampler']]; t=s.acc(p['input'])[:,0]; v=s.acc(p['output']); assert p.get('interpolation','LINEAR')!='CUBICSPLINE'; T=max(T,t[-1]); D[c['target']['node'],c['target']['path']]=(t,v)
        n=round(T*FPS)+1; ts=np.linspace(0,T,n); need=['hips','upperChest','head']+[q+b for q in('left','right') for b in('UpperArm','LowerArm','Hand','IndexDistal','RingDistal','ThumbDistal','UpperLeg','LowerLeg','Foot','Toes')]; out=[]
        def samp(i,p,t):
            d=D.get((i,p))
            if d is None: return None
            tt,v=d; k=min(max(np.searchsorted(tt,t,side='right')-1,0),len(tt)-1); k2=min(k+1,len(tt)-1); f=0 if k2==k else min(1,(t-tt[k])/(tt[k2]-tt[k])); x,y=v[k],v[k2]
            if p=='rotation' and x@y<0: y=-y
            return x*(1-f)+y*f
        for t in ts:
            G={}
            def g(i):
                if i in G: return G[i]
                x=s.N[i]; r=samp(i,'rotation',t); r=R.from_quat(r if r is not None else x.get('rotation',[0,0,0,1])); p=samp(i,'translation',t); p=np.array(x.get('translation',[0,0,0]),float) if p is None else p
                if i in s.par: q=g(s.par[i]); G[i]=(q[0]*r,q[1]+q[0].apply(p))
                else: G[i]=(r,p)
                return G[i]
            out.append({k:g(s.I[k]) for k in need if k in s.I})
        return ts,out
J=B.JOINTS; AX={'x':0,'y':1,'z':2}; POS={n:np.array(o,float) for n,p,o,*_ in J}
def rot(a,d): return R.from_rotvec(np.eye(3)[AX[a]]*np.radians(d))
def M(a,d):
    c,s=np.cos(np.radians(d)),np.sin(np.radians(d)); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[a])
ARM=['shoulder','armA','armB','forearm','wrist','hand']; FN=['fA1','fA2','fB1','fB2','th1']; LEG=['hipA','hipB','thigh','shin','ankle','foot']
WD=np.array([0,-np.sin(np.radians(B.GT)),np.cos(np.radians(B.GT))]) # 兵器尖端方向（零位）
def fkc(q,ns,s):
    """返回链上每个关节的累积旋转和位置（相对父躯体坐标）"""
    r=np.eye(3); p=None; out=[]
    for i,n in enumerate(ns):
        k=s+n; p=POS[k] if p is None else p+r@(POS[k]-pv); pv=POS[k]; r=r@M(B.JD[k][3],q[i]); out.append((r,p))
    return out
def lim(ns,s): return np.array([B.JD[s+n][4] for n in ns],float),np.array([B.JD[s+n][5] for n in ns],float)
D0=np.array([0,-1.,0]); GR={s:np.array([q*(B.SX-B.HX),B.Y_HAND,0]) for s,q in(('L',1),('R',-1))}
BOX=[('t',(0,373,0),(47,39,33)),('t',(0,378,-63),(35,49,26)),('t',(39,340,-72),(6,80,11)),('t',(-39,340,-72),(6,80,11)),('p',(0,309,-8),(58,20,32)),('p',(0,240,0),(62,42,23)),('h',(0,B.H.Y0+31,2),(48,34,41)),('h',(0,B.H.Y0+74,-4),(62,10,62))]
def near(P,r,q,m=3.):
    """点（躯干坐标，毫米）离身体各部分的侵入量"""
    e=[]
    for k,c,h in BOX:
        X=P
        if k=='p': X=(P-POS['torso'])@M('y',q['torso'])+POS['torso'] if False else (M('y',q['torso'])@(P-POS['torso']).T).T+POS['torso']
        if k=='h': X=(M('y',-q['neck'])@(P-POS['neck']).T).T+POS['neck']; X=(M('x',-q['head'])@(X-POS['head']).T).T+POS['head']
        d=np.abs(X-c)-np.array(h); s=np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0); e.append(np.maximum(0,r+m-s))
    return np.concatenate(e)
WL=dict(sword=(-24,172),dao=(-24,170),spear=(-131,245),staff=(-159,159))
def armpts(K,s,wp):
    f=lambda i,v:K[i][1]+K[i][0]@(np.array(v,float)*[1 if s=='L' else -1,1,1]-POS[s+ARM[i]]); X=B.SX
    P=[f(2,(X,B.Y_EL,0)),f(3,(X,276,0)),f(3,(X,252,0)),f(5,(X+4,B.Y_HAND,0))]; r=[25,22,21,20]
    if not wp: P.append(f(5,(X-3,B.Y_HAND-24,0))); r.append(17)
    if wp:
        g=f(5,(X-B.HX,B.Y_HAND,0)); d=K[5][0]@WD; a,b=WL[wp]; t=np.linspace(a,b,11); P+=[g+d*x for x in t]; r+=[7]*11
    return np.array(P),np.array(r,float)
def fing(s,a,b,t):
    """三个电机：a 食指+中指，b 无名指+小指，t 拇指；0 伸直 1 握紧"""
    m=1 if s=='L' else -1; return {s+'fA1':-m*93*a,s+'fA2':-m*96*a,s+'fB1':-m*93*b,s+'fB2':-m*96*b,s+'th1':-m*62*t}
def selfhit(K,s,g,d,wp):
    """兵器离持握手自己的上臂太近的量"""
    a,b=K[1][1],K[3][1]; u=b-a; P=g+np.outer(np.linspace(*WL[wp],13),d); t=np.clip((P-a)@u/(u@u),0,1); e=np.maximum(0,38-np.linalg.norm(P-a-np.outer(t,u),axis=1)); a=a+K[1][0]@np.array([0,0,-18.]); t=np.clip((P-a)@u/(u@u),0,1); return np.maximum(e,41-np.linalg.norm(P-a-np.outer(t,u),axis=1))
def solve(fn,q0,lo,hi,extra=()):
    best=None
    for s in [q0]+list(extra):
        r=least_squares(fn,np.clip(s,lo+.01,hi-.01),bounds=(lo,hi),x_scale=30,max_nfev=40,xtol=1e-4,ftol=1e-4)
        if best is None or r.cost<best.cost-1e-3: best=r
    return best.x
def retarget(c):
    name,src,wp,loop=c
    if src=='own': return OWN[name](c)
    BOX[-2:]=[('h',(0,B.H.Y0+31,2),(54,40,48)),('h',(0,B.H.Y0+74,-4),(68,15,68))] if name=='StaffStrike' else [('h',(0,B.H.Y0+31,2),(48,34,41)),('h',(0,B.H.Y0+74,-4),(62,10,62))] # 劈棍要离头远一点
    S=Src(src); ts,F=S.clip(name); n=len(ts); Q=[]; prev=None; err=[]; two=name in TWO
    pr=S.pr.get(name,{}).get('props',[]); ph=next((p for p in pr if p.get('bone')=='rightHand'),None); pl=next((p for p in pr if p.get('bone')=='leftHand'),None) if ph is None else None
    for f in F:
        T=f['upperChest'][0].as_matrix(); H=f['hips'][0].as_matrix(); q={}
        rel=H.T@T; w=np.degrees(np.arctan2(rel[0,2],rel[2,2])); q['torso']=np.clip(w,-55,55); PE=T@M('y',q['torso']).T
        h=T.T@f['head'][0].as_matrix(); fw=h[:,2]; q['neck']=np.clip(np.degrees(np.arctan2(fw[0],fw[2])),-75,75); q['head']=np.clip(-np.degrees(np.arcsin(np.clip(fw[1],-1,1))),-12,20)
        wd=None
        if ph: wd=T.T@(f['rightHand'][0]*R.from_quat(ph['rotation'])).apply([0,1,0])
        line=None; meet=None
        if name=='BaoQuan':
            # 两拳相抱：两手中点取人的位置（按臂长缩放），左右各让开半个手宽
            a_,b_=[T.T@(f[k+'Hand'][1]+f[k+'Hand'][0].apply([z*.08,0,0])-(f['leftUpperArm'][1]+f['rightUpperArm'][1])/2) for k,z in(('left',1),('right',-1))]; mid=(a_+b_)/2*180/519.; gap=np.linalg.norm(a_-b_); k=np.clip((gap-.12)/.55,0,1); k=k*k*(3-2*k); c0=np.array([0,B.Y_SH,0])+mid; c0[2]=max(c0[2],78)
            if k<1: h_=(a_-b_)/2*180/519.; meet={q_:c0+(z*np.array([27.,0,0]))*(1-k)+z*(h_+np.array([z*0+30*k,0,0]))*k for q_,z in(('L',1),('R',-1))}; meet['w']=1-k
        for s,sd,sg in(('R','right',-1),('L','left',1)):
            u=f[sd+'LowerArm'][1]-f[sd+'UpperArm'][1]; v=f[sd+'Hand'][1]-f[sd+'LowerArm'][1]; u=T.T@(u/np.linalg.norm(u)); v=T.T@(v/np.linalg.norm(v)); th=T.T@f[sd+'Hand'][0].apply([0,0,1]); fd=T.T@f[sd+'Hand'][0].apply([sg,0,0]); lo,hi=lim(ARM,s); p0=prev and np.array([prev[s+a] for a in ARM]); dl=.0
            tgt=wd if (s=='R' and wd is not None) else th; ww=.9 if (s=='R' and wd is not None) else .25
            def fn(x):
                K=fkc(x,ARM,s); e=[1.0*(K[2][0]@D0-u),1.2*(K[3][0]@D0-v)]
                if line is not None:
                    gp=K[5][1]+K[5][0]@(GR[s]-POS[s+'hand']); o,d,at=line; e=[.45*e[0],.45*e[1]]; e+=[(gp-(o+d*at))/14.,np.array([.8*(1-abs((K[5][0]@WD)@d))])]
                else: e.append(ww*(K[5][0]@WD-tgt)); e.append((.0 if (s=='R' and wd is not None) else .25)*(K[5][0]@D0-fd))
                if meet is not None: gp=K[5][1]+K[5][0]@(np.array([sg*B.SX,196,0])-POS[s+'hand']); w_=meet['w']; e=[(1-.7*w_)*e[0],(1-.7*w_)*e[1],.6*e[2],w_*(gp-meet[s])/25.]
                if s=='R' and wp: e.append((.9 if wp=='spear' else .3)*selfhit(K,s,K[5][1]+K[5][0]@(GR[s]-POS[s+'hand']),K[5][0]@WD,wp))
                P_,r_=armpts(K,s,wp if s=='R' else None); e.append(near(P_,r_,q)*.4)
                if line is not None or not two: e.append(.05*np.maximum(0,(28 if meet else 40)-np.linalg.norm(P_[1:4,None]-RP[None,:4],axis=2)).ravel() if (s=='L' and not two) else [0.])
                if p0 is not None: e.append((x-p0)*REG)
                else: e.append(x*.0008)
                return np.concatenate(e)
            st=[np.array(v+[20.]) for v in([-30,sg*20,0,-40,0.],[-90,sg*20,sg*-40,-60,0.],[-60,sg*60,sg*40,-60,sg*60.],[-150,sg*30,0,-60,sg*-60.])]
            x=solve(fn,st[0] if p0 is None else p0,lo,hi,st if p0 is None else ()); K=fkc(x,ARM,s)
            for a,b in zip(ARM,x): q[s+a]=float(b)
            if s=='R':
                RP=armpts(K,s,None)[0]
                if wd is not None: err.append(np.degrees(np.arccos(np.clip((K[5][0]@WD)@wd,-1,1))))
                if two:
                    # 左手沿杆的位置：按人的双手间距等比缩放
                    rh=f['rightHand'][1]+f['rightHand'][0].apply([-.08,0,0]); lh=f['leftHand'][1]+f['leftHand'][0].apply([.08,0,0]); d=K[5][0]@WD; at=(lh-rh)@(T@wd)*180/519.*1.0; at=np.sign(at or 1)*max(45,abs(at)); line=(K[5][1]+K[5][0]@(GR['R']-POS['Rhand']),d,at*1.0)
        for s,sd,sg in(('L','left',1),('R','right',-1)):
            u=f[sd+'LowerLeg'][1]-f[sd+'UpperLeg'][1]; v=f[sd+'Foot'][1]-f[sd+'LowerLeg'][1]; u=PE.T@(u/np.linalg.norm(u)); v=PE.T@(v/np.linalg.norm(v)); FR=PE.T@f[sd+'Foot'][0].as_matrix(); lo,hi=lim(LEG,s); p0=prev and np.array([prev[s+a] for a in LEG])
            def fn(x):
                K=fkc(x,LEG,s); e=[K[2][0]@D0-u,K[3][0]@D0-v,1.6*(K[5][0][:,1]-FR[:,1]),.5*(K[5][0][:,2]-FR[:,2])]; e.append((x-p0)*.0022 if p0 is not None else x*.0008); return np.concatenate(e)
            x=solve(fn,np.array([0,sg*2,-15,25,-10,0.]) if p0 is None else p0,lo,hi)
            for a,b in zip(LEG,x): q[s+a]=float(b)
        for s,sd in(('L','left'),('R','right')):
            cu=lambda b,n: float(np.clip(((f[sd+'Hand'][0].inv()*f[sd+b+'Distal'][0]).magnitude()*57.3-8)/n,0,1)); a_,b_,t_=cu('Index',190),cu('Ring',190),cu('Thumb',62)
            if (s=='R' and wd is not None) or two: a_=b_=t_=.93
            elif s=='L' and (wp in('sword','dao')): a_,b_,t_=0,1,.9
            q.update(fing(s,a_,b_,t_))
        q['_pe']=PE; Q.append(q); prev=q
    names=[j[0] for j in J if j[1]]; X=np.array([[q[k] for k in names] for q in Q]); PE=R.from_matrix([q['_pe'] for q in Q])
    from scipy.ndimage import gaussian_filter1d as gf
    X=gf(X,.7,axis=0,mode='wrap' if loop else 'nearest')
    if loop: X[-1]=X[0]
    P0,Y=ground(names,X,PE,loop)
    return dict(name=name,wp=wp,loop=loop,ts=ts,names=names,X=X,PE=PE.as_quat(),root=P0,air=Y,err=np.array(err))
def ground(names,X,PE,loop):
    from scipy.ndimage import gaussian_filter1d as gf
    n=len(X)
    # 根位置：脚踩地；单次动作锁住支撑脚
    sole=np.array([[a,0,b] for a in(-19,39) for b in(-45,55)],float); Y=[]; prevs=None; base=np.zeros(2)
    P0=[]
    for i in range(n):
        q=dict(zip(names,X[i])); r=PE[i].as_matrix(); fs={}
        for s,sg in(('L',1),('R',-1)):
            K=fkc([q[s+a] for a in LEG],LEG,s)[-1]; c=np.array([[sg*(B.LX+a),0,b] for a,_,b in sole])-POS[s+'foot']; fs[s]=(r@(K[1][:,None]-POS['pelvis'][:,None]+K[0]@c.T)).T
        lo={s:fs[s][:,1].min() for s in fs}; y=-min(lo.values()); sup=min(lo,key=lo.get) if prevs is None or abs(lo['L']-lo['R'])>3 else prevs; cur={s:fs[s][:,[0,2]].mean(0) for s in fs}
        if i==0: base=-(cur['L']+cur['R'])/2
        elif not loop: base=base+(last[sup]-cur[sup])
        last=cur; prevs=sup; P0.append((base[0],y,base[1])); Y.append((lo['L']-min(lo.values()),lo['R']-min(lo.values())))
    P0=np.array(P0); 
    if loop: P0[:,[0,2]]=0
    P0=gf(P0,.8,axis=0,mode='wrap' if loop else 'nearest')
    return P0,np.array(Y)
def pack_own(c,Q,ts,wp=None):
    names=[j[0] for j in J if j[1]]; X=np.array([[q.get(k,0.) for k in names] for q in Q]); PE=R.from_quat(np.tile([0,0,0,1.],(len(Q),1)))
    from scipy.ndimage import gaussian_filter1d as gf
    X=gf(X,1.2,axis=0,mode='wrap'); X[-1]=X[0]; P0,Y=ground(names,X,PE,True)
    return dict(name=c[0],wp=wp,loop=True,ts=ts,names=names,X=X,PE=PE.as_quat(),root=P0,air=Y,err=np.array([]))
STAND={s+k:v for s in'LR' for k,v in(('thigh',-14.),('shin',28.),('ankle',-14.))}
def smooth(t,ks):
    """关键帧 [(秒, 数组)]，段内缓入缓出"""
    ks=[(a,np.array(b,float)) for a,b in ks]
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: u=np.clip((t-a)/(b-a),0,1); return x+(y-x)*u*u*(3-2*u)
    return ks[-1][1]
def own_hands(c):
    """双手抬到胸前，依次：张掌、握拳、剑指、竖拇指、捏取"""
    P=[(0,0,0),(1,1,1),(0,1,.9),(1,1,0),(.55,.12,.62)]; T=8.; ks=[]
    for i,p in enumerate(P): ks+=[(i*1.6,p),(i*1.6+1.1,p)]
    ks.append((T,P[0])); ts=np.linspace(0,T,241); Q=[]
    for t in ts:
        a,b,h=smooth(t,ks); q=dict(STAND); sw=6*np.sin(2*np.pi*t/T*2)
        for s,m in(('L',1),('R',-1)): q.update({s+'shoulder':-38.,s+'armA':m*20.,s+'armB':m*-12.,s+'forearm':-98.,s+'wrist':m*(62.+sw),s+'hand':8+sw}); q.update(fing(s,a,b,h))
        Q.append(q)
    return pack_own(c,Q,ts)
def own_pass(c):
    """倒手舞棍：右手转棍，横过来时左手接，左手转完再交回。棍始终握在同一点，手指真的松开和握紧"""
    T=8.; ts=np.linspace(0,T,241); C=np.array([0,352,142.]); d=100.
    # 棍的转角（0 = 指向机器人左边），右手 0.5–3.4 秒，左手 4.4–7.3 秒
    ang=lambda t: smooth(t,[(0,[0]),(.6,[0]),(1.3,[-52]),(2.5,[232]),(3.4,[0]),(4.6,[0]),(5.3,[52]),(6.5,[-232]),(7.4,[0]),(8,[0])])[0]
    # 握紧程度和离手距离：交接时两只手都握着
    gR=lambda t:smooth(t,[(0,[1,0]),(3.9,[1,0]),(4.15,[0,0]),(4.6,[0,1]),(7.1,[0,1]),(7.55,[0,0]),(7.8,[1,0]),(8,[1,0])]); gL=lambda t:smooth(t,[(0,[1,0]),(.15,[1,0]),(.35,[0,0]),(.75,[0,1]),(3.1,[0,1]),(3.55,[0,0]),(3.8,[1,0]),(8,[1,0])])
    Q=[]; W=[]; p={'L':np.array([-60,25,-20,-80,-90.,20]),'R':np.array([-60,-25,20,-80,90.,20])}; HP={'R':C+[-d/2,0,0],'L':C+[d/2,0,0]}; AW={'R':np.array([-88,-62,-88.]),'L':np.array([88,-62,-88.])}
    for i,t in enumerate(ts):
        a=np.radians(ang(t)); dr=np.array([np.cos(a),np.sin(a),0]); q=dict(STAND); q.update(torso=0.,neck=0.,head=6.); G={'R':gR(t),'L':gL(t)}; hold='R' if t<4.0 or t>=7.7 else 'L'
        for s,sg in(('R',-1),('L',1)):
            g,aw=G[s]; tp=HP[s]+AW[s]*aw; act=s==hold or aw<.02; ds=dr if s=='R' else -dr; dd=ds if act else (ds*(1-aw)+np.array([.25*sg*-1,.95,.2])*aw); dd=dd/np.linalg.norm(dd); lo,hi=lim(ARM,s); p0=p[s]
            def fn(x):
                K=fkc(x,ARM,s); gp=K[5][1]+K[5][0]@(GR[s]-POS[s+'hand']); P_,r_=armpts(K,s,None); return np.concatenate([(gp-tp)/8.,3*(K[5][0]@WD-dd),.4*(K[3][0]@D0-np.array([-.12*sg,.0,.99])),near(P_[:4],r_[:4],q)*.25,.12*selfhit(K,s,gp,K[5][0]@WD if act else dr,'staff') if act else .12*np.maximum(0,30-np.abs((P_[:4]-C)@np.array([0,0,1.]))),(x-p0)*(.0008 if i==0 else .0015)])
            x=solve(fn,p0,lo,hi,[np.array([-60,sg*30,sg*-20,-80,r_,10.]) for r_ in(-90.,-45.,45.,90.)] if i==0 else ()); p[s]=x; q.update({s+k:float(v) for k,v in zip(ARM,x)}); q.update(fing(s,*(3*[.93*g])))
        Q.append(q)
    o=pack_own(c,Q,ts,'staff'); W=[]; er=[]
    for i,t in enumerate(ts):
        s='R' if t<4.0 or t>=7.7 else 'L'; F=frames(o,i); r_,t_=F[s+'hand']; g=t_+r_@(GR[s]-POS[s+'hand']); d_=r_@WD; ax=d_ if s=='R' else -d_; n_=np.array([0,0,1.])-ax*ax[2]; n_/=np.linalg.norm(n_); o_='L' if s=='R' else 'R'; g2=F[o_+'hand'][1]+F[o_+'hand'][0]@(GR[o_]-POS[o_+'hand']); u=np.clip((t-(3.6 if s=='R' else 7.3))/.4,0,1); u=u*u*(3-2*u) if (s=='R' and t<4.0) or s=='L' else 0.; W.append((np.stack([np.cross(n_,ax),n_,ax],1),(g+d_*d/2)*(1-u)+(g2-d_*d/2)*u))
        if (t<.12 or t>7.85 or 3.85<t<4.0): z=[F[k+'hand'][1]+F[k+'hand'][0]@(GR[k]-POS[k+'hand']) for k in'RL']; er.append(abs(np.linalg.norm(z[1]-z[0])-d))
    A_=np.array([r[:,2] for r,_ in W]); print('倒手：棍轴相邻两帧最大转角 %.1f°'%np.degrees(np.arccos(np.clip((A_[1:]*A_[:-1]).sum(1),-1,1))).max(),'原计划每帧最大 %.1f°'%max(abs(ang(a)-ang(b)) for a,b in zip(ts,ts[1:])))
    o['wpose']=W; print('倒手：交接时两手间距误差 %.1f mm'%max(er)); return o
OWN=dict(Hands=own_hands,StaffPass=own_pass)
# ---------- 检查 ----------
import os,pickle,hashlib; from manifold3d import Manifold,Mesh
import glob; CACHE='/out/geo-'+hashlib.md5(b''.join(open(f,'rb').read() for f in sorted(glob.glob('/out/p/*.npz')))+open('/w/bot.py','rb').read()).hexdigest()[:10]+'.pkl'
def arr(m): g=m.to_mesh(); return np.asarray(g.vert_properties,np.float32)[:,:3],np.asarray(g.tri_verts,np.uint32)
_G=None
def STOW(W): u=B.union([m for v in W['sword'].values() for m in v]).rotate((90,0,0)); return [u.translate((q*39.2,433,-72))^B.box(400,200,400,(0,520,0)) for q in(1,-1)]
def geo():
    global _G
    if _G is None and os.path.exists(CACHE): a_,b_,m_=pickle.load(open(CACHE,'rb')); un=lambda d:{k:Manifold(Mesh(vert_properties=v,tri_verts=t)) for k,(v,t) in d.items()}; _G=(un(a_),un(b_),m_)
    if _G is None:
        P,SO,SV,W=B.build(); L={}; mass={}
        for l,d in P.items():
            ms=[m for mt,v in d.items() if mt!='glow' for m in v]; sv=[(b,k) for a,b,h,k,j in SV if a==l]; L[l]=B.union(ms+[b for b,_ in sv]+(STOW(W) if l=='torso' else [])); g=0; c=np.zeros(3)
            for m in ms:
                x=min(m.surface_area()*1.2+.2*m.volume(),m.volume())*1.27e-3; g+=x; bb=np.array(m.bounding_box()); c+=x*(bb[:3]+bb[3:])/2
            for b,k in sv: x={'ST3215':55,'STS3032':20.6,'FS0307':4.4}[k]; bb=np.array(b.bounding_box()); g+=x; c+=x*(bb[:3]+bb[3:])/2
            mass[l]=[g,c]
        for l,x,p in(('torso',150,(0,380,-75)),('torso',45,(0,383,-48)),('head',45,(0,455,26)),('torso',20,(6.5,345,24)),('torso',110,(0,378,-60)),('pelvis',60,(0,309,-10))): mass[l][0]+=x; mass[l][1]=mass[l][1]+x*np.array(p,float)
        a=B.GT; WW={}
        for k,d in W.items(): WW[k]=B.union([m for mt,v in d.items() for m in v]).rotate((a,0,0)).translate((-(B.SX-B.HX),B.Y_HAND,0))
        L={k:m.simplify(.12) for k,m in L.items()}; WW={k:m.simplify(.12) for k,m in WW.items()}; _G=(L,WW,mass); pickle.dump(({k:arr(m) for k,m in L.items()},{k:arr(m) for k,m in WW.items()},mass),open(CACHE,'wb'))
    return _G
def frames(c,i):
    q=dict(zip(c['names'],c['X'][i])); G={'pelvis':(R.from_quat(c['PE'][i]).as_matrix(),c['root'][i])}
    for n,p,o,a,*_ in J[1:]: r,t=G[p]; G[n]=(r@M(a,q[n]),t+r@(POS[n]-POS[p]))
    return G
ADJ={(n,p) for n,p,*_ in J if p}|{(p,n) for n,p,*_ in J if p}
def place(m,r,t,o): return m.transform(np.c_[r,t-r@o])
def side(l): return l[0] if l[1:] in('hand',*FN) else None
def check(a):
    c,i=a; L,W,_=geo(); G=frames(c,i); X={l:place(m,*G[l],POS[l]) for l,m in L.items()}
    if c.get('wpose'): r_,t_=c['wpose'][i]; X['兵器']=place(W[c['wp']],r_,t_,np.array([-(B.SX-B.HX),B.Y_HAND,0]))
    elif c['wp']: X['兵器']=place(W[c['wp']],*G['Rhand'],POS['Rhand'])
    bb={l:np.array(m.bounding_box()) for l,m in X.items()}; ns=list(X); out=[]
    for x in range(len(ns)):
        for y in range(x+1,len(ns)):
            a_,b_=ns[x],ns[y]
            ha,hb=side(a_),side(b_)
            if ha and ha==hb: continue
            if '兵器' in(a_,b_) and ((ha or hb)=='R' or ((ha or hb)=='L' and (c['name'] in TWO or c.get('wpose')))): continue
            if (bb[a_][:3]<bb[b_][3:]).all() and (bb[b_][:3]<bb[a_][3:]).all():
                v=(X[a_]^X[b_]).volume()
                if v>20: out.append((a_,b_,v,(a_,b_) in ADJ))
    return i,out
def rest():
    L,_,_=geo(); return {(a,b):v for a in L for b in L if a<b and (v:=(L[a]^L[b]).volume())>5}
def com(c,i):
    _,_,ms=geo(); G=frames(c,i); m=sum(v[0] for v in ms.values()); return sum(G[l][1]*g+G[l][0]@(k-g*POS[l]) for l,(g,k) in ms.items())/m,G
def stab(c):
    """重心投影到支撑脚轮廓的距离（毫米，正数在里面）"""
    from scipy.spatial import ConvexHull
    out=[]
    for i in range(len(c['ts'])):
        x,G=com(c,i); pts=[]
        for s,sg,k in(('L',1,0),('R',-1,1)):
            if c['air'][i][k]<4: pts+= [(G[s+'foot'][1]+G[s+'foot'][0]@(np.array([sg*(B.LX+a),0,b])-POS[s+'foot']))[[0,2]] for a in(-19,39) for b in(-45,55)]
        h=ConvexHull(np.array(pts)); out.append(-(h.equations[:,:2]@x[[0,2]]+h.equations[:,2]).max())
    return np.array(out)
def VM(c): return np.array([400. if n[1:] in FN else VMAX for n in c['names']])
def retime(c):
    """只在关节超速的地方放慢：每一小段的时长取 max(原时长, 最大转角/VMAX)，再抹平"""
    from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mf
    dt=np.diff(c['ts']); need=(np.abs(np.diff(c['X'],axis=0))/VM(c)).max(1); md='wrap' if c['loop'] else 'nearest'; k=np.maximum(1,need/dt); k=np.maximum(k,gf(mf(k,3,mode=md),1.2,mode=md)); return np.r_[0,np.cumsum(dt*k)]
def run(only=None,step=1,verbose=True):
    cl=[c for c in CL if not only or c[0] in only]
    with Pool(3) as p:
        C=p.map(retarget,cl,chunksize=1); sp=lambda c:step*(3 if len(c['ts'])>150 else 1); jobs=[(c,i) for c in C for i in range(0,len(c['ts']),sp(c))]; res=p.map(check,jobs,chunksize=4); st=p.map(stab,C,chunksize=1)
    H={c['name']:{} for c in C}; fr={c['name']:set() for c in C}
    for (c,_),(i,o) in zip(jobs,res):
        for a,b,v,adj in o:
            if v>(150 if adj else 40): d=H[c['name']]; k=a+'×'+b; d[k]=max(d.get(k,0),v); fr[c['name']].add(i)
    for c,s in zip(C,st):
        dt=c['ts'][1]-c['ts'][0]; V=np.abs(np.diff(c['X'],axis=0)).max(0)/dt; k=int((V/VM(c)).argmax()); c['vmax']=float(V[k]); c['vj']=c['names'][k]; c['rt']=retime(c); c['hits']=H[c['name']]; c['stab']=s; c['hitframes']=len(fr[c['name']])/len(range(0,len(c['ts']),sp(c)))
        if verbose: print(f"{c['name']:12s} {c['ts'][-1]:.2f}s 最快 {c['vj']}{V[k]:5.0f}°/s 真机 {c['rt'][-1]:.1f}s 兵器偏差 {np.median(c['err']) if len(c['err']) else 0:3.0f}/{c['err'].max() if len(c['err']) else 0:3.0f}° 重心在内 {100*(s>0).mean():3.0f}% 碰撞帧 {100*c['hitframes']:3.0f}%",{k:round(v) for k,v in sorted(c['hits'].items(),key=lambda x:-x[1])[:7]})
    return C
if __name__=='__main__':
    t=time.time(); print('零位重叠',{k:round(v) for k,v in rest().items()}); m=geo()[2]; print('总重估计 %.0f g'%sum(v[0] for v in m.values()),'重心',(sum(v[1] for v in m.values())/sum(v[0] for v in m.values())).round(1))
    C=run(sys.argv[1:] or None); print('%.0fs'%(time.time()-t)); import pickle; len(sys.argv)<2 and pickle.dump(C,open('/out/clips.pkl','wb')); w=[c for c in C if len(c['err'])]; w and print('GT',B.GT,'兵器偏差中位',round(float(np.median(np.concatenate([c['err'] for c in w]))),1))
