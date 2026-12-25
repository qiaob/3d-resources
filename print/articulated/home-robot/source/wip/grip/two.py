import k4x; from k4x import *
# ---- a hand in the basket's slot, half the load, the other hand keeps it level
def slotob(): # rim 21 mm, wall 3.2 mm, slot 34 x 25 mm
    return [('box',(.075,.0016,.0105),(0,0,-.0105),(0,0,0))]+[('box',(.029,.0016,.0125),(sg*.046,0,-.0335),(0,0,0)) for sg in(-1,1)]+[('box',(.075,.0016,.020),(0,0,-.066),(0,0,0))]
CLUTCH=False
def slot(seed,total,T=.75,cam=.002):
    rng=np.random.default_rng(seed*67+5); m=total/2*rng.uniform(.9,1.1); mu=rng.uniform(.35,.55); OBJ['slt']=dict(g=slotob(),m=(m,m)); CL['slt']=cloud('slt'); s=Scene([('slt',m,mu,(0,0,1.),None)],des=des_of(T),table=False); m_=s.m; b=s.ob[0]; ov=s.ov[0]
    s.kp=3000.;s.kd=150.;s.Fm=60.;s.kr=40.;s.Tm=10.; m_.dof_damping[s.hv:s.hv+3]=150; m_.dof_damping[s.hv+3:s.hv+6]=2.
    R0=fr([0,1,0],[0,0,-1]); up=m*9.81; c=Cl(); st=dict(k=0,R=None)
    def ctl(ss):
        Cl.__call__(c,ss); d=ss.d
        if not c.on: d.xfrc_applied[b,2]=up; m_.dof_damping[ov:ov+3]=3000.; yw=0.
        else: st['k']+=1; d.xfrc_applied[b,2]=up*max(0,1-st['k']/100); m_.dof_damping[ov:ov+3]=3000.*(st['k']<20); Q=d.xmat[ss.hb].reshape(3,3)@st['R'].T; yw=math.atan2(Q[1,0],Q[0,0])
        d.qpos[s.oq[0]+3:s.oq[0]+7]=[math.cos(yw/2),0,0,math.sin(yw/2)]; d.qvel[ov+3:ov+6]=0
        if CLUTCH and c.on: # one-way clutch behind a spring link: 0.05 rad of give at 2.9 N m, on top of the motor
            j=s.jq['ga']; gg=d.qpos[j]; st['g']=min(st.get('g',9),gg); d.qfrc_applied[m_.joint('ga').dofadr[0]]=-min(58*max(0,gg-st['g']-.07),6.)
    g=math.asin(.0145/L); why='手指进不了孔'
    class Hold:
        def __call__(c_,ss): d=ss.d; d.xfrc_applied[b,2]=up; m_.dof_damping[ov:ov+3]=3000.; d.qpos[s.oq[0]+3:s.oq[0]+7]=[1,0,0,0]; d.qvel[ov+3:ov+6]=0
    for t in range(1,5):
        Rg=jig(R0,rng); st['R']=Rg; pc=np.array([0,0,1.-.0105])+rng.normal(0,cam/1.41,3)+Rg[:,2]*0.; s.ctrl=Hold(); s.gc=g; s.place(pc-Rg[:,2]*.08,Rg,g); s.step(20); hit=s.move(pc,Rg,.8,6); s.step(40)
        e=(s.d.qpos[s.hq:s.hq+3]-(pc-Rg[:,2]*s.zc(s.d.qpos[s.jq['ga']])))
        if not hit and np.linalg.norm(e)<.004: why=''; break
    if why: return dict(ok=False,why=why,tries=t,F=0,tilt=0)
    # it counts as carried while the rim still hangs on the fingers and has moved less than 15 mm in the hand; 'pinched' tells whether the thumb still presses too
    ref=[None]; h_=force.held
    def rel(ss): return ss.d.xmat[ss.hb].reshape(3,3).T@(ss.d.xpos[b]-ss.d.xpos[ss.hb])
    def held_(ss,i): return max(ss.touchforce()[1],ss.touchforce()[-1])>.5 and np.linalg.norm(rel(ss)-ref[0])<.015
    ref[0]=rel(s); force.held=held_
    try: r=finish(s,(pc,Rg,0,g),_W(c,ctl),seed)
    finally: force.held=h_
    return dict(r,tries=t,m=m,mu=mu,sag=float(np.linalg.norm(rel(s)-ref[0])*1e3),pinched=bool(h_(s,0)))
