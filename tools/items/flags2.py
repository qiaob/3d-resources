"""旗帜、招牌、横幅与路标：虚构阵营旗、店招、霓虹、节日横幅"""
from kit import *
from pickups import starp,heartp
from living import sup
from elemental import gear,bolt,wing,crys
from glyph import glyph,text
WH,DK,IR,GY,CH,GO,RD,BL,YL,GN,PU,PK,CY,OR,WL,WD='#f6f3ea','#262a34','#474e5a','#a2abb5','#ccd3da','#e0ae40','#c83c38','#35609a','#f2c23c','#3f8a56','#7a52a8','#f09ab0','#4ab0b8','#e8843a','#b88a55','#6e4c34'
C6=(RD,OR,YL,GN,BL,PU)
def dm(tag,cat='facilities'): return lambda *a,**k:item(*a[:3],k.pop('cat',cat),a[3],**(dict(themes=('标识',tag),maxh=9)|k))
fl,sg,bn,rd=dm('旗帜'),dm('招牌'),dm('横幅'),dm('路标')
def cloth(P,F_,C,off=.008): n=np.array(P); return join([M(n,F_,C),M(n-np.array([0,0,off]),[f[::-1] for f in F_],C)])
def flagm(w,h,cf,wave=.09,nx=14,ny=6):
    P=[(w*i/nx,-h*j/ny,wave*math.sin(i/nx*5.2)*(i/nx)**.6) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(ny) for i in range(nx)]; C=[cf((i+.5)/nx,(j+.5)/ny) for j in range(ny) for i in range(nx)]; return cloth(P,F,C)
def onflag(m,w,h,x,y,wave=.09): # 图案贴到飘动的旗面上，正反两面
    q=m.at(x,-y,0); z=lambda v:wave*np.sin(np.clip(v[:,0]/w,0,1)*5.2)*np.clip(v[:,0]/w,0.001,1)**.6; a=q.warp(lambda v:np.c_[v[:,0],v[:,1],v[:,2]+z(v)+.006]); return join([a,q.rot('y',180).at(2*x,0,0).warp(lambda v:np.c_[v[:,0],v[:,1],v[:,2]+z(v)-.014])])
def pole(h,r=.03,top=GO): return join([cyl(r,h,WD,n=9),sph(r*1.9,top,9,7).at(0,h+r,0),cyl(.18,.08,IR,n=14,b=.02)])
FAC=dict(sun=('烈阳','Sun',RD,YL,lambda:join([sph(1,GO,18,6,(.13,.13,.006))]+[ext([(-.03,.15),(.03,.15),(0,.24)],.008,GO,0).rot('z',30*i) for i in range(12)])),
 moon=('银月','Moon',BL,CH,lambda:join([ext([(.17*math.cos(a),.17*math.sin(a)) for a in np.linspace(.75,TAU-.75,22)]+[(.064+.131*math.cos(a),.131*math.sin(a)) for a in np.linspace(TAU-1.086,1.086,18)],.010,CH,0),*[sph(1,CH,8,5,(.030,.030,.006)).at(.075,0,0) for _ in(0,)]]).rot('z',90)),
 leaf=('翠叶','Leaf',GN,'#d8e88a',lambda:join([ext([(0,-.20),(.11,-.10),(.08,.0),(.13,.06),(.06,.12),(0,.22),(-.06,.12),(-.13,.06),(-.08,.0),(-.11,-.10)],.010,'#d8e88a',0),box(.014,.36,.014,GN,0).at(0,-.18,0)])),
 wing=('暗翼','Wing',DK,PU,lambda:join([wing(.20,.012,PU).at(.02,.02,0),wing(.20,.012,PU).at(.02,.02,0).mir('x'),sph(1,'e#c07aff',10,6,(.04,.05,.010))])),
 gear=('铁砧','Gear',IR,OR,lambda:join([gear(.19,.010,OR,10),cyl(.08,.016,IR,n=18,b=0,base=False).rot('x',90)])),
 wave=('海潮','Wave',CY,WH,lambda:join([tube([(-.22+.44*t,.10-.09*i+.035*math.sin(t*14),0) for t in np.linspace(0,1,24)],.016,WH,5,40,flat=.4) for i in range(3)])))
