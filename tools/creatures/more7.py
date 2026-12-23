"""第八批：元素傀儡、骷髅、哥布林、兽人、史莱姆与元素精灵变体"""
from more6 import *
import monsters,more
from monsters import *
from more import *
from kit import *
from rig import *
from quad import *
from plants import blob,leaf
for _m in(monsters,more): globals().update({k:v for k,v in vars(_m).items() if k!='_' and not k.startswith('__')})
from pickups import starp,heartp
from elemental import shard,crys,bolt
MO=lambda *a,**k:mo(*a,**(dict(themes=('怪物','奇幻'))|k))
hb=lambda c,m,b:c.bind(m,b,hull=False)
def golem_(c,s1,s2,glow,moss,deco=None):
    biped(c,2.2,.80,1.62,.24,.52,(.46,.46),1.72); P=c.P0; from kit import rock as rk_; K=lambda r,sq,seed,p,col=s1:blob(r,col,seed,sq,.16,2.2,2).at(*p); c.bind(K(.46,(1.15,.95,.85),3,(0,1.42,0)),'Chest'); c.bind(K(.30,(1.1,.75,.85),5,(0,.92,0),s2),'Hips'); hc=V(0,1.92,.10); c.bind(K(.235,(1.1,.92,1),7,hc),'Head'); [c.bone('Eye_'+t,'Head',*(hc+V(s*.085,.01,.205))) for s,t in((1,'L'),(-1,'R'))]; [c.bind(box(.085,.045,.05,glow,0,False).rot('z',s*10).at(*(hc+V(s*.085,.01,.205))),'Eye_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]; c.bind(blob(.13,moss,4,(1.5,.45,1.2),.14,4,2).at(0,2.12,.05),'Head',hull=False); c.bind(blob(.16,moss,6,(1.4,.4,1.1),.14,4,2).at(.34,1.80,-.02),'Chest',hull=False); [c.bind(tube([(x0,y0,.42),(x1,y1,.44),(x2,y2,.40)],.018,glow,4,6),'Chest',hull=False) for x0,y0,x1,y1,x2,y2 in((-.05,1.66,.06,1.52,-.04,1.38),(.06,1.52,.20,1.48,.26,1.36),(-.04,1.38,-.18,1.34,-.24,1.46))]
    for s,t in((1,'L'),(-1,'R')): c.bind(K(.19,(1,1.12,1),11,P('Upper_'+t)*.55+P('Lower_'+t)*.45),'Upper_'+t,hull='l'+t); c.bind(K(.18,(1,1.05,1),12,P('Lower_'+t)*.55+P('Foot_'+t)*.45,s2),'Lower_'+t,hull='l'+t); c.bind(blob(.20,s1,13,(1.05,.62,1.3),.10,2.2,2).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.105),v[:,2]]).at(P('Foot_'+t)[0],.105,.06),'Foot_'+t,hull='l'+t); c.bind(K(.25,(1,.95,1),14,P('Arm_'+t)+V(s*.04,.02,0),s2),'Arm_'+t,hull='a'+t); c.bind(K(.17,(.95,1.25,.95),15,P('Arm_'+t)*.35+P('Fore_'+t)*.65),'Arm_'+t,hull='a'+t); c.bind(K(.21,(1,1.25,1),16,P('Fore_'+t)*.5+P('Hand_'+t)*.5,s2),'Fore_'+t,hull='a'+t); c.bind(K(.22,(1,.95,1),17,P('Hand_'+t)+V(0,-.08,.02)),'Hand_'+t,hull='a'+t)
    deco and deco(c,P,hc); c.info['q']=.0016; biped_clips(c,1.6,stoop=8,heavy=1,swing=.8,atk='slam')
