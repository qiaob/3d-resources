"""MuJoCo 物理验证。ST3215 用 Rhoban/bam 对 12V 实物辨识的参数（m1）；STS3032 和 2g 舵机没有辨识数据，按商品页的扭矩、转速估算。"""
import numpy as np, mujoco, sys, json, pickle, time
from multiprocessing import Pool
import bot as B, motion as M
POS=M.POS; JN=[j for j in B.JOINTS if j[1]]
# 电机：tau=(kt/R)(U*占空比-kt*w)，再受堵转扭矩限制
ST=dict(kt=2.226,R=4.062,U=12.,lim=2.94,arm=.028,fr=.2,dm=.0385,err=5.)
def small(stall,w0,arm,fr): kt=1.; return dict(kt=6/w0,R=(6/w0)*6/stall,U=6.,lim=stall,arm=arm,fr=fr,dm=0.,err=4.)
SS=small(.44,11.6,.0015,.02)
def fingers(kgcm): st=kgcm*.0981; return small(st,17.,4e-6,st*.06)
def typ(n): return 'FS0307' if n[1:] in M.FN else 'SS' if n[1:] in('wrist','hand') or n in('neck','head') else 'ST'
RHO=1.24e-6 # kg/mm3
def comps():
    """每个连杆的零件：(质量 kg, 重心 mm, 外包尺寸 mm)"""
    P,SO,SV,W=B.build(); C={j[0]:[] for j in B.JOINTS}
    bb=lambda m:(lambda b:((b[:3]+b[3:])/2,b[3:]-b[:3]))(np.array(m.bounding_box()))
    for l,d in P.items():
        for mt,v in d.items():
            for m in v:
                if m.volume()>1 and mt!='glow': C[l].append((min(m.surface_area()*1.2+.2*m.volume(),m.volume())*1.27e-6,*bb(m)))
    for l,b,h,k,j in SV: C[l].append(({'ST3215':.055,'STS3032':.0206,'FS0307':.0044}[k],*bb(b)))
    for l,m,p,s in(('torso',.150,(0,380,-75),(35,75,21)),('torso',.045,(0,383,-48),(60,65,15)),('head',.045,(0,455,26),(58,36,5)),('torso',.020,(6.5,345,24),(20,20,4)),('torso',.110,(0,378,-60),(56,80,20)),('pelvis',.060,(0,309,-10),(100,30,30))): C[l].append((m,np.array(p,float),np.array(s,float)))
    WW={k:[(m.volume()*RHO,*bb(m)) for v in d.values() for m in v] for k,d in W.items()}
    return C,WW
def inert(cs,o):
    m=sum(c[0] for c in cs); c=sum(x[0]*x[1] for x in cs)/m; I=np.zeros((3,3))
    for q,p,s in cs: d=p-c; I+=q*(np.diag([(s[1]**2+s[2]**2),(s[0]**2+s[2]**2),(s[0]**2+s[1]**2)])/12+np.eye(3)*(d@d)-np.outer(d,d))
    I*=1e-6; I+=np.eye(3)*1e-9; return m,(c-o)/1000,I
