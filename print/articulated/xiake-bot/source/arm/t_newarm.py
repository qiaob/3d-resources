"""可打印版右臂的物理验证：零件实际重量、FS0307 拉绳手指、剑是自由物体"""
import numpy as np,mujoco,pickle,sys
from multiprocessing import Pool
import armp as A, sim as Z
from sim import ST,SS,small,inert,f
RHO=1.24e-6
def mass_parts():
    P=A.build(); C={j:[] for j in A.J}; bb=lambda m:(lambda b:((b[:3]+b[3:])/2,b[3:]-b[:3]))(np.array(m.bounding_box())); W={}
    for k,m in P.items():
        w=min(m.volume(),m.surface_area()*1.2+.2*m.volume())*RHO; W[k]=w*1000 # 3 圈壁、20% 填充
        if k!='sword': C[A.ON[k]].append((w,*bb(m)))
    for k,(j,m) in [x for x in A.servos().items() if x[0]!='FTa']: C[j].append(({'S':.055 if k in('S1','S2','S3','S4') else .0206,'F':.0044}[k[0]],*bb(m)))
    for j,w in(('shoulder',.008),('armA',.008),('armB',.008),('forearm',.006),('wrist',.004),('hand',.006)): C[j].append((w,np.array(A.J[j][1],float),np.array([10,10,10.]))) # 螺丝和线
    sw=P['sword']; return C,[(W['sword']/1000,*bb(sw))],W
FN=list(A.FZ); MXY=np.array([A.MX,A.Y6+A.MY]); PIP=MXY-[0,A.L1]
def xml(C,SW,mu=.5,ext=0.):
    ch={}; act=[]
    for n,v in A.J.items(): ch.setdefault(v[0],[]).append(n)
    def G(o,kind,mu_=mu): return f'<geom {kind} contype="2" conaffinity="4" friction="{mu_} .01 .0002" condim="4" solref=".004 1" mass="0"/>'
    def capg(o,a,b,r): return G(o,f'type="capsule" fromto="{f((np.array(a,float)-o)/1000)} {f((np.array(b,float)-o)/1000)}" size="{r/1000}"')
    def boxg(o,x0,x1,y0,y1,z0,z1): c=np.array([x0+x1,y0+y1,z0+z1])/2; s=np.array([x1-x0,y1-y0,z1-z0])/2; return G(o,f'type="box" pos="{f((c-o)/1000)}" size="{f(s/1000)}"')
    def body(n):
        p,o,a,lo,hi=A.J[n]; o=np.array(o,float); po=np.array(A.J[p][1],float) if p else np.zeros(3); s=f'<body name="{n}" pos="{f((o-po)/1000)}">'
        if a:
            fg=n[-2:] in('_1','_2'); k=dict(arm=2e-7,fr=4e-4,dm=2e-5) if fg else dict(arm=2e-6,fr=.003,dm=0) if n=='th' else ST if n in('shoulder','armA','armB','forearm') else SS
            s+=f'<joint name="{n}" axis="{dict(x="1 0 0",y="0 1 0",z="0 0 1")[a]}" limited="true" range="{lo-(0 if fg else 4)} {hi+(0 if fg else 4)}" armature="{k["arm"]}" frictionloss="{k["fr"]}" damping="{k["dm"]}"/>'; 
            if not fg: act.append(n)
        cs=C[n]; m,c,I=inert(cs,o); s+=f'<inertial pos="{f(c)}" mass="{m:.6g}" fullinertia="{f([I[0,0],I[1,1],I[2,2],I[0,1],I[0,2],I[1,2]])}"/>'; y=A.Y6
        if n=='hand': s+=boxg(o,0,8.45,y-41.5,y-19,-17.7,17.7)+boxg(o,8.4,9.2,y-32.6,y-20,-17,17)+boxg(o,-3,7,y-46,y-41.5,-17.7,17.7)+''.join(f'<body name="horn{q}" pos="0 0 0"><joint name="horn{q}" axis="1 0 0" range="-75 75" limited="true" armature="2.5e-6" frictionloss=".003"/><inertial pos="0 0 0" mass="1e-4" diaginertia="1e-9 1e-9 1e-9"/></body>' for q in'AB')
        if n in FN or n[:-2] in FN:
            q=n[:-2]; z=A.FZ[q]
            if n[-1]=='1': s+=capg(o,(MXY[0],MXY[1]-1,z),(PIP[0],PIP[1]+1,z),3.6)
            else: s+=capg(o,(PIP[0],PIP[1]-3,z),(PIP[0]+.4,PIP[1]-A.L2[q],z),3.1)
        if n=='th': s+=capg(o,(-.2,y-17.1,11.8),(-.2,y-17.6,21.8),3.4)+capg(o,(-.2,y-20.5,28.8),(-.2,y-29.5,32),3.3)
        return s+''.join(body(c) for c in ch.get(n,[]))+'</body>'
    g=lambda a:f'<geom {a} contype="4" conaffinity="2" friction="{mu} .01 .0002" condim="4" solref=".004 1" mass="0"/>'
    w=f'<body name="weapon"><freejoint name="wfree"/>{Z.inx(SW,np.zeros(3))}'+g('type="capsule" fromto="0 0 -.022 0 0 .026" size=".0043"')+g('type="box" pos="0 -.0037 .027" size=".0035 .0085 .0025"')+g('type="sphere" pos="0 0 -.022" size=".0052"')+'</body>'
    b=body('base'); return f'<mujoco><compiler angle="degree"/><option timestep=".0005" gravity="0 -9.81 0" integrator="implicitfast" cone="elliptic" impratio="10"/><size memory="64M"/><worldbody>{b}{w}</worldbody><actuator>{"".join(f"""<motor name="{n}" joint="{n}"/>""" for n in act)}</actuator></mujoco>',act