def ghost_(c,col,cheek,deco=None):
    r=.17; c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.42,0);c.bone('Mid','Body',0,.32,0);c.bone('Low','Mid',0,.20,0); n=36; P=[(0,.60),(.07,.592),(.13,.56),(.165,.50),(.172,.42),(.170,.32),(.180,.22),(.195,.10)][::-1]; m=lathe(P,col,n).warp(lambda v:np.c_[v[:,0],v[:,1]-.045*np.cos(6*np.arctan2(v[:,0],v[:,2]))*np.clip((.22-v[:,1])/.12,0,1),v[:,2]]); c.bind(m,'Body','Mid','Low',r=.06,hull='b'); eyes(c,'Body',V(0,.46,0),.055,0,.158,.024); c.bind(sph(1,DK,12,8,(.020,.026,.010)).at(0,.395,.168),'Body',hull=False); [c.bind(sph(1,cheek,8,5,(.015,.009,.005)).rot('y',s*34).at(s*.092,.420,.140),'Body',hull=False) for s in(-1,1)]
    for s,t in((1,'L'),(-1,'R')): c.bone('Arm_'+t,'Body',s*.150,.40,.03); c.bind(tube([(s*.13,.40,.02),(s*.20,.39,.06),(s*.235,.42,.10)],[.040,.034,.018],col,12,12),'Arm_'+t,hull=False)
    deco and deco(c)
    c.info.update(scale=['Body','Eye_L','Eye_R'],move=['Root','Body'])
    def base(t,lean=0,a=1): p=Pose(c); p.mov('Root',y=.18+.035*wv(t)).rot('Body',x=lean,z=2*wv(t,.2)); p.rot('Mid',x=-lean*.2+6*a*wv(t,-.12),z=4*wv(t,-.1)).rot('Low',x=lean*.5+10*a*wv(t,-.25),z=6*wv(t,-.2)); [p.rot('Arm_'+q,z=s*(10*wv(t,.3)+8)) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(.4,)); return p
    c.clip('idle',2.4,lambda t:base(t)); c.clip('move',1.6,lambda t:base(t,22,1.4),note='悬空移动')
    c.clip('attack',1.0,lambda t:(lambda p,b:(p.mov('Root',z=.25*max(0,b),y=.08*b).rot('Body',x=-14*b),p.scl('Body',1+.22*max(0,b),1+.22*max(0,b),1+.22*max(0,b)),[p.rot('Arm_'+q,z=s*70*max(0,b),x=-40*max(0,b)) for s,q in((1,'L'),(-1,'R'))],p)[-1])(base(0),keys(t,[(0,0),(.28,-.6),(.45,1),(.7,.9),(1,0)])),False); c.clip('death',1.4,lambda t:(lambda p,k:(p.mov('Root',y=.5*k).rot('Body',y=360*k),p.scl('Body',max(.02,1-k),max(.02,1-k),max(.02,1-k)),p)[-1])(base(0),keys(t,[(0,0),(1,1)])),False,note='缩小消失')
def mush_(c,capc,w,spot,under,deco=None):
    biped(c,.62,.13,.27,.052,.095,(.055,.050),.30); P=c.P0; c.bind(lathe([(.0,.095),(.085,.10),(.108,.15),(.100,.24),(.084,.33),(0,.34)],w,22),'Hips','Chest',r=.05,hull='b'); eyes(c,'Chest',V(0,.225,0),.036,0,.094,.0155); c.bind(tube([(-.020,.185,.102),(0,.176,.106),(.020,.185,.102)],.0035,DK,5,8),'Chest',hull=False); [c.bind(sph(1,'#f7a8a8',8,5,(.013,.008,.005)).rot('y',s*34).at(s*.064,.196,.082),'Chest',hull=False) for s in(-1,1)]; c.bind(lathe([(.080,.315),(.185,.300),(.215,.325),(.200,.390),(.140,.465),(.060,.505),(0,.512)],capc,28,[under]+[capc]*5),'Head'); [c.bind(sph(1,spot,12,7,(r,.011,r)).rot('x',th).rot('y',a).at(R_*math.sin(math.radians(a)),y,R_*math.cos(math.radians(a))),'Head',hull=False) for a,th,R_,y,r in((20,52,.175,.432,.030),(85,54,.180,.422,.024),(150,52,.172,.436,.030),(215,54,.180,.424,.022),(280,52,.174,.434,.030),(335,20,.075,.498,.024),(180,18,.06,.502,.018))]
    for s,t in((1,'L'),(-1,'R')): L=c.legs[t]; limb(c,('Upper_'+t,'Lower_'+t),[P('Upper_'+t)+V(0,.02,0),P('Lower_'+t),P('Foot_'+t)],[.030,.027,.026],w,False); c.bind(sph(1,'#c99a68',14,9,(.036,.028,.050)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.020),v[:,2]]).at(L['x'],.020,.012),'Foot_'+t,hull='l'+t); limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)-V(s*.012,0,0),P('Fore_'+t),P('Hand_'+t)],[.022,.021,.019],w,False); c.bind(sph(.026,w,11,8).at(*P('Hand_'+t)),'Hand_'+t,hull=False)
    deco and deco(c)
    biped_clips(c,.6)
