"""鸟类模板和动作"""
from quad import *
def bird(c,leg=.10,r=.10,L=1.25,tilt=22,neck=(.06,.05),hr=.065,col='#f4c84a',belly=None,wing=None,beak=(.035,.018),bc='#ee8a35',lc='#ee8a35',nr=.55,span=.9,tail=(.10,.05,18),tailc=None,eyer=.014,eyex=.62,toes=True,lr=.0085,legx=.42,wingw=.55,tuft=None):
    B=c.bone; belly=belly or col; wing=wing or tone(col,-.10); tailc=tailc or wing; y0=leg+r*.80; B('Root',None,0,0,0);B('Hips','Root',0,y0,0); up=V(0,math.sin(math.radians(tilt)),math.cos(math.radians(tilt))); nk=V(0,y0,0)+up*r*L*.72+V(0,r*.22,0); hd=nk+V(0,neck[0],neck[1]); B('Neck','Hips',*nk);B('Head','Neck',*hd); hc=hd+V(0,hr*.45,hr*.10); c.hc=hc
    m=sph(1,col,24,16,(r,r*.96,r*L)).rot('x',-tilt).at(0,y0,0); paint(m,lambda p,n,q:belly if n@V(0,-.55,.62)>.42 else q); c.bind(m,'Hips',hull='body')
    uz=up[1]**2; m=tube([nk-up*r*.55-V(0,r*.10,0),nk,(nk+hd)/2+V(0,0,0),hc],[r*(.62-.30*uz),min(r*.70*nr/.55,r*(.95-.32*uz)),min(hr*.80*nr/.55 if neck[0]>.12 else hr*.9,hr*(1.2-.32*uz)),hr*.72],col,14,14); paint(m,lambda p,n,q:belly if n[2]>.62 and p[1]<hd[1] else q); c.bind(m,'Hips','Neck','Head',r=max(.015,np.linalg.norm(hd-nk)*.42),hull='neck'); c.bind(sph(hr,col,20,13).at(*hc),'Head')
    if beak: bl,bw=beak; b0=hc+V(0,-hr*.10,hr*.86); c.bind(lathe([(bw,0),(bw*.72,bl*.55),(0,bl)],bc,10).sc(1,1,.72).rot('x',94).at(*b0),'Head',hull=False); c.tip=b0+V(0,0,bl)
    for s,t in((1,'L'),(-1,'R')):
        ex,ey=eyex*s,.18; ez=math.sqrt(1-ex*ex-ey*ey); p=hc+V(ex,ey,ez)*hr*.97; B('Eye_'+t,'Head',*p); (eye(c,'Eye_'+t,p,eyer,(ex,ey*.5,ez)) if eyer else None)
        # 收拢的翅膀贴在身体两侧，展开时绕肩转到水平
        sh=V(s*r*.86,y0+r*.42,up[2]*r*.42); B('Wing_'+t,'Hips',*sh); tp=sh+V(s*r*.16,-r*.36,-r*span); B('WingTip_'+t,'Wing_'+t,*(sh*.5+tp*.5)); WL=np.linalg.norm(tp-sh)*1.28
        m=sph(1,wing,14,12,(r*.13,r*wingw,WL*.56)).warp(lambda v:np.c_[v[:,0],v[:,1]*(1-.30*np.clip(-v[:,2]/(WL*.5),-1,1))-.10*r*(v[:,2]/(WL*.5))**2,v[:,2]]).at(0,0,-WL*.42).rot('x',-14).rot('y',-s*8).at(*sh); c.bind(m,'Wing_'+t,'WingTip_'+t,r=WL*.16,hull=False)
        [c.bind(sph(1,tone(wing,-.12),10,7,(r*.05,r*.12,r*.34)).at(s*r*.10,-r*.12-r*.17*i,-WL*(.62+.06*i)).rot('x',-14).rot('y',-s*8).at(*sh),'WingTip_'+t,hull=False) for i in range(2)]
    c.legs={}
    for s,t in((1,'L'),(-1,'R')):
        x=s*r*legx; top=y0-r*.55; anh=lr*1.6; D=top-anh; kn=V(x,anh+D*.52,-D*.16); z=r*.10; B(f'Upper_{t}','Hips',x,top,z*.4);B(f'Lower_{t}',f'Upper_{t}',*kn);B(f'Foot_{t}',f'Lower_{t}',x,anh,z); c.legs[t]=dict(u=f'Upper_{t}',l=f'Lower_{t}',f=f'Foot_{t}',x=x,z=z,an=anh,pole=(0,0,-1),D=D)
        c.bind(tube([(x,top+r*.15,z*.4),(x,top-D*.10,z*.3),kn,(x,anh+D*.12,z*.8),(x,anh*.7,z)],[lr*2.6,lr*1.6,lr*1.05,lr,lr],lc,8,14),f'Upper_{t}',f'Lower_{t}',f'Foot_{t}',r=D*.10,hull=f'leg{t}')
        if toes: [c.bind(tube([(x,lr*.9,z),(x+math.sin(a)*fl,lr*.75,z+math.cos(a)*fl)],[lr*1.05,lr*.7],lc,7),f'Foot_{t}',hull=False) for a,fl in((0,r*.42),(.62,r*.36),(-.62,r*.36),(PI,r*.18))]
        else: c.bind(ext([(0,-r*.10),(r*.20,r*.42),(0,r*.36),(-r*.20,r*.42)],lr*1.3,lc,.001).rot('x',90).at(x,lr*.75,z),f'Foot_{t}',hull=False)
    tl,tw,ta=tail; t0=V(0,y0,0)-up*r*L*.80; B('Tail','Hips',*t0); [c.bind(sph(1,(tailc,tone(tailc,-.12))[abs(i)%2],10,8,(tw*.36,r*.07,tl*.62)).at(0,0,-tl*.5).rot('y',i*13).rot('x',ta).at(*t0),'Tail',hull=False) for i in(-1,0,1)]
    c.info.update(scale=['Eye_L','Eye_R','Wing_L','Wing_R'],move=['Root','Hips'],D=c.legs['L']['D'],y0=y0,r=r); c.k=dict(tilt=tilt,up=up); return c
