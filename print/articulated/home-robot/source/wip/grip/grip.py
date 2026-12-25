import numpy as np, mujoco as mj, math
D=math.radians
L=0.058; PIV=0.015; OFF=0.012
DES=dict(gmin=0,palm=.018,tipz=.023,T=.75,jmax=60, mu=(0.3,0.9), gmax=60, back=0.0045, tip='cand', padw=1.0, link=L)
def f(*a): return ' '.join('%.5g'%x for x in a)
def quat_from_mat(R):
    q=np.zeros(4); mj.mju_mat2Quat(q,np.asarray(R).flatten()); return q
# ---------------- hand (H frame: z approach, y closing with the two fingers at +y, x across)
def hand_xml(des):
    b=des['back']; assets='';out=''
    C='class="hand"'
    out+=f'<body name="hand" pos="0 0 1" gravcomp="1"><freejoint name="hj"/><geom {C} type="box" size=".017 .0165 .004" pos="0 0 .004" mass=".1"/>'
    for s in(-1,1): out+=f'<geom {C} type="box" size=".0015 .0165 .007" pos="{s*.0155} 0 .015" mass=".01"/>'
    if des['tip'] in('k4','k5'): # wrist axis 19 mm behind the palm, then the housing with the wrist motor
        out+=f'<geom {C} type="cylinder" size=".012 .0155" pos="0 0 -.019" euler="0 90 0" mass=".05"/><geom {C} type="box" size=".0193 .019 .0245" pos="0 0 -.056" mass=".08"/><geom {C} type="box" size=".014 .016 .03" pos="0 0 -.11" mass=".05"/>'
    else:
        out+=f'<geom {C} type="cylinder" size=".0085 .011" pos="0 0 -.011" mass=".06"/><geom {C} type="cylinder" size=".012 .009" pos="0 0 -.022" euler="0 90 0" mass=".03"/>'
        out+=f'<geom {C} type="box" size=".0155 .012 .0135" pos="0 0 -.0345" mass=".05"/><geom {C} type="box" size=".014 .016 .03" pos="0 0 -.079" mass=".05"/>'
    pv=PIV+des['palm']
    if des['palm']>0:
        for s in(-1,1): out+=f'<geom {C} type="box" size="{.0015+des.get('px',0)/2} {des.get('py',.0165)} {des["palm"]/2}" pos="{s*(.0155+des.get('px',0)/2)} 0 {.022+des["palm"]/2}" mass=".02"/>'
        out+=f'<geom {C} type="box" size="{.017+des.get('px',0)} {des.get('py',.0165)} {des["palm"]/2}" pos="0 0 {.008+des["palm"]/2}" mass=".03"/>'
    if des['tip']=='k5': out+=f'<geom {C} type="box" size=".004 .025 .013" pos=".032 0 .021" mass=".02"/>' # the drive's side of the palm
    for name,x,s,w,lw in(('a',-.009,1,.013,.009),('b',.009,1,.013,.009),('t',0,-1,.026,.018)):
        w*=des['padw']; h=w/2; LL=des['link']
        tip=[(.0225,-.0095),(.026,-.012),(.030,-.012),(.030,-.009),(.025,-.0045),(.0225,-.0045)]
        if des['tip']=='nail': tip=[(.0225,-.0095),(.026,-.012),(.0325,-.012),(.0325,-.0105),(.026,-.0075),(.0225,-.0065)]
        if des['tip']=='cand':
            tip=[(.0225,-.0095),(.026,-.012),(.030,-.012),(.030,-.010),(.0225,-.0075)]; nw=.011 if name=='t' else .0055
            vn=' '.join(f(sx*nw, s*y, z) for sx in(-1,1) for z,y in((.0275,-.0114),(.0275,-.0106),(.036,-.0119),(.036,-.0115)))
            assets+=f'<mesh name="nail{name}" vertex="{vn}"/>'
        if des['tip']=='k1':
            tip=[(.0225,-.0095),(.026,-.012),(.030-des.get('bev',.0015),-.012),(.030,-.012+des.get('bev',.0015)*2/3),(.030,-.0092),(.0225,-.0073)]
            if name=='t':
                vn=' '.join(f(sx*.011, s*y, z) for sx in(-1,1) for z,y in((.0275,-.0105),(.0275,-.0097),(.036,-.0110),(.036,-.0106)))
                assets+=f'<mesh name="nail{name}" vertex="{vn}"/>'
        extra=''
        if des['tip'] in('k4','k5'): # K4: thumb as K1 with the nail; fingers' rubber level with the nail, with a 0.6 mm raised lip
            if name=='t':
                tip=[(.0225,-.0095),(.026,-.012),(.0285,-.012),(.030,-.011),(.030,-.0092),(.0225,-.0073)]
                nl=((.0275,-.0105),(.0275,-.0097),(.036,-.0110),(.036,-.0106))
                if des['tip']=='k5': tip=[(.017,-.0095),(.017,-.0045),(.026,-.012),(.0285,-.012),(.030,-.0112),(.033,-.0101),(.033,-.0084),(.0225,-.0070)] if des.get('ramp') else [(.0225,-.0095),(.026,-.012),(.0285,-.012),(.030,-.0112),(.033,-.0101),(.033,-.0084),(.0225,-.0070)]; nl=((.0273,-.0107),(.0273,-.0093),(.036,-.0112),(.036,-.0106))
                vn=' '.join(f(sx*.011, s*y, z) for sx in(-1,1) for z,y in nl)
                assets+=f'<mesh name="nail{name}" vertex="{vn}"/>'
            else:
                tip=[(.0225,-.0095),(.026,-.012),(.036,-.012),(.036,-.0102),(.030,-.0084),(.0225,-.0066)]
                if des.get('ramp'): tip=[(.017,-.0095),(.017,-.0045),(.026,-.012),(.036,-.012),(.036,-.0102),(.030,-.0084),(.0225,-.0066)]
                vl=' '.join(f(sx*h, s*y, z) for sx in(-1,1) for z,y in((.0306,-.012),(.0314,-.0126),(.0352,-.0126),(.036,-.012),(.036,-.0106),(.0306,-.0106)))
                assets+=f'<mesh name="lip{name}" vertex="{vl}"/>'; extra=f'<geom class="pad" type="mesh" mesh="lip{name}" mass=".0005"/>'
        v=' '.join(f(sx*h, s*y, z) for sx in(-1,1) for z,y in tip)
        assets+=f'<mesh name="tip{name}" vertex="{v}"/>'
        P='class="pad"'
        out+=f'''<body name="l{name}" pos="{x} {s*OFF} {pv}"><joint name="g{name}" type="hinge" axis="{-s} 0 0" range="{des['gmin']} {des['jmax']}" damping=".02" frictionloss=".03" armature=".0008"/>
<geom {C} type="box" size="{lw/2} .0045 {LL/2-.003}" pos="0 0 {LL/2-.003}" mass=".02"/>
<body name="p{name}" pos="0 0 {LL}"><joint name="q{name}" type="hinge" axis="{s} 0 0" damping=".005" armature=".0002"/>
<geom {P} type="box" size="{h} {(.0095-min(b,.0045))/2 if b>0 else .0025} {.01075 if des.get('ramp') else .01375}" pos="0 {-s*(.0095+min(b,.0045))/2 if b>0 else -s*.007} {.00625 if des.get('ramp') else .00925}" mass=".006"/>
<geom {P} type="box" size="{h} .00125 .00225" pos="0 {-s*.01075} -.00225" mass=".001"/>
<geom {P} type="mesh" mesh="tip{name}" mass=".002"/>{'<geom class="hand" type="mesh" mesh="nail'+name+'" mass=".0002"/>' if des['tip']=='cand' or (des['tip'] in('k1','k4','k5') and name=='t') else ''}{extra}
<geom {C} type="box" size="{h} .0045 .0045" pos="0 0 0" mass=".002"/></body></body>'''
    out+='</body>'
    eq=''.join(f'<joint joint1="g{n}" joint2="ga" polycoef="0 1 0 0 0" solref=".004 1"/>' for n in 'bt')
    eq+=''.join(f'<joint joint1="q{n}" joint2="g{n}" polycoef="0 1 0 0 0" solref=".004 1"/>' for n in 'abt')
    act=f'<position name="m" joint="ga" kp="40" kv=".4" forcerange="-{des["T"]} {des["T"]}"/>'
    return assets,out,eq,act