f=lambda v:' '.join('%.6g'%x for x in np.ravel(v))
def inx(cs,o): m,c,I=inert(cs,o); return f'<inertial pos="{f(c)}" mass="{m:.6g}" fullinertia="{f([I[0,0],I[1,1],I[2,2],I[0,1],I[0,2],I[1,2]])}"/>'
def xml(C,W,fixed=True,wp=None,free=False,fin=None,mu=.8,**_):
    ch={}
    for j in B.JOINTS: ch.setdefault(j[1],[]).append(j)
    fin=fin or fingers(.11); act=[]; eq=[]
    def geoms(n):
        o=POS[n]; k=n[1:]; q=1 if n[0]=='L' else -1; X=q*B.SX; g=''
        G=lambda a:f'<geom {a} contype="2" conaffinity="4" friction="{mu} .01 .0002" condim="4" solref=".004 1" mass="0"/>'; cap=lambda a,b,r:G(f'type="capsule" fromto="{f((np.array(a,float)-o)/1000)} {f((np.array(b,float)-o)/1000)}" size="{r/1000}"')
        bx=lambda c,s:G(f'type="box" pos="{f((np.array(c,float)-o)/1000)}" size="{f(np.array(s)/2000)}"')
        XP=q*(B.SX+B.PX)
        if n in('pelvis','torso','head') or k in('forearm','hand','shin','thigh'): # 摔倒时才会碰到地面的外壳
            a=np.min([c_-s_/2 for _,c_,s_ in C[n]],0); b_=np.max([c_+s_/2 for _,c_,s_ in C[n]],0); g+=f'<geom type="box" pos="{f(((a+b_)/2-o)/1000)}" size="{f((b_-a)/2000)}" contype="8" conaffinity="0" friction=".5 .01 .001" condim="4" mass="0"/>'
        if k=='foot': g+=f'<geom type="box" pos="{f((np.array([q*50,3,5])-o)/1000)}" size=".029 .003 .05" contype="1" conaffinity="1" friction=".8 .01 .001" condim="4" mass="0"/>'
        if k=='hand' and free: g+=bx((q*84.2,200,0),(19.4,22,31))+bx((q*71.5,211.3,0),(22,3.6,15))+cap((q*74.2,194,-12),(q*74.2,194,12),1.2)
        for a,zs in(('fA',(11.4,3.8)),('fB',(-3.8,-11.4))):
            for z in zs:
                l=14 if abs(z)<5 else 12.6 if z>0 else 11
                if k==a+'1' and free: g+=cap((XP,190,z),(XP,B.Y_F2,z),3.4)
                if k==a+'2' and free: g+=cap((XP,B.Y_F2,z),(XP,B.Y_F2-l,z),3.1)
        if free and k=='th1': g+=cap((q*80,210,20),(q*80,210,30),3.8)
        if free and k=='th2': g+=cap((q*80,210,30),(q*80,210,42),3.3)
        return g
    def body(j):
        n,p,_,ax,lo,hi=j; o=POS[n]; cs=list(C[n]); 
        s=f'<body name="{n}" pos="{f((o-(POS[p] if p else np.zeros(3)))/1000)}">'
        if p is None: s+='' if fixed else '<freejoint name="root"/>'
        else:
            t=typ(n); k={'ST':ST,'SS':SS,'FS0307':fin}[t]; a={'x':'1 0 0','y':'0 1 0','z':'0 0 1'}[ax]; s+=f'<joint name="{n}" axis="{a}" range="{lo-4} {hi+4}" armature="{k["arm"]}" frictionloss="{k["fr"]}" damping="{k["dm"]}"/>'
            if n[1:] in('fA2','fB2'): eq.append(f'<joint joint1="{n}" joint2="{n[:-1]}1" polycoef="0 {M.fing(n[0],1,1,1)[n]/M.fing(n[0],1,1,1)[n[:-1]+"1"]:.4f} 0 0 0" solref=".004 1"/>')
            else: act.append(f'<motor name="{n}" joint="{n}"/>')
        s+=inx(cs,o)+geoms(n)
        if n=='Rhand' and wp and not free: g=np.array([-(B.SX-B.HX),B.Y_HAND,0]); s+=f'<body name="weapon" pos="{f((g-o)/1000)}">{inx(W[wp],np.zeros(3))}</body>'
        return s+''.join(body(c) for c in ch.get(n,[]))+'</body>'
    w=''
    if wp and free:
        L={'sword':(-.022,.026,.0043),'dao':(-.024,.026,.0044),'spear':(-.13,.2,.004),'staff':(-.125,.125,.0046)}[wp]; g=lambda a:f'<geom {a} contype="4" conaffinity="2" friction="{mu} .01 .0002" condim="4" solref=".004 1" mass="0"/>'
        w=f'<body name="weapon"><freejoint name="wfree"/>{inx(W[wp],np.zeros(3))}'+g(f'type="capsule" fromto="0 0 {L[0]} 0 0 {L[1]}" size="{L[2]}"')+(g('type="box" pos="0 -.0037 .027" size=".0035 .0085 .0025"')+g('type="sphere" pos="0 0 -.022" size=".0052"') if wp in('sword','dao') else '')+'</body>'
    return f'''<mujoco><compiler angle="degree"/><option timestep=".001" gravity="0 -9.81 0" integrator="implicitfast" cone="elliptic" impratio="10"/><size memory="64M"/><worldbody><geom name="floor" type="plane" size="3 3 .1" zaxis="0 1 0" contype="1" conaffinity="9" friction=".8 .01 .001"/>{body(B.JOINTS[0])}{w}</worldbody><equality>{''.join(eq)}</equality><actuator>{''.join(act)}</actuator></mujoco>'''
