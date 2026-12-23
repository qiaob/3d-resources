"""怪物、水生动物、昆虫：每类自带骨骼和动作"""
from quad import *
from birds import bird
from pickups import gem,starp
def mo(*a,**k): return creature(*a,**(dict(themes=('怪物','奇幻'))|k))
def eyes(c,b,hc,dx,dy,dz,r,col=DK):
    for s,t in((1,'L'),(-1,'R')): p=hc+V(s*dx,dy,dz); c.bone('Eye_'+t,b,*p); eye(c,'Eye_'+t,p,r,(s*.30,0,.95),col)
# —— 史莱姆
def slime(c,col,r=.20,face=1):
    c.bone('Root',None,0,0,0);c.bone('Body','Root',0,0,0);c.bone('Top','Body',0,r*.95,0); P=[(.0,.0),(.86*r,.0),(1.02*r,.10*r),(1.04*r,.30*r),(.92*r,.72*r),(.64*r,1.10*r),(.30*r,1.34*r),(0,1.42*r)]; c.bind(lathe(P,col,30),'Body','Top',r=r*.45,hull='b'); c.bind(sph(1,tone(col,.45),12,8,(r*.12,r*.16,r*.05)).rot('x',-30).rot('y',-32).at(-r*.42,r*.98,r*.46),'Body','Top',r=r*.45,hull=False); eyes(c,'Body',V(0,r*.52,0),r*.30,0,r*.945,r*.105); c.bind(tube([(-r*.11,r*.36,r*.985),(0,r*.31,r*1.005),(r*.11,r*.36,r*.985)],r*.018,DK,6,10),'Body',hull=False); [c.bind(sph(1,'#f59aa8',9,6,(r*.08,r*.05,r*.03)).rot('y',s*30).at(s*r*.52,r*.36,r*.865),'Body',hull=False) for s in(-1,1)]
    c.info.update(scale=['Body','Top','Eye_L','Eye_R'],move=['Root','Body','Top']); sq=lambda p,k,b='Body':p.scl(b,1/math.sqrt(k),k,1/math.sqrt(k))
    def idle(t): p=Pose(c); sq(p,1+.045*wv(t*2)); p.mov('Top',x=.03*r*wv(t),y=.02*r*wv(2*t,-.1)).rot('Top',z=-3*wv(t)); blink(p,t,(.3,.72)); return p
    c.clip('idle',2.4,idle)
    def hop(t,H,T0=.22,T1=.80): k=keys(t,[(0,1),(T0*.75,.70),(T0+.05,1.22),(.5,1.06),(T1-.03,1.18),(T1+.06,.66),(.94,1.06),(1,1)]); u=np.clip((t-T0)/(T1-T0),0,1); p=Pose(c); p.mov('Root',y=H*4*u*(1-u)); sq(p,k); p.mov('Top',y=-.10*r*math.cos(PI*u)*(0<u<1)); blink(p,t,(9,)); return p
    c.clip('walk',.9,lambda t:hop(t,.9*r),note=f'一跳约 {2.2*r:.2f} m，位移由引擎控制'); c.clip('jump',1.1,lambda t:hop(t,2.8*r),False)
    def attack(t): b=keys(t,[(0,0),(.3,-1),(.45,1),(.62,.5),(1,0)]); p=Pose(c); p.mov('Root',y=.5*r*max(0,b),z=.9*r*b if b>0 else .3*r*b); sq(p,1-.28*max(0,-b)+.10*max(0,b)); p.rot('Body',x=16*b); blink(p,t,(9,)); return p
    c.clip('attack',.8,attack,False); c.clip('hit',.5,lambda t:(lambda p,a:(sq(p,1-.30*a),p.rot('Top',x=-18*a),[p.scl(e,1,max(.1,1-1.2*a),1) for e in('Eye_L','Eye_R')],p)[-1])(Pose(c),keys(t,[(0,0),(.2,1),(.5,-.3),(.75,.15),(1,0)])),False)
    c.clip('death',1.2,lambda t:(lambda p,k:(p.scl('Body',1+.75*k,1-.90*k,1+.75*k),[p.scl(e,1,max(.08,1-k*1.4),1) for e in('Eye_L','Eye_R')],p)[-1])(Pose(c),keys(t,[(0,0),(.15,-.12),(.6,1),(1,1)])),False); return c
@mo('slime-green','绿史莱姆','Green Slime','会蹦的绿色史莱姆')
def _(c): slime(c,'#6fd06a')
@mo('slime-fire','火史莱姆','Fire Slime','头顶冒火的红史莱姆')
def _(c): slime(c,'#f0683a'); from furniture import flame; c.bind(flame(.055,.17).at(0,.262,0),'Top',hull=False); c.bind(flame(.032,.10).rot('y',90).at(.045,.255,-.01),'Top',hull=False)
@mo('slime-king','史莱姆王','Slime King','戴皇冠的蓝色大史莱姆')
def _(c):
    slime(c,'#5aa8f0',.46); n=40;y=.60; h=lambda i:.07+.09*max(0,1-abs(((i%8)-4)/4)); v=[(rr*math.sin(TAU*i/n),y+(h(i) if q else 0),rr*math.cos(TAU*i/n)) for rr in(.185,.170) for q in(0,1) for i in range(n)]; f=[];cc=[]
    for i in range(n): j=(i+1)%n; f+=[(i,j,n+j,n+i),(3*n+i,3*n+j,2*n+j,2*n+i),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j)];cc+=[GD,GO,GD,GD]
    c.bind(M(v,f,cc),'Top'); [c.bind(sph(.020,('#e0304e','#ffffff')[i%2],8,6).at(.178*math.sin(TAU*(i+.5)/5),y+.17,.178*math.cos(TAU*(i+.5)/5)),'Top',hull=False) for i in range(5)]
@mo('ghost','幽灵','Ghost','飘来飘去的小幽灵',themes=('怪物','恐怖'))
def _(c):
    r=.17; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.42,0);c.bone('Mid','Body',0,.32,0);c.bone('Low','Mid',0,.20,0); n=36; P=[(0,.60),(.07,.592),(.13,.56),(.165,.50),(.172,.42),(.170,.32),(.180,.22),(.195,.10)][::-1]; m=lathe(P,'#f4f6fc',n).warp(lambda v:np.c_[v[:,0],v[:,1]-.045*np.cos(6*np.arctan2(v[:,0],v[:,2]))*np.clip((.22-v[:,1])/.12,0,1),v[:,2]]); c.bind(m,'Body','Mid','Low',r=.06,hull='b'); eyes(c,'Body',V(0,.46,0),.055,0,.158,.024); c.bind(sph(1,DK,12,8,(.020,.026,.010)).at(0,.395,.168),'Body',hull=False); [c.bind(sph(1,'#f7b8c8',8,5,(.015,.009,.005)).rot('y',s*34).at(s*.092,.420,.140),'Body',hull=False) for s in(-1,1)]
    for s,t in((1,'L'),(-1,'R')): c.bone('Arm_'+t,'Body',s*.150,.40,.03); c.bind(tube([(s*.13,.40,.02),(s*.20,.39,.06),(s*.235,.42,.10)],[.040,.034,.018],'#f4f6fc',12,12),'Arm_'+t,hull=False)
    c.info.update(scale=['Body','Eye_L','Eye_R'],move=['Root','Body'])
    def base(t,lean=0,a=1): p=Pose(c); p.mov('Root',y=.18+.035*wv(t)).rot('Body',x=lean,z=2*wv(t,.2)); p.rot('Mid',x=-lean*.2+6*a*wv(t,-.12),z=4*wv(t,-.1)).rot('Low',x=lean*.5+10*a*wv(t,-.25),z=6*wv(t,-.2)); [p.rot('Arm_'+q,z=s*(10*wv(t,.3)+8)) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(.4,)); return p
    c.clip('idle',2.4,lambda t:base(t)); c.clip('move',1.6,lambda t:base(t,22,1.4),note='悬空移动')
    c.clip('attack',1.0,lambda t:(lambda p,b:(p.mov('Root',z=.25*max(0,b),y=.08*b).rot('Body',x=-14*b),p.scl('Body',1+.22*max(0,b),1+.22*max(0,b),1+.22*max(0,b)),[p.rot('Arm_'+q,z=s*70*max(0,b),x=-40*max(0,b)) for s,q in((1,'L'),(-1,'R'))],p)[-1])(base(0),keys(t,[(0,0),(.28,-.6),(.45,1),(.7,.9),(1,0)])),False); c.clip('death',1.4,lambda t:(lambda p,k:(p.mov('Root',y=.5*k).rot('Body',y=360*k),p.scl('Body',max(.02,1-k),max(.02,1-k),max(.02,1-k)),p)[-1])(base(0),keys(t,[(0,0),(1,1)])),False,note='缩小消失')
@mo('bat','蝙蝠','Bat','紫色大耳朵蝙蝠',themes=('怪物','动物'))
def _(c):
    co='#6a4f8a';dk='#463260'; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.10,0); c.bind(blob(.085,co,2,(1,.98,.92),.02,8,3).at(0,.10,0),'Body'); eyes(c,'Body',V(0,.115,0),.030,0,.074,.014); [c.bind(ext([(-.012,0),(.012,0),(0,-.022)][::-1],.008,WH,0).at(s*.014,.078,.080),'Body',hull=False) for s in(-1,1)]; [(c.bind(ext([(-.030,0),(.030,0),(.004,.080)],.020,co,.005).rot('z',-s*20).at(s*.045,.158,0),'Body',hull=False),c.bind(ext([(-.017,.006),(.017,.006),(.003,.054)],.012,'#f0a0b4',0).rot('z',-s*20).at(s*.045,.158,.0075),'Body',hull=False)) for s in(-1,1)]; [c.bind(tube([(s*.022,.03,0),(s*.024,0,.010)],[.009,.006],dk,7),'Body',hull=False) for s in(-1,1)]
    for s,t in((1,'L'),(-1,'R')):
        c.bone('Wing_'+t,'Body',s*.070,.12,0);c.bone('WingTip_'+t,'Wing_'+t,s*.185,.135,0); p=[(.05,.09),(.09,.155),(.185,.185),(.34,.150),(.30,.085),(.265,.115),(.225,.055),(.185,.095),(.135,.045),(.10,.075)][::-1]; m=ext(p,.008,dk,.0015); c.bind(m if s>0 else m.mir('x'),'Wing_'+t,'WingTip_'+t,r=.03,hull=False); [c.bind(tube([(s*a[0],a[1],.005),(s*b[0],b[1],.005)],[.007,.004],co,6),'Wing_'+t if b[0]<.2 else 'WingTip_'+t,hull=False) for a,b in(((.06,.12),(.185,.18)),((.185,.18),(.33,.148)),((.185,.18),(.225,.062)),((.183,.178),(.135,.052)))]
    c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Body'])
    def fl(t,A=48,lean=0,Y=.0,am=1): p=Pose(c); a=wv(t); p.mov('Root',y=.55+Y).mov('Body',y=-.030*a*am).rot('Body',x=lean); [(p.rot('Wing_'+q,z=s*(A*a*am+6)),p.rot('WingTip_'+q,z=s*(-30*math.cos(TAU*t)*am))) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(9,)); return p
    c.clip('fly',.4,lambda t:fl(t)); c.clip('fly_forward',.33,lambda t:fl(t,56,24)); 
    def sl(t): p=Pose(c); p.rot('Root',z=180).mov('Root',y=.72); p.mov('Body',y=.004*wv(t)); [(p.rot('Wing_'+q,z=-s*50,y=-s*40),p.rot('WingTip_'+q,z=-s*20,y=-s*80)) for s,q in((1,'L'),(-1,'R'))]; [p.scl(e,1,.1,1) for e in('Eye_L','Eye_R')]; return p
    c.clip('sleep',3.0,sl,note='倒挂，挂点在根骨骼上方 0.72 m'); c.clip('attack',.7,lambda t:(lambda b:(lambda p:p.mov('Root',z=.28*max(0,b)+.08*min(0,b),y=-.14*max(0,b)).rot('Body',x=26*b))(fl((t*2.5)%1,50)))(keys(t,[(0,0),(.25,-1),(.5,1),(1,0)])),False)
    c.clip('death',1.0,lambda t:(lambda k:(lambda p:p.mov('Root',y=-.60*k*k).rot('Body',x=80*k,z=30*k))(fl((t*3)%1,46*(1-k),0,0,1-k)))(keys(t,[(0,0),(.7,1),(1,1)])),False); c.fix=('death',); c.soft=1
