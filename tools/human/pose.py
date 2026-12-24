"""关键姿势 → 骨骼动画。写动作时只摆身体、手和脚的位置，手臂和腿由反向运动学求出，所以手能对准道具，踩地的脚不滑。

坐标：x 向角色左边，y 向上，z 向前。手的朝向用两个方向表示：f 手指方向，t 拇指一侧的方向（握着刀剑时就是刀尖方向）。
手的位置指掌心，可以相对不同的东西：
  c 胸口（两肩中点，随上身转，单位是臂长）   s 自己的肩关节（同上）   w 站立时的两肩中点（不随身体动，单位是臂长）
  W 地面（米，按胯高缩放）   m 嘴（随头转，单位是头高）   h 胯（随胯转，单位是臂长）
  R/L 另一只手里的道具（米）   O 双手抱的物体（米）
"""
import numpy as np,math
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from anims import align,pack,gait
HIP=.976; I3=R.identity(); V=lambda *a:np.array(a,float)
def E(x=0,y=0,z=0): return R.from_euler('y',y,degrees=True)*R.from_euler('x',x,degrees=True)*R.from_euler('z',z,degrees=True)
def unit(v): return v/(np.linalg.norm(v)+1e-12)
def basis(s,f,t):
    """静止时手指朝 (s,0,0)、拇指侧朝 +z；返回把它转到 f、t 的旋转，以 t 为准"""
    t=unit(V(*t)); f=V(*f); f=unit(f-t*(f@t)); return R.from_matrix(np.stack([f,t,np.cross(f,t)],1)@np.stack([V(s,0,0),V(0,0,1),np.cross(V(s,0,0),V(0,0,1))],1).T)
def curve(ts,v,T,loop):
    """经过关键值、不过冲的平滑曲线。循环动作首尾相接，单次动作两端停住"""
    ts=np.array(ts,float); v=np.array(v,float).reshape(len(ts),-1)
    if len(ts)==1: return lambda t:np.repeat(v,len(np.atleast_1d(t)),0)
    if loop: x=np.r_[ts-T,ts,ts+T]; y=np.r_[v,v,v]
    else: x=np.r_[ts[0]-.3,ts,ts[-1]+.3]; y=np.r_[v[:1],v,v[-1:]]
    p=PchipInterpolator(x,y,axis=0); return lambda t:p(np.atleast_1d(t))
# 手型：食指、中指、无名指、小指的弯曲，拇指内收，拇指弯曲
GRIP=dict(open=(6,6,8,10,8,4),flat=(0,0,0,0,2,0),relax=(16,20,24,28,12,10),hold=(66,68,70,72,34,34),fist=(80,80,80,80,40,40),cup=(38,40,42,46,30,18),big=(24,24,26,28,22,12),pinch=(44,52,62,70,32,26),point=(2,74,76,78,38,40),trig=(34,68,70,72,34,30),pen=(46,52,64,70,30,30),two=(2,2,76,78,40,42),thumb=(80,80,80,80,-18,0),hook=(58,58,58,58,12,10),wide=(-4,-4,-4,-2,-8,-4))
class Body:
    def __init__(s,m,B):
        s.m=m; s.B=B; s.J=J=m['J']; s.N=m['names']; x=s.x={k:v[1] for k,v in J.items()}; s.sh=(x['leftUpperArm']+x['rightUpperArm'])/2; s.a1=np.linalg.norm(x['leftLowerArm']-x['leftUpperArm']); s.a2=np.linalg.norm(x['leftHand']-x['leftLowerArm']); s.A=s.a1+s.a2; s.L=x['leftUpperLeg'][1]-x['leftFoot'][1]; s.k=x['hips'][1]/HIP; s.hh=m['hh']; s.fs=B['foot']*m.get('sc',1)
        my=B['head']['mouth'][0]; s.mouth=m['O']+m['hh']*V(0,my,float(m['C'].Z(0,my))); s.g={}
        for sd,q in(('left',1),('right',-1)): kn=np.mean([x[sd+f+'Proximal'] for f in('Index','Middle','Ring','Little')],0)-x[sd+'Hand']; s.g[q]=V(kn[0]*.80,kn[1]-.024*s.k,kn[2])
    def frame(s,G,k,side,st):
        """参照系的原点、旋转、单位长度"""
        x=s.x; u=G['upperChest']
        if k=='c': return u[1]+u[0].apply(s.sh-x['upperChest']),u[0],s.A
        if k=='s': return u[1]+u[0].apply(x[('left' if side>0 else 'right')+'UpperArm']-x['upperChest']),u[0],s.A
        if k=='w': return s.sh,I3,s.A
        if k=='W': return V(0,0,0),I3,s.k
        if k=='m': h=G['head']; return h[1]+h[0].apply(s.mouth-x['head']),h[0],s.hh
        if k=='h': h=G['hips']; return h[1],h[0],s.A
        if k in 'RL': return st[k]
        if k=='O': return st['O']
    def foot(s,side,f):
        """脚的位置 (左右, 前后, 离地, 外八, 踮脚)：踮脚时以脚掌为支点，勾脚时以脚跟为支点"""
        sd='left' if side>0 else 'right'; an=s.x[sd+'Foot']; X,z,l,yw,p=f; heel=V(0,-an[1],-.045*s.fs-an[2]); ball=V(0,-an[1],s.x[sd+'Toes'][2]-an[2]); pv=ball if p>0 else heel
        q=R.from_euler('y',yw,degrees=True); r=q*R.from_euler('x',p,degrees=True); return V(X*s.L,l*s.L+an[1],z*s.L+an[2])+q.apply(pv)-r.apply(pv),r,q
