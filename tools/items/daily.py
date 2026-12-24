"""日常补缺：人字梯、饮水机、水车、加油机、割草机、打字机等常见但前面漏掉的东西"""
from kit import *
from plants import blob,leaf
from garden import flower
from living import sup
from glyph import text
WH,DK,IR,GY,CH,GO,RD,BL,YL,GN,PU,PK,CY,OR,WL,WD,CR='#f7f4ec','#2a2d36','#474e5a','#a2abb5','#d2d8de','#dcae48','#cc4a40','#4a78a8','#f0c04a','#5a9a5c','#8a68b0','#f0a8b4','#5ab0b0','#e88a4a','#c49058','#6e4a34','#f0e4cc'
ST_='#a49f96'
def dm(tag,cat='props'): return lambda *a,**k:item(*a[:3],k.pop('cat',cat),a[3],**(dict(themes=('日常',tag),maxh=5)|k))
hm,ou,of,to=dm('家用'),dm('户外','facilities'),dm('文具'),dm('工具')
def disk(r,h,c,n=26,b=.004): return cyl(r,h,c,n=n,b=b,base=False).rot('x',90)     # 轴朝 z
def rod(a,b,r,c,n=8): return tube([a,b],r,c,n,2)
@to('step-ladder-a-frame','铝合金人字梯','Step Ladder','五级人字梯，前后两片分开')
def _(k):
    h=1.45
    for s in(-1,1): k.add(tube([(s*.24,.03,.40),(s*.17,h,.03)],.022,CH,8,2,flat=.6),'front'); k.add(tube([(s*.24,.03,-.40),(s*.17,h,-.03)],.018,GY,8,2,flat=.6),'back'); [k.add(box(.06,.04,.07,DK,.008).at(s*.24,0,z),False) for z in(-.40,.40)]; k.add(rod((s*.205,.72,.21),(s*.205,.72,-.21),.007,IR,6),False)
    for i in range(1,6): t=i/6; w=.46-.13*t; k.add(box(w,.024,.10,CH,.005).at(0,.03+(h-.03)*t-.012,.40-.37*t),False)
    [k.add(rod((-.24+.07*t,.03+(h-.03)*t,-.40+.37*t),(.24-.07*t,.03+(h-.03)*t,-.40+.37*t),.010,GY,6),False) for t in(.25,.6)]; k.add(box(.42,.05,.20,RD,.014).at(0,h-.01,0),'front')
@hm('water-dispenser','桶装饮水机','Water Dispenser','倒扣蓝色水桶的立式饮水机，冷热两个水嘴',cat='furniture')
def _(k):
    k.add(box(.32,.98,.32,WH,.03)); k.add(box(.27,.40,.01,'#e4e8ec',.01).at(0,.07,.162),False); k.add(box(.27,.26,.015,DK,.012).at(0,.60,.155),False); k.add(box(.25,.02,.09,GY,.006).at(0,.585,.195),False)
    for s,c in((-1,RD),(1,BL)): k.add(join([box(.035,.035,.06,WH,.008).at(s*.065,.79,.175),box(.045,.02,.05,c,.006).at(s*.065,.825,.185),cyl(.010,.03,WH,n=10,b=0).at(s*.065,.765,.195)]),False); k.add(sph(.008,'e'+c,8,6).at(s*.065,.915,.163),False)
    k.add(lathe([(.075,.98),(.10,1.0),(.10,1.02),(.07,1.02)],WH,24),False); k.add(lathe([(.045,1.0),(.05,1.05),(.135,1.12),(.138,1.20),(.130,1.22),(.138,1.24),(.138,1.36),(.125,1.40),(0,1.41)],'g#7ab8e0',28))
@to('binoculars','双筒望远镜','Binoculars','黑色橡胶壳双筒望远镜')
def _(k):
    for s in(-1,1): k.add(join([lathe([(.0,-.075),(.034,-.075),(.034,-.02),(.024,.01),(.024,.05),(.028,.052),(.028,.07),(.0,.07)],DK,20).rot('x',-90).at(s*.040,.034,0),torus(.034,.003,GO,20,5).rot('x',90).at(s*.040,.034,.075),cyl(.029,.004,'g#8a6ad0',n=20,b=0,base=False).rot('x',90).at(s*.040,.034,.0765),cyl(.018,.004,'g#a8d0e8',n=16,b=0,base=False).rot('x',90).at(s*.040,.034,-.071)]))
    k.add(box(.045,.014,.06,IR,.004).at(0,.028,.0),False); k.add(cyl(.011,.035,GY,n=14,base=False).rot('x',90).at(0,.047,-.022),False); k.add(tube([(-.068,.045,-.02),(-.12,.01,-.05),(-.08,.006,-.14),(.03,.006,-.16),(.12,.006,-.10),(.10,.02,-.03),(.068,.045,-.02)],.004,WD,6,40),False)