def bird_clips(c,walk_T=.7,fly=True,flap=60,waddle=0,peck=True,wing_rest=0):
    D,r,y0=c.info['D'],c.info['r'],c.info['y0']
    def ft(p,off=None):
        for n,L in c.legs.items(): o=(off or {}).get(n,(0,0,0)); p.ik(L['u'],L['l'],L['f'],(L['x']+o[0],L['an']+o[1],L['z']+o[2]),L['pole'],R('x',o[3]) if len(o)>3 else None)
        return p
    def wing(p,a,b=0,sweep=0):
        """a: 从收拢(0)抬到水平(90)以上；b: 翼尖附加"""
        for s,t in((1,'L'),(-1,'R')): p.r['Wing_'+t]=R('z',s*a*.98)@R('y',-s*sweep); p.r['WingTip_'+t]=R('z',s*b)@R('y',-s*sweep*.25); p._w=None
    def spread(p,up,tip=0): # 展开：先向外摆 80°，再上下拍
        for s,t in((1,'L'),(-1,'R')): p.r['Wing_'+t]=R('z',s*up)@R('y',s*10)@np.array([[0,0,-s],[-s,0,0],[0,1,0]],float); p.r['WingTip_'+t]=R('y',s*tip); p.scl('Wing_'+t,1.2,1.35,1.55)
    def idle(t): p=Pose(c); b=math.sin(TAU*2*t); p.mov('Hips',y=-.05*D+.012*D*b).rot('Neck',x=2*b,y=keys(t,[(0,0),(.12,0),(.18,26),(.40,26),(.46,-22),(.70,-22),(.78,0),(1,0)])).rot('Head',z=keys(t,[(0,0),(.22,0),(.27,14),(.36,14),(.41,0),(1,0)])); wing(p,2+2*b+keys(t,[(0,0),(.82,0),(.86,26),(.90,6),(.94,22),(1,0)])); p.rot('Tail',x=3*b,y=8*math.sin(TAU*6*t)*(1 if .8<t<.97 else 0)); blink(p,t,(.10,.55,.75)); return ft(p)
    c.clip('idle',4.0,idle)
    S,du=1.05*D,.60
    def walk(t,S=S,du=du,run=0): p=Pose(c); hb=(2*t)%1; h=(-.5+hb/.62 if hb<.62 else .5-(hb-.62)/.38); p.mov('Hips',x=waddle*.10*r*wv(t),y=-.10*D+.05*D*math.cos(TAU*2*t)*(1+run),z=0).rot('Hips',z=waddle*wv(t)-1.5*wv(t),y=4*wv(t,.25),x=run*10).rot('Neck',x=-10*h*(1-run*.5)-run*8).rot('Head',x=10*h*(1-run*.5)); wing(p,3+run*(34+20*math.sin(TAU*4*t)),run*12); p.rot('Tail',y=6*wv(t)); blink(p,t,(.5,)); return ft(p,{'L':gait(t,S,du,.26*D),'R':gait(t+.5,S,du,.26*D)})
    c.clip('walk',walk_T,walk,note=f'步速约 {S/du/walk_T:.2f} m/s')
    T2=walk_T*.52; S2=1.5*D; c.clip('run',T2,lambda t:walk(t,S2,.42,1),note=f'速度约 {S2/.42/T2:.2f} m/s')
    if peck:
        for a in np.linspace(10,95,50):
            q=Pose(c).rot('Hips',x=a*.38).rot('Neck',x=a*.62).rot('Head',x=a*.35); w=q.world('Head'); 
            if (w[0]@(c.tip-c.bones['Head'][1])+w[1])[1]<.008+.02*r: break
        def eat(t): u=keys(t,[(0,0),(.10,1),(.16,.72),(.22,1),(.28,.72),(.34,1),(.44,0),(.60,0),(.68,1),(.74,.7),(.80,1),(.92,0),(1,0)]); p=Pose(c); p.mov('Hips',y=-.05*D-.06*D*u).rot('Hips',x=a*.38*u).rot('Neck',x=a*.62*u).rot('Head',x=a*.35*u); wing(p,2); p.rot('Tail',x=10*u); blink(p,t,(.52,)); return ft(p)
        c.clip('eat',2.4,eat)
    def attack(t): b=keys(t,[(0,0),(.25,1),(.42,-1),(.6,-.6),(1,0)]); p=Pose(c); p.mov('Hips',y=-.10*D,z=-.25*D*b).rot('Hips',x=-10*b).rot('Neck',x=-26*b).rot('Head',x=18*b); f=keys(t,[(0,0),(.2,1),(.75,1),(1,0)]); [None for _ in(0,)]; wing(p,f*(46+26*math.sin(TAU*5*t)),f*10); blink(p,t,(9,)); return ft(p)
    c.clip('attack',.8,attack,False)
    if fly:
        def fl(t,g=0):
            a=math.sin(TAU*t); p=Pose(c); p.mov('Root',y=2.2*D+4*r).mov('Hips',y=-.22*r*a*(1-g)).rot('Hips',x=c.k['tilt']*.85).rot('Neck',x=-c.k['tilt']*.45).rot('Head',x=-c.k['tilt']*.40); spread(p,(6 if g else 10)+(3 if g else flap)*a,(4 if g else -28*math.cos(TAU*t))); p.rot('Tail',x=-6-4*a); blink(p,t,(9,)); Y=2.2*D+4*r
            for n,L in c.legs.items(): p.rot(L['u'],x=58).rot(L['l'],x=-30).rot(L['f'],x=48)
            return p
        c.clip('fly',.45 if r<.12 else .8,fl); c.clip('glide',2.0,lambda t:fl(t,1))
    def death(t):
        k=keys(t,[(0,0),(.12,0),(.5,1),(.58,.94),(.66,1),(1,1)]); p=Pose(c); p.rot('Root',z=-86*k).rot('Neck',x=20*k).rot('Head',x=10*k); wing(p,14*k); [p.scl(e,1,max(.08,1-keys(t,[(0,0),(.3,0),(.55,1),(1,1)])),1) for e in('Eye_L','Eye_R')]
        for n,L in c.legs.items(): p.ik(L['u'],L['l'],L['f'],R('z',-86*k)@V(L['x'],L['an']+.15*D*k,L['z']-.5*D*k),R('z',-86*k)@V(0,0,-1),R('z',-86*k)@R('x',30*k))
        return p
    c.clip('death',1.2,death,False); c.fix=('death',); return c
