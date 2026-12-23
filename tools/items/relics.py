"""冒险 RPG 道具：首饰、护甲、宝箱、钥匙、药水、符文、遗物和探险工具"""
from kit import *
from pickups import heartp,starp
from living import sup
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
SV,BZ,LTH='#cfd6de','#c07a45','#8a5a38'
_hp=heartp
def heartp(s=1):
    """去掉心形尖端两侧过近的点，免得倒角翻面"""
    P=_hp(s); y0=min(y for _,y in P); return [(x,y) for x,y in P if abs(x)>.12*s or y>0 or y==y0]
def dm(tag,cat='props',**kw): return lambda *a,**k:item(*a[:3],k.pop('cat',cat),a[3],**(dict(themes=('冒险',tag),q=.0006)|kw|k))
jw,am,ch,ky,po,ru,ar,ex=dm('首饰'),dm('护甲'),dm('宝箱'),dm('钥匙'),dm('药水'),dm('符文'),dm('遗物'),dm('探险')
def gm(r,c,n=8): return lathe([(0,-r*.95),(r,0),(r*.92,r*.18),(r*.55,r*.38),(0,r*.38)],c,n)
def ring3(R,r,c): return torus(R,r,c,30,8).rot('x',90).at(0,R+r,0)
# 首饰
def rg(id,zh,en,desc,metal,fn):
    @jw(id,zh,en,desc)
    def _(k): k.add(ring3(.045,.007,metal)); k.add(fn().at(0,.097,0),'g')
rg('ring-sapphire','蓝宝石戒指','Sapphire Ring','银戒托蓝宝石',SV,lambda:join([gm(.020,'#3f7ae0').at(0,.012,0),cyl(.013,.012,SV,n=12)]))
rg('ring-emerald','祖母绿戒指','Emerald Ring','方形祖母绿金戒',GD,lambda:join([box(.034,.016,.026,'#3fb870',.006).at(0,.006,0),box(.038,.010,.030,GD,.003)]))
rg('ring-skull','骷髅戒指','Skull Ring','银色骷髅戒指',SV,lambda:join([sph(1,SV,14,10,(.022,.021,.020)).at(0,.018,0),box(.020,.012,.016,SV,.004).at(0,-.004,.004),sph(.006,DK,7,5).at(-.008,.018,.017),sph(.006,DK,7,5).at(.008,.018,.017)]))
rg('ring-heart','爱心戒指','Heart Ring','粉色心形戒指',GD,lambda:join([ext(heartp(.022),.014,'#f0608a',.004).at(0,.020,0),cyl(.007,.010,GD,n=9)]))
rg('ring-magic','魔力戒指','Magic Ring','发光符文的魔力戒指','#5a4a8a',lambda:join([sph(.017,'e#b08aff',12,8).at(0,.014,0),lathe([(.008,0),(.016,.006),(.014,.010)],GD,10)]))
rg('ring-star','星星戒指','Star Ring','金星戒指',SV,lambda:join([ext(starp(.026,.012),.012,YL,.003).at(0,.020,0),cyl(.006,.010,SV,n=9)]))
def nk(id,zh,en,desc,chain,fn,beads=0):
    @jw(id,zh,en,desc,origin='hang')
    def _(k):
        P=[(.075*math.sin(t),-.12+.13*math.cos(t)-.02*(t>PI*.8)*(t<PI*1.2),.0) for t in np.linspace(0,TAU,28)[:-1]]
        if beads: [k.add(sph(.0095,chain,8,6).at(.080*math.sin(t),-.11+.11*math.cos(t),0),False) for t in np.linspace(0,TAU,34)[:-1]]
        else: k.add(torus(.082,.0028,chain,40,5).rot('x',90).sc(.92,1.35,1).at(0,-.11,0),False)
        k.add(fn().at(0,-.235,.004),'p')
nk('necklace-pearl','珍珠项链','Pearl Necklace','一圈珍珠和水滴坠',WH,lambda:join([sph(1,WH,12,9,(.014,.018,.014)),sph(.006,GD,7,5).at(0,.018,0)]),1)
nk('necklace-sun','太阳吊坠','Sun Pendant','金太阳吊坠',GD,lambda:join([cyl(.020,.008,GD,n=20,b=.002,base=False).rot('x',90),sph(1,OR,10,6,(.012,.012,.006)).at(0,0,.004)]+[lathe([(.0045,0),(0,.016)],GD,5).rot('z',i*36).at(-.022*math.sin(math.radians(i*36)),.022*math.cos(math.radians(i*36)),0) for i in range(10)]))
nk('necklace-crystal','水晶吊坠','Crystal Pendant','发光水晶吊坠',SV,lambda:join([lathe([(0,-.036),(.013,-.010),(.011,.014),(0,.020)],'e#8fe8ff',6),lathe([(.012,.010),(.007,.022),(0,.024)],SV,8)]))
nk('necklace-locket','心形相片盒','Heart Locket','金色心形相片坠',GD,lambda:join([ext(heartp(.028),.013,GD,.004),ext(heartp(.013),.016,PK,.002)]))
nk('necklace-fang','兽牙项链','Fang Necklace','皮绳兽牙项链',LTH,lambda:join([tube([(x,.018-abs(x)*.35+.012*(x!=0),0),(x*1.1,-.012+.012*(x!=0),.004),(x*1.05+.002,-.034+.018*(x!=0),.010)],[.008,.007,.001],'#f4ead0',8,9) for x in(-.030,0,.030)]))
@jw('earrings-drop','水滴耳环','Drop Earrings','一对红宝石耳环',origin='hang')
def _(k): [k.add(join([torus(.007,.0014,GD,12,4).rot('x',90).at(0,-.007,0),lathe([(0,-.045),(.009,-.034),(.006,-.022),(0,-.016)],'#d8304a',9),sph(.003,GD,6,4).at(0,-.015,0)]).at(x,0,0),f'{x}') for x in(-.025,.025)]
@jw('bracelet-gold','金手镯','Gold Bracelet','镶宝石金手镯')
def _(k): k.add(torus(.036,.0055,GD,34,8).at(0,.0055,0)); [k.add(sph(1,c,8,6,(.0055,.0055,.0055)).at(.0385*math.cos(a),.0085,.0385*math.sin(a)),False) for a,c in zip(np.arange(8)*TAU/8,(RD,'#3fb870','#3f7ae0',PU)*2)]
@jw('bracelet-friendship','编织手链','Friendship Bracelet','彩绳编织手链')
def _(k): [k.add(sph(1,(RD,YL,CY,WH)[i%4],7,5,(.0060,.0050,.0042)).rot('z',28 if i%2 else -28).rot('y',90-math.degrees(a)).at(.034*math.cos(a),.0055,.034*math.sin(a)),False) for i,a in enumerate(np.arange(28)*TAU/28)]; k.h['r']=[cyl(.040,.011,RD,n=14).v]
@jw('brooch-butterfly','蝴蝶胸针','Butterfly Brooch','镶钻蝴蝶胸针')
def _(k): [k.add(ext([(0,.0),(.014,.020),(.032,.022),(.034,.006),(.020,-.002),(.026,-.014),(.016,-.022),(.004,-.010)][::-s],.004,'#6a8af0',.001).sc(s,1,1).at(0,.025,.003),False) for s in(1,-1)]; k.h['w']=[box(.068,.046,.006,BL,0).at(0,.002,.003).v]; k.add(tube([(0,.005,.006),(0,.040,.006)],[.0025,.0035],GD,7),False); [k.add(sph(.0032,WH,6,4).at(x,y,.0065),False) for x,y in((-.022,.040),(.022,.040),(-.016,.010),(.016,.010))]; [k.add(tube([(0,.040,.006),(s*.008,.052,.006)],[.0012,.0008],GD,4),False) for s in(-1,1)]
def cr(id,zh,en,desc,c,fn):
    @jw(id,zh,en,desc)
    def _(k): fn(k,c)
