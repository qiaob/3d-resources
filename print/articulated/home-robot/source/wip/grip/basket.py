import sys,json,time
import grip; from grip import *
KB=['mug','toy','paper','apple','paste','towel','sock','remote','phone','brushcup']
BX,BY,BZ=.137,.146,.140
VAR={'base':{}, 'k5p':dict(des=grip.K5,bx=.1246,by=.170,bz=.078,place=1,ramp=1), 'k4':dict(des=grip.K4,bx=.1246,by=.170,bz=.078), 'k4p':dict(des=grip.K4,bx=.1246,by=.170,bz=.078,place=1), 'k4g':dict(des=grip.K4,bx=.1246,by=.170,bz=.078,place=2), 'k4deep':dict(des=grip.K4,bx=.1246,by=.170,bz=.140), 'k3':dict(des=grip.K3), 'k3liner':dict(des=grip.K3,liner=.008), 'k3slope':dict(des=grip.K3,slope=15), 'k3big':dict(des=grip.K3,by=.190), 'k3shallow':dict(des=grip.K3,bz=.070), 'k1':dict(des=grip.K1), 'liner':dict(liner=.008), 'slope':dict(slope=15), 'shallow':dict(bz=.070), 'divider':dict(div=1), 'slim':dict(des=dict(back=.0015)), 'big':dict(by=.190), 'bigslim':dict(by=.190,des=dict(back=.0015)),'bigliner':dict(by=.190,liner=.008)}
grip.ORI['bin']=[frame(np.array([0,0,-1.]),2*math.pi*r/24) for r in range(24)]+[frame(np.array([math.cos(a)*math.cos(D(el)),math.sin(a)*math.cos(D(el)),-math.sin(D(el))]),2*math.pi*r/8) for el,k in((74,8),(58,4)) for a in np.arange(k)*2*math.pi/k for r in range(8)]
def basket_xml(v):
    bx,by,bz=v.get('bx',BX),v.get('by',BY),v.get('bz',BZ); t=.0008; soft=' solref=".03 1" solimp=".3 .9 .010"' if v.get('liner') else ''
    g=lambda s,p,e='':f'<geom class="env" type="box" size="{f(*s)}" pos="{f(*p)}" {e}{soft}/>'
    x='<body name="bk" mocap="true" pos="0 0 0">'+g((bx/2,by/2,t),(0,0,t))
    for s in(-1,1): x+=g((.004,by/2+.008,bz/2),(s*(bx/2+.004),0,bz/2))+g((bx/2,.004,bz/2),(0,s*(by/2+.004),bz/2))
    if v.get('slope'): a=D(v['slope']); x+=g((bx/2,by/2/math.cos(a),.001),(0,0,by/2*math.tan(a)),f'euler="{v["slope"]} 0 0"')
    if v.get('ramp'): # 45 degree ramps at both end walls, 14 mm
        for sg in(-1,1): x+=g((bx/2,.0099,.002),(0,sg*(by/2-.0063),.0077),f'euler="{sg*45} 0 0"')
    if v.get('div'): x+=g((bx/2,.001,bz/2),(0,0,bz/2))
    return x+'</body>'