def bd(*a,**k): return creature(*a,**(dict(themes=('动物','鸟'))|k))
@bd('chick','小鸡','Chick','毛茸茸的小黄鸡',themes=('动物','农场'))
def _(c): bird(c,.026,.040,1.05,14,(.022,.012),.034,col='#ffd84a',beak=(.014,.009),span=.7,tail=(.020,.018,40),eyer=.0075,lr=.0032,wingw=.45); [c.bind(tube([(x,c.hc[1]+.030,c.hc[2]),(x*2.2,c.hc[1]+.044,c.hc[2]-.004)],[.003,.001],'#f2b93a',5),'Head',hull=False) for x in(-.004,0,.004)]; bird_clips(c,.45,fly=False)
@bd('chicken-rooster','大公鸡','Rooster','红冠长尾大公鸡',themes=('动物','农场'))
def _(c):
    bird(c,.13,.115,1.18,20,(.13,.045),.052,col='#c8642a',belly='#8a3a20',wing='#a04a24',beak=(.034,.015),bc='#f2b93a',lc='#f2b93a',nr=.72,span=1.0,tail=(.10,.05,30),tailc='#2f5a4a',eyer=.011,lr=.0085); hc=c.hc; [c.bind(sph(1,'#d8342e',10,7,(.007,.020-.002*abs(i-1.5),.014)).at(0,hc[1]+.050+.006*(1-abs(i-1.5)/1.5),hc[2]+.030-.020*i),'Head',hull=False) for i in range(4)]; [c.bind(sph(1,'#d8342e',9,7,(.008,.020,.010)).at(s*.012,hc[1]-.052,hc[2]+.042),'Head',hull=False) for s in(-1,1)]; T=c.bones['Tail'][1]; [c.bind(tube([T,T+V(s*.012,.10+.02*i,-.06-.01*i),T+V(s*.02,.13-.01*i,-.15-.02*i),T+V(s*.024,.02-.03*i,-.22-.015*i)],[.012,.017,.014,.003],('#2f5a4a','#1f3f4a','#3f7a5a')[i%3],8,16,flat=.45,normal=(1,0,0)),'Tail',hull=False) for i in range(4) for s in(-1,1)]; nk=c.bones['Neck'][1]; [c.bind(leaf(.075,.030,('#f2a03a','#e0802e')[i%2],.2,.2,4).rot('x',62).rot('y',i*36).at(0,nk[1]+.030,nk[2]-.004),'Neck',hull=False) for i in range(10)]; bird_clips(c,.75,fly=False)