def gob_(c,g,cloth,weapon,stoop=14,wt=.85):
    biped(c,.95,.34,.60,.075,.135,(.15,.15),.655); P=c.P0; c.bind(tube([(0,.30,0),(0,.36,0),(0,.48,.015),(0,.60,0),(0,.645,0)],[.095,.115,.118,.092,.05],g,16,16),'Hips','Chest',r=.05,hull='b'); c.bind(tube([(0,.27,0),(0,.33,0),(0,.41,0)],[.135,.125,.118],cloth,16,8),'Hips',hull=False); c.bind(torus(.119,.012,'#5a3a26',20,6).at(0,.405,.004),'Hips',hull=False); hc=V(0,.785,.015); c.bind(sph(1,g,22,15,(.150,.132,.135)).at(*hc),'Head'); eyes(c,'Head',hc,.055,.012,.122,.021,'#d8342e'); c.bind(tube([hc+V(0,.0,.12),hc+V(0,-.012,.175),hc+V(0,-.038,.20)],[.022,.024,.012],tone(g,-.08),10,10),'Head',hull=False); c.bind(tube([hc+V(-.055,-.060,.112),hc+V(0,-.070,.128),hc+V(.055,-.060,.112)],.006,DK,6,10),'Head',hull=False); [c.bind(ext([(-.008,0),(.008,0),(0,.024)],.008,WH,0).at(s*.030,hc[1]-.066,hc[2]+.124),'Head',hull=False) for s in(-1,1)]; [c.bind(tube([hc+V(s*.030,.052,.118),hc+V(s*.082,.070,.092)],[.009,.005],'#4a6a2a',7),'Head',hull=False) for s in(-1,1)]
    for s,t in((1,'L'),(-1,'R')): c.bind(leaf(.17,.085,g,-.05,.3,5,.4).rot('y',s*78).rot('z',s*-14).at(*(hc+V(s*.135,.015,-.01))),'Head',hull=False); L=c.legs[t]; limb(c,('Upper_'+t,'Lower_'+t),[P('Upper_'+t)+V(0,.03,0),P('Lower_'+t),P('Foot_'+t)],[.050,.042,.036],g,'l'+t); c.bind(sph(1,'#6a4630',14,9,(.050,.036,.078)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.026),v[:,2]]).at(L['x'],.026,.030),'Foot_'+t,hull='l'+t); limb(c,('Arm_'+t,'Fore_'+t),[P('Arm_'+t)-V(s*.03,-.01,0),P('Fore_'+t),P('Hand_'+t)],[.042,.036,.032],g,'a'+t); c.bind(sph(.044,g,12,9).at(*P('Hand_'+t)),'Hand_'+t,hull='a'+t)
    weapon(c,P,hc); biped_clips(c,wt,stoop=stoop)
def orc_(c,g,cloth,hair,weapon,wt=1.05):
    P=man(c,1.6,g,cloth,'#5a4030','#3f2f28',.66,1.16,.13,.27,(.27,.26),1.26,.24,.175,(1.05,.92,.95),.088,.085,'#c8302e',.020,'#3a2a20'); hc=c.hc; [c.bind(leaf(.13,.07,g,-.05,.3,4,.4).rot('y',s*76).at(*(hc+V(s*.165,.01,0))),'Head',hull=False) for s in(-1,1)]; c.bind(sph(1,tone(g,-.06),16,9,(.115,.062,.06)).at(0,hc[1]-.085,hc[2]+.125),'Head',hull=False); [c.bind(horn([hc+V(s*.055,-.07,.175),hc+V(s*.062,-.02,.195)],[.018,.003],'#fbf0d8'),'Head',hull=False) for s in(-1,1)]; [c.bind(tube([hc+V(s*.025,.045,.165),hc+V(s*.105,.080,.130)],[.016,.010],'#3f5a2f',7),'Head',hull=False) for s in(-1,1)]; c.bind(tube([hc+V(0,.15,.04),hc+V(0,.24,-.03),hc+V(0,.20,-.14),hc+V(0,.06,-.19)],[.04,.055,.05,.01],hair,9,14,flat=.6),'Head',hull=False); [c.bind(sph(1,'#8a93a0',14,9,(.13,.085,.12)).at(*(P('Arm_'+t)+V(s*.01,.03,0))),'Arm_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]; [c.bind(lathe([(.022,0),(0,.07)],SL,7).rot('z',-s*40).at(*(P('Arm_'+t)+V(s*.06,.09,0))),'Arm_'+t,hull=False) for s,t in((1,'L'),(-1,'R'))]
    weapon(c,P,hc); biped_clips(c,wt,stoop=8,heavy=.4)
def skel_(c,eye,weapon,b="#efe8d6"):
    biped(c,1.3,.60,.96,.085,.165,(.22,.21),1.05); P=c.P0; c.bind(join([sph(1,b,14,9,(.105,.060,.065)).at(0,.60,0)]),'Hips'); [c.bind(sph(1,b,10,7,(.026,.022,.028)).at(0,.66+.045*i,-.01),'Hips' if i<2 else 'Chest',hull=False) for i in range(9)]; [c.bind(tube([(0,.79+.052*i,-.03),(s*(.085+.008*i),.785+.052*i,-.005),(s*(.080+.008*i),.77+.052*i,.055),(s*.012,.765+.052*i,.080)],.0125,b,7,16),'Chest',hull='r') for s in(-1,1) for i in range(4)]; c.bind(box(.030,.19,.018,b,.006).at(0,.76,.078),'Chest',hull=False); c.bind(tube([(-.165,.965,0),(0,.985,.02),(.165,.965,0)],.018,b,8,14),'Chest',hull=False); hc=V(0,1.175,.015); c.bind(sph(1,b,22,15,(.118,.115,.122)).at(*hc),'Head'); c.bind(box(.120,.055,.085,b,.018).at(0,1.042,.040),'Head',hull=False); [c.bone('Eye_'+t,'Head',*(hc+V(s*.044,-.008,.100))) for s,t in((1,'L'),(-1,'R'))]; [(c.bind(sph(1,DK,12,8,(.033,.035,.022)).at(*(hc+V(s*.044,-.008,.098))),'Head',hull=False),c.bind(sph(.012,eye,9,6).at(*(hc+V(s*.044,-.008,.116))),'Eye_'+t,hull=False)) for s,t in((1,'L'),(-1,'R'))]; c.bind(ext([(0,.022),(-.013,-.006),(.013,-.006)],.012,DK,0).at(0,hc[1]-.050,hc[2]+.114),'Head',hull=False); [c.bind(box(.004,.028,.005,DK,0).at(x,1.052,.083),'Head',hull=False) for x in(-.040,-.024,-.008,.008,.024,.040)]
    bone=lambda A,B_,r:join([tube([A,B_],r*.62,b,8),sph(r*1.25,b,9,7).at(*A),sph(r*1.15,b,9,7).at(*B_)])
    for s,t in((1,'L'),(-1,'R')): c.bind(bone(P('Upper_'+t),P('Lower_'+t),.026),'Upper_'+t,hull='l'+t); c.bind(bone(P('Lower_'+t),P('Foot_'+t),.023),'Lower_'+t,hull='l'+t); c.bind(sph(1,b,12,8,(.040,.030,.085)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.020),v[:,2]]).at(P('Foot_'+t)[0],.022,.035),'Foot_'+t,hull='l'+t); c.bind(bone(P('Arm_'+t),P('Fore_'+t),.022),'Arm_'+t,hull='a'+t); c.bind(bone(P('Fore_'+t),P('Hand_'+t),.020),'Fore_'+t,hull='a'+t); c.bind(sph(.034,b,10,7).at(*P('Hand_'+t)),'Hand_'+t,hull='a'+t)
    weapon(c,P,hc); biped_clips(c,1.05)