for key,(zh,en,c1,c2,m) in FAC.items():
    def f(k,c1=c1,c2=c2,m=m):
        k.add(pole(2.7),'p'); k.add(flagm(1.25,.8,lambda u,v:c2 if v<.12 or v>.88 else c1).at(.03,2.62,0),False); k.add(onflag(m(),1.25,.8,.62,.40).at(.03,2.62,0),False); k.h['f']=[box(1.25,.8,.12,c1,0).at(.65,1.82,0).v]
    fl(f'flag-{key}-faction',f'{zh}阵营旗',f'{en} Faction Flag',f'虚构的{zh}阵营旗帜')(f)
    def g(k,c1=c1,c2=c2,m=m):
        P=[(-.30,0),(.30,0),(.30,-1.05),(0,-1.30),(-.30,-1.05)]; k.add(cyl(.018,.74,WD,n=8,base=False).rot('z',90).at(0,.62,.05)); [k.add(sph(.03,GO,8,6).at(s*.37,.62,.05),False) for s in(-1,1)]; k.add(ext(P[::-1],.018,c2,.002).at(0,.62,.05),'b'); k.add(ext([(x*.86,y*.93-.03) for x,y in P][::-1],.024,c1,0).at(0,.62,.05),False); k.add(m().sc(1.05).at(0,.08,.068),False)
    fl(f'banner-{key}-wall',f'{zh}挂旗',f'{en} Wall Banner',f'虚构的{zh}阵营挂旗',origin='wall')(g)
@fl('flag-checkered-race','赛车格子旗','Checkered Flag','黑白格终点旗',cat='props')
def _(k): k.add(cyl(.012,.95,WL,n=8)); k.add(flagm(.55,.42,lambda u,v:(DK,WH)[(int(u*7)+int(v*3))%2],.05,14,6).at(.01,.93,0),False); k.h['f']=[box(.55,.42,.06,WH,0).at(.28,.51,0).v]
@fl('flag-white-surrender','小白旗','White Flag','树枝小白旗',cat='props')
def _(k): k.add(tube([(0,0,0),(.015,.4,0),(0,.8,0)],[.013,.011,.008],WD,7,10)); k.add(flagm(.42,.30,lambda u,v:WH,.05).at(.005,.78,0),False)
@fl('flag-golf-triangle-row','三角旗串','Pennant Row','两杆之间的彩色三角旗')
def _(k): [k.add(cyl(.025,1.9,WD,n=8).at(s*1.4,0,0),f'{s}') for s in(-1,1)]; Y=lambda x:1.85-.28*(1-(x/1.4)**2); k.add(tube([(x,Y(x),0) for x in np.linspace(-1.4,1.4,15)],.007,WH,4,30),False); [k.add(ext([(-.09,0),(.09,0),(0,-.22)][::-1],.010,C6[i%6],.001).at(x,Y(x),0),False) for i,x in enumerate(np.linspace(-1.2,1.2,11))]
def board(k,w,h,c,edge,y=0): k.add(box(w,h,.08,c,.015).at(0,y-h/2,.06)); k.add(join([box(w+.05,.05,.10,edge,.01).at(0,y+s*h/2-.025,.06) for s in(-1,1)]+[box(.05,h,.10,edge,.01).at(s*w/2,y-h/2,.06) for s in(-1,1)]),False)
W=dict(origin='wall')
SH=(('bakery','面包店','Bakery','BAKERY','#f4d8a0',WD,WD,lambda:join([tube([(-.13,.0,.0),(-.05,.06,0),(.05,.06,0),(.13,.0,.0)],[.018,.055,.055,.018],OR,9,16)])),
 ('coffee','咖啡店','Coffee','COFFEE','#4a3228',GO,WH,lambda:join([lathe([(.05,0),(.08,.05),(.085,.12),(0,.12)],WH,14),torus(.03,.009,WH,12,5).rot('x',90).at(.10,.07,0)])),
 ('books','书店','Books','BOOKS',GN,GO,WH,lambda:join([box(.12,.02,.09,RD,.003,False).rot('z',s*14).at(s*.06,.04,0) for s in(-1,1)]+[box(.11,.02,.08,WH,.002,False).rot('z',s*14).at(s*.055,.058,0) for s in(-1,1)])),
 ('tools','工具店','Tools','TOOLS',OR,IR,WH,lambda:join([gear(.09,.03,IR,8).at(0,.06,0)])),
 ('flowers','花店','Flowers','FLOWERS',PK,WH,WH,lambda:join([sph(1,RD,9,6,(.035,.035,.02)).at(.045*math.cos(a),.06+.045*math.sin(a),0) for a in np.arange(6)*TAU/6]+[sph(.025,YL,8,6).at(0,.06,.012)])),
 ('magic','魔法店','Magic','MAGIC',PU,YL,YL,lambda:join([ext(starp(.10,.042),.03,YL,.004).at(0,.06,0)])),
 ('toys','玩具店','Toys','TOYS',BL,RD,YL,lambda:join([box(.08,.08,.08,c,.008).at(x,y,0) for x,y,c in((-.05,0,RD),(.05,0,YL),(0,.085,GN))])),
 ('potion','药水店','Potions','POTIONS',DK,PU,'e#c88aff',lambda:join([sph(.055,'e#8af0a0',10,7).at(0,.04,0),cyl(.02,.06,'g#d8f4e8',n=8).at(0,.08,0)])))
