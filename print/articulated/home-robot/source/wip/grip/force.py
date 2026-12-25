import sys,json,time
import grip; from grip import *
g9=9.81
OBJ['papercup']=dict(g=ring(.040,.10,.003),m=(.010,.016),fr=(.3,.6)); OBJ['papercupfull']=dict(g=ring(.040,.10,.003),m=(.20,.27),fr=(.3,.6)); OBJ['thinglass']=dict(g=ring(.0325,.12,.003),m=(.10,.17),fr=(.2,.6))
for k in('papercup','papercupfull','thinglass'): CL[k]=cloud(k)
# damage limit per side in N, and where it comes from: S sourced, C hand calculation, A assumed
LIM=dict(papercup=(2.7,'S'),papercupfull=(2.7,'S'),thinglass=(17,'C'),bottle=(10,'A'),mug=(500,'C'),mugfull=(500,'C'),glass=(230,'C'),toy=(50,'A'),apple=(40,'S'))
WM=dict(papercup=.05,papercupfull=.05,thinglass=.05,glass=.05,mug=.05,mugfull=.05,brushcup=.05)
LV=[.3,.6,1,1.4,1.9,2.5,3.2,4.2,5.5,7,9,12,15,18]
FR=.09 # gear friction, N m
def setT(s,F):
    c=math.cos(s.d.qpos[s.jq['ga']]); T=max(.0,F*2*s.des['link']*c+FR); s.m.actuator_forcerange[0]=[-T,T]
class C:
    '''mode fixed: constant motor torque; cur: chosen torque with a gain error; pad: pad force and slip'''
    def __init__(c,mode,F,rng,lim,des=.75):
        c.mode=mode;c.F=F;c.k=0;c.lim=lim;c.des=des;c.pk=0;c.f=0;c.buf=[];c.sl=[];c.gain=1+rng.normal(0,.10);c.off=rng.normal(0,.15);c.eff=1+(rng.uniform(-.3,.3) if mode=='cur' else rng.uniform(-.15,.15) if mode=='pad' else 0);c.rng=rng;c.cmd=F;c.tgt=F;c.on=False;c.open=None;c.maxF=0;c.hitk=0;c.f0=None;c.nslip=0
    def __call__(c,s):
        c.k+=2
        if c.open is None and not(c.mode=='pad' and c.hitk==1): s.gc=max(0,s.gc-(.6 if c.mode=='pad' and not c.on else 1.2)*.004)
        if c.k%6: return
        Fr=s.touchforce(); f=max(Fr[1],Fr[-1]); c.f+=.5*(f-c.f); c.pk=max(c.pk,c.f)
        if c.mode=='fixed': s.m.actuator_forcerange[0]=[-c.des,c.des]; return
        if c.mode in('cur','lvl'): setT(s,c.F*c.eff); return
        # pad force: 10 ms samples, 30 ms old, 10 % gain and 0.15 N zero error, 0.05 N steps
        c.buf.append(round((.5*(Fr[1]+Fr[-1])*c.gain+c.off+c.rng.normal(0,.05))/.05)*.05)
        both=Fr[1]>.05 and Fr[-1]>.05
        v=np.zeros(6); mj.mj_objectVelocity(s.m,s.d,mj.mjtObj.mjOBJ_BODY,s.ob[0],v,0); vh=np.zeros(6); mj.mj_objectVelocity(s.m,s.d,mj.mjtObj.mjOBJ_BODY,s.hb,vh,0)
        r=s.d.xpos[s.ob[0]]-s.d.xpos[s.hb]; vr=v[3:]-(vh[3:]+np.cross(vh[:3],r)); R=s.d.xmat[s.hb].reshape(3,3); vr=vr-R[:,1]*(vr@R[:,1]); c.sl.append(np.linalg.norm(vr) if both and c.on else 0)
        one=1 if Fr[1]>.15 and Fr[-1]<=.05 else -1 if Fr[-1]>.15 and Fr[1]<=.05 else 0
        c.hitk=1 if one and not c.on else 0
        if one and not c.on: s.hold((s.target[0]+s.target[1][:,1]*one*.0006,s.target[1]))  # one side touches first: move the hand, not the thing
        if not both and not c.on: c.cmd=.15; setT(s,c.cmd); return
        old=c.buf[-4] if len(c.buf)>3 else c.buf[0]; slip=len(c.sl)>4 and c.sl[-4]>.004
        if slip: c.tgt=min(c.tgt*1.08+.10,c.lim*.75,18); c.nslip+=1
        c.cmd=min(max(c.cmd+.12*(c.tgt-old),-.6),c.tgt*1.6+.5); setT(s,c.cmd*c.eff)