# ---------------- objects: list of (type,size,pos,euler_deg)
def ring(R,H,t,n=12,floor=.004,tilt=0):
    o=[('cylinder',(R*(.95 if not tilt else .55),floor/2),(0,0,-H/2+floor/2),(0,0,0))]
    for i in range(n):
        a=2*math.pi*(i+.5)/n; r=R-t/2-(.22*R if tilt else 0); 
        o.append(('box',(t/2,math.pi*R/n*(1 if not tilt else .9),H/2*(1.05 if tilt else 1)-.001),(r*math.cos(a),r*math.sin(a),.001),('z',math.degrees(a),tilt)))
    return o
OBJ={
 'mug':dict(g=ring(.040,.095,.004)+[('box',(.003,.006,.028),(.066,0,0),(0,0,0)),('box',(.013,.006,.003),(.052,0,.027),(0,0,0)),('box',(.013,.006,.003),(.052,0,-.027),(0,0,0))],m=(.12,.33),zh='马克杯（空）'),
 'mugfull':dict(g=ring(.040,.095,.004)+[('box',(.003,.006,.028),(.066,0,0),(0,0,0)),('box',(.013,.006,.003),(.052,0,.027),(0,0,0)),('box',(.013,.006,.003),(.052,0,-.027),(0,0,0))],m=(.45,.55),upright=1,zh='马克杯（满，0.5 kg）'),
 'mugwet':dict(g=ring(.040,.095,.004)+[('box',(.003,.006,.028),(.066,0,0),(0,0,0)),('box',(.013,.006,.003),(.052,0,.027),(0,0,0)),('box',(.013,.006,.003),(.052,0,-.027),(0,0,0))],m=(.45,.55),fr=(.15,.35),upright=1,zh='满杯（湿滑）'),
 'glass':dict(g=ring(.0325,.15,.003),m=(.18,.32),fr=(.2,.6),zh='高玻璃杯'),
 'bowl':dict(g=ring(.075,.06,.004,16,tilt=40),m=(.2,.4),fr=(.25,.7),zh='碗'),
 'brushcup':dict(g=ring(.035,.10,.003),m=(.08,.2),zh='牙刷杯'),
 'shoe':dict(g=[('box',(.135,.046,.014),(0,0,-.036),(0,0,0)),('box',(.040,.036,.035),(-.09,0,.013),(0,0,0)),('ellipsoid',(.075,.043,.036),(.055,0,-.01),(0,0,0))],m=(.25,.42),fr=(.4,1.),zh='成人鞋（夹后跟）'),
 'smallshoe':dict(g=[('box',(.08,.031,.010),(0,0,-.02),(0,0,0)),('box',(.026,.026,.022),(-.05,0,.008),(0,0,0)),('ellipsoid',(.045,.029,.022),(.03,0,-.006),(0,0,0))],m=(.08,.16),fr=(.4,1.),zh='童鞋'),
 'phone':dict(g=[('box',(.075,.036,.004),(0,0,0),(0,0,0))],m=(.17,.23),fr=(.25,.7),zh='手机（平放）'),
 'remote':dict(g=[('box',(.085,.0225,.010),(0,0,0),(0,0,0))],m=(.08,.16),zh='遥控器'),
 'book':dict(g=[('box',(.105,.075,.015),(0,0,0),(0,0,0))],m=(.25,.45),zh='书（平放）'),
 'toy':dict(g=[('box',(.045,.03,.025),(0,0,0),(0,0,0)),('sphere',(.024,),(.02,0,.04),(0,0,0))],m=(.08,.2),zh='玩具'),
 'paper':dict(g=[('ellipsoid',(.033,.028,.026),(0,0,0),(0,0,0)),('box',(.02,.022,.018),(.008,.004,0),(20,30,40)),('box',(.022,.016,.02),(-.008,-.004,.002),(50,10,70))],m=(.01,.03),soft=1,zh='纸团'),
 'bottle':dict(g=[('cylinder',(.0325,.085),(0,0,-.02),(0,0,0)),('cylinder',(.014,.02),(0,0,.085),(0,0,0))],m=(.02,.05),fr=(.25,.7),lying=1,zh='空瓶（横躺）'),
 'apple':dict(g=[('sphere',(.038,),(0,0,0),(0,0,0))],m=(.15,.25),fr=(.25,.7),zh='苹果'),
 'paste':dict(g=[('box',(.075,.022,.013),(0,0,0),(0,0,0))],m=(.08,.18),zh='牙膏'),
 'card':dict(g=[('box',(.0428,.027,.0005),(0,0,0),(0,0,0))],m=(.004,.006),zh='卡片（1 毫米厚）'),
 'towel':dict(g=[('box',(.075,.045,.022),(0,0,0),(0,0,0))],m=(.1,.25),fr=(.5,1.),soft=1,zh='毛巾（叠好，近似软块）'),
 'sock':dict(chain=5,g=[],m=(.02,.05),fr=(.5,1.),soft=1,zh='袜子（近似软链条）'),
}
def gx(t,s,p,e):
    if len(e)==3 and e[0]=='z':
        a,ti=D(e[1]),D(e[2]); Rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); Ry=np.array([[math.cos(ti),0,math.sin(ti)],[0,1,0],[-math.sin(ti),0,math.cos(ti)]]); q=quat_from_mat(Rz@Ry)
    else:
        q=np.zeros(4); mj.mju_euler2Quat(q,np.radians(e),'xyz')
    return f'type="{t}" size="{f(*s)}" pos="{f(*p)}" quat="{f(*q)}"',q