class _W:
    def __init__(w,c,f): w.__dict__['c']=c; w.__dict__['f']=f
    def __getattr__(w,k): return getattr(w.__dict__['c'],k)
    def __setattr__(w,k,v): setattr(w.__dict__['c'],k,v)
    def __call__(w,s): w.__dict__['f'](s)
# ---- two hands press a flat hardback from both ends and lift it
def book2(seed,P,m=None):
    rng=np.random.default_rng(seed*71+9); m=m or rng.uniform(.4,1.0); mu=rng.uniform(.35,.65); th=rng.uniform(.018,.035); hx=.105; hy=.075; a=D(20)
    pads=''.join(f'<geom class="p" type="box" size=".004 .0065 .013" pos="0 {y} 0" euler="0 {{e}} 0" mass=".02"/>' for y in(-.009,.009))
    hands=''.join(f'<body name="h{i}" pos="{sg*(hx+.05)} 0 {.0135*math.cos(a)+.003}" gravcomp="1"><freejoint/>'+pads.format(e=sg*20)+f'<geom type="box" size=".025 .028 .025" pos="{sg*.05} 0 .11" mass=".35" contype="0" conaffinity="0"/></body>' for i,sg in enumerate((-1,1)))
    x=f'''<mujoco><compiler angle="degree"/><option timestep=".002" cone="elliptic" impratio="10" integrator="implicitfast" noslip_iterations="4"/><default><geom condim="4" solref=".006 1"/><default class="p"><geom contype="2" conaffinity="1" friction=".05 .004 .0002" solref=".012 1"/></default></default>
<worldbody><geom type="plane" size="3 3 .1" contype="1" conaffinity="3" friction=".4"/><body name="b" pos="0 0 {th/2+.0005}"><freejoint/><geom type="box" size="{hx} {hy} {th/2}" mass="{m}" contype="1" conaffinity="3" friction="{mu} .003 .0002"/></body>{hands}</worldbody></mujoco>'''
    M=mj.MjModel.from_xml_string(x); d=mj.MjData(M); b=M.body('b').id; H=[M.body('h0').id,M.body('h1').id]; mj.mj_forward(M,d)
    for h in H: a_=M.body_dofadr[h]; M.dof_damping[a_+3:a_+6]=1.2
    com=[np.zeros(3)]*2; tgt=[d.xpos[h].copy() for h in H]; err=[rng.normal(0,.002,3) for _ in H]; Pk=[P*rng.uniform(.9,1.1) for _ in H]; yaw=0.; cen=np.zeros(3); press=[0.]; bump=np.zeros(3); peak=0.
    z0=tgt[0][2]; v=[0.]
    def step(n,cen,yaw,vel=np.zeros(3)):
        Rz=np.array([[math.cos(yaw),-math.sin(yaw),0],[math.sin(yaw),math.cos(yaw),0],[0,0,1.]])
        for _ in range(n):
            d.xfrc_applied[:]=0
            for i,(h,sg) in enumerate(zip(H,(-1,1))):
                w=mj.mju_mat2Quat; R=d.xmat[h].reshape(3,3); p=d.xpos[h]; ve=np.zeros(6); mj.mj_objectVelocity(M,d,mj.mjtObj.mjOBJ_BODY,h,ve,0); loc=Rz.T@(p-cen); vl=Rz.T@(ve[3:]-vel); f=np.zeros(3)
                want=np.array([sg*(hx+.0),err[i][1],z0+err[i][2]*.5])
                f[1:]=1500*(want-loc)[1:]-60*vl[1:]; f[0]=-sg*press[0]*Pk[i]-60*vl[0] if press[0]>0 else 800*(sg*(hx+.03)-loc[0])-60*vl[0]
                if press[0]>0: f[0]+=300*(-(loc[0]-sg*(hx+.004)))*0+ -400*(d.xpos[H[0]]+d.xpos[H[1]]-2*cen)@Rz[:,0]/2  # both arms keep the pair centred
                E=Rz@R.T; r=.5*np.array([E[2,1]-E[1,2],E[0,2]-E[2,0],E[1,0]-E[0,1]]); d.xfrc_applied[h,:3]=Rz@f+(bump if i==0 else 0); d.xfrc_applied[h,3:]=30*r
            mj.mj_step(M,d)
    step(100,cen,0.); 
    for k in range(75): press[0]=max(.05,k/75); step(2,cen,0.)
    step(100,cen,0.)
    def lost(): return d.xpos[b][2]<cen[2]+th/2-.04 or d.xmat[b].reshape(3,3)[2,2]<math.cos(D(35))
    def res(w): return dict(ok=not w,why=w,F=P,tilt=round(math.degrees(math.acos(min(1,d.xmat[b].reshape(3,3)[2,2]))),1),m=m,mu=mu,th=th)
    for k in range(1,101): u=k/100;u=u*u*(3-2*u); cen=np.array([0,0,.15*u]); step(6,cen,0.)
    if lost(): return res('提起')
    c0=cen.copy(); cc=np.array([0,-.6,cen[2]]); pv=cen.copy()
    for k in range(1,151):
        u=k/150;u=u*u*(3-2*u); an=D(60)*u; q=cc+np.array([-math.sin(an)*.6,math.cos(an)*.6,0]); step(6,q,an,(q-pv)/.012); pv=q
    cen=pv; an=D(60)
    if lost(): return res('转腰')
    for k in range(120): q=cen+[0,0,.01*(1-math.cos(2*math.pi*(k%30)/30))*(k<90)]; step(6,q,an)
    if lost(): return res('过门槛')
    for k in range(65): u=min(1,k/20) if k<60 else 1-(k-59)/5; vv=np.array([0,.3*u,0]); cen=cen+vv*.012; step(6,cen,an,vv)
    step(80,cen,an)
    if lost(): return res('急停')
    x=seed*2.4; bump=25*np.array([math.cos(x),math.sin(x),.3]); step(50,cen,an); bump=np.zeros(3); step(100,cen,an)
    return res('被撞' if lost() else '')
