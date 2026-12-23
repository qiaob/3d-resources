"""立体界面图标：天气、状态、操作、奖励、徽章、社交、表情和数字骰子"""
from kit import *
from pickups import starp,heartp as _hp,puff
from glyph import glyph,text
from living import sup
from plants import blob,leaf
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f8f5ee','#e0463e','#3f86d8','#f7c32e','#4cae5c','#2a303c','#4a515e','#a2adba','#f0843a','#8a62d0','#f58ab0','#3fbcc4'
def heartp(s=1): P=_hp(s); y0=min(y for _,y in P); return [(x,y) for x,y in P if abs(x)>.12*s or y>0 or y==y0]
def dm(tag): return lambda *a,**k:item(*a[:3],'props',a[3],**(dict(themes=('图标',tag),origin='center',q=.0008)|k))
wt,op,rw,bd,so,em,st=dm('天气'),dm('操作'),dm('奖励'),dm('徽章'),dm('社交'),dm('表情'),dm('状态')
def dsk(r,h,c,n=36,b=.012): return cyl(r,h,c,n=n,b=b,base=False).rot('x',90)
circ=lambda r,n=36,a0=0:[(r*math.cos(a0+TAU*i/n),r*math.sin(a0+TAU*i/n)) for i in range(n)]
def arc(r,t,c,a0,a1,n=24,k=8): return tube([(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),0) for a in np.linspace(a0,a1,max(4,int(abs(a1-a0)/18)))],t,c,k,n)
def rr(w,h,r,n=6): return [(sx*(w/2-r)+r*math.cos(a),sy*(h/2-r)+r*math.sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,3*PI/2)) for a in np.linspace(a0,a0+PI/2,n)]
E_=lambda P,d,c,b=.012:ext(P,d,c,b)
def cloud(c=WH,s=1): return join([sph(r*s,c,18,12).at(x*s,y*s,z*s) for x,y,z,r in((-.17,-.02,0,.12),(0,.06,0,.17),(.17,0,0,.13),(-.08,-.04,.06,.12),(.09,-.04,.06,.12),(.0,-.05,-.05,.13))])
drop=lambda r,c:lathe([(0,-r),(r*.75,-r*.70),(r,0),(r*.62,r*.85),(r*.18,r*1.75),(0,r*2.0)],c,14)
bolt=[(-.05,.20),(.10,.20),(.03,.04),(.12,.04),(-.07,-.24),(-.01,-.04),(-.11,-.04)]
# 天气
@wt('icon-sun','太阳','Sun','带光芒的太阳')
def _(k): k.add(sph(1,YL,24,16,(.16,.16,.12))); [k.add(E_([(-.035,0),(.035,0),(0,.09)],.05,OR,.010).at(0,.20,0).rot('z',i*36),'r' if i%2==0 else False) for i in range(10)]
@wt('icon-moon','月亮','Moon','弯月和星星')
def _(k): A=np.linspace(.75,TAU-.75,22); k.add(E_([(.22*math.cos(a),.22*math.sin(a)) for a in A]+[(.075+.165*math.cos(a),.165*math.sin(a)) for a in np.linspace(TAU-1.05,1.05,16)],.09,YL,.006)); [k.add(E_(starp(r,r*.45),.03,WH,.005).at(x,y,.0),False) for x,y,r in((.14,.10,.045),(.20,-.03,.030))]
@wt('icon-cloudy','多云','Partly Cloudy','云后露出太阳')
def _(k): k.add(sph(1,YL,20,13,(.13,.13,.10)).at(.13,.12,-.08)); [k.add(E_([(-.022,0),(.022,0),(0,.06)],.03,OR,.006).at(0,.155,0).rot('z',i*40).at(.13,.12,-.08),False) for i in range(9)]; k.add(cloud().at(-.03,-.03,.02),'c')
@wt('icon-rain','下雨','Rain','下雨的云')
def _(k): k.add(cloud('#a8b8c8').at(0,.08,0)); [k.add(drop(.026,BL).rot('z',12).at(x,y,.03),False) for x,y in((-.16,-.13),(-.05,-.17),(.06,-.12),(.16,-.17),(-.10,-.24),(.10,-.24))]
@wt('icon-thunder','雷雨','Thunderstorm','闪电乌云')
def _(k): k.add(cloud('#6a7488').at(0,.10,0)); k.add(E_([(x*.95,y*.95) for x,y in bolt],.05,'e#ffd83a',.010).at(.0,-.12,.05),'b')
@wt('icon-snow','下雪','Snow','下雪的云')
def _(k): k.add(cloud('#e4ecf4').at(0,.09,0)); [k.add(join([box(.075,.014,.014,'#8ad0f0',.004,False).rot('z',a) for a in(0,60,120)]).at(x,y,.03),False) for x,y in((-.14,-.13),(0,-.17),(.14,-.12),(-.07,-.25),(.08,-.26))]
@wt('icon-snowflake','雪花','Snowflake','六角雪花')
def _(k): [k.add(join([box(.030,.24,.040,'#8ad4f4',.010),box(.022,.085,.034,'#8ad4f4',.008,False).rot('z',45).at(.034,.17,0),box(.022,.085,.034,'#8ad4f4',.008,False).rot('z',-45).at(-.034,.17,0)]).rot('z',a),f'{a}') for a in range(0,360,60)]
@wt('icon-wind','刮风','Wind','卷曲风线')
def _(k): [k.add(tube([(-.22,y,0),((x-.22)/2,y,0),(x,y,0),(x+s*.0+r*.9,y+s*r*.9,0),(x,y+s*r*1.8,0),(x-r*.75,y+s*r*1.1,0)],.021,'#8ac8e0',9,44),f'{i}') for i,(y,x,r,s) in enumerate(((.05,.06,.065,1),(-.03,.14,.055,-1),(-.12,.0,.045,-1)))]
@wt('icon-rainbow','彩虹','Rainbow','两朵云托着的彩虹')
def _(k): [k.add(arc(.24-.030*i,.0165,c,0,180,26).at(0,-.08,0),'a' if i==0 else False) for i,c in enumerate((RD,OR,YL,GN,BL,PU))]; [k.add(cloud(WH,.42).at(s*.17,-.10,.02),f'c{s}') for s in(-1,1)]
@wt('icon-umbrella','雨伞图标','Umbrella Icon','彩色雨伞')
def _(k): n=8; [k.add(M(np.array([[0,.20,0],[.23*math.cos(a),.02,.23*math.sin(a)],[.23*math.cos(b),.02,.23*math.sin(b)]]),[(0,2,1)],[(RD,WH)[i%2]]),False) for i,(a,b) in enumerate((TAU*i/n,TAU*(i+1)/n) for i in range(n))]; k.add(lathe([(.20,.012),(0,.17)],tone(RD,-.15),8,None).flip(),False); k.h['u']=[lathe([(.23,.02),(0,.20)],RD,8).v]; k.add(tube([(0,.22,0),(0,0,0),(0,-.20,0),(.03,-.245,0),(.065,-.20,0)],.012,WL,8,24),'h')
# 操作
@op('icon-play','播放键','Play','圆形播放按钮')
def _(k): k.add(dsk(.22,.07,GN)); k.add(E_([(-.065,.10),(.115,0),(-.065,-.10)][::-1],.05,WH).at(0,0,.045),False)
@op('icon-pause','暂停键','Pause','圆形暂停按钮')
def _(k): k.add(dsk(.22,.07,OR)); [k.add(box(.05,.18,.05,WH,.010,False).at(s*.05,0,.045),False) for s in(-1,1)]
@op('icon-home','主页','Home','小房子主页图标')
def _(k): k.add(box(.26,.20,.10,WH,.010).at(0,-.19,0)); k.add(E_([(-.22,0),(.22,0),(0,.20)],.13,RD,.018).at(0,.0,0),'r'); k.add(box(.075,.12,.02,WL,.004).at(0,-.19,.052),False); k.add(box(.05,.10,.06,OR,.006).at(.11,.06,0),False)
@op('icon-settings','设置','Settings','齿轮设置图标')
def _(k):
    n=8; P=[]
    for i in range(n): a=TAU*i/n; P+=[(r*math.cos(a+d),r*math.sin(a+d)) for r,d in((.165,-.24),(.225,-.15),(.225,.15),(.165,.24))]
    k.add(E_(P,.08,GY,.014)); k.add(dsk(.085,.086,IR,24,.0),False); k.add(torus(.085,.014,tone(GY,.10),26,6).rot('x',90).at(0,0,.042),False)
