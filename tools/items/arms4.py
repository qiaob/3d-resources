"""第四批武器：短兵、长兵、棍棒、鞭锤、弓弩、古董火器、忍具和投掷物"""
from kit import *
from pickups import starp,heartp
from living import sup
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
STL,DST,WAL,BRS,LTH='#d4dbe2','#8a94a0','#7a4e34','#d8a84a','#6a4630'
def dm(*t,**kw): return lambda *a,**k:item(*a[:3],'weapons',a[3],**(dict(themes=('武器',)+t,origin='grip',q=.0007)|kw|k))
kn,bl,pl,st,fl,bw,gn,nj,th=dm('刀剑','短兵'),dm('刀剑'),dm('长兵'),dm('棍棒'),dm('锤鞭'),dm('弓弩'),dm('火器'),dm('忍具'),dm('投掷')
def grip(L,r=.014,c=LTH,wrap=None,pom=GD,y=0):
    """握把：从 y 往下 L"""
    m=[cyl(r,L,c,n=10).at(0,y-L,0)]; wrap and m.extend(torus(r*1.05,r*.22,wrap,10,4).at(0,y-L+L*(i+.5)/6,0) for i in range(6)); pom and m.append(sph(r*1.5,pom,10,7).at(0,y-L-.004,0)); return join(m)
