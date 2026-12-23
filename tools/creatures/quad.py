"""四足动物模板和动作"""
from rig import *
from plants import blob
DK,WH='#2a2430','#fbf8f2'
LEGS=(('B','L'),('F','L'),('B','R'),('F','R'))
def eye(c,b,p,r,out,col=DK,lid=None):
    """椭圆眼睛 + 高光；p 中心，out 朝外的方向"""
    out=V(*out)/np.linalg.norm(out); yaw=math.degrees(math.atan2(out[0],out[2])); pit=-math.degrees(math.asin(out[1])); T=lambda m:m.rot('x',pit).rot('y',yaw).at(*p); c.bind(T(sph(1,col,14,9,(r*.82,r*1.12,r*.42))),b,hull=False); c.bind(T(sph(1,WH,8,6,(r*.30,r*.34,r*.14)).at(r*.26*(1 if out[0]<0 else -1)*-1,r*.46,r*.34)),b,hull=False)
def quad(c,leg=.20,bl=.30,br=.105,bw=1.,hr=.115,neck=(.10,.07),lr=.034,col='#d9a05a',belly=None,sock=None,hoof=None,snout=(.055,.055,.05),sncol=None,nose=DK,ears='point',earc=None,inner='#f0b0a8',tail='up',tailc=None,eyer=.021,eyex=.44,eyey=.10,pat=None,rump=1.,chest=1.,headsq=(1.04,.96,1.),neckr=.62,legpat=None):
    B=c.bone; y0=leg+br*.55; zb,zf=-bl/2,bl/2; belly=belly or col; sock=sock or col; earc=earc or col; tailc=tailc or col; sncol=sncol or belly; pat=pat or (lambda p,n,q:q); P2=lambda m:paint(m,pat); legpat=legpat or (lambda p,n,q:q)
    B('Root',None,0,0,0);B('Hips','Root',0,y0,zb*.8);B('Chest','Hips',0,y0,zf*.45);nk=V(0,y0+br*.45,zf+br*.12);B('Neck','Chest',*nk);hd=V(0,y0+neck[0]+br*.3,zf+neck[1]+br*.2);B('Head','Neck',*hd); hc=hd+V(0,hr*.45,hr*.35); c.hc=hc
    # 身体
    zz=[zb-br*1.02,zb-br*.72,zb-br*.1,zb*.4,zf*.4,zf+br*.1,zf+br*.62,zf+br*.86]; rr=[.10*rump,.68*rump,1.02*rump,1.0,1.0*chest,1.0*chest,.66*chest,.12]
    m=tube([(0,y0,z) for z in zz],[max(.004,br*q) for q in rr],col,18,24).sc(bw,1,1); paint(m,lambda p,n,q:belly if n[1]<-.42 else q); c.bind(P2(m),'Hips','Chest',r=bl*.28,hull='body')
    m=tube([nk+V(0,-br*.45,-br*.55),(nk+hd)/2,hc+V(0,-hr*.1,-hr*.25)],[br*neckr*1.35,br*neckr,min(br*neckr,hr*.72)],col,14,12); paint(m,lambda p,n,q:belly if n[1]<-.1 and n[2]>.45 else q); c.bind(P2(m),'Chest','Neck','Head',r=max(.02,np.linalg.norm(hd-nk)*.40),hull='neck')
    # 头
    m=sph(1,col,22,15,(hr*headsq[0],hr*headsq[1],hr*headsq[2])).at(*hc); c.bind(P2(m),'Head'); sw,sh,sl=snout
    if sl>0:
        s0=hc+V(0,-hr*.30,hr*.70); m=tube([s0+V(0,0,-sl*.3),s0+V(0,-sl*.04,sl*.35),s0+V(0,-sl*.10,sl*.85),s0+V(0,-sl*.12,sl*1.05)],[sw*1.08,sw,sw*.80,sw*.30],sncol,16,12).warp(lambda v:np.c_[v[:,0],s0[1]+(v[:,1]-s0[1])*sh/sw,v[:,2]]); c.bind(m,'Head'); c.tip=s0+V(0,-sl*.1,sl*1.05)
        if nose: c.bind(sph(1,nose,12,8,(sw*.42,sh*.32,sw*.26)).at(0,s0[1]+sh*.42,s0[2]+sl*.98),'Head',hull=False)
        c.bind(tube([(-sw*.42,s0[1]-sh*.38,s0[2]+sl*.72),(0,s0[1]-sh*.52,s0[2]+sl*.90),(sw*.42,s0[1]-sh*.38,s0[2]+sl*.72)],sw*.055,DK,5,8),'Head',hull=False)
    else: c.tip=hc+V(0,-hr*.3,hr)
    for s,t in((1,'L'),(-1,'R')):
        ex,ey=eyex*s,eyey; ez=math.sqrt(max(.05,1-ex*ex-ey*ey)); p=hc+V(ex*hr*headsq[0],ey*hr*headsq[1],ez*hr*headsq[2])*.985; B('Eye_'+t,'Head',*p); eye(c,'Eye_'+t,p,eyer,(ex,ey*.6,ez))
    # 耳朵
    for s,t in((1,'L'),(-1,'R')):
        kind=ears[0] if isinstance(ears,tuple) else ears; es=ears[1] if isinstance(ears,tuple) else 1.; e0=hc+V(s*hr*.60,hr*.68,-hr*.10); B('Ear_'+t,'Head',*e0); E=lambda m:c.bind(m,'Ear_'+t,hull=False); q=hr*es
        if kind=='point': [E(m.rot('x',-6).rot('z',-s*16).at(*(e0+V(0,-q*.10,dz)))) for m,dz in((ext([(-q*.36,0),(q*.36,0),(q*.08,q*.72),(-q*.08,q*.72)],q*.20,earc,q*.05),0),(ext([(-q*.22,q*.06),(q*.22,q*.06),(q*.04,q*.52),(-q*.04,q*.52)],q*.10,inner,0),q*.075))]
        if kind=='round': E(sph(1,earc,14,9,(q*.34,q*.34,q*.16)).at(*(e0+V(s*q*.05,q*.10,0)))); E(sph(1,inner,12,8,(q*.21,q*.21,q*.10)).at(*(e0+V(s*q*.05,q*.09,q*.09))))
        if kind=='flop': E(tube([e0+V(-s*q*.10,0,0),e0+V(s*q*.30,q*.02,q*.05),e0+V(s*q*.46,-q*.40,q*.10),e0+V(s*q*.42,-q*.80,q*.12)],[q*.12,q*.22,q*.27,q*.10],earc,10,14,flat=.42,normal=(1,0,0)))
        if kind=='long': [E(m.rot('x',-10).rot('z',-s*9).at(*(e0+V(-s*q*.12,0,dz)))) for m,dz in((sph(1,earc,14,11,(q*.20,q*.72,q*.10)).at(0,q*.62,0),0),(sph(1,inner,12,9,(q*.11,q*.54,q*.05)).at(0,q*.62,0),q*.07))]
        if kind=='side': [E(leaf(q*L,q*w,cc,-.12,.35,5,.35).rot('y',s*90).rot('z',s*-6).at(*(e0+V(s*q*.05,-q*.10,dz)))) for L,w,cc,dz in((.72,.40,earc,0),(.55,.24,inner,q*.03))]
        if kind=='big': E(sph(1,earc,18,11,(q*.72,q*.80,q*.10)).at(q*.62*s,-q*.05,0).rot('y',-s*22).at(*(e0+V(0,-q*.35,-q*.05)))); E(sph(1,inner,16,9,(q*.52,q*.58,q*.05)).at(q*.60*s,-q*.05,q*.075).rot('y',-s*22).at(*(e0+V(0,-q*.35,-q*.05))))
    # 腿
    c.legs={}; hx=br*bw*.62
    for a,t in LEGS:
        s=1 if t=='L' else -1; z=(zf*.86 if a=='F' else zb*.98); x=s*hx; top=y0-br*.12; an=lr*1.05; pz=(1 if a=='F' else -1); D=top-an; kn=V(x*1.02,an+D*.50,z+pz*D*.10); u,l,f=(f'{q}_{a}{t}' for q in('Upper','Lower','Foot')); B(u,'Chest' if a=='F' else 'Hips',x,top,z);B(l,u,*kn);B(f,l,x,an,z); c.legs[a+t]=dict(u=u,l=l,f=f,x=x,z=z,an=an,pole=(0,0,pz),D=D)
        th=1.45 if a=='B' else 1.22; m=tube([(x*.96,top+br*.18,z),(x,top-D*.10,z),kn,(x,an*1.6,z),(x,an*.55,z+lr*.05)],[lr*th,lr*th*1.02,lr*1.0,lr*.94,lr*.98],col,12,16); paint(m,lambda p,n,q:sock if p[1]<an+D*.34 else q); c.bind(paint(m,legpat),u,l,f,r=D*.15,hull=u)
        if hoof: c.bind(lathe([(lr*1.16,0),(lr*1.02,lr*.95),(lr*.6,lr*1.0)],hoof,12).at(x,0,z+lr*.10),f,hull=u)
        else: c.bind(sph(1,sock,14,9,(lr*1.16,lr*.86,lr*1.42)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-lr*.62),v[:,2]]).at(x,lr*.62,z+lr*.42),f,hull=u)
    # 尾巴
    t0=V(0,y0+br*.42*rump,zb-br*.80); kind=tail[0] if isinstance(tail,tuple) else tail; ts=tail[1] if isinstance(tail,tuple) else 1.; q=bl*ts
    TP=dict(up=[(0,.10,-.10),(0,.30,-.14),(0,.48,-.06)],curl=[(0,.16,-.10),(0,.32,-.04),(0,.34,.10)],long=[(0,.02,-.22),(0,.06,-.46),(0,.20,-.66)],down=[(0,-.10,-.14),(0,-.30,-.18),(0,-.50,-.14)],bushy=[(0,.06,-.20),(0,.20,-.40),(0,.40,-.50)],stub=[(0,.03,-.06),(0,.06,-.11),(0,.08,-.14)],pom=[(0,.03,-.05),(0,.05,-.08),(0,.06,-.10)],pig=[(0,.05,-.06),(0,.10,-.09),(0,.12,-.12)],horse=[(0,-.02,-.12),(0,-.26,-.20),(0,-.52,-.18)])[kind]; Q=[t0]+[t0+V(*p)*q for p in TP]; [B(f'Tail{i+1}','Hips' if i==0 else f'Tail{i}',*Q[i]) for i in range(3)]; tb=('Tail1','Tail2','Tail3'); r0=dict(up=.030,curl=.034,long=.024,down=.026,bushy=.05,stub=.022,pom=.02,pig=.012,horse=.03)[kind]*(bl/.30)
    if kind=='bushy': c.bind(P2(tube([t0+V(0,-.0,.02)]+Q[1:]+[Q[3]+V(0,q*.10,.0)],[r0*.55,r0*1.05,r0*1.35,r0*.95,r0*.10],tailc,14,18)),*tb,hull='tail'); c.tailtip=Q[3]
    elif kind=='pom': c.bind(blob(r0*2.0,tailc,2,(1,1,1),.12,4,2).at(*Q[2]),'Tail1',hull='tail')
    elif kind=='pig': c.bind(tube([t0]+[t0+V(math.sin(a)*q*.06,q*(.05+.02*math.cos(a)),-q*(.02+.045*a/2)) for a in np.linspace(.3,7.5,14)],r0*.7,tailc,7,36),'Tail1',hull='tail')
    elif kind=='horse': c.bind(tube([t0+V(0,-.0,.02)]+Q[1:],[r0*.7,r0*1.25,r0*1.45,r0*.2],tailc,12,16),*tb,hull='tail')
    else: c.bind(P2(tube([t0+V(0,0,.015)]+Q[1:],[r0*1.25,r0*1.05,r0*.95,r0*(.55 if kind!='stub' else .4)],tailc,10,16)),*tb,hull='tail')
    c.tail=Q; c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Hips'],D=c.legs['FL']['D'],br=br,y0=y0); c.k=dict(bl=bl,br=br,leg=leg,hr=hr); return c