if __name__=='__main__':
    what,tag,n,vals=sys.argv[1:5]; T_=float(sys.argv[5]) if len(sys.argv)>5 else .75; CLUTCH=len(sys.argv)>6; n=int(n); fo=open(f'out/{tag}.jsonl','a')
    for v in map(float,vals.split(',')):
        t=time.time(); r=[slot(i,v,T_) if what=='slot' else book2(i,v) for i in range(n)]; w={}
        for i,x in enumerate(r): fo.write(json.dumps(dict(x,what=what,v=v,i=i),ensure_ascii=False,default=float)+'\n'); w[x['why']]=w.get(x['why'],0)+1
        fo.flush(); print('K4',what,v,'kg T %.2f%s'%(T_,' clutch' if CLUTCH else '') if what=='slot' else 'N','%d/%d'%(sum(x['ok'] for x in r),n),w,'side %.1f'%np.median([x['F'] for x in r]),'tries %.1f'%np.mean([x.get('tries',1) for x in r]),'tilt worst %.0f'%max([x['tilt'] for x in r if x['ok']] or [0]),('sag median %.1f worst %.1f mm, still pinched %d'%(np.median([x.get('sag',0) for x in r]),max(x.get('sag',0) for x in r),sum(x.get('pinched',0) for x in r))) if what=='slot' else '','%.0fs'%(time.time()-t),flush=True)