@hm('wallet-open','皮夹','Wallet','半打开的棕色皮夹，露出纸币和卡片')
def _(k):
    k.add(box(.11,.009,.095,WD,.003)); k.add(box(.11,.008,.095,WD,.003).rot('x',-62).at(0,.045,-.070),'flap'); [k.add(box(.096,.002,.075,c,0).at(.0,.0095+.0022*i,-.004+.006*i),False) for i,c in enumerate(('#8ab88a','#d8a0a0','#a0b8d8'))]; [k.add(box(.075,.0018,.05,c,0).rot('x',-62).at(-.008,.046+.006*i,-.052-.004*i),False) for i,c in enumerate((GO,CY))]; k.add(box(.10,.003,.045,tone(WD,.10),.001).at(0,.0165,.022),False); k.add(cyl(.006,.003,GO,n=12).at(0,.019,.036),False)
@hm('lunch-box-kids','儿童饭盒','Lunch Box','带提手的黄色饭盒，盖上有星星')
def _(k):
    k.add(box(.23,.085,.16,YL,.014)); k.add(box(.235,.035,.165,OR,.010).at(0,.083,0),'lid'); [k.add(box(.03,.045,.012,WH,.004).at(s*.06,.06,.084),False) for s in(-1,1)]; k.add(tube([(-.055,.115,0),(-.05,.15,0),(.05,.15,0),(.055,.115,0)],.008,WH,8,20),False); P=[(r*math.sin(a),r*math.cos(a)) for i in range(10) for r,a in[((.026,.012)[i%2],i*PI/5)]]; k.add(ext(P[::-1],.006,WH,.001).rot('x',-90).at(.087,.119,.03),False)
@hm('wall-thermometer','挂墙温度计','Wall Thermometer','木底红液柱温度计',origin='wall')
def _(k):
    k.add(box(.085,.34,.012,WL,.006).at(0,-.17,.006)); k.add(box(.055,.28,.004,WH,.002).at(0,-.135,.013),False); k.add(join([cyl(.005,.23,'g#e8f0f4',n=10,b=0).at(0,-.10,.019),cyl(.003,.14,RD,n=8,b=0).at(0,-.10,.019),sph(.011,RD,12,9).at(0,-.108,.019)]),False); [k.add(box(.012 if i%5 else .020,.0016,.001,DK,0).at(-.016,-.075+.0125*i,.0155),False) for i in range(16)]; k.add(torus(.010,.003,GY,14,5).rot('x',90).at(0,.178,.006),False)