for key,zh,en,t,c,e,tc,ic in SH:
    def f(k,t=t,c=c,e=e,tc=tc,ic=ic): w=.23*len(t)+.45; board(k,w,.42,c,e,.21); k.add(text(t,.22,tc,.18).at(.12,.20,.105),False); k.add(ic().at(-w/2+.20,.135,.12),False); [k.add(join([cyl(.012,.12,IR,n=6,base=False).rot('x',60).at(s*w*.3,.47,.10),lathe([(.05,0),(.02,.05)],IR,10).rot('x',-40).at(s*w*.3,.45,.17),sph(.022,'e#fff0b8',7,5).at(s*w*.3,.45,.175)]),False) for s in(-1,1)]
    sg(f'signboard-{key}',f'{zh}招牌',f'{en} Signboard',f'带射灯的{zh}长招牌',**W)(f)
NE=(('open','营业中','Open',[('OPEN',.18,'e#ff5a7a',0,0)],lambda:sph(.001,DK,4,3)),('heart','爱心','Heart',[],lambda:join([tube([(x,y,.05) for x,y in heartp(.24)]+[(heartp(.24)[0][0],heartp(.24)[0][1],.05)],.016,'e#ff6ab0',6,60),tube([(x,y,.05) for x,y in heartp(.15)]+[(heartp(.15)[0][0],heartp(.15)[0][1],.05)],.012,'e#ffc0dc',6,60)])),
 ('cocktail','鸡尾酒','Cocktail',[('BAR',.16,'e#ffd86a',0,-.24)],lambda:join([tube(p,.012,'e#6ae0ff',6,n) for p,n in(([(-.16,.22,.05),(0,.02,.05),(.16,.22,.05)],3),([(-.16,.22,.05),(.16,.22,.05)],3),([(0,.02,.05),(0,-.10,.05)],3),([(-.08,-.10,.05),(.08,-.10,.05)],3))]+[sph(.028,'e#ff7a5a',8,6).at(.05,.16,.05)])),
 ('ramen','拉面','Ramen',[('RAMEN',.11,'e#ff8a4a',0,-.26)],lambda:join([tube([(-.20,.06,.05),(-.15,-.08,.05),(0,-.14,.05),(.15,-.08,.05),(.20,.06,.05)],.013,'e#ff5a5a',6,24),tube([(-.23,.06,.05),(.23,.06,.05)],.013,'e#ff5a5a',6)]+[tube([(-.08+.08*i,.10,.05),(-.06+.08*i,.17,.05),(-.10+.08*i,.24,.05)],.010,'e#ffe0a0',5,10) for i in range(3)])),
 ('arcade','游戏','Arcade',[('PLAY',.15,'e#8aff9a',0,-.22)],lambda:join([tube([(x,y,.05) for x,y in((-.22,.0),(-.20,.16),(0,.18),(.20,.16),(.22,.0),(.14,-.04),(.07,.04),(-.07,.04),(-.14,-.04),(-.22,.0))],.013,'e#b07aff',6,60),box(.08,.02,.02,'e#6ae0ff',0).at(-.11,.09,.05),box(.02,.08,.02,'e#6ae0ff',0).at(-.11,.06,.05),sph(.018,'e#ff6a8a',7,5).at(.09,.09,.05),sph(.018,'e#ffe06a',7,5).at(.13,.12,.05)])),
 ('arrow','箭头','Arrow',[],lambda:join([tube([(-.28+.14*i,.12,.05),(-.18+.14*i,.0,.05),(-.28+.14*i,-.12,.05)],.016,('e#ff5ac8','e#ffa05a','e#ffe05a','e#5ae0ff')[i],6,3) for i in range(4)])))