def rh(c,P,m,x=78,side='R'): hb(c,m.rot('x',x).at(*P('Hand_'+side)),'Hand_'+side)
def ice_d(c,P,hc): [hb(c,shard(.07,h,'#c8f0ff').rot('z',a).at(x,y,z),b) for x,y,z,h,a,b in((.40,1.72,-.05,.42,-32,'Chest'),(-.40,1.70,-.05,.46,32,'Chest'),(.22,1.85,-.12,.34,-14,'Chest'),(-.20,1.85,-.12,.36,14,'Chest'),(0,2.10,.0,.28,0,'Head'))]
def lava_d(c,P,hc): [hb(c,lathe([(.0,-.03),(.06,.03),(0,h)],k,7).at(x,y,z),b) for x,y,z,h,k,b in((.32,1.80,-.02,.26,'e#ff8a2a','Chest'),(-.30,1.80,-.02,.30,'e#ff8a2a','Chest'),(0,2.10,.02,.24,'e#ffb03a','Head'),(.06,2.10,-.04,.16,'e#ffd86a','Head'))]
def wood_d(c,P,hc): [hb(c,tube([hc+V(s*.10,.16,0),hc+V(s*.24,.38,-.05),hc+V(s*.34,.52,.02)],[.05,.035,.008],'#7a5a3a',7,12),'Head') for s in(-1,1)]; [hb(c,blob(r,k,i,(1,.8,1),.12,5,1).at(x,y,z),b) for i,(x,y,z,r,k,b) in enumerate(((.34,2.42,-.0,.16,'#6fae48','Head'),(-.34,2.42,0,.17,'#7fbe54','Head'),(.42,1.84,-.05,.20,'#6fae48','Chest'),(-.42,1.84,-.05,.18,'#7fbe54','Chest')))]
def cry_d(c,P,hc): [hb(c,shard(.08,h,k).rot('z',a).rot('x',e).at(x,y,z),b) for x,y,z,h,a,e,k,b in((.36,1.78,-.05,.50,-28,0,'e#f08aff','Chest'),(-.36,1.78,-.05,.46,28,0,'e#8ae0ff','Chest'),(0,1.80,-.26,.55,0,-30,'e#c88aff','Chest'),(.08,2.10,0,.26,-16,0,'e#8ae0ff','Head'),(-.08,2.10,0,.30,14,0,'e#f08aff','Head'))]
@MO('golem-ice','寒冰傀儡','Ice Golem','冰晶巨人')
def _(c):
    golem_(c,'#a8d4ec','#88bcdc','e#e8fbff','#f4faff',ice_d)
@MO('golem-lava','熔岩傀儡','Lava Golem','燃烧裂纹的熔岩巨人')
def _(c):
    golem_(c,'#4a3a3c','#3a2e32','e#ff8a2a','#5a3a34',lava_d)
@MO('golem-wood','古木傀儡','Wood Golem','长着枝叶的木头巨人')
def _(c):
    golem_(c,'#9a7248','#82603c','e#d8ff7a','#6fae48',wood_d)
