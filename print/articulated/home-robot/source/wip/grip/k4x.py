import sys,json,time
import force; from force import *
import os
K5ON=os.environ.get('HAND')=='k5'
des_of=lambda T:grip.VARS['k5' if T<1 else 'k5n14'] if K5ON else dict(grip.K4,T=T)
class Cl:
    '''closes at a steady speed; with F set it holds that force a side, otherwise the torque of the step; remembers the worst tilt'''
    on=False;dp=None
    def __init__(c,F=None,b=None): c.F=F;c.b=b;c.mt=0.;c.f0=0;c.z0=None
    def __call__(c,s):
        if c.F: T=c.F*2*L*math.cos(s.d.qpos[s.jq['ga']]); s.m.actuator_forcerange[0]=[-T,T]
        s.gc=max(0,s.gc-1.2*.004) if s.gc>0 else 0
        if c.on:
            z=s.d.xmat[s.ob[0]].reshape(3,3)[:,2]
            if c.z0 is None: c.z0=z.copy()
            c.mt=max(c.mt,math.degrees(math.acos(min(1,max(-1,z[2])))))
def fr(ap,y): ap=np.array(ap,float); y=np.array(y,float); ap/=np.linalg.norm(ap); y-=ap*(y@ap); y/=np.linalg.norm(y); return np.c_[np.cross(y,ap),y,ap]
def jig(R,rng,k=1.): 
    w=rng.normal(0,D(k)/1.41,3); q=np.zeros(4); mj.mju_axisAngle2Quat(q,w/np.linalg.norm(w),np.linalg.norm(w)); M=np.zeros(9); mj.mju_quat2Mat(M,q); return M.reshape(3,3)@R
def scene(kind,g,m,mu,z,T):
    OBJ[kind]=dict(g=g,m=(m,m)); CL[kind]=cloud(kind); s=Scene([(kind,m,mu,(0,0,z),None)],des=des_of(T)); s.step(120); return s
def finish(s,G,c,seed): 
    st=carry(s,G,c,seed); return dict(ok=not st,why=st,F=float(c.f0),tilt=round(c.mt,1),dp=c.dp)
def handle(seed,wet,T=1.4):
    rng=np.random.default_rng(seed*53+11); gap=rng.uniform(.018,.027); bar=rng.uniform(.005,.009); hh=rng.uniform(.020,.030); wd=rng.uniform(.005,.008); mu=rng.uniform(.15,.35) if wet else rng.uniform(.35,.7); m=rng.uniform(.45,.55)
    xb=.040+gap+bar/2; mid=.040+(gap+bar)/2; hw=(gap+bar)/2
    g=ring(.040,.095,.004)+[('box',(bar/2,wd,hh+.006),(xb,0,0),(0,0,0))]+[('box',(hw,wd,.003),(mid,0,s_*(hh+.003)),(0,0,0)) for s_ in(-1,1)]+[('cylinder',(.034,.034),(0,0,-.008),(0,0,0))]
    s=scene('mugh',g,m,mu,.0485,T); p,R=s.opose(0); e=rng.normal(0,.002/1.41,3); clear=min(.009,(gap-.0095)/2); op=bar/2+clear
    # fingers inside the handle, thumb outside; the upper finger just under the top of the handle
    pc=np.array([p[0]+xb,p[1],p[2]+hh-.0165])+e; c=Cl(); r=finish(s,(pc,jig(fr([0,1,0],[-1,0,0]),rng),0,math.asin(op/L)),c,seed); return dict(r,mu=mu,m=m,gap=gap,bar=bar)
def bowl(seed,T,depth=.026):
    rng=np.random.default_rng(seed*59+7); m=rng.uniform(.2,.4); mu=rng.uniform(.25,.7); s=scene('bowlx',OBJ['bowl']['g'],m,mu,.031,T); p,R=s.opose(0)
    a=D(40); a0=2*math.pi*.5/16; rh=np.array([math.cos(a0),math.sin(a0),0]); up=np.array([0,0,1.]); wall=rh*math.sin(a)+up*math.cos(a); n=rh*math.cos(a)-up*math.sin(a)
    rim=p+rh*(.078*.72-0)+up*.001+wall*.0315; e=rng.normal(0,.002/1.41,3); pc=rim-wall*(depth-s.des['tipz'])+e; c=Cl(); r=finish(s,(pc,jig(fr(-wall,n),rng),0,math.asin(.011/L)),c,seed); return dict(r,mu=mu,m=m)