# —— 多足
def walker(c,L,T,stride,lift,phase,body='Body',bob=.02,clips=1):
    """L: {名字:(上,下,脚,落点,极向)}"""
    def ft(p,off=None):
        for n,(u,l,f,g,pl) in L.items(): o=(off or {}).get(n,(0,0,0)); p.ik(u,l,f,V(*g)+V(*o[:3]),pl,None)
        return p
    return ft
def radial(c,legs,by,l1h,th,col,tip,rr,foot=None):
    """legs: [(名字,根部位置,落点)]"""
    out={}
    for n,a,g in legs: a,g=V(*a),V(*g); k=(a*.42+g*.58)+V(0,l1h,0); u,l,f=('Upper_','Lower_','Foot_'); c.bone(u+n,'Body',*a);c.bone(l+n,u+n,*k);c.bone(f+n,l+n,*g); c.bind(tube([a,a*.6+k*.4+V(0,l1h*.20,0),k,k*.45+g*.55,g],[th*1.05,th*1.1,th*1.0,th*.75,th*.25],col,9,20),u+n,l+n,f+n,r=rr,hull=False); d=g-a; out[n]=(u+n,l+n,f+n,g,V(d[0]*.2,1,d[2]*.2))
    return out
@mo('spider','蜘蛛','Spider','毛茸茸的紫黑大蜘蛛')
def _(c):
    co='#4a3f5a'; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.16,0);c.bone('Abdomen','Body',0,.19,-.09);c.bone('Fang_L','Body',.022,.14,.115);c.bone('Fang_R','Body',-.022,.14,.115); c.bind(sph(1,co,18,12,(.095,.070,.105)).at(0,.16,.02),'Body'); c.bind(blob(.135,co,3,(1,.90,1.15),.035,8,3).at(0,.215,-.20),'Abdomen'); [c.bind(sph(1,'#b05ae0',9,6,(.022-.004*i,.010,.018)).rot('x',30+18*i).at(0,.337-.022*i-.010*i*i,-.17-.055*i),'Abdomen',hull=False) for i in range(3)]; eyes(c,'Body',V(0,.185,0),.032,0,.108,.020,'#c8302e'); [c.bind(sph(r,'#c8302e',9,6).at(s*x,y,z),'Body',hull=False) for s in(-1,1) for x,y,z,r in((.064,.190,.085,.011),(.026,.216,.090,.010),(.052,.215,.070,.008))]; [c.bind(tube([(s*.022,.145,.112),(s*.026,.115,.130),(s*.014,.088,.128)],[.015,.012,.002],'#2a2434',8,10),'Fang_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]
    A=[(n+str(i+1),(s*.075,.155,.075-.045*i),(s*(.27+.03*(i in(1,2))),.0,.26-.17*i)) for s,n in((1,'L'),(-1,'R')) for i in range(4)]; L=radial(c,A,.16,.13,.018,'#5a4c6e',None,.03); c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Body'],maxh=6); ft=walker(c,L,0,0,0,0); ph={n:((i+(n[0]=='R'))%2)*.5 for n in L for i in(int(n[1])-1,)}
    def idle(t): p=Pose(c); p.mov('Body',y=.010*wv(t*2)).rot('Abdomen',x=4*wv(t*2,.1)); [p.rot('Fang_'+q,x=8*wv(t*6)) for q in'LR']; blink(p,t,(9,)); return ft(p,{'L1':(0,.05*keys(t,[(0,0),(.3,0),(.38,1),(.46,0),(1,0)]),0),'R1':(0,.05*keys(t,[(0,0),(.55,0),(.63,1),(.71,0),(1,0)]),0)})
    c.clip('idle',2.4,idle); S=.16
    def walk(t): p=Pose(c); p.mov('Body',y=.008*math.cos(TAU*2*t),x=.006*wv(t)).rot('Body',y=2.5*wv(t)).rot('Abdomen',y=-4*wv(t),x=3*wv(2*t)); blink(p,t,(9,)); return ft(p,{n:gait(t+q,S,.55,.055) for n,q in ph.items()})
    c.clip('walk',.5,walk,note=f'步速约 {S/.55/.5:.2f} m/s'); c.clip('run',.28,walk,note=f'速度约 {S/.55/.28:.2f} m/s')
    def attack(t): b=keys(t,[(0,0),(.32,1),(.48,-1),(.65,-.5),(1,0)]); p=Pose(c); p.mov('Body',y=.05*max(0,b)-.03*max(0,-b),z=-.05*b if b>0 else -.13*b).rot('Body',x=-24*max(0,b)+10*max(0,-b)); [p.rot('Fang_'+q,x=-40*max(0,b)+20*max(0,-b)) for q in'LR']; blink(p,t,(9,)); return ft(p,{q:(0,.20*max(0,b),.04*max(0,b)+.12*max(0,-b)) for q in('L1','R1')})
    c.clip('attack',.9,attack,False)
    def death(t): k=keys(t,[(0,0),(.1,0),(.55,1),(1,1)]); p=Pose(c); p.rot('Root',z=180*k).mov('Root',y=.42*k+.12*math.sin(PI*k)); [p.scl(e,1,max(.1,1-k),1) for e in('Eye_L','Eye_R')]; Q=R('z',180*k); [p.ik(u,l,f,Q@(V(g[0]*(1-.62*k),g[1]-.0*k+.01,g[2]*(1-.55*k)))+V(0,.42*k+.12*math.sin(PI*k),0),Q@pl) for n,(u,l,f,g,pl) in L.items()]; return p
    c.clip('death',1.2,death,False); c.fix=('death',)
@mo('crab','螃蟹','Crab','横着走的红螃蟹',themes=('动物','海滩'))
def _(c):
    co='#e8583a'; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.085,0); c.bind(sph(1,co,22,12,(.125,.058,.090)).at(0,.090,0),'Body'); c.bind(sph(1,'#fbe0c0',18,8,(.112,.040,.080)).at(0,.072,.004),'Body',hull=False); [c.bind(sph(1,tone(co,-.12),7,5,(.012,.006,.012)).at(x,.146-abs(x)*.14,z),'Body',hull=False) for x,z in((-.05,-.02),(.05,-.02),(0,-.035),(-.025,.02),(.028,.018))]
    for s,t in((1,'L'),(-1,'R')): c.bone('Stalk_'+t,'Body',s*.035,.13,.060); c.bone('Eye_'+t,'Stalk_'+t,s*.040,.185,.066); c.bind(tube([(s*.035,.125,.058),(s*.040,.175,.066)],.008,co,8),'Stalk_'+t,hull=False); c.bind(sph(.022,WH,14,10).at(s*.040,.190,.066),'Eye_'+t,hull=False); c.bind(sph(1,DK,10,7,(.012,.014,.007)).at(s*.041,.191,.0835),'Eye_'+t,hull=False)
    c.bind(tube([(-.024,.076,.086),(0,.068,.090),(.024,.076,.086)],.0035,DK,5,8),'Body',hull=False)
    for s,t in((1,'L'),(-1,'R')): c.bone('Arm_'+t,'Body',s*.105,.085,.055);c.bone('Claw_'+t,'Arm_'+t,s*.160,.090,.125);c.bone('Pinch_'+t,'Claw_'+t,s*.158,.115,.165); c.bind(tube([(s*.095,.085,.045),(s*.150,.080,.080),(s*.162,.090,.125)],[.018,.020,.018],co,9,12),'Arm_'+t,'Claw_'+t,r=.02,hull=False); c.bind(sph(1,co,14,10,(.034,.030,.046)).at(s*.158,.098,.158),'Claw_'+t); c.bind(tube([(s*.150,.090,.185),(s*.140,.080,.222),(s*.128,.092,.240)],[.018,.014,.003],co,8,10),'Claw_'+t,hull=False); c.bind(tube([(s*.158,.118,.178),(s*.146,.124,.218),(s*.130,.104,.240)],[.017,.013,.003],tone(co,.12),8,10),'Pinch_'+t,hull=False)
    A=[(n+str(i+1),(s*.095,.075,.030-.035*i),(s*(.205-.008*abs(i-1)),0,.055-.065*i)) for s,n in((1,'L'),(-1,'R')) for i in range(3)]; L=radial(c,A,.08,.055,.0125,co,None,.02); c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Body'],maxh=6); ft=walker(c,L,0,0,0,0)
    def arms(p,a,b=0): [(p.rot('Arm_'+q,x=-a,y=s*b),p.rot('Pinch_'+q,x=0)) for s,q in((1,'L'),(-1,'R'))]
    def idle(t): p=Pose(c); p.mov('Body',y=.006*wv(2*t)); arms(p,6+6*wv(t),0); sn=lambda q:keys((t*2+q)%1,[(0,0),(.1,-26),(.2,0),(.3,-26),(.4,0),(1,0)]); p.rot('Pinch_L',x=sn(0)).rot('Pinch_R',x=sn(.5)); p.rot('Stalk_L',z=6*wv(t),x=5*wv(t,.2)).rot('Stalk_R',z=6*wv(t,.1),x=5*wv(t,.3)); blink(p,t,(.3,.8)); return ft(p)
    c.clip('idle',2.4,idle); S=.075
    def walk(t):
        p=Pose(c); p.mov('Body',y=.006*math.cos(TAU*2*t)).rot('Body',z=2.5*wv(t)); arms(p,14+4*wv(2*t)); blink(p,t,(9,)); g=lambda q:(lambda o:(o[2],o[1],0))(gait(q,S,.55,.030)); return ft(p,{n:g(t+((int(n[1])+(n[0]=='R'))%2)*.5) for n in L})
    c.clip('walk_side',.42,walk,note=f'向自己的左侧横移，约 {S/.55/.42:.2f} m/s，倒放即向右')
    c.clip('attack',.8,lambda t:(lambda b:(lambda p:(arms(p,60*max(0,b)-16*max(0,-b),18*max(0,-b)),p.mov('Body',z=.05*max(0,-b),y=.02*max(0,b)).rot('Body',x=-10*b),[p.rot('Pinch_'+q,x=-34*max(0,b)) for q in'LR'],blink(p,t,(9,)),ft(p))[-1])(Pose(c)))(keys(t,[(0,0),(.35,1),(.5,-1),(.7,-.6),(1,0)])),False)
    def death(t): k=keys(t,[(0,0),(.1,0),(.5,1),(1,1)]); p=Pose(c); y=.17*k+.08*math.sin(PI*k); p.rot('Root',z=180*k).mov('Root',y=y); arms(p,24*k); [p.scl(e,1,max(.1,1-k),1) for e in('Eye_L','Eye_R')]; Q=R('z',180*k); [p.ik(u,l,f,Q@V(g[0]*(1-.45*k),.012*k,g[2]*(1-.3*k))+V(0,y,0),Q@pl) for n,(u,l,f,g,pl) in L.items()]; return p
    c.clip('death',1.0,death,False); c.fix=('death',)
# —— 链条
@mo('snake','蛇','Snake','盘行的绿蛇，12 节骨骼',themes=('动物','怪物'))
def _(c):
    n=12;s0=.085; co='#6fa84a'; Y=.028; Z=[.42-s0*i for i in range(n+1)]; c.bone('Root',None,0,0,0); [c.bone(f'B{i}','Root' if i==0 else f'B{i-1}',0,Y,Z[i]) for i in range(n)]; bs=[f'B{i}' for i in range(n)]
    r=lambda u:.030*(.62+.38*math.sin(PI*min(1,u*1.25+.10)))*(1-max(0,u-.55)/.45*.86); m=tube([(0,Y+(r(z_)-.030)*.5,.42-(z_*s0*n)) for z_ in np.linspace(0,1,13)],[r(u) for u in np.linspace(0,1,48)] if 0 else [r(u) for u in np.linspace(0,1,13)],co,12,60); paint(m,lambda p,nn,q:'#e8e0a8' if nn[1]<-.5 else ('#47702f' if math.sin(p[2]*62)>.35 and nn[1]>.15 else q)); [c.bind(m,*bs[:1])] if 0 else None
    # 每段用相邻骨骼混合
    c.spec['chain']=(tuple(bs),.030); c.parts['chain']=V(0,0,0); c.of[len(c.p)]='chain'; c.add(m,False); old=c.weights
    def W(key,P,old=old):
        if key!='chain': return old(key,P)
        u=np.clip((.42-P[:,2])/s0-.5,0,n-1.001); i=u.astype(int); f=u-i; w=np.zeros((len(P),n)); w[np.arange(len(P)),i]=1-f; w[np.arange(len(P)),i+1]=f; return tuple(bs),w
    c.weights=W; [c.h.setdefault(f's{i//3}',[]).append(np.array([(x,y,Z[i]+z) for x in(-.03,.03) for y in(0,.056) for z in(-s0,0)])) for i in range(n)]
    c.bone('Head','B0',0,Y,.42);c.bone('Jaw','Head',0,Y-.004,.435); c.bind(sph(1,co,18,11,(.040,.026,.056)).at(0,Y+.008,.462),'Head'); c.bind(sph(1,'#e8e0a8',14,8,(.034,.014,.048)).at(0,Y-.008,.466),'Jaw',hull=False); eyes(c,'Head',V(0,Y+.022,.462),.027,0,.020,.0095,'#c8302e'); c.bone('Tongue','Head',0,Y,.505); c.bind(join([tube([(0,Y,.500),(0,Y,.545)],.003,'#d8303a',5)]+[tube([(0,Y,.543),(s*.009,Y+.002,.562)],[.0026,.001],'#d8303a',5) for s in(-1,1)]),'Tongue',hull=False); c.info.update(scale=['Eye_L','Eye_R','Tongue'],move=['Root','B0'],maxh=6)
    def wave(p,t,A,k,rise=0): # 每节的朝向角沿身体成行波
        a=[A*math.sin(TAU*(t-i*k)) for i in range(n)]; p.r['B0']=R('y',a[0]*.25); [p.r.__setitem__(f'B{i}',R('y',(a[i]-a[i-1]))) for i in range(1,n)]; p._w=None
    def rear(p,h): # 前 5 节抬起成 S 形
        an=[-0,-0,-0]; p.rot('B0',x=-h*0); A=[0,16,30,34,10]; tot=0
    def tong(p,t,at): k=max([0]+[1-abs(t-a)/.05 for a in at]); p.scl('Tongue',1,1,.12+.88*min(1,k*1.6))
    def idle(t): p=Pose(c); wave(p,t*1,26,.17); [p.r.__setitem__(f'B{i}',R('y',26*(math.sin(-i*.17*TAU)-math.sin(-(i-1)*.17*TAU))+2*wv(t,-i*.1))) for i in range(1,n)]; p._w=None; p.rot('Head',x=3*wv(t),y=10*wv(t)); tong(p,t,(.25,.32,.75)); blink(p,t,(9,)); return p
    c.clip('idle',3.0,idle)
    def mv(t): p=Pose(c); wave(p,t,40,.15); x=.030*math.sin(TAU*(t+.28)); p.mov('B0',x=x); p.rot('Head',y=-30*.25*math.sin(TAU*t)); tong(p,t,(.5,)); blink(p,t,(9,)); return p
    c.clip('slither',.9,mv,note='原地蛇行，前进约 0.6 m/s')
    def attack(t): b=keys(t,[(0,0),(.35,1),(.47,-1),(.62,-.6),(1,0)]); p=idle(0); p.mov('B0',z=-.10*b if b>0 else -.16*b,y=.10*abs(b)).rot('B0',x=0); p.rot('Head',x=-14*max(0,b)); p.r['B1']=p.r['B1']@R('x',-(52*abs(b))); p.r['B2']=p.r['B2']@R('x',52*abs(b)*.98); p._w=None; p.rot('Jaw',x=38*max(0,-b)+8*max(0,b)); tong(p,t,(.2,)); blink(p,t,(9,)); return p
    c.clip('attack',.8,attack,False)
    def death(t): k=keys(t,[(0,0),(.6,1),(1,1)]); p=idle(0); p.rot('Root',z=172*k).mov('Root',y=.06*k+.06*math.sin(PI*k)); p.rot('Jaw',x=26*k); [p.scl(e,1,max(.1,1-k),1) for e in('Eye_L','Eye_R')]; return p
    c.clip('death',1.0,death,False); c.fix=('death','idle','slither')
# —— 昆虫
@mo('bee','蜜蜂','Bee','圆滚滚的小蜜蜂',themes=('动物','自然'))
def _(c):
    c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.07,0);c.bone('Butt','Body',0,.07,-.030); c.bind(sph(1,'#f7c22e',18,12,(.036,.035,.036)).at(0,.072,.018),'Body'); m=sph(1,'#f7c22e',20,16,(.038,.036,.056)).at(0,.066,-.034); paint(m,lambda p,n,q:'#3a2d26' if int((p[2]+.10)/.020)%2 else q); c.bind(m,'Butt'); c.bind(lathe([(.006,0),(0,.020)],'#3a2d26',7).rot('x',-90).at(0,.064,-.086),'Butt',hull=False); eyes(c,'Body',V(0,.078,.018),.018,0,.029,.0085); [c.bind(sph(1,'#f59aa0',7,5,(.006,.004,.002)).rot('y',s*36).at(s*.026,.068,.043),'Body',hull=False) for s in(-1,1)]; [c.bind(join([tube([(s*.010,.100,.030),(s*.018,.120,.042)],.0016,'#3a2d26',5),sph(.0045,'#3a2d26',7,5).at(s*.018,.121,.043)]),'Body',hull=False) for s in(-1,1)]
    for s,t in((1,'L'),(-1,'R')): c.bone('Wing_'+t,'Body',s*.016,.100,-.004); [c.bind(sph(1,'g#dff2fa',14,6,(L,.0018,w)).at(s*L,0,0).rot('y',s*a).rot('z',s*24).at(s*.014,.100,z),'Wing_'+t,hull=False) for L,w,a,z in((.036,.020,22,-.004),(.024,.014,48,-.016))]
    c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Body'],alpha=.7)
    def fl(t,lean=0,n=8): p=Pose(c); p.mov('Root',y=.30).mov('Body',y=.012*wv(t),x=.006*wv(2*t)).rot('Body',x=lean,z=3*wv(t)).rot('Butt',x=6*wv(t,.2)); [p.rot('Wing_'+q,z=s*(20+38*math.sin(TAU*n*t))) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(9,)); return p
    c.clip('fly',1.0,lambda t:fl(t)); c.clip('fly_forward',.8,lambda t:fl(t,20,7)); c.clip('attack',.8,lambda t:(lambda b:(lambda p:p.rot('Body',x=-70*b).mov('Root',z=.08*max(0,keys(t,[(0,0),(.4,0),(.55,1),(1,0)])),y=.03*b))(fl(t,0,6)))(keys(t,[(0,0),(.35,1),(.7,1),(1,0)])),False); c.clip('death',.9,lambda t:(lambda k:(lambda p:p.mov('Root',y=-.30*k*k-.0).rot('Body',z=170*k))(fl(t*(1-k),0,5)))(keys(t,[(0,0),(.7,1),(1,1)])),False); c.fix=('death',); c.soft=1
