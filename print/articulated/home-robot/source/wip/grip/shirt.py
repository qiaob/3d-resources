import sys,json,time
import k4x; from k4x import *
# a shirt as one sheet with the weight of two layers, 0.66 x 0.60 m, let down by one random point into a heap
import os
def shirt(seed,m=None,T=float(os.environ.get('TQ','.75')),dbg=0):
    rng=np.random.default_rng(seed*73+1); m=m or rng.uniform(.12,.25); mu=rng.uniform(.4,.9); nx,ny=15,13; sp=.045
    H0=grip.HEAD; grip.HEAD=H0.replace('memory="40M"','memory="400M"').replace('impratio="10"','impratio="3"').replace('noslip_iterations="4"','noslip_iterations="0" solver="CG" iterations="40" tolerance="1e-5"')
    env=f'''<flexcomp name="cl" type="grid" dim="2" count="{nx} {ny} 1" spacing="{sp} {sp} {sp}" radius=".002" mass="{m}" pos="0 0 .75" euler="{rng.uniform(-30,30):.1f} {rng.uniform(-30,30):.1f} {rng.uniform(0,360):.1f}"><edge equality="true" damping=".002" solref=".012 1"/><contact selfcollide="sap" condim="3" friction="{mu} .005 .0001" solref=".012 1" contype="1" conaffinity="3"/></flexcomp>'''
    s=Scene([],env,des_of(T)); grip.HEAD=H0; M,d=s.m,s.d; nv=nx*ny; V=lambda:d.flexvert_xpos.reshape(-1,3)[:nv]
    vb=M.flex_vertbodyid[:nv]; M.dof_damping[M.body_dofadr[vb[0]]:M.body_dofadr[vb[-1]]+3]=2e-4
    s.place(np.array([0,-.9,.9]),np.diag([1,-1,-1.]),.6); mj.mj_forward(M,d); pin=int(rng.integers(nv)); top=np.array([0,0,1.]); 
    ap=M.body_dofadr[vb[pin]]; M.dof_damping[ap:ap+3]=4.
    def pull(): e=top-V()[pin]; n_=np.linalg.norm(e); d.xfrc_applied[vb[pin],:3]=e/max(n_,1e-6)*min(4*.8,25*n_)
    t0=time.time(); goal=.95
    for k in range(260):
        goal_=.95 if k<120 else max(.0,.95-(k-120)/140*.95); top=np.array([0,0,goal_+.0]); 
        for _ in range(2): pull(); s.step(4)
    d.xfrc_applied[vb[pin]]=0; M.dof_damping[ap:ap+3]=2e-4; s.step(250); P=V().copy(); 
    # camera: grip across the highest ridge near the middle, 2 mm off
    c=P[:,:2].mean(0); near_=np.linalg.norm(P[:,:2]-c,axis=1)<.12; i=np.argmax(np.where(near_,P[:,2],-1)); q=P[i]+np.r_[rng.normal(0,.002,2),0]; hz=float(P[:,2].max()); span=np.ptp(P[:,:2],axis=0)
    loc=P[np.linalg.norm(P[:,:2]-q[:2],axis=1)<.06]; w,U=np.linalg.eigh(np.cov(loc[:,:2].T)) if len(loc)>3 else (0,np.eye(2)); y=np.r_[U[:,0],0]
    why=''; falls=0
    for t in range(1,4):
        a=np.array([0,0,-1.]); yy=y if t==1 else np.array([-y[1],y[0],0]); Rg=np.c_[np.cross(yy,a),yy,a]; g=D(35); s.gc=g; zt=(.012,.006,.004)[t-1]; pc=np.array([q[0],q[1],zt+s.des['tipz']])
        s.place(pc+[0,0,.15],Rg,g); s.step(10); s.move(pc,Rg,.8,12)
        while s.gc>0: s.gc=max(0,s.gc-.0144); s.step(6)
        if dbg:
            Rh=d.xmat[s.hb].reshape(3,3); rel=(V()-pc)@Rh; m_=(abs(rel[:,0])<.05)&(abs(rel[:,1])<.09)&(abs(rel[:,2])<.09); print('   hand err',((d.xpos[s.hb]-(pc-Rg[:,2]*s.zc(d.qpos[s.jq['ga']])))*1e3).round(1),'near verts',(rel[m_]*1e3).round().tolist()[:14])
        s.step(120); f=s.gap(); s.move(pc+[0,0,.10],Rg,.8); s.move(pc+[0,0,.60],Rg,1.6); s.step(150)
        P=V(); hand=d.xpos[s.hb]; got=P[:,2].max()>.45; 
        if dbg: print('  try',t,'heap',round(hz*1e3),'span',(span*1e3).round(),'gap %.1f'%(f*1e3),'top %.2f low %.2f'%(P[:,2].max(),P[:,2].min()),'%.0fs'%(time.time()-t0),flush=True)
        why='没夹住布'
        if got: # swing 60 degrees and take a 25 N bump; if the shirt falls the camera sees it and the hand picks it up again
            p=s.target[0].copy(); R1=s.target[1].copy(); cc=p-[0,.6,0]
            for k in range(1,121):
                u=k/120;u=u*u*(3-2*u); an=D(60)*u; Z=np.array([[math.cos(an),-math.sin(an),0],[math.sin(an),math.cos(an),0],[0,0,1.]]); s.hold((cc+Z@(p-cc),Z@R1)); s.step(6)
            s.pulse=25*np.array([1,0,.3]); s.step(50); s.pulse=np.zeros(3); s.step(200); got=V()[:,2].max()>.45; why='' if got else '拿起后掉'; falls+=not got
            if got: break
            s.gc=D(35); s.step(200)
        P=V().copy(); c=P[:,:2].mean(0); near_=np.linalg.norm(P[:,:2]-c,axis=1)<.12; i=np.argmax(np.where(near_,P[:,2],-1)); q=P[i]+np.r_[rng.normal(0,.002,2),0]
        loc=P[np.linalg.norm(P[:,:2]-q[:2],axis=1)<.06]; y=np.r_[np.linalg.eigh(np.cov(loc[:,:2].T))[1][:,0],0] if len(loc)>3 else y
    first=got and t==1
    return dict(ok=bool(got),why=why,first=bool(first),falls=falls,tries=t,F=0,m=m,mu=mu,tilt=0,heap=hz,touch=float(((V()[:,2]<.02).sum())/nv) if got else 1)
if __name__=='__main__':
    tag,a,b=sys.argv[1:4]; fo=open(f'out/{tag}.jsonl','a'); r=[]; dbg=len(sys.argv)>4
    for i in range(int(a),int(b)):
        t=time.time(); r.append(shirt(i,dbg=dbg)); fo.write(json.dumps(dict(r[-1],i=i),ensure_ascii=False,default=float)+'\n'); fo.flush()
        if dbg: print(r[-1],'%.0fs'%(time.time()-t),flush=True)
    print(('K5' if k4x.K5ON else 'K4')+' shirt heap %d/%d'%(sum(x['ok'] for x in r),len(r)),'first try',sum(x['first'] for x in r),'falls',sum(x['falls'] for x in r),[x['why'] for x in r if x['why']],flush=True)