class Clip:
    """keys: [(秒, {通道: 值})]。通道没写就沿用自己前后的关键值"""
    def __init__(s,name,zh,T,keys,loop=False,props=(),scene=(),events=None,gait=None,br=0,note='',cam=None,lim=66,move=''):s.lim,s.move=lim,move; s.name,s.zh,s.T,s.loop,s.props,s.scene,s.events,s.gait,s.br,s.note,s.cam=name,zh,T,loop,list(props),list(scene),events or {},gait,br,note,cam; s.keys=[(0,{})]+list(keys)
SHW=.105  # 站立时脚离中线的距离（腿长的比例）
def dflt(b):
    w=abs(b.x['leftUpperLeg'][0])/b.L
    return dict(hp=(0,0,0),hr=(0,0,0),sp=(0,0,0),hd=(0,0,0),R=('s',(-.13,-.99,.08),(0,-1,.12),(.25,0,1)),L=('s',(.13,-.99,.08),(0,-1,.12),(-.25,0,1)),Re=(-.45,-.6,-1),Le=(.45,-.6,-1),Rg='relax',Lg='relax',Rf=(-w*1.12,0,0,-6,0),Lf=(w*1.12,0,0,6,0),O=None)
def smooth(v,loop,f=1):
    """手的朝向和手肘绕肩腕连线的转角，沿时间抹平，去掉突然翻转"""
    from scipy.ndimage import gaussian_filter1d as gf
    n=len(v)-1; idx=[i%n for i in range(3*n+1)] if loop else [0]*8+list(range(n+1))+[n]*8; off=n if loop else 8
    q=np.array([v[i][0].as_quat() for i in idx])
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]=-q[i]
    q=gf(q,1.1*f,axis=0,mode='nearest'); q/=np.linalg.norm(q,axis=1,keepdims=True)
    e=v[idx[0]][2]; E_=[];th=[]; pu=v[idx[0]][1]
    for i in idx:
        _,u,p=v[i]; x=np.cross(pu,u); e=R.from_rotvec(x/(np.linalg.norm(x)+1e-12)*math.atan2(np.linalg.norm(x),pu@u)).apply(e) if np.linalg.norm(x)>1e-9 else e; e=unit(e-u*(e@u)); pu=u; E_.append((e,np.cross(u,e))); th.append(math.atan2(p@E_[-1][1],p@e))
    th=gf(np.unwrap(th),2.6*f,mode='nearest'); pl=[a*math.cos(x)+b*math.sin(x) for (a,b),x in zip(E_,th)]
    return [R.from_quat(q[off+i]) for i in range(n+1)],[pl[off+i] for i in range(n+1)]