def vol(t,s): return {'box':lambda:8*np.prod(s),'sphere':lambda:4.19*s[0]**3,'ellipsoid':lambda:4.19*np.prod(s),'cylinder':lambda:6.283*s[0]**2*s[1],'capsule':lambda:6.283*s[0]**2*s[1]}[t]()
def obj_xml(i,kind,mass,mu,pos):
    o=OBJ[kind]; cl='soft' if o.get('soft') else 'obj'; n=f'o{i}'; fr=f'friction="{mu:.3f} .003 .0002"'
    if o.get('chain'):
        k=o['chain']; s=''; e=''
        for j in range(k):
            p=pos if j==0 else (.032,0,0)
            s+=f'<body name="{n if j==0 else n+"_"+str(j)}" pos="{f(*p)}">'+('<freejoint/>' if j==0 else f'<joint type="ball" pos="-.016 0 0" damping=".0006" armature="1e-5"/>')+f'<geom name="{n}g{j}" class="{cl}" {fr} type="ellipsoid" size=".021 .026 .012" mass="{mass/k:.5f}"/>'; e+='</body>'
        return s+e
    V=[vol(t,s) for t,s,_,_ in o['g']]; tot=sum(V)
    s=f'<body name="{n}" pos="{f(*pos)}"><freejoint/>'
    for j,(t,sz,p,e) in enumerate(o['g']): s+=f'<geom name="{n}g{j}" class="{cl}" {fr} {gx(t,sz,p,e)[0]} mass="{mass*V[j]/tot:.6f}"/>'
    return s+'</body>'
rng0=np.random.default_rng(0)
def cloud(kind,n=420):
    o=OBJ[kind]; P=[];N=[]; gs=o['g']
    if o.get('chain'): gs=[('ellipsoid',(.021,.026,.012),(.032*j,0,0),(0,0,0)) for j in range(o['chain'])]
    ar=[vol(t,s)**(2/3) for t,s,_,_ in gs]
    for (t,s,p,e),a in zip(gs,ar):
        k=max(20,int(n*a/sum(ar))); q=gx(t,s,p,e)[1]; R=np.zeros(9); mj.mju_quat2Mat(R,q); R=R.reshape(3,3)
        if t=='box':
            s=np.array(s); A=np.array([s[1]*s[2],s[0]*s[2],s[0]*s[1]]); A=A+.12*A.sum(); ax=rng0.choice(3,k,p=A/A.sum()); x=rng0.uniform(-1,1,(k,3))*s; sg=rng0.choice([-1,1],k); x[np.arange(k),ax]=sg*s[ax]; nn=np.zeros((k,3)); nn[np.arange(k),ax]=sg
        elif t=='cylinder':
            r,h=s; a_=rng0.uniform(0,6.283,k); side=rng0.random(k)<h*2/(h*2+r); x=np.c_[np.cos(a_)*r,np.sin(a_)*r,rng0.uniform(-h,h,k)]; nn=np.c_[np.cos(a_),np.sin(a_),0*a_]; m=~side; rr=np.sqrt(rng0.random(k)); x[m,0]*=rr[m];x[m,1]*=rr[m]; sg=rng0.choice([-1,1],k); x[m,2]=sg[m]*h; nn[m]=np.c_[0*a_,0*a_,sg][m]
        else:
            s=np.array(s if len(s)==3 else (s[0],)*3); u=rng0.normal(size=(k,3)); u/=np.linalg.norm(u,axis=1)[:,None]; x=u*s; nn=u/s; nn/=np.linalg.norm(nn,axis=1)[:,None]
        P.append(x@R.T+p); N.append(nn@R.T)
        kk=k//2; sc=rng0.uniform(.1,.97,kk)[:,None]; P.append((x[:kk]*sc)@R.T+p); N.append(np.zeros((kk,3)))
    return np.vstack(P),np.vstack(N)