def cover(s,i):
    '''share of the item's top view hidden by other things'''
    P,_=s.ocloud(i); P=P[P[:,2]>np.median(P[:,2])]; Q=[s.ocloud(j)[0] for j in range(len(s.kinds)) if j!=i and j not in s.gone]
    if not Q: return 0.
    Q=np.vstack(Q); h=0
    for p in P[::max(1,len(P)//80)]:
        d=np.abs(Q[:,:2]-p[:2]).max(1); h+=bool(((d<.006)&(Q[:,2]>p[2]+.004)).any())
    return h/len(P[::max(1,len(P)//80)])
def pick(s,i,rng,v,mode,tries=2):
    '''look, plan, close, check, lift. Returns ok,time,why,blockers'''
    T=0.; why=''; bl={}
    for t in range(tries):
        s.move(np.array([0,-.5,.6]),np.diag([1,-1,-1.]),.02); s.step(60); T+=4
        b=believe(s,i,rng,*ERR['close']); G,w=plan(s,i,b,rng,mode,margin=.006,walltol=v.get('liner'),ncheck=300)
        if not G: return False,T,w,dict(getattr(s,'blockers',{}))
        pc,Rg,Wd,g=G[0]; gap=grasp(s,G[0],touch=9,retreat=.17 if mode=='bin' else .1); T+=4.5; F=s.touchforce(); tgt=s.target[0].copy(); z0=s.ocloud(i)[0][:,2].mean(); got=F[1]>.05 and F[-1]>.05
        s.move(tgt+[0,0,.02],Rg,.4); s.step(40); T+=1.5
        if held(s,i) and s.ocloud(i)[0][:,2].mean()>z0+.006:
            s.move(tgt+[0,0,.26],Rg,1.2); s.step(60)
            if held(s,i): s.last=i; return True,T,'',{}
            why='提出来的路上被刮掉或滑掉'
        else: why='夹到了，一提就滑' if got else '没夹到'
        s.gc=g; s.step(150)
    return False,T,why,{}
def away(s,i):
    k=len(s.gone); q=s.oq[i]; s.gc=D(60); s.d.qpos[q:q+3]=[1.2+.25*(k%3),-.8+.3*k,.12]; s.d.qvel[:]=0; s.gone.add(i)
    if OBJ[s.kinds[i]].get('chain'): s.d.qpos[q+3:q+7]=[1,0,0,0]; s.d.qpos[q+7:q+7+4*(OBJ[s.kinds[i]]['chain']-1)]=np.tile([1,0,0,0],OBJ[s.kinds[i]]['chain']-1)
    s.place(np.array([0,-.5,.6]),np.diag([1,-1,-1.]),D(50)); s.step(120)
def fill(seed,n,v):
    rng=np.random.default_rng(seed*101+n); ks=[]
    while len(ks)<n:
        k=str(rng.choice(KB)); 
        if ks.count(k)<2 and not(k in('mug','brushcup') and sum(x in('mug','brushcup') for x in ks)>=2): ks.append(k)
    ob=[]
    for j,k in enumerate(ks):
        o=OBJ[k]; q=rng.normal(size=4); q/=np.linalg.norm(q); M=np.zeros(9); mj.mju_quat2Mat(M,q)
        ob.append((k,rng.uniform(*o['m']),rng.uniform(*o.get('fr',(.3,.9))),(3+.3*j,1.5,.1),M.reshape(3,3)))
    s=Scene(ob,basket_xml(v),v.get('des')); s.step(5); bx,by,bz=v.get('bx',BX),v.get('by',BY),v.get('bz',BZ)
    for j,k in enumerate(ks):
        q=s.oq[j]; P=s.ocloud(j)[0]; c=P.mean(0)-s.d.qpos[q:q+3]; 
        if k in('phone','remote','paste'): # put in on its end, as a hand would
            a=rng.uniform(0,6.283); y=np.array([math.cos(a),math.sin(a),0]); x=np.array([.25*math.cos(a+1.6),.25*math.sin(a+1.6),1.]); x/=np.linalg.norm(x); y-=x*(y@x); y/=np.linalg.norm(y); s.d.qpos[q+3:q+7]=quat_from_mat(np.c_[x,y,np.cross(x,y)]); c=0*c
        if v.get('place'): # the robot puts it where it lies lowest, along or across the basket, and lets go 10 mm above
            s.d.qpos[q+3:q+7]; best=None; O=[s.ocloud(i)[0] for i in range(j)]; O=np.vstack(O) if O else np.zeros((1,3)); O0=OBJ[k]; R0=restpose(k,0.)[0]
            for yaw in(0,math.pi/2,math.pi/4,-math.pi/4):
                Rz=np.array([[math.cos(yaw),-math.sin(yaw),0],[math.sin(yaw),math.cos(yaw),0],[0,0,1.]])@R0
                if O0.get('chain'): Pl=s.ocloud(j)[0]; Pl=(Pl-Pl.mean(0))
                else: Pl=CL[k][0]@Rz.T
                lo,hi=Pl.min(0),Pl.max(0)
                for xx in np.linspace(-1,1,5):
                    for yy in np.linspace(-1,1,7):
                        cl_=.004 if v['place']==1 else .018
                        rx,ry=bx/2-(hi[0]-lo[0])/2-cl_,by/2-(hi[1]-lo[1])/2-cl_
                        if cl_>.01 and (rx<0 or ry<0): rx,ry=max(rx,min(0,rx+.014)),max(ry,min(0,ry+.014))
                        if rx<0 or ry<0: pen=.05*(rx<0)+.05*(ry<0)
                        else: pen=0
                        cx,cy=xx*max(rx,0)-(hi[0]+lo[0])/2,yy*max(ry,0)-(hi[1]+lo[1])/2
                        ins=(O[:,0]>cx+lo[0]-.004)&(O[:,0]<cx+hi[0]+.004)&(O[:,1]>cy+lo[1]-.004)&(O[:,1]<cy+hi[1]+.004)
                        h=max(O[ins,2].max() if ins.any() else .002,bz if pen else 0); sc=h+pen
                        if best is None or sc<best[0]-1e-6: best=(sc,h-lo[2]+.010,cx,cy,Rz)
            _,zz,cx,cy,Rz=best; n_=.004
            if not O0.get('chain'): s.d.qpos[q+3:q+7]=quat_from_mat(Rz)
            s.d.qpos[q:q+3]=[cx+rng.normal(0,n_),cy+rng.normal(0,n_),zz]
            s.d.qvel[s.ov[j]:s.ov[j]+6]=0; mj.mj_forward(s.m,s.d); s.step(350); continue
        yo=rng.choice([-1,1])*by/4 if v.get('div') else rng.uniform(-.25,.25)*by
        s.d.qpos[q:q+3]=np.array([rng.uniform(-.2,.2)*bx,yo,bz+.09])-c; s.d.qvel[s.ov[j]:s.ov[j]+6]=0; s.step(350)
    for k in range(3): 
        for i in range(n): s.d.qvel[s.ov[i]:s.ov[i]+2]+=rng.normal(0,.12,2)
        s.step(120)
    s.step(300); out=[j for j in range(n) if (abs(s.ocloud(j)[0].mean(0)[:2])>[bx/2+.01,by/2+.01]).any()]
    return s,rng,ks,out
def where(s,i,v):
    P=s.ocloud(i)[0]; bx,by=v.get('bx',BX)/2,v.get('by',BY)/2; c=cover(s,i); nx=bx-abs(P[:,0]).max()<.008; ny=by-abs(P[:,1]).max()<.008
    h=np.ptp(P[:,2]); return dict(cover=c,wall=bool(nx or ny),corner=bool(nx and ny),flat=bool(h<.035 and P[:,2].min()<.012),low=bool(P[:,2].min()<.012))
def run(seed,n,var,strat):
    v=VAR[var]; s,rng,ks,out=fill(seed,n,v); i=int(rng.integers(n)); w=where(s,i,v); r=dict(seed=seed,n=n,var=var,strat=strat,kind=ks[i],last=i==n-1,overflow=len(out),**w); T=0.; mode='bin'
    if strat=='last': i=n-1; w=where(s,i,v); r.update(kind=ks[i],**w)
    if i in out: return dict(r,ok=False,why='装不下，掉出筐外',T=0,moved=0)
    if strat=='edge': # rear edge on the floor, both hands turn it over: first about the bottom edge, then about the rim, then lift it off
        s.place(np.array([0,-.6,.8]),np.diag([1,-1,-1.]),.3); by,bz=v.get('by',BY),v.get('bz',BZ); T0=2.4; N=int(T0/.01); A=D(165)
        def put(an,lift=0.):
            c,s_=math.cos(an),math.sin(an); e=np.array([-by/2,0.]) # rear bottom edge in the basket
            if an<=math.pi/2: piv=np.array([-by/2,0.]); w=piv
            else: piv=np.array([-by/2,bz]); w=np.array([-by/2-bz,0.])
            # turning so that the open side goes towards the rear (-y)
            r=np.array([c*piv[0]-s_*piv[1],s_*piv[0]+c*piv[1]]); o=w-r; s.d.mocap_pos[0]=[0,o[0],o[1]+lift+.001]; s.d.mocap_quat[0]=[math.cos(an/2),math.sin(an/2),0,0]
        for k in range(1,N+1): u=k/N; u=u*u*(3-2*u); put(A*u); s.step(5)
        s.step(150)
        for k in range(150): put(A,.25*k/150); s.step(5)
        for k in range(40): put(A,.25+.004*(-1)**(k//5)); s.step(5)
        r['stuck']=int(sum(s.ocloud(j)[0][:,2].mean()>.15 for j in range(n))); s.d.mocap_pos[0]=[0,0,3]; s.step(600); T+=3*3+5; mode='table'
        c0=np.array([0,-by/2-bz-.05]); r['spread']=max(float(np.linalg.norm(s.ocloud(j)[0].mean(0)[:2]-c0)) for j in range(n)); r['away']=int(sum(np.linalg.norm(s.ocloud(j)[0].mean(0)[:2]-c0)>.35 for j in range(n))); r['cover2']=cover(s,i)
    if strat=='tip':
        s.place(np.array([0,-.6,.8]),np.diag([1,-1,-1.]),.3)
        for k in range(260):
            u=min(1,k/200); u=u*u*(3-2*u); a=D(150)*u; z=.20*min(1,k/60); s.d.mocap_pos[0]=[0,-.05*u,z+.05*math.sin(a)]; s.d.mocap_quat[0]=[math.cos(a/2),math.sin(a/2),0,0]; s.step(5)
        for k in range(60): s.d.mocap_pos[0][2]+=.004*(-1)**(k//5); s.step(5)
        s.d.mocap_pos[0]=[0,0,3]; s.step(700); T+=3*3+4; mode='table'; r['spread']=max(float(np.linalg.norm(s.ocloud(j)[0].mean(0)[:2])) for j in range(n)); r['away']=int(sum(np.linalg.norm(s.ocloud(j)[0].mean(0)[:2])>.35 for j in range(n))); r['cover2']=cover(s,i)
    moved=0; why=''
    if strat in('direct','last'):
        if cover(s,i)>.8: return dict(r,ok=False,why='被压住，看不到',T=4,moved=0)
        ok,t,why,_=pick(s,i,rng,v,mode,3); return dict(r,ok=ok,T=T+t,why=why,moved=0)
    if strat=='all':
        got=0; left=set(range(n))-set(out)
        for rd in range(2*n):
            if not left: break
            o=sorted(left,key=lambda j:cover(s,j)); done=False
            for j in o[:3]:
                ok,t,why,_=pick(s,j,rng,v,mode,2); T+=t
                if ok: away(s,j); T+=3; left.discard(j); done=True; got+=1; break
            if not done: break
        return dict(r,ok=not left,T=T,why='' if not left else why,moved=got,left=len(left))
    for rd in range(n+1):
        c=cover(s,i)
        if c<=.8:
            ok,t,why,bl=pick(s,i,rng,v,mode,2); T+=t
            if ok: return dict(r,ok=True,T=T,why='',moved=moved)
        else: bl={}; T+=4; why='被压住，看不到'
        others=[j for j in range(n) if j!=i and j not in s.gone and j not in out]
        if not others: break
        c0=s.ocloud(i)[0].mean(0)
        o=sorted(others,key=lambda j:cover(s,j)-.004*bl.get(j,0)-(.3 if s.ocloud(j)[0][:,2].mean()>c0[2] else 0)); done=False
        for j in o[:3]:
            ok,t,w2,_=pick(s,j,rng,v,mode,2); T+=t
            if ok: away(s,j); T+=3; moved+=1; done=True; break
        if not done: why='上面的东西也拿不走：'+(w2 or ''); break
    return dict(r,ok=False,T=T,why=why,moved=moved)
if __name__=='__main__':
    tag,a,b,n,var,strat=sys.argv[1:7]; fo=open(f'out/{tag}.jsonl','a'); t=time.time(); C=[]
    for sd in range(int(a),int(b)):
        r=run(sd,int(n) if n!='mix' else 3+sd%3,var,strat); r['tag']=tag; r['T_Nm']=grip.DES['T']; C.append(r); fo.write(json.dumps(r,ensure_ascii=False,default=float)+'\n'); fo.flush()
    w={}
    for r in C: 
        if r['why']: w[r['why']]=w.get(r['why'],0)+1
    print(tag,var,strat,n,'ok %d/%d'%(sum(r['ok'] for r in C),len(C)),'T %.0f'%np.mean([r['T'] for r in C]),'moved %.1f'%np.mean([r['moved'] for r in C]),w,'%.0fs'%(time.time()-t),flush=True)