@MO('golem-crystal','水晶傀儡','Crystal Golem','背满水晶的紫岩巨人')
def _(c):
    golem_(c,'#7a6a94','#665880','e#ff9aff','#9a88b8',cry_d)
@MO('ghost-pink-bow','粉色幽灵','Pink Ghost','戴蝴蝶结的粉色幽灵',themes=('怪物','可爱'))
def _(c):
    ghost_(c,'#f8c4d8','#f08aa8',lambda c:hb(c,join([ext([(0,0),(s*.06,.036),(s*.06,-.036)][::s],.022,'#d8406a',.004) for s in(-1,1)]+[sph(.017,'#d8406a',8,6)]).rot('z',-14).at(.075,.575,.075),'Body'))
@MO('ghost-lantern','提灯幽灵','Lantern Ghost','提着灯笼的蓝色幽灵',themes=('怪物','恐怖'))
def _(c):
    ghost_(c,'#a8c8f0','#8aa0e0',lambda c:hb(c,join([cyl(.003,.05,DK,n=4).at(0,-.05,0),cyl(.030,.008,DK,n=8).at(0,-.055,0),lathe([(.024,-.12),(.036,-.09),(.024,-.055)],'e#ffd86a',8),cyl(.026,.008,DK,n=8).at(0,-.128,0)]).at(.235,.41,.10),'Arm_L'))
@MO('mushroom-man-blue','蓝菇怪','Blue Mushroom Man','发光斑点的蓝蘑菇怪')
def _(c):
    mush_(c,'#3f6ac8','#e4ecf8','e#a8f0ff','#c8d4f0')
@MO('mushroom-man-poison','毒菇怪','Poison Mushroom Man','冒毒泡的紫蘑菇怪')
def _(c):
    mush_(c,'#7a3a9a','#d8d0b8','e#b8ff6a','#c8a8d8',lambda c:[hb(c,sph(r,'e#b8ff6a',7,5).at(x,y,z),'Head') for x,y,z,r in((.05,.55,.02,.020),(-.04,.58,-.02,.014),(.09,.53,-.05,.012))])
def w_bow(c,P,hc): c.info['atk']='shoot'; rh(c,P,join([tube([(0,-.24,-.06),(0,-.13,.02),(0,0,.045),(0,.13,.02),(0,.24,-.06)],[.007,.011,.013,.011,.007],WD,8,24),tube([(0,-.24,-.06),(0,.24,-.06)],.002,WH,3)]).at(0,0,.0),12,'L'); hb(c,join([cyl(.038,.20,'#6a4630',n=10,r2=.045,b=.004)]+[join([cyl(.004,.22,WD,n=4),box(.022,.05,.003,'#d8443a',0).at(0,.17,0)]).at(.015*q,.06,.012*(-1)**q) for q in(-1,0,1)]).rot('z',-24).at(-.03,.44,-.135),'Chest')
def w_staff_bone(c,P,hc): c.info['atk']='cast'; rh(c,P,join([tube([(0,-.26,0),(.015,.0,0),(0,.36,0)],[.012,.014,.012],WD,8,14),sph(1,'#efe6d0',12,9,(.045,.042,.045)).at(0,.41,0)]+[sph(.012,'e#8aff6a',7,5).at(s*.017,.412,.040) for s in(-1,1)]+[tube([(s*.03,.44,0),(s*.075,.50,0),(s*.06,.55,0)],[.012,.009,.002],'#efe6d0',6,10) for s in(-1,1)]),6); hb(c,join([leaf(.13,.03,k,.05,.1,4,.4).rot('x',-72).rot('y',a) for a,k in((-50,'#d8443a'),(-25,'#f2c93a'),(0,'#4fa0c8'),(25,'#f2c93a'),(50,'#d8443a'))]).at(*(hc+V(0,.10,.0))),'Head')
def w_chief(c,P,hc): rh(c,P,join([cyl(.014,.50,WD,n=8).at(0,-.12,0)]+[ext([(0,-.03),(.07,-.09),(.13,-.02),(.12,.07),(.06,.09),(0,.04)][::s],.018,ST,.004).sc(s,1,1).at(0,.30,0) for s in(-1,1)]),60); hb(c,join([lathe([(.115,0),(.125,.05),(.115,.05)],GD,18)]+[lathe([(.018,0),(0,.05)],GD,4).at(.118*math.cos(a),.045,.118*math.sin(a)) for a in np.arange(7)*TAU/7]).at(*(hc+V(0,.075,-.005))),'Head'); cape(c,'#a8323a',.30,.10) if 0 else hb(c,ext([(-.10,0),(.10,0),(.17,-.33),(-.17,-.33)][::-1],.014,'#a8323a',.003).rot('x',10).at(0,.60,-.105),'Chest')
@MO('goblin-archer','哥布林弓手','Goblin Archer','背箭袋的哥布林弓手')
def _(c):
    gob_(c,'#8ab04a','#5a6a3a',w_bow,8)