CL={k:cloud(k) for k in OBJ}
HEAD='''<mujoco><compiler angle="degree" autolimits="true"/><option timestep=".002" cone="elliptic" impratio="10" integrator="implicitfast" noslip_iterations="4"/><size memory="40M"/>
<default><geom condim="4" solref=".006 1" solimp=".95 .99 .001"/>
<default class="hand"><geom contype="2" conaffinity="1" friction=".4 .002 .0001"/></default>
<default class="pad"><geom contype="2" conaffinity="1" friction="PADMU .004 .0002" solref=".012 1" solimp=".9 .96 .002" priority="0"/></default>
<default class="obj"><geom contype="1" conaffinity="3"/></default>
<default class="soft"><geom contype="1" conaffinity="3" solref=".02 1" solimp=".7 .95 .008"/></default>
<default class="env"><geom contype="1" conaffinity="3" friction=".4 .003 .0002"/></default></default>'''
class Scene:
    power=True; slip=7.5; ref=None; ideal=True; frozen=False; ctrl=None; kp=1500.; kd=55.; Fm=30.; kr=25.; Tm=4.; nn=2
    '''env: xml of fixed things; objs: [(kind,mass,mu,pos,R)]'''
    def __init__(s,objs,env='',des=None,table=True,mocap=''):
        des={k:v for k,v in (des or {}).items() if k!='dmu'}; s.des={**DES,**des}; a,h,eq,act=hand_xml(s.des); s.kinds=[o[0] for o in objs]
        t='<geom name="table" class="env" type="plane" size="2 2 .1"/>' if table else ''
        # friction is set on the object; MuJoCo takes the larger of the two, so the pad's own value is kept tiny
        x=HEAD.replace('PADMU','.05')+f'<asset>{a}</asset><worldbody>{t}{env}{mocap}{h}'+''.join(obj_xml(i,k,m,mu,p) for i,(k,m,mu,p,R) in enumerate(objs))+f'</worldbody><equality>{eq}</equality><actuator>{act}</actuator></mujoco>'
        s.m=mj.MjModel.from_xml_string(x); s.d=mj.MjData(s.m); m=s.m
        s.hb=m.body('hand').id; s.hq=m.joint('hj').qposadr[0]; s.hv=m.joint('hj').dofadr[0]
        s.m.dof_damping[s.hv:s.hv+3]=55; s.m.dof_damping[s.hv+3:s.hv+6]=.45; s.vt=np.zeros(3)
        s.jq={n:m.joint(n).qposadr[0] for n in('ga','gb','gt','qa','qb','qt')}
        s.ob=[m.body(f'o{i}').id for i in range(len(objs))]; s.oq=[m.jnt_qposadr[m.body_jntadr[b]] for b in s.ob]; s.ov=[m.jnt_dofadr[m.body_jntadr[b]] for b in s.ob]
        for i,o in enumerate(objs): 
            if o[4] is not None: s.d.qpos[s.oq[i]+3:s.oq[i]+7]=quat_from_mat(o[4])
        root=m.body_rootid; s.ghand=root[m.geom_bodyid]==s.hb
        s.gobj=np.full(m.ngeom,-1)
        for i,b in enumerate(s.ob): s.gobj[root[m.geom_bodyid]==b]=i
        s.gpad=np.zeros(m.ngeom,int)
        for g in range(m.ngeom):
            n=m.body(m.geom_bodyid[g]).name
            if n in('pa','pb','la','lb'): s.gpad[g]=1
            if n in('pt','lt'): s.gpad[g]=-1
        s.target=(np.array([0,0,1.]),np.eye(3)); s.g=0.6; s.gc=0.6; s.gone=set(); s.pulse=np.zeros(3); s.pc=np.array([0,0,1.]); s.set_hand(s.d,np.array([0,-.5,1.]),np.diag([1,-1,-1.]),.6); s.hold((np.array([0,-.5,1.]),np.diag([1,-1,-1.])))
        s.peak=0
    def zc(s,g): return PIV+s.des['palm']+s.des['link']*math.cos(g)+.013
    def set_hand(s,d,pc,R,g):
        d.qpos[s.hq:s.hq+3]=pc-R[:,2]*s.zc(g); d.qpos[s.hq+3:s.hq+7]=quat_from_mat(R)
        for k in s.jq: d.qpos[s.jq[k]]=g
    def hold(s,t):
        if not s.frozen: s.target=(t[0].copy(),t[1].copy())
    def step(s,n=1):
        d,m=s.d,s.m; nn=s.nn
        for _ in range((n+nn-1)//nn):
            if s.ctrl: s.ctrl(s)
            g=d.qpos[s.jq['ga']]
            if 'coef' in s.des:
                if s.power: T=s.des['coef']*math.cos(g); m.actuator_forcerange[0]=[-T,T]
                else: # motor dead: the clutch lets the fingers close freely and resists opening up to the slipping disc's limit
                    T=s.slip*2*L*math.cos(g); K=40.; m.actuator_forcerange[0]=[-T,0]
                    if s.ref is None: s.ref=g-(min(T,s.des['coef']*math.cos(g))/K if s.ideal else 0.)
                    s.ref=max(min(s.ref,g),g-T/K); s.gc=0
            pc,R=s.target; tp=pc-R[:,2]*s.zc(g)
            v=d.qvel[s.hv:s.hv+6]; F=s.kp*(tp-d.qpos[s.hq:s.hq+3])+s.kd*s.vt*(not s.frozen); nF=np.linalg.norm(F)
            if nF>s.Fm+s.kd*np.linalg.norm(s.vt): F*=(s.Fm+s.kd*np.linalg.norm(s.vt))/nF
            Rh=d.xmat[s.hb].reshape(3,3); E=R@Rh.T; w=.5*np.array([E[2,1]-E[1,2],E[0,2]-E[2,0],E[1,0]-E[0,1]]); T=Rh.T@(s.kr*w); T=np.clip(T,-s.Tm,s.Tm)
            d.qfrc_applied[s.hv:s.hv+3]=F+s.pulse; d.qfrc_applied[s.hv+3:s.hv+6]=T; d.ctrl[0]=(s.gc if s.gc>.001 else D(s.des['gmin'])) if s.power else s.ref
            mj.mj_step(m,d,nn)
    def move(s,pc,R,T,touch=0):
        p0,R0=s.target; n=max(1,int(T/.012)); q0,q1=quat_from_mat(R0),quat_from_mat(R)
        if q0@q1<0:q1=-q1
        for i in range(1,n+1):
            u=i/n; u=u*u*(3-2*u); q=(1-u)*q0+u*q1; q/=np.linalg.norm(q); M=np.zeros(9); mj.mju_quat2Mat(M,q)
            np_=p0+(pc-p0)*u; s.vt=(np_-s.target[0])/.012; s.hold((np_,M.reshape(3,3))); s.step(6)
            if touch:
                e=s.d.qpos[s.hq:s.hq+3]-(s.target[0]-s.target[1][:,2]*s.zc(s.d.qpos[s.jq['ga']]))
                push=-(e@s.target[1][:,2])*1500
                if push>touch and u>.5: s.hold((s.target[0]-s.target[1][:,2]*(push/1500+.001),s.target[1])); s.vt=np.zeros(3); return True
        s.vt=np.zeros(3); return False
    def opose(s,i,d=None): d=d or s.d; return d.xpos[s.ob[i]].copy(),d.xmat[s.ob[i]].reshape(3,3).copy()
    def ocloud(s,i,d=None):
        d=d or s.d; k=s.kinds[i]; P,N=CL[k]
        if OBJ[k].get('chain'):
            n=OBJ[k]['chain']; c=len(P)//n; A=[];B=[]
            for j in range(n):
                b=s.ob[i]+j; Rb=d.xmat[b].reshape(3,3); A.append((P[j*c:(j+1)*c]-[.032*j,0,0])@Rb.T+d.xpos[b]); B.append(N[j*c:(j+1)*c]@Rb.T)
            return np.vstack(A),np.vstack(B)
        p,R=s.opose(i,d); return P@R.T+p,N@R.T
    def touchforce(s):
        d=s.d; F={1:0.,-1:0.}; w=np.zeros(6)
        for c in range(d.ncon):
            a,b=d.contact.geom[c]
            for g,o in((a,b),(b,a)):
                if s.gpad[g] and s.gobj[o]>=0: mj.mj_contactForce(s.m,d,c,w); F[s.gpad[g]]+=w[0]
        return F
    def collides(s,d,tol=.0005,walltol=None):
        c=d.contact
        for k in range(d.ncon):
            a,b=c.geom[k]
            if s.ghand[a]!=s.ghand[b]:
                o=b if s.ghand[a] else a; t=tol
                if walltol is not None and s.gobj[o]<0 and s.m.geom(o).name!='table': t=walltol
                if c.dist[k]<-t: return s.gobj[o]
        return None
    def gap(s): return 2*s.des['link']*math.sin(s.d.qpos[s.jq['ga']])+.005
def frame(a,roll):
    a=a/np.linalg.norm(a); ref=np.array([0,0,1.]) if abs(a[2])<.9 else np.array([0,1.,0]); x=np.cross(ref,a); x/=np.linalg.norm(x); y=np.cross(a,x); c,s=math.cos(roll),math.sin(roll)
    X=c*x+s*y; return np.c_[X,np.cross(a,X),a]
def orients(mode,rolls=12):
    O=[]
    if mode=='table':
        for el in(90,65,40,18):
            for az in((0,) if el==90 else(-45,0,45)):
                a=np.array([math.sin(D(az))*math.cos(D(el)),math.cos(D(az))*math.cos(D(el)),-math.sin(D(el))])
                O+=[frame(a,2*math.pi*r/(2*rolls)*1.0) for r in range(rolls*(2 if el==90 else 1))]
    else:
        for el in(90,72,56):
            for az in((0,) if el==90 else range(0,360,45)):
                a=np.array([math.sin(D(az))*math.cos(D(el)),math.cos(D(az))*math.cos(D(el)),-math.sin(D(el))])
                O+=[frame(a,2*math.pi*r/rolls) for r in range(rolls)]
    return O
ORI={'table':orients('table'),'bin':orients('bin')}
def plan(s,i,d,rng,mode='table',margin=.008,ncheck=260,walltol=None,want=1,wmin=0,az0=0,down=False,floor=True):
    '''d: believed state. Returns list of (pc,R,W,g_open) and the reason if none.'''
    P,N=s.ocloud(i,d); com=P.mean(0) if not OBJ[s.kinds[i]].get('chain') else P.mean(0); cand=[]; gm=D(s.des['gmax']); wmax=2*s.des['link']*math.sin(gm)
    wide=0
    Os=ORI[mode]; Ro=s.opose(i,d)[1]; ex=[]
    if az0:
        c_,s_=math.cos(-D(az0)),math.sin(-D(az0)); Z=np.array([[c_,-s_,0],[s_,c_,0],[0,0,1.]]); Os=[Z@R for R in Os]
    if down: Os=[R for R in Os if R[2,2]<-.9]
    for j in range(3):
        y=np.array([Ro[0,j],Ro[1,j],0.]); n_=np.linalg.norm(y)
        if n_>.4:
            y/=n_
            for sg in(1,-1): ex.append(np.c_[np.cross(y*sg,[0,0,-1.]),y*sg,[0,0,-1.]])
    for R in ex+Os:
        Q=np.vstack([com,P[rng.integers(len(P),size=5)]])
        A=P@R; Qa=Q@R; Nc=N@R[:,1]
        for k in range(len(Q)):
            q=Qa[k].copy(); 
            dzs=[0,.008,-.012]
            if mode=='table' and R[2,2]<-.99: dzs.append(-s.des['tipz']-.0007-q[2])
            for dz in dzs:
                z0=q[2]+dz; b=(abs(A[:,0]-q[0])<.0155)&(A[:,2]-z0>-.012)&(A[:,2]-z0<s.des['tipz']+.0002); y=A[b,1]
                if len(y)<6: continue
                o=np.argsort(y); ys=y[o]; cuts=np.where(np.diff(ys)>.020)[0]; st=np.r_[0,cuts+1]; en=np.r_[cuts,len(ys)-1]
                j=int(np.argmin([max(ys[a]-q[1],q[1]-ys[e],0) for a,e in zip(st,en)])); lo,hi=ys[st[j]],ys[en[j]]; W=hi-lo
                if W>wmax-.003: wide+=1; continue
                if W<wmin: continue
                nb=Nc[b][o][st[j]:en[j]+1]; yy=ys[st[j]:en[j]+1]; xx=A[b,0][o][st[j]:en[j]+1]
                H=(yy>hi-.004)&(abs(nb)>.3); Lw=(yy<lo+.004)&(abs(nb)>.3)
                if not H.any() or not Lw.any(): continue
                al=min(abs(nb[H]).mean(),abs(nb[Lw]).mean()); 
                if al<.75: continue
                sp=min(np.ptp(xx[H]),np.ptp(xx[Lw]))/.03
                pc=R@np.array([q[0],(lo+hi)/2,z0])
                if floor and mode=='table' and pc[2]+R[2,2]*s.des['tipz']-abs(R[2,1])*(W/2+.012)<0: continue
                r=(com-pc); r=np.linalg.norm(r-(r@R[:,1])*R[:,1])
                cand.append((al+.35*min(1,sp)-4*r-1.2*W-(.0 if R[2,2]<-.9 else .05)+.02*rng.random(),pc,R,W))
    if not cand: return [],'太宽' if wide else '没有平行面'
    cand.sort(key=lambda c:-c[0]); cnt={}; ordr=[]
    for c in cand:
        k_=tuple(np.round(c[2][:,2],2))+tuple(np.round(c[2][:,1],1)); cnt[k_]=cnt.get(k_,0)+1; ordr.append((cnt[k_]-1)*.12-c[0])
    cand=[cand[j] for j in np.argsort(ordr)]; got=[]; d2=s.d2 if hasattr(s,'d2') else mj.MjData(s.m); s.d2=d2; hit={}
    for c in cand[:ncheck]:
        _,pc,R,W=c; ok=False
        for mg in(margin,margin*.5,.0025):
            wo=min(W+2*mg,wmax); g=math.asin(min(1,max(0,wo)/(2*s.des['link'])))
            bad=None
            for back in(0,.02,.05):
                d2.qpos[:]=d.qpos; s.set_hand(d2,pc-R[:,2]*back,R,g); mj.mj_kinematics(s.m,d2); mj.mj_collision(s.m,d2); bad=s.collides(d2,.0005,walltol)
                if bad is not None: break
            if bad is None: ok=True; break
        if ok: # closed on the object, the links and palm must still be clear of it
            gc=math.asin(min(1,max(0,W-.005+.0015)/(2*s.des['link']))); d2.qpos[:]=d.qpos; s.set_hand(d2,pc,R,gc); mj.mj_kinematics(s.m,d2); mj.mj_collision(s.m,d2)
            for k in range(d2.ncon):
                a,b=d2.contact.geom[k]
                for h,o in((a,b),(b,a)):
                    if s.ghand[h] and s.gobj[o]==i and not s.m.body(s.m.geom_bodyid[h]).name.startswith('p') and d2.contact.dist[k]<-.0015: ok=False; bad='link'
        if ok: got.append((pc,R,W,g)); 
        else: hit[bad]=hit.get(bad,0)+1
        if len(got)>=want: break
    if got: return got,''
    b=max(hit,key=hit.get); s.blockers=hit; return [],('手伸不进去（墙或台面挡住）' if b==-1 else '手指连杆先碰到物品' if b=='link' else '被自己的形状挡住' if b==i else '被别的东西挡住')
def believe(s,i,rng,exy,eyaw,ez):
    d=mj.MjData(s.m); d.qpos[:]=s.d.qpos; q=s.oq[i]; e=rng.normal(0,1,3)*[exy/math.sqrt(2),exy/math.sqrt(2),ez]; d.qpos[q:q+3]+=e
    a=D(rng.normal(0,eyaw)); dq=np.array([math.cos(a/2),0,0,math.sin(a/2)]); r=np.zeros(4); mj.mju_mulQuat(r,dq,d.qpos[q+3:q+7]); d.qpos[q+3:q+7]=r
    mj.mj_forward(s.m,d); return d
def grasp(s,G,touch=0,retreat=.08,lift=.15,up=None):
    '''Go in, close, lift 20 mm, then to lift. Returns measured width after closing.'''
    pc,R,W,g=G; s.gc=g; s.hold((pc-R[:,2]*retreat+[0,0,.0],R)); s.place(pc-R[:,2]*retreat,R,g)
    s.step(30); s.move(pc,R,.8,touch); s.gc=0; s.step(40)
    for _ in range(40):
        s.step(10)
        if abs(s.d.qvel[s.m.joint('ga').dofadr[0]])<.02 and _>12: break
    s.step(60); return s.gap()
def place(s,pc,R,g):
    s.set_hand(s.d,pc,R,g); s.d.qvel[s.hv:s.hv+6]=0
    for n in s.jq: s.d.qvel[s.m.joint(n).dofadr[0]]=0
    s.hold((pc,R))
Scene.place=place
def held(s,i):
    F=s.touchforce(); return F[1]>.05 and F[-1]>.05

def restpose(kind,yaw):
    o=OBJ[kind]; a=yaw; Rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
    if o.get('lying'): Rz=Rz@np.array([[1,0,0],[0,0,-1.],[0,1,0]])
    P=CL[kind][0]@Rz.T; return Rz,-P[:,2].min()+.001,P
ERR={5:(.005,3,.0025),10:(.010,5,.004),'close':(.002,1,.001)}
def trial(kind,seed,err=10,loop=True,case='open',des=None,disturb=True,tries=3):
    rng=np.random.default_rng(seed*7919+hash_(kind)); o=OBJ[kind]; m=rng.uniform(*o['m']); mu=rng.uniform(*o.get('fr',(.3,.9)))*(1+(des or {}).get('dmu',0)); yaw=rng.uniform(0,6.283)
    if case in('wall','corner','over') and kind in('phone','remote','book','shoe','smallshoe','paste','card','towel','bottle'): yaw=rng.choice([0,1.5708])+rng.normal(0,.03) if case!='over' else 1.5708+rng.normal(0,.05)
    R,z,P=restpose(kind,yaw); x,y=0.,0.; env=''; table=True
    W='<geom class="env" type="box" size="{}" pos="{}"/>'
    if case in('wall','corner'):
        wy=P[:,1].max()+rng.uniform(.001,.010); env+=W.format('1 .02 .5',f'0 {wy+.02} .5')
        if case=='corner': wx=P[:,0].max()+rng.uniform(.001,.010); env+=W.format('.02 1 .5',f'{wx+.02} 0 .5')
    if case in('shelf','over'):
        e=P[:,1].min()-(rng.uniform(.005,.03) if case=='shelf' else -.045); table=False
        env=f'<geom name="table" class="env" type="box" size=".6 .2 .015" pos="0 {e+.2} -.015"/>'+W.format('.6 .2 .01',f'0 {e+.2} {.27}')
    s=Scene([(kind,m,mu,(x,y,z),R)],env,des,table); s.step(150); info=dict(kind=kind,mu=mu,m=m,case=case,err=err,loop=loop); wmin=.06 if kind in('mugfull','mugwet') else 0; az=45 if case=='corner' else 0; why='没夹到'; T=4.
    for t in range(tries if loop else 1):
        T+=4+3
        if loop: s.move(np.array([0,-.5,.6]) if case!='shelf' else np.array([0,-.6,.1]),np.diag([1,-1,-1.]),.05); s.step(100)
        b=believe(s,0,rng,*ERR['close' if loop else err])
        if kind=='card': b.qpos[s.oq[0]+2]=.0007; mj.mj_forward(s.m,b) # table plane is known
        G,w=plan(s,0,b,rng,margin=.006 if loop else .004+.6*ERR[err][0],wmin=wmin,az0=az,floor=case!='over',want=t+1)
        if not G:
            if loop and w.startswith('手伸'): b=believe(s,0,rng,*ERR['close']); G,w=plan(s,0,b,rng,margin=.003,wmin=wmin,az0=az,ncheck=700,floor=case!='over')
            if not G: return dict(info,out='never',why=w,tries=t+1,T=T)
        pc,Rg,Wd,g=G[-1]; gap=grasp(s,G[-1],touch=7 if loop else 0); F=s.touchforce(); T+=3+1.5; tgt=s.target[0].copy(); c0=s.ocloud(0)[0].mean(0)
        got=F[1]>.05 and F[-1]>.05; info['F']=.5*(F[1]+F[-1])
        if loop and (not got or abs(gap-Wd-.0025)>.012+(.03 if o.get('soft') else 0)):
            why='碰到但宽度不对' if got else '没夹到'; s.gc=g; s.step(200); s.move(tgt-Rg[:,2]*.1,Rg,.6); T+=3; continue
        s.move(tgt+[0,0,.02],Rg,.4); s.step(60); T+=1.5; up=s.ocloud(0)[0].mean(0)[2]-c0[2]; ok=held(s,0) and up>.008
        if ok: break
        why='夹到了，一提就滑' if got else '没夹到'
        if loop: s.move(tgt+[0,0,.003],Rg,.3); s.gc=g; s.step(200); s.move(tgt-Rg[:,2]*.1,Rg,.6); T+=3
    else:
        return dict(info,out='never',why=why,tries=t+1,T=T)
    if not ok: return dict(info,out='never',why=why,tries=t+1,T=T)
    def rel():
        Rh=s.d.xmat[s.hb].reshape(3,3); ph=s.target[0]*0+s.d.qpos[s.hq:s.hq+3]+Rh[:,2]*s.zc(s.d.qpos[s.jq['ga']]); return Rh.T@(s.ocloud(0)[0].mean(0)-ph),Rh.T@s.opose(0)[1]
    r0=rel(); up0=s.opose(0)[1].copy(); info.update(tries=t+1,T=T,W=Wd,tilt0=0.)
    stage='提起'
    def lost(): return not held(s,0) and np.linalg.norm(rel()[0]-r0[0])>.05
    p=s.target[0].copy()
    if case in('shelf',): s.move(p+[0,-.45,.0],Rg,1.8); p=s.target[0].copy()
    s.move(p+[0,0,.15],Rg,1.2); s.step(50)
    if not lost() and disturb:
        for stage in('转腰','过门槛','急停','被撞'):
            p=s.target[0].copy(); R0=s.target[1].copy()
            if stage=='转腰':
                c=p-[0,.6,0]
                for k in range(1,151):
                    u=k/150; u=u*u*(3-2*u); a=D(60)*u; Z=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); q=c+Z@(p-c); s.vt=(q-s.target[0])/.012; s.hold((q,Z@R0)); s.step(6)
            elif stage=='过门槛':
                for k in range(120): s.vt=np.zeros(3); s.hold((p+[0,0,.01*(1-math.cos(2*math.pi*(k%30)/30))*(k<90)],R0)); s.step(6)
            elif stage=='急停':
                for k in range(60): u=min(1,k/20); s.vt=np.array([0,.3*u,0]); s.hold((s.target[0]+s.vt*.012,R0)); s.step(6)
                for k in range(5): s.vt=np.array([0,.3*(1-k/5),0]); s.hold((s.target[0]+s.vt*.012,R0)); s.step(6)
            else:
                a=rng.uniform(0,6.283); s.vt=np.zeros(3); s.pulse=25*np.array([math.cos(a),math.sin(a),.3]); s.step(50); s.pulse=np.zeros(3)
            s.vt=np.zeros(3); s.step(80)
            if lost(): break
    if lost(): return dict(info,out='drop',why='掉落：'+stage)
    r1=rel(); dp=np.linalg.norm(r1[0]-r0[0]); da=math.degrees(math.acos(max(-1,min(1,(np.trace(r0[1].T@r1[1])-1)/2)))) if not o.get('chain') else 0
    tilt=math.degrees(math.acos(max(-1,min(1,(Rg@Rg.T@s.opose(0)[1])[2,2])))) 
    if o.get('upright') and tilt>25: return dict(info,out='slip',why='杯子歪了超过 25 度，水会洒')
    if not o.get('chain') and (dp>.015 or da>25): return dict(info,out='slip',why='在手里滑动或转动')
    return dict(info,out='held',why='')