rt=lambda p,a:(p[0]*np.cos(a)-p[1]*np.sin(a),p[0]*np.sin(a)+p[1]*np.cos(a))
def dl(P1,P2,a):
    x,y=rt(P2,a); dx,dy=x-P1[0],y-P1[1]; L=np.hypot(dx,dy)+1e-9; return L,(dx*-y+dy*x)/L # 长度、对角度的导数（mm/rad）
M1=((2.7,4.5),(2.4,-3.)); M2=((2.4,3.0),(2.2,-2.6)); L0=dl(*M1,0)[0]+dl(*M2,0)[0]
HP=dict(A=('ring','little'),B=('index','middle')); R=6.7
def volt(v): t=np.interp(v,[4.8,6],[.5,.6])*.0981; w=np.interp(v,[4.8,6],[1.047/.10,1.047/.09]); return t,w
class Arm:
    def __init__(s,C,SW,v=5.,mu=.5):
        x,s.act=xml(C,SW,mu); s.m=mujoco.MjModel.from_xml_string(x); s.d=mujoco.MjData(s.m); m=s.m; s.qa=np.array([m.joint(n).qposadr[0] for n in s.act]); s.va=np.array([m.joint(n).dofadr[0] for n in s.act]); s.tau0,s.w0=volt(v); th=small(s.tau0,s.w0,0,0); p=[ST if n in('shoulder','armA','armB','forearm') else SS if n in('wrist','hand') else th for n in s.act]
        for k in('kt','R','U','lim','err'): setattr(s,'_'+k,np.array([q[k] for q in p]))
        s.j={n:(m.joint(n).qposadr[0],m.joint(n).dofadr[0]) for n in[q+k for q in FN for k in('_1','_2')]+['hornA','hornB']}; s.T=[]; s.F=[]
    def set(s,q):
        for n in s.act: s.d.qpos[s.m.joint(n).qposadr[0]]=np.radians(q.get(n,0))
        for h in'AB': s.d.qpos[s.j['horn'+h][0]]=np.radians(-60)
        mujoco.mj_forward(s.m,s.d); p,Rm=s.hand(); a=s.m.joint('wfree').qposadr[0]; qq=np.zeros(4); mujoco.mju_mat2Quat(qq,Rm.ravel()); s.d.qpos[a:a+3]=p; s.d.qpos[a+3:a+7]=qq; mujoco.mj_forward(s.m,s.d)
    def hand(s): b=s.d.body('hand'); Rm=b.xmat.reshape(3,3); return b.xpos+Rm@(np.array([A.HXY[0],A.HXY[1],0])/1000),Rm
    def rel(s): p,Rm=s.hand(); w=s.d.body('weapon'); return Rm.T@(w.xpos-p)*1000,np.degrees(np.arccos(np.clip(w.xmat.reshape(3,3)[:,2]@Rm[:,2],-1,1)))
    def step(s,qd,grip,n=1,hold=None,ext=None):
        """qd：各舵机目标角；grip：{'A':0..1,'B':0..1} 握紧程度；hold=1 时把剑扶在手里（握剑前）"""
        d=s.d; t=np.radians(qd)
        for _ in range(n):
            e=t-d.qpos[s.qa]; w=d.qvel[s.va]; du=np.clip(np.degrees(e)/s._err,-1,1); tau=np.clip(s._kt/s._R*(s._U*du-s._kt*w),-s._lim,s._lim); d.ctrl[:]=tau; d.qfrc_applied[:]=0; ff=[]
            for h in'AB':
                qa,va=s.j['horn'+h]; x,xd=d.qpos[qa],d.qvel[va]; tg=np.radians(-60+125*grip[h]); th=np.clip(np.clip(np.degrees(tg-x)/4,-1,1)*s.tau0-s.tau0*xd/s.w0,-s.tau0,s.tau0); pull=R*(np.sin(x)-np.sin(np.radians(-60))); dp=R*np.cos(x); load=0
                for q in HP[h]:
                    (q1,v1),(q2,v2)=s.j[q+'_1'],s.j[q+'_2']; a1,a2=d.qpos[q1],d.qpos[q2]; l1,g1=dl(*M1,a1); l2,g2=dl(*M2,a2); st=pull-(L0-l1-l2); T=max(0,4.*st+.004*(dp*xd+g1*d.qvel[v1]+g2*d.qvel[v2])); T=min(T,60.); mu_=.8 # 绳弹性 4 N/mm；孔里摩擦损失 20%
                    d.qfrc_applied[v1]+=-T*mu_*g1/1000-(.0015+.0008*a1); d.qfrc_applied[v2]+=-T*mu_*g2/1000-(.0015+.0008*a2); load+=T*dp/1000; ff.append(T)
                d.qfrc_applied[va]+=th-load
            if hold:
                p,Rm=s.hand(); a=s.m.joint('wfree').dofadr[0]; wb=d.body('weapon'); d.qfrc_applied[a:a+3]+=30*(p-wb.xpos)-.4*d.qvel[a:a+3]; ax=wb.xmat.reshape(3,3)
                er=sum(np.cross(ax[:,i],Rm[:,i]) for i in range(3))/2; d.qfrc_applied[a+3:a+6]+=ax.T@(.02*er)-1e-4*d.qvel[a+3:a+6]
            if ext is not None: mujoco.mj_applyFT(s.m,d,ext,np.zeros(3),d.body('weapon').xpos,s.m.body('weapon').id,d.qfrc_applied)
            mujoco.mj_step(s.m,d); s.T.append(tau); s.F.append(ff)