def _cs(k,c): k.add(lathe([(.088,0),(.092,.005),(.090,.030),(.086,.030)],c,30)); [k.add(join([lathe([(.012,0),(0,.05)],c,4).at(0,.026,0),sph(.008,'#8ac8f0',8,6).at(0,.080,0)]).at(0,0,.088).rot('y',i*45),False) for i in range(8)]; [k.add(sph(1,'#3f7ae0',8,6,(.008,.008,.004)).at(0,.017,.091).rot('y',i*45+22),False) for i in range(8)]
cr('crown-silver','银王冠','Silver Crown','镶蓝宝石银冠',SV,_cs)
def _ct(k,c):
    A=np.linspace(-1.25,1.25,40); k.add(join([tube([(.085*math.sin(a),.010,.085*math.cos(a)) for a in A],.005,c,7,40)]+[tube([(.085*math.sin(a+d),.012,.085*math.cos(a+d)),(.084*math.sin(a),h,.084*math.cos(a))],.003,c,5) for a,h in((0,.062),(-.34,.044),(.34,.044),(-.66,.030),(.66,.030)) for d in(-.13,.13)])); [k.add(gm(r,g).rot('x',90).at(.086*math.sin(a),h,.086*math.cos(a)),False) for a,h,r,g in((0,.040,.011,PK),(-.34,.030,.008,WH),(.34,.030,.008,WH),(-.66,.020,.006,PK),(.66,.020,.006,PK))]
cr('tiara-princess','公主头冠','Princess Tiara','粉宝石头冠',SV,_ct)
def _cl(k,c): [k.add(leaf(.052,.022,(c,tone(c,-.1))[i%2],.15,.15,4,.4).rot('x',-24).rot('y',s*(90+math.degrees(a)-(24 if i%2 else -14))).at(s*.088*math.sin(a),.010+.004*(i%2),.088*math.cos(a)),False) for s in(-1,1) for i,a in enumerate(np.linspace(.35,2.6,15))]; k.add(torus(.088,.004,GD,34,5).at(0,.012,0),'r')
cr('laurel-wreath','桂冠','Laurel Wreath','金色月桂冠','#d8b84a',_cl)
def _cf(k,c): k.add(torus(.090,.006,'#6a8a4a',32,6).at(0,.010,0)); [k.add(join([ext([((.7+.3*math.cos(5*t))*.020*math.cos(t),(.7+.3*math.cos(5*t))*.020*math.sin(t)) for t in np.arange(20)*TAU/20],.004,(WH,PK,'#b8a0f0')[i%3],.001),sph(.0055,YL,7,5).at(0,0,.004)]).at(0,.014,.095).rot('y',i*36),False) for i in range(10)]
cr('crown-daisy','雏菊花环','Daisy Crown','小花编成的花环',GN,_cf)
# 护甲
def torso(k,c,c2,trim,th=1.0):
    P=lathe([(.150,0),(.158,.03),(.150,.14),(.175,.30),(.165,.42),(.09,.48)],c,28).sc(1.08,1,.72*th); k.add(P,'t'); return P