def hash_(k): return sum(ord(c)*(i+3) for i,c in enumerate(k))

CAND=dict(tip='cand',palm=.018,tipz=.023,back=.0045,T=1.35)
K1=dict(tip='k1',gmin=-2,gmax=66,jmax=75)
K3=dict(K1,px=.0075,py=.0195)
K4=dict(tip='k4',gmin=-2,gmax=66,jmax=75,palm=.026,px=.011,py=.025)
K5=dict(tip='k5',gmin=-2,gmax=59,jmax=60,palm=.026,px=.011,py=.025,T=.93,coef=.93)
VARS=dict(k5=K5,k5n14=dict(K5,T=1.62,coef=1.62),k4=K4,k4n14=dict(K4,T=1.4),k4hi=dict(K4,T=2.9),k3=K3,k3n14=dict(K3,T=1.4),k3hi=dict(K3,T=2.9),k3b=dict(K3,bev=.0004),k3g60=dict(K3,gmax=60),base66=dict(gmin=-2,gmax=66,jmax=75),k3n=dict(K3,px=0,py=.0165),base={},k1=K1,k1n14=dict(K1,T=1.4),n14=dict(T=1.4),nonail=dict(tip='std',tipz=.017),grippy=dict(dmu=.4))

import re,os
def design_torque(p='k5-old-pad/palm.part.txt'):
    t=open(p).read(); m=re.search(r'([0-9.]+) N.?m at the fingers',t); c=re.search(r'caps each pad at about ([0-9.]+) N',t)
    if m: return float(m.group(1)),p+': %s N m at the fingers'%m.group(1)
    return .75,p+': no torque written, only "each pad about %s N"; 0.75 N m is the CAD correction'%(c.group(1) if c else '?')
