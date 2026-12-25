import os; os.environ['HAND']='k5'
import sys,json,time
import k4x; from k4x import *
import flat
# ---------- power cut halfway through the turn of the waist
class Cut(Cl):
    mode=None; slip=7.5; ideal=True
    def __call__(c,s):
        if c.on and c.mode and s.power:
            R=s.target[1]
            if not hasattr(c,'R0'): c.R0=R.copy()
            E=R@c.R0.T
            if math.degrees(math.atan2(E[1,0],E[0,0]))>30:
                s.power=False; s.slip=c.slip; s.ideal=c.ideal; s.frozen=c.mode=='all'; c.rc=s.d.xmat[s.hb].reshape(3,3).T@(s.d.xpos[s.ob[0]]-s.d.xpos[s.hb]); c.tc=c.mt; c.mt=0.
        super().__call__(s)
def setup(mode,slip,ideal,rng):
    c=Cut(); c.mode=mode; c.slip=slip if slip else rng.uniform(7,8); c.ideal=ideal; return c
def judge(s,G,c,seed):
    '''carried = still hanging in the hand at the end, less than 50 mm from where it was; both-sides contact is noted apart'''
    h_=force.held
    def rel(): return s.d.xmat[s.hb].reshape(3,3).T@(s.d.xpos[s.ob[0]]-s.d.xpos[s.hb])
    ref=[None]
    def held_(ss,i):
        F=ss.touchforce()
        if ref[0] is None: ref[0]=rel()
        return max(F[1],F[-1])>.05 and np.linalg.norm(rel()-ref[0])<.05
    force.held=held_
    try: st=carry(s,G,c,seed)
    finally: force.held=h_
    F=s.touchforce(); r0=getattr(c,'rc',ref[0]); return dict(ok=not st,why=st,F=float(c.f0),F1=.5*(F[1]+F[-1]),pinched=bool(h_(s,0)),tilt=round(c.mt,1),slid=float(np.linalg.norm(rel()-r0)*1e3) if r0 is not None else 0)
bot=[('cylinder',(.044,.105),(0,0,-.02),(0,0,0)),('cylinder',(.030,.012),(0,0,.097),(0,0,0)),('cylinder',(.014,.016),(0,0,.125),(0,0,0)),('cylinder',(.0165,.002),(0,0,.131),(0,0,0)),('cylinder',(.015,.008),(0,0,.143),(0,0,0))]
def stiff(s): s.kp=3000.;s.kd=150.;s.Fm=90.;s.kr=40.;s.Tm=15.; s.m.dof_damping[s.hv:s.hv+3]=150; s.m.dof_damping[s.hv+3:s.hv+6]=2.
def bottle(seed,where,mode,slip=0,ideal=True,m=1.0,mu=None,T=1.62):
    rng=np.random.default_rng(seed*61+3); mu=mu or rng.uniform(.3,.7)
    if where=='body':
        g=[('cylinder',(.039,.105),(0,0,-.02),(0,0,0))]+[('box',(.006,.044*math.tan(math.pi/24),.105),(.038*math.cos(a),.038*math.sin(a),-.02),('z',math.degrees(a),0)) for a in np.array([k*math.pi/12 for k in(-2,-1,0,1,2,10,11,12,13,14)]+[-math.pi/2])]+bot[1:]
        s=scene('b88',g,m,mu,.1255,T); stiff(s); p,R=s.opose(0); g0=D(57); e=rng.normal(0,.002/1.41,3); Rg=jig(fr([0,1,0],[1,0,0]),rng)
        z0=PIV+s.des['palm']+.009+.044; k=s.zc(g0); s.zc=lambda g,k=k:k; pc=p+[0,0,-.02]+e*[1,0,1]+Rg[:,2]*(k-z0+.0005)
    else:
        s=scene('b88',bot,m,mu,.1255,T); stiff(s); p,R=s.opose(0); g0=math.asin(.042/(2*L)); e=rng.normal(0,.002/1.41,3); Rg=jig(fr([0,0,-1],[0,1,0]),rng); pc=p+[0,0,.141]+e*[1,1,.5]
    return dict(judge(s,(pc,Rg,0,g0),setup(mode,slip,ideal,rng),seed),m=m,mu=mu)
def mug(seed,wet,mode,slip=0,ideal=True):
    cc=[None]; o=k4x.finish
    def fin(s,G,c,seed): rng=np.random.default_rng(seed+5); return judge(s,G,setup(mode,slip,ideal,rng),seed)
    k4x.finish=fin
    try: return handle(seed,wet,1.62)
    finally: k4x.finish=o