def feet(c,p,off=None,ground=0,lift=None):
    """四只脚踩回原位；off: {腿:(dx,dy,dz[,脚俯仰])}"""
    for n,L in c.legs.items(): o=(off or {}).get(n,(0,0,0)); p.ik(L['u'],L['l'],L['f'],(L['x']+o[0],L['an']+o[1],L['z']+o[2]),L['pole'],R('x',o[3]) if len(o)>3 else None)
    return p
def gait(ph,S,duty,lift):
    ph%=1
    if ph<duty: return (0,0,S/2-S*ph/duty,0)
    u=(ph-duty)/(1-duty); return (0,lift*math.sin(PI*u)**1.0,-S/2+S*float(sm(u)),28*math.sin(PI*u)*(1-u)*1.6-12*u*math.sin(PI*u))
def blink(p,t,at): 
    k=max(.08,min(1,min(abs(t-a) for a in at)/.022)); [p.scl(e,1,k,1) for e in('Eye_L','Eye_R')]
def headreach(c,want):
    """低头吃东西要弯多少：返回 (身体,脖子,头) 角度"""
    for a in np.linspace(10,105,40):
        p=Pose(c).rot('Chest',x=min(18,a*.22)).rot('Neck',x=a*.72).rot('Head',x=a*.28); W=p.world('Head'); y=(W[0]@(c.tip-c.bones['Head'][1])+W[1])[1]
        if y<want: break
    return a