@am('armor-leather','皮甲','Leather Armor','系带皮胸甲')
def _(k): c='#9a6a42'; torso(k,c,None,None); [k.add(sup(tone(c,-.12),14,8,(.075,.035,.075),.8).at(s*.185,.40,0),f's{s}') for s in(-1,1)]; k.add(box(.05,.36,.012,tone(c,-.18),.004).at(0,.06,.122),False); [k.add(tube([(-.03,.12+.07*i,.130),(.03,.15+.07*i,.130)],.004,'#e8d8b8',5),False) for i in range(4)]; [k.add(tube([(.03,.12+.07*i,.131),(-.03,.15+.07*i,.131)],.004,'#e8d8b8',5),False) for i in range(4)]; k.add(torus(.160,.014,'#5a3a26',28,6).sc(1.08,1,.72).at(0,.06,0),False); k.add(box(.05,.04,.014,GD,.004).at(0,.04,.128),False); [k.add(box(.075,.13,.014,tone(c,.06),.006).rot('x',8).at(0,-.11,.122).rot('y',a),False) for a in(-70,-35,0,35,70,180,145,215)]
@am('armor-plate','板甲','Plate Armor','银色板胸甲')
def _(k): torso(k,SV,None,None,1.1); [k.add(join([sup(SV,16,10,(.085,.055,.085),.8).at(s*.195,.41,0),sup(tone(SV,-.08),16,8,(.075,.035,.08),.8).at(s*.215,.35,0)]),f's{s}') for s in(-1,1)]; k.add(tube([(0,.04,.128),(0,.18,.135),(0,.34,.142)],.008,tone(SV,.08),7,12),False); [k.add(tube([(s*.02,.36,.138),(s*.10,.33,.118),(s*.14,.26,.085)],.005,GD,6,12),False) for s in(-1,1)]; k.add(torus(.158,.012,GD,30,6).sc(1.08,1,.79).at(0,.02,0),False); [k.add(lathe([(.175+.014*i,0),(.185+.014*i,-.05)][::-1],tone(SV,(-.05,.04)[i%2]),26).sc(1.08,1,.78).at(0,.01-.045*i,0),f'k{i}') for i in range(3)]; k.add(lathe([(.10,.47),(.085,.52)],SV,20).sc(1,1,.85),False)
@am('armor-gold-paladin','圣骑士金甲','Paladin Armor','白金圣光胸甲')
def _(k): torso(k,WH,None,None,1.1); [k.add(join([sup(GD,16,10,(.095,.065,.095),.75).at(s*.20,.41,0),ext([(0,0),(.05,.02),(.10,.14),(.02,.07)][::s],.018,GD,.004).sc(s,1,1).at(s*.22,.44,0)]),f's{s}') for s in(-1,1)]; k.add(ext(starp(.055,.026,8),.014,GD,.003).at(0,.30,.140),False); k.add(sph(1,'e#fff0a0',10,7,(.020,.020,.012)).at(0,.30,.148),False); k.add(torus(.158,.014,GD,30,6).sc(1.08,1,.79).at(0,.03,0),False); [k.add(box(.09,.15,.012,(WH,GD)[i%2],.006).rot('x',8).at(0,-.13,.126).rot('y',a),False) for i,a in enumerate((-60,-30,0,30,60,150,180,210))]; k.add(lathe([(.10,.47),(.090,.53)],GD,20).sc(1,1,.85),False)
@am('armor-dark','暗黑战甲','Dark Armor','尖刺暗黑胸甲')
def _(k): c='#3a3444'; torso(k,c,None,None,1.1); [k.add(join([sup(c,16,10,(.09,.06,.09),.8).at(s*.20,.41,0)]+[lathe([(.018,0),(0,.10)],'#5a5068',7).rot('z',-s*a).at(s*(.17+.035*i),.44-.012*i,z) for i,(a,z) in enumerate(((10,0),(34,.03),(58,-.02)))]),f's{s}') for s in(-1,1)]; k.add(sph(1,'e#ff4a3a',12,8,(.032,.040,.016)).at(0,.29,.138),False); [k.add(tube([(0,.29,.140),(s*.07,.34,.125),(s*.13,.28,.090)],.006,'#8a2a34',6,12),False) for s in(-1,1)]; [k.add(tube([(0,.26,.138),(s*.05,.18,.122),(s*.10,.12,.095)],.006,'#8a2a34',6,12),False) for s in(-1,1)]; [k.add(ext([(-.05,0),(.05,0),(0,-.17)][::-1],.014,'#5a5068',.004).rot('x',-8).at(0,.02,.124).rot('y',a),False) for a in(-60,-20,20,60,180,140,220)]
@am('robe-mage','法师长袍','Mage Robe','星纹蓝色长袍')
def _(k): c='#3f4a9a'; k.add(lathe([(.30,0),(.24,.30),(.17,.72),(.20,1.0),(.17,1.12),(.075,1.18)],c,28).sc(1,1,.78)); [k.add(tube([(s*.16,1.08,0),(s*.30,.88,.03),(s*.40,.66,.06)],[.075,.085,.115],c,14,14),f'a{s}') for s in(-1,1)]; [k.add(torus(.112,.010,GD,20,5).rot('z',s*28).rot('x',-8).at(s*.402,.655,.06),False) for s in(-1,1)]; k.add(torus(.298,.012,GD,32,5).sc(1,1,.78).at(0,.012,0),False); k.add(torus(.172,.014,GD,28,5).sc(1,1,.78).at(0,.72,0),False); k.add(box(.05,.62,.010,GD,.004).rot('x',-9).at(0,.05,.228),False); [k.add(ext(starp(.022,.010),.008,YL,.001).rot('x',-9).at(x,y,z),False) for x,y,z in((-.12,.20,.185),(.12,.28,.172),(-.09,.45,.155),(.09,.55,.146),(.13,.10,.196))]; k.add(tube([(-.10,1.13,-.03),(-.07,1.20,-.09),(0,1.22,-.12),(.07,1.20,-.09),(.10,1.13,-.03)],.045,tone(c,-.08),10,16),'h')
@am('cloak-travel','旅行斗篷','Travel Cloak','绿色兜帽斗篷')
def _(k): c='#4f7a52'; k.add(lathe([(.34,0),(.30,.40),(.22,.90),(.12,1.08)],c,30).warp(lambda v:v*np.c_[1+.05*np.sin(9*np.arctan2(v[:,0],v[:,2]))*(1-v[:,1]/1.1),np.ones(len(v)),(1+.05*np.sin(9*np.arctan2(v[:,0],v[:,2]))*(1-v[:,1]/1.1))*.82])); k.add(sph(1,c,20,14,(.13,.16,.14)).at(0,1.16,-.02),'h'); k.add(sph(1,'#2a3a30',16,12,(.095,.125,.05)).at(0,1.15,.090),False); k.add(torus(1,.10,tone(c,.1),24,6).rot('x',90).sc(.10,.13,.12).at(0,1.15,.105),False); k.add(join([sph(1,GD,10,7,(.022,.022,.012)),sph(1,'#3fb870',8,6,(.012,.012,.008)).at(0,0,.008)]).at(0,1.02,.125),False)
@am('gauntlets-iron','铁手套','Iron Gauntlets','一对铁手套')
def _(k): [k.add(join([lathe([(.062,0),(.042,.09),(.040,.11)],SV,16),torus(.060,.006,GD,18,5).at(0,.006,0),box(.075,.075,.045,SV,.014).at(0,.11,0)]+[tube([(x,.18,0),(x,.215,.004),(x,.235,.016)],[.0105,.010,.008],tone(SV,-.05),7,8) for x in(-.027,-.009,.009,.027)]+[tube([(s*.036,.13,.0),(s*.060,.165,.010)],[.012,.009],tone(SV,-.05),7)]).at(s*.07,0,0),f'{s}') for s in(-1,1)]
@am('boots-speed','疾风靴','Boots of Speed','带小翅膀的靴子')
def _(k):
    for s in(-1,1): k.add(join([tube([(0,.20,-.02),(0,.10,-.02),(0,.045,-.005)],[.052,.045,.044],'#4f8ad0',14,10),sph(1,'#4f8ad0',14,9,(.044,.042,.085)).at(0,.042,.035).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],.006),v[:,2]]),box(.085,.016,.19,'#5a3a26',.006).at(0,0,.018),torus(.052,.010,GD,18,6).at(0,.195,-.02)]).at(s*.075,0,0),f'{s}'); [k.add(leaf(L,.032,WH,.15,.1,4,.5).rot('x',-t).rot('y',180+s*22).at(s*.120,.10+.022*i,-.03),False) for i,(L,t) in enumerate(((.075,10),(.10,26),(.12,44)))]