@op('icon-search','搜索','Search','放大镜')
def _(k): k.add(torus(.13,.028,BL,32,9).rot('x',90).at(-.04,.05,0)); k.add(dsk(.12,.014,'#c8ecf8',28,0).at(-.04,.05,0),False); k.add(tube([(.065,-.055,0),(.18,-.17,0)],.030,YL,11),'h'); k.add(tube([(-.10,.11,.012),(-.12,.05,.012)],.010,WH,7),False)
@op('icon-cart','购物车图标','Cart Icon','立体购物车图标')
def _(k): k.add(E_([(-.12,-.06),(.14,-.06),(.20,.10),(-.16,.10)],.16,OR,.014)); [k.add(box(.012,.13,.166,tone(OR,-.14),0).at(-.10+.075*i,-.045,0),False) for i in range(4)]; k.add(tube([(-.25,.17,0),(-.20,.17,0),(-.15,.0,0),(-.12,-.11,0),(.14,-.11,0)],.014,IR,8,24),False); [k.add(join([dsk(.036,.04,DK,16,.006),dsk(.016,.044,WH,10,0)]).at(x,-.17,z),f'w{x}{z}') for x in(-.09,.12) for z in(-.05,.05)]
@op('icon-volume','音量','Volume','喇叭音量图标')
def _(k): k.add(E_([(-.20,-.065),(-.12,-.065),(.0,-.17),(.0,.17),(-.12,.065),(-.20,.065)],.09,CY,.014)); [k.add(arc(r,.015,CY,-48,48,16).at(.0,0,0),f'{r}') for r in(.09,.155,.22)]
@op('icon-lock-open','开锁','Unlocked','打开的挂锁，锁环可转')
def _(k): k.add(box(.26,.20,.11,YL,.024).at(0,-.20,0)); k.add(join([dsk(.026,.012,DK,14,0).at(0,-.085,.056),box(.018,.06,.012,DK,0).at(0,-.145,.056)]),False); k.part('Shackle',(-.075,.0,0),tube([(-.075,-.02,0),(-.075,.10,0),(-.045,.165,0),(.0,.185,0),(.045,.165,0),(.075,.10,0)],.021,GY,10,28).rot('y',0).at(0,.02,0),'s')
@op('icon-trash','删除','Delete','垃圾桶图标，桶盖可开')
def _(k): k.add(lathe([(.10,-.20),(.125,.08),(.115,.08),(.09,-.19)],RD,20)); [k.add(box(.012,.20,.012,WH,.003).at(0,-.16,.116).rot('y',a),False) for a in(-40,0,40)]; k.part('Lid',(-.13,.09,0),join([cyl(.14,.028,RD,n=22,b=.008).at(0,.09,0),torus(.035,.012,RD,14,6,.5).rot('x',90).at(0,.115,0)]),'l')
@op('icon-refresh','刷新','Refresh','环形刷新箭头')
def _(k): [k.add(join([arc(.15,.026,GN,20,150,22),E_([(-.065,0),(.065,0),(0,-.11)][::-1],.05,GN,.008).rot('z',-6).at(.15,.055,0)]).rot('z',a),f'{a}') for a in(0,180)]
@op('icon-map','地图图标','Map Icon','折叠地图和定位针')
def _(k): [k.add(E_([(-.055,-.13+.02*((i)%2)),(.055,-.13+.02*((i+1)%2)),(.055,.10+.02*((i+1)%2)),(-.055,.10+.02*(i%2))],.018,c,.002).rot('y',(-1)**i*22).at(-.156+.104*i,-.05,0),f'{i}') for i,c in enumerate(('#a8d87a','#f2e2a8','#a8d87a','#8ac8e8'))]; k.add(tube([(-.18,-.12,.03),(-.08,-.02,.03),(.02,-.09,.03)],.008,RD,6,12),False); k.add(join([sph(.055,RD,16,11).at(0,.13,0),lathe([(0,0),(.045,.10)],RD,14),sph(.022,WH,10,7).at(0,.135,.042)]).at(.07,-.02,.05),'p')
@op('icon-bag','背包图标','Backpack Icon','背包界面图标')
def _(k): k.add(sup(OR,20,14,(.16,.17,.10),.7).at(0,-.03,0)); k.add(sup(tone(OR,-.10),18,8,(.15,.055,.11),.7).at(0,.07,.0),False); k.add(sup(tone(OR,.10),16,10,(.10,.07,.04),.7).at(0,-.10,.09),'p'); k.add(torus(.045,.013,WL,16,6,.5).rot('x',90).at(0,.135,0),False); k.add(box(.03,.045,.02,YL,.005).at(0,-.005,.105),False)
@op('icon-cursor-hand','手指光标','Hand Cursor','指向的手')
def _(k): k.add(sup(WH,18,12,(.105,.095,.05),.75).at(0,-.10,0)); k.add(tube([(-.045,-.05,0),(-.050,.08,0),(-.050,.17,0),(-.050,.19,0)],[.033,.033,.031,.012],WH,12,14),'f'); [k.add(tube([(x,-.05,.01),(x,.0,.02),(x,.02,.022)],[.031,.031,.018],WH,11,10),False) for x in(.012,.066)]; k.add(tube([(-.09,-.10,.01),(-.15,-.03,.015),(-.165,.0,.015)],[.032,.028,.012],WH,11,10),False); k.add(cyl(.085,.05,BL,n=18,b=.010).at(0,-.25,0),'c')
@op('icon-keycap-wasd','方向键帽','WASD Keycaps','WASD 键帽')
def _(k): [k.add(join([box(.13,.075,.13,WH,.018).at(0,0,0),text(ch,.055,DK,.17).rot('x',-90).at(0,.077,0)]).at(x,-.04,z),ch) for ch,x,z in(('W',0,-.075),('A',-.145,.07),('S',0,.07),('D',.145,.07))]
@op('icon-button-xyab','手柄按键','Gamepad Buttons','四色手柄按键')
def _(k): [k.add(join([dsk(.075,.05,c,24,.014),text(ch,.075,WH,.17).at(0,0,.027)]).at(x,y,0),ch) for ch,x,y,c in(('Y',0,.10,YL),('X',-.10,0,BL),('B',.10,0,RD),('A',0,-.10,GN))]
# 奖励
@rw('icon-crown','皇冠图标','Crown Icon','圆润金皇冠')
def _(k): k.add(E_([(-.20,-.12),(.20,-.12),(.23,.12),(.10,.02),(0,.17),(-.10,.02),(-.23,.12)],.09,YL,.018)); k.add(box(.41,.05,.10,OR,.010,False).at(0,-.12,0),False); [k.add(sph(.028,c,10,7).at(x,y,0),False) for x,y,c in((-.23,.135,RD),(0,.19,BL),(.23,.135,RD))]; [k.add(sph(1,c,8,6,(.020,.024,.012)).at(x,-.05,.048),False) for x,c in((-.10,GN),(0,RD),(.10,GN))]
@rw('icon-diamond','钻石图标','Diamond Icon','大切面蓝钻')
def _(k): k.add(lathe([(0,-.22),(.215,.045),(.135,.15),(0,.15)],'#4fc4f0',8)); k.add(lathe([(.1355,.1505),(.0,.152)],'#c8f2ff',8),False)
@rw('icon-coin-bag','钱袋图标','Money Bag','鼓鼓的钱袋')
def _(k): k.add(lathe([(.10,-.20),(.18,-.13),(.17,.0),(.07,.09),(.10,.16),(.085,.165),(0,.10)],'#c8904a',22)); k.add(torus(.072,.018,RD,20,7).at(0,.09,0),False); k.add(dsk(.075,.03,YL,24,.008).at(0,-.07,.165),False); k.add(text('$',.085,OR,.17).at(0,-.07,.184),False)
@rw('icon-gift','礼物图标','Gift Icon','礼物盒图标，盖可开')
def _(k): k.add(box(.28,.20,.28,RD,.016).at(0,-.20,0)); k.add(join([box(.055,.202,.284,YL,0),box(.284,.202,.055,YL,0)]).at(0,-.201,0),False); k.part('Lid',(0,.0,-.15),join([box(.32,.07,.32,RD,.014),box(.057,.072,.324,YL,0),box(.324,.072,.057,YL,0)]+[torus(.055,.018,YL,18,7).rot('x',90).rot('z',s*35).at(s*.055,.11,0) for s in(-1,1)]+[sph(.026,YL,10,7).at(0,.085,0)]),'l')
@rw('icon-ribbon-first','第一名绶带','First Place Ribbon','第一名绶带')
def _(k): [k.add(E_([(-.045,0),(.045,0),(.045,-.20),(0,-.16),(-.045,-.20)][::-1],.020,BL,.003).rot('z',s*16).at(s*.05,-.05,-.02),f'{s}') for s in(-1,1)]; k.add(E_([((.165 if i%2 else .145)*math.cos(TAU*i/36),(.165 if i%2 else .145)*math.sin(TAU*i/36)) for i in range(36)],.045,BL,.006).at(0,.07,0)); k.add(dsk(.115,.055,YL,30,.008).at(0,.07,0),False); k.add(text('1',.12,WH,.18).at(0,.07,.030),False)
@rw('icon-laurel','桂叶奖章','Laurel Medal','桂叶围绕的星章')
def _(k): k.add(E_(starp(.12,.055),.06,YL,.012).at(0,.02,0)); [k.add(leaf(.085,.045,(GN,tone(GN,.10))[i%2],.1,.2,4,.4).rot('x',-90).rot('z',s*(-(180-math.degrees(a))-90+62)).at(s*.19*math.sin(a),-.19*math.cos(a)+.0,0),False) for s in(-1,1) for i,a in enumerate(np.linspace(.25,2.5,8))]; k.h['l']=[box(.44,.42,.04,GN,0).at(0,-.20,0).v]; k.add(arc(.19,.009,GN,-232,52,36,5),False)
@rw('icon-chest-closed','宝箱图标','Chest Icon','圆润宝箱图标，箱盖可开')
def _(k): c='#b8703a'; k.add(box(.36,.16,.24,c,.018).at(0,-.18,0)); k.part('Lid',(0,-.02,-.12),join([ext([(.125*math.cos(a),.115*math.sin(a)) for a in np.linspace(0,PI,12)],.37,c,.012).rot('y',90),ext([(.132*math.cos(a),.122*math.sin(a)) for a in np.linspace(0,PI,12)],.05,YL,.006).rot('y',90).at(-.12,0,0),ext([(.132*math.cos(a),.122*math.sin(a)) for a in np.linspace(0,PI,12)],.05,YL,.006).rot('y',90).at(.12,0,0),box(.08,.09,.03,YL,.010).at(0,-.045,.125)]).at(0,-.02,0),'l'); [k.add(box(.05,.162,.25,YL,.004).at(x,-.181,0),False) for x in(-.12,.12)]
@rw('icon-lucky-clover','四叶草','Four-leaf Clover','幸运四叶草')
def _(k): [k.add(E_(heartp(.105),.045,GN,.012).at(0,.115,0).rot('z',45+90*i),f'{i}') for i in range(4)]; k.add(tube([(0,0,-.005),(.03,-.13,-.005),(.10,-.22,-.005)],[.014,.013,.010],tone(GN,-.12),8,14),False)
# 徽章
def shieldp(s=1): return [(x*s,y*s) for x,y in((-.18,.19),(0,.23),(.18,.19),(.18,.0),(.12,-.13),(0,-.23),(-.12,-.13),(-.18,.0))][::-1]
for i,(id,zh,en,c,c2,fn) in enumerate((('badge-bronze','铜徽章','Bronze Badge','#c07a45','#e0a070',lambda:E_(starp(.075,.034),.03,WH,.005)),('badge-silver','银徽章','Silver Badge','#a8b4c0','#dfe6ee',lambda:E_(starp(.075,.034),.03,'#5a7ab0',.005)),('badge-gold','金徽章','Gold Badge','#e8a82a','#fbdc6a',lambda:E_(starp(.075,.034),.03,RD,.005)),('badge-platinum','铂金徽章','Platinum Badge','#4fb8b0','#b8f0e8',lambda:lathe([(0,-.075),(.07,.015),(.045,.05),(0,.05)],WH,6)),('badge-master','大师徽章','Master Badge','#7a4ac0','#d8b0ff',lambda:E_([(-.075,-.05),(.075,-.05),(.085,.05),(.038,.01),(0,.07),(-.038,.01),(-.085,.05)],.03,YL,.005)))):
    @bd(id,zh,en,zh+'段位徽章')
    def _(k,c=c,c2=c2,fn=fn,i=i):
        k.add(E_(shieldp(1),.06,c,.012)); k.add(E_(shieldp(.80),.07,c2,.008),False); k.add(fn().at(0,.01,.045),False); [k.add(E_([(0,0),(.12,.05),(.14,.13),(.05,.10)][::q],.03,c,.006).sc(q,1,1).at(q*.17,-.02+.09*j,-.01),False) for q in(1,-1) for j in range(max(0,i-1))]; [k.add(sph(.018,c2,8,6).at(x,.215-abs(x)*.22,.02),False) for x in((0,) if i<2 else (-.07,0,.07))]