def quad_clips(c,walk_T=1.0,run_T=.48,run_kind='gallop',tailwag=16,call=True):
    D=c.info['D'];br=c.info['br']; Hc=c.info['y0']
    def tl(p,t,a,sp=1,x=0): [p.rot(b,x=x*(i+1)*.5,y=a*math.sin(TAU*(t*sp)-i*.7)) for i,b in enumerate(('Tail1','Tail2','Tail3'))]
    def ear(p,l=0,r=0): p.rot('Ear_L',x=l,z=-l*.3); p.rot('Ear_R',x=r,z=r*.3)
    def idle(t): p=Pose(c); b=math.sin(TAU*2*t); p.mov('Hips',y=-.03*D+.010*D*b).rot('Chest',x=-.8*b).rot('Neck',x=1.2*b+2*wv(t),y=keys(t,[(.0,0),(.15,0),(.25,18),(.45,18),(.55,-14),(.75,-14),(.88,0),(1,0)])).rot('Head',z=keys(t,[(0,0),(.25,0),(.32,7),(.45,7),(.55,0),(1,0)])); tl(p,t,tailwag,3); ear(p,keys(t,[(0,0),(.6,0),(.63,-16),(.66,4),(.69,-10),(.74,0),(1,0)]),keys(t,[(0,0),(.35,0),(.38,-14),(.43,0),(1,0)])); blink(p,t,(.12,.50,.80)); return feet(c,p)
    c.clip('idle',4.0,idle)
    S,du=.62*D,.64
    def walk(t):
        p=Pose(c); p.mov('Hips',x=.02*D*wv(t,.0),y=-.075*D+.018*D*math.cos(TAU*2*t)).rot('Hips',z=1.8*wv(t,.0),y=2.2*wv(t,.25)).rot('Chest',y=-3.6*wv(t,.25),z=-1.5*wv(t)).rot('Neck',x=2.4*math.cos(TAU*2*t+.6),y=1.4*wv(t,.25)).rot('Head',x=-1.6*math.cos(TAU*2*t+.6)); tl(p,t,tailwag*.6,1); ear(p,-3*math.cos(TAU*2*t),-3*math.cos(TAU*2*t)); blink(p,t,(.4,))
        return feet(c,p,{n:gait(t+q,S,du,.20*D) for n,q in(('BL',0),('FL',.75),('BR',.5),('FR',.25))})
    c.clip('walk',walk_T,walk,note=f'步速约 {S/du/walk_T:.2f} m/s')
    S2,d2=.98*D,.36
    def run(t):
        p=Pose(c); a=wv(t,.02); p.mov('Hips',y=-.06*D+.10*D*math.cos(TAU*(t*2-.36))*.5+.05*D*a).rot('Hips',x=7*wv(t,.30)).rot('Chest',x=-11*wv(t,.30)).rot('Neck',x=6*wv(t,.42)).rot('Head',x=-4*wv(t,.42)); tl(p,t,5,1,-14); ear(p,-22+6*a,-22-6*a); blink(p,t,(9,))
        ph=dict(BL=0,BR=.09,FL=.50,FR=.59) if run_kind=='gallop' else dict(BL=0,FR=.02,BR=.5,FL=.52); return feet(c,p,{n:gait(t+q,S2,d2,.34*D) for n,q in ph.items()})
    c.clip('run',run_T,run,note=f'速度约 {S2/d2/run_T:.2f} m/s')
    A=headreach(c,.10*D+c.k['hr']*.34)
    def eat(t): u=keys(t,[(0,0),(.16,1),(.86,1),(1,0)]); ch=u*(1 if .2<t<.84 else 0)*math.sin(TAU*9*t); p=Pose(c); p.mov('Hips',y=-.05*D-.05*D*u).rot('Hips',x=3*u).rot('Chest',x=min(18,A*.22)*u-3*u).rot('Neck',x=A*.72*u+1.6*ch).rot('Head',x=A*.28*u-3.2*ch); tl(p,t,tailwag*.8,3); ear(p,8*u,8*u); blink(p,t,(.5,)); return feet(c,p)
    c.clip('eat',3.0,eat)
    def attack(t): b=keys(t,[(0,0),(.28,1),(.42,-1),(.60,-.7),(1,0)]); p=Pose(c); p.mov('Hips',y=-.05*D-.10*D*max(0,b),z=-.20*D*b).rot('Hips',x=-4*b).rot('Chest',x=-7*b).rot('Neck',x=-16*b if b>0 else -22*b).rot('Head',x=6*b if b>0 else 10*b); tl(p,t,6,2,8); ear(p,-26*min(1,abs(b)*1.3),-26*min(1,abs(b)*1.3)); up=keys(t,[(0,0),(.26,0),(.40,1),(.50,0),(1,0)]); blink(p,t,(9,)); return feet(c,p,{'FL':(0,.25*D*up,.30*D*keys(t,[(0,0),(.26,0),(.46,1),(.70,1),(.9,0),(1,0)]))})
    c.clip('attack',.9,attack,False)
    def jump(t):
        cr=keys(t,[(0,0),(.20,1),(.32,0),(.70,0),(.80,.85),(1,0)]); u=np.clip((t-.30)/(.74-.30),0,1); h=1.15*D*4*u*(1-u); tk=math.sin(PI*u); p=Pose(c); pitch=keys(t,[(0,0),(.30,-12),(.52,0),(.74,10),(.84,0),(1,0)]); p.mov('Root',y=h).mov('Hips',y=-.04*D-.30*D*cr).rot('Hips',x=pitch).rot('Neck',x=-pitch*.8).rot('Head',x=-6*tk); tl(p,t,4,1,-18*tk); ear(p,14*cr-24*tk,14*cr-24*tk); blink(p,t,(9,))
        for n,L in c.legs.items(): f=n[0]=='F'; p.ik(L['u'],L['l'],L['f'],(L['x'],L['an']+h+tk*.34*D,L['z']+tk*D*(.18 if f else -.22)),L['pole'],R('x',(-14 if f else 26)*tk))
        return p
    c.clip('jump',1.0,jump,False)
    def sleep(t):
        b=math.sin(TAU*t); y=br*.93; p=Pose(c); p.mov('Hips',y=y-Hc+.03*br*b).rot('Chest',x=1.0*b+2).rot('Neck',x=min(62,A*.62)).rot('Head',x=-min(30,A*.18),y=10,z=6); [p.rot(q,y=26,x=-6) for q in('Tail1','Tail2','Tail3')]; ear(p,10,10); [p.scl(e,1,.10,1) for e in('Eye_L','Eye_R')]
        for n,L in c.legs.items(): f=n[0]=='F'; s=1 if L['x']>0 else -1; p.ik(L['u'],L['l'],L['f'],(L['x']+s*br*(.30 if f else .55),L['an']*.92,L['z']+(D*.62 if f else D*.50)),(s*.9,.55,-.5 if f else .2),None)
        return p
    c.clip('sleep',3.0,sleep)
    def death(t):
        k=keys(t,[(0,0),(.12,.0),(.52,1),(.60,.95),(.68,1),(1,1)]); p=Pose(c); p.rot('Root',z=-88*k).mov('Hips',y=-.05*D*(1-k)).rot('Neck',x=14*k,z=0).rot('Head',x=8*k,y=-6*k); [p.rot(q,y=-10*k,x=6*k) for q in('Tail1','Tail2','Tail3')]; ear(p,12*k,12*k); [p.scl(e,1,max(.08,1-keys(t,[(0,0),(.35,0),(.6,1),(1,1)])),1) for e in('Eye_L','Eye_R')]
        for n,L in c.legs.items(): f=n[0]=='F'; w=keys(t,[(0,0),(.15,0),(.6,1),(1,1)]); q=R('z',-88*k)@V(L['x']*.8,L['an']+.05*D*w,L['z']+D*(.30 if f else -.24)*w); p.ik(L['u'],L['l'],L['f'],q,R('z',-88*k)@V(*L['pole']),R('z',-88*k)@R('x',20*w))
        return p
    c.clip('death',1.4,death,False); c.fix=('death','sleep')
    return c