def guard(w,c=GD,h=.018,d=.032,y=0): return box(w,h,d,c,.005).at(0,y,0)
def edge(P,t,c=STL,b=None): return ext(P,t,c,b if b is not None else t*.38)
def two(w0,w1,L,tip=.10): return [(-w0,0),(w0,0),(w1,L-tip),(0,L),(-w1,L-tip)]
# 短刀
@kn('knife-hunting','猎刀','Hunting Knife','木柄锯背猎刀')
def _(k): k.add(edge([(-.018,0),(.018,0),(.020,.13),(.012,.18),(-.006,.215),(-.018,.15),(-.012,.14),(-.018,.13),(-.012,.12),(-.018,.11),(-.012,.10),(-.018,.09)],.007).at(0,.02,0),'b'); k.add(box(.055,.014,.022,BRS,.004).at(0,.008,0)); k.add(sup(WAL,12,9,(.016,.060,.013),.75).at(0,-.045,0)); [k.add(sph(.004,BRS,6,4).at(0,y,.012),False) for y in(-.02,-.07)]
@kn('knife-kitchen-chef','厨刀','Chef Knife','宽刃厨刀',themes=('武器','短兵','厨房'))
def _(k): k.add(edge([(-.020,0),(.026,0),(.026,.03),(.022,.13),(.004,.21),(-.020,.215)],.004,b=.001).at(0,.0,0),'b'); k.add(box(.026,.115,.018,DK,.007).at(-.006,-.115,0)); [k.add(sph(.0035,CHR_,6,4).at(-.006,y,.009),False) for y in(-.02,-.055,-.09)]
CHR_='#c8d0d8'
@kn('cleaver-butcher','剁骨刀','Butcher Cleaver','厚背剁骨刀',themes=('武器','短兵','厨房'))
def _(k): k.add(edge([(-.045,0),(.045,0),(.050,.18),(-.045,.18)],.009).at(.01,.01,0),'b'); k.add(cyl(.010,.012,DK,n=12,base=False).rot('x',90).at(-.020,.165,0),False); k.add(cyl(.015,.13,WAL,n=10,b=.004).at(-.015,-.13,0)); k.add(torus(.015,.004,BRS,12,5).at(-.015,-.008,0),False)
@kn('karambit','爪刀','Karambit','弯爪形小刀')
def _(k): A=np.linspace(0,1.5,9); k.add(edge([(.10-.10*math.cos(a),.13*math.sin(a)) for a in A]+[(.10-.066*math.cos(a)*(1-.0*a),.095*math.sin(a)) for a in A[::-1]][1:],.006).at(-.02,.02,0),'b'); k.add(tube([(0,.03,0),(-.012,-.03,0),(.004,-.09,0)],[.013,.015,.012],'#3a4048',10,14)); k.add(torus(.018,.0055,'#3a4048',16,6).rot('x',90).at(.008,-.115,0),'r')
@kn('butterfly-knife','蝴蝶刀','Butterfly Knife','展开的蝴蝶刀，双柄可转')
def _(k): k.add(edge([(-.010,0),(.012,0),(.012,.08),(-.002,.125),(-.010,.09)],.005).at(0,.005,0),'b'); [k.part(n,(s*.008,0,0),join([box(.012,.125,.012,'#c8505a',.003).at(s*.009,-.125,0)]+[cyl(.0035,.013,DK,n=8,base=False).rot('x',90).at(s*.009,-.025-.025*i,0) for i in range(4)]),n) for s,n in((-1,'Handle_L'),(1,'Handle_R'))]
@kn('bayonet','刺刀','Bayonet','带卡环的长刺刀')
def _(k): k.add(edge(two(.012,.010,.26,.05),.007),'b'); k.add(box(.06,.014,.018,DST,.004).at(.012,-.012,0)); k.add(torus(.013,.004,DST,14,5).at(.036,-.006,0),False); k.add(sup('#5a6a4a',12,9,(.013,.058,.011),.7).at(0,-.068,0))
@kn('parrying-dagger','左手短剑','Parrying Dagger','三叉护手短剑')
def _(k): k.add(edge(two(.013,.008,.28,.06),.008),'b'); [k.add(tube([(0,-.01,0),(s*.045,-.005,0),(s*.060,.055,0)],[.008,.0075,.003],BRS,8,14),False) for s in(-1,1)]; k.add(guard(.05,BRS,.016,.026,-.016)); k.add(tube([(0,-.012,.016),(0,-.05,.040),(0,-.10,.016)],.005,BRS,7,14),False); k.add(grip(.10,.011,DK,GY,BRS,-.012))
@kn('jeweled-dagger','宝石匕首','Jeweled Dagger','镶宝石礼仪匕首')
def _(k): k.add(edge([(-.014,0),(.014,0),(.020,.05),(.010,.16),(0,.20),(-.010,.16),(-.020,.05)],.009),'b'); k.add(join([box(.09,.014,.022,GD,.005).at(0,-.012,0)]+[sph(.010,GD,8,6).at(s*.048,-.005,0) for s in(-1,1)])); k.add(sph(1,'#d8304a',9,6,(.009,.009,.007)).at(0,-.004,.012),False); k.add(cyl(.011,.075,PU,n=10).at(0,-.088,0)); [k.add(torus(.0115,.0022,GD,12,4).at(0,-.025-.018*i,0),False) for i in range(4)]; k.add(sph(.016,'#3f7ae0',9,6).at(0,-.098,0),'p')
# 刀剑
@bl('sword-gladius','罗马短剑','Gladius','宽刃罗马短剑')
def _(k): k.add(edge([(-.024,0),(.024,0),(.020,.20),(.026,.36),(0,.50),(-.026,.36),(-.020,.20)],.012),'b'); k.add(sup('#e8d8b0',14,8,(.042,.018,.022),.7).at(0,-.008,0)); k.add(cyl(.015,.10,'#e8d8b0',n=10).at(0,-.12,0)); [k.add(torus(.0155,.004,'#d8c498',12,5).at(0,-.045-.022*i,0),False) for i in range(3)]; k.add(sph(.030,'#e8d8b0',14,9).at(0,-.145,0),'p')
@bl('sword-falchion','宽刃弯刀','Falchion','前宽后窄的弯刀')
def _(k): k.add(edge([(-.022,0),(.022,0),(.026,.35),(.050,.55),(.040,.64),(-.010,.72),(-.026,.60),(-.022,.35)],.011),'b'); k.add(guard(.17,DST,.018,.026,-.016)); k.add(grip(.13,.014,LTH,'#4a2f20',DST,-.014))
@bl('sword-khopesh','镰形剑','Khopesh','古埃及镰形剑')
def _(k): C=CubicSpline(np.linspace(0,1,6),np.array([(0,0),(0,.20),(-.040,.31),(-.020,.43),(.060,.52),(.150,.54)])); T=np.linspace(0,1,22); p=C(T); d=C(T,1); n=np.c_[-d[:,1],d[:,0]]/np.linalg.norm(d,axis=1)[:,None]; w=np.interp(T,[0,.3,.6,.85,1],[.012,.013,.026,.020,.001])[:,None]; k.add(edge([tuple(q) for q in p-n*w]+[tuple(q) for q in (p+n*w)[::-1][1:]],.010,BRS),'b'); k.add(sph(.018,BRS,10,7).at(0,-.004,0)); k.add(grip(.12,.013,BL,GD,GD,-.008))
@bl('sword-claymore','苏格兰大剑','Claymore','四叶护手双手大剑')
def _(k): k.add(edge(two(.026,.020,1.02,.10),.011),'b'); k.add(edge([(-.006,0),(.006,0),(.004,.70),(-.004,.70)],.0125,DST,0),False); [k.add(join([box(.15,.018,.022,DST,.005,False).rot('z',s*28).at(s*.065,.016,0)]+[torus(.012,.005,DST,12,5).rot('x',90).at(s*.142+dx,.056+dy,0) for dx,dy in((0,0),(.014*s,.018),(-.008*s,.020))]),f'g{s}') for s in(-1,1)]; k.add(grip(.27,.015,LTH,'#4a2f20',DST,-.004))
@bl('sword-cutlass-pirate','海盗弯刀','Pirate Cutlass','护碗海盗弯刀',themes=('武器','刀剑','海盗'))
def _(k): k.add(edge([(-.018,0),(.020,0),(.026,.25),(.056,.52),(.075,.60),(.030,.52),(-.002,.30)],.010),'b'); m=sph(1,BRS,18,10,(.050,.050,.045)).at(0,-.045,0); k.add(tube([(0,-.008,.010),(.038,-.030,.02),(.045,-.075,.015),(.006,-.13,0)],[.014,.018,.014,.006],BRS,8,16,flat=.4),'g'); k.add(sph(1,BRS,16,8,(.045,.012,.040)).at(0,-.004,0)); k.add(grip(.12,.013,DK,None,BRS,-.012))
@bl('sword-odachi','野太刀','Odachi','超长野太刀',themes=('武器','刀剑','日式'))
def _(k): P=[(.0,0,0),(.004,.40,0),(.022,.80,0),(.060,1.20,0)]; C=CubicSpline(np.linspace(0,1,4),np.array(P)); T=np.linspace(0,1,14); k.add(edge([(C(t)[0]-.016*(1-.2*t),C(t)[1]) for t in T][::-1]+[(C(t)[0]+.016*(1-.2*t),C(t)[1]) for t in T[:-1]]+[(.052,1.17)],.008),'b'); k.add(cyl(.040,.009,DK,n=8).at(0,-.009,0)); k.add(cyl(.0155,.34,WH,n=10).at(0,-.35,0)); [k.add(join([box(.034,.007,.031,'#2f3a5a',0,False).rot('z',s*35) for s in(-1,1)]).at(0,-.035-.036*i,0),False) for i in range(9)]; k.add(cyl(.018,.018,GD,n=10).at(0,-.358,0),False)
@bl('sword-chinese-ninering','九环刀','Nine-ring Broadsword','刀背穿环的九环刀',themes=('武器','刀剑','古风'))
def _(k): k.add(edge([(-.024,0),(.024,0),(.044,.40),(.060,.56),(.022,.68),(-.030,.64),(-.030,.10)],.010),'b'); [k.add(torus(.014,.0032,GD,12,4).rot('x',90).at(-.034,.13+.056*i,0),False) for i in range(9)]; k.add(cyl(.045,.010,GD,n=18).at(0,-.010,0)); k.add(grip(.16,.014,RD,GD,GD,-.010)); k.add(join([box(.05,.13,.004,RD,.001).rot('z',18).at(.022,-.32,0),box(.05,.13,.004,OR,.001).rot('z',-12).at(-.016,-.31,.004)]),False)
@bl('sword-butterfly-pair','蝴蝶双刀','Butterfly Swords','一对宽短双刀',themes=('武器','刀剑','古风'))
def _(k): [k.add(join([edge([(-.020,0),(.034,0),(.040,.26),(.0,.34),(-.020,.28)],.009),box(.09,.014,.024,BRS,.004).at(0,-.012,0),tube([(.040,-.006,0),(.052,-.06,0),(.036,-.12,0),(0,-.125,0)],.006,BRS,7,16),cyl(.013,.115,WAL,n=10).at(0,-.125,0)]).rot('z',-s*8).at(s*.09,0,0),f'{s}') for s in(-1,1)]
@bl('sword-toy-foam','泡沫剑','Foam Sword','儿童泡沫玩具剑',themes=('武器','玩具'))
def _(k): k.add(edge(two(.032,.030,.55,.07),.034,CY,.012),'b'); k.add(box(.17,.034,.046,YL,.014).at(0,-.032,0)); k.add(cyl(.021,.13,RD,n=12,b=.005).at(0,-.16,0)); k.add(sph(.030,YL,12,8).at(0,-.17,0),'p')
@bl('sword-cane','手杖剑','Sword Cane','银头手杖剑，剑鞘可拔')
def _(k): k.add(edge(two(.007,.004,.58,.05),.006),'b'); k.add(cyl(.013,.14,DK,n=10).at(0,-.14,0)); k.add(sph(.026,CHR_,14,9).at(0,-.155,0),'p'); k.add(torus(.0135,.004,GD,12,5).at(0,-.006,0),False); k.part('Sheath',(0,0,0),join([cyl(.0135,.74,DK,n=10).at(.10,-.10,0),cyl(.012,.03,CHR_,n=10).at(.10,-.115,0),torus(.0138,.003,GD,12,5).at(.10,.62,0)]),'Sheath')
# 长兵
def shaft(L,c=WAL,r=.016,y=0): return cyl(r,L,c,n=9).at(0,y-L*.45,0)
@pl('naginata','薙刀','Naginata','弯刃长柄薙刀',themes=('武器','长兵','日式'))
def _(k): k.add(shaft(1.7,'#6a2a2a')); T=1.7*.55; k.add(edge([(-.014,0),(.014,0),(.026,.22),(.055,.40),(.012,.32),(-.010,.16)],.010).at(0,T,0),'b'); k.add(cyl(.028,.012,GD,n=14).at(0,T-.012,0),False); [k.add(torus(.017,.004,GD,12,4).at(0,T-.04-.05*i,0),False) for i in range(3)]; k.add(cyl(.018,.05,IR,n=9).at(0,-1.7*.45-.01,0),False)
@pl('glaive','长柄刀','Glaive','欧式长柄刀')
def _(k): k.add(shaft(1.75)); T=1.75*.55; k.add(edge([(-.018,0),(.018,0),(.050,.10),(.056,.34),(.0,.52),(-.012,.36),(-.040,.26),(-.018,.20)],.012).at(0,T,0),'b'); k.add(cyl(.021,.10,DST,n=9).at(0,T-.09,0),False); k.add(cyl(.018,.05,DST,n=9).at(0,-1.75*.45-.01,0),False)
@pl('partisan','阔头枪','Partisan','阔刃带翼长枪')
def _(k): k.add(shaft(1.75)); T=1.75*.55; k.add(edge([(-.016,0),(.016,0),(.026,.05),(.095,.09),(.060,.02+.13),(.044,.18),(.030,.32),(0,.46),(-.030,.32),(-.044,.18),(-.060,.15),(-.095,.09),(-.026,.05)],.012).at(0,T,0),'b'); k.add(cyl(.021,.10,GD,n=9).at(0,T-.09,0),False); k.add(lathe([(.020,-.10),(.045,-.17),(.020,-.05)][::1],RD,10).at(0,T,0),False)
@pl('pitchfork-battle','三尖战叉','Battle Fork','农民起义战叉',themes=('武器','长兵','乡村'))
def _(k): k.add(shaft(1.6,'#a8743f')); T=1.6*.55; k.add(tube([(-.09,T+.10,0),(-.075,T+.03,0),(0,T,0),(.075,T+.03,0),(.09,T+.10,0)],.010,IR,7,18),'f'); [k.add(cyl(.009,h,IR,n=7,r2=.001).at(x,T+y,0),f'{x}') for x,y,h in((-.09,.09,.24),(0,-.01,.38),(.09,.09,.24))]; k.add(cyl(.020,.08,IR,n=9).at(0,T-.07,0),False)
@pl('war-scythe-reaper','死神镰刀','Reaper Scythe','骨柄大镰刀',themes=('武器','长兵','恐怖'))
def _(k): k.add(tube([(0,-.75,0),(.03,-.2,0),(-.02,.4,0),(.01,.95,0)],[.016,.018,.017,.016],'#4a3a40',9,24)); A=np.linspace(0,1.35,12); k.add(edge([(.66*math.sin(a),-.52*(1-math.cos(a))) for a in A]+[(.60*math.sin(a)-.0,-.10-.44*(1-math.cos(a))) for a in A[::-1]][1:],.012,DST).at(0,.98,0),'b'); k.add(sph(1,'#efe6d0',14,9,(.045,.050,.045)).at(0,.96,0),'s'); [k.add(sph(.011,DK,7,5).at(s*.018,.965,.038),False) for s in(-1,1)]; k.add(tube([(.01,.10,0),(.07,.13,0)],[.012,.013],'#4a3a40',7),False); [k.add(torus(.020,.005,'#8a2a34',12,4).at(0,y,0),False) for y in(.80,.84,.88)]
@pl('trident-fishing','渔叉','Fishing Spear','绑绳三齿渔叉',themes=('武器','长兵','海洋'))
def _(k): k.add(shaft(1.55,'#c09058',.014)); T=1.55*.55; [k.add(tube([(s*.004,T-.04,0),(s*.035,T+.05,0),(s*.035,T+.22,0)],[.006,.006,.002],DST,6,12),f'{s}') for s in(-1,0,1)]; [k.add(ext([(0,0),(.016,-.024),(.004,-.020)],.004,DST,0).at(s*.036,T+.20,0),False) for s in(-1,0,1)]; [k.add(torus(.016,.004,'#e8dcc0',12,4).at(0,T-.05+.010*i,0),False) for i in range(6)]
@pl('lance-carousel','彩虹骑枪','Rainbow Lance','糖果条纹骑枪',themes=('武器','长兵','糖果'))
def _(k): n=7; C=(RD,OR,YL,GN,CY,BL,PU); [k.add(lathe([(.062-.0085*i,.16*i),(.062-.0085*(i+1),.16*(i+1))],C[i],14),'c' if i in(0,6) else False) for i in range(n)]; k.h['m']=[lathe([(.062,0),(.004,1.12)],WH,10).v]; k.add(sph(.012,GD,8,6).at(0,1.12,0),False); k.add(lathe([(.03,-.02),(.11,.0),(.03,.04)],GD,20)); k.add(grip(.16,.019,WH,PK,GD,-.02))
# 棍棒
@st('baton-police','警棍','Police Baton','带侧柄警棍')
def _(k): k.add(cyl(.016,.56,DK,n=12,b=.005).at(0,-.12,0)); k.add(cyl(.013,.10,DK,n=10,base=False).rot('z',90).at(.055,0,0) ,'h'); k.add(sph(.018,DK,10,7).at(.108,0,0),False); [k.add(torus(.0165,.0025,GY,12,4).at(0,y,0),False) for y in(-.09,.41)]
@st('staff-monk','齐眉棍','Quarterstaff','两头包铁的白蜡棍',themes=('武器','棍棒','古风'))
def _(k): k.add(cyl(.016,1.7,'#d8b478',n=10).at(0,-.85,0)); [k.add(cyl(.018,.16,DST,n=10).at(0,y,0),False) for y in(-.86,.70)]; [k.add(torus(.017,.004,RD,12,4).at(0,-.06+.02*i,0),False) for i in range(7)]
@st('club-bone','大骨棒','Bone Club','原始人大骨棒',themes=('武器','棍棒','史前'))
def _(k): b='#f0e6cc'; k.add(lathe([(.020,-.12),(.018,.10),(.024,.32),(.030,.40)],b,12)); [k.add(sph(r,b,12,9).at(s*x,y,0),'e' if y>0 else 'f') for s in(-1,1) for x,y,r in((.030,.43,.042),(.017,-.135,.024))]; [k.add(torus(.0205,.004,LTH,12,4).at(0,-.06+.014*i,0),False) for i in range(5)]
@st('club-cactus','仙人掌棒','Cactus Club','带刺仙人掌棒',themes=('武器','棍棒','沙漠'))
def _(k): c='#5a9a5a'; k.add(sup(c,18,14,(.062,.20,.062),.85).at(0,.24,0).warp(lambda v:v*np.c_[1-.07*np.abs(np.sin(4*np.arctan2(v[:,0],v[:,2]))),np.ones(len(v)),1-.07*np.abs(np.sin(4*np.arctan2(v[:,0],v[:,2])))])); g=[(i*2.4,.08+.020*i) for i in range(17)]; [k.add(lathe([(.004,0),(0,.020)],WH,4).rot('x',90).at(0,0,.058*math.sqrt(max(.1,1-((y-.24)/.21)**2))).rot('y',math.degrees(a)).at(0,y,0),False) for a,y in g]; k.add(cyl(.017,.16,LTH,n=9).at(0,-.11,0),'h'); k.add(join([sph(1,PK,8,6,(.022,.014,.022)),sph(.008,YL,6,4).at(0,.010,0)]).at(0,.445,0),False)
@st('paddle-cricket','木拍棒','Paddle Club','厚木拍')
def _(k): k.add(edge([(-.035,0),(.035,0),(.055,.06),(.055,.42),(-.055,.42),(-.055,.06)],.030,'#e0b878',.008).at(0,.02,0),'b'); k.add(cyl(.016,.24,RD,n=10,b=.004).at(0,-.20,0)); [k.add(box(.114,.012,.034,BL,.004).at(0,y,0),False) for y in(.32,.36)]
@st('pan-frying-weapon','平底锅武器','Battle Pan','加固平底锅',themes=('武器','棍棒','厨房'))
def _(k): k.add(join([cyl(.13,.032,DK,n=28,b=.008,base=False).rot('x',90),cyl(.112,.036,'#3a404c',n=26,b=.002,base=False).rot('x',90).at(0,0,.002)]).at(0,.24,0)); [k.add(sph(.010,GY,7,5).at(.122*math.cos(a),.24+.122*math.sin(a),.014),False) for a in np.arange(10)*TAU/10]; k.add(box(.022,.25,.014,DST,.004).at(0,-.12,0),'h'); k.add(sup(RD,12,8,(.017,.058,.013),.7).at(0,-.075,0),False)
@st('umbrella-weapon','雨伞剑','Battle Umbrella','收拢的黑伞')
def _(k): k.add(lathe([(.012,.0),(.042,.10),(.038,.30),(.016,.58),(.010,.62)],DK,16).warp(lambda v:v*np.c_[1+.10*np.sin(8*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.10*np.sin(8*np.arctan2(v[:,0],v[:,2]))])); k.add(cyl(.006,.13,CHR_,n=7,r2=.002).at(0,.60,0),'t'); k.add(tube([(0,.02,0),(0,-.16,0),(.02,-.205,0),(.055,-.20,0),(.066,-.16,0)],[.010,.011,.012,.012,.011],WAL,9,24),'h'); k.add(torus(.040,.004,RD,16,4).at(0,.22,0),False)
# 锤鞭
@fl('hammer-gavel','法官大锤','Giant Gavel','巨大法官木槌')
def _(k): k.add(join([lathe([(.085,-.15),(.095,-.14),(.095,-.09),(.075,-.08),(.075,.08),(.095,.09),(.095,.14),(.085,.15),(0,.15)],WAL,20),cyl(.085,.004,WAL,n=20).at(0,-.152,0)]).rot('z',90).at(0,.52,0)); [k.add(torus(.077,.007,GD,20,5).rot('z',90).at(x,.52,0),False) for x in(-.05,.05)]; k.add(lathe([(.018,-.30),(.022,-.28),(.014,-.24),(.016,.0),(.013,.45)],'#8a5a3c',12),'h')
@fl('hammer-gear','齿轮战锤','Gear Hammer','蒸汽朋克齿轮锤',themes=('武器','锤鞭','蒸汽朋克'))
def _(k): n=12; P=[]; [P.extend([(r*math.cos(a+d),r*math.sin(a+d)) for r,d in((.115,-.17),(.145,-.10),(.145,.10),(.115,.17))]) for a in np.arange(n)*TAU/n]; k.add(ext(P,.10,BRS,.010).at(0,.58,0)); k.add(cyl(.060,.13,'#a8743a',n=20,b=.008,base=False).rot('x',90).at(0,.58,0),False); k.add(cyl(.030,.14,'e#8fe8ff',n=16,base=False).rot('x',90).at(0,.58,0),False); k.add(cyl(.017,.75,IR,n=10).at(0,-.28,0),'h'); [k.add(torus(.018,.005,BRS,12,5).at(0,y,0),False) for y in(-.26,-.10,.12,.40)]; k.add(tube([(.02,.10,0),(.06,.25,0),(.05,.42,0)],.007,'#c86a3a',7,14),False)
@fl('meteor-chain','流星锤','Chain Mace','双头链流星锤')
def _(k): k.add(cyl(.015,.28,LTH,n=10).at(0,-.14,0)); k.add(sph(.020,IR,10,7).at(0,.145,0),False); L=[(0,.17),(.03,.21),(.075,.235),(.125,.235),(.170,.205),(.195,.155),(.205,.10)]; [k.add(torus(.018,.005,GY,10,4,1).rot('x',90 if i%2 else 0).rot('z',a).at(x,y,0),False) for i,((x,y),a) in enumerate(zip(L,(70,45,15,-15,-50,-75,-85)))]; k.add(sph(.060,DST,16,11).at(.21,.015,0),'m'); [k.add(lathe([(.012,0),(0,.034)],IR,6).rot('x',math.degrees(math.acos(1-2*(i+.5)/16))).rot('y',i*137.5).at(.21,.015,0).warp(lambda v,i=i:v+.056*V(math.sin(math.acos(1-2*(i+.5)/16))*math.sin(i*2.4),math.cos(math.acos(1-2*(i+.5)/16)),math.sin(math.acos(1-2*(i+.5)/16))*math.cos(i*2.4))),False) for i in range(16)]
@fl('whip-vine','藤蔓鞭','Vine Whip','带花藤蔓鞭',themes=('武器','锤鞭','自然'))
def _(k): k.add(cyl(.015,.16,WAL,n=9).at(0,-.10,0)); P=[(0,.06,0),(.03,.20,.02),(.14,.28,0),(.26,.20,-.03),(.30,.06,0),(.22,-.03,.04),(.12,.03,.05),(.13,.14,.03),(.20,.13,.0)]; k.add(tube(P,[.013,.012,.011,.010,.009,.008,.007,.005,.002],'#5a9a42',8,60)); C=CubicSpline(np.linspace(0,1,9),np.array(P)); [k.add(leaf(.05,.028,('#6ab04a','#8ac85a')[i%2],.2,.2,3).rot('x',-40).rot('y',i*97).at(*C(t)),False) for i,t in enumerate(np.linspace(.08,.92,13))]; [k.add(join([sph(1,PK,7,5,(.013,.007,.013)),sph(.005,YL,5,4).at(0,.006,0)]).at(*(C(t)+V(0,.012,0))),False) for t in(.2,.45,.7)]
@fl('whip-lightning','雷电鞭','Lightning Whip','电光链鞭',themes=('武器','锤鞭','魔法'))
def _(k): k.add(cyl(.016,.17,'#4a4a7a',n=10).at(0,-.11,0)); k.add(sph(.021,GD,10,7).at(0,-.115,0),False); k.add(torus(.018,.006,GD,12,5).at(0,.058,0),False); P=[(0,.06),(.06,.14),(.02,.20),(.12,.27),(.09,.33),(.21,.36),(.20,.29),(.31,.27),(.27,.20),(.37,.13),(.32,.10),(.38,.02)]; k.add(join([tube([(a[0],a[1],0),(b[0],b[1],0)],[.011-.0007*i,.0103-.0007*i],'e#8ad8ff',6) for i,(a,b) in enumerate(zip(P,P[1:]))]),'w'); [k.add(tube([(P[i][0],P[i][1],0),(P[i][0]+dx,P[i][1]+dy,z)],[.005,.001],'e#d8f4ff',5),False) for i,dx,dy,z in((3,-.05,.06,.03),(5,.04,.06,-.03),(7,.06,.03,.03),(9,.05,.03,-.02))]
# 弓弩火器
@bw('bow-short-hunter','猎人短弓','Hunter Short Bow','皮绳短弓')
def _(k): P=[(-.06,-.42,0),(.02,-.36,0),(.055,-.18,0),(.02,0,0),(.055,.18,0),(.02,.36,0),(-.06,.42,0)]; k.add(tube([(x,y,0) for x,y,z in P],[.007,.011,.015,.017,.015,.011,.007],'#9a6236',9,36)); k.add(tube([(-.055,-.41,0),(-.055,.41,0)],.0022,WH,4),False); [k.add(torus(.018,.005,LTH,12,4).at(.021,-.05+.014*i,0),False) for i in range(8)]
@bw('crossbow-hand','手弩','Hand Crossbow','单手小弩')
def _(k): k.add(box(.030,.034,.26,WAL,.006).at(0,.02,.06)); k.add(ext([(-.016,0),(.014,0),(.030,-.11),(-.004,-.12)],.026,WAL,.006).rot('y',-90).at(0,.03,-.04),'g'); k.add(tube([(-.15,.045,.10),(-.08,.045,.165),(0,.045,.18),(.08,.045,.165),(.15,.045,.10)],[.005,.009,.012,.009,.005],DST,8,22,flat=.6),'b'); [k.add(tube([(s*.15,.045,.10),(0,.050,.0)],.0018,WH,4),False) for s in(-1,1)]; k.add(join([cyl(.004,.17,'#d8b478',n=6,base=False).rot('x',90).at(0,.060,.10),lathe([(.009,0),(0,.030)],DST,6).rot('x',90).at(0,.060,.18)]),False); k.add(tube([(0,.01,.0),(0,-.022,.012),(0,-.026,.0)],.0035,IR,6,10),False)
@gn('blunderbuss','喇叭火铳','Blunderbuss','喇叭口火铳',themes=('武器','火器','海盗'))
def _(k): k.add(lathe([(.018,0),(.018,.24),(.024,.34),(.052,.42),(.046,.42),(.016,.34),(0,.33)],BRS,18).rot('x',90).at(0,.045,.02)); k.add(ext([(.30,.035),(.02,.035),(-.10,.028),(-.30,-.035),(-.31,-.11),(-.26,-.12),(-.06,-.014),(.30,.004)],.036,WAL,.008).rot('y',-90),'s'); k.add(tube([(0,-.006,.02),(0,-.040,.0),(0,-.030,-.05),(0,-.008,-.055)],.0045,BRS,6,16),False); k.add(join([box(.010,.030,.05,DST,.003).at(.022,.028,-.01),tube([(.024,.055,-.03),(.024,.085,-.03),(.024,.088,-.005)],.0055,DST,6,10)]),False); [k.add(torus(.022,.004,BRS,14,4).rot('x',90).at(0,.045,z),False) for z in(.10,.24)]
@gn('musket','燧发长枪','Musket','燧发长枪',themes=('武器','火器','西部'))
def _(k): k.add(cyl(.011,1.0,DST,n=10,base=False).rot('x',90).at(0,.048,.50)); k.add(ext([(.86,.044),(.02,.044),(-.10,.030),(-.36,-.020),(-.37,-.12),(-.33,-.125),(-.08,-.016),(.02,.012),(.86,.018)],.032,WAL,.007).rot('y',-90),'s'); [k.add(torus(.017,.004,BRS,12,4).rot('x',90).at(0,.040,z),False) for z in(.30,.55,.80)]; k.add(tube([(0,.004,.03),(0,-.030,.01),(0,-.024,-.05),(0,-.004,-.055)],.004,BRS,6,16),False); k.add(join([box(.010,.026,.06,DST,.003).at(.020,.030,.0),tube([(.022,.052,-.02),(.022,.082,-.022),(.022,.084,.004)],.005,DST,6,10)]),False); k.add(box(.028,.098,.010,BRS,.003).at(0,-.122,-.367),False); k.add(cyl(.004,.80,WAL,n=6,base=False).rot('x',90).at(0,.022,.46),False)
@gn('pepperbox-pistol','胡椒瓶手枪','Pepperbox Pistol','多管转轮古董手枪，枪管可转',themes=('武器','火器','蒸汽朋克'))
def _(k): k.part('Barrels',(0,.05,.03),join([cyl(.010,.16,BRS,n=10,base=False).rot('x',90).at(.019*math.cos(a),.05+.019*math.sin(a),.12) for a in np.arange(6)*TAU/6]+[cyl(.031,.014,DST,n=16,base=False).rot('x',90).at(0,.05,z) for z in(.05,.18)]),'b'); k.add(sup(DST,14,9,(.026,.032,.036),.8).at(0,.045,.0)); k.add(ext([(.02,.03),(-.03,.03),(-.075,-.07),(-.045,-.085),(-.03,-.075),(.015,.0)],.030,WAL,.008).rot('y',-90),'g'); k.add(tube([(0,.015,.035),(0,-.018,.028),(0,-.012,-.005)],.0038,BRS,6,12),False); k.add(tube([(0,.07,-.02),(0,.095,-.035)],[.007,.008],DST,7),False)
@gn('ray-gun-retro','复古射线枪','Retro Ray Gun','复古科幻射线枪',themes=('武器','火器','科幻'))
def _(k): k.add(lathe([(.012,-.09),(.036,-.05),(.040,.0),(.028,.06),(.014,.09)],'#d84a4a',18).rot('x',90).at(0,.06,0)); [k.add(torus(r,.006,YL,18,5).rot('x',90).at(0,.06,z),False) for r,z in((.030,.085),(.025,.115),(.020,.145))]; k.add(cyl(.009,.12,CHR_,n=9,base=False).rot('x',90).at(0,.06,.14)); k.add(sph(.018,'e#7fff9a',10,7).at(0,.06,.21),'t'); k.add(ext([(.02,.03),(-.04,.03),(-.065,-.08),(-.025,-.085),(.01,-.0)],.030,YL,.009).rot('y',-90),'g'); k.add(tube([(0,.025,.03),(0,-.012,.028),(0,-.006,-.005)],.004,CHR_,6,12),False); k.add(ext([(.05,.09),(-.06,.095),(-.09,.145),(-.02,.11)],.010,CY,.003).rot('y',-90),False); k.add(sph(.014,'e#7fff9a',8,6).at(0,.103,.0),False)
@gn('nail-gun-toon','卡通射钉枪','Cartoon Nail Gun','大号卡通射钉枪',themes=('武器','火器','工具'))
def _(k): k.add(box(.075,.085,.20,OR,.018).at(0,.03,.02)); k.add(box(.045,.050,.09,DK,.010).at(0,.02,.15)); k.add(box(.04,.13,.05,DK,.012).rot('x',10).at(0,-.10,-.02),'g'); k.add(ext([(.10,.03),(.13,-.09),(.06,-.105),(.04,.02)],.030,GY,.005).rot('y',-90),False); k.add(join([cyl(.007,.08,CHR_,n=7,base=False).rot('x',90),cyl(.013,.006,CHR_,n=10,base=False).rot('x',90).at(0,0,-.04)]).at(0,.045,.23),False); k.add(box(.077,.030,.10,YL,.004).at(0,.060,.02),False)
# 忍具与投掷
@nj('kama-pair','双短镰','Twin Kama','一对短镰',themes=('武器','忍具','日式'))
def _(k): A=np.linspace(0,1.25,8); [k.add(join([cyl(.012,.36,WAL,n=9).at(0,-.14,0),edge([(.17*math.sin(a),-.12*(1-math.cos(a))) for a in A]+[(.15*math.sin(a),-.035-.09*(1-math.cos(a))) for a in A[::-1]][1:],.007).at(0,.205,0),torus(.013,.004,IR,12,4).at(0,.18,0)]).sc(s,1,1).at(s*.05,0,0) if s>0 else join([cyl(.012,.36,WAL,n=9).at(0,-.14,0),edge([(.17*math.sin(a),-.12*(1-math.cos(a))) for a in A]+[(.15*math.sin(a),-.035-.09*(1-math.cos(a))) for a in A[::-1]][1:],.007).at(0,.205,0),torus(.013,.004,IR,12,4).at(0,.18,0)]).mir('x').at(-.05,0,0),f'{s}') for s in(-1,1)]
@nj('sai-pair','铁尺双钗','Sai Pair','一对三叉铁尺')
def _(k): [k.add(join([cyl(.0085,.34,DST,n=8,r2=.002).at(0,0,0)]+[tube([(0,.0,0),(q*.045,.008,0),(q*.055,.045,0),(q*.045,.10,0)],[.006,.006,.0055,.002],DST,7,14) for q in(-1,1)]+[cyl(.010,.12,RD,n=9).at(0,-.12,0),sph(.013,DST,9,6).at(0,-.125,0)]).at(x,0,0),f'{x}') for x in(-.085,.085)]
@nj('caltrops','铁蒺藜','Caltrops','撒在地上的铁蒺藜',origin='base')
def _(k): g=np.random.default_rng(3); T=[(0,1,0),(.943,-.333,0),(-.471,-.333,.816),(-.471,-.333,-.816)]; [k.add(join([tube([(0,0,0),(a*.034,b*.034,c*.034)],[.0055,.0006],DST,6) for a,b,c in T]).rot('y',g.uniform(0,360)).at(x,.0125,z),'c') for x,z in((0,0),(.075,.03),(-.07,.045),(.02,-.075),(-.055,-.06),(.09,-.05),(.0,.09))]
@nj('smoke-pellets','烟雾弹丸','Smoke Pellets','纸包烟雾弹',origin='base')
def _(k): [k.add(join([sph(1,c,12,9,(.024,.022,.024)).at(0,.022,0),lathe([(.006,.040),(.014,.056),(.010,.056),(0,.048)],c,8),torus(.008,.0025,RD,10,4).at(0,.043,0)]).at(x,y,z),f'{x}{y}') for x,y,z,c in((-.027,0,0,'#4a5a4a'),(.027,0,0,'#5a4a5a'),(0,0,.047,'#4a4a5a'))]
@nj('blowgun','吹箭筒','Blowgun','竹吹箭筒和飞针')
def _(k): k.add(cyl(.013,.85,'#9ab05a',n=10,b=.001).at(0,-.42,0)); [k.add(torus(.0135,.003,'#7a8a3a',12,4).at(0,y,0),False) for y in(-.25,-.02,.22)]; k.add(lathe([(.013,-.42),(.020,-.45),(.016,-.45)],WAL,12),False); [k.add(join([cyl(.0014,.09,DST,n=4),lathe([(.002,0),(.010,-.022),(0,-.020)],(RD,YL,BL)[i],7)]).at(.05+.022*i,-.10,0),f'd{i}') for i in range(3)]
@th('throwing-star-set','飞镖组','Throwing Star Set','三种形状飞镖',themes=('武器','投掷','忍具'),origin='base')
def _(k): [k.add(join([ext(P,.005,c,.0016).rot('x',-90),cyl(.007,.0055,DK,n=10,b=0)]).at(x,.0025,z),f'{x}') for x,z,P,c in((-.075,0,starp(.042,.014,4),DST),(.02,.05,starp(.042,.016,6),IR),(.055,-.035,starp(.042,.012,3),GY))]
@th('javelin','标枪','Javelin','竞技标枪')
def _(k): k.add(tube([(0,-.75,0),(0,-.2,0),(0,.4,0),(0,.85,0)],[.004,.013,.012,.006],YL,9,20)); k.add(lathe([(.008,.85),(0,1.05)],DST,8),'t'); [k.add(torus(.0135,.0035,RD,12,4).at(0,-.08+.012*i,0),False) for i in range(12)]; k.add(cyl(.0128,.05,BL,n=9,b=0).at(0,.30,0),False)
@th('snowball-pile','雪球堆','Snowball Pile','一堆雪球',themes=('武器','投掷','雪地'),origin='base')
def _(k): from plants import blob; [k.add(blob(.045,('#f4f8fb','#e6eef6')[i%2],i,(1,.95,1),.06,30,2).at(x,y,z),f'{i}') for i,(x,y,z) in enumerate(((-.05,.042,-.03),(.05,.042,-.03),(0,.042,.055),(0,.115,-.002),(.13,.042,.03)))]
@th('tomato-splat','臭番茄','Rotten Tomatoes','一筐臭番茄',themes=('武器','投掷','搞笑'),origin='base')
def _(k): k.add(lathe([(.09,0),(.13,.10),(.122,.10),(.086,.01)],'#b8864a',16)); k.add(cyl(.12,.005,'#5a3f2c',n=16,b=0).at(0,.085,0),False); [k.add(join([sph(1,('#c84a34','#a8582a')[i%2],10,7,(.040,.036,.040)),lathe([(.014,.034),(0,.042)],GN,5)]).at(x,y,z),False) for i,(x,y,z) in enumerate(((-.05,.115,-.04),(.05,.115,-.03),(0,.115,.055),(0,.165,0),(-.07,.11,.04)))]; [k.add(tube([(.06*math.sin(a),.24+.02*i,.06*math.cos(a)),(.075*math.sin(a+.5),.27+.02*i,.075*math.cos(a+.5)),(.06*math.sin(a+1),.30+.02*i,.06*math.cos(a+1))],.004,'#8aa04a',5,8),False) for i,a in enumerate((0,2.1,4.2))]
@th('banana-boomerang','香蕉回旋镖','Banana Boomerang','香蕉形回旋镖',themes=('武器','投掷','搞笑'))
def _(k): A=np.linspace(-1.05,1.05,9); k.add(tube([(.20*math.sin(a),.20*math.cos(a)-.13,0) for a in A],[.008,.022,.028,.030,.031,.030,.028,.022,.009],YL,6,26,flat=.6)); [k.add(sph(.010,'#6a5a2a',7,5).at(.202*math.sin(a),.202*math.cos(a)-.13,0),False) for a in(-1.08,1.08)]
@th('holy-water-flask','圣水瓶','Holy Water Flask','投掷用圣水瓶',themes=('武器','投掷','魔法'),origin='base')
def _(k): k.add(lathe([(.020,0),(.040,.015),(.042,.045),(.018,.080),(.012,.100),(.015,.110)],'g#e0f0ff',16)); k.add(lathe([(0,.004),(.017,.004),(.036,.017),(.036,.045),(0,.048)],'e#a8d8ff',14),False); k.add(cyl(.011,.018,WL,n=9).at(0,.105,0),False); k.add(ext(starp(.016,.007,4),.004,GD,.001).at(0,.034,.041),False); k.add(torus(.0135,.003,GD,12,4).at(0,.092,0),False)
