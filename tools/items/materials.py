"""RPG 材料、资源图标、标记、符号特效"""
from kit import *
from weapons import crystal
from furniture import flame,soft
from plants import blob,flower,GR,GL,SO,SN,ore
from pickups import coin1,starp,heartp,puff,gem,bottle
from vehicles import side
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0'
def ma(*a,**k): return item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('材料','奇幻'))|k))
def mk(*a,**k): return item(*a[:3],'props',a[3],**(dict(themes=('标记','关卡'),origin='center')|k))
def ingot(c,w=.17,h=.045,d=.075): v=[(sx*w/2*(1 if y==0 else .80),y*h,sz*d/2*(1 if y==0 else .72)) for y in(0,1) for sx in(-1,1) for sz in(-1,1)]; return outward(M(v,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],c))+box(w*.40,.004,d*.30,tone(c,-.14),0).at(0,h-.001,0)
def logm(L,r,c='#7a5238'): return join([cyl(r,L,c,n=12,b=.003,base=False),cyl(r*.88,L+.003,'#dcb27a',n=12,b=0,base=False),torus(r*.52,r*.06,'#b5824f',12,4,.4).at(0,L/2+.001,0),torus(r*.52,r*.06,'#b5824f',12,4,.4).at(0,-L/2-.001,0)])
# —— 矿和锭
for id,zh,en,c in(('copper','铜','Copper','#c8764a'),('iron','铁','Iron','#a8b0b8'),('silver','银','Silver','#dfe6ee'),('gold','金','Gold','#f0b83a'),('mithril','秘银','Mithril','#7fc8d8'),('obsidian','黑曜','Obsidian','#4a4060')):
    @ma(f'ingot-{id}',f'{zh}锭',f'{en} Ingot',f'单块{zh}锭')
    def _(k,c=c): k.add(ingot(c))
    @ma(f'ore-{id}',f'{zh}矿石',f'{en} Ore',f'含{zh}的矿石，可采集')
    def _(k,c=c,s=len(id)): k.add(rock(.10,'#8a8f94',s).at(0,.075,0)); g=np.random.default_rng(s); [k.add(rock(.030,c,i+s).at(.088*math.cos(e)*math.sin(a),.078+.082*math.sin(e),.088*math.cos(e)*math.cos(a)),False) for i,(a,e) in enumerate(zip(np.arange(9)*2.4,g.uniform(-.2,1.3,9)))]