@mo('butterfly','蝴蝶','Butterfly','橙黑花纹蝴蝶',themes=('动物','自然'))
def _(c):
    c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.03,0); c.bind(join([sph(1,DK,10,8,(.007,.007,.032)).at(0,.03,-.010),sph(.0085,DK,10,7).at(0,.032,.026)]+[tube([(s*.004,.038,.030),(s*.012,.054,.050)],.0010,DK,4) for s in(-1,1)]),'Body')
    for s,t in((1,'L'),(-1,'R')):
        c.bone('Wing_'+t,'Body',s*.005,.034,0); F=lambda P,d,cc,y:(lambda m:m if s>0 else m.mir('x'))(ext(P[::-1],d,cc,0).rot('x',90).at(0,y,0)); U=[(.0,.010),(.035,.050),(.075,.066),(.092,.050),(.080,.014),(.045,-.006),(.0,-.004)]; D=[(.0,-.002),(.045,-.008),(.066,-.030),(.056,-.060),(.030,-.066),(.008,-.036)]; ins=lambda P,k:[(lambda q:(q[0]*k+cx*(1-k),q[1]*k+cy*(1-k)))(q) for cx,cy in(np.mean(P,0),) for q in P]; [c.bind(F(P,d,cc,.034),'Wing_'+t,hull=False) for P,d,cc in((U,.0016,'#33292f'),(D,.0016,'#33292f'),(ins(U,.76),.0026,'#f08a2e'),(ins(D,.72),.0026,'#f7b24a'))]; [c.bind(cyl(.0035,.0030,WH,n=8,b=0,base=False).at(s*x,.034,z),'Wing_'+t,hull=False) for x,z in((.082,.052),(.084,.038),(.058,-.046))]
    c.info.update(move=['Root','Body'],q=.0016); fl=lambda t,A=58,lean=0:(lambda p,a:(p.mov('Root',y=.30).mov('Body',y=-.016*a).rot('Body',x=lean-6*a),[p.rot('Wing_'+q,z=s*(18+A*a)) for s,q in((1,'L'),(-1,'R'))],p)[-1])(Pose(c),wv(t)); c.clip('fly',.5,lambda t:fl(t)); c.clip('rest',2.4,lambda t:(lambda p:([p.rot('Wing_'+q,z=s*(52+26*wv(t))) for s,q in((1,'L'),(-1,'R'))],p.mov('Root',y=-.018),p)[-1])(Pose(c)),note='停在平面上慢慢扇翅膀')
# —— 水里
def fish(c,L=.22,h=.055,w=.030,col='#f0843a',belly=None,fin=None,tailh=.07,band=None,dorsal=.035,eyer=.010,vert=0,pec=.045,headz=.30):
    """vert=1 时尾巴上下摆（鲸豚）"""
    fin=fin or col; belly=belly or col; c.bone('Root',None,0,0,0); z=[L*.15,-L*.08,-L*.27,-L*.42]; [c.bone(f'S{i}','Root' if i==0 else f'S{i-1}',0,0,z[i]) for i in range(4)]; S=('S0','S1','S2','S3'); m=tube([(0,0,L*q) for q in(.50,.46,.36,.18,-.02,-.20,-.36,-.44)],[1*h*q for q in(.10,.38,.72,.98,1.0,.70,.32,.22)],col,18,34).sc(w/h,1,1); paint(m,lambda p,n,q:(band(p) or (belly if n[1]<-.45 else q)) if band else (belly if n[1]<-.40 else q)); c.bind(m,*S,r=L*.07,hull='b'); t=ext([(0,0),(-L*.17,tailh),(-L*.13,0),(-L*.17,-tailh)],w*.22,fin,w*.05).rot('y',-90).at(0,0,-L*.41); c.bind(t.rot('z',90) if 0 else (ext([(0,0),(-L*.17,tailh),(-L*.13,0),(-L*.17,-tailh)],w*.22,fin,w*.05).rot('y',-90).rot('z',90).at(0,0,-L*.41) if vert else t),'S3',hull=False)
    if dorsal: c.bind(ext([(L*.12,0),(-L*.12,0),(-L*.14,dorsal),(-L*.02,dorsal*.95)],w*.24,fin,w*.05).rot('y',-90).at(0,h*.88,0),'S1',hull=False)
    for s,q in((1,'L'),(-1,'R')): c.bone('Fin_'+q,'S0',s*w*.85,-h*.30,L*.14); m=ext([(0,-.012*L/.22),(pec*.75,-pec*.95),(pec,-pec*.75),(0,.016*L/.22)],w*.18,fin,w*.04).rot('x',90); c.bind((m if s>0 else m.mir('x')).rot('z',-s*22).at(s*w*.85,-h*.30,L*.14),'Fin_'+q,hull=False); p=V(s*w*.80,h*.22,L*headz); c.bone('Eye_'+q,'S0',*p); c.bind(sph(1,WH,12,8,(eyer*.5,eyer*1.25,eyer*1.25)).at(*p),'Eye_'+q,hull=False); c.bind(sph(1,DK,10,7,(eyer*.42,eyer*.85,eyer*.85)).at(p[0]+s*eyer*.28,p[1],p[2]+eyer*.15),'Eye_'+q,hull=False)
    c.info.update(scale=['Eye_L','Eye_R'],move=['Root']); ax='x' if vert else 'y'
    def swim(t,A=1,n=1): p=Pose(c); [p.rot(b,**{ax:a*A*math.sin(TAU*(n*t)-i*1.0)}) for i,(b,a) in enumerate(zip(S,(-5,10,16,22)))]; p.mov('Root',y=.010*L/.22*wv(t)*(0 if n>1 else 1)); [p.rot('Fin_'+q,z=s*(10*wv(n*t,.2)),y=s*8*wv(n*t)) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(9,)); return p
    c.clip('swim',1.0 if L<.6 else 2.0,lambda t:swim(t),note='原地游动'); c.clip('swim_fast',.45 if L<.6 else .9,lambda t:swim(t,1.35)); c.clip('idle',3.0,lambda t:swim(t,.45,2))
    def bite(t): b=keys(t,[(0,0),(.3,-1),(.48,1),(1,0)]); p=swim(t,1.1,3); p.mov('Root',z=.35*L*b if b>0 else .12*L*b); return p
    c.clip('attack',.8,bite,False)
    c.clip('death',1.6,lambda t:(lambda k:swim(0,.3*(1-k)).rot('Root',z=165*k).mov('Root',y=.25*L*k))(keys(t,[(0,0),(.8,1),(1,1)])),False,note='翻肚皮上浮'); return c