@bd('chicken-hen','母鸡','Hen','圆滚滚的白母鸡',themes=('动物','农场'))
def _(c): bird(c,.085,.115,1.12,16,(.085,.045),.050,col='#fbf6ea',wing='#efe4cc',beak=(.030,.014),bc='#f2b93a',lc='#f2b93a',nr=.75,span=.95,tail=(.085,.07,42),eyer=.0105); hc=c.hc; [c.bind(sph(1,'#d8342e',9,6,(.006,.012,.011)).at(0,hc[1]+.048,hc[2]+.024-.017*i),'Head',hull=False) for i in range(3)]; c.bind(sph(1,'#d8342e',9,6,(.008,.014,.008)).at(0,hc[1]-.044,hc[2]+.044),'Head',hull=False); bird_clips(c,.7,fly=False)
@bd('duck','鸭子','Duck','黄嘴白鸭',themes=('动物','农场'))
def _(c): bird(c,.050,.095,1.42,10,(.105,.030),.050,col='#fbf8f0',wing='#efe9da',beak=None,nr=.62,span=1.15,tail=(.055,.05,46),eyer=.0105,toes=False,lr=.009,legx=.46); hc=c.hc; c.bind(sph(1,'#f2a02e',14,9,(.022,.010,.040)).at(0,hc[1]-.010,hc[2]+.066),'Head',hull=False); c.tip=hc+V(0,-.01,.10); bird_clips(c,.62,waddle=9)
@bd('penguin','企鹅','Penguin','摇摇摆摆的小企鹅',themes=('动物','雪地'))
def _(c):
    bird(c,.030,.120,1.18,74,(.050,.004),.092,col='#33405a',belly='#fbf8f2',wing='#2a354c',beak=(.036,.016),bc='#f2a02e',lc='#f2a02e',nr=.95,span=.95,tail=(.045,.04,-40),eyer=.0,toes=False,lr=.016,legx=.44,wingw=.30); hc=c.hc; [c.bind(sph(1,'#fbf8f2',14,9,(.042,.050,.022)).rot('y',s*24).at(s*.036,hc[1]-.004,hc[2]+.070),'Head',hull=False) for s in(-1,1)]; [c.bind(sph(1,'#f7b2b8',8,5,(.012,.008,.005)).rot('y',s*36).at(s*.060,hc[1]-.028,hc[2]+.076),'Head',hull=False) for s in(-1,1)]; [eye(c,'Eye_'+t,hc+V(s*.038,.012,.092),.012,(s*.35,0,.94)) for s,t in((1,'L'),(-1,'R'))]; bird_clips(c,.62,fly=False,waddle=8,peck=False)