@ma('ingot-stack','金锭堆','Gold Ingot Stack','金字塔形的金锭堆')
def _(k): [k.add(ingot(GD).at((i-(n-1)/2)*.18,y*.046,0),'p') for y,n in enumerate((3,2,1)) for i in range(n)]; [k.add(ingot(GD).at((i-(n-1)/2)*.18,y*.046,-.085),'p') for y,n in enumerate((3,2)) for i in range(n)]
@ma('log-single','原木','Log','单根原木')
def _(k): k.add(logm(.60,.075).rot('z',90).at(0,.075,0)); k.add(cyl(.022,.07,'#7a5238',n=8).rot('x',38).at(.12,.13,.03),False)
@ma('log-pile','原木堆','Log Pile','六根堆起来的原木')
def _(k): [k.add(logm(.9,.09).rot('x',90).at((i-(n-1)/2)*.185,.09+y*.158,.02*((i+y)%2)),'p') for y,n in enumerate((3,2,1)) for i in range(n)]
@ma('planks-stack','木板堆','Plank Stack','码好的木板')
def _(k): [k.add(box(.16,.030,1.0,(WL,tone(WL,-.09),tone(WL,.05))[(i+j)%3],.003).rot('y',(i*3+j)%3-1).at(-.17+i*.17,.05+j*.033,0),'p') for i in range(3) for j in range(4)]; [k.add(box(.56,.05,.06,WD,.004).at(0,0,z),False) for z in(-.35,.35)]
@ma('stone-blocks','石砖堆','Stone Blocks','切好的石砖')
def _(k): g=np.random.default_rng(1); [k.add(box(.22,.12,.14,tone('#a8a59c',g.uniform(-.1,.1)),.010).at(x,y,z)) for x,y,z in((-.24,0,0),(0,0,.01),(.24,0,0),(-.12,.12,0),(.12,.12,.01),(0,0,.16),(.01,.24,0))]
@ma('clay-bricks','红砖堆','Clay Bricks','一摞红砖')
def _(k): g=np.random.default_rng(2); [k.add(box(.20,.055,.095,tone('#c0603f',g.uniform(-.12,.10)),.004).rot('y',90*(j%2)).at(*(((i-1)*.105,j*.057,0) if j%2 else (0,j*.057,(i-1)*.105))),'p') for j in range(6) for i in range(3)]; k.add(box(.20,.055,.095,'#c0603f',.004).rot('y',24).at(.30,0,.06))
@ma('coal-pile','煤堆','Coal','黑煤块')
def _(k): [k.add(rock(r,('#33363e','#434752')[i%2],i).at(x,r*.7+y,z)) for i,(x,y,z,r) in enumerate(((0,0,0,.075),(.10,0,.03,.06),(-.10,0,.02,.065),(.02,0,.11,.055),(-.02,0,-.10,.06),(.02,.08,.01,.055)))]
@ma('leather-hide','皮革','Leather Hide','摊开的整张兽皮')
def _(k): P=[(-.10,.30),(.10,.30),(.13,.22),(.30,.26),(.34,.16),(.20,.08),(.19,-.10),(.32,-.20),(.26,-.30),(.12,-.24),(.05,-.34),(-.05,-.34),(-.12,-.24),(-.26,-.30),(-.32,-.20),(-.19,-.10),(-.20,.08),(-.34,.16),(-.30,.26),(-.13,.22)][::-1]; k.add(ext(P,.010,'#a8703f',.002).rot('x',-90).at(0,.006,0).warp(lambda v:v+np.c_[0*v[:,0],.018*np.abs(np.sin(v[:,0]*7+v[:,2]*5)),0*v[:,0]])); k.add(ext([(x*.72,y*.76) for x,y in P],.012,'#d9ab78',0).rot('x',-90).at(0,.007,0).warp(lambda v:v+np.c_[0*v[:,0],.018*np.abs(np.sin(v[:,0]*7+v[:,2]*5)),0*v[:,0]]),False)
@ma('leather-roll','皮卷','Leather Roll','三卷扎好的皮革')
def _(k): [k.add(join([cyl(.055,.34,c,n=18,b=.003,base=False),torus(.030,.004,tone(c,-.25),14,4).at(0,.171,0),torus(.057,.005,WK,18,5).at(0,.08,0),torus(.057,.005,WK,18,5).at(0,-.08,0)]).rot('z',90).at(0,y,z)) for y,z,c in((.055,-.058,'#a8703f'),(.055,.058,'#8a5532'),(.153,0,'#c08a52'))]
@ma('cloth-bolts','布匹','Cloth Bolts','三匹彩色布料')
def _(k): [k.add(join([box(.40,.075,.13,c,.030),box(.41,.02,.10,tone(c,.14),.006).at(0,.028,.055)]).rot('y',a).at(0,y,z)) for c,y,z,a in((RD,0,-.07,2),(BL,0,.08,-3),(YL,.077,0,6))]
@ma('thread-spools','线轴','Thread Spools','四个彩色线轴')
def _(k): [k.add(join([cyl(.028,.006,WL,n=16),cyl(.028,.006,WL,n=16).at(0,.054,0),cyl(.024,.048,c,n=16,b=.004).at(0,.006,0)]+[torus(.0243,.0010,tone(c,-.18),16,4).at(0,.014+i*.008,0) for i in range(5)]).at(x,0,z)) for x,z,c in((-.04,0,RD),(.03,.03,BL),(.04,-.04,GN),(-.02,.07,YL))]
@ma('feathers','羽毛','Feathers','几根彩色羽毛')
def _(k): [k.add(join([leaf(.22,.05,c,.12,.12,8,.45),tube([(0,.002,-.04),(0,.004,.10),(0,.020,.20)],[.0022,.002,.0008],WH,5,10)]).rot('y',a).at(x,.008+.006*i,z),'f' if i%2 else False) for i,(x,z,a,c) in enumerate(((-.05,-.05,20,'#dfe8f2'),(.04,-.08,-25,'#5f8fc0'),(.0,-.02,60,'#c84a4a'),(-.02,-.10,-5,'#8a6a4a')))]; k.h['b']=[box(.30,.03,.30,WH,0).v]
@ma('bones-pile','骨头','Bones','两根交叉的大骨头')
def _(k): c='#ece4d0'; B=join([cyl(.020,.30,c,n=10,base=False)]+[sph(.030,c,10,7).at(sx*.018,sy*.155,0) for sx in(-1,1) for sy in(-1,1)]).rot('z',90); k.add(B.rot('y',28).at(0,.030,0)); k.add(B.rot('y',-32).at(0,.070,.01))
@ma('monster-fang','怪物獠牙','Monster Fang','一颗弯獠牙')
def _(k): k.add(tube([(0,0,0),(.01,.07,0),(.045,.13,0),(.095,.165,0)],[.030,.027,.017,.001],'#f0e6cc',14,20)); k.add(torus(.030,.005,'#b89a78',16,5).at(0,.012,0),False)
@ma('dragon-scale','龙鳞片','Dragon Scale','红色大龙鳞',origin='center')
def _(k): k.add(ext([(-.07,.06),(-.045,-.05),(0,-.11),(.045,-.05),(.07,.06),(.03,.095),(-.03,.095)],.020,'#c8402f',.006)); k.add(ext([(-.045,.045),(-.028,-.03),(0,-.07),(.028,-.03),(.045,.045),(.018,.068),(-.018,.068)],.026,'#e86a48',.004),False)
@ma('slime-gel','史莱姆凝胶','Slime Gel','一团半透明凝胶')
def _(k): k.add(lathe([(0,0),(.085,.0),(.095,.02),(.070,.065),(.030,.090),(0,.093)],'g#7fe07a',22)); k.add(sph(.030,'#4fb04a',12,8).at(.01,.035,0),False); k.add(sph(1,WH,8,5,(.012,.016,.006)).at(-.035,.066,.048),False)
@ma('magic-dust','魔法粉末','Magic Dust','小碗里发光的粉末')
def _(k): k.add(lathe([(.035,0),(.04,.005),(.070,.040),(.066,.040),(0,.02)],WD,18)); k.add(blob(.058,'e#c89aff',2,(1,.45,1),.06,8,2).at(0,.038,0),False); [k.add(ext(starp(.010,.004,4),.004,'e#f0dcff',0).at(x,y,z),False) for x,y,z in((.04,.10,.02),(-.03,.12,.03),(.0,.15,-.02),(-.05,.08,-.01))]
@ma('herb-bundle','草药束','Herb Bundle','扎好的绿色草药')
def _(k): [k.add(join([tube([(0,0,0),(0,.10,0),(0,.20,0)],[.004,.004,.002],'#6f9f45',5,6)]+[leaf(.075,.030,(GR,GL)[q%2],.2,.2,4).rot('x',-40).rot('y',q*140).at(0,.09+q*.03,0) for q in range(4)]).rot('z',a).rot('y',b),'h') for a,b in((0,0),(12,40),(12,160),(12,280),(6,100))]; k.add(torus(.016,.005,'#d9c49a',12,5).at(0,.045,0),False); [k.add(flower(.020,PU,n=5).at(x,.215,z),False) for x,z in((0,0),(.04,.02),(-.03,-.03))]
for id,zh,en,c,d in(('blue','蓝色草药','Blue Herb','#5f8fe0','恢复魔力用的蓝花草药'),('red','红色草药','Red Herb','#e0504a','恢复生命用的红花草药')):
    @ma(f'herb-{id}',zh,en,d+'，可采集',cat='nature',themes=('材料','自然'))
    def _(k,c=c): [k.add(leaf(.17,.065,(GR,'#5f9f45')[i%2],.4,.2,5,.45).rot('x',-32).rot('y',i*52).at(0,.01,0),False) for i in range(7)]; [k.add(join([tube([(0,0,0),(.01,.12,0),(0,h,0)],[.005,.004,.003],'#6f9f45',5,8),flower(.040,c,YL,6).at(0,h,0)]).rot('z',a).rot('y',b),False) for h,a,b in((.24,0,0),(.19,16,30),(.18,18,170),(.16,20,280))]; k.h['h']=[cyl(.12,.26,GR,n=8).v]