sea=lambda *a,**k:mo(*a,**(dict(themes=('动物','海洋'))|k))
@sea('fish-clown','小丑鱼','Clownfish','橙白条纹小丑鱼')
def _(c): fish(c,.12,.030,.018,'#f4742a',fin='#f4742a',tailh=.026,dorsal=.016,eyer=.006,pec=.026,band=lambda p:'#fbf8f2' if any(abs(p[2]-z)<w for z,w in((.026,.0065),(-.012,.0075),(-.040,.004))) else '#33292f' if any(abs(p[2]-z)<w for z,w in((.026,.0095),(-.012,.0105),(-.040,.0065))) else None)
@sea('fish-koi','锦鲤','Koi','红白锦鲤',themes=('动物','古风'))
def _(c): fish(c,.42,.060,.050,'#fbf4ea',fin='#fbeee0',tailh=.085,dorsal=.045,eyer=.009,pec=.085,band=lambda p:'#e04a2e' if noise(np.array([p]),15,5)[0]>-.02 and p[1]>-.02 else None); hc=V(0,-.012,.20); [c.bind(tube([(s*.018,-.018,.192),(s*.036,-.034,.200)],[.003,.001],'#e8b8a0',5),'S0',hull=False) for s in(-1,1)]
@sea('shark','鲨鱼','Shark','卡通大白鲨')
def _(c): fish(c,2.2,.30,.30,'#6f8a9e',belly='#f4f6f6',fin='#5f7a8e',tailh=.42,dorsal=.34,eyer=.040,pec=.52,headz=.33); [c.bind(ext([(-.024,0),(.024,0),(0,-.050)][::-1],.014,WH,0).rot('x',-20).rot('y',a*42).at(.205*math.sin(a),-.095,.765+.20*math.cos(a)),'S0',hull=False) for a in np.linspace(-1.05,1.05,9)]; c.bind(tube([(.235*math.sin(a),-.095,.72+.235*math.cos(a)) for a in np.linspace(-1.25,1.25,11)],.012,'#8a3a40',6,24),'S0',hull=False); [c.bind(box(.008,.11,.018,'#4a6478',0,False).at(s*.292,.0,.36-.055*i),'S0',hull=False) for s in(-1,1) for i in range(3)]
@sea('dolphin','海豚','Dolphin','灰蓝色海豚')
def _(c): fish(c,1.7,.21,.20,'#6a9cc0',belly='#eef4f6',fin='#5a8cb0',tailh=.30,dorsal=.20,eyer=.022,vert=1,pec=.30,headz=.31); c.bind(tube([(0,-.03,.70),(0,-.045,.86),(0,-.045,.96)],[.10,.055,.030],'#6a9cc0',14,12).warp(lambda v:np.c_[v[:,0]*1.1,v[:,1],v[:,2]]),'S0'); c.bind(tube([(-.05,-.048,.86),(0,-.060,.955),(.05,-.048,.86)],.005,DK,5,10),'S0',hull=False)
@sea('whale','鲸鱼','Whale','圆头蓝鲸，头顶喷水')
def _(c): fish(c,3.6,.72,.80,'#4a7ab0',belly='#e8f0f4',fin='#3f6c9e',tailh=.62,dorsal=.0,eyer=.045,vert=1,pec=.75,headz=.30); c.bind(tube([(-.62,-.10,1.05),(-.45,-.18,1.45),(0,-.20,1.72),(.45,-.18,1.45),(.62,-.10,1.05)],.016,DK,6,20),'S0',hull=False); [c.bind(tube([(0,.70,.62),(s*.05,1.05,.60),(s*.26,1.22,.56),(s*.36,1.02,.54)],[.045,.060,.060,.02],'g#bfe8f8',9,16),'S0',hull=False) for s in(-1,1)]
@sea('jellyfish','水母','Jellyfish','半透明发光水母')
def _(c):
    c.bone('Root',None,0,0,0);c.bone('Bell','Root',0,0,0); c.bind(lathe([(.105,-.004),(.120,.02),(.108,.070),(.066,.112),(0,.128)],'g#f0a8e0',26),'Bell',hull='b'); c.bind(sph(1,'e#ff9ae8',14,9,(.050,.036,.050)).at(0,.060,0),'Bell',hull=False); [c.bind(sph(1,'g#f7c8f0',9,6,(.020,.014,.016)).at(.108*math.sin(a),.002,.108*math.cos(a)),'Bell',hull=False) for a in np.arange(12)*TAU/12]; n=8
    for i in range(n): a=TAU*i/n; x,z=.075*math.sin(a),.075*math.cos(a); [c.bone(f'T{i}_{j}','Bell' if j==0 else f'T{i}_{j-1}',x,-.005-.065*j,z) for j in range(3)]; c.bind(tube([(x,.005,z),(x,-.07,z),(x,-.135,z),(x,-.21,z)],[.008,.007,.0055,.002],('e#ffb8f0','#f0a0dc')[i%2],7,20),*[f'T{i}_{j}' for j in range(3)],r=.02,hull=False)
    eyes(c,'Bell',V(0,.045,0),.030,0,.110,.011); c.info.update(scale=['Bell','Eye_L','Eye_R'],move=['Root'],alpha=.62)
    def sw(t,A=1): p=Pose(c); k=keys(t,[(0,0),(.25,1),(.62,-.25),(1,0)]); p.scl('Bell',1-.16*A*k,1+.13*A*k,1-.16*A*k).mov('Root',y=.05*A*math.sin(TAU*(t-.2))); [p.rot(f'T{i}_{j}',**(lambda q:dict(x=-q*math.cos(TAU*i/n),z=q*math.sin(TAU*i/n)))(A*(-16*keys((t-.10*j)%1,[(0,0),(.25,1),(.62,-.25),(1,0)])+6))) for i in range(n) for j in range(3)]; blink(p,t,(.8,)); return p
    c.clip('swim',1.8,sw); c.clip('idle',3.0,lambda t:sw(t,.5))
@sea('turtle-sea','海龟','Sea Turtle','划水的绿海龟')
def _(c):
    sk='#8fb86a';sh='#6a7f3f'; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.10,0);c.bone('Head','Body',0,.10,.24); c.bind(sph(1,sh,22,12,(.23,.125,.28)).warp(lambda v:np.c_[v[:,0],np.where(v[:,1]<0,v[:,1]*.45,v[:,1]),v[:,2]]).at(0,.105,0),'Body'); c.bind(sph(1,'#e8dca0',18,8,(.205,.06,.25)).at(0,.075,0),'Body',hull=False); [c.bind(cyl(r,.014,cc,n=6,b=.004,base=False).rot('x',math.degrees(math.atan2(z,.26))*.9).rot('z',-math.degrees(math.atan2(x,.22))*.9).at(x,.105+.125*math.sqrt(max(.02,1-(x/.23)**2-(z/.28)**2)),z),'Body',hull=False) for x,z,r,cc in((0,0,.068,'#8a9c50'),(0,.135,.052,'#7f9248'),(0,-.135,.052,'#7f9248'),(.115,.070,.048,'#8a9c50'),(-.115,.070,.048,'#8a9c50'),(.115,-.070,.048,'#8a9c50'),(-.115,-.070,.048,'#8a9c50'))]; c.bind(tube([(0,.10,.20),(0,.11,.28)],[.055,.050],sk,12,6),'Body','Head',r=.03,hull=False); c.bind(sph(1,sk,18,12,(.068,.062,.080)).at(0,.125,.335),'Head'); eyes(c,'Head',V(0,.140,.335),.042,0,.058,.014)
    for a,z,l in(('F',.15,.27),('B',-.19,.13)):
        for s,t in((1,'L'),(-1,'R')): c.bone(f'Fin_{a}{t}','Body',s*.16,.085,z);c.bone(f'FinTip_{a}{t}',f'Fin_{a}{t}',s*(.16+l*.5),.085,z-l*.25); m=sph(1,sk,14,9,(l*.62,.016,l*.26)).at(l*.45,0,0).rot('y',30 if a=='F' else 48); c.bind((m if s>0 else m.mir('x')).at(s*.16,.085,z),f'Fin_{a}{t}',f'FinTip_{a}{t}',r=l*.2,hull=False)
    c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Body'])
    def sw(t,A=1): p=Pose(c); p.mov('Root',y=.02*wv(t,.1)*A).rot('Body',x=4*wv(t,.15)*A).rot('Head',x=-4*wv(t,.15)*A); [(p.rot(f'Fin_F{q}',z=s*34*wv(t)*A,y=-s*14*wv(t,.25)*A,x=14*wv(t,.25)*A),p.rot(f'FinTip_F{q}',z=s*20*wv(t,-.14)*A),p.rot(f'Fin_B{q}',z=s*12*wv(t,.4)*A,y=s*8*wv(t,.4)*A)) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(.6,)); return p
    c.clip('swim',2.0,sw); c.clip('idle',3.0,lambda t:sw(t,.35)); c.clip('crawl',1.4,lambda t:(lambda p:([p.rot(f'Fin_{a}{q}',y=s*24*math.sin(TAU*(t+o)),z=-s*(6+12*max(0,math.cos(TAU*(t+o))))*-1) for a,s,q,o in(('F',1,'L',0),('F',-1,'R',.5),('B',1,'L',.5),('B',-1,'R',0))],p.rot('Body',z=3*wv(t)).mov('Body',y=-.045+.008*wv(2*t)),p)[-1])(Pose(c)),note='沙滩上爬行')
