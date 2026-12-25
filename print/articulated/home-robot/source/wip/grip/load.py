import sys,json,time
import grip; from grip import *
Z=np.array([0,0,1.]); 
def FR(ap,y): ap=np.array(ap,float); y=np.array(y,float); return np.c_[np.cross(y,ap),y,ap]
DN=FR([0,0,-1],[0,1,0]); SIDE=FR([0,1,0],[1,0,0]); UND=FR([0,1,0],[0,0,-1])
def solid(sz,p=(0,0,0)): return ('box',sz,p,(0,0,0))
mugw=ring(.040,.095,.004)+[('box',(.006,.003,.028),(0,.066,0),(0,0,0)),('box',(.006,.013,.003),(0,.052,.027),(0,0,0)),('box',(.006,.013,.003),(0,.052,-.027),(0,0,0))]
bot=[('cylinder',(.044,.105),(0,0,-.02),(0,0,0)),('cylinder',(.030,.012),(0,0,.097),(0,0,0)),('cylinder',(.014,.016),(0,0,.125),(0,0,0)),('cylinder',(.0165,.002),(0,0,.131),(0,0,0)),('cylinder',(.015,.008),(0,0,.143),(0,0,0))]
shoeC=[('box',(.135,.046,.014),(0,0,-.036),(0,0,0)),('ellipsoid',(.075,.043,.036),(.055,0,-.01),(0,0,0)),('box',(.004,.034,.042),(-.126,0,.018),(0,0,0)),('box',(.040,.004,.042),(-.090,.034,.018),(0,0,0)),('box',(.040,.004,.042),(-.090,-.034,.018),(0,0,0)),('box',(.0055,.034,.004),(-.126,0,.056),(0,0,0))]
rim=lambda bead:[('box',(.075,.0016,.060),(0,0,-.060),(0,0,0))]+([('box',(.075,.0042,.004),(0,0,-.004),(0,0,0))] if bead else [])
# name: geoms, hand frame, grasp centre in the object frame, width, heavy core geom index or None, upright limit
G={
 'block/pinch':([solid((.025,.036,.05))],DN,(0,0,.01),.072,None),
 'block/under':([solid((.05,.025,.036))],UND,(0,0,0),.072,None),
 'mug/pinch':(mugw+[('cylinder',(.034,.036),(0,0,-.005),(0,0,0))],SIDE,(0,0,0),.080,-1),
 'mug/under':(mugw+[('cylinder',(.034,.036),(0,0,-.005),(0,0,0))],UND,(0,0,0),.095,-1),
 'mug/handle':(mugw+[('cylinder',(.034,.036),(0,0,-.005),(0,0,0))],FR([1,0,0],[0,-1,0]),(0,.066,0),.006,-1),
 'bottle/pinch':(bot,SIDE,(0,0,0),.088,0),
 'bottle/ring':(bot,DN,(0,0,.129+.012),.028,0),
 'book/pinch':([solid((.105,.015,.075))],DN,(0,0,.055),.030,None),
 'book/under':([solid((.105,.075,.015))],UND,(0,-.035,0),.030,None),
 'shoe/pinch':(shoeC,DN,(.03,0,-.021),.090,None),
 'shoe/collar':(shoeC,FR([0,0,-1],[1,0,0]),(-.126,0,.045),.008,None),
 'shoe/under':(shoeC,UND,(.03,-.006,-.012),.076,None),
 'half_basket/pinch':(rim(0),DN,(0,0,-.013),.0032,None),
 'half_basket/bead':(rim(1),DN,(0,0,-.008+.012),.0032,None),
 'half_basket/slot':([('box',(.075,.0016,.010),(0,0,-.010),(0,0,0)),('box',(.012,.0016,.0125),(.063,0,-.0325),(0,0,0)),('box',(.012,.0016,.0125),(-.063,0,-.0325),(0,0,0)),('box',(.075,.0016,.035),(0,0,-.080),(0,0,0))],UND,(0,0,-.010),.020,None),
 'half_box/under':([solid((.10,.10,.035))],UND,(0,-.055,0),.070,None),
}
SH={}
def one(name,F,mu,M,seed):
    geo,Rg,c,W,core=G[name]; rng=np.random.default_rng(seed*41+9); OBJ['_l']=dict(g=geo,m=(M,M)); CL['_l']=(np.zeros((30,3)),np.zeros((30,3)))
    gmax=dict(grip.K4); s=Scene([('_l',M,mu,(0,0,1.),None)],des=gmax,table=False); m,d=s.m,s.d; b=s.ob[0]
    two=name.startswith('half')
    if core is not None: # nearly all the weight in the core
        ng=m.body_geomnum[b]; gi=m.body_geomadr[b]+(core%ng); Mw=.12; k=d.mass if 0 else None
        I=np.array(m.body_inertia[b]); cg=np.array(geo[core%ng][2]); m.body_ipos[b]=cg; m.body_iquat[b]=[1,0,0,0]; sz=geo[core%ng][1]; r,h=sz[0],sz[1]; m.body_inertia[b]=[M*(3*r*r+4*h*h)/12]*2+[M*r*r/2]; mj.mj_setConst(m,d)
        d.qpos[s.oq[0]:s.oq[0]+7]=[0,0,1.,1,0,0,0]
    ov=s.ov[0]; m.dof_damping[ov:ov+3]=60.; m.dof_damping[ov+3:ov+6]=.4 # stands on a table while the hand closes
    mj.mj_forward(m,d); com0=d.xipos[b].copy()
    s.kp=3000.;s.kd=150.;s.Fm=90.;s.kr=40.;s.Tm=15.;s.nn=2; m.dof_damping[s.hv:s.hv+3]=150; m.dof_damping[s.hv+3:s.hv+6]=2.
    a=rng.normal(0,D(1.2)); A=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); R=(A@Rg) if abs(Rg[2,2])>.9 else Rg@np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    if name not in SH: # back the hand off until its links and palm clear the thing, open and closed
        d2=mj.MjData(m); d2.qpos[:]=d.qpos; go=math.asin(min((W+.014)/(2*L),math.sin(D(70)))); gc=math.asin((W+.001)/(2*L)); sh=0.
        while sh<.045:
            bad=False
            for g_ in(go,gc):
                s.set_hand(d2,np.array([0,0,1.])+np.array(c)-Rg[:,2]*sh,Rg,g_); mj.mj_kinematics(m,d2); mj.mj_collision(m,d2)
                for j in range(d2.ncon):
                    for h_,o_ in(d2.contact.geom[j],d2.contact.geom[j][::-1]):
                        if s.ghand[h_] and s.gobj[o_]==0 and d2.contact.dist[j]<-.0008 and (g_==go or not m.body(m.geom_bodyid[h_]).name.startswith('p')): bad=True
            if not bad: break
            sh+=.002
        SH[name]=sh
    along=R[:,0]*rng.normal(0,.003)*(0 if 'ring' in name else 1); pc=np.array([0,0,1.])+np.array(c)-R[:,2]*SH[name]+R[:,1]*rng.normal(0,.0015)+along+R[:,2]*rng.normal(0,.001)
    g=math.asin(min((W+.014)/(2*L),math.sin(D(70)))); s.gc=g; s.place(pc,R,g); f=F*rng.uniform(.9,1.1)
    def ctl(ss):
        cc=math.cos(d.qpos[s.jq['ga']]); T=f*2*L*cc
        if two: # the other hand keeps it level
            Q=d.xmat[s.hb].reshape(3,3)@R.T; yw=math.atan2(Q[1,0],Q[0,0]); d.qpos[s.oq[0]+3:s.oq[0]+7]=[math.cos(yw/2),0,0,math.sin(yw/2)]; d.qvel[ov+3:ov+6]=0
        m.actuator_forcerange[0]=[-T,T]; ss.gc=max(0,ss.gc-1.5*.008) if ss.gc>0 else 0
    s.ctrl=ctl; up=M*9.81
    for k in range(75): d.xfrc_applied[b,2]=up; s.step(8 if 1 else 0)
    f0=s.touchforce()
    for k in range(40): d.xfrc_applied[b,2]=up*(1-k/40); s.step(8)
    d.xfrc_applied[b]=0; m.dof_damping[ov:ov+6]=0; r0=None
    def rel(): Rh=d.xmat[s.hb].reshape(3,3); return Rh.T@(d.xipos[b]-d.xpos[s.hb]),Rh.T@d.xmat[b].reshape(3,3)
    def lost():
        F_=s.touchforce(); return F_[1]+F_[-1]<.05 or np.linalg.norm(rel()[0]-r0[0])>(.12 if 'shoe' in name else .05)
    r0=(R.T@(com0-(pc-R[:,2]*s.zc(d.qpos[s.jq['ga']]))),R.T@np.eye(3))
    def ret(why):
        x=rel(); return dict(ok=not why,why=why,F=.5*(f0[1]+f0[-1]),dp=float(np.linalg.norm(x[0]-r0[0])),da=math.degrees(math.acos(max(-1,min(1,(np.trace(r0[1].T@x[1])-1)/2)))))
    s.step(60)
    if lost(): return ret('一放手就掉')
    p=s.target[0].copy(); s.move(p+[0,0,.15],R,1.)
    if lost(): return ret('提起')
    p=s.target[0].copy(); cc=p-[0,.6,0]
    for k in range(1,121):
        u=k/120; u=u*u*(3-2*u); an=D(60)*u; Q=np.array([[math.cos(an),-math.sin(an),0],[math.sin(an),math.cos(an),0],[0,0,1.]]); q=cc+Q@(p-cc); s.vt=(q-s.target[0])/.016; s.hold((q,Q@R)); s.step(16 if 0 else 8)
    s.vt=np.zeros(3)
    if lost(): return ret('转腰')
    p=s.target[0].copy(); R1=s.target[1].copy()
    for k in range(100): s.hold((p+[0,0,.01*(1-math.cos(2*math.pi*(k%25)/25))*(k<75)],R1)); s.step(8 if 0 else 6)
    if lost(): return ret('过门槛')
    for k in range(65): u=min(1,k/20) if k<60 else 1-(k-59)/5; s.vt=np.array([0,.3*u,0]); s.hold((s.target[0]+s.vt*.012,R1)); s.step(6)
    s.vt=np.zeros(3); s.step(60)
    if lost(): return ret('急停')
    a=seed*2.4; s.pulse=25*np.array([math.cos(a),math.sin(a),.3]); s.step(50); s.pulse=np.zeros(3); s.step(100)
    if lost(): return ret('被撞')
    return ret('')