def prep(kind,seed,des=None):
    rng=np.random.default_rng(seed*7919+hash_(kind)+5); o=OBJ[kind]; m=rng.uniform(*o['m']); mu=rng.uniform(*o.get('fr',(.3,.9))); R,z,P=restpose(kind,rng.uniform(0,6.283)); s=Scene([(kind,m,mu,(0,0,z),R)],des=des); s.step(150); b=believe(s,0,rng,*ERR['close']); wm=WM.get(kind,0)
    if wm: # grip the body, not the rim: thick shells for planning only
        P,N=CL[kind]; pp=rng0.uniform(0,6.283,200); k=np.c_[np.cos(pp)*.6*P[:,0].max(),np.sin(pp)*.6*P[:,0].max(),rng0.uniform(P[:,2].min(),P[:,2].max(),200)]; r=np.sqrt(rng0.random(200))[:,None]; k[:,:2]*=r; CL[kind]=(np.vstack([P,k]),np.vstack([N,0*k])); G,w=plan(s,0,b,rng,margin=.006,wmin=wm); CL[kind]=(P,N)
    else: G,w=plan(s,0,b,rng,margin=.006)
    return s,rng,G,m,mu,w
def carry(s,G,c,seed):
    '''close, wait, lift, turn, sill, stop, bump. Returns stage lost or '' '''
    pc,R,W,g=G; s.ctrl=None; s.m.actuator_forcerange[0]=[-s.des['T'],s.des['T']]; s.gc=g; s.place(pc-R[:,2]*.08,R,g); s.step(30); s.move(pc,R,.6,7); s.ctrl=c
    for _ in range(120): s.step(6)
    c.on=True; tgt=s.target[0].copy(); z0=s.ocloud(0)[0][:,2].mean(); p0=s.ocloud(0)[0].mean(0)-s.d.xpos[s.hb]
    F=s.touchforce(); c.f0=.5*(F[1]+F[-1])
    if not(F[1]>.02 and F[-1]>.02): return '没夹到'
    s.move(tgt+[0,0,.015],R,.8); s.move(tgt+[0,0,.15],R,1.2)
    def lost(): return not held(s,0) or s.ocloud(0)[0][:,2].mean()<z0+.08
    if lost(): return '提起'
    r0=s.ocloud(0)[0].mean(0); h0=s.d.xpos[s.hb].copy(); Rh0=s.d.xmat[s.hb].reshape(3,3).copy(); rel0=Rh0.T@(r0-h0)
    p=s.target[0].copy(); cc=p-[0,.6,0]
    for k in range(1,151):
        u=k/150; u=u*u*(3-2*u); a=D(60)*u; Z=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); q=cc+Z@(p-cc); s.vt=(q-s.target[0])/.012; s.hold((q,Z@R)); s.step(6)
    s.vt=np.zeros(3)
    if lost(): return '转腰'
    p=s.target[0].copy(); R1=s.target[1].copy()
    for k in range(120): s.hold((p+[0,0,.01*(1-math.cos(2*math.pi*(k%30)/30))*(k<90)],R1)); s.step(6)
    if lost(): return '过门槛'
    for k in range(65): u=min(1,k/20) if k<60 else 1-(k-59)/5; s.vt=np.array([0,.3*u,0]); s.hold((s.target[0]+s.vt*.012,R1)); s.step(6)
    s.vt=np.zeros(3); s.step(80)
    if lost(): return '急停'
    a=seed*2.4; s.pulse=25*np.array([math.cos(a),math.sin(a),.3]); s.step(50); s.pulse=np.zeros(3); s.step(100)
    if lost(): return '被撞'
    Rh=s.d.xmat[s.hb].reshape(3,3); rel=Rh.T@(s.ocloud(0)[0].mean(0)-s.d.xpos[s.hb]); c.dp=float(np.linalg.norm(rel-rel0)); return ''