@MO('goblin-shaman','哥布林萨满','Goblin Shaman','羽冠骨杖哥布林萨满')
def _(c):
    gob_(c,'#6a9a6a','#7a4a6a',w_staff_bone,12)
@MO('goblin-chief','哥布林首领','Goblin Chief','戴金冠拿双刃斧的哥布林首领')
def _(c):
    gob_(c,'#a8b03a','#8a3a34',w_chief,10,.95)
def w_orcst(c,P,hc): c.info['atk']='cast'; rh(c,P,join([tube([(0,-.45,0),(.02,.1,0),(0,.62,0)],[.022,.024,.020],WD,9,16),tube([(0,.60,0),(.12,.68,0),(.14,.84,0),(.02,.92,0),(-.06,.84,0)],[.022,.022,.018,.012,.004],WD,8,24),sph(.055,'e#ff7a3a',10,8).at(.03,.78,0)]+[leaf(.14,.04,k,.0,.1,4,.4).rot('x',70).rot('y',a).at(0,.60,0) for a,k in((0,'#d8443a'),(120,'#f2c93a'),(240,'#4fa0c8'))]),4); [hb(c,box(.03,.006,.004,WH,0).at(0,0,0),'Head') for _ in()]
def w_hammers(c,P,hc): [rh(c,P,join([cyl(.020,.55,WD,n=9).at(0,-.16,0),box(.26,.15,.15,IR_,.02).at(0,.36,0)]+[lathe([(.03,0),(0,.07)],SL,5).rot('z',-s*90).at(s*.13,.435,0) for s in(-1,1)]),70,q) for q in'LR']
@MO('orc-shaman','兽人萨满','Orc Shaman','橙焰法杖兽人萨满')
def _(c):
    orc_(c,'#5a8a7a','#5a4a7a','#c8b8a0',w_orcst)
@MO('orc-berserker','兽人狂战士','Orc Berserker','双持战锤的红皮兽人')
def _(c):
    orc_(c,'#b8604a','#3a3438','#e8e0d0',w_hammers,.90)
def w_mage(c,P,hc): c.info['atk']='cast'; rh(c,P,join([cyl(.014,1.0,WD,n=8).at(0,-.45,0),lathe([(.012,0),(.055,.05),(.045,.10),(.030,.06),(0,.05)],GD,8).at(0,.54,0),sph(.048,'e#c07aff',12,9).at(0,.64,0)]),4); hb(c,join([lathe([(.215,0),(.20,.016),(.115,.025),(.085,.14),(.04,.26),(0,.30)],'#4a3a7a',22),torus(.114,.012,GD,20,5).at(0,.035,0)]).rot('x',-8).at(*(hc+V(0,.055,-.005))),'Head'); hb(c,lathe([(.20,.42),(.14,.62),(.13,.75),(.16,.95),(.09,1.0)],'#4a3a7a',20),'Hips') if 0 else hb(c,ext([(-.12,0),(.12,0),(.21,-.62),(-.21,-.62)][::-1],.016,'#4a3a7a',.004).rot('x',7).at(0,.98,-.09),'Chest')
def w_skbow(c,P,hc): c.info['atk']='shoot'; rh(c,P,join([tube([(0,-.36,-.08),(0,-.20,.03),(0,0,.06),(0,.20,.03),(0,.36,-.08)],[.009,.014,.016,.014,.009],'#6a4630',8,26),tube([(0,-.36,-.08),(0,.36,-.08)],.0025,WH,3)]),12,'L'); hb(c,join([cyl(.050,.30,'#6a4630',n=10,r2=.058,b=.004)]+[join([cyl(.005,.34,WD,n=4),box(.03,.07,.004,'#7a8a94',0).at(0,.26,0)]).at(.02*q,.08,.015*(-1)**q) for q in(-1,0,1)]).rot('z',-22).at(-.05,.68,-.13),'Chest'); hb(c,join([lathe([(.128,0),(.122,.05),(.08,.11),(0,.13)],'#5a6a4a',18),box(.03,.02,.02,GD,.004).at(0,.04,.125)]).at(*(hc+V(0,.030,-.004))),'Head')
@MO('skeleton-mage','骷髅法师','Skeleton Mage','紫袍尖帽骷髅法师',themes=('怪物','恐怖'))
def _(c):
    skel_(c,'e#c07aff',w_mage)
@MO('skeleton-archer','骷髅弓手','Skeleton Archer','背箭袋的骷髅弓手',themes=('怪物','恐怖'))
def _(c):
    skel_(c,'e#8aff7a',w_skbow)