def bottle88(seed,F,m,mu=.45,push=True,shape='facets'):
    rng=np.random.default_rng(seed*61+3); g=[('cylinder',(.044,.105),(0,0,-.02),(0,0,0)),('cylinder',(.030,.012),(0,0,.097),(0,0,0)),('cylinder',(.014,.020),(0,0,.129),(0,0,0))]
    if shape=='facets': # the round body as a ring of 24 flat strips, since a smooth cylinder touches each pad in one jumping point
        g=[('cylinder',(.039,.105),(0,0,-.02),(0,0,0))]+[('box',(.006,.044*math.tan(math.pi/24),.105),(.038*math.cos(a),.038*math.sin(a),-.02),('z',math.degrees(a),0)) for a in np.array([k*math.pi/12 for k in(-2,-1,0,1,2,10,11,12,13,14)]+[-math.pi/2])]+g[1:]
    if shape[:3]=='box': g=[('box',(.03,float(shape[3:])/2e3,.1255),(0,0,0),(0,0,0))]
    s=scene('b88',g,m,mu,.1255,2.9); s.kp=3000.;s.kd=150.;s.Fm=90.;s.kr=40.;s.Tm=15.; s.m.dof_damping[s.hv:s.hv+3]=150; s.m.dof_damping[s.hv+3:s.hv+6]=2.
    p,R=s.opose(0); g0=D(64); e=rng.normal(0,.002/1.41,3); Rg=jig(fr([0,1,0],[1,0,0]),rng); c=Cl(F=F*rng.uniform(.9,1.1))
    if push: # the hand stays put while the fingers close, so the palm keeps touching
        z0=PIV+s.des['palm']+.009+.044; k=s.zc(g0); s.zc=lambda g,k=k:k; pc=p+[0,0,-.02]+e*[1,0,1]+Rg[:,2]*(k-z0+.0005)
    else: pc=p+[0,0,-.02]+e
    return dict(finish(s,(pc,Rg,0,g0),c,seed),m=m,mu=mu,Fset=F)
if __name__=='__main__':
    what,tag,n=sys.argv[1:4]; n=int(n); fo=open(f'out/{tag}.jsonl','a')
    J=dict(handle=[('dry 14N',lambda i:handle(i,0)),('wet 14N',lambda i:handle(i,1))],handle8=[('dry 0.75',lambda i:handle(i,0,.75)),('wet 0.75',lambda i:handle(i,1,.75))],
      bowl=[('rim T0.75',lambda i:bowl(i,.75)),('rim T1.4',lambda i:bowl(i,1.4))],
      bottle=[(f'{F} N {m} kg',lambda i,F=F,m=m:bottle88(i,F,m)) for F in(8,14,25) for m in(.5,1.,1.55)])[what]
    for nm,fn in J:
        t=time.time(); r=[]
        for i in range(n):
            r.append(fn(i)); fo.write(json.dumps(dict(r[-1],what=what,case=nm,i=i),ensure_ascii=False,default=float)+'\n')
            if what=='bottle' and i==9 and sum(not x['ok'] for x in r)>6: break
        fo.flush(); w={}
        for x in r: 
            if x['why']: w[x['why']]=w.get(x['why'],0)+1
        tl=sorted(x['tilt'] for x in r if x['ok']) or [0]; print('K5' if K5ON else 'K4',what,nm,'%d/%d'%(sum(x['ok'] for x in r),len(r)),w,'side %.1f N tilt median %.0f p90 %.0f worst %.0f'%(np.median([x['F'] for x in r]),tl[len(tl)//2],tl[int(.9*(len(tl)-1))],tl[-1]),'over 25 deg: %d'%sum(x>25 for x in tl),'%.0fs'%(time.time()-t),flush=True)