# —— 两足怪物
def biped(c,H=1.0,hip=.42,sh=.72,hx=.09,sx=.17,arm=(.17,.17),neck=.80,D_=None,footz=.03):
    B=c.bone; B('Root',None,0,0,0);B('Hips','Root',0,hip,0);B('Chest','Hips',0,(hip+sh)/2,0);B('Head','Chest',0,neck,0); c.legs={}
    for s,t in((1,'L'),(-1,'R')):
        an=.055*H; B('Upper_'+t,'Hips',s*hx,hip-.01,0);B('Lower_'+t,'Upper_'+t,s*hx*1.03,(hip+an)/2,.014*H);B('Foot_'+t,'Lower_'+t,s*hx,an,0); c.legs[t]=dict(u='Upper_'+t,l='Lower_'+t,f='Foot_'+t,x=s*hx,z=0,an=an,pole=(s*.12,0,1),D=hip-an); a=V(s*sx,sh,0); e=a+V(s*.22,-.975,0)*arm[0]; h=e+V(s*.10,-.98,.16)*arm[1]; B('Arm_'+t,'Chest',*a);B('Fore_'+t,'Arm_'+t,*e);B('Hand_'+t,'Fore_'+t,*h)
    c.info.update(scale=['Eye_L','Eye_R'],move=['Root','Hips'],D=hip-.055*H,H=H); c.P0=lambda b:c.bones[b][1]
def mix(A,B,t):
    """两个旋转矩阵之间按角度插值"""
    Q=A.T@B; w=math.acos(np.clip((np.trace(Q)-1)/2,-1,1))
    if w<1e-6: return B
    k=V(Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]); k=k/max(1e-9,np.linalg.norm(k)); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return A@(np.eye(3)+math.sin(w*t)*K+(1-math.cos(w*t))*K@K)
def biped_clips(c,walk_T=1.0,stoop=0,swing=1.,heavy=0,arms=None,atk='swing',fall='back'):
    atk=c.info.get('atk',atk); gs=c.info.get('step',1); D,H=c.info['D']*gs,c.info['H']; arms=arms or (lambda p,k:None)
    def ft(p,off=None):
        for n,L in c.legs.items(): o=(off or {}).get(n,(0,0,0)); p.ik(L['u'],L['l'],L['f'],(L['x']+o[0],L['an']+o[1],L['z']+o[2]),L['pole'],R('x',o[3]) if len(o)>3 else None)
        return p
    def idle(t): p=Pose(c); b=wv(t*2); p.mov('Hips',y=-.04*D+.012*D*b,x=.02*D*wv(t)).rot('Hips',x=stoop*.4).rot('Chest',x=stoop*.6-1.2*b).rot('Head',x=-stoop*.8,y=keys(t,[(0,0),(.2,0),(.3,16),(.48,16),(.6,-14),(.8,-14),(.92,0),(1,0)])); [(p.rot('Arm_'+q,z=s*(4+2*b),x=-6),p.rot('Fore_'+q,x=-14-2*b)) for s,q in((1,'L'),(-1,'R'))]; arms(p,b); blink(p,t,(.15,.55,.85)); return ft(p)
    c.clip('idle',3.6,idle); S,du=.95*D,.60
    def walk(t,S=S,du=du,r=0): p=Pose(c); p.mov('Hips',x=.05*D*wv(t,.05)*(1+heavy),y=-.075*D-.03*D*r+.035*D*math.cos(TAU*(2*t-.05))*(1+heavy*.5)).rot('Hips',x=(stoop*.4+3+9*r)*min(1,gs*1.2),y=7*wv(t,.25),z=2.5*wv(t)*(1+heavy)).rot('Chest',x=stoop*.6+2+3*r,y=-13*wv(t,.25),z=-3*wv(t)*(1+heavy)).rot('Head',x=-stoop*.8-3-8*r,y=5*wv(t,.25)); a=wv(t,.25)*swing; [(p.rot('Arm_'+q,x=s*(30+16*r)*a-4,z=s*5),p.rot('Fore_'+q,x=-18-58*r-12*s*a)) for s,q in((1,'L'),(-1,'R'))]; arms(p,0); blink(p,t,(.5,)); return ft(p,{'L':gait(t,S,du,.20*D*(1+r*.6)),'R':gait(t+.5,S,du,.20*D*(1+r*.6))})
    c.clip('walk',walk_T,walk,note=f'步速约 {S/du/walk_T:.2f} m/s'); T2=walk_T*.60; S2=1.35*D; c.clip('run',T2,lambda t:walk(t,S2,.40,1),note=f'速度约 {S2/.40/T2:.2f} m/s')
    def attack(t):
        b=keys(t,[(0,0),(.36,1),(.50,-1),(.66,-.75),(1,0)]); u,d=max(0,b),max(0,-b); p=Pose(c); p.mov('Hips',y=-.07*D-.10*D*d,z=-.08*D*u+.16*D*d).rot('Hips',y=-10*u+12*d,x=stoop*.4+6*d).rot('Chest',y=-26*u+26*d,x=stoop*.6-10*u+20*d).rot('Head',x=-stoop*.8-12*d,y=26*u-26*d)
        if atk=='slam': [(p.rot('Arm_'+q,x=-165*u-62*d,z=s*8*u),p.rot('Fore_'+q,x=-30*u-10*d)) for s,q in((1,'L'),(-1,'R'))]
        else: p.rot('Arm_R',x=-150*u-58*d,z=-14*u+6*d).rot('Fore_R',x=-70*u-12*d); p.rot('Arm_L',x=24*u-20*d,z=14).rot('Fore_L',x=-40)
        blink(p,t,(9,)); return ft(p,{'L':(0,.10*D*math.sin(PI*np.clip((t-.32)/.18,0,1)),.22*D*keys(t,[(0,0),(.32,0),(.5,1),(.75,1),(1,0)]))})
    def shoot(t):   # 侧身举弓、拉弦到下巴、放箭：左手直推，右手沿弓弦往回拉
        a=keys(t,[(0,0),(.24,1),(.80,1),(1,0)]); d=keys(t,[(0,0),(.26,0),(.48,1),(.60,1),(.635,0),(1,0)]); f=keys(t,[(0,0),(.60,0),(.65,1),(.80,.6),(1,0)])
        e=keys(t,[(0,0),(.26,0),(.48,1),(.80,1),(1,0)]); p=Pose(c); p.mov('Hips',y=-.06*D*a-.04*D).rot('Hips',y=-10*a-24*e,x=stoop*.4).rot('Chest',y=8*a-42*e,x=stoop*.6*(1-a)).rot('Head',y=2*a+64*e,x=-stoop*.8*(1-a),z=-5*d); [(p.rot('Arm_'+q,z=s*4,x=-6),p.rot('Fore_'+q,x=-14)) for s,q in((1,'L'),(-1,'R'))]; r0={b:p.r[b] for b in('Arm_L','Fore_L','Arm_R','Fore_R')}; r0.update(Hand_L=np.eye(3),Hand_R=np.eye(3))
        B=c.bones; al=np.linalg.norm(B['Fore_L'][1]-B['Arm_L'][1])+np.linalg.norm(B['Hand_L'][1]-B['Fore_L'][1]); sh=p.world('Arm_L')[1]; h=V(-.30*al,sh[1]+.02*al,sh[2]+.93*al); p.ik('Arm_L','Fore_L','Hand_L',h,(.5,-1,0)); g=h+V(0,0,-.16*al-.80*al*d); g=g+V(-.16*al,.02*al,-1.05*al)*f; p.ik('Arm_R','Fore_R','Hand_R',g,(-.6,.25,-1))
        for b,m in r0.items(): p.r[b]=mix(m,p.r[b],a)
        p._w=None; blink(p,t,(.9,)); return ft(p,{'L':(0,.05*D*math.sin(PI*np.clip(t/.22,0,1)),.26*D*a),'R':(0,0,-.10*D*a)})
    def cast(t):   # 举杖蓄力，再向前一指
        u=keys(t,[(0,0),(.28,1),(.50,1),(.60,0),(1,0)]); d=keys(t,[(0,0),(.50,0),(.60,1),(.78,1),(1,0)]); a=keys(t,[(0,0),(.24,1),(.80,1),(1,0)]); q=.5*math.sin(TAU*t*9)*u*keys(t,[(0,0),(.28,0),(.34,1),(.48,1),(.52,0),(1,0)])
        p=Pose(c); p.mov('Hips',y=-.04*D+.03*D*u-.07*D*d,z=-.06*D*u+.12*D*d).rot('Hips',y=-8*u+10*d,x=stoop*.4).rot('Chest',y=-14*u+16*d,x=stoop*.6-9*u+12*d).rot('Head',y=18*u-20*d,x=-stoop*.8-6*u-6*d); [(p.rot('Arm_'+n,z=s*4,x=-6),p.rot('Fore_'+n,x=-14)) for s,n in((1,'L'),(-1,'R'))]; r0={b:p.r[b] for b in('Arm_L','Fore_L','Arm_R','Fore_R')}; r0.update(Hand_L=np.eye(3),Hand_R=np.eye(3))
        B=c.bones; al=np.linalg.norm(B['Fore_L'][1]-B['Arm_L'][1])+np.linalg.norm(B['Hand_L'][1]-B['Fore_L'][1]); w=max(.001,u+d); pt=lambda b,U,W:p.world(b)[1]+(V(*U)*u+V(*W)*d)/w*al if u+d>1e-6 else p.world(b)[1]+V(*W)*al
        p.ik('Arm_R','Fore_R','Hand_R',pt('Arm_R',(-.22+.02*q,.42,.62),(.02,-.10,.90)),(-.8,-1,-.2),R('x',(-6*u+30*d)/w)); p.ik('Arm_L','Fore_L','Hand_L',pt('Arm_L',(.45,-.05,.62),(.40,.05,.80)),(.8,-1,-.2))
        for b,m in r0.items(): p.r[b]=mix(m,p.r[b],a)
        p._w=None; blink(p,t,(.95,)); return ft(p,{'L':(0,.05*D*math.sin(PI*np.clip((t-.45)/.15,0,1)),.18*D*d)})
    if atk=='cast': c.clip('attack',1.5,cast,False,note='举杖蓄力后前指，0.9 秒出手，特效由引擎在这一刻生成')
    elif atk=='shoot': c.clip('attack',1.5,shoot,False,note='拉弓放箭，0.92 秒松弦，箭由引擎在这一刻生成')
    else: c.clip('attack',1.0 if not heavy else 1.4,attack,False)
    def hit(t): b=keys(t,[(0,0),(.22,1),(.55,.25),(1,0)]); p=Pose(c); p.mov('Hips',y=-.05*D-.05*D*b,z=-.12*D*b).rot('Hips',x=stoop*.4-8*b).rot('Chest',x=stoop*.6-18*b,y=14*b).rot('Head',x=-stoop*.8-14*b); [(p.rot('Arm_'+q,x=-26*b,z=s*(4+26*b)),p.rot('Fore_'+q,x=-14-30*b)) for s,q in((1,'L'),(-1,'R'))]; [p.scl(e,1,max(.1,1-1.3*b),1) for e in('Eye_L','Eye_R')]; return ft(p)
    c.clip('hit',.5,hit,False)
    def death(t):
        k=keys(t,[(0,0),(.10,0),(.55,1),(.62,.96),(.70,1),(1,1)]); g=max(0,min(1,k)); sd=fall=='side'; Q=R('z',-88*k) if sd else R('x',-88*k); p=Pose(c); p.rot('Root',**({'z':-88*k} if sd else {'x':-88*k})).rot('Hips',x=stoop*.4*(1-g)).rot('Chest',x=stoop*.6*(1-g)-4*math.sin(PI*g)).rot('Head',x=-stoop*.8*(1-g)+10*math.sin(PI*g),y=16*g); [(p.rot('Arm_'+q,z=s*(4+56*g),x=-40*math.sin(PI*g)),p.rot('Fore_'+q,x=-14*(1-g)),p.rot('Hand_'+q,x=84*g)) for s,q in((1,'L'),(-1,'R'))]; [p.scl(e,1,max(.08,1-keys(t,[(0,0),(.3,0),(.6,1),(1,1)])),1) for e in('Eye_L','Eye_R')]
        for n,L in c.legs.items(): p.ik(L['u'],L['l'],L['f'],Q@V(L['x']*1.3,L['an']+.03*D*g,.04*D*g),Q@V(*L['pole']),Q)
        return p
    c.clip('death',1.5,death,False); c.fix=('death',); return c