SL_=lambda *a,**k:MO(*a,**(dict(themes=('怪物','史莱姆'))|k))
B=lambda c,m,b='Body':c.bind(m,b,hull=False)
@SL_('slime-gold','黄金史莱姆','Golden Slime','头顶金币的金色史莱姆')
def _(c):
    slime(c,'#f2c23a'); [B(c,cyl(.045,.010,GD,n=16,b=.002).rot('z',a).at(x,y,0),'Top') for x,y,a in((0,.285,0),(.008,.297,6),(-.006,.309,-5))]; [B(c,lathe([(0,-.022),(.010,0),(0,.022)],'e#fffbe0',4).at(x,y,z)) for x,y,z in((.13,.20,.13),(-.17,.12,.08))]
@SL_('slime-poison','剧毒史莱姆','Poison Slime','冒毒泡的紫色史莱姆')
def _(c):
    slime(c,'#8a4ab0'); [B(c,sph(r,'e#b8ff6a',8,6).at(x,y,z),b) for x,y,z,r,b in((.05,.31,.02,.028,'Top'),(-.04,.33,-.01,.020,'Top'),(.0,.36,.0,.014,'Top'),(.17,.10,.10,.022,'Body'),(-.16,.16,.10,.018,'Body'))]
@SL_('slime-shadow','暗影史莱姆','Shadow Slime','长小角的黑色史莱姆')
def _(c):
    slime(c,'#3a3450'); [B(c,tube([(s*.07,.22,.0),(s*.12,.29,-.01),(s*.115,.35,.02)],[.026,.018,.003],'#7a5ab0',8,12),'Top') for s in(-1,1)]; B(c,ext([(0,-.02),(.014,0),(0,.03),(-.014,0)],.008,'e#c07aff',0).rot('x',-28).at(0,.205,.155))
@SL_('slime-candy','糖果史莱姆','Candy Slime','插着棒棒糖的粉色史莱姆')
def _(c):
    slime(c,'#f8a0c0'); B(c,join([cyl(.007,.16,WH,n=7),cyl(.050,.018,'#e8486a',n=20,b=.004,base=False).rot('x',90).at(0,.19,0),tube([(.040*(1-t)*math.cos(9*t),.19+.040*(1-t)*math.sin(9*t),.011) for t in np.linspace(0,.95,18)],.005,WH,5,30)]).rot('z',-16).at(.02,.25,0),'Top'); [B(c,cyl(.006,.028,k,n=6,base=False).rot('z',a).rot('x',-30).at(x,y,z)) for x,y,z,a,k in((.10,.19,.14,40,'#5ac0e0'),(-.11,.21,.12,-30,'#f2d84a'),(-.17,.10,.10,70,'#7ad07a'),(.16,.08,.12,-60,'#f2d84a'))]
@SL_('slime-leaf','青叶史莱姆','Leaf Slime','顶着嫩芽小花的史莱姆')
def _(c):
    slime(c,'#7ac85a'); B(c,tube([(0,.27,0),(.005,.33,0),(0,.37,0)],.007,'#4a8a3a',6,8),'Top'); [B(c,leaf(.10,.055,'#5fae48',.1,.1,4,.45).rot('x',-20).rot('y',a).at(0,.345,0),'Top') for a in(80,-80)]; B(c,join([sph(1,WH,8,5,(.014,.007,.014)).at(.018*math.cos(a),0,.018*math.sin(a)) for a in np.arange(5)*TAU/5]+[sph(.010,'#f2c93a',7,5)]).rot('x',40).at(0,.385,.01),'Top')
@SL_('slime-rock','岩石史莱姆','Rock Slime','披着石块的史莱姆')
def _(c):
    from kit import rock as _r; slime(c,'#b0885a'); [B(c,_r(r,('#8a8c92','#7a7c84')[i%2],i,(1.2,.7,1)).at(x,y,z),b) for i,(x,y,z,r,b) in enumerate(((0,.27,-.01,.085,'Top'),(.12,.20,-.05,.06,'Body'),(-.12,.21,-.03,.065,'Body'),(.17,.09,-.02,.05,'Body'),(-.17,.08,.0,.05,'Body')))]