def base(s,q): return np.array([q.get(n,0.) for n in s.act])
def grasp(s,q):
    s.set(q); q0=base(s,q); it=s.act.index('th'); q0[it]=0
    s.step(q0,dict(A=0,B=0),200,hold=1); s.step(q0,dict(A=1,B=1),900,hold=1); q0[it]=85; s.step(q0,dict(A=1,B=1),500,hold=1); s.step(q0,dict(A=1,B=1),600); return q0
def pull(a):
    C,SW,v,mu,ax=a; s=Arm(C,SW,v,mu); q0=grasp(s,{'shoulder':-15,'armA':-8,'forearm':-80}); e0,a0=s.rel(); F0=np.mean(s.F[-100:],0)
    if np.linalg.norm(e0)>12: return ('拔出',v,mu,ax,'没握住 %s'%e0.round())
    for F in np.arange(0,40,.25):
        _,Rm=s.hand(); s.step(q0,dict(A=1,B=1),50,ext=Rm@dict(顺剑柄=np.array([0,0,F]),离掌心=np.array([F,0,0]))[ax])
        if np.linalg.norm(s.rel()[0]-e0)>5: return ('拔出',v,mu,ax,'%.1f N 拔动；每根绳拉力约 %.1f N'%(F,F0.mean()))
    return ('拔出',v,mu,ax,'40 N 仍没拔动')