@hm('kitchen-faucet','厨房水龙头','Kitchen Faucet','高弯管单把水龙头')
def _(k): k.add(lathe([(.032,0),(.032,.012),(.022,.02),(.022,.10),(.016,.115),(0,.115)],CH,24)); k.add(tube([(0,.10,0),(0,.26,0),(0,.335,.03),(0,.36,.095),(0,.335,.16),(0,.27,.175)],.012,CH,12,40)); k.add(cyl(.015,.022,IR,n=16).at(0,.25,.175),False); k.add(join([cyl(.014,.03,CH,n=14,base=False).rot('z',90).at(.034,.065,0),tube([(.05,.065,0),(.065,.10,-.005),(.075,.15,-.012)],[.008,.007,.009],CH,10,12)]),'handle')
@ou('pay-phone','投币公用电话','Pay Phone','立柱式公用电话，挂机话筒和按键')
def _(k):
    k.add(cyl(.045,.85,IR,n=16)); k.add(cyl(.16,.03,IR,n=24)); k.add(box(.42,.56,.06,BL,.02).at(0,.84,-.09)); [k.add(box(.03,.56,.26,BL,.010).at(s*.205,.84,.02),False) for s in(-1,1)]; k.add(box(.44,.04,.32,BL,.014).at(0,1.39,.02)); k.add(box(.28,.40,.10,GY,.014).at(.02,.91,-.02)); k.add(box(.12,.05,.006,'e#a8e0a8',.002).at(.06,1.22,.031),False)
    [k.add(box(.026,.022,.010,WH,.004).at(.025+.034*(i%3),1.17-.030*(i//3),.032),False) for i in range(12)]; k.add(box(.05,.006,.004,DK,0).at(.125,1.255,.031),False); k.add(box(.06,.045,.012,DK,.004).at(.09,.94,.028),False)
    k.add(join([tube([(-.075,1.00,.075),(-.075,1.10,.095),(-.075,1.20,.075)],.014,DK,10,14),cyl(.026,.03,DK,n=16,base=False).rot('x',90).at(-.075,1.00,.060),cyl(.026,.03,DK,n=16,base=False).rot('x',90).at(-.075,1.20,.060)]),'handset'); k.add(tube([(-.075,.985,.07),(-.08,.90,.09),(-.04,.86,.07),(-.02,.92,.035)],.006,CH,6,24),False)
@ou('water-wheel','木水车','Water Wheel','带水斗的大木轮和支架，轮子是单独部件')
def _(k):
    R=1.15; y=1.35
    for z in(-.24,.24): k.add(torus(R,.045,WL,40,6,flat=1.4).rot('x',90).at(0,y,z),'wheel'); k.add(torus(.62,.030,WL,30,5).rot('x',90).at(0,y,z),'wheel'); [k.add(box(.06,2*R,.05,WD,.008,False).rot('z',i*45).at(0,y,z),'wheel') for i in range(4)]
    for i in range(16): a=i*TAU/16; k.add(box(.26,.03,.50,WL if i%2 else tone(WL,-.08),.006,False).rot('z',-20).at(R-.02,0,0).rot('z',math.degrees(a)).at(0,y,0),'wheel')
    k.add(cyl(.075,.95,WD,n=14,base=False).rot('x',90).at(0,y,0),'wheel')
    for z in(-.42,.42): [k.add(tube([(s*.62,0,z),(s*.05,y+.06,z)],.055,WD,8,2)) for s in(-1,1)]; k.add(box(.95,.07,.07,WD,.01).at(0,.36,z),False); k.add(box(.20,.12,.10,WD,.014).at(0,y-.10,z),False)
    k.add(box(1.5,.07,.42,WL,.01).rot('z',-4).at(-1.0,2*y-.06,0),False); [k.add(box(1.5,.14,.04,WD,.008).rot('z',-4).at(-1.0,2*y-.06,z),False) for z in(-.21,.21)]; k.add(box(1.45,.02,.38,'g#8accec',0).rot('z',-4).at(-1.0,2*y+.02,0),False); [k.add(rod((-1.60,0,z),(-1.60,2*y,z),.05,WD)) for z in(-.2,.2)]
@ou('bird-house-pole','立杆鸟屋','Pole Birdhouse','红顶小鸟屋，圆洞和栖木')
def _(k):
    k.add(cyl(.028,1.25,WD,n=10,r2=.024)); k.add(box(.24,.20,.20,CR,.008).at(0,1.25,0)); k.add(ext([(-.12,0),(.12,0),(0,.12)],.20,CR,.004).at(0,1.45,0)); [k.add(box(.21,.022,.28,RD,.005,False).rot('z',-s*45).at(s*.072,1.515,0),False) for s in(-1,1)]; k.add(cyl(.034,.006,DK,n=20,b=0,base=False).rot('x',90).at(0,1.375,.101),False); k.add(torus(.036,.007,WD,20,5).rot('x',90).at(0,1.375,.102),False); k.add(rod((0,1.31,.09),(0,1.31,.17),.007,WD),False); k.add(box(.30,.02,.27,WD,.004).at(0,1.24,.01),False); k.add(tube([(.02,.0,.03),(-.035,.25,.02),(.03,.5,.01),(-.03,.75,.02),(.02,.95,.02)],.006,'#5a8a4a',6,30),False); [k.add(leaf(.07,.05,'#6aa85a',.2,.1,5).rot('y',i*130).at((-1)**i*.03,.15+.11*i,.03),False) for i in range(8)]
@ou('push-lawn-mower','手推割草机','Push Lawn Mower','红色机身、集草袋和推把',cat='props')
def _(k):
    k.add(box(.48,.13,.58,RD,.05).at(0,.10,0)); k.add(cyl(.13,.13,DK,n=22,r2=.11,b=.02).at(0,.23,.05)); k.add(cyl(.10,.02,RD,n=22).at(0,.36,.05),False); k.add(box(.09,.05,.10,GY,.012).at(.15,.23,.05),False)
    for i,(s,z,r) in enumerate(((-1,.24,.09),(1,.24,.09),(-1,-.24,.12),(1,-.24,.12))): k.add(join([cyl(r,.055,DK,n=22,b=.012,base=False).rot('z',90),cyl(r*.55,.062,CH,n=16,b=.004,base=False).rot('z',90)]).at(s*.255,r,z),f'wheel_{i}')
    [k.add(tube([(s*.19,.20,-.22),(s*.19,.55,-.56),(s*.17,.92,-.86)],.014,IR,8,16),'handle') for s in(-1,1)]; k.add(tube([(-.17,.92,-.86),(-.12,.95,-.89),(.12,.95,-.89),(.17,.92,-.86)],.016,DK,8,20),'handle'); k.add(rod((-.19,.55,-.56),(.19,.55,-.56),.010,IR),'handle'); k.add(box(.34,.26,.34,'#3a4a3a',.07).at(0,.16,-.44),'bag')
@to('pulley-block','滑轮组','Pulley Block','铁架木滑轮，绳索和挂钩',origin='base')
def _(k):
    for y in(.62,.26): k.add(join([torus(.075,.016,WL,26,8).rot('x',90),cyl(.070,.030,WL,n=24,b=.004,base=False).rot('x',90),cyl(.014,.09,IR,n=12,base=False).rot('x',90)]).at(0,y,0),'wheel_%d'%(y<.5)); [k.add(box(.05,.24,.012,IR,.004).at(0,y-.12,s*.034),False) for s in(-1,1)]
    k.add(tube([(0,.74,0),(0,.80,0),(.04,.84,0),(0,.885,0),(-.035,.85,0)],.012,IR,8,24)); k.add(tube([(0,.14,0),(0,.10,0),(.045,.06,0),(.02,.012,0),(-.035,.025,0),(-.045,.06,0)],[.012,.012,.013,.012,.009,.004],IR,8,28)); R='#d8b880'; k.add(join([rod((-.085,.62,0),(-.085,.26,0),.009,R),tube([(-.085,.26,0),(-.06,.19,0),(0,.165,0),(.06,.19,0),(.085,.26,0)],.009,R,7,18),rod((.085,.26,0),(.03,.52,.0),.009,R),tube([(-.085,.62,0),(-.06,.69,0),(0,.71,0),(.06,.69,0),(.085,.62,0)],.009,R,7,18),tube([(.085,.62,0),(.11,.35,.0),(.17,.02,.02),(.22,.01,.06)],.009,R,7,18)]),False)
@hm('spinning-wheel','木纺车','Spinning Wheel','脚踏木纺车，锭子上绕着羊毛线',cat='furniture',themes=('日常','中世纪'))
def _(k):
    k.add(box(.85,.05,.20,WL,.012).rot('z',10).at(0,.36,0)); [k.add(tube([(x,.36+x*.17,z*.4),(x*1.12,0,z)],.018,WD,8,2)) for x,z in((-.34,.17),(-.34,-.17),(.36,0))]; [k.add(tube([(-.16,.35,z),(-.16,.72,z)],.016,WD,8,2),False) for z in(-.055,.055)]
    k.add(join([torus(.27,.020,WL,34,7).rot('x',90),cyl(.040,.07,WD,n=14,base=False).rot('x',90)]+[tube([(.03*math.cos(a),.03*math.sin(a),0),(.14*math.cos(a),.14*math.sin(a),0),(.265*math.cos(a),.265*math.sin(a),0)],[.007,.012,.007],WD,7,8) for a in np.arange(10)*TAU/10]).at(-.16,.74,0),'wheel')
    [k.add(rod((.26,.42,z),(.26,.72,z),.013,WD),False) for z in(-.07,.07)]; k.add(cyl(.008,.22,IR,n=8,base=False).rot('x',90).at(.26,.70,.02),'spindle'); k.add(lathe([(.014,-.05),(.040,-.03),(.042,.02),(.014,.05)],WH,16).rot('x',90).at(.26,.70,0),'spindle'); [k.add(rod(a,b,.0025,WH,4),False) for a,b in(((-.13,1.01,0),(.265,.735,0)),((-.13,.47,0),(.255,.665,0)))]; k.add(rod((.38,.44,0),(.40,.96,0),.011,WD),False); k.add(blob(.075,CR,3,(.8,1.3,.8),.14,6,2).at(.40,.94,0),False); k.add(box(.26,.02,.13,WD,.006).rot('z',-6).at(-.10,.07,.05),'treadle'); k.add(rod((-.16,.10,.07),(-.16,.70,.05),.005,WD),False)
@of('typewriter-retro','复古打字机','Typewriter','薄荷绿老式打字机，夹着一张纸')
def _(k):
    M='#8ac0b0'; k.add(ext([(-.16,0),(.17,0),(.17,.035),(.04,.075),(.0,.115),(-.14,.115),(-.16,.09)][::-1],.32,M,.012).rot('y',-90)); [k.add(join([cyl(.0105,.010,CR,n=12),cyl(.004,.02,IR,n=6).at(0,-.014,0)]).rot('x',16).at(-.115+.0235*i+.008*(r%2),.058+.0125*(3-r)-.009,.140-.027*(3-r)),False) for r in range(4) for i in range(10)]; k.add(box(.15,.012,.020,CR,.004).at(0,.038,.163),False)
    k.add(cyl(.026,.36,DK,n=18,base=False).rot('z',90).at(0,.135,-.09),'carriage'); [k.add(cyl(.020,.022,IR,n=14,base=False).rot('z',90).at(s*.192,.135,-.09),'carriage') for s in(-1,1)]; k.add(tube([(-.19,.145,-.085),(-.22,.165,-.05),(-.225,.17,-.01)],.005,CH,6,10),'carriage'); k.add(box(.21,.20,.002,WH,0).rot('x',-14).at(0,.14,-.105),False); [k.add(box(.15-.03*(i%3),.004,.001,DK,0).rot('x',-14).at(-.01,.20+.022*i,-.117-.0055*i),False) for i in range(5)]; [k.add(cyl(.036,.012,IR,n=20).at(s*.075,.113,-.03),False) for s in(-1,1)]
@of('cassette-tape','磁带','Cassette Tape','贴着橙色标签的透明磁带')
def _(k):
    k.add(box(.100,.063,.011,DK,.003)); [k.add(box(.088,.036,.0008,OR,0).at(0,.022,s*.0058),False) for s in(-1,1)]; [k.add(box(.088,.010,.0008,CR,0).at(0,.046,s*.0062),False) for s in(-1,1)]; [k.add(box(.044,.013,.0008,'#3a3438',0).at(0,.028,s*.0063),False) for s in(-1,1)]; [k.add(join([torus(.0058,.0014,WH,14,5).rot('x',90)]+[box(.0022,.0022,.002,WH,0,False).at(.004*math.cos(a),.004*math.sin(a),0) for a in np.arange(6)*TAU/6]).at(sx*.021,.034,s*.0066),False) for sx in(-1,1) for s in(-1,1)]; k.add(ext([(-.034,0),(.034,0),(.030,.014),(-.030,.014)],.0145,'#3f424c',.001),False)
@to('flight-joystick','飞行摇杆','Flight Joystick','带扳机和油门的游戏摇杆')
def _(k):
    k.add(lathe([(.095,0),(.095,.025),(.080,.045),(.045,.055),(0,.055)],DK,28)); k.add(lathe([(.040,.05),(.036,.065),(.040,.075),(.030,.09),(.022,.10),(0,.10)],IR,18),False); k.add(tube([(0,.09,0),(0,.15,-.004),(0,.21,.004),(0,.26,.020)],[.020,.024,.023,.027],DK,14,22,flat=.85),'stick'); k.add(sph(1,DK,16,11,(.031,.022,.036)).at(0,.275,.022),'stick'); k.add(cyl(.009,.012,RD,n=14).at(.012,.293,.018),'stick'); k.add(cyl(.007,.010,GY,n=12).at(-.012,.293,.030),'stick'); k.add(tube([(0,.245,.045),(0,.228,.060),(0,.208,.052)],[.008,.008,.004],RD,8,10),'stick'); [k.add(cyl(.009,.010,(RD,YL,GN,BL)[i],n=14).rot('x',18).at(-.040+.027*i,.036,.068),False) for i in range(4)]; k.add(box(.016,.035,.025,GY,.005).at(-.068,.04,0),False)
@hm('tv-remote','电视遥控器','TV Remote','黑色长条遥控器，彩色按键')
def _(k): k.add(box(.048,.016,.185,DK,.007)); k.add(cyl(.0055,.003,RD,n=14).at(-.013,.0155,-.078),False); [k.add(cyl(.0055,.003,'#d8dce2',n=12).at(-.013+.013*(i%3),.0155,-.058+.0135*(i//3)),False) for i in range(12)]; k.add(join([torus(.012,.0028,GY,22,6),cyl(.0065,.003,GY,n=14)]).at(0,.0168,.012),False); [k.add(box(.009,.004,.022,GY,.002).at(s*.014,.0150,.042),False) for s in(-1,1)]; [k.add(box(.0085,.003,.005,c,.001).at(-.0155+.0103*i,.0155,.064),False) for i,c in enumerate((RD,GN,YL,BL))]
@hm('wall-socket','五孔插座','Wall Socket','白色墙面五孔插座，带开关',origin='wall')
def _(k): k.add(box(.086,.086,.010,WH,.004).at(0,-.043,.005)); k.add(box(.070,.070,.003,'#fbfaf6',.001).at(0,-.035,.0112),False); [k.add(box(w,h,.001,DK,0,False).rot('z',a).at(x,y,.0131),False) for x,y,w,h,a in((-.020,.018,.0028,.009,0),(-.006,.018,.0028,.009,0),(-.013,-.006,.0028,.010,0),(-.020,-.020,.0028,.010,-32),(-.006,-.020,.0028,.010,32))]; k.add(box(.024,.052,.005,'#eceae2',.0015).at(.020,-.026,.0135),'switch'); k.add(sph(.0018,'e'+RD,6,5).at(.020,.018,.0165),False)
@ou('fuse-box','配电箱','Fuse Box','打开门的壁挂配电箱，一排空气开关',origin='wall',cat='props')
def _(k):
    k.add(box(.38,.48,.035,GY,.008).at(0,-.24,.0175)); [k.add(box(w,h,.10,GY,.004).at(x,y,.05),False) for w,h,x,y in((.018,.48,-.181,-.24),(.018,.48,.181,-.24),(.38,.018,0,-.24),(.38,.018,0,.222))]; k.add(box(.33,.42,.01,WH,.002).at(0,-.21,.06),False)
    for r,y in enumerate((.09,-.08)): k.add(box(.29,.02,.02,IR,.003).at(0,y-.01,.068),False); [k.add(join([box(.030,.085,.035,'#f2f2ee',.003).at(0,-.0425,.083),box(.014,.022,.018,(BL,DK)[r],.003).at(0,(-.004,-.020)[(i==3)&(r==1)],.104)]).at(-.120+.034*i,y,0),False) for i in range(8)]
    k.add(join([box(.37,.47,.012,CH,.004).at(.185,-.235,0),ext([(-.055,-.045),(.055,-.045),(0,.055)],.004,YL,.001).at(.185,.05,-.008),ext([(.004,.030),(-.016,-.004),(-.001,-.004),(-.006,-.030),(.016,.006),(.002,.006)],.003,DK,0).at(.185,.045,-.011),box(.02,.06,.02,IR,.004).at(.34,-.03,.012)]).rot('y',-108).at(.19,0,.10),'door'); [k.add(tube([(x,.24,.05),(x,.34,.045),(x,.46,.045)],.010,IR,8,6),False) for x in(-.08,.0,.08)]
@ou('speed-bump','减速带','Speed Bump','黄黑相间的橡胶减速带')
def _(k): [k.add(ext([(-.175,0),(.175,0),(.165,.015),(.07,.05),(-.07,.05),(-.165,.015)],.245,(YL,DK)[i%2],.004).rot('y',90).at(-.875+.25*i,0,0)) for i in range(8)]; [k.add(cyl(.016,.006,CH,n=10).at(-.875+.25*i,.030,z),False) for i in range(8) for z in(-.12,.12)]
@ou('fuel-pump','加油机','Fuel Pump','双枪加油机，带数字屏和软管')
def _(k):
    k.add(box(.95,.12,.62,'#b8b8b2',.03)); k.add(box(.66,1.45,.42,WH,.03).at(0,.12,0)); k.add(box(.70,.24,.46,RD,.03).at(0,1.55,0)); k.add(box(.67,.09,.43,RD,.006).at(0,.55,0),False)
    for z in(-1,1): k.add(box(.44,.30,.012,DK,.01).at(0,1.14,z*.212),False); [k.add(box(.32,.075,.006,'e#b8e8a0',.002).at(0,1.33-.10*j,z*.220),False) for j in range(2)]; k.add(text('OIL',.13,WH,.18).rot('y',0 if z>0 else 180).at(0,1.672,z*.238),False)
    for s,c in((-1,GN),(1,BL)):
        k.add(box(.05,.34,.22,DK,.012).at(s*.345,.80,0),False); k.add(join([tube([(0,.20,0),(0,.05,.0),(0,-.02,.04)],[.022,.020,.020],c,10,14),tube([(0,.20,0),(0,.245,.06),(0,.21,.13)],[.018,.012,.010],CH,10,14),tube([(0,.13,.02),(0,.10,.075),(0,.03,.05)],.007,DK,7,14)]).at(s*.395,.90,-.03),f'nozzle_{"L" if s>0 else "R"}')
        k.add(tube([(s*.395,.885,.01),(s*.46,.62,.05),(s*.48,.30,.02),(s*.44,.16,-.06),(s*.40,.45,-.14),(s*.33,1.35,-.12)],.016,DK,8,46),False)
@to('bike-pump','打气筒','Bike Pump','立式打气筒，带气压表和气管')
def _(k): k.add(box(.24,.022,.09,RD,.010)); k.add(cyl(.020,.50,CH,n=18).at(0,.02,0)); k.add(cyl(.028,.05,RD,n=18).at(0,.02,0),False); k.add(cyl(.026,.03,RD,n=18).at(0,.50,0),False); k.add(cyl(.007,.16,GY,n=10).at(0,.52,0),'plunger'); k.add(cyl(.016,.24,DK,n=14,b=.006,base=False).rot('z',90).at(0,.69,0),'plunger'); k.add(join([disk(.034,.020,DK,22),disk(.028,.004,WH,20,0).at(0,0,.011),box(.003,.020,.002,RD,0).rot('z',-40).at(0,0,.014)]).at(0,.10,.036),False); k.add(tube([(.02,.04,.02),(.10,.05,.06),(.13,.25,.05),(.10,.45,.035),(.04,.56,.03),(.01,.48,.032)],.007,DK,7,40),False); k.add(cyl(.011,.04,RD,n=12).at(.01,.445,.032),False)
@to('sports-whistle','哨子','Whistle','红色塑料哨子和挂绳')
def _(k): k.add(cyl(.016,.018,RD,n=26,b=.003,base=False).rot('x',90).at(0,.016,0)); k.add(box(.036,.010,.018,RD,.002).at(.022,.0215,0)); k.add(box(.010,.004,.013,DK,0).at(.011,.0302,0),False); k.add(torus(.005,.0013,CH,14,5).rot('x',90).at(-.020,.018,0),False); k.add(tube([(-.024,.016,0),(-.05,.004,.012),(-.10,.003,.045),(-.13,.003,-.01),(-.09,.003,-.055),(-.045,.003,-.03),(-.024,.012,0)],.0022,YL,5,40),False)
@of('file-folders','文件夹一摞','File Folders','三本彩色文件夹，夹着纸')
def _(k):
    y=0
    for i,(c,a) in enumerate(((BL,4),(YL,-7),(RD,3))): k.add(join([box(.235,.003,.315,c,.001),box(.225,.012,.300,WH,.001).at(.0,.003,.0),box(.235,.003,.315,c,.001).at(0,.015,0),box(.004,.018,.315,c,.001).at(-.117,0,0),box(.012,.003,.07,tone(c,.10),.001).at(.122,.010,-.10+.08*i)]).rot('y',a).at(0,y,0)); y+=.0182
@of('crayon-box','蜡笔盒','Crayon Box','八色蜡笔，一支散落在外')
def _(k):
    C=(RD,OR,YL,GN,CY,BL,PU,'#8a5a3a'); cr=lambda c:join([cyl(.0055,.068,c,n=12,b=0),cyl(.0058,.045,tone(c,-.10),n=12,b=0).at(0,.008,0),lathe([(.005,.068),(.0025,.080),(0,.080)],c,10)]); k.add(box(.076,.066,.034,YL,.002)); k.add(box(.077,.020,.035,GN,.001).at(0,.022,0),False); [k.add(cr(C[i]).at(-.0245+.0163*(i%4),.010+.004*(i//4),(.008,-.008)[i//4]),False) for i in range(7)]; k.add(cr(C[6]).rot('z',90).rot('y',-35).at(.045,.0058,.055),False); k.add(sph(.010,RD,12,8).at(0,.034,.0135),False)
@of('drafting-compass','圆规','Drafting Compass','金属圆规，画着一段弧线')
def _(k): k.add(tube([(-.032,.012,0),(0,.135,0)],[.0035,.0045],CH,8,6)); k.add(tube([(.032,.018,0),(0,.135,0)],[.0035,.0045],CH,8,6)); k.add(cyl(.0085,.012,GO,n=16,base=False).rot('x',90).at(0,.135,0),False); k.add(cyl(.005,.025,CH,n=12).at(0,.142,0),False); k.add(lathe([(0,0),(.0014,.016),(0,.016)],IR,6).at(-.0335,0,0),False); k.add(tube([(.0375,.0,0),(.0355,.010,0),(.031,.05,0)],[.0006,.0035,.0035],YL,7,8),False); k.add(torus(.071,.0006,DK,60,4).at(-.0335,.0008,0),False)
@of('checkers-board','国际跳棋','Checkers','红黑棋子摆好的跳棋盘')
def _(k):
    q=.045; k.add(box(q*8+.04,.018,q*8+.04,WD,.004)); [k.add(box(q,.002,q,(CR,'#5a3a2a')[(i+j)%2],0).at((i-3.5)*q,.0175,(j-3.5)*q),False) for i in range(8) for j in range(8)]; [k.add(join([cyl(.017,.008,c,n=14,b=0),torus(.011,.0016,tone(c,.12),12,3).at(0,.008,0)]).at((i-3.5)*q,.0195,(j-3.5)*q),False) for j in range(8) for i in range(8) if (i+j)%2 and j not in(3,4) for c in((RD,DK)[j<3],)]
@ou('tree-ring-bench','环树长椅','Tree Ring Bench','围着大树一圈的木长椅',cat='furniture')
def _(k):
    n=8; r0,r1=.72,1.10
    for i in range(n):
        a=i*TAU/n; b=a+TAU/n; p=lambda r,t:(r*math.cos(t),r*math.sin(t))
        for j in range(4): ra=r0+(r1-r0)*j/4+.008; rb=r0+(r1-r0)*(j+1)/4-.008; P=[p(ra,a+.006),p(rb,a+.006),p(rb,b-.006),p(ra,b-.006)]; k.add(ext(P,.035,tone(WL,(-.05,.03)[(i+j)%2]),.004).rot('x',-90).at(0,.43,0),f'seat_{i}' if j==0 else False)
        c,s=math.cos(a),math.sin(a); [k.add(rod((r*c,0,r*s),(r*c,.42,r*s),.026,IR),False) for r in(r0+.05,r1-.06)]; k.add(rod((r0*c,.40,r0*s),(r1*c,.40,r1*s),.018,IR),False); k.add(tube([(r0*c,.42,r0*s),((r0-.06)*c,.82,(r0-.06)*s)],.020,IR,8,2),False)
        for y,rr in((.60,.69),(.72,.672),(.83,.655)): e=[(rr*math.cos(t),y,rr*math.sin(t)) for t in(a,b)]; k.add(tube(e,.034,WL,6,2,flat=.35),False)
    k.add(tube([(0,0,0),(.02,.8,.0),(-.03,1.7,.03),(0,2.5,0)],[.27,.18,.15,.10],WD,14,20)); [k.add(tube([(.20*math.cos(t),.16,.20*math.sin(t)),(.36*math.cos(t),.03,.36*math.sin(t)),(.48*math.cos(t),-.01,.48*math.sin(t))],[.09,.06,.02],WD,8,8),False) for t in np.arange(6)*TAU/6+.3]
    [k.add(blob(r,g,i,(1,.82,1),.10,5,2).at(x,y,z),'crown') for i,(x,y,z,r,g) in enumerate(((0,3.05,0,1.0,'#5f9a4e'),(.72,2.70,.15,.66,'#548c46'),(-.66,2.75,.28,.70,'#6aa858'),(.05,2.68,-.72,.68,'#548c46'),(-.05,2.62,.74,.62,'#74b060')))]
@ou('log-table-set','树桩桌凳','Log Table Set','大树桩圆桌和四个小树桩凳',cat='furniture')
def _(k):
    def st(r,h,s): return join([cyl(r,h,WD,n=20,r2=r*.94,b=.01),cyl(r*.90,.012,'#d8b080',n=20,b=0).at(0,h-.002,0)]+[torus(r*t,.003,'#a87a4a',22,4).at(0,h+.010,0) for t in(.25,.5,.72)])
    k.add(st(.46,.62,1),'table'); [k.add(st(.17,.36,i).at(.82*math.cos(a),0,.82*math.sin(a)),f'stool_{i}') for i,a in enumerate(np.arange(4)*TAU/4+.5)]; k.add(join([lathe([(.035,0),(.05,.05),(.035,.10),(.04,.11),(.03,.11),(0,.04)],CY,16)]+[join([rod((0,.05,0),(.05*math.cos(a),.20,.05*math.sin(a)),.003,'#5a8a4a',5),sph(.022,(WH,YL,PK)[i],8,6).at(.05*math.cos(a),.205,.05*math.sin(a))]) for i,a in enumerate((0,2.1,4.2))]).at(.05,.632,-.05),False); [k.add(join([cyl(.04,.004,WH,n=16),lathe([(.022,0),(.032,.04),(.027,.04),(0,.01)],WH,14)]).at(x,.632,z),False) for x,z in((.22,.12),(-.20,.14))]