# ---------- load on the thumb nail
NAIL=dict(k5=dict(t=lambda z:np.interp(z,[27.3,36],[1.4,.6]),back=33.,front=30.),k4=dict(t=lambda z:np.interp(z,[27.3,36],[.8,.4]),back=30.,front=30.))
class NailMon:
    def __init__(c,kind): c.k=NAIL[kind]; c.Fm=0; c.sb=0; c.sf=0; c.g=None
    def __call__(c,s):
        m,d=s.m,s.d
        if c.g is None: c.g=[g for g in range(m.ngeom) if m.geom_type[g]==mj.mjtGeom.mjGEOM_MESH and m.mesh(m.geom_dataid[g]).name.startswith('nail')][0]; c.b=m.body('pt').id
        P=[];w=np.zeros(6)
        for j in range(d.ncon):
            a,b=d.contact.geom[j]
            if c.g in(a,b):
                mj.mj_contactForce(m,d,j,w); f=d.contact.frame[j].reshape(3,3).T@w[:3]; f=f if b==c.g else -f; R=d.xmat[c.b].reshape(3,3); P.append((R.T@(d.contact.pos[j]-d.xpos[c.b])*1e3,R.T@f))
        if not P: c.h=[]; return
        x=[p[0] for p,_ in P]; F=np.sum([f for _,f in P],0); c.Fm=max(c.Fm,float(np.linalg.norm(F))); sp=max(x)-min(x)
        # local y of the thumb: the object lies on its +y side, so a push on the nail towards its rubber is -y
        for ref,sg,key in((c.k['back'],-1,'sb'),(27.3,-1,'su'),(c.k['front'],1,'sf')):
            M=sum(sg*f[1]*(p[2]-ref) for p,f in P if p[2]>ref); arm=np.mean([max(0,p[2]-ref) for p,_ in P]); b=min(22,sp+2*max(arm,1.5)); st=6*max(M,0)/(b*c.k['t'](ref)**2)
            setattr(c,key,max(getattr(c,key,0),float(st)))
def phone(seed,meth,closed,hand='k5'):
    flat.HAND=grip.K5 if hand=='k5' else grip.K4; flat.CLOSED=closed; flat.NM=n=NailMon(hand); flat.SF.clear(); flat.RP.clear(); r=flat.one('phoneR',meth,2,seed); return dict(r,F=float(flat.SF[-1]) if flat.SF else 0,push=flat.RP[-1] if flat.RP else 0,nailN=n.Fm,s_backed=n.sb,s_unbacked=getattr(n,'su',0),s_front=n.sf,tilt=0)
# ---------- a soft 13 mm rod, like a finger, caught at the low step and pulled out by hand with no power
def rod(seed,how,slip=0,ideal=True,power=False):
    rng=np.random.default_rng(seed*83+17); mu=rng.uniform(.4,1.0); SOFT=' solref=".03 1" solimp=".6 .95 .003"'
    ax=dict(end='0 0 1',side='1 0 0',front='1 0 0',deep='1 0 0')[how]; Rr=np.eye(3) if ax=='0 0 1' else np.array([[0,0,1.],[0,1,0],[-1,0,0]])
    OBJ['rod']=dict(g=[('cylinder',(.0065,.045),(0,0,0),(0,0,0))],m=(.05,.05)); CL['rod']=cloud('rod'); s=Scene([('rod',.05,mu,(0,0,1.),Rr)],des=grip.VARS['k5'],table=False); m,d=s.m,s.d
    for g in range(m.ngeom):
        if s.gobj[g]==0: m.geom_solref[g]=[.03,1]; m.geom_solimp[g,:3]=[.6,.95,.003]; m.geom_priority[g]=1
    stiff(s); b=s.ob[0]; ov=s.ov[0]; m.dof_damping[ov:ov+3]=400.; m.dof_damping[ov+3:ov+6]=.5; Rg=np.eye(3); g=math.asin(.032/(2*L)); s.gc=g
    # rod centre: 'end' pokes in from the front, 30 mm between the pads; 'front' lies across the flat of the pads; 'deep' behind it, against the palm side
    z=dict(end=.045+.036-.013-.030,side=.0,front=.0,deep=-.010)[how]; pc=np.array([0,0,1.-z])+[0,rng.normal(0,.001),rng.normal(0,.001)]
    s.place(pc,Rg,g); up=.05*9.81
    class K:
        F=np.zeros(3)
        def __call__(c,ss): ss.gc=max(0,ss.gc-.0048); d.xfrc_applied[b,:3]=c.F+[0,0,up]
    k=K(); s.ctrl=k; s.step(700); F=s.touchforce(); f0=.5*(F[1]+F[-1])
    if not power: s.power=False; s.slip=slip or rng.uniform(7,8); s.ideal=ideal
    s.step(150); F=s.touchforce(); f1=.5*(F[1]+F[-1]); u=dict(end=[0,0,1.],side=[1.,0,0],front=[0,0,1.],deep=[0,0,1.])[how]; u=np.array(u); m.dof_damping[ov:ov+3]=60.; p0=d.xpos[b]-d.xpos[s.hb]; pk=0; last=0.; out=False
    for i in range(1600):
        P=i*.05; k.F=u*P; s.step(4); mv=(d.xpos[b]-d.xpos[s.hb]-p0)@u
        F=s.touchforce(); v=(mv-last)/(.008); last=mv
        if v<.01: pk=P
        if mv>.045 or (F[1]+F[-1]<.05 and mv>.005): out=True; break
    return dict(ok=out,why='' if out else '80 N 还拉不出',F=f0,F1=f1,pull=pk,mu=mu,tilt=0)