# 社交
@so('icon-mail','邮件图标','Mail Icon','信封图标')
def _(k): k.add(box(.40,.27,.06,WH,.012,False)); k.add(E_([(-.19,.125),(0,-.03),(.19,.125)][::1],.068,'#d8e4f0',.0),False); k.add(join([tube([(-.185,.12,.034),(0,-.035,.036)],.008,BL,6),tube([(0,-.035,.036),(.185,.12,.034)],.008,BL,6)]),False); k.add(dsk(.055,.04,RD,20,.008).at(.18,.13,.03),'n'); k.add(text('1',.055,WH,.18).at(.18,.13,.051),False)
@so('icon-chat','聊天','Chat','两个聊天气泡')
def _(k): k.add(join([E_(rr(.30,.21,.07),.055,BL,.012).at(-.05,.06,0),E_([(-.13,-.02),(-.04,-.02),(-.14,-.10)][::-1],.05,BL,.006)])); k.add(join([E_(rr(.24,.16,.06),.055,WH,.012).at(.10,-.09,.05),E_([(.12,-.15),(.20,-.21),(.19,-.14)],.05,WH,.004).at(0,0,.05)]),'b'); [k.add(sph(.018,IR,8,6).at(.04+.06*i,-.09,.080),False) for i in range(3)]; [k.add(box(w,.020,.012,WH,.003).at(-.05-.02*(i),.085-.05*i,.030),False) for i,w in enumerate((.20,.16))]
@so('icon-thumbs-up','点赞','Thumbs Up','点赞手势')
def _(k): k.add(box(.09,.20,.10,BL,.016).at(-.17,-.20,0)); k.add(sup('#f7c98a',18,12,(.115,.095,.055),.7).at(.015,-.09,0)); k.add(tube([(-.05,-.05,0),(-.02,.05,0),(.01,.12,0),(.015,.17,0),(.01,.19,0)],[.050,.044,.036,.034,.014],'#f7c98a',12,18),'t'); [k.add(tube([(.06,-.025-.050*i,.022),(.125,-.025-.050*i,.026),(.145,-.025-.050*i,.010)],[.026,.026,.014],'#f7c98a',10,10),False) for i in range(4)]
@so('icon-heart-plus','加好友爱心','Heart Plus','带加号的爱心')
def _(k): k.add(E_(heartp(.20),.10,RD,.030)); k.add(join([dsk(.075,.05,GN,24,.010),box(.085,.024,.02,WH,.004,False).at(0,0,.028),box(.024,.085,.02,WH,.004,False).at(0,0,.028)]).at(.14,-.11,.055),'p')
@so('icon-friends','好友','Friends','两个小人头像')
def _(k): [k.add(join([sph(.065*s,c2,16,11).at(0,.09*s,0),lathe([(.105*s,-.11*s),(.10*s,-.04*s),(.05*s,.03*s),(0,.035*s)],c,18).sc(1,1,.7)]).at(x,y,z),f'{x}') for x,y,z,s,c,c2 in((-.09,.0,.04,1.15,BL,'#f7c98a'),(.11,.0,-.05,1.0,PK,'#f7d4a8'))]
@so('icon-bell','铃铛','Bell','通知铃铛，可摇')
def _(k): k.part('Bell',(0,.18,0),join([lathe([(.17,-.13),(.16,-.10),(.115,-.04),(.10,.08),(.06,.145),(0,.16)],YL,24),torus(.165,.018,OR,26,6).at(0,-.12,0),sph(.030,YL,10,7).at(0,.175,0)]),'b'); k.part('Clapper',(0,.10,0),sph(.042,OR,12,8).at(0,-.165,0),'c'); k.add(dsk(.055,.04,RD,20,.008).at(.12,.13,.06),'n')
@so('icon-trophy','奖杯图标','Trophy Icon','圆润奖杯图标')
def _(k): k.add(lathe([(.085,-.22),(.085,-.17),(.025,-.13),(.025,-.07),(.09,-.03),(.13,.07),(.135,.18),(.115,.18),(.10,.08),(0,.0)],YL,24)); [k.add(torus(.060,.015,YL,18,6,.62).rot('x',90).rot('z',90+34 if s<0 else 124 if s<0 else -101).at(s*.135,.09,0),False) for s in(-1,1)]; k.add(box(.20,.05,.16,DK,.010).at(0,-.265,0),'b'); k.add(E_(starp(.050,.022),.02,WH,.004).at(0,.09,.128),False)
# 表情
def face(id,zh,en,fn,c=YL):
    @em(id,zh,en,zh+'表情球')
    def _(k): k.add(sph(.20,c,30,20)); fn(k)