@ma('mushroom-glow','发光蘑菇','Glowing Mushrooms','夜里发光的蓝蘑菇，可采集',cat='nature',themes=('材料','自然'))
def _(k): [k.add(join([tube([(0,0,0),(.01,h*.5,0),(0,h,0)],[r*.32,r*.24,r*.26],'#e6e0f0',9,10),lathe([(r*.3,h-.004),(r,h-.010),(r*.92,h+r*.30),(r*.5,h+r*.62),(0,h+r*.70)],'e#6fc8ff',16)]+[sph(1,'e#d8f4ff',7,5,(r*.16,r*.07,r*.16)).at(r*.55*math.sin(q),h+r*.50,r*.55*math.cos(q)) for q in(.4,2.4,4.4)]).at(x,0,z)) for x,z,h,r in((0,0,.16,.07),(.08,.05,.10,.048),(-.07,.05,.08,.040),(-.02,-.08,.12,.045))]
@ma('honeycomb','蜂巢','Honeycomb','滴着蜂蜜的蜂巢')
def _(k): R=.032; [k.add(join([ext([(R*.98*math.cos(a),R*.98*math.sin(a)) for a in np.arange(6)*TAU/6],.045,'#e8a83a',.003),ext([(R*.68*math.cos(a),R*.68*math.sin(a)) for a in np.arange(6)*TAU/6],.047,'#b8701f' if (i+j)%3 else '#f7c85a',0)]).at(R*1.5*i,R*math.sqrt(3)*(j+.5*(i%2))+.04,0),'h') for i in range(-2,3) for j in range(0,4) if abs(i)<2 or 0<j<3+(-1 if 0 else 0)]; [k.add(tube([(x,.03,.022),(x,-.0,.024)],[.007,.009],'#f7b52e',7,6),False) for x in(-.03,.05)]
@ma('spider-silk','蛛丝团','Spider Silk','一团白色蛛丝')
def _(k): k.add(sph(.055,WH,16,11).at(0,.055,0)); g=np.random.default_rng(1); [k.add(torus(.0555,.0022,('#ffffff','#dcd8d0')[i%2],26,4).rot('x',g.uniform(0,180)).rot('y',g.uniform(0,180)).at(0,.055,0),False) for i in range(14)]
@ma('eyeball-jar','眼球标本','Eyeball Jar','泡着眼球的玻璃罐')
def _(k): k.add(lathe([(.045,0),(.052,.008),(.052,.11),(.040,.125),(.040,.135)],'g#cfeee0',20)); k.add(cyl(.045,.018,WL,n=18).at(0,.133,0)); k.add(join([sph(.028,WH,16,11),sph(1,'#5fa84a',12,7,(.015,.015,.006)).at(0,0,.024),sph(1,DK,10,6,(.007,.007,.004)).at(0,0,.029),tube([(0,0,-.024),(.008,-.015,-.035),(0,-.030,-.032)],.004,'#c84a5a',6,8)]).at(0,.058,0),False)
@ma('tool-pickaxe','镐','Pickaxe','采矿用的铁镐',origin='grip',themes=('材料','工具'))
def _(k): k.add(lathe([(.016,-.30),(.018,-.28),(.014,.0),(.016,.42)],WL,11)); k.add(tube([(-.24,.33,0),(-.12,.40,0),(0,.42,0),(.12,.40,0),(.24,.33,0)],[.003,.017,.024,.017,.003],SD,8,26)); k.add(box(.05,.05,.05,IR,.008,False).at(0,.42,0),False)
@ma('tool-axe-wood','伐木斧','Woodcutting Axe','砍树用的斧头',origin='grip',themes=('材料','工具'))
def _(k): from weapons import axehead; k.add(tube([(.014,-.32,0),(0,-.10,0),(.006,.18,0),(0,.42,0)],[.019,.015,.015,.017],WL,10,16)); axehead(k,.36,1.15,.13,.08,SD,.030,-.024)
@ma('tool-hoe','锄头','Hoe','翻地用的锄头',origin='grip',themes=('农场','工具'))
def _(k): k.add(cyl(.015,1.15,WL,n=10,b=.003).at(0,-.55,0)); k.add(ext([(-.075,0),(.075,0),(.085,.17),(-.085,.17)],.010,SD,.002).rot('x',70).at(0,.585,.0)); k.add(cyl(.022,.05,IR,n=10).at(0,.56,0),False)
@ma('tool-sickle','小镰刀','Sickle','收割用的小镰刀',origin='grip',themes=('农场','工具'))
def _(k): k.add(lathe([(.012,-.07),(.016,-.06),(.013,.05)],WL,11)); k.add(tube([(0,.04,0),(.02,.12,0),(.10,.20,0),(.20,.18,0),(.24,.10,0)],[.008,.012,.015,.012,.001],ST,8,24,flat=.3))
@ma('tool-butterfly-net','捕虫网','Butterfly Net','抓昆虫的网兜',origin='grip',themes=('户外','工具'),q=.0012)
def _(k): k.add(cyl(.011,.85,WL,n=9,b=.002).at(0,-.30,0)); k.add(torus(.15,.006,SL,28,6).rot('x',90).at(0,.70,0),'h'); [k.add(tube([(.15*math.cos(a),.70+.15*math.sin(a),0),(.13*math.cos(a),.69+.13*math.sin(a),-.12),(.05*math.cos(a),.62+.05*math.sin(a),-.30),(0,.58,-.36)],.0016,WH,4,10,cap=False),False) for a in np.arange(18)*TAU/18]; [k.add(tube([(r*math.cos(a),y+r*math.sin(a),z) for a in np.linspace(0,TAU,19)],.0016,WH,4,20,cap=False),False) for r,y,z in((.142,.697,-.06),(.128,.688,-.125),(.100,.665,-.19),(.070,.638,-.255),(.035,.605,-.31))]
@ma('fish-catch','渔获','Fish Catch','串在绳上的三条鱼',origin='hang',themes=('材料','食物'))
def _(k): k.add(tube([(0,0,0),(0,-.10,0)],.004,'#d9c49a',5),False); k.add(torus(.022,.004,'#d9c49a',14,5).rot('x',90).at(0,-.115,0),False); [k.add(join([sph(1,c,16,10,(.030,.095,.014)).at(0,-.115,0),ext([(0,-.20),(-.030,-.245),(0,-.232),(.030,-.245)],.005,tone(c,-.15),.001),cyl(.0065,.003,WH,n=9,b=0,base=False).rot('x',90).at(.004,-.055,.0125),cyl(.0035,.004,DK,n=7,b=0,base=False).rot('x',90).at(.004,-.055,.0130)]).rot('z',a).rot('y',b).at(0,-.115,0)) for a,b,c in((0,0,'#7fa8b8'),(24,20,'#c98a5a'),(-24,-20,'#8fb07a'))]
@ma('blueprint','设计图','Blueprint','蓝底白线的图纸',themes=('材料','工具'))
def _(k): k.add(box(.34,.003,.24,'#2f5f9a',0).at(.01,.002,0)); k.add(cyl(.016,.24,'#2f5f9a',n=14,base=False).rot('x',90).at(-.165,.016,0),'r'); [k.add(box(.30,.0005,.0012,'#6f9fd0',0).at(.02,.0052,-.10+i*.025),False) for i in range(9)]; [k.add(box(.0012,.0005,.21,'#6f9fd0',0).at(-.12+i*.028,.0052,0),False) for i in range(11)]; [k.add(torus(r,.0016,WH,24,4,.5).at(-.03,.006,0),False) for r in(.055,.022)]; [k.add(box(.010,.0012,.018,WH,0).at(-.03+.063*math.sin(a),.006,.063*math.cos(a)).rot('y',0),False) for a in np.arange(8)*TAU/8]; [k.add(box(.075,.0012,.003,WH,0).at(.10,.006,-.06+i*.02),False) for i in range(5)]
@ma('parts-bolts','螺丝螺母','Nuts & Bolts','几颗螺丝和螺母',themes=('材料','工业'))
def _(k): B=join([cyl(.016,.012,SD,n=6),cyl(.008,.055,SL,n=10).at(0,.012,0)]+[torus(.008,.0014,SD,10,4).at(0,.020+i*.006,0) for i in range(7)]); k.add(B.at(-.05,0,0)); k.add(B.rot('z',90).rot('y',30).at(.05,.014,.03)); N=rim_(.017,.008,.014,SL); [k.add(N.at(x,0,z)) for x,z in((.0,.045),(.045,-.035),(-.012,-.040))]
def rim_(ro,ri,h,c): return join([ext([(ro*math.cos(a),ro*math.sin(a)) for a in np.arange(6)*TAU/6],h,c,.0015).rot('x',-90).at(0,h/2,0),cyl(ri,.001,'#2a2f38',n=12,b=0).at(0,h,0)])
@ma('gears-loose','散落齿轮','Loose Gears','三个大小不一的齿轮',themes=('材料','机关'))
def _(k):
    def gear(r,n,w,c): m=r*.14; P=[]; [P.extend([(R*math.cos(TAU*(i+o)/n),R*math.sin(TAU*(i+o)/n)) for R,o in((r-m,-.27),(r+m,-.14),(r+m,.14),(r-m,.27))]) for i in range(n)]; return join([ext(P,w,c,.002).rot('x',-90),cyl(r*.34,w*1.3,tone(c,-.18),n=14,base=False),cyl(r*.16,w*1.35,DK,n=10,b=0,base=False)])
    k.add(gear(.085,14,.022,GD).at(-.04,.013,0)); k.add(gear(.055,10,.020,SD).at(.10,.012,.03)); k.add(gear(.040,9,.018,'#b5703a').rot('z',24).at(.02,.040,.05))