@am('helm-dragon','龙角头盔','Dragon Helm','龙角造型头盔')
def _(k): c='#a83a34'; k.add(lathe([(.125,0),(.135,.08),(.115,.17),(.06,.225),(0,.235)],c,24)); k.add(box(.17,.040,.05,'#241c22',.012).at(0,.075,.108),False); [k.add(sph(1,'e#ffc84a',8,6,(.016,.009,.006)).at(s*.04,.095,.134),False) for s in(-1,1)]; [k.add(tube([(s*.10,.15,-.01),(s*.17,.20,-.05),(s*.19,.29,-.10),(s*.16,.36,-.12)],[.034,.028,.018,.003],'#f0deb8',10,16),f'h{s}') for s in(-1,1)]; [k.add(ext([(-.03,0),(.03,0),(0,.055)],.016,GD,.003).rot('y',90).at(0,.215-.030*abs(i),-.045*i+.01),False) for i in(-1,0,1,2)]; k.add(ext([(-.05,.0),(.05,.0),(.03,-.06),(0,-.09),(-.03,-.06)][::-1],.05,c,.01).at(0,.06,.110),False)
@am('hood-assassin','刺客兜帽','Assassin Hood','黑色兜帽面罩')
def _(k): c='#3a3a48'; k.add(sph(1,c,24,16,(.135,.155,.15)).at(0,.16,-.01)); k.add(lathe([(.17,0),(.15,.05),(.10,.09)],c,24),'c'); k.add(sph(1,'#1f1e28',18,12,(.095,.095,.05)).at(0,.17,.105),False); k.add(sph(1,'#8a2a34',16,10,(.088,.050,.045)).at(0,.125,.118),False); [k.add(sph(1,'e#e8f0ff',8,5,(.014,.006,.005)).rot('z',s*14).at(s*.036,.190,.150),False) for s in(-1,1)]; k.add(tube([(-.095,.08,.09),(-.105,.18,.095),(-.06,.27,.085),(0,.295,.09),(.06,.27,.085),(.105,.18,.095),(.095,.08,.09)],.014,tone(c,.1),7,30),False)
@am('belt-adventurer','冒险者腰带','Adventurer Belt','挂着小包和药水的腰带')
def _(k): c='#6a4630'; k.add(lathe([(.155,0),(.160,.002),(.160,.043),(.155,.045)],c,32).sc(1.08,1,.8)); k.add(join([box(.055,.055,.012,GD,.006).at(0,-.005,.130),box(.032,.030,.014,c,.002).at(0,.008,.130)]),False); [k.add(join([box(.055,.06,.035,'#9a6a42',.010),box(.058,.028,.038,'#7a5236',.008).at(0,.035,0),sph(.005,GD,6,4).at(0,.040,.020)]).at(0,-.035,.150).rot('y',a),f'p{a}') for a in(52,-52)]; k.add(join([sph(1,'g#f0a0b0',12,8,(.018,.020,.018)),cyl(.006,.016,WL,n=7).at(0,.018,0)]).at(0,-.012,.155).rot('y',95),False); k.add(join([cyl(.008,.09,c,n=8).at(0,-.02,0),box(.016,.10,.006,SV,.002).at(0,-.10,0)]).at(0,-.02,.150).rot('y',-95),False)
# 宝箱
def chest(k,w,h,d,c,m,lock=GD,open_=0,gem=None):
    k.add(box(w,h,d,c,.012)); [k.add(box(.055*w/.6,h+.01,d+.02,m,.006).at(x,-.002,0),False) for x in(-w*.36,w*.36)]; k.add(box(w+.015,.03,d+.015,m,.005).at(0,h-.03,0),False); n=10; A=np.linspace(0,PI,n); R_=d/2; L=join([ext([(R_*math.cos(a),R_*.72*math.sin(a)) for a in A],w,c,.010).rot('y',90)]+[ext([((R_+.010)*math.cos(a),(R_*.72+.010)*math.sin(a)) for a in A],.055*w/.6,m,.004).rot('y',90).at(x,0,0) for x in(-w*.36,w*.36)]+[box(.10,.09,.03,lock,.008).at(0,-.045,d/2+.012),sph(1,gem,9,7,(.018,.018,.010)).at(0,0,d/2+.030) if gem else box(.014,.030,.006,DK,.002).at(0,-.015,d/2+.028)]); k.part('Lid',(0,h,-d/2),L.at(0,h,0),'Lid')