def torques(p):
    return [float(x) for x in re.findall(r'([0-9.]+) N.?m (?:at the fingers|or about)',open(p).read())]
K5P='k5-old-pad' if os.environ.get('PAD')=='old' else '../../cad-v5-draft' # pad file: old slope to the lip 3 mm, new 9 mm
if not os.path.exists(K5P+'/palm.part.txt'): raise SystemExit('读不到图纸：'+K5P+'，请在 grip 文件夹里运行')
if True:
    t=open(K5P+'/palm.part.txt').read(); a=re.findall(r'(\d+) N a side = ([0-9.]+) N m at the',t); b=[float(x) for x in re.search(r'equal ([0-9.]+) and ([0-9.]+) N m times the cosine',t).groups()]
    assert b==[K5['coef'],VARS['k5n14']['coef']],b
    st={re.search(r'\[-3 mm, -9.5 mm\], \[-([0-9.]+) mm, -9.5 mm\], \[-26 mm, -12 mm\]',open(K5P+'/'+q+'_pad.part.txt').read()).group(1) for q in('finger','thumb')}
    assert st in({'17'},{'23'}),st
    if st=={'17'}: K5['ramp']=VARS['k5n14']['ramp']=True
    print('torque: %s palm file'%K5P,', '.join('%s N a side = %s N m at the motor pinion'%x for x in a),'; %.2f and %.2f N m x cos(angle) on the finger pivots; slope to the lip %d mm'%(*b,26-int(min(st))),flush=True)