@bd('owl','猫头鹰','Owl','大眼睛猫头鹰',themes=('动物','奇幻'))
def _(c):
    bird(c,.036,.095,1.12,70,(.040,.006),.088,col='#a5743f',belly='#ecd6a8',wing='#7f5730',beak=(.022,.011),bc='#f2b93a',lc='#e0a83a',nr=1.0,span=1.1,tail=(.07,.05,-52),eyer=.0,lr=.010,legx=.40,wingw=.42); hc=c.hc
    for s,t in((1,'L'),(-1,'R')): c.bind(sph(1,'#f0deb6',18,10,(.046,.048,.016)).rot('y',s*18).at(s*.040,hc[1]+.012,hc[2]+.074),'Head',hull=False); c.bind(sph(1,'#f7b52e',14,9,(.028,.028,.012)).rot('y',s*18).at(s*.040,hc[1]+.014,hc[2]+.084),'Eye_'+t,hull=False); c.bind(sph(1,DK,12,8,(.016,.017,.009)).rot('y',s*18).at(s*.041,hc[1]+.014,hc[2]+.0925),'Eye_'+t,hull=False); c.bind(sph(.005,WH,7,5).at(s*.041+.005,hc[1]+.021,hc[2]+.101),'Eye_'+t,hull=False); c.bind(ext([(-.022,0),(.022,0),(.004,.050)],.022,'#7f5730',.005).rot('z',-s*28).at(s*.052,hc[1]+.066,hc[2]+.0),'Head',hull=False)
    [c.bind(sph(1,'#c99a5a',7,5,(.012,.007,.004)).at(x,y,.0915-abs(x)*.35-max(0,.10-y)*.2),'Hips',hull=False) for y,X in((.135,(-.03,0,.03)),(.110,(-.045,-.015,.015,.045)),(.085,(-.03,0,.03))) for x in X]; bird_clips(c,.6,waddle=5,peck=False)