def spirit(c,L,cols,arm,deco=None):
    c.bone('Root',None,0,0,0);c.bone('Body','Root',0,.42,0);c.bone('Mid','Body',0,.32,0);c.bone('Low','Mid',0,.20,0); c.bind(lathe(L,cols[0],24),'Body','Mid','Low',r=.06,hull='b'); eyes(c,'Body',V(0,.46,0),.050,0,.128,.022); c.bind(tube([(-.026,.405,.142),(0,.395,.146),(.026,.405,.142)],.005,DK,5,8),'Body',hull=False)
    for s,t in((1,'L'),(-1,'R')): c.bone('Arm_'+t,'Body',s*.160,.40,.03); c.bind(tube([(s*.14,.40,.02),(s*.21,.38,.06),(s*.25,.42,.10)],[.040,.034,.012],arm,10,12),'Arm_'+t,hull=False)
    deco and deco(c); c.info.update(scale=['Body','Eye_L','Eye_R'],move=['Root','Body'])
    def base(t,lean=0,a=1): p=Pose(c); p.mov('Root',y=.18+.035*wv(t)).rot('Body',x=lean,z=2*wv(t,.2)); p.rot('Mid',x=-lean*.2+6*a*wv(t,-.12),z=5*wv(t,-.1)).rot('Low',x=lean*.5+10*a*wv(t,-.25),z=9*wv(t,-.2)); [p.rot('Arm_'+q,z=s*(10*wv(t,.3)+8)) for s,q in((1,'L'),(-1,'R'))]; blink(p,t,(.4,)); return p
    c.clip('idle',2.4,lambda t:base(t)); c.clip('move',1.6,lambda t:base(t,22,1.4),note='悬空移动')
    c.clip('attack',1.0,lambda t:(lambda p,b:(p.mov('Root',z=.25*max(0,b),y=.08*b).rot('Body',x=-14*b),p.scl('Body',1+.18*max(0,b),1+.18*max(0,b),1+.18*max(0,b)),[p.rot('Arm_'+q,z=s*70*max(0,b),x=-40*max(0,b)) for s,q in((1,'L'),(-1,'R'))],p)[-1])(base(0),keys(t,[(0,0),(.28,-.6),(.45,1),(.7,.9),(1,0)])),False); c.clip('death',1.4,lambda t:(lambda p,k:(p.mov('Root',y=.3*k).rot('Body',y=360*k),p.scl('Body',max(.02,1-k),max(.02,1-k),max(.02,1-k)),p)[-1])(base(0),keys(t,[(0,0),(1,1)])),False,note='缩小消失')
EL=lambda *a,**k:MO(*a,**(dict(themes=('怪物','元素'))|k))
DROP=[(0,.06),(.05,.14),(.115,.26),(.150,.38),(.140,.50),(.085,.60),(.030,.68),(0,.74)]
@EL('elemental-fire','火精灵','Fire Elemental','跳动的火焰精灵')
def _(c):
    spirit(c,DROP,('e#ff8a3a',),'e#ff8a3a',lambda c:[hb(c,lathe([(0,-.06),(.055,.0),(0,.16)],'e#ffc85a',8).at(x,y,z),'Body') for x,y,z in((.075,.58,-.02),(-.075,.60,-.02),(0,.62,-.05))]+[hb(c,sph(1,'e#ffe08a',14,10,(.085,.10,.03)).at(0,.36,.118),'Body')])
@EL('elemental-water','水精灵','Water Elemental','水滴身体的水精灵')
def _(c):
    spirit(c,DROP,('#4ab0e8',),'#4ab0e8',lambda c:[hb(c,sph(r,'#a8e4fa',9,7).at(x,y,z),'Body') for x,y,z,r in((.10,.62,.05,.026),(-.12,.56,.06,.020),(.04,.72,.0,.018))]+[hb(c,torus(.165,.018,'#d8f4fc',26,6).at(0,.30,0),'Mid'),hb(c,sph(1,'#c8f0fc',9,6,(.022,.032,.010)).rot('z',24).at(-.075,.52,.112),'Body')])
@EL('elemental-wind','风精灵','Wind Elemental','旋风身体的风精灵')
def _(c):
    spirit(c,[(0,.05),(.03,.07),(.07,.18),(.11,.30),(.140,.42),(.132,.52),(.10,.60),(0,.63)],('#c8ecdc',),'#d8f4e8',lambda c:[hb(c,tube([((r+.05*t)*math.cos(TAU*1.1*t+p),y+.05*t,(r+.05*t)*math.sin(TAU*1.1*t+p)) for t in np.linspace(0,1,18)],[.004,.016,.004],'#ffffff',6,30),b) for y,r,p,b in((.10,.07,0,'Low'),(.20,.10,2,'Mid'),(.31,.14,4,'Mid'))]+[hb(c,tube([(0,.60,0),(.05,.68,-.02),(.12,.70,-.02),(.13,.65,0)],[.05,.035,.02,.004],'#c8ecdc',8,16),'Body')])
@EL('elemental-earth','土精灵','Earth Elemental','岩石外壳的土精灵')
def _(c):
    from kit import rock as _r; spirit(c,[(0,.12),(.08,.16),(.14,.28),(.140,.42),(.128,.53),(.07,.60),(0,.61)],('#a8784a',),'#8a6240',lambda c:[hb(c,_r(r,('#8a7a6a','#746656')[i%2],i,(1.2,.8,1)).at(x,y,z),b) for i,(x,y,z,r,b) in enumerate(((0,.60,-.02,.085,'Body'),(.13,.50,-.05,.055,'Body'),(-.13,.50,-.05,.058,'Body'),(.13,.28,.02,.045,'Mid'),(-.12,.26,.03,.042,'Mid'),(0,.10,0,.05,'Low')))]+[hb(c,leaf(.09,.045,'#6fb050',.1,.1,4,.45).rot('x',-35).rot('y',a).at(0,.655,-.02),'Body') for a in(60,-60)])