def solve(b,c,fps=30):
    m=b.m; T=c.T; D=dflt(b); base=None
    if c.gait: gt,GQ,ghp,_=gait(c.gait,m,b.B); T=c.T=float(gt[-1]); t=gt; n=len(t)-1
    else: n=max(2,int(round(T*fps))); t=np.arange(n+1)/n*T
    ch={k:[] for k in D}
    for tt,d in c.keys:
        for k,v in d.items(): assert k in D,(c.name,k); ch[k]=[q for q in ch[k] if q[0]!=tt]+[(tt,v)]
    for k in D:
        ch[k].sort(key=lambda q:q[0])
        if D[k] is not None and (not ch[k] or ch[k][0][0]>0): ch[k]=[(0,D[k])]+ch[k] if not ch[k] or not c.loop else ch[k]
        ch[k].sort(key=lambda q:q[0])
        if c.loop and len(ch[k])>1 and abs(ch[k][-1][0]-T)<1e-6: ch[k].pop()
    num={}
    for k in ch:
        z=[q[0] for q in ch[k]]; assert all(y-x>1e-6 for x,y in zip(z,z[1:])) and (not z or z[-1]<T+1e-6),(c.name,k,z,T)
    for k in('hp','hr','sp','hd','Re','Le','Rf','Lf'): num[k]=curve([q[0] for q in ch[k]],[q[1] for q in ch[k]],T,c.loop)(t)
    for k in('Rg','Lg'): num[k]=curve([q[0] for q in ch[k]],[GRIP[q[1]] if isinstance(q[1],str) else q[1] for q in ch[k]],T,c.loop)(t)
    rec={}; SM=None
    Q={x:[] for x in b.N}; HP=[]; st={}; rep=dict(miss=0,bend=0,twist=0,leg=0); atr=[]
    def hand(key,i,side):
        P=[];q=[]
        for tt,v in ch[key]:
            if callable(v): v=v(t[i])
            fr,p,f,th=v[:4]; o,r,u=b.frame(G,fr,side,st); P.append(o+r.apply(V(*p)*u)); w=(r*(f if isinstance(f,R) else basis(side,f,th))).as_quat(); q.append(w if not q or w@q[-1]>=0 else -w)
        ts=[a[0] for a in ch[key]]
        if len(ts)==1: return P[0],R.from_quat(q[0])
        u=t[i]; n_=len(q)
        if c.loop: ts2=ts+[ts[0]+T]; q=q+[q[0]]; u=(u-ts[0])%T+ts[0]
        else: ts2=ts; u=min(max(u,ts[0]),ts[-1])
        k=min(len(ts2)-2,max(0,int(np.searchsorted(ts2,u,side='right'))-1)); w=(u-ts2[k])/(ts2[k+1]-ts2[k]); w=.5*w+.5*w*w*(3-2*w); A_,B2=R.from_quat(q[k]),R.from_quat(q[k+1])
        return curve(ts,P,T,c.loop)(t[i])[0],A_*R.from_rotvec((A_.inv()*B2).as_rotvec()*w)
    for ps in(0,1):
        Q={x:[] for x in b.N}; HP=[]; st={}; rep=dict(miss=0,bend=0,twist=0,leg=0); atr=[]
        for i in range(n+1):
            P={}; G={}; B_=math.sin(2*math.pi*t[i]/T*max(1,round(T/3.6))) if c.br else 0
            if c.gait: P['hips']=R.from_quat(GQ['hips'][i] if len(GQ['hips'])>1 else GQ['hips'][0]); hp=ghp[i]
            else: P['hips']=E(*num['hr'][i]); hp=b.x['hips']+num['hp'][i]*b.L
            sp=num['sp'][i]
            if c.gait:
                y=R.from_quat(GQ['hips'][i]).as_euler('yxz',degrees=True); sp=sp+V(-y[1]*.7,-y[0]*1.0,-y[2]*.9)
            for a,w in(('spine',.34),('chest',.36),('upperChest',.30)): P[a]=E(*(sp*w))*E(B_*c.br*(-.9 if a=='chest' else .4))
            def go(x):
                p,q=b.J[x]; r=P.get(x,I3); G[x]=(r,hp) if p is None else (G[p][0]*r,G[p][1]+G[p][0].apply(q-b.J[p][1]))
            for a in('hips','spine','chest','upperChest'): go(a)
            hw=E(*num['hd'][i]); rel=G['upperChest'][0].inv()*hw; P['neck']=R.from_rotvec(rel.as_rotvec()*.42); go('neck'); P['head']=G['neck'][0].inv()*hw; go('head')
            if ch['O']:
                Po=[];qo=[]
                for tt,v in ch['O']:
                    if callable(v): v=v(t[i])
                    o,r,u=b.frame(G,v[0],1,st); Po.append(o+r.apply(V(*v[1])*u)); w=(r*E(*v[2])).as_quat(); qo.append(w if not qo or w@qo[-1]>=0 else -w)
                ts=[a[0] for a in ch['O']]; st['O']=(curve(ts,Po,T,c.loop)(t[i])[0],R.from_quat(curve(ts,qo,T,c.loop)(t[i])[0]),b.k)
            dep=any((not callable(v)) and v[0]=='L' for _,v in ch['R']); order=(('L',1),('R',-1)) if dep else (('R',-1),('L',1))
            for key,s in order:
                sd='left' if s>0 else 'right'; p,rh=hand(key,i,s); rh=SM[key][0][i] if ps else rh; st[key]=(p,rh*HAND[s],b.k)
                for pas in range(3):
                    wr=p-rh.apply(b.g[s]); uc=G['upperChest']; S0=uc[1]+uc[0].apply(b.x[sd+'UpperArm']-b.x['upperChest']); d=uc[0].inv().apply(wr-S0); D_=np.linalg.norm(d); e=d/D_; far=min(1,D_/b.A)
                    up=22*max(0,e[1])**1.0*far-4*(1-max(0,e[1])); fw=16*max(0,e[2])*far**2+8*max(0,-s*e[0])*far; P[sd+'Shoulder']=R.from_euler('y',-s*fw,degrees=True)*R.from_euler('z',s*up,degrees=True); go(sd+'Shoulder'); g=G[sd+'Shoulder']; S0=g[1]+g[0].apply(b.x[sd+'UpperArm']-b.x[sd+'Shoulder'])
                    d=wr-S0; D_=np.linalg.norm(d); mx=b.A*.992; miss=(D_-mx)/b.k
                    D2=min(D_,mx); lo=abs(b.a1-b.a2)+.04*b.A; D2=max(D2,lo); u=d/D_; pl=uc[0].apply(num[key+'e'][i]); pl=unit(pl-u*(pl@u)); pl=unit(SM[key][1][i]-u*(SM[key][1][i]@u)) if ps else pl; uu=u; a=(b.a1**2-b.a2**2+D2**2)/(2*D2); h=math.sqrt(max(0,b.a1**2-a*a)); el=u*a+pl*h; w=u*D2-el; nz=unit(np.cross(u,-pl)); X0=V(s,0,0); N0=V(0,-s,0); fr=lambda x,z:np.stack([x,z,np.cross(x,z)],1); inv=fr(X0,N0).T
                    ff=rh.apply(V(s,0,0)); wu=unit(w); an=math.acos(np.clip(ff@wu,-1,1)); ex=an-math.radians(c.lim)
                    if ex<=0 or pas==2 or ps: break
                    rh=R.from_rotvec(unit(np.cross(ff,wu))*ex)*rh; st[key]=(p,rh*HAND[s],b.k)
                rec.setdefault(key,[]).append((rh,uu,pl)) if not ps else None; rep['miss']=max(rep['miss'],miss); RU=R.from_matrix(fr(unit(el),nz)@inv); RL=R.from_matrix(fr(unit(w),nz)@inv); q=(RL.inv()*rh).as_quat(); an=math.degrees(2*math.atan2(q[0],q[3])); an=(an+180)%360-180; RL=RL*R.from_euler('x',an*.55*min(1,(180-abs(an))/55),degrees=True); P[sd+'UpperArm']=g[0].inv()*RU; P[sd+'LowerArm']=RU.inv()*RL; P[sd+'Hand']=RL.inv()*rh
                rep['twist']=max(rep['twist'],abs(an)); rep['bend']=max(rep['bend'],math.degrees(math.acos(np.clip(rh.apply(X0)@unit(w),-1,1)))); F=num[key+'g'][i]
                for j,fn in enumerate(('Index','Middle','Ring','Little')):
                    for kn,mm in(('Proximal',.9),('Intermediate',1.15),('Distal',.7)): P[sd+fn+kn]=R.from_euler('z',-s*F[j]*mm,degrees=True)
                P[sd+'ThumbMetacarpal']=R.from_euler('y',s*F[4]*.55,degrees=True)*R.from_euler('z',-s*F[4]*1.0,degrees=True); P[sd+'ThumbProximal']=R.from_euler('y',s*F[5]*.9,degrees=True); P[sd+'ThumbDistal']=R.from_euler('y',s*F[5]*1.1,degrees=True)
            if c.gait:
                for sd in('left','right'):
                    for z in('UpperLeg','LowerLeg','Foot','Toes'): v=GQ[sd+z]; P[sd+z]=R.from_quat(v[i] if len(v)>1 else v[0])
            else:
                for key,s in(('Lf',1),('Rf',-1)):
                    sd='left' if s>0 else 'right'; an,fr_,yq=b.foot(s,num[key][i]); hr=P['hips']; hj=hp+hr.apply(b.x[sd+'UpperLeg']-b.x['hips']); a=b.x[sd+'LowerLeg']-b.x[sd+'UpperLeg']; bb=b.x[sd+'Foot']-b.x[sd+'LowerLeg']; d=an-hj; D_=np.linalg.norm(d); full=np.linalg.norm(a+bb); rep['leg']=max(rep['leg'],(D_-full)/b.k); D_=min(D_,full*.9995); lo,hi=0.,2.75
                    for _ in range(32): mid=(lo+hi)/2; r=np.linalg.norm(a+R.from_euler('x',mid).apply(bb)); lo,hi=(mid,hi) if r>D_ else (lo,mid)
                    kn=R.from_euler('x',lo); hx=hr.apply(V(1,0,0)); fx=yq.apply(V(1,0,0)); th=align(a+kn.apply(bb),V(1.,0,0),d,unit(hx*.5+fx*.5)); P[sd+'UpperLeg']=hr.inv()*th; P[sd+'LowerLeg']=kn; P[sd+'Foot']=(th*kn).inv()*fr_; pt=num[key][i][4]; P[sd+'Toes']=R.from_euler('x',-max(0,min(pt,60)) if num[key][i][2]<.03 else -max(0,min(pt,60))*max(0,1-num[key][i][2]*12),degrees=True)
            HP.append(hp)
            for z in b.N: Q[z].append(P.get(z,I3).as_quat())
            atr.append({k:(st[k][0]/b.k,st[k][1]) for k in 'RLO' if k in st})
        if ps==0: SM={k:smooth(v,c.loop,fps/30) for k,v in rec.items()}
    return (t,pack(Q),np.array(HP)),rep,atr