def limb(c,b,P,r,col,hull=None,n=12): c.bind(tube(P,r,col,n,16),*b,r=.18*np.linalg.norm(V(*P[0])-V(*P[-1])),hull=hull)
@mo('goblin','哥布林','Goblin','尖耳朵拿木棒的哥布林')
def _(c):
    g='#7fae4a'; biped(c,.95,.34,.60,.075,.135,(.15,.15),.655); P=c.P0; c.bind(tube([(0,.30,0),(0,.36,0),(0,.48,.015),(0,.60,0),(0,.645,0)],[.095,.115,.118,.092,.05],g,16,16),'Hips','Chest',r=.05,hull='b'); c.bind(tube([(0,.27,0),(0,.33,0),(0,.41,0)],[.135,.125,.118],'#8a5a38',16,8),'Hips',hull=False); c.bind(torus(.119,.012,'#5a3a26',20,6).at(0,.405,.004),'Hips',hull=False); hc=V(0,.785,.015); c.bind(sph(1,g,22,15,(.150,.132,.135)).at(*hc),'Head'); eyes(c,'Head',hc,.055,.012,.122,.021,'#d8342e'); c.bind(tube([hc+V(0,.0,.12),hc+V(0,-.012,.175),hc+V(0,-.038,.20)],[.022,.024,.012],tone(g,-.08),10,10),'Head',hull=False); c.bind(tube([hc+V(-.055,-.060,.112),hc+V(0,-.070,.128),hc+V(.055,-.060,.112)],.006,DK,6,10),'Head',hull=False); [c.bind(ext([(-.008,0),(.008,0),(0,.024)],.008,WH,0).at(s*.030,hc[1]-.066,hc[2]+.124),'Head',hull=False) for s in(-1,1)]; [c.bind(tube([hc+V(s*.030,.052,.118),hc+V(s*.082,.070,.092)],[.009,.005],'#4a6a2a',7),'Head',hull=False) for s in(-1,1)]
    for s,t in((1,'L'),(-1,'R')): c.bind(leaf(.17,.085,g,-.05,.3,5,.4).rot('y',s*78).rot('z',s*-14).at(*(hc+V(s*.135,.015,-.01))),'Head',hull=False); L=c.legs[t]; limb(c,('Upper_'+t,'Lower_'+t),[P('Upper_'+t)+V(0,.03,0),P('Lower_'+t),P('Foot_'+t)],[.050,.042,.036],g,'l'+t); c.bind(sph(1,'#6a4630',14,9,(.050,.036,.078)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.026),v[:,2]]).at(L['x'],.026,.030),'Foot_'+t,hull='l'+t); limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)-V(s*.03,-.01,0),P('Fore_'+t),P('Hand_'+t)],[.042,.036,.032],g,'a'+t); c.bind(sph(.044,g,12,9).at(*P('Hand_'+t)),'Hand_'+t,hull='a'+t)
    h=P('Hand_R'); c.bind(join([lathe([(.016,-.10),(.020,.05),(.044,.24),(.046,.33),(.030,.37),(0,.375)],WD,10)]+[lathe([(.010,0),(0,.026)],SL,6).rot('z',-90).at(.042,.22+.05*(i%3),0).rot('y',i*72) for i in range(6)]).rot('x',78).at(*h),'Hand_R',hull=False); biped_clips(c,.85,stoop=14)
@mo('skeleton-warrior','骷髅兵','Skeleton Warrior','拿剑盾的骷髅兵',themes=('怪物','恐怖'))
def _(c):
    b='#efe8d6'; biped(c,1.3,.60,.96,.085,.165,(.22,.21),1.05); P=c.P0; c.bind(join([sph(1,b,14,9,(.105,.060,.065)).at(0,.60,0)]),'Hips'); [c.bind(sph(1,b,10,7,(.026,.022,.028)).at(0,.66+.045*i,-.01),'Hips' if i<2 else 'Chest',hull=False) for i in range(9)]; [c.bind(tube([(0,.79+.052*i,-.03),(s*(.085+.008*i),.785+.052*i,-.005),(s*(.080+.008*i),.77+.052*i,.055),(s*.012,.765+.052*i,.080)],.0125,b,7,16),'Chest',hull='r') for s in(-1,1) for i in range(4)]; c.bind(box(.030,.19,.018,b,.006).at(0,.76,.078),'Chest',hull=False); c.bind(tube([(-.165,.965,0),(0,.985,.02),(.165,.965,0)],.018,b,8,14),'Chest',hull=False); hc=V(0,1.175,.015); c.bind(sph(1,b,22,15,(.118,.115,.122)).at(*hc),'Head'); c.bind(box(.120,.055,.085,b,.018).at(0,1.042,.040),'Head',hull=False); [c.bone('Eye_'+t,'Head',*(hc+V(s*.044,-.008,.100))) for s,t in((1,'L'),(-1,'R'))]; [(c.bind(sph(1,DK,12,8,(.033,.035,.022)).at(*(hc+V(s*.044,-.008,.098))),'Head',hull=False),c.bind(sph(.012,'e#7fe8ff',9,6).at(*(hc+V(s*.044,-.008,.116))),'Eye_'+t,hull=False)) for s,t in((1,'L'),(-1,'R'))]; c.bind(ext([(0,.022),(-.013,-.006),(.013,-.006)],.012,DK,0).at(0,hc[1]-.050,hc[2]+.114),'Head',hull=False); [c.bind(box(.004,.028,.005,DK,0).at(x,1.052,.083),'Head',hull=False) for x in(-.040,-.024,-.008,.008,.024,.040)]
    bone=lambda A,B_,r:join([tube([A,B_],r*.62,b,8),sph(r*1.25,b,9,7).at(*A),sph(r*1.15,b,9,7).at(*B_)])
    for s,t in((1,'L'),(-1,'R')): c.bind(bone(P('Upper_'+t),P('Lower_'+t),.026),'Upper_'+t,hull='l'+t); c.bind(bone(P('Lower_'+t),P('Foot_'+t),.023),'Lower_'+t,hull='l'+t); c.bind(sph(1,b,12,8,(.040,.030,.085)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.020),v[:,2]]).at(P('Foot_'+t)[0],.022,.035),'Foot_'+t,hull='l'+t); c.bind(bone(P('Arm_'+t),P('Fore_'+t),.022),'Arm_'+t,hull='a'+t); c.bind(bone(P('Fore_'+t),P('Hand_'+t),.020),'Fore_'+t,hull='a'+t); c.bind(sph(.034,b,10,7).at(*P('Hand_'+t)),'Hand_'+t,hull='a'+t)
    h=P('Hand_R'); c.bind(join([box(.036,.58,.010,ST,.003).at(0,.07,0),ext([(-.018,0),(.018,0),(0,.06)],.010,ST,.002).at(0,.645,0),box(.17,.024,.030,GD,.006).at(0,.05,0),cyl(.014,.14,LD,n=8).at(0,-.09,0),sph(.022,GD,9,6).at(0,-.10,0)]).rot('x',82).at(*h),'Hand_R',hull=False); h=P('Hand_L'); c.bind(join([cyl(.19,.022,WD,n=24,b=.004,base=False),torus(.186,.014,IR_,24,6),lathe([(.05,0),(.03,.035),(0,.045)],IR_,14)]).rot('z',-90).at(*(h+V(.045,.03,0))),'Fore_L',hull=False); biped_clips(c,1.05)
IR_='#5a636f'
@mo('zombie','僵尸','Zombie','伸着胳膊的绿皮僵尸',themes=('怪物','恐怖'))
def _(c):
    g='#9ab884'; biped(c,1.25,.52,.90,.085,.165,(.20,.20),.97); P=c.P0; c.bind(tube([(0,.50,0),(0,.60,0),(0,.76,.01),(0,.90,0),(0,.95,0)],[.115,.122,.138,.120,.06],'#5a7a94',16,16),'Hips','Chest',r=.08,hull='b'); c.bind(tube([(0,.46,0),(0,.52,0),(0,.57,0)],[.112,.120,.120],'#5a4a3a',16,6),'Hips',hull=False); hc=V(0,1.095,.02); c.bind(sph(1,g,22,15,(.135,.138,.130)).at(*hc),'Head'); c.bind(blob(.128,'#4a4038',3,(1.06,.72,1.04),.12,7,3).at(0,hc[1]+.070,hc[2]-.026),'Head',hull=False)
    for s,t,r in((1,'L',.030),(-1,'R',.024)): p=hc+V(s*.048,.004,.112); c.bone('Eye_'+t,'Head',*p); c.bind(sph(1,'#f4f0dc',12,8,(r,r,.014)).at(*p),'Eye_'+t,hull=False); c.bind(sph(1,DK,9,6,(.008,.009,.006)).at(p[0]-s*.004,p[1]-.004,p[2]+.012),'Eye_'+t,hull=False)
    c.bind(sph(1,'#5a3038',12,8,(.040,.020,.012)).at(0,hc[1]-.066,hc[2]+.112),'Head',hull=False); [c.bind(box(.012,.013,.007,'#f0e8c8',.001).at(x,hc[1]-.062,hc[2]+.120),'Head',hull=False) for x in(-.018,.012)]; c.bind(tube([hc+V(.05,.075,.098),hc+V(.095,.045,.080)],.004,'#6a3a40',5),'Head',hull=False)
    for s,t in((1,'L'),(-1,'R')): L=c.legs[t]; limb(c,('Upper_'+t,'Lower_'+t),[P('Upper_'+t)+V(0,.04,0),P('Lower_'+t),P('Foot_'+t)+V(0,.06,0)],[.066,.058,.056],'#5a4a3a','l'+t); limb(c,('Lower_'+t,'Foot_'+t),[P('Foot_'+t)+V(0,.09,0),P('Foot_'+t)],[.040,.038],g,False); c.bind(sph(1,'#3a3438',14,9,(.054,.044,.095)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.032),v[:,2]]).at(L['x'],.032,.032),'Foot_'+t,hull='l'+t); limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)-V(s*.03,-.01,0),P('Arm_'+t)*.55+P('Fore_'+t)*.45],[.056,.050],'#5a7a94','a'+t); limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)*.5+P('Fore_'+t)*.5,P('Fore_'+t),P('Hand_'+t)],[.040,.038,.034],g,'a'+t); c.bind(sph(1,g,12,9,(.042,.048,.036)).at(*P('Hand_'+t)),'Hand_'+t,hull='a'+t)
    def ar(p,b): [(p.r.__setitem__('Arm_'+q,R('x',-78+4*b+(6 if s>0 else -4))@R('z',s*4)),p.r.__setitem__('Fore_'+q,R('x',-8))) for s,q in((1,'L'),(-1,'R'))]; p._w=None; p.rot('Head',z=10)
    biped_clips(c,1.5,stoop=10,arms=ar,atk='slam')