def one(kind,seed,light=False,des=None):
    s,rng,G,m,mu,w=prep(kind,seed,des); lim=LIM.get(kind,(999,'-'))[0]; r=dict(kind=kind,seed=seed,m=m,mu=mu)
    if not G: return dict(r,plan=False,why=w)
    q0,v0=s.d.qpos.copy(),s.d.qvel.copy(); r['plan']=True
    def go(mode,F):
        s.ctrl=None
        mj.mj_resetData(s.m,s.d); s.d.qpos[:]=q0; s.d.qvel[:]=0; s.vt=np.zeros(3); s.pulse=np.zeros(3); mj.mj_forward(s.m,s.d); c=C(mode,F,np.random.default_rng(seed+77),lim); st=carry(s,G[0],c,seed); return st,c
    k=min(range(len(LV)),key=lambda j:abs(LV[j]-1.1*m*g9/(2*mu))); k=max(k,1); lo,hi=-1,len(LV); best=None
    while hi-lo>1:
        st,c=go('lvl',LV[k])
        if st: lo=k; k=min(k+1,hi-1) if hi<len(LV) or k<len(LV)-1 else k
        else: hi=k; best=c; k=max(k-1,lo+1)
    r['need']=best.f0 if best else None; r['cmd']=LV[hi] if best else None
    r['hand']=m*g9/(2*mu); o=OBJ[kind]; mm=o['m'][1]; Fs=max(1.,min(2*mm*g9/(2*.4),.8*lim,17)); r['set']=Fs
    if light: return r
    for mode,F in(('fixed',0),('cur',Fs),('pad',.8)):
        st,c=go(mode,F); r[mode]=dict(lost=st,peak=c.pk,crush=bool(c.pk>lim),dp=getattr(c,'dp',None),end=c.f,nslip=c.nslip)
    return r
if __name__=='__main__':
    tag,a,b,kinds=sys.argv[1:5]; vn=sys.argv[5] if len(sys.argv)>5 else 'base'; global_light=len(sys.argv)>6; fo=open(f'out/{tag}.jsonl','a')
    for k in kinds.split(','):
        t=time.time(); L=[]
        for sd in range(int(a),int(b)):
            r=one(k,sd,global_light,VARS[vn]); r['des']=vn; r['tag']=tag; r['ver']='95e0'; L.append(r); fo.write(json.dumps(r,ensure_ascii=False,default=float)+'\n'); fo.flush()
        G=[r for r in L if r['plan']]; n=[r['need'] or 99 for r in G]
        if global_light: print(tag,k,'light',len(G),sorted(round(x,1) for x in n)[::5],flush=True); continue
        print(tag,vn,k,'planned %d/%d'%(len(G),len(L)),'need p50 %.1f p90 %.1f max %.1f'%(np.median(n),np.percentile(n,90),max(n)) if G else '','hand p90 %.1f'%np.percentile([r['hand'] for r in G],90) if G else '',{m:'held %d drop %d crush %d peak %.1f'%(sum(not r[m]['lost'] and not r[m]['crush'] for r in G),sum(bool(r[m]['lost']) for r in G),sum(r[m]['crush'] for r in G),np.median([r[m]['peak'] for r in G])) for m in('fixed','cur','pad')},'%.0fs'%(time.time()-t),flush=True)