def swing(a):
    C,SW,c,v,mu=a; s=Arm(C,SW,v,mu); nm=dict(shoulder='Rshoulder',armA='RarmA',armB='RarmB',forearm='Rforearm',wrist='Rwrist',hand='Rhand'); ix={k:c['names'].index(w) for k,w in nm.items()}; clip=0
    def tg(t): v_=Z.track(c,t); return {k:float(np.clip(v_[i],*A.J[k][3:])) for k,i in ix.items()}
    clip=max(abs(Z.track(c,t)[i]-tg(t)[k]) for t in np.linspace(0,c['rt'][-1],60) for k,i in ix.items()); grasp(s,tg(0)); e0,a0=s.rel(); s.T=[]; mx=ma=0; E=[]; T=c['rt'][-1]; r=dict(A=1,B=1)
    for i in range(int(T*200)):
        q=tg(i/200); q['th']=85; s.step(base(s,q),r,10); e,an=s.rel(); mx=max(mx,np.linalg.norm(e-e0)); ma=max(ma,an); E.append(np.degrees(s.d.qpos[s.qa[:6]])-base(s,q)[:6])
        if np.linalg.norm(e)>50: return ('挥剑',c['name'],v,mu,'第 %.1f 秒脱手'%(i/200))
    t=np.abs(np.array(s.T))/s._lim; rm=np.sqrt((t[:,:6]**2).mean(0)); k=int(rm.argmax()); p=int(t[:,:6].max(0).argmax()); return ('挥剑',c['name'],v,mu,'没脱手，剑滑动 %.1f mm、歪 %.0f°；手臂误差 %.1f°；持续扭矩最高 %s %.0f%%，峰值 %s %.0f%%；动作被行程截掉最多 %.0f°'%(mx,ma,np.sqrt((np.array(E)**2).mean()),s.act[k],100*rm[k],s.act[p],100*t[:,p].max(),clip))
def go(a): return a[0](a[1])
if __name__=='__main__':
    C,SW,W=mass_parts(); print('打印件 g',{k:round(v,1) for k,v in W.items()}); print('手臂（含舵机）%.0f g，手 %.0f g'%(1000*sum(x[0] for j,v in C.items() if j!='base' for x in v),1000*sum(x[0] for j,v in C.items() if j not in('base','shoulder','armA','armB','forearm','wrist') for x in v)))
    cl={c['name']:c for c in pickle.load(open('/out/clips.pkl','rb'))}; J=[(pull,(C,SW,v,mu,ax)) for v,mu in((4.8,.5),(4.8,.3),(6,.5)) for ax in('顺剑柄','离掌心')]+[(swing,(C,SW,cl[n],4.8,mu)) for n in('SwordIdle','SwordSlash1','SwordSlash2','SwordStab','AxeSwing') for mu in(.5,.3)]
    if len(sys.argv)>1: J=J[int(sys.argv[1])::int(sys.argv[2])] # 分份并行：t_newarm.py 第几份 共几份
    with Pool(1 if len(sys.argv)>1 else 3) as p:
        for r in p.imap(go,J): print(*r,flush=True)