def show(nm,r,t):
    w={}
    for x in r:
        if x['why']: w[x['why']]=w.get(x['why'],0)+1
    q=lambda k,f:f([x.get(k,0) for x in r]); p95=lambda v:float(np.percentile(v,95)); T=sorted(x['tilt'] for x in r if x['ok']) or [0]
    s=f"K5 {nm} {sum(x['ok'] for x in r)}/{len(r)} {w} side {q('F',np.median):.1f} N"
    if 'F1' in r[0]: s+=f" end {q('F1',np.median):.1f}"
    if 'slid' in r[0]: s+=f" both sides {sum(x['pinched'] for x in r)} slid med {q('slid',np.median):.1f} p95 {q('slid',p95):.1f} mm tilt med {T[len(T)//2]:.0f} worst {T[-1]:.0f} over25 {sum(x>25 for x in T)}"
    if 'yaw' in r[0]: s+=f" turned about the bar in the carry med {q('yaw',np.median):.0f} p95 {q('yaw',p95):.0f} worst {q('yaw',max):.0f} deg, lean med {T[len(T)//2]:.0f} worst {T[-1]:.0f}"
    if 'nailN' in r[0]: s+=f" pushes {q('push',np.mean):.1f} nail N med {q('nailN',np.median):.1f} max {q('nailN',max):.1f} | MPa backed med {q('s_backed',np.median):.0f} max {q('s_backed',max):.0f}, no backing med {q('s_unbacked',np.median):.0f} max {q('s_unbacked',max):.0f}, outwards max {q('s_front',max):.0f}"
    if 'pull' in r[0]: s+=f" pull min {q('pull',min):.1f} p5 {q('pull',lambda v:float(np.percentile(v,5))):.1f} med {q('pull',np.median):.1f} p95 {q('pull',p95):.1f} max {q('pull',max):.1f} N"
    print(s,'%.0fs'%(time.time()-t),flush=True)
J=dict(
 mug14=[('full mug handle dry 14N',lambda i:handle(i,0,1.62)),('full mug handle wet 14N',lambda i:handle(i,1,1.62))], bowl14=[('empty bowl rim 14N',lambda i:bowl(i,1.62))],
 mugcut=[(f'mug handle {"wet" if w else "dry"} power cut {mo}{x}',lambda i,w=w,mo=mo,sl=sl,idl=idl:mug(i,w,mo,sl,idl)) for w in(0,1) for mo,sl,idl,x in(('hand',0,True,''),('all',0,True,''))]+[('mug handle dry power cut hand, slack taken from the pads',lambda i:mug(i,0,'hand',0,False))],
 botcut=[(f'1 kg bottle {wh} power cut {mo}',lambda i,wh=wh,mo=mo:bottle(i,wh,mo,mu=.45 if wh=='body' else None)) for wh in('ring','body') for mo in(None,'hand','all')],
 phone=[(f'phone {me} {"hand closed" if cl else ""} {h}',lambda i,me=me,cl=cl,h=h:phone(i,me,cl,h)) for me,cl,h in(('down',False,'k5'),('edge',False,'k5'),('edge',True,'k5'),('edge',True,'k4'))],
 rod=[(f'13 mm soft rod {h} {x}',lambda i,h=h,sl=sl,p=p:rod(i,h,sl,True,p)) for h in('end','side','front','deep') for sl,p,x in((0,False,'no power'),)]+[('13 mm soft rod front power still on 8N',lambda i:rod(i,'front',0,True,True))])
if __name__=='__main__':
    what,tag,n=sys.argv[1:4]; fo=open(f'out/{tag}.jsonl','a')
    for nm,fn in J[what]:
        t=time.time(); r=[]
        for i in range(int(n)): r.append(fn(i)); fo.write(json.dumps(dict(r[-1],what=what,case=nm,i=i),ensure_ascii=False,default=float)+'\n')
        fo.flush(); show(nm,r,t)