@mo('golem-stone','石头人','Stone Golem','发光裂纹的石头巨人')
def _(c):
    s1,s2='#8f948c','#7d827b'; biped(c,2.2,.80,1.62,.24,.52,(.46,.46),1.72); P=c.P0; from kit import rock as rk_; K=lambda r,sq,seed,p,col=s1:blob(r,col,seed,sq,.16,2.2,2).at(*p); c.bind(K(.46,(1.15,.95,.85),3,(0,1.42,0)),'Chest'); c.bind(K(.30,(1.1,.75,.85),5,(0,.92,0),s2),'Hips'); hc=V(0,1.92,.10); c.bind(K(.235,(1.1,.92,1),7,hc),'Head'); [c.bone('Eye_'+t,'Head',*(hc+V(s*.085,.01,.205))) for s,t in((1,'L'),(-1,'R'))]; [c.bind(box(.085,.045,.05,'e#ffc84a',0,False).rot('z',s*10).at(*(hc+V(s*.085,.01,.205))),'Eye_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]; c.bind(blob(.13,GR_,4,(1.5,.45,1.2),.14,4,2).at(0,2.12,.05),'Head',hull=False); c.bind(blob(.16,GR_,6,(1.4,.4,1.1),.14,4,2).at(.34,1.80,-.02),'Chest',hull=False); [c.bind(tube([(x0,y0,.42),(x1,y1,.44),(x2,y2,.40)],.018,'e#ffc84a',4,6),'Chest',hull=False) for x0,y0,x1,y1,x2,y2 in((-.05,1.66,.06,1.52,-.04,1.38),(.06,1.52,.20,1.48,.26,1.36),(-.04,1.38,-.18,1.34,-.24,1.46))]
    for s,t in((1,'L'),(-1,'R')): c.bind(K(.19,(1,1.12,1),11,P('Upper_'+t)*.55+P('Lower_'+t)*.45),'Upper_'+t,hull='l'+t); c.bind(K(.18,(1,1.05,1),12,P('Lower_'+t)*.55+P('Foot_'+t)*.45,s2),'Lower_'+t,hull='l'+t); c.bind(blob(.20,s1,13,(1.05,.62,1.3),.10,2.2,2).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.105),v[:,2]]).at(P('Foot_'+t)[0],.105,.06),'Foot_'+t,hull='l'+t); c.bind(K(.25,(1,.95,1),14,P('Arm_'+t)+V(s*.04,.02,0),s2),'Arm_'+t,hull='a'+t); c.bind(K(.17,(.95,1.25,.95),15,P('Arm_'+t)*.35+P('Fore_'+t)*.65),'Arm_'+t,hull='a'+t); c.bind(K(.21,(1,1.25,1),16,P('Fore_'+t)*.5+P('Hand_'+t)*.5,s2),'Fore_'+t,hull='a'+t); c.bind(K(.22,(1,.95,1),17,P('Hand_'+t)+V(0,-.08,.02)),'Hand_'+t,hull='a'+t)
    c.info['q']=.0016; biped_clips(c,1.6,stoop=8,heavy=1,swing=.8,atk='slam')
GR_='#7fae4a'
@mo('mushroom-man','蘑菇怪','Mushroom Man','走路摇摆的蘑菇怪')
def _(c):
    w='#f6ead2'; biped(c,.62,.13,.27,.052,.095,(.055,.050),.30); P=c.P0; c.bind(lathe([(.0,.095),(.085,.10),(.108,.15),(.100,.24),(.084,.33),(0,.34)],w,22),'Hips','Chest',r=.05,hull='b'); eyes(c,'Chest',V(0,.225,0),.036,0,.094,.0155); c.bind(tube([(-.020,.185,.102),(0,.176,.106),(.020,.185,.102)],.0035,DK,5,8),'Chest',hull=False); [c.bind(sph(1,'#f7a8a8',8,5,(.013,.008,.005)).rot('y',s*34).at(s*.064,.196,.082),'Chest',hull=False) for s in(-1,1)]; c.bind(lathe([(.080,.315),(.185,.300),(.215,.325),(.200,.390),(.140,.465),(.060,.505),(0,.512)],'#d8443a',28,['#f2dcc0']+['#d8443a']*5),'Head'); [c.bind(sph(1,WH,12,7,(r,.011,r)).rot('x',th).rot('y',a).at(R_*math.sin(math.radians(a)),y,R_*math.cos(math.radians(a))),'Head',hull=False) for a,th,R_,y,r in((20,52,.175,.432,.030),(85,54,.180,.422,.024),(150,52,.172,.436,.030),(215,54,.180,.424,.022),(280,52,.174,.434,.030),(335,20,.075,.498,.024),(180,18,.06,.502,.018))]
    for s,t in((1,'L'),(-1,'R')): L=c.legs[t]; limb(c,('Upper_'+t,'Lower_'+t),[P('Upper_'+t)+V(0,.02,0),P('Lower_'+t),P('Foot_'+t)],[.030,.027,.026],w,False); c.bind(sph(1,'#c99a68',14,9,(.036,.028,.050)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.020),v[:,2]]).at(L['x'],.020,.012),'Foot_'+t,hull='l'+t); limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)-V(s*.012,0,0),P('Fore_'+t),P('Hand_'+t)],[.022,.021,.019],w,False); c.bind(sph(.026,w,11,8).at(*P('Hand_'+t)),'Hand_'+t,hull=False)
    biped_clips(c,.6)
@mo('dino-trex','霸王龙','T-Rex','短手大头小霸王龙',themes=('动物','怪物'))
def _(c):
    g='#6fae6a';be='#f0e6b0'; biped(c,1.15,.46,.66,.125,.105,(.075,.07),.80); P=c.P0; c.bones['Head']=('Chest',V(0,.80,.17)); [c.bones.__setitem__(b,(c.bones[b][0],c.bones[b][1]+V(0,-.02,.17))) for t in'LR' for b in('Arm_'+t,'Fore_'+t,'Hand_'+t)]; c.bones['Chest']=('Hips',V(0,.56,.06)); m=tube([(0,.44,-.16),(0,.47,-.02),(0,.56,.08),(0,.70,.15),(0,.80,.17),(0,.86,.19)],[.115,.165,.160,.120,.098,.085],g,18,22); paint(m,lambda p,n,q:be if n@V(0,-.5,.8)>.45 else q); c.bind(m,'Hips','Chest','Head',r=.09,hull='b'); T=[(0,.45,-.12),(0,.40,-.32),(0,.33,-.54),(0,.32,-.76)]; [c.bone(f'Tail{i+1}','Hips' if i==0 else f'Tail{i}',*T[i]) for i in range(3)]; c.bind(paint(tube(T,[.135,.095,.058,.010],g,16,24),lambda p,n,q:be if n[1]<-.55 else q),'Tail1','Tail2','Tail3',r=.07,hull='t'); c.bone('Jaw','Head',0,.850,.24); hc=V(0,.93,.24); c.bind(sph(1,g,22,15,(.130,.120,.140)).at(*hc),'Head'); c.bind(tube([hc+V(0,-.01,.05),hc+V(0,-.020,.17),hc+V(0,-.028,.235)],[.108,.092,.045],g,16,12).warp(lambda v:np.c_[v[:,0],hc[1]-.02+(v[:,1]-hc[1]+.02)*.72,v[:,2]]),'Head'); c.bind(tube([(0,.850,.22),(0,.845,.36),(0,.848,.445)],[.082,.078,.040],be,14,10).warp(lambda v:np.c_[v[:,0],.848+(v[:,1]-.848)*.42,v[:,2]]),'Jaw',hull=False); [c.bind(ext([(-.012,0),(.012,0),(0,-.028)][::-1],.010,WH,0).rot('y',s*70).at(s*.074,.868,z),'Head',hull=False) for s in(-1,1) for z in(.33,.37,.41)]; eyes(c,'Head',hc,.080,.040,.100,.022); [c.bind(sph(.010,tone(g,-.3),7,5).at(s*.026,hc[1]+.020,hc[2]+.226),'Head',hull=False) for s in(-1,1)]; [c.bind(ext([(-.030,0),(.030,0),(0,.055)],.022,'#e8863a',.004).rot('y',90).at(0,y,z),b,hull=False) for y,z,b in((1.035,.22,'Head'),(1.00,.13,'Head'),(.80,.045,'Chest'),(.695,-.04,'Chest'),(.61,-.13,'Hips'),(.52,-.27,'Tail1'),(.435,-.42,'Tail2'))]
    for s,t in((1,'L'),(-1,'R')): L=c.legs[t]; limb(c,('Upper_'+t,'Lower_'+t),[P('Upper_'+t)+V(0,.02,0),P('Upper_'+t)*.55+P('Lower_'+t)*.45+V(s*.01,0,.01),P('Lower_'+t),P('Foot_'+t)],[.100,.105,.062,.050],g,'l'+t); c.bind(sph(1,g,14,9,(.072,.045,.110)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.032),v[:,2]]).at(L['x'],.032,.050),'Foot_'+t,hull='l'+t); [c.bind(lathe([(.014,0),(0,.034)],WH,7).rot('x',90).at(L['x']+q*.038,.020,.145-abs(q)*.012),'Foot_'+t,hull=False) for q in(-1,0,1)]; limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)-V(s*.02,0,0),P('Fore_'+t),P('Hand_'+t)],[.030,.024,.018],g,False); [c.bind(lathe([(.007,0),(0,.020)],WH,6).rot('x',150).at(*(P('Hand_'+t)+V(q*.010,-.012,.006))),'Hand_'+t,hull=False) for q in(-1,1)]
    def ar(p,b): [p.rot(f'Tail{i+1}',y=8*math.sin((b or 0)*1.2-i*.7)) for i in range(3)]
    biped_clips(c,.95,swing=.4,arms=ar,fall='side'); d,f,l,n=c.clips['attack']
    def bite(t): b=keys(t,[(0,0),(.36,1),(.50,-1),(.62,-.7),(1,0)]); u,dn=max(0,b),max(0,-b); D=c.info['D']; p=Pose(c); p.mov('Hips',y=-.08*D-.10*D*dn,z=-.10*D*u+.22*D*dn).rot('Hips',x=-6*u+16*dn).rot('Chest',x=-8*u+16*dn).rot('Head',x=-10*u-6*dn).rot('Jaw',x=keys(t,[(0,0),(.36,34),(.46,34),(.52,2),(1,0)])); [p.rot(f'Tail{i+1}',x=-8*dn) for i in range(3)]; blink(p,t,(9,)); [p.ik(L['u'],L['l'],L['f'],(L['x'],L['an'],L['z']),L['pole']) for L in c.legs.values()]; return p
    c.clips['attack']=(.9,bite,False,'')
    c.clip('roar',1.8,lambda t:(lambda k:(lambda p:(p.mov('Hips',y=-.10*c.info['D']*k).rot('Hips',x=8*k).rot('Chest',x=6*k).rot('Head',x=-30*k,z=3*k*math.sin(TAU*9*t)).rot('Jaw',x=36*k),blink(p,t,(9,)),[p.ik(L['u'],L['l'],L['f'],(L['x'],L['an'],L['z']),L['pole']) for L in c.legs.values()],p)[-2 if 0 else -1])(Pose(c)))(keys(t,[(0,0),(.25,1),(.75,1),(1,0)])),False)
@mo('dragon-baby','小飞龙','Baby Dragon','四足带翅膀的小红龙')
def _(c):
    r='#d8503f';be='#f7dca0'; quad(c,.20,.34,.125,hr=.140,neck=(.16,.08),lr=.040,col=r,belly=be,snout=(.066,.055,.070),sncol=r,nose=None,ears=('side',.0001),tail=('long',1.15),eyer=.026,neckr=.78); y0=c.info['y0'];hc=c.hc; [c.bind(tube([hc+V(s*.060,.105,-.03),hc+V(s*.090,.175,-.08),hc+V(s*.085,.215,-.14)],[.022,.017,.004],'#f0dcb0',9,12),'Head') for s in(-1,1)]; [c.bind(sph(.009,'#7a2a24',7,5).at(s*.024,c.tip[1]+.030,c.tip[2]-.012),'Head',hull=False) for s in(-1,1)]; [c.bind(ext([(-.028,0),(.028,0),(0,.050)],.018,'#f2a03a',.004).rot('y',90).at(0,y,z),b,hull=False) for y,z,b in((hc[1]+.128,hc[2]-.05,'Head'),(y0+.20,.16,'Neck'),(y0+.118,.05,'Chest'),(y0+.122,-.07,'Hips'),(y0+.10,-.19,'Hips'))]; Q=c.tail; c.bind(ext([(0,.0),(.040,.045),(0,.095),(-.040,.045)],.018,'#f2a03a',.004).rot('x',-60).at(*Q[3]),'Tail3',hull=False)
    for s,t in((1,'L'),(-1,'R')): c.bone('Wing_'+t,'Chest',s*.065,y0+.105,.07);c.bone('WingTip_'+t,'Wing_'+t,s*.24,y0+.27,.03); p=[(0,0),(.17,.17),(.44,.13),(.38,.02),(.32,.06),(.27,-.04),(.20,.03),(.13,-.05),(.07,.01)]; m=ext(p[::-1],.010,be,.002).at(.065,y0+.105,.05); c.bind(m if s>0 else m.mir('x'),'Wing_'+t,'WingTip_'+t,r=.04,hull=False); [c.bind(tube([(s*(.065+a[0]),y0+.105+a[1],.056),(s*(.065+b[0]),y0+.105+b[1],.056)],[.014,.007],r,7),q,hull=False) for a,b,q in(((0,0),(.17,.17),'Wing_'+t),((.17,.17),(.44,.13),'WingTip_'+t),((.17,.17),(.27,-.035),'WingTip_'+t),((.165,.165),(.13,-.045),'Wing_'+t))]
    quad_clips(c,.9,.44,tailwag=16); W=lambda p,a,b=0:[(p.rot('Wing_'+q,z=s*a),p.rot('WingTip_'+q,z=s*b)) for s,q in((1,'L'),(-1,'R'))]
    def winged(f,n):
        def g(t):
            p=f(t)
            if n in('death','sleep'): [p.rot('Wing_'+q,y=s*72,z=-s*12) for s,q in((1,'L'),(-1,'R'))]
            else: W(p,{'run':-22}.get(n,-14)+(6*wv(t) if n in('idle','walk') else 0)+(56*math.sin(PI*t)*math.sin(TAU*3*t) if n=='jump' else 0),-20)
            return p
        return g
    for n in list(c.clips): d,f,l,nt=c.clips[n]; c.clips[n]=(d,winged(f,n),l,nt)
    D=c.info['D']
    def fly(t,A=46):
        a=wv(t); p=Pose(c); p.mov('Root',y=.85).mov('Hips',y=-.05*a).rot('Hips',x=-4+2*a).rot('Chest',x=-3).rot('Neck',x=6).rot('Head',x=2-3*a); W(p,8+A*a,-26*math.cos(TAU*t)); [p.rot(q,x=8*math.sin(TAU*t-i),y=6*wv(t,-.1*i)) for i,q in enumerate(('Tail1','Tail2','Tail3'))]; blink(p,t,(9,)); W0=p.world('Hips')
        for n,L in c.legs.items(): f=n[0]=='F'; p.rot(L['u'],x=(34 if f else 46)+5*a).rot(L['l'],x=(-58 if f else 30)*1.0).rot(L['f'],x=(22 if f else 26))
        return p
    c.clip('fly',.8,fly); c.clip('glide',2.0,lambda t:fly(t,5))