LVK=[.15,.25,.35,.5,.65,.8,1.0,1.25,1.5,1.75,2.0,2.5,3.0]
def ok95(name,F,mu,M,out):
    bad=0; n=0
    for i in range(40):
        r=one(name,F,mu,M,i); n+=1; out.append(r); bad+=not r['ok']
        if bad>2: break
    return bad<=2,bad,n
if __name__=='__main__':
    tag,names,Fs,mus=sys.argv[1:5]; fo=open(f'out/{tag}.jsonl','a')
    for name in names.split(','):
        for F in map(float,Fs.split(',')):
            for mu in map(float,mus.split(',')):
                t=time.time(); g=2*mu*F/9.81*.75 if 'pinch' in name or 'collar' in name else 2*F/9.81*.6; k=min(range(len(LVK)),key=lambda j:abs(LVK[j]-g)); lo,hi=-1,len(LVK); why={}; best=None
                def run(k,n0,n1,allow):
                    o=[];bad=0
                    for i in range(n0,n1):
                        x=one(name,F,mu,LVK[k],i); o.append(x); bad+=not x['ok']
                        if bad>allow: break
                    return bad<=allow,o
                while hi-lo>1: # quick bracket with 8 tries, none may fail
                    good,o=run(k,100,106,0)
                    if good: lo=k; k=min(k+2,hi-1)
                    else: hi=k; why=o[-1]['why']; k=max(k-1,lo+1)
                    if lo==len(LVK)-1: break
                while lo>=0: # confirm with 40, two may fail
                    good,o=run(lo,0,40,2)
                    if good: best=o; break
                    why=[x['why'] for x in o if x['why']][-1]; lo-=1
                r=dict(name=name,F=F,mu=mu,kg=LVK[lo] if lo>=0 else 0,okn=sum(x['ok'] for x in best) if best else 0,n=len(best) if best else 0,meas=float(np.median([x['F'] for x in best])) if best else 0,da=float(np.median([x['da'] for x in best])) if best else 0,why=why); fo.write(json.dumps(r,ensure_ascii=False)+'\n'); fo.flush(); print(tag,name,'F %g mu %g'%(F,mu),'-> %.2f kg'%r['kg'],'%d/%d'%(r['okn'],r['n']),'side %.1f N turn %.0f deg'%(r['meas'],r['da']),'next level fails',why,'%.0fs'%(time.time()-t),flush=True)