@bd('parrot-macaw','金刚鹦鹉','Macaw','彩色金刚鹦鹉',themes=('动物','海盗'))
def _(c): bird(c,.040,.062,1.35,58,(.050,.012),.046,col='#d8382f',wing='#2f6fc0',beak=None,lc='#5a5a62',nr=.85,span=1.35,tail=(.20,.030,-22),tailc='#2f6fc0',eyer=.0,lr=.007,legx=.42); hc=c.hc; [c.bind(sph(1,'#fbf8f2',10,7,(.010,.020,.022)).at(s*.040,hc[1]+.004,hc[2]+.012),'Head',hull=False) for s in(-1,1)]; [c.bind(sph(1,DK,9,6,(.005,.0075,.0075)).at(s*.050,hc[1]+.008,hc[2]+.014),'Eye_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]; c.bind(tube([hc+V(0,.010,.036),hc+V(0,.006,.062),hc+V(0,-.022,.066)],[.019,.014,.002],'#2f2c34',10,12),'Head',hull=False); c.tip=hc+V(0,-.022,.066); [c.bind(sph(1,'#f2c22e',10,7,(.012,.030,.034)).at(*(c.bones['Wing_'+t][1]+V(s*.004,.004,-.018))),'Wing_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]; bird_clips(c,.5,peck=False)
@bd('eagle','老鹰','Eagle','白头鹰',themes=('动物','户外'))
def _(c): bird(c,.075,.115,1.42,42,(.070,.040),.066,col='#5a3f2c',wing='#4a3224',beak=None,lc='#f2b93a',nr=.85,span=1.35,tail=(.15,.075,0),tailc='#fbf8f2',eyer=.0,lr=.012,wingw=.5); hc,nk=c.hc,c.bones['Neck'][1]; c.bind(sph(1,'#fbf8f2',18,12,(.0685,.069,.0685)).at(*hc),'Head',hull=False); c.bind(tube([nk+V(0,-.004,-.004),(nk+hc)/2,hc],[.092,.078,.060],'#fbf8f2',14,10),'Neck','Head',r=.03,hull=False); c.bind(tube([hc+V(0,-.002,.050),hc+V(0,-.004,.090),hc+V(0,-.034,.098)],[.020,.016,.002],'#f2b52e',10,12),'Head',hull=False); c.tip=hc+V(0,-.03,.098); [(eye(c,'Eye_'+t,hc+V(s*.046,.014,.048),.011,(s*.7,0,.7)),c.bind(tube([hc+V(s*.028,.022,.063),hc+V(s*.060,.034,.036)],[.006,.004],'#e6ddd0',6),'Head',hull=False)) for s,t in((1,'L'),(-1,'R'))]; bird_clips(c,.8,flap=46)
@bd('flamingo','火烈鸟','Flamingo','长腿粉色火烈鸟',themes=('动物','户外'))
def _(c): bird(c,.46,.125,1.35,8,(.40,.055),.052,col='#f598a8',wing='#ee7a90',beak=None,lc='#ee8090',nr=.36,span=1.15,tail=(.07,.04,30),eyer=.0095,lr=.010,legx=.34,toes=True); hc=c.hc; c.bind(tube([hc+V(0,-.004,.036),hc+V(0,-.010,.080),hc+V(0,-.044,.098)],[.021,.017,.006],'#fbeee6',10,14),'Head',hull=False); c.bind(tube([hc+V(0,-.026,.092),hc+V(0,-.052,.098)],[.014,.004],DK,9),'Head',hull=False); c.tip=hc+V(0,-.052,.098); bird_clips(c,1.1,flap=42)