@ch('chest-wood-small','小木箱','Small Wooden Chest','普通小木箱，箱盖可开')
def _(k): chest(k,.42,.20,.28,'#a8743f',IR)
@ch('chest-silver','银宝箱','Silver Chest','银边蓝宝箱，箱盖可开')
def _(k): chest(k,.62,.30,.40,'#3f5a9a',SV,SV,gem='#8ac8ff')
@ch('chest-golden','黄金宝箱','Golden Chest','全金宝箱，箱盖可开')
def _(k): chest(k,.70,.34,.45,'#e8b23a','#f8dc7a','#c83a4a',gem='#ff7a8a'); [k.add(sph(.04,'#f8dc7a',9,6).at(x,.02,z),False) for x in(-.32,.32) for z in(-.20,.20)]
@ch('chest-dark','暗影宝箱','Shadow Chest','紫焰暗影宝箱，箱盖可开')
def _(k): chest(k,.66,.32,.42,'#3a2f4a','#6a5a8a','#4a3a6a',gem='e#c06aff'); [k.add(lathe([(.020,0),(0,.075)],'#6a5a8a',6).rot('z',-s*30).at(s*.31,.36,z),False) for s in(-1,1) for z in(-.12,.12)]
@ch('chest-ice','寒冰宝箱','Ice Chest','冰晶宝箱，箱盖可开')
def _(k): chest(k,.62,.30,.40,'#9ad4ec',WH,'#5aa0d8',gem='e#c8f4ff'); [k.add(lathe([(.03,0),(0,h)],'#c8ecf8',5).rot('z',a).at(x,0,z),False) for x,z,h,a in((-.33,.16,.18,14),(-.36,.05,.12,24),(.33,.12,.20,-14),(.35,-.05,.13,-26))]
@ch('chest-jungle','藤蔓宝箱','Overgrown Chest','爬满藤蔓的旧箱，箱盖可开')
def _(k): chest(k,.62,.30,.40,'#7a6a4a','#5a6a4a','#8a8a5a'); k.add(tube([(-.30,0,.21),(-.18,.14,.215),(-.22,.27,.21),(-.05,.24,.22),(.05,.05,.215),(.22,.12,.22),(.30,.02,.21)],.010,'#5a8a3a',6,34),False); [k.add(leaf(.06,.045,('#6aa84a','#5a9a42')[i%2],.1,.2,4,.3).rot('x',60).rot('z',i*70).at(x,y,.225),False) for i,(x,y) in enumerate(((-.27,.06),(-.17,.17),(-.21,.26),(-.10,.27),(0,.14),(.08,.05),(.18,.11),(.27,.06)))]
@ch('coffer-jewelry','首饰匣','Jewelry Box','八音盒首饰匣，盖可开')
def _(k): c='#b04a6a'; k.add(box(.18,.07,.12,c,.012)); k.add(box(.19,.012,.13,GD,.004),False); k.part('Lid',(0,.072,-.06),join([box(.18,.025,.12,c,.010).at(0,.072,0),box(.10,.004,.05,GD,.002).at(0,.096,0),sph(1,GD,8,6,(.012,.014,.008)).at(0,.075,.062)]),'Lid'); [k.add(sph(.009,GD,7,5).at(x,.004,z),False) for x in(-.08,.08) for z in(-.05,.05)]
# 钥匙
def key(k,c,bow,L=.13,t=((0,.030),(.026,.022))): k.add(join([cyl(.007,L,c,n=9),torus(.009,.004,c,12,5).at(0,L-.006,0)]+[box(w,.014,.008,c,.002).at(w/2,.008+y,0) for y,w in t])); k.add(bow.at(0,L,0),'b')
@ky('key-skeleton','骷髅钥匙','Skeleton Key','骷髅头钥匙')
def _(k): key(k,'#d8ccb0',join([sph(1,'#e8dcc0',14,10,(.030,.030,.022)).at(0,.030,0),box(.030,.014,.022,'#e8dcc0',.004).at(0,.0,.004)]+[sph(.008,DK,7,5).at(s*.011,.030,.018) for s in(-1,1)]))
@ky('key-heart','爱心钥匙','Heart Key','粉色爱心钥匙')
def _(k): key(k,PK,join([ext(heartp(.040),.014,PK,.004).at(0,.034,0),ext(heartp(.020),.018,'#ffe0ec',.002).at(0,.034,0)]))
@ky('key-crystal','水晶钥匙','Crystal Key','发光水晶钥匙')
def _(k): key(k,'#6a8ad0',join([lathe([(0,-.004),(.022,.024),(.016,.050),(0,.072)],'e#9ae8ff',6)]+[lathe([(0,0),(.010,.014),(0,.040)],'e#c8f4ff',5).rot('z',s*52).at(s*.010,.008,0) for s in(-1,1)]))
@ky('key-boss','首领钥匙','Boss Key','带角红眼大钥匙')
def _(k): key(k,'#c8963a',join([sph(1,'#c8963a',16,11,(.045,.042,.024)).at(0,.040,0)]+[sph(1,'e#ff4a3a',8,6,(.011,.008,.008)).rot('z',s*20).at(s*.018,.044,.020) for s in(-1,1)]+[tube([(s*.030,.066,0),(s*.058,.088,0),(s*.056,.122,0)],[.013,.010,.001],'#f0e0c0',8,10) for s in(-1,1)]+[lathe([(.004,0),(0,-.012)][::-1],WH,5).at(x,.024,.020) for x in(-.014,0,.014)]),.17,((0,.045),(.024,.032),(.048,.045)))
@ky('lockpick-set','开锁工具','Lockpick Set','皮卷里的开锁工具')
def _(k): k.add(box(.20,.010,.12,'#7a5236',.004)); k.add(box(.20,.014,.050,'#8a6242',.004).at(0,0,.032),False); [k.add(join([tube([(0,.014,.045),(0,.014,-.03),(dx,.014,-.048)],[.0032,.0024,.0016],GY,6,8),box(.008,.006,.034,(RD,BL,YL,GN,PU,OR)[i],.002).at(0,.013,.042)]).at(-.080+.032*i,0,0),False) for i,dx in enumerate((0,.007,-.007,.010,0,-.010))]
# 药水
def flask(k,prof,c,cork=WL,neck=.075,extra=None,glass='g#e0f0f8'):
    k.add(lathe(prof,glass,20)); L=neck*.80; q=[(max(0,r*.88),y+.004) for r,y in prof if y<=L-.006]; q+=[(.88*float(np.interp(L,[y for _,y in prof],[r for r,_ in prof])),L),(0,L)]; k.add(lathe([(0,.004)]+q,c,18),False); top=prof[-1]; k.add(cyl(top[0]*.95,.022,cork,n=10).at(0,top[1]-.008,0),False); extra and extra(k)
@po('potion-speed','疾跑药水','Speed Potion','黄色闪电药水')
def _(k): flask(k,[(.030,0),(.040,.010),(.024,.085),(.014,.105),(.017,.125)],'e#ffe04a',extra=lambda k:k.add(ext([(-.004,.018),(.010,.018),(.002,.002),(.010,.002),(-.008,-.022),(-.001,-.004),(-.010,-.004)],.004,OR,.001).at(0,.045,.036),False))
@po('potion-strength','力量药水','Strength Potion','橙红方瓶力量药水')
def _(k): k.add(box(.075,.075,.055,'g#ffe0d0',.010)); k.add(box(.063,.052,.043,'#f0602a',.006).at(0,.006,0),False); k.add(cyl(.015,.025,'g#ffe0d0',n=12).at(0,.074,0)); k.add(cyl(.016,.020,WL,n=10).at(0,.095,0),False); k.add(torus(.017,.004,LTH,14,5).at(0,.080,0),False); k.add(box(.040,.034,.003,WH,.004).at(0,.020,.028),False); k.add(join([box(.020,.005,.003,DK,0),box(.005,.012,.004,DK,0).at(-.012,-.0035,0),box(.005,.012,.004,DK,0).at(.012,-.0035,0)]).at(0,.036,.030),False)
@po('potion-invisible','隐身药水','Invisibility Potion','近乎透明的隐身药水')
def _(k): flask(k,[(.022,0),(.045,.020),(.050,.045),(.036,.075),(.013,.095),(.013,.120),(.018,.124)],'g#d8e0ff',neck=.09,extra=lambda k:[k.add(sph(.005,'e#ffffff',7,5).at(x,y,z),False) for x,y,z in((.015,.03,.01),(-.018,.045,-.01),(.006,.060,.012))])
@po('potion-love','爱情药水','Love Potion','心形瓶爱情药水')
def _(k): k.add(ext(heartp(.050),.040,'g#ffe0ec',.012).at(0,.052,0)); k.add(ext(heartp(.040),.026,'#f0508a',.006).at(0,.050,0),False); k.add(cyl(.012,.028,'g#ffe0ec',n=12).at(0,.080,0)); k.add(cyl(.013,.018,WL,n=10).at(0,.102,0),False); k.add(torus(.014,.004,GD,14,5).at(0,.090,0),False)
@po('potion-ice','冰霜药水','Frost Potion','冰棱瓶药水')
def _(k): k.add(lathe([(.020,0),(.046,.022),(.040,.075),(.015,.095),(.018,.118)],'g#d8f4ff',6)); k.add(lathe([(0,.004),(.018,.004),(.040,.022),(.037,.060),(0,.060)],'e#7fd8ff',6),False); k.add(cyl(.015,.020,WL,n=9).at(0,.110,0),False); [k.add(lathe([(.007,0),(0,.034)],WH,5).rot('z',a).at(x,0,z),False) for x,z,a in((-.045,.015,22),(.044,.018,-20),(.02,-.042,0))]
@po('potion-dragon','龙血药水','Dragon Blood Potion','龙爪托着的药水')
def _(k): k.add(sph(.045,'g#ffd0c0',18,12).at(0,.075,0)); k.add(sph(1,'#c8202a',16,10,(.037,.034,.037)).at(0,.068,0),False); k.add(cyl(.013,.030,'g#ffd0c0',n=12).at(0,.115,0)); k.add(cyl(.014,.018,DK,n=10).at(0,.140,0),False); [k.add(tube([(0,.012,0),(.050*math.sin(a),.030,.050*math.cos(a)),(.052*math.sin(a),.070,.052*math.cos(a)),(.040*math.sin(a),.098,.040*math.cos(a))],[.012,.010,.008,.001],GD,7,14),False) for a in(0,TAU/3,2*TAU/3)]; k.add(cyl(.036,.012,GD,n=14),'b')
@po('potion-set-shelf','药水架','Potion Rack','木架上六瓶药水')
def _(k): k.add(box(.44,.020,.12,WL,.004)); [k.add(box(.016,.11,.12,WL,.004).at(s*.215,0,0),f'{s}') for s in(-1,1)]; k.add(box(.44,.014,.12,WL,.003).at(0,.070,0),False); [k.add(join([lathe([(.012,.02),(.026,.030),(.028,.055),(.020,.075),(.010,.090),(.010,.115)],'g#e8f4f8',12),lathe([(0,.024),(.024,.032),(.024,.060),(0,.060)],c,12),cyl(.011,.014,WL,n=8).at(0,.110,0)]).at(-.17+.068*i,0,0),False) for i,c in enumerate((RD,BL,GN,YL,PU,OR))]
# 符文
def rune(id,zh,en,desc,c,gl):
    @ru(id,zh,en,desc)
    def _(k): m=lathe([(0,-.014),(.030,-.014),(.050,0),(.030,.014),(0,.014)],'#6a6e78',9).rot('x',90).sc(1,1.25,1); k.add(m.at(0,.062,0)); [k.add(tube([(x,y,.0165) for x,y in p],.0042,c,5,max(4,4*(len(p)-1)) if len(p)>2 else 2),False) for p in gl(.062)]