class Sim:
    def __init__(s,C,W,**k):
        s.fin=k.get('fin') or fingers(.11); s.wp=k.get('wp'); s.free=k.get('free',False); s.m=mujoco.MjModel.from_xml_string(xml(C,W,**k)); s.d=mujoco.MjData(s.m); m=s.m
        s.names=[m.actuator(i).name for i in range(m.nu)]; s.qa=np.array([m.joint(n).qposadr[0] for n in s.names]); s.va=np.array([m.joint(n).dofadr[0] for n in s.names]); par=[{'ST':ST,'SS':SS,'FS0307':s.fin}[typ(n)] for n in s.names]
        for k_ in('kt','R','U','lim','err'): setattr(s,k_,np.array([p[k_] for p in par]))
        s.all=[m.joint(i).name for i in range(m.njnt) if m.joint(i).name not in('root','wfree')]; s.T=[]; s.mag=0; s.fixed=k.get('fixed',True); s.rec=[] if k.get('rec') else None
    def set(s,q,root=None,quat=None):
        for n in s.all: s.d.qpos[s.m.joint(n).qposadr[0]]=np.radians(q[n])
        if not s.fixed: s.d.qpos[:3]=np.array(root)/1000; s.d.qpos[3:7]=np.r_[quat[3],quat[:3]]
        mujoco.mj_forward(s.m,s.d)
        if s.free and s.wp: s.place()
    def hand(s,k='R'):
        b=s.d.body(k+'hand'); R=b.xmat.reshape(3,3); return b.xpos+R@((M.GR[k]-POS[k+'hand'])/1000),R
    def place(s):
        p,R=s.hand(); a=s.m.joint('wfree').qposadr[0]; q=np.zeros(4); mujoco.mju_mat2Quat(q,R.ravel()); s.d.qpos[a:a+3]=p; s.d.qpos[a+3:a+7]=q; mujoco.mj_forward(s.m,s.d)
    def rel(s,k='R'):
        """兵器相对手掌的偏移 mm 和偏角"""
        p,R=s.hand(k); w=s.d.body('weapon'); e=R.T@(w.xpos-p)*1000; return e,np.degrees(np.arccos(np.clip(abs(w.xmat.reshape(3,3)[:,2]@R[:,2]),0,1)))
    def step(s,qd,n=1,off=None):
        t=np.radians(qd)
        for _ in range(n):
            d=s.d; e=t-d.qpos[s.qa]; w=d.qvel[s.va]; duty=np.clip(np.degrees(e)/s.err,-1,1); tau=np.clip(s.kt/s.R*(s.U*duty-s.kt*w),-s.lim,s.lim); d.ctrl[:]=tau
            if s.mag:
                d.xfrc_applied[:]=0
                for k in s.magk:
                    p,R=s.hand(k); wb=s.d.body('weapon'); a=wb.xmat.reshape(3,3)[:,2]; near=wb.xpos+a*((p-wb.xpos)@a); g=near-p
                    if np.linalg.norm(g)<.004: q=1 if k=='L' else -1; F=R@np.array([q*s.mag,0,0]); i,j=s.m.body('weapon').id,s.m.body(k+'hand').id; d.xfrc_applied[i,:3]+=F; d.xfrc_applied[i,3:]+=np.cross(near-d.xipos[i],F); d.xfrc_applied[j,:3]-=F; d.xfrc_applied[j,3:]-=np.cross(near-d.xipos[j],F)
            mujoco.mj_step(s.m,d); s.T.append(tau)
            if s.rec is not None and len(s.T)%32==1: s.rec.append(d.qpos.copy())
def track(c,t,key='rt'):
    ts=c[key]; T=ts[-1]; t=t%T if c['loop'] else min(t,T); return np.array([np.interp(t,ts,c['X'][:,i]) for i in range(len(c['names']))])