@mo('frog','青蛙','Frog','蹦跳的绿青蛙',themes=('动物','自然'))
def _(c):
    g='#6fbf4a';be='#f0f4c0'; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.065,-.02);c.bone('Head','Body',0,.085,.035); c.bind(paint(sph(1,g,22,14,(.075,.058,.090)).rot('x',-16).at(0,.070,-.010),lambda p,n,q:be if n[1]<-.30 else q),'Body'); c.bind(paint(sph(1,g,20,12,(.072,.046,.060)).at(0,.095,.048),lambda p,n,q:be if n[1]<-.25 else q),'Head'); c.bind(tube([(-.058,.088,.078),(-.03,.080,.102),(0,.078,.109),(.03,.080,.102),(.058,.088,.078)],.0028,DK,5,16),'Head',hull=False)
    for s,t in((1,'L'),(-1,'R')): c.bind(sph(.026,g,14,10).at(s*.038,.132,.050),'Head',hull=False); p=V(s*.043,.138,.064); c.bone('Eye_'+t,'Head',*p); c.bind(sph(1,'#fbe88a',12,8,(.015,.017,.012)).rot('y',s*24).at(*p),'Eye_'+t,hull=False); c.bind(sph(1,DK,10,7,(.011,.008,.007)).rot('y',s*24).at(*(p+V(s*.004,0,.009))),'Eye_'+t,hull=False)
    L={}
    for a,(ax,ay,az),k,(gx,gz),th in(('F',(.052,.060,.045),(.082,.042,.040),(.066,.072),.013),('B',(.060,.055,-.055),(.112,.058,.010),(.092,-.045),.020)):
        for s,t in((1,'L'),(-1,'R')): n=a+t; A,K_,G=V(s*ax,ay,az),V(s*k[0],k[1],k[2]),V(s*gx,.010,gz); c.bone('Upper_'+n,'Body',*A);c.bone('Lower_'+n,'Upper_'+n,*K_);c.bone('Foot_'+n,'Lower_'+n,*G); c.bind(tube([A,K_,G],[th*1.25,th,th*.62],g,10,16),'Upper_'+n,'Lower_'+n,r=.012,hull=False); [c.bind(tube([G,G+V(math.sin(q+s*.35)*fl,-.005,math.cos(q+s*.35)*fl)],[.006,.005],g,6),'Foot_'+n,hull=False) for q in(-.5,0,.5) for fl in((.030 if a=='F' else .048),)]; L[n]=('Upper_'+n,'Lower_'+n,'Foot_'+n,G,V(s*.8,.4,.35 if a=='B' else -.3))
    c.bone('Throat','Head',0,.066,.070); c.bind(sph(1,be,14,9,(.034,.020,.028)).at(0,.070,.072),'Throat',hull=False); c.info.update(scale=['Eye_L','Eye_R','Throat'],move=['Root','Body'])
    ft=lambda p,off=None,y=0:([p.ik(u,l,f,G+V(*(off or {}).get(n,(0,0,0)))+V(0,y,0),pl) for n,(u,l,f,G,pl) in L.items()],p)[-1]
    def idle(t): p=Pose(c); k=max(0,wv(t*3)); p.mov('Body',y=.003*wv(t*3)).scl('Throat',1+.35*k,1+.9*k,1+.5*k); blink(p,t,(.25,.7)); return ft(p)
    c.clip('idle',2.4,idle)
    def hop(t,H): cr=keys(t,[(0,0),(.18,1),(.28,-.6),(.42,0),(.72,0),(.80,1),(1,0)]); u=np.clip((t-.26)/(.76-.26),0,1); h=H*4*u*(1-u); q=math.sin(PI*u); p=Pose(c); p.mov('Root',y=h).mov('Body',y=-.020*max(0,cr)+.015*max(0,-cr)).rot('Body',x=keys(t,[(0,0),(.26,-24),(.52,-4),(.76,14),(.88,0),(1,0)])); blink(p,t,(9,)); w=keys(t,[(0,0),(.24,0),(.36,1),(.60,.2),(.74,0),(1,0)]); return ft(p,{n:(0,(.0 if n[0]=='B' else .012)*q-.015*w*(n[0]=='B')*(0 if h<.02 else 1),-.10*w if n[0]=='B' else .015*q) for n in L},h)
    c.clip('hop',.8,lambda t:hop(t,.12),note='一跳约 0.35 m，位移由引擎控制'); c.clip('jump',1.0,lambda t:hop(t,.32),False)
    c.clip('attack',.6,lambda t:(lambda b:(lambda p:(p.rot('Head',x=-14*b).mov('Body',z=.03*b,y=.01*b),blink(p,t,(9,)),ft(p))[-1])(Pose(c)))(keys(t,[(0,0),(.3,-.6),(.45,1),(1,0)])),False)
    def death(t): k=keys(t,[(0,0),(.55,1),(1,1)]); y=.13*k+.05*math.sin(PI*k); p=Pose(c); Q=R('z',178*k); p.rot('Root',z=178*k).mov('Root',y=y); [p.scl(e,1,max(.1,1-k),1) for e in('Eye_L','Eye_R')]; [p.ik(u,l,f,Q@(G*V(1+.3*k,1,1+.2*k))+V(0,y,0),Q@pl) for n,(u,l,f,G,pl) in L.items()]; return p
    c.clip('death',.9,death,False); c.fix=('death',)
@mo('mimic-chest','宝箱怪','Mimic','伪装成宝箱的怪物',themes=('怪物','机关'))
def _(c):
    from pickups import chest; W,H,D=.72,.34,.46; k=Item(); chest(k,0,WL,GD); c.bone('Root',None,0,0,0);c.bone('Body','Root',0,0,0);c.bone('Lid','Body',0,.345,-.23);c.bone('Tongue1','Body',0,.33,.05);c.bone('Tongue2','Tongue1',0,.34,.24);c.bone('Tongue3','Tongue2',0,.25,.36)
    lid=[i for i,m in enumerate(k.p) if m.v[:,1].min()>.26 and m.v[:,1].max()>.36]; [c.bind(m,'Lid' if i in lid else 'Body',hull=('Lid' if i in lid else 'Body') if m.v.size and np.prod(np.ptp(m.v,0)+1e-6)>.01 else False) for i,m in enumerate(k.p)]
    tooth=lambda up,h:lathe([(.022,0),(0,h)],WH,8).rot('x',0 if up else 180); X=np.linspace(-.30,.30,8); [c.bind(tooth(1,.075).at(x,.335,.215),'Body',hull=False) for x in X]; [c.bind(tooth(0,.070).at(x+.043,.352,.215),'Lid',hull=False) for x in X[:-1]]; [c.bind(tooth(1,.060).at(s*.335,.335,z),'Body',hull=False) for s in(-1,1) for z in(-.10,0,.10)]; c.bind(box(.66,.01,.40,'#7a2a3a',0).at(0,.332,0),'Body',hull=False); c.bind(tube([(0,.32,-.05),(0,.335,.10),(0,.345,.22),(0,.27,.34),(0,.17,.38)],[.075,.080,.075,.060,.030],'#e8586a',14,24,flat=.32,normal=(1,0,0)) if 0 else tube([(0,.32,-.05),(0,.338,.10),(0,.345,.22),(0,.27,.34),(0,.17,.38)],[.030,.030,.028,.024,.014],'#e8586a',14,24).sc(2.6,1,1),'Tongue1','Tongue2','Tongue3',r=.06,hull=False)
    for s,t in((1,'L'),(-1,'R')): p=V(s*.15,.47,.16); c.bone('Eye_'+t,'Lid',*p); c.bind(sph(1,'e#ffe04a',14,9,(.045,.052,.022)).rot('x',-38).at(*p),'Eye_'+t,hull=False); c.bind(sph(1,DK,10,7,(.012,.036,.016)).rot('x',-38).at(*(p+V(0,.008,.014))),'Eye_'+t,hull=False)
    c.info.update(scale=['Eye_L','Eye_R','Body','Tongue1'],move=['Root','Body'],maxh=6); hid=lambda p,k:(p.scl('Tongue1',max(.02,k),max(.02,k),max(.02,k)),[p.scl(e,1,max(.03,k),max(.03,k)) for e in('Eye_L','Eye_R')])
    def disguise(t): p=Pose(c); hid(p,0); return p
    c.clip('disguise',1.0,disguise,note='装成普通宝箱，眼睛和舌头收起')
    def pose(t,op,hopy=0,tilt=0): p=Pose(c); p.rot('Lid',x=-op).mov('Root',y=hopy).rot('Body',x=tilt); hid(p,1); p.rot('Tongue1',y=9*wv(t),x=5*wv(t*2)).rot('Tongue2',y=12*wv(t,-.1),x=6*wv(t*2,-.1)).rot('Tongue3',y=14*wv(t,-.2)); return p
    c.clip('idle',2.0,lambda t:pose(t,24+7*wv(t*2))); c.clip('walk',.7,lambda t:pose(t,18+16*wv(t),.10*max(0,math.sin(TAU*t)),7*math.sin(TAU*(t+.2))),note='蹦着走，一跳约 0.3 m')
    c.clip('wake',1.0,lambda t:(lambda k:(lambda p:(hid(p,k),p)[-1])(pose(0,24*k+22*math.sin(PI*k),.12*math.sin(PI*k))))(keys(t,[(0,0),(.7,1),(1,1)])),False); c.clip('attack',.8,lambda t:pose(0,keys(t,[(0,24),(.35,66),(.48,66),(.56,2),(.72,2),(1,24)]),.14*math.sin(PI*np.clip((t-.2)/.36,0,1)),keys(t,[(0,0),(.3,-16),(.54,16),(1,0)])).mov('Root',z=.28*keys(t,[(0,0),(.25,0),(.54,1),(.72,1),(1,0)])),False)
    c.clip('death',1.2,lambda t:(lambda k:pose(0,24+70*k,.10*math.sin(PI*k),-8*k).rot('Tongue2',x=30*k).rot('Tongue1',x=8*k))(keys(t,[(0,0),(.6,1),(1,1)])),False)