# 握持坐标系：道具的 Y 轴对应拇指侧，X 轴对应手指方向
HAND={s:R.from_matrix(np.stack([V(s,0,0),V(0,0,1),np.cross(V(s,0,0),V(0,0,1))],1)) for s in(1,-1)}

def lf(f,p): return tuple(np.cross(V(*p),V(*f)))   # 左手：由手指方向和掌心方向求拇指方向
def rf(f,p): return tuple(np.cross(V(*f),V(*p)))
def r_(fr,pos,f,t=None,palm=None): return (fr,pos,f,t or rf(f,palm))
def l_(fr,pos,f,t=None,palm=None): return (fr,pos,f,t or lf(f,palm))
def mi(k): m=lambda v:(-v[0],v[1],v[2]); return (k[0],m(k[1]),m(k[2]),m(k[3]))   # 右手姿势镜像成左手，反过来也行
class P:
    """道具：id 是素材库里的模型。ax 是道具在手里的朝向：
      x 刀剑、斧、锤、杆（Y 轴朝拇指侧，X 轴朝手指）  z 枪、弓（Z 轴朝手指）  s 盾（Z 轴朝手背）  f 钥匙（Y 轴朝手指）  h 提着的横把手（Z 轴朝拇指，Y 轴朝手背一侧的上方）  p 笔、勺、筷子（尖端从指间伸出）  c 杯瓶（Y 轴朝拇指侧，杯身在掌心前）
    off 道具上放进掌心的点；r 杯身半径；mv 再往（手指、拇指、掌心）方向挪；hand 为 W 时固定在场景里，为 O 时双手抱着"""
    def __init__(s,id,hand='R',ax='x',off=(0,0,0),r=0,mv=(0,0,0),rot=(0,0,0),show=None,pos=(0,0,0),yaw=0,track=None,node=None,scale=1): s.__dict__.update(id=id,hand=hand,ax=ax,off=off,r=r,mv=mv,rot=rot,show=show,pos=pos,yaw=yaw,track=track,node=node,scale=scale)
    def grip(s):
        q=1 if s.hand=='L' else -1; M=R.from_matrix
        A_=dict(x=I3,c=I3,z=R.from_euler('y',90,degrees=True),f=R.from_euler('z',-90,degrees=True),h=R.from_matrix(np.stack([V(0,0,-1),V(-1,0,0),V(0,1,0)],1)),s=R.from_euler('y',0 if q<0 else 180,degrees=True))
        if s.ax=='p': y=unit(V(-.72,.35,-.60*q)); x=unit(np.cross(y,V(0,0,q))); a=M(np.stack([x,y,np.cross(x,y)],1))
        else: a=A_[s.ax]
        a=a*E(*s.rot); mv=V(s.mv[0],s.mv[1],s.mv[2]*q)+V(0,0,q*max(0,s.r-.014 if s.r else 0)); return mv-a.apply(V(*s.off)*s.scale),a
    def at(s,pos,f,t):
        """手放在哪里，道具才正好在场景的 pos 处"""
        q=1 if s.hand=='L' else -1; o,_=s.grip(); G=basis(q,f,t)*HAND[q]; return ('W',tuple(V(*pos)-G.apply(o)),f,t)