S=lambda *P:list(P)
rune('rune-fire','火焰符文','Fire Rune','发红光的火符文石','e#ff7a3a',lambda y:[S((-.016,y-.020),(-.018,y),(0,y+.028)),S((0,y+.028),(.018,y),(.016,y-.020)),S((-.007,y-.018),(0,y+.004)),S((0,y+.004),(.007,y-.018))])
rune('rune-water','水流符文','Water Rune','发蓝光的水符文石','e#5ab8ff',lambda y:[S((-.020,y+d),(-.010,y+d+.008),(0,y+d),(.010,y+d-.008),(.020,y+d)) for d in(-.016,0,.016)])
rune('rune-earth','大地符文','Earth Rune','发绿光的地符文石','e#8ae05a',lambda y:[S((-.018,y-.018),(.018,y-.018)),S((.018,y-.018),(0,y+.022)),S((0,y+.022),(-.018,y-.018)),S((-.012,y-.002),(.012,y-.002))])
rune('rune-wind','疾风符文','Wind Rune','发青光的风符文石','e#a8f0e0',lambda y:[S((-.020,y+.010),(.004,y+.010),(.016,y+.020),(.006,y+.028)),S((-.020,y-.004),(.012,y-.004),(.020,y-.014),(.010,y-.022))])
rune('rune-light','光明符文','Light Rune','发白光的光符文石','e#fff4b0',lambda y:[S((0,y-.028),(0,y+.028)),S((-.022,y),(.022,y)),S((-.013,y-.014),(.013,y+.014)),S((.013,y-.014),(-.013,y+.014))])
rune('rune-dark','暗影符文','Shadow Rune','发紫光的暗符文石','e#c07aff',lambda y:[S((.010,y+.026),(-.014,y+.014),(-.018,y-.006),(-.004,y-.024),(.014,y-.024)),S((.010,y+.026),(-.002,y+.002),(.014,y-.024))])
# 遗物
@ar('goblet-holy','圣杯','Holy Goblet','发光金圣杯')
def _(k): k.add(lathe([(.045,0),(.042,.008),(.010,.020),(.009,.070),(.018,.078),(.050,.100),(.056,.150),(.050,.150),(.044,.108),(0,.100)],GD,24)); k.add(cyl(.050,.004,'e#fff2b0',n=20,b=0).at(0,.142,0),False); [k.add(sph(1,(RD,BL)[i%2],8,6,(.009,.011,.005)).at(0,.125,.054).rot('y',i*60),False) for i in range(6)]; k.add(sph(.013,GD,10,7).at(0,.048,0),False)
@ar('idol-golden','黄金神像','Golden Idol','方脸黄金小神像')
def _(k): k.add(box(.11,.025,.09,'#c8902a',.006)); k.add(box(.08,.075,.06,GD,.012).at(0,.024,0)); k.add(box(.10,.085,.075,GD,.014).at(0,.098,0)); [k.add(sph(1,DK,8,5,(.012,.006,.004)).at(s*.022,.150,.037),False) for s in(-1,1)]; k.add(box(.012,.026,.014,'#c8902a',.003).at(0,.126,.038),False); k.add(box(.050,.010,.006,DK,.002).at(0,.112,.037),False); [k.add(box(.018,.050,.03,'#c8902a',.005).at(s*.056,.115,0),False) for s in(-1,1)]; k.add(join([box(.06,.02,.05,'#c8902a',.005).at(0,.182,0),box(.035,.02,.035,GD,.005).at(0,.200,0)]),'h'); [k.add(tube([(s*.040,.080,.02),(s*.044,.055,.035),(s*.012,.050,.040)],.009,'#c8902a',7,10),False) for s in(-1,1)]
@ar('skull-crystal','水晶头骨','Crystal Skull','发光水晶头骨')
def _(k): c='g#c8ecff'; k.add(sph(1,c,20,14,(.062,.065,.075)).at(0,.095,-.008)); k.add(box(.062,.035,.055,c,.012).at(0,.022,.024),'j'); [k.add(sph(1,'e#7fd8ff',10,7,(.017,.018,.012)).at(s*.025,.088,.055),False) for s in(-1,1)]; k.add(ext([(-.008,0),(.008,0),(0,.018)],.006,'#5a9ac8',0).at(0,.060,.066),False); [k.add(box(.007,.012,.004,WH,.001).at(x,.036,.054),False) for x in(-.022,-.011,0,.011,.022)]
@ar('horn-war','号角','War Horn','金箍牛角号')
def _(k): P=[(-.16,.05,0),(-.08,.035,0),(.02,.045,0),(.11,.085,0),(.16,.150,0)]; k.add(tube(P,[.010,.018,.028,.040,.056],'#e8d8b0',16,24)); [k.add(torus(r,.005,GD,18,5).rot('z',a).at(x,y,0),False) for x,y,r,a in((-.148,.046,.013,-80),(.03,.047,.031,-76),(.152,.140,.054,-34))]; k.add(sph(1,'#5a3a2a',14,8,(.050,.050,.008)).rot('x',90).rot('z',-34).at(.156,.146,0),False); k.add(tube([(-.10,.02,.0),(-.02,-.0+.004,.04),(.08,.05,.02)],.004,LTH,5,14),False)
@ar('ocarina','陶笛','Ocarina','蓝色陶笛')
def _(k): c='#4a7ac0'; k.add(sph(1,c,18,12,(.058,.032,.036)).at(0,.032,0)); k.add(tube([(.01,.040,-.026),(.018,.050,-.060)],[.014,.010],c,9),'m'); [k.add(cyl(.0050,.004,DK,n=8).at(x,.0615-.6*x*x-3*z*z,z),False) for x,z in((-.030,.004),(-.012,.010),(.008,.010),(.028,.004))]; k.add(torus(.0335,.003,GD,20,4).rot('z',90).at(-.020,.032,0),False)
@ar('mask-tribal','部落面具','Tribal Mask','彩绘部落面具')
def _(k): c='#9a5a34'; k.add(sph(1,c,22,14,(.095,.145,.040)).at(0,.15,0)); [k.add(join([sph(1,WH,12,7,(.026,.016,.010)),sph(1,DK,8,5,(.016,.007,.008)).at(0,0,.006)]).rot('z',s*12).at(s*.038,.175,.036),False) for s in(-1,1)]; k.add(box(.018,.07,.024,'#c87a3a',.007).at(0,.115,.038),False); k.add(sph(1,'#241c20',12,7,(.034,.017,.010)).at(0,.075,.034),False); [k.add(box(.008,.012,.006,WH,.001).at(x,.076,.042),False) for x in(-.018,0,.018)]; [k.add(tube([(s*.050,.13-.022*i,.034-.003*i),(s*.080,.145-.022*i,.018)],.004,(RD,YL,CY)[i],5),False) for s in(-1,1) for i in range(3)]; [k.add(leaf(.13,.030,(RD,YL,CY,GN,OR)[i],.1,.1,4,.6).rot('x',-90).rot('z',-a).at(.06*math.sin(math.radians(a)),.25+.03*math.cos(math.radians(a)),-.01),False) for i,a in enumerate((-50,-25,0,25,50))]
@ar('dice-d20','二十面骰','D20 Die','发光数字二十面骰')
def _(k):
    p=(1+5**.5)/2; v=np.array([(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)],float); v*=.030/np.linalg.norm(v[0]); F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; n=v[list(F[0])].mean(0); n/=np.linalg.norm(n); a=np.cross(n,(0,1,0)); s=np.linalg.norm(a); a/=s; t=math.acos(n[1]); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); v=v@(np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K).T; v[:,1]-=v[:,1].min(); k.add(M(v,F,['#7a3ab8']*20)); ed={tuple(sorted((f[i],f[i-1]))) for f in F for i in range(3)}; [k.add(tube([tuple(v[i]),tuple(v[j])],.0011,GD,4),False) for i,j in ed]; from glyph import text; k.add(text('20',.013,'#ffe08a',.17).rot('x',-90).at(0,v[:,1].max()+.0004,.0),False)