for key,zh,en,T,m in NE:
    def f(k,T=T,m=m): k.add(box(.72,.80,.03,DK,.02).at(0,-.42,.015)); k.add(m(),False); [k.add(text(t,s,c,.12).at(x,y,.045),False) for t,s,c,x,y in T]; [k.add(cyl(.015,.05,CH,n=8,base=False).rot('x',90).at(sx*.30,sy*.33,.03),False) for sx in(-1,1) for sy in(-1,1)]
    sg(f'neon-sign-{key}',f'{zh}霓虹灯牌',f'{en} Neon Sign',f'{zh}图案的霓虹灯牌',**(W|dict(themes=('标识','霓虹'))))(f)
@sg('sandwich-board-menu','人字菜单板','Sandwich Board','店门口人字黑板')
def _(k): [k.add(join([box(.56,.92,.03,WL,.008),box(.46,.72,.035,DK,0).at(0,.13,0)]).rot('x',s*-13).at(0,0,s*.21),f'{s}') for s in(1,-1)]; k.add(join([text('TODAY',.095,YL,.17).at(0,.74,.020)]+[box(w,.012,.005,WH,0).at(x,y,.019) for w,x,y in((.30,-.03,.58),(.24,-.06,.49),(.32,-.02,.40))]+[ext(heartp(.05),.005,PK,0).at(.13,.25,.019),tube([(-.12,.22,.02),(-.10,.27,.02),(-.02,.27,.02),(.0,.22,.02),(-.12,.22,.02)],.005,WH,4,14)]).rot('x',-13).at(0,0,.21),False)
@bn('banner-start-finish','起终点拱门','Start Finish Arch','比赛起终点充气拱门')
def _(k): [k.add(cyl(.32,2.7,(RD,WH)[0],n=14,b=.08).at(s*2.1,0,0),f'{s}') for s in(-1,1)]; [k.add(cyl(.325,.30,WH,n=14,b=0).at(s*2.1,.5+.8*i,0),False) for s in(-1,1) for i in range(3)]; k.add(box(4.8,.75,.55,RD,.12).at(0,2.55,0),'t'); k.add(text('FINISH',.50,WH,.18).at(-.0,2.92,.285),False); k.add(text('START',.50,WH,.18).rot('y',180).at(0,2.92,-.285),False); [k.add(box(.24,.12,.56,(DK,WH)[(i+j)%2],0).at(-2.04+.24*i,2.56-.0+.0,0),False) for i in range(0) for j in range(2)]
@bn('banner-happy-birthday','生日横幅','Birthday Banner','彩纸片生日横幅',cat='props',origin='wall')
def _(k): T='HAPPY BIRTHDAY'; X=np.linspace(-1.3,1.3,len(T)); Y=lambda x:-.20*(1-(x/1.3)**2); k.add(tube([(x,Y(x)+.01,.02) for x in np.linspace(-1.45,1.45,15)],.005,WH,4,30),False); [k.add(ext([(-.085,0),(.085,0),(.085,-.20),(0,-.26),(-.085,-.20)][::-1],.008,C6[i%6],.001).at(x,Y(x),.02),False) for i,x in enumerate(X) if T[i]!=' ']; [k.add(text(c,.12,WH,.18).at(x,Y(x)-.10,.027),False) for c,x in zip(T,X) if c!=' ']; k.h['b']=[box(2.7,.45,.03,RD,0).at(0,-.45,.02).v]
@bn('billboard-roadside','路边广告牌','Roadside Billboard','双柱大型广告牌',maxh=12)
def _(k): [k.add(box(.22,3.0,.22,IR,.02).at(s*1.3,0,0),f'{s}') for s in(-1,1)]; k.add(box(4.4,2.1,.18,GY,.02).at(0,2.8,.1),'b'); k.add(box(4.2,1.9,.02,CY,0).at(0,2.9,.20),False); k.add(join([cyl(.62,.02,YL,n=30,b=0,base=False).rot('x',90).at(-1.2,3.95,.215),text('ENJOY',.42,WH,.17).at(.75,4.15,.215),text('THE SUN',.30,DK,.17).at(.75,3.55,.215)]+[box(.10,.32,.012,YL,0,False).at(0,.80,0).rot('z',30*i).at(-1.2,3.95,.212) for i in range(12)]),False); k.add(box(4.4,.05,.5,IR,.01).at(0,2.72,.35),False); [k.add(join([cyl(.02,.6,IR,n=6,base=False).rot('x',90).at(x,2.78,.5),lathe([(.10,0),(.04,.10)],IR,10).rot('x',-40).at(x,2.85,.78),sph(.05,'e#fff4c8',8,6).at(x,2.86,.76)]),False) for x in(-1.4,0,1.4)]
@rd('signpost-fantasy-four','四向路标','Four-way Signpost','指向森林海港城堡矿山的木路标')
def _(k): k.add(tube([(0,0,0),(.03,1.2,0),(0,2.5,0)],[.075,.06,.05],WD,9,12)); [k.add(join([ext([(-.12,-.09),(.62,-.10),(.76,0),(.62,.10),(-.12,.09)],.05,tone(WL,.04*(i-1)),.008),text(t,.11,DK,.17).at(.35,0,.028),text(t,.12,DK,.17).rot('y',180).at(.35,0,-.028)]).rot('z',(4,-3,3,-4)[i]).rot('y',a).at(0,y,.0),False) for i,(t,a,y) in enumerate((('FOREST',0,2.25),('PORT',95,1.98),('CASTLE',190,1.71),('MINE',285,1.44)))]; k.h['s']=[cyl(.6,1.0,WL,n=8).at(0,1.35,0).v]; k.add(join([lathe([(.10,2.5),(0,2.72)],WD,8)]),False)
@rd('road-sign-animal-crossing','动物出没牌','Animal Crossing Sign','黄菱形小鹿警示牌')
def _(k): k.add(cyl(.03,2.1,GY,n=8)); D=lambda r:[(0,-r),(r,0),(0,r),(-r,0)]; k.add(ext(D(.36),.02,DK,.003).at(0,1.95,.04),'s'); k.add(ext(D(.33),.026,YL,0).at(0,1.95,.04),False); k.add(join([ext([(-.12,-.02),(.08,.0),(.10,.06),(-.11,.05)],.03,DK,0),ext([(.06,.03),(.12,.12),(.17,.11),(.15,.08),(.11,.03)],.03,DK,0)]+[box(.016,.12,.03,DK,0,False).rot('z',a).at(x,-.07,0) for x,a in((-.10,-12),(-.06,10),(.05,-8),(.08,16))]+[tube([(.13,.12,0),(.11,.17,0),(.13,.21,0)],.006,DK,4,8),tube([(.14,.12,0),(.17,.17,0),(.16,.21,0)],.006,DK,4,8)]).at(-.02,1.95,.045),False)
@rd('road-sign-cat-crossing','猫咪慢行牌','Cat Crossing Sign','请慢行的圆形猫咪牌')
def _(k): k.add(cyl(.03,2.0,GY,n=8)); k.add(cyl(.30,.02,WH,n=32,b=.003,base=False).rot('x',90).at(0,1.85,.04),'s'); k.add(torus(.28,.022,CY,34,5).rot('x',90).at(0,1.85,.045),False); k.add(join([sph(1,DK,16,8,(.11,.09,.012)),*[ext([(-.035,0),(.035,0),(s*.01,.07)],.02,DK,0).at(s*.065,.055,0) for s in(-1,1)],*[sph(1,YL,8,5,(.018,.024,.010)).at(s*.04,.01,.008) for s in(-1,1)],sph(1,PK,6,4,(.010,.007,.008)).at(0,-.02,.010)]).at(0,1.90,.055),False); k.add(text('SLOW',.075,DK,.17).at(0,1.70,.053),False)