Z=lambda x,y,d=0:math.sqrt(max(0,.04-x*x-y*y))+d
def eyeb(k,x,y=.045,rx=.020,ry=.032,c=DK): k.add(sph(1,c,10,8,(rx,ry,.012)).rot('y',math.degrees(math.atan2(x,Z(x,y)))).at(x,y,Z(x,y)),False)
def ln(k,P,r=.010,c=DK): k.add(tube([(x,y,Z(x,y,.002)) for x,y in P],r,c,7,20),False)
smile=lambda w,y,d:[(w*t,y-d*(1-t*t)) for t in np.linspace(-1,1,7)]
def blush(k): [k.add(sph(1,'#f79a7a',9,5,(.028,.018,.006)).rot('y',s*42).at(s*.125,-.015,Z(.125,.015,.0)),False) for s in(-1,1)]
def mouthopen(k,c='#7a2a34',w=.075,h=.055,y=-.055): k.add(E_([(w*math.cos(a),h*math.sin(a)) for a in np.linspace(PI,TAU,12)],.030,c,.004).at(0,y,Z(0,y,-.010)),False)
face('emoji-smile','微笑','Smile',lambda k:([eyeb(k,s*.065) for s in(-1,1)],ln(k,smile(.085,-.040,.050)),blush(k)))
face('emoji-laugh','大笑','Laugh',lambda k:([ln(k,[(s*.065-.032,.035),(s*.065,.070),(s*.065+.032,.035)]) for s in(-1,1)],mouthopen(k,h=.075,w=.09,y=-.025),blush(k)))
face('emoji-love','爱心眼','Heart Eyes',lambda k:([k.add(E_(heartp(.050),.024,RD,.006).rot('y',s*22).at(s*.075,.045,Z(.075,.045,.002)),False) for s in(-1,1)],mouthopen(k)))
face('emoji-cry','大哭','Crying',lambda k:([ln(k,[(s*.065-.030,.060),(s*.065,.040),(s*.065+.030,.060)]) for s in(-1,1)],[ln(k,[(s*.075,.030),(s*.090,-.03),(s*.092,-.10)],.018,'#6ac4f0') for s in(-1,1)],k.add(E_([(.045*math.cos(a),.050*math.sin(a)) for a in np.linspace(0,PI,12)],.030,'#7a2a34',.004).at(0,-.095,Z(0,.07,-.012)),False)))
face('emoji-angry','生气','Angry',lambda k:([eyeb(k,s*.065,.025) for s in(-1,1)],[ln(k,[(s*.105,.095),(s*.030,.058)],.012) for s in(-1,1)],ln(k,smile(.060,-.085,-.030))),'#e8583a')
face('emoji-surprised','惊讶','Surprised',lambda k:([eyeb(k,s*.065,.055,.020,.026) for s in(-1,1)],k.add(sph(1,'#7a2a34',12,8,(.030,.040,.014)).at(0,-.065,Z(0,.065)),False),[ln(k,[(s*.035,.115),(s*.065,.125),(s*.095,.112)],.008) for s in(-1,1)]))
face('emoji-cool','墨镜','Cool',lambda k:([k.add(E_([(-.05,.030),(.05,.030),(.040,-.030),(-.030,-.036)][::-1],.020,DK,.006).rot('y',s*24).at(s*.068,.045,Z(.068,.045,.006)),False) for s in(-1,1)],k.add(box(.06,.012,.014,DK,.002).at(0,.062,.196),False),ln(k,[(-.05,-.075),(.0,-.085),(.05,-.070),(.075,-.045)])))
face('emoji-sleepy','困倦','Sleepy',lambda k:([ln(k,[(s*.065-.032,.050),(s*.065,.032),(s*.065+.032,.050)]) for s in(-1,1)],k.add(sph(1,'#7a2a34',10,7,(.022,.018,.012)).at(.0,-.065,Z(0,.065)),False),[k.add(text('Z',s,BL,.18).at(x,y,.08),False) for x,y,s in((.17,.15,.05),(.23,.21,.07))],k.add(sph(.030,'g#bfe4f8',12,8).at(.055,-.045,.205),False)))
face('emoji-wink','眨眼吐舌','Wink',lambda k:(eyeb(k,-.065),ln(k,[(.035,.050),(.065,.060),(.100,.045)]),ln(k,smile(.080,-.040,.040)),k.add(sph(1,PK,12,7,(.028,.034,.014)).at(.020,-.105,Z(.02,.10,.004)),False)))
face('emoji-dizzy','晕','Dizzy',lambda k:([k.add(join([box(.070,.015,.012,DK,.003,False).rot('z',a) for a in(45,-45)]).rot('y',s*20).at(s*.070,.045,Z(.07,.045,.002)),False) for s in(-1,1)],ln(k,[(-.07,-.07),(-.035,-.055),(0,-.075),(.035,-.055),(.07,-.07)]),[k.add(E_(starp(.032,.014),.014,YL,.002).at(.20*math.cos(a),.225,.20*math.sin(a)),False) for a in np.arange(5)*TAU/5]),'#c8e08a')
# 状态
@st('status-poison','中毒状态','Poison Status','绿色毒滴骷髅')
def _(k): k.add(drop(.15,'#7ac83a').at(0,-.05,0)); k.add(join([sph(1,WH,14,9,(.065,.058,.02)),box(.055,.035,.02,WH,.008).at(0,-.075,0)]+[sph(1,DK,8,6,(.018,.020,.010)).at(s*.026,.0,.018) for s in(-1,1)]).at(0,-.05,.142),False)
@st('status-burn','灼烧状态','Burn Status','火焰状态图标')
def _(k): k.add(lathe([(0,-.18),(.13,-.13),(.155,-.03),(.10,.09),(.05,.17),(0,.26)],'e#ff7a2a',16).warp(lambda v:v+np.c_[.05*np.sin(v[:,1]*9),0*v[:,1],0*v[:,1]])); k.add(lathe([(0,-.16),(.08,-.12),(.09,-.05),(.04,.05),(0,.11)],'e#ffd84a',14).at(0,-.005,.085),False)
@st('status-freeze','冰冻状态','Freeze Status','冰块里的雪花')
def _(k): k.add(box(.30,.30,.30,'g#a8e0f8',.03).at(0,-.15,0)); [k.add(box(.022,.20,.022,'#e8f8ff',.005,False).rot('z',a),False) for a in(0,60,120)]; [k.add(lathe([(.03,0),(0,.08)],'#d8f4ff',5).at(x,.14,z),False) for x,z in((-.09,.06),(.08,-.05),(.02,.09))]
@st('status-shield','护盾状态','Shield Status','蓝色护盾状态')
def _(k): k.add(E_(shieldp(1),.07,BL,.018)); k.add(E_([(x*.78,y*.78) for x,y in shieldp(1)],.076,'#8ac4f8',.006),False); k.add(join([box(.05,.20,.02,WH,.005,False),box(.17,.05,.02,WH,.005,False).at(0,.03,0)]).at(0,.0,.045),False)
@st('status-attack-up','攻击提升','Attack Up','剑和上升箭头')
def _(k): k.add(join([E_([(-.028,-.08),(.028,-.08),(.028,.16),(0,.21),(-.028,.16)],.026,'#d4dbe2',.010),box(.14,.030,.040,YL,.008,False).at(0,-.09,0),cyl(.015,.08,WL,n=9).at(0,-.18,0),sph(.022,YL,9,6).at(0,-.19,0)]).rot('z',28).at(-.05,0,0)); k.add(E_([(-.035,-.10),(.035,-.10),(.035,.0),(.085,.0),(0,.11),(-.085,.0),(-.035,.0)],.05,RD,.012).at(.13,-.04,.03),'a')
@st('status-speed-up','速度提升','Speed Up','带翅膀的鞋')
def _(k): k.add(tube([(-.09,.10,0),(-.09,-.02,0),(-.07,-.07,0)],[.058,.055,.058],CY,14,10)); k.add(sph(1,CY,18,11,(.135,.062,.065)).at(.005,-.09,0).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.135),v[:,2]])); k.add(box(.29,.028,.14,WH,.008).at(.0,-.165,0),'s'); [k.add(leaf(L,.05,WH,.1,.1,4,.6).rot('x',-t).rot('y',-90).at(-.12,.02+.035*i,.05),False) for i,(L,t) in enumerate(((.11,6),(.14,24),(.16,42)))]; [k.add(tube([(x,.0-.03*i,.056),(x+.05,-.02-.03*i,.060)],.006,WH,5),False) for i,x in enumerate((-.05,-.02,.02))]
@st('status-heal','治疗状态','Heal Status','绿色加号')
def _(k): k.add(join([box(.13,.36,.10,GN,.022,False),box(.36,.13,.10,GN,.022,False)])); [k.add(join([box(.018,.055,.018,'#a8f0a0',.003,False),box(.055,.018,.018,'#a8f0a0',.003,False)]).at(x,y,.06),False) for x,y in((.17,.16),(-.17,-.15),(-.16,.15))]
@st('status-stun','眩晕状态','Stun Status','环绕的星星，可旋转')
def _(k): k.part('Ring',(0,0,0),join([torus(.19,.010,'#f7e08a',36,5)]+[E_(starp(.060,.027),.03,YL,.006).at(0,0,.19).rot('y',i*90) for i in range(4)]),'r'); k.add(tube([(.09*(1-t)*math.cos(12*t),.0+.10*t-.05,.09*(1-t)*math.sin(12*t)) for t in np.linspace(0,.95,14)],.010,WH,6,50),'s')
