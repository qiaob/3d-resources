"""横版/跑酷/解谜关卡件：陷阱、机关、平台、收集物、技能特效"""
from kit import *
from weapons import crystal
from furniture import flame,soft
from plants import blob,GR,GL,SO
from pickups import starp,heartp,puff,gem,coin1
from glyph import glyph,text
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
def g_(tag): return lambda *a,**k:item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('关卡',tag),maxh=12)|k))
tp,pl,pz,co,fx=map(g_,('陷阱','平台','解谜','收集物','特效'))
disc=lambda r,h,c,n=28,b=0:cyl(r,h,c,n=n,b=b,base=False).rot('x',90)
# 陷阱
@tp('rolling-spike-ball','滚动刺球','Rolling Spike Ball','会滚动的大铁刺球')
def _(k): k.add(sph(.55,IR,22,15).at(0,.62,0)); g=[(math.acos(1-2*(i+.5)/26),i*2.39996) for i in range(26)]; [k.add(lathe([(.075,.50),(0,.78)],SL,8).rot('x',math.degrees(a)).rot('y',math.degrees(b)).at(0,.62,0),False) for a,b in g]
@tp('crusher-block','压砸石块','Crusher Block','带生气表情的砸落石块，可上下移动')
def _(k): c='#8a8f9a'; k.add(box(1.4,.18,1.0,IR,.02).at(0,2.9,0)); [k.add(box(.10,1.7,.10,GY,.01).at(s*.45,1.25,0),False) for s in(-1,1)]; k.part('Block',(0,0,0),join([box(1.2,1.2,1.0,c,.06)]+[box(.30,.22,.02,'#2a2430',.02).rot('z',s*-14).at(s*.27,.62,.50) for s in(-1,1)]+[box(.10,.10,.03,'e#ff6a4a',.01).at(s*.25,.66,.51) for s in(-1,1)]+[box(.62,.12,.02,'#2a2430',.02).at(0,.28,.50)]+[box(.08,.07,.03,WH,.004).at(-.24+.12*i,.28 if i%2 else .33,.51) for i in range(5)]+[lathe([(.07,0),(0,-.12)][::-1],SL,4).rot('y',45).at(-.45+.18*i,0,z) for i in range(6) for z in(-.35,0,.35)]).at(0,.12,0),'b')
@tp('flame-jet','喷火口','Flame Jet','地面喷火机关')
def _(k): k.add(box(.70,.14,.70,IR,.02)); k.add(cyl(.22,.08,GY,n=20,b=.01).at(0,.13,0)); k.add(cyl(.15,.082,DK,n=18,b=0).at(0,.131,0),False); [k.add(lathe([(r*.5,0),(r,h*.3),(r*.55,h*.7),(0,h)],c,10).rot('z',a).at(x,.2,0),False) for r,h,c,a,x in((.17,1.35,'e#ff7a2a',0,0),(.11,.95,'e#ffb04a',3,.01),(.06,.6,'e#ffe89a',-3,0))]; [k.add(box(.12,.02,.04,YL,0).rot('y',45+90*i).at(.27*(1 if i in(0,1) else -1),.13,.27*(1 if i in(0,3) else -1)),False) for i in range(4)]
@tp('laser-gate','激光栅栏','Laser Gate','三道激光的闸门',themes=('关卡','科幻'))
def _(k): [k.add(join([box(.22,1.6,.30,'#dfe4e8',.04),box(.06,1.3,.02,DK,0).at(-s*.0,.15,.151)]+[cyl(.06,.05,RD,n=12,base=False).rot('z',90).at(-s*.12,y,0) for y in(.35,.80,1.25)]).at(s*1.0,0,0)) for s in(-1,1)]; [k.add(cyl(.022,1.74,'e#ff4a4a',n=8,b=0,base=False).rot('z',90).at(0,y,0),False) for y in(.35,.80,1.25)]
@tp('arrow-trap','箭孔石像','Arrow Trap','从石像嘴里射箭的机关',origin='wall',themes=('关卡','地牢'))
def _(k): c='#8f8a80'; k.add(box(.60,.70,.16,c,.03).at(0,-.35,0)); k.add(sph(1,tone(c,.08),18,12,(.22,.25,.14)).at(0,.02,.10)); [k.add(sph(1,DK,9,6,(.05,.035,.03)).rot('z',s*-15).at(s*.085,.09,.215),False) for s in(-1,1)]; k.add(cyl(.065,.04,DK,n=14,base=False).rot('x',90).at(0,-.07,.225),False); k.add(join([cyl(.010,.34,WL,n=6,base=False).rot('x',90),lathe([(.024,0),(0,.07)],SL,4).rot('x',90).at(0,0,.17)]).at(0,-.07,.33),False); k.add(box(.08,.10,.07,tone(c,.12),.02).at(0,.0,.225),False)
@tp('swinging-spike-log','摆荡木桩','Swinging Log','绳索吊着的尖刺木桩，可摆动',themes=('关卡','丛林'),origin='hang')
def _(k): k.add(cyl(.06,1.5,WD,n=9,base=False).rot('z',90).at(0,-.06,0)); k.part('Log',(0,-.06,0),join([tube([(s*.5,-.06,0),(s*.5,-1.9,0)],.022,'#c9a872',6) for s in(-1,1)]+[cyl(.20,1.5,'#7a5236',n=14,b=.02,base=False).rot('z',90).at(0,-2.05,0)]+[cyl(.17,1.51,'#d0a878',n=14,b=0,base=False).rot('z',90).at(0,-2.05,0)]+[torus(.205,.02,'#c9a872',16,5).rot('z',90).at(s*.5,-2.05,0) for s in(-1,1)]+[lathe([(.045,.18),(0,.40)],WL,7).rot('x',a).at(-.55+.22*i,-2.05,0) for i in range(6) for a in(60,-60,120,-120)]),'l')
@tp('electric-floor','电击地板','Electric Floor','带电弧的地板块',themes=('关卡','科幻'))
def _(k): k.add(box(1.0,.12,1.0,IR,.02)); [k.add(box(.80,.02,.05,GD,0).at(0,.115,z),False) for z in(-.3,-.1,.1,.3)]; [k.add(cyl(.05,.22,GY,n=10).at(sx*.42,.10,sz*.42),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; [k.add(sph(.06,'e#8ae8ff',9,6).at(sx*.42,.36,sz*.42),False) for sx in(-1,1) for sz in(-1,1)]; g=np.random.default_rng(5); [k.add(join([tube([a,b],.012,'e#c8f6ff',4) for a,b in zip(P[:-1],P[1:])]),False) for (x0,z0),(x1,z1) in(((-.42,-.42),(.42,.42)),((.42,-.42),(-.42,.42)),((-.42,.42),(.42,.42))) for P in([(x0+(x1-x0)*t+g.uniform(-.08,.08)*(0<t<1),.36+g.uniform(-.10,.10)*(0<t<1),z0+(z1-z0)*t+g.uniform(-.08,.08)*(0<t<1)) for t in np.linspace(0,1,7)],)]
@tp('boulder-trap','滚石机关','Boulder Trap','斜坡上被木挡板拦住的滚石')
def _(k): k.add(ext([(-1.6,0),(1.4,0),(1.4,.10),(-1.6,1.3)],1.3,'#8f8a80',.02)); k.add(sph(.58,'#9a958a',12,9).warp(lambda v:v*(1+.05*noise(v,2.6,3))[:,None]).at(-.75,1.58,0)); [k.add(cyl(.05,.9,WD,n=8).at(-.02,.55,s*.55)) for s in(-1,1)]; k.part('Gate',(-.02,1.35,0),join([box(.07,.14,1.25,tone(WL,(-.06,.06)[i%2]),.006).at(-.08,.82+.16*i,0) for i in range(4)]),'g'); k.add(tube([(-.02,1.42,.55),(.35,1.1,.62),(.7,.40,.62)],.014,'#c9a872',5,10),False)
@tp('mousetrap-giant','巨型捕鼠夹','Giant Mousetrap','放着奶酪的大捕鼠夹，夹子可弹起')
def _(k): k.add(box(1.0,.06,.52,WL,.01)); k.add(tube([(-.05,.10,-.20),(-.05,.10,.20)],.018,IR,7),False); k.part('Bar',(-.05,.10,0),join([tube([a,b],.014,IR,6) for a,b in(((-.05,.10,-.20),(-.42,.12,-.20)),((-.42,.12,-.20),(-.42,.12,.20)),((-.42,.12,.20),(-.05,.10,.20)))])); [k.add(torus(.035,.010,IR,12,5).rot('x',90).at(-.05,.10,z),False) for z in(-.14,-.11,-.08,.08,.11,.14)]; k.add(box(.18,.02,.14,GD,.004).at(.28,.06,0),False); k.add(ext([(-.09,0),(.09,0),(.09,.10)],.10,YL,.004).at(.28,.08,0)); [k.add(sph(.014,'#d89a2a',7,5).at(.32+x,.10+y,.052),False) for x,y in((0,.0),(.03,.03))]
# 平台
@pl('rotating-platform','旋转十字平台','Rotating Platform','四臂旋转平台，可转',themes=('关卡','平台'))
def _(k): k.add(cyl(.22,.5,IR,n=16)); k.part('Rotor',(0,.5,0),join([cyl(.34,.22,YL,n=22,b=.02).at(0,.48,0)]+[join([box(1.3,.14,.50,(BL,RD)[i%2],.03).at(.85,.52,0),box(1.1,.02,.10,WH,0).at(.85,.655,0)]).rot('y',i*90) for i in range(4)]),'r')
@pl('bounce-mushroom','弹跳蘑菇','Bounce Mushroom','踩上去会弹起的蘑菇',themes=('关卡','森林'))
def _(k): k.add(lathe([(.22,0),(.17,.15),(.20,.42),(0,.42)],'#f4e8d0',18)); k.part('Cap',(0,.42,0),join([lathe([(.24,.40),(.58,.38),(.62,.46),(.52,.66),(.28,.80),(0,.84)],OR,26)]+[sph(1,'#fbeedd',10,6,(r,r*.35,r)).rot('x',e).rot('y',a).at(R_*math.sin(math.radians(a)),y,R_*math.cos(math.radians(a))) for a,R_,y,r,e in((0,.40,.72,.10,34),(80,.42,.71,.08,34),(150,.38,.735,.10,32),(230,.42,.71,.09,34),(300,.40,.72,.08,34),(40,.12,.82,.09,8))]+[torus(.24,.02,'#e8d4b8',22,5).at(0,.405,0)]),'c')
@pl('conveyor-platform','传送带平台','Conveyor Platform','带箭头的传送带平台')
def _(k): k.add(box(2.2,.30,.90,IR,.04)); k.add(box(2.12,.04,.74,DK,0).at(0,.285,0),False); [k.add(ext([(0,-.22),(.18,0),(0,.22),(-.10,.22),(.08,0),(-.10,-.22)],.012,YL,0).rot('x',-90).at(-.8+.4*i,.330,0),False) for i in range(5)]; [k.add(cyl(.17,.84,GY,n=16,base=False).rot('x',90).at(s*1.1,.17,0),f'{s}') for s in(-1,1)]
@pl('rope-ladder','绳梯','Rope Ladder','可攀爬的绳梯',origin='hang',themes=('关卡','户外'))
def _(k): [k.add(tube([(s*.22,0,0),(s*.225,-1.2,.02),(s*.22,-2.4,0)],.016,'#c9a872',6,16),'l') for s in(-1,1)]; [k.add(cyl(.022,.52,WL,n=8,base=False).rot('z',90).rot('y',(-2,3,-1,2)[i%4]).at(0,-.25-.29*i,.01),'l') for i in range(8)]
@pl('rope-bridge','吊桥','Rope Bridge','木板绳索吊桥',themes=('关卡','户外'))
def _(k): f=lambda x:.55-.42*(1-(x/2.6)**2); [k.add(cyl(.09,1.55,WD,n=9).at(sx*2.6,0,sz*.50),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; X=np.linspace(-2.45,2.45,19); [k.add(box(.21,.045,.92,tone(WL,(-.08,.05,-.02)[i%3]),.006,False).rot('z',math.degrees(math.atan(.84*x/6.76))).at(x,f(x),0),f'd{i//3}') for i,x in enumerate(X)]; [k.add(tube([(x,f(x)+dy+.04,s*.48) for x in np.linspace(-2.6,2.6,9)],.02,'#c9a872',6,36),False) for s in(-1,1) for dy in(0,.80)]; [k.add(tube([(x,f(x)+.03,s*.48),(x,f(x)+.82,s*.48)],.010,'#c9a872',4),False) for s in(-1,1) for x in X[1::3]]
@pl('zipline-post','滑索架','Zipline Post','高低两根滑索柱和滑轮把手，把手可移动',maxh=12)
def _(k): [k.add(join([cyl(.10,h,WD,n=10).at(x,0,0),box(.55,.08,.55,WD,.01).at(x,0,0),box(.24,.14,.24,IR,.01).at(x,h-.12,0)]),f'{x}') for x,h in((-2.8,2.9),(2.8,1.9))]; k.add(tube([(-2.8,2.85,0),(0,2.32,0),(2.8,1.85,0)],.014,DK,5,14),False); k.part('Handle',(-1.4,2.57,0),join([box(.16,.10,.06,RD,.01).at(-1.4,2.56,0),cyl(.04,.03,GY,n=12,base=False).rot('x',90).at(-1.4,2.61,0),tube([(-1.4,2.56,0),(-1.4,2.28,0)],.014,IR,6),cyl(.022,.42,DK,n=9,base=False).rot('x',90).at(-1.4,2.28,0)]))
@pl('ice-slide','冰滑道','Ice Slide','滑溜溜的冰滑道',themes=('关卡','雪地'))
def _(k): P=[(-1.6,1.5),(-1.1,1.45),(-.3,.85),(.5,.35),(1.2,.18),(1.7,.22)]; cs=CubicSpline([p[0] for p in P],[p[1] for p in P]); X=np.linspace(-1.6,1.7,15); [k.add(ext([(a,0),(b,0),(b,float(cs(b))),(a,float(cs(a)))],1.1,'#a8dcf0',0),f's{i//3}') for i,(a,b) in enumerate(zip(X[:-1],X[1:]))]; [k.add(tube([(x,float(cs(x))+.10,s*.52) for x in np.linspace(-1.6,1.7,10)],.09,'#d8f2fb',8,30),False) for s in(-1,1)]; [k.add(blob(.18,'#f4fafd',i,(1.3,.6,1),.1,5,2).at(x,.03,z),False) for i,(x,z) in enumerate(((-1.5,.6),(1.2,-.65),(0,.65)))]
@pl('wall-jump-pad','弹射墙','Wall Bounce Pad','贴墙的弹射垫',origin='wall')
def _(k): k.add(box(.80,1.4,.10,IR,.03).at(0,-.7,0)); [k.add(torus(.10,.022,GY,16,5).rot('x',90).at(0,-.40+.8*j*1.0,.08+.05*i),False) for j in range(2) for i in range(2)]; k.add(box(.70,1.28,.07,RD,.03).at(0,-.64,.17),'p'); [k.add(ext([(-.18,0),(0,.16),(.18,0),(.18,.09),(0,.25),(-.18,.09)],.012,YL,0).at(0,-.42+.32*i,.21),False) for i in range(3)]
@pl('floating-stone-steps','悬浮石阶','Floating Stone Steps','五级发光悬浮石阶',themes=('关卡','奇幻'))
def _(k): [k.add(join([cyl(.42,.16,'#8f8a9a',n=7,b=.03).rot('y',i*25).at(0,0,0),lathe([(0,-.34),(.22,-.12),(.40,.01)],'#6f6a7c',7).rot('y',i*25),torus(.27,.014,'e#b89aff',24,4,.5).at(0,.162,0)]).at(-1.6+.8*i,.36+.38*i,.25*math.sin(i*1.4))) for i in range(5)]
@pl('checkpoint-crystal','存档水晶','Save Crystal','发光的存档水晶',themes=('关卡','奇幻'))
def _(k): k.add(cyl(.42,.10,'#6a7084',n=8,b=.02)); k.add(cyl(.30,.10,'#7f869a',n=8,b=.02).at(0,.10,0)); [k.add(lathe([(.05,0),(.035,.35),(.015,.42)],GD,7).rot('x',12).at(0,.18,.26).rot('y',a),False) for a in(0,120,240)]; k.part('Crystal',(0,.78,0),join([lathe([(0,-.40),(.19,.02),(0,.42)],'e#7affd0',6),lathe([(0,-.42),(.196,.02),(0,.44)],'g#d8fff0',6)]).at(0,.78,0),'c'); [k.add(torus(r,.008,'e#b0ffe4',30,4,.5).at(0,y,0),False) for r,y in((.34,.215),(.27,.62),(.27,.95))]
# 解谜
@pz('push-block-rune','推箱','Push Block','带符号的可推石箱',themes=('关卡','解谜'))
def _(k): c='#a89a80'; k.add(box(.95,.95,.95,c,.04)); [k.add(join([box(.74,.74,.02,tone(c,-.12),.01),box(.60,.60,.024,tone(c,.10),.01).at(0,.07,0),torus(.18,.022,'e#7fe8ff',24,5).rot('x',90).at(0,.37,.014),puff(starp(.11,.045,4),.02,'e#7fe8ff',.5).at(0,.37,.014)]).at(0,.105,.472).rot('y',a),False) for a in(0,90,180,270)]
@pz('mirror-reflector','光线反射镜','Light Reflector','可旋转的反光镜座')
def _(k): k.add(cyl(.32,.12,'#8f8a80',n=8,b=.02)); k.add(cyl(.10,.35,GD,n=12).at(0,.11,0)); k.part('Mirror',(0,.46,0),join([tube([(-.36,.95,0),(-.36,.60,0),(0,.44,0),(.36,.60,0),(.36,.95,0)],.028,GD,8,20),cyl(.32,.04,GD,n=28,b=.008,base=False).rot('x',90).at(0,.95,0),cyl(.28,.045,'#cfeaf6',n=28,b=0,base=False).rot('x',90).at(0,.95,0),ext([(-.12,-.18),(-.04,-.18),(.14,.18),(.06,.18)],.05,'#f4fcff',0).at(0,.95,0)]),'m')
@pz('light-beam-emitter','光束发射器','Beam Emitter','射出光束的石座')
def _(k): k.add(box(.5,.16,.5,'#8f8a80',.03)); k.add(lathe([(.20,.15),(.14,.30),(.16,.62),(.20,.68),(0,.68)],'#a09a8e',8)); k.add(join([sph(1,'#8f8a80',14,9,(.19,.19,.19)),cyl(.12,.16,GD,n=16,base=False).rot('x',90).at(0,0,.18),cyl(.09,.17,'e#ffe88a',n=16,b=0,base=False).rot('x',90).at(0,0,.185)]).at(0,.82,0)); k.add(cyl(.045,1.8,'e#fff4b8',n=10,b=0,base=False).rot('x',90).at(0,.82,1.15),False)
@pz('rotating-dial-lock','石转盘锁','Stone Dial Lock','三环石转盘锁，每环可转',origin='wall',themes=('关卡','遗迹'))
def _(k): c='#9a948a'; k.add(disc(.72,.12,tone(c,-.12),36,.02).at(0,0,.06)); g=np.random.default_rng(2); [k.part(f'Ring_{i+1}',(0,0,.12),join([disc(r,.06+.03*i,tone(c,.05*i),36,.01).at(0,0,.13+.015*i)]+[join([box(.05,.10,.012,'e#ffc86a' if q==0 else '#5a554c',.004),box(.10 if q%2 else .02,.02,.012,'e#ffc86a' if q==0 else '#5a554c',0).at(0,.04,0)]).at(0,r-.17,.165+.03*i).rot('z',q*45+off) for q in range(8)]),f'r{i}') for i,(r,off) in enumerate(((.64,0),(.45,22),(.26,45)))]; k.add(gem(.07,'#e0304e').rot('x',90).at(0,0,.25),False)
@pz('floor-switch-colors','四色地砖机关','Color Floor Tiles','四色发光地砖')
def _(k): k.add(box(1.7,.08,1.7,IR,.02)); [k.part(n,(x,.08,z),join([box(.74,.06,.74,'e'+c,.02).at(x,.07,z),box(.50,.064,.50,'e'+tone(c,.35),.0).at(x,.07,z)]),n) for x,z,c,n in((-.4,-.4,'#ff6a6a','Tile_Red'),(.4,-.4,'#ffd84a','Tile_Yellow'),(-.4,.4,'#6ad86a','Tile_Green'),(.4,.4,'#6ab0ff','Tile_Blue'))]
@pz('rune-pillar-puzzle','符文柱','Rune Pillar','三段可转的符文柱',themes=('关卡','遗迹'))
def _(k):
    c='#8f8a80'; k.add(box(.72,.14,.72,c,.03)); SY=[lambda:ext(starp(.13,.055,4),.02,'e#7fe8ff',0),lambda:torus(.11,.024,'e#7fe8ff',20,5).rot('x',90),lambda:ext([(-.12,-.09),(.12,-.09),(0,.13)],.02,'e#7fe8ff',0),lambda:join([box(.05,.24,.02,'e#7fe8ff',0,False),box(.20,.05,.02,'e#7fe8ff',0,False)])]
    for i in range(3): y=.14+.47*i; k.part(f'Segment_{i+1}',(0,y,0),join([box(.56,.44,.56,tone(c,(.04,-.05,.08)[i]),.04).at(0,y+.01,0)]+[SY[(q+i)%4]().at(0,y+.23,.285).rot('y',q*90) for q in range(4)]),f's{i}')
    k.add(lathe([(.40,1.55),(.40,1.62),(0,1.92)],c,4).rot('y',45))
@pz('gear-puzzle-wall','齿轮机关墙','Gear Wall','三个咬合齿轮，都能转',origin='wall',themes=('关卡','机械'))
def _(k):
    def gr(r,n,c): return join([ext([(q*math.cos(TAU*(i+o)/n),q*math.sin(TAU*(i+o)/n)) for i in range(n) for q,o in((r*.86,-.32),(r,-.18),(r,.18),(r*.86,.32))],.09,c,.006),torus(r*.55,r*.04,tone(c,-.2),22,5).rot('x',90).at(0,0,.045),cyl(r*.18,.14,IR,n=12,base=False).rot('x',90)])
    k.add(box(1.8,1.3,.08,'#6a5a4a',.02).at(0,-.65,0)); [k.part(f'Gear_{i+1}',(x,y,.10),gr(r,n,c).rot('z',a).at(x,y,.10),f'g{i}') for i,(x,y,r,n,c,a) in enumerate(((-.42,-.10,.42,16,'#c8903f',0),(.25,.22,.33,12,GY,8),(.48,-.36,.30,11,'#a8663a',5)))]
@pz('cage-elevator','升降梯笼','Cage Elevator','木制升降梯，轿厢可上下',themes=('关卡','矿洞'),maxh=12)
def _(k): [k.add(box(.12,3.6,.12,WD,.01).at(sx*.75,0,sz*.75),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; [k.add(box(1.62,.12,.12,WD,.01).at(0,3.5,s*.75),'t') for s in(-1,1)]; [k.add(box(.12,.12,1.62,WD,.01).at(s*.75,3.5,0),'t') for s in(-1,1)]; k.add(cyl(.16,.10,IR,n=18,base=False).rot('z',90).at(0,3.42,0),False); k.add(box(.10,.10,1.5,WD,0).at(0,3.52,0),False); k.part('Car',(0,.1,0),join([box(1.2/6*.97,.07,1.2,tone(WL,(-.06,.06)[i%2]),.005).at(-.5+.2*i,.10,0) for i in range(6)]+[box(.07,1.7,.07,WL,.005).at(sx*.56,.15,sz*.56) for sx in(-1,1) for sz in(-1,1)]+[box(1.2,.07,1.2,WL,.01).at(0,1.82,0)]+[box(1.12,.05,.05,WL,0).at(0,.95,s*.56) for s in(-1,1)]+[box(.05,.05,1.12,WL,0).at(-.56,.95,0)]+[tube([(0,1.88,0),(0,3.42,.0)],.018,'#c9a872',5)]),'c')
# 收集物
@co('puzzle-piece-gold','金拼图块','Golden Puzzle Piece','金色拼图块收集物',origin='center')
def _(k):
    s=.11; E=lambda g:[(-.5,0),(-.12,0),(-.17,.10*g),(-.10,.22*g),(.10,.22*g),(.17,.10*g),(.12,0)]; P=[]
    for q,g in enumerate((1,-1,1,-1)):
        for x,y in E(g): X,Y=x,-.5-y; a=q*PI/2; P.append(((X*math.cos(a)-Y*math.sin(a))*s,(X*math.sin(a)+Y*math.cos(a))*s))
    k.add(ext(P,.03,GD,.006))
@co('ticket-gold','金色门票','Golden Ticket','金色门票',origin='center')
def _(k): w,h=.13,.065; P=[(-w,-h),(w,-h)]+[(w-.022*math.cos(a),.022*math.sin(a)) for a in np.linspace(-PI/2,PI/2,7)]+[(w,h),(-w,h)]+[(-w+.022*math.cos(a),.022*math.sin(a)) for a in np.linspace(PI/2,-PI/2,7)]; k.add(ext(P,.010,GD,.002)); k.add(box(.17,.095,.012,'#ffdc7a',.002,False),False); [k.add(puff(starp(.032,.014),.006,OR,.5).at(0,0,s*.007),False) for s in(-1,1)]; [k.add(box(.003,.10,.0125,GO,0,False).at(s*.092,0,0),False) for s in(-1,1)]
@co('feather-golden','金羽毛','Golden Feather','发光金羽毛',origin='center')
def _(k): k.add(tube([(0,-.17,0),(.01,-.05,0),(0,.08,0),(-.03,.17,0)],[.006,.005,.004,.001],GO,6,14)); L=[(-.012,-.09),(.052,-.05),(.066,.03),(.046,.11),(-.03,.175),(-.060,.10),(-.058,.0),(-.044,-.06)]; k.add(ext(L,.008,GD,.002)); [k.add(box(.05,.004,.010,GO,0,False).rot('z',s*38).at(s*.026,-.045+.036*i,0),False) for s in(-1,1) for i in range(5)]
@co('music-disc','唱片','Vinyl Record','黑胶唱片',origin='center')
def _(k): k.add(disc(.15,.006,DK,40,.001)); [k.add(torus(r,.0008,'#4a505c',36,4).rot('x',90).at(0,0,s*.003),False) for r in(.075,.095,.115,.135) for s in(-1,1)]; k.add(disc(.052,.0075,OR,24),False); k.add(disc(.030,.0080,YL,20),False); k.add(disc(.006,.0090,DK,10),False)
@co('energy-drink-can','能量罐','Energy Can','加速用的能量罐')
def _(k): k.add(lathe([(.024,0),(.030,.006),(.030,.13),(.024,.142),(.024,.146),(0,.144)],SL,22)); k.add(lathe([(.0304,.012),(.0304,.124)],'#8fe04a',22),False); k.add(ext([(.012,.035),(-.022,-.006),(-.004,-.006),(-.012,-.035),(.022,.006),(.004,.006)],.004,DK,0).at(0,.068,.031),False); k.add(torus(.007,.0018,GY,10,4).at(0,.1465,.006),False)
@co('magnet-pickup','吸金磁铁','Coin Magnet','吸金币的磁铁道具',origin='center')
def _(k): A=np.linspace(0,PI,13); k.add(tube([(-.075,-.10,0),(-.075,-.03,0)]+[(.075*-math.cos(a),.02+.075*math.sin(a),0) for a in A]+[(.075,-.03,0),(.075,-.10,0)],.030,RD,12,40)); [k.add(cyl(.031,.045,SL,n=14,b=.004,base=False).at(s*.075,-.085,0),False) for s in(-1,1)]; [k.add(join([box(.006,.028,.006,YL,0,False).rot('z',s*25),box(.006,.028,.006,YL,0,False).rot('z',s*-25).at(s*.010,-.022,0)]).at(s*.118,-.125,0),False) for s in(-1,1)]; k.add(coin1(.025).rot('x',90).at(0,-.15,0),False)
@co('time-bonus-clock','加时时钟','Time Bonus','带发光圈的加时时钟',origin='center')
def _(k): k.add(disc(.105,.035,BL,32,.008)); k.add(disc(.086,.038,WH,28),False); [k.add(box(.006,.016,.002,DK,0).at(0,.062,.020).rot('z',a),False) for a in range(0,360,30)]; k.add(box(.009,.055,.003,DK,0).at(0,0,.021),False); k.add(box(.009,.042,.003,RD,0).rot('z',-60).at(0,0,.0225),False); k.add(sph(.009,DK,7,5).at(0,0,.021),False); [k.add(join([cyl(.026,.018,GD,n=12,b=.004)]).rot('z',s*-32).at(s*.062,.092,0),False) for s in(-1,1)]; k.add(text('+',.05,'e#8affb0',.22).at(.085,-.075,.030),False)
# 特效
@fx('explosion-cartoon','爆炸特效','Cartoon Explosion','卡通爆炸造型',origin='center')
def _(k): g=np.random.default_rng(3); [k.add(blob(r,c,i,(1,1,1),.12,5,2).at(*p),f'b' if i<5 else False) for i,(r,c,p) in enumerate([(.30,'e#ffb03a',(0,0,0))]+[(g.uniform(.14,.22),('e#ff7a2a','e#ffc84a','e#ff9a3a')[i%3],tuple(V(*q)*.30)) for i,q in enumerate(((1,0,0),(-1,.1,.1),(0,1,0),(.1,-1,0),(.6,.6,.5),(-.6,.6,.5),(.6,-.6,.4),(-.6,-.5,.4),(0,0,.9),(.2,.2,-.9)))])]; [k.add(lathe([(.045,.30),(0,.62)],'e#ffe88a',6).rot('x',a).rot('y',b),False) for a,b in((20,0),(80,60),(80,140),(100,220),(75,300),(150,40),(40,190))]; [k.add(blob(.10,'#5a5460',i,(1,.9,1),.12,8,1).at(.42*math.sin(a),.12*math.cos(a*3),.42*math.cos(a)),False) for i,a in enumerate(np.arange(6)*TAU/6+.3)]
@fx('tornado','龙卷风特效','Tornado','旋转龙卷风造型')
def _(k): [k.add(torus(.06+.050*i**1.12,.030+.006*i,('#c8d4dc','#dfe8ee')[i%2],26,6,.7).rot('z',(-6,5,-4,7,-5,4,-6,5)[i%8]).at(.05*math.sin(i*1.1),.06+.17*i,.05*math.cos(i*1.1)),'t' if i in(0,3,6,9) else False) for i in range(10)]; g=np.random.default_rng(4); [k.add(rock(.045,'#8a7a68',i%5).at((.14+.06*i)*math.sin(i*1.9),.15+.14*i,(.14+.06*i)*math.cos(i*1.9)),False) for i in range(10)]
@fx('shield-bubble','护盾泡泡','Shield Bubble','半透明六角护盾球',origin='center')
def _(k): k.add(sph(.55,'g#8ad8ff',28,20)); g=[(math.acos(1-2*(i+.5)/40),i*2.39996) for i in range(40)]; [k.add(torus(.082,.006,'e#c8f2ff',6,4).at(0,.553,0).rot('x',math.degrees(a)).rot('y',math.degrees(b)),False) for a,b in g]
@fx('heal-aura','治疗光环','Heal Aura','上升的绿色十字光环')
def _(k): [k.add(torus(r,.018,'e#8affa0',36,4,.4).at(0,y,0),False if y else 'r') for r,y in((.55,.02),(.42,.03))]; cr=lambda s:join([box(s,s*.32,s*.32,'e#a8ffb8',.0,False),box(s*.32,s,s*.32,'e#a8ffb8',0,False)]); [k.add(cr(s).at(.45*math.sin(a),y,.45*math.cos(a)),False) for a,y,s in((0,.35,.12),(1.3,.65,.10),(2.5,.45,.13),(3.8,.85,.09),(5.0,.55,.11),(.7,1.05,.08),(3.1,1.2,.07))]; k.h['r']=[cyl(.56,.04,WH,n=16).v]
@fx('slash-arc','刀光','Slash Arc','月牙形刀光',origin='center')
def _(k): A=np.linspace(-1.15,1.15,17); O=[(.62*math.cos(a),.62*math.sin(a)) for a in A]; I=[((.62-.17*math.cos(a/1.15*PI/2))*math.cos(a),(.62-.17*math.cos(a/1.15*PI/2))*math.sin(a)) for a in A[::-1]]; k.add(ext(O+I[1:-1],.02,'e#a8e4ff',0),None); O2=[(.60*math.cos(a),.60*math.sin(a)) for a in A*.9]; I2=[((.60-.08*math.cos(a/1.15*PI/2))*math.cos(a*.9),(.60-.08*math.cos(a/1.15*PI/2))*math.sin(a*.9)) for a in A[::-1]]; k.add(ext(O2+I2[1:-1],.026,'e#ffffff',0),False)
@fx('footstep-dust','脚步尘土','Footstep Dust','跑步扬起的尘土团')
def _(k): [k.add(blob(r,('#e0d4c0','#d0c2aa','#ece2d0')[i%3],i,(1.1,.8,1),.10,7,2).at(x,y,z),'d' if i<3 else False) for i,(x,y,z,r) in enumerate(((0,.06,0,.10),(-.14,.10,.03,.08),(.10,.05,.06,.07),(-.24,.17,-.02,.055),(-.10,.18,.0,.05),(-.33,.25,.02,.035)))]
@fx('rainbow-arch','彩虹','Rainbow Arch','两朵云托着的彩虹',themes=('关卡','童话'))
def _(k): C=('#e8504a','#f28a3a','#f7cf4a','#6abf5a','#4fa8d8','#6a6ad0','#a86ac8'); [k.add(tube([((1.5-.09*i)*math.cos(a),(1.5-.09*i)*math.sin(a),0) for a in np.linspace(0,PI,17)],.048,c,7,44),False) for i,c in enumerate(C)]; [k.h.__setitem__(f'a{i}',[np.array([(q*math.cos(a),q*math.sin(a),z) for a in(PI*i/6,PI*(i+1)/6) for q in(.92,1.55) for z in(-.05,.05)])]) for i in range(6)]; [k.add(blob(r,WH,i,(1.1,.8,1),.06,4,2).at(s*1.23+x,y,z),f'c{s}') for s in(-1,1) for i,(x,y,z,r) in enumerate(((0,.18,0,.28),(.26,.13,.06,.20),(-.26,.13,.04,.21),(.05,.15,.18,.20)))]