@ma('supply-crate-military','补给箱','Supply Crate','绿色军用补给箱',themes=('军事','容器'))
def _(k): c='#6f7f4a'; k.add(box(.80,.34,.42,c,.012)); k.add(box(.82,.07,.44,tone(c,-.1),.01).at(0,.31,0),False); [k.add(box(.05,.40,.45,tone(c,-.18),.006).at(x,-.0,0),False) for x in(-.30,.30)]; [k.add(tube([(s*.40,.18,-.07),(s*.44,.16,-.05),(s*.44,.16,.05),(s*.40,.18,.07)],.010,DK,6,10),False) for s in(-1,1)]; [k.add(box(.05,.07,.02,SD,.004).at(x,.28,.225),False) for x in(-.16,.16)]; k.add(ext(starp(.075,.033),.008,WH,0).at(0,.15,.214),False)
@ma('ammo-box','弹药箱','Ammo Box','装着子弹的弹药箱',themes=('军事','容器'))
def _(k): c='#5f6f45'; k.add(box(.30,.18,.15,c,.008)); k.add(box(.27,.01,.12,DK,0).at(0,.176,0),False); [k.add(join([cyl(.009,.05,GD,n=9),lathe([(.009,.05),(.007,.062),(0,.074)],'#b5703a',9)]).at(-.11+i*.0244,.165,-.035+j*.035),False) for i in range(10) for j in range(3)]; k.add(join([box(.31,.035,.16,tone(c,-.08),.006),box(.02,.02,.10,SD,.004).at(0,.035,0)]).at(0,0,-.08).rot('x',-105).at(0,.19,-.085) if 0 else box(.31,.16,.03,tone(c,-.08),.006).rot('x',-14).at(0,.175,-.09),'l'); k.add(box(.12,.05,.004,YL,0).at(0,.07,.076),False)
# —— 标记、符号
@mk('mark-exclamation','感叹号','Exclamation Mark','任务提示感叹号')
def _(k): k.add(lathe([(0,-.02),(.040,.0),(.075,.24),(.050,.29),(0,.30)],'e#ffd23a',18)); k.add(sph(.048,'e#ffd23a',14,9).at(0,-.10,0))
@mk('mark-question','问号','Question Mark','任务提示问号')
def _(k): k.add(tube([(-.10,.17,0),(-.075,.26,0),(.02,.29,0),(.10,.22,0),(.075,.12,0),(.0,.06,0),(0,-.02,0)],[.034,.036,.037,.037,.036,.034,.032],'e#ffd23a',12,30)); k.add(sph(.042,'e#ffd23a',14,9).at(0,-.11,0))
@mk('mark-check','对勾','Check Mark','完成标记')
def _(k): k.add(ext([(-.20,.02),(-.13,.09),(-.05,.0),(.15,.22),(.22,.15),(-.05,-.14)],.06,'#5fc06a',.012))
@mk('mark-cross','叉','Cross Mark','失败、关闭标记')
def _(k): [k.add(box(.40,.10,.06,'#e0483f',.012,False).rot('z',a),'x') for a in(45,-45)]
@mk('mark-arrow-down','指示箭头','Pointer Arrow','悬在目标上方的箭头')
def _(k): k.add(ext([(-.065,.22),(.065,.22),(.065,.02),(.15,.02),(0,-.18),(-.15,.02),(-.065,.02)][::-1],.09,'e#ffcf3a',.015))
@mk('mark-location','定位标','Location Pin','地图定位标，尖端朝下')
def _(k): k.add(lathe([(0,-.24),(.05,-.12),(.125,.04),(.135,.10),(.110,.18),(.06,.225),(0,.235)],'#e0483f',24)); k.add(sph(.058,WH,16,10).at(0,.10,.092),False); k.add(sph(.058,WH,16,10).at(0,.10,-.092),False)
@mk('mark-target-ring','选中圈','Selection Ring','脚下的选中光圈',origin='base')
def _(k): k.add(torus(.60,.018,'e#7fe8ff',44,6,.6).at(0,.012,0)); [k.add(ext([(-.06,.50),(.06,.50),(0,.40)][::-1],.02,'e#7fe8ff',0).rot('x',90).at(0,.012,0).rot('y',a),False) for a in(0,90,180,270)]
@mk('mark-aoe-circle','范围圈','Area Marker','红色攻击范围提示圈',origin='base')
def _(k): k.add(torus(1.0,.02,'e#ff6a4a',52,5,.5).at(0,.012,0)); k.add(cyl(.98,.006,'g#ff8a6a',n=48,b=0),False); [k.add(ext([(-.05,.66),(.05,.66),(.05,.82),(-.05,.82)],.012,'e#ff6a4a',0).rot('x',90).at(0,.012,0).rot('y',a),False) for a in range(0,360,45)]
@mk('bubble-speech','对话气泡','Speech Bubble','三个点的对话气泡')
def _(k): k.add(box(.52,.34,.07,WH,.030,False).at(0,.04,0)); k.add(ext([(-.14,-.12),(-.02,-.12),(-.17,-.25)][::-1],.05,WH,.006)); [k.add(sph(.032,DK,12,8).at(x,.04,.028),False) for x in(-.13,0,.13)]
@mk('bubble-heart','爱心气泡','Heart Bubble','好感度气泡')
def _(k): k.add(sph(1,WH,22,12,(.22,.20,.045)).at(0,.03,0)); k.add(sph(.030,WH,10,7).at(-.13,-.18,0),False); k.add(sph(.018,WH,8,6).at(-.18,-.235,0),False); k.add(puff(heartp(.115),.11,'#f0506a').at(0,.03,0),False)
@mk('bubble-zzz','睡觉符号','Sleep Symbol','Z Z Z')
def _(k): Z=lambda s:ext([(-.09*s,.09*s),(-.09*s,.055*s),(.035*s,.055*s),(-.09*s,-.06*s),(-.09*s,-.10*s),(.09*s,-.10*s),(.09*s,-.065*s),(-.030*s,-.065*s),(.09*s,.05*s),(.09*s,.09*s)],.035,'#6fa8f0',.004); [k.add(Z(s).rot('z',-8).at(x,y,0)) for s,x,y in((1.0,-.10,-.10),(.75,.08,.08),(.5,.20,.22))]
@mk('anger-mark','生气符号','Anger Symbol','漫画式生气符号')
def _(k): [k.add(tube([(.03,.15,0),(.045,.045,0),(.15,.03,0)],[.012,.026,.012],'#e0403a',9,12).rot('z',a),'m') for a in(0,90,180,270)]
@mk('music-notes','音符','Music Notes','跳动的音符')
def _(k): c='#5f6fe0'; k.add(join([sph(1,c,12,8,(.050,.038,.024)).rot('z',18).at(-.10,-.14,0),sph(1,c,12,8,(.050,.038,.024)).rot('z',18).at(.10,-.10,0),cyl(.010,.28,c,n=8).at(-.058,-.13,0),cyl(.010,.28,c,n=8).at(.142,-.09,0),ext([(-.068,.10),(.152,.14),(.152,.20),(-.068,.16)],.022,c,.002)])); k.add(join([sph(1,PK,10,7,(.034,.026,.017)).rot('z',18).at(.26,.10,0),cyl(.007,.19,PK,n=7).at(.288,.105,0),tube([(.288,.29,0),(.33,.25,0),(.335,.20,0)],[.010,.008,.002],PK,6,8)]))
@mk('impact-star','打击特效','Impact Burst','漫画式打击爆炸星')
def _(k): k.add(ext(starp(.36,.20,9),.03,'e#ff8a2a',0)); k.add(ext(starp(.25,.14,9,PI/2+.2),.05,'e#ffe04a',0),False); k.add(ext(starp(.13,.07,9),.07,'e#fffbe0',0),False)
@mk('smoke-puff','烟雾团','Smoke Puff','卡通烟雾团')
def _(k): [k.add(sph(r,c,14,9).at(x,y,z)) for x,y,z,r,c in((0,0,0,.16,'#e8e6e2'),(.16,.03,.02,.11,'#dcd9d4'),(-.16,.02,.03,.12,'#f2f0ec'),(.06,.13,.0,.11,'#f2f0ec'),(-.08,.12,-.02,.10,'#dcd9d4'),(.07,-.09,.05,.10,'#f2f0ec'),(-.07,-.09,.04,.10,'#e8e6e2'))]
@mk('dust-swirl','旋风','Whirlwind','小旋风',origin='base')
def _(k): [k.add(torus(r,.035+.02*i/6,('#e6e2da','#cfcac0')[i%2],26,7,.6).rot('x',6*(-1)**i).at(.03*math.sin(i*1.7),.05+i*.15,.03*math.cos(i*1.7)),'w' if i%2==0 else False) for i,r in enumerate((.08,.14,.21,.28,.36,.44,.52))]
@mk('sparkle-stars','闪光','Sparkles','四角闪光星')
def _(k): S=lambda s,c:ext([(s*math.cos(a)*(1 if i%2==0 else .24),s*math.sin(a)*(1 if i%2==0 else .24)) for i,a in enumerate(np.arange(8)*TAU/8)],.02,c,0); [k.add(S(s,c).at(x,y,0)) for s,c,x,y in((.16,'e#fff0a0',0,0),(.09,'e#ffffff',.17,.12),(.07,'e#fff0a0',-.16,-.12))]
@mk('rank-star-3','三星评价','Three Star Rating','关卡结算的三颗星')
def _(k): [k.add(puff(starp(r,r*.5),.06,GD,.6).rot('z',a).at(x,y,0)) for x,y,r,a in((0,.03,.18,0),(-.30,-.03,.14,10),(.30,-.03,.14,-10))]
@mk('mark-skull','骷髅标记','Skull Mark','危险、死亡标记')
def _(k): c='#f0ead8'; k.add(join([sph(1,c,18,12,(.13,.12,.10)).at(0,.03,0),box(.13,.08,.09,c,.02).at(0,-.13,.01)])); [k.add(sph(1,DK,12,8,(.036,.040,.03)).at(s*.050,.02,.080),False) for s in(-1,1)]; k.add(ext([(0,.022),(-.015,-.008),(.015,-.008)],.02,DK,0).at(0,-.045,.095),False); [k.add(box(.006,.04,.01,DK,0).at(x,-.12,.055),False) for x in(-.03,0,.03)]
@mk('mark-lock','锁标记','Lock Icon','未解锁标记')
def _(k): k.add(box(.26,.21,.09,YL,.025,False).at(0,-.06,0)); k.add(tube([(-.085,.03,0),(-.085,.13,0),(0,.20,0),(.085,.13,0),(.085,.03,0)],.022,GY,9,24)); k.add(join([cyl(.026,.10,DK,n=14,base=False).rot('x',90).at(0,-.04,0),box(.020,.06,.10,DK,0,False).at(0,-.08,0)]),False)