@ar('tarot-cards','塔罗牌','Tarot Cards','三张占卜牌')
def _(k): [k.add(join([box(.070,.0025,.118,'#f0e0b8',.001),box(.060,.0030,.108,c,.001),ext(s,.0036,GD,0).rot('x',-90).at(0,.0018,0)]).rot('y',a).at(x,y,z),f'{x}') for x,y,z,a,c,s in((-.085,0,.01,12,'#3a3a7a',starp(.020,.009)),(0,.0,-.006,0,'#7a2f4a',heartp(.020)),(.085,0,.01,-12,'#2f5a4a',[(.018*math.cos(t),.018*math.sin(t)) for t in np.linspace(.9,TAU-.9,14)]+[(.004+.011*math.cos(t),.013*math.sin(t)) for t in np.linspace(TAU-1.1,1.1,10)]))]
@ar('voodoo-doll','布娃娃','Stitched Doll','缝线纽扣布娃娃')
def _(k): c='#c8a878'; k.add(sup(c,16,11,(.050,.050,.034),.85).at(0,.175,0)); k.add(sup(c,14,10,(.036,.055,.026),.8).at(0,.090,0)); [k.add(tube([(s*.025,.120,0),(s*.075,.105,.004)],[.017,.015],c,9),f'a{s}') for s in(-1,1)]; [k.add(tube([(s*.016,.050,0),(s*.026,.0,.004)],[.018,.017],c,9).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],0),v[:,2]]),f'l{s}') for s in(-1,1)]; k.add(join([cyl(.011,.004,RD,n=12,base=False).rot('x',90).at(-.018,.182,.034),box(.018,.004,.004,DK,0,False).rot('z',45).at(.018,.182,.034),box(.018,.004,.004,DK,0,False).rot('z',-45).at(.018,.182,.034)]),False); k.add(tube([(-.020,.155,.032),(.020,.155,.032)],.0018,DK,4),False); [k.add(box(.002,.010,.003,DK,0).at(x,.150,.033),False) for x in(-.014,-.005,.005,.014)]; k.add(ext(heartp(.014),.006,RD,.002).at(.010,.105,.026),False)
@ar('totem-carved','木雕小图腾','Carved Totem','三层动物木图腾')
def _(k): k.add(cyl(.05,.02,WD,n=14,b=.004)); [k.add(join([cyl(.040,.075,c,n=14,b=.008).at(0,y,0)]+[join([sph(1,WH,8,5,(.009,.009,.005)),sph(1,DK,6,4,(.005,.005,.004)).at(0,0,.004)]).at(s*.015,y+.048,.037) for s in(-1,1)]+[lathe([(.008,0),(0,.018)],YL,6).rot('x',90).at(0,y+.032,.036)]+[leaf(.05,.030,c,.1,.1,3,.4).rot('x',-20).rot('y',s*90).at(s*.030,y+.05,0) for s in(-1,1)]),f'{i}') for i,(y,c) in enumerate(((.02,'#a8563a'),(.092,'#4a8a7a'),(.164,'#c8963a')))]
# 探险
@ex('grappling-hook','飞爪','Grappling Hook','带绳的三爪钩')
def _(k): k.add(cyl(.012,.14,IR,n=9).at(0,.10,0)); [k.add(tube([(0,.235,0),(.05*math.sin(a),.250,.05*math.cos(a)),(.085*math.sin(a),.200,.085*math.cos(a)),(.095*math.sin(a),.150,.095*math.cos(a))],[.010,.010,.009,.001],IR,7,16),'h') for a in(0,TAU/3,2*TAU/3)]; k.add(torus(.014,.004,IR,12,5).rot('x',90).at(0,.092,0),False); [k.add(torus(.085-.004*i,.0085,'#c8a872',26,6).at(.012*(-1)**i,.009+.015*i,0),'r' if i in(0,3) else False) for i in range(4)]; k.add(tube([(.07,.06,0),(.04,.10,.03),(0,.082,0)],.008,'#c8a872',6,12),False)
@ex('bedroll','铺盖卷','Bedroll','捆好的铺盖卷')
def _(k): k.add(cyl(.10,.55,'#7a8a5a',n=20,b=.014,base=False).rot('z',90).at(0,.10,0)); [k.add(join([torus(r,.006,'#5a6a42',22,4).rot('z',90) for r in(.03,.055,.08)]).at(s*.275,.10,0),False) for s in(-1,1)]; [k.add(torus(.102,.010,LTH,24,5).rot('z',90).at(x,.10,0),False) for x in(-.15,.15)]; k.add(tube([(-.15,.20,0),(-.08,.27,0),(.08,.27,0),(.15,.20,0)],.009,LTH,7,16),False)
@ex('backpack-adventurer','冒险背包','Adventurer Backpack','挂满装备的大背包')
def _(k): c='#8a6a42'; k.add(sup(c,20,14,(.17,.21,.11),.7).at(0,.22,0)); k.add(sup(tone(c,-.12),18,8,(.16,.06,.115),.7).at(0,.38,.008),False); [k.add(sup(tone(c,-.06),12,8,(.055,.065,.040),.7).at(s*.165,.14,.03),f'p{s}') for s in(-1,1)]; k.add(sup(tone(c,-.06),14,8,(.09,.07,.035),.7).at(0,.14,.11),'f'); [k.add(box(.016,.18,.008,LTH,.003).at(s*.06,.25,.112),False) for s in(-1,1)]; k.add(cyl(.050,.36,'#5a7a8a',n=16,b=.010,base=False).rot('z',90).at(0,.475,0),'r'); [k.add(torus(.052,.007,LTH,18,5).rot('z',90).at(x,.475,0),False) for x in(-.09,.09)]; k.add(join([cyl(.012,.20,WL,n=7),cyl(.030,.006,GY,n=14).at(0,.19,0)]).rot('z',-12).at(-.205,.12,-.02),False); k.add(join([sph(1,'#c87a4a',10,7,(.035,.045,.022)),cyl(.010,.018,WL,n=8).at(0,.040,0)]).at(.215,.24,.02),False); [k.add(tube([(s*.08,.36,-.09),(s*.10,.24,-.145),(s*.09,.06,-.09)],.014,LTH,7,14),False) for s in(-1,1)]
@ex('book-monster','怪物图鉴','Monster Compendium','长眼睛的魔法书')
def _(k): c='#6a3a6a'; k.add(box(.18,.060,.24,'#f0e4c8',.004).at(0,.010,0)); [k.add(box(.195,.012,.255,c,.004).at(0,y,0),f'{y}') for y in(0,.066)]; k.add(box(.014,.078,.255,c,.004).at(-.095,0,0),False); k.add(join([sph(1,WH,14,8,(.034,.016,.026)),sph(1,'#e8a030',12,7,(.018,.010,.018)).at(0,.008,0),sph(1,DK,8,5,(.006,.006,.015)).at(0,.013,0)]).at(.005,.078,-.01),False); k.add(torus(.036,.007,tone(c,-.12),20,5).sc(1,1,.8).at(.005,.079,-.01),False); [k.add(lathe([(.006,0),(0,-.022)][::-1],WH,5).at(.098,.066,z),False) for z in(-.09,-.045,0,.045,.09)]; [k.add(lathe([(.006,0),(0,.022)],WH,5).at(.098,.012,z),False) for z in(-.067,-.022,.022,.067)]; [k.add(box(.026,.082,.026,GD,.003).at(x,-.002,z),False) for x,z in((.088,-.118),(.088,.118))]
@ex('lantern-magic','萤火虫灯','Firefly Lantern','装着萤火虫的玻璃灯')
def _(k): k.add(lathe([(.055,0),(.060,.010),(.055,.020)],GD,18)); k.add(lathe([(.050,.020),(.058,.060),(.050,.130)],'g#d8f4e0',18)); k.add(lathe([(.056,.130),(.040,.155),(.012,.165),(0,.168)],GD,18)); k.add(torus(.022,.004,GD,16,5).rot('x',90).at(0,.186,0),False); [k.add(sph(.0065,'e#e8ff6a',7,5).at(.028*math.sin(i*2.4),.045+.012*i,.028*math.cos(i*2.4)),False) for i in range(7)]; [k.add(tube([(.056*math.cos(a),.020,.056*math.sin(a)),(.062*math.cos(a),.070,.062*math.sin(a)),(.054*math.cos(a),.130,.054*math.sin(a))],.0032,GD,5,8),False) for a in(0,PI/2,PI,3*PI/2)]
@ex('compass-magic','星象罗盘','Astral Compass','浮空指针的星象罗盘，指针可转')
def _(k): k.add(lathe([(.045,0),(.055,.008),(.055,.022),(.048,.024),(.046,.014),(0,.014)],GD,28)); k.add(cyl(.046,.003,'#2a3a6a',n=26,b=0).at(0,.014,0),False); [k.add(ext(starp(.006,.0025,4),.002,WH,0).rot('x',-90).at(.034*math.sin(a),.0180,.034*math.cos(a)),False) for a in np.arange(8)*TAU/8]; k.part('Needle',(0,.024,0),join([ext([(0,.036),(.007,0),(-.007,0)],.003,'e#7fe8ff',0).rot('x',-90),ext([(0,-.036),(-.007,0),(.007,0)],.003,RD,0).rot('x',-90),sph(.005,GD,7,5)]).at(0,.024,0),False)
@ex('flag-explorer','探险旗','Explorer Flag','插在石堆里的探险旗')
def _(k): k.add(cyl(.016,1.25,WL,n=8)); k.add(ext([(0,0),(.46,-.10),(0,-.26)][::-1],.014,OR,.002).at(.012,1.22,0),False); k.add(ext(starp(.055,.024),.018,WH,0).at(.13,1.10,0),False); [k.add(rock(r,tone('#a8a49a',.06*(-1)**i),i).at(x,r*.5,z),'r') for i,(x,z,r) in enumerate(((.07,.04,.09),(-.08,.03,.08),(0,-.08,.085),(.02,.10,.06)))]; k.h['f']=[box(.46,.26,.02,OR,0).at(.23,.96,0).v]
