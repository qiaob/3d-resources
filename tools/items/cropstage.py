"""作物四个状态（发芽、生长、成熟、枯萎）、种子袋、1 米耕地地块和灌溉渠。单株占 0.5 米格，原点在地面，直接摆在地块上"""
from kit import *
from plants import blob,leaf
from garden import flower
WH,RD,OR,YL,GN,GL,GD,WL,WD,SO,SW,ST='#f7f4ec','#d8483e','#ec8a3c','#f2c84a','#6aa84f','#93c464','#4f8a46','#c49058','#7a5a3a','#8a6244','#5e4030','#a8a49a'
BR_='#a88a5a'; BD='#8a6e48'
def ci(id,zh,en,desc,themes=('农场','种植'),**k): return item(id,zh,en,'nature',desc,**(dict(themes=themes,origin='ground',maxh=3)|k))
# ---------- 单个果实：植株和种子袋共用。原点在果蒂，向下垂挂或朝上
def cap(r,c=GN,h=.3): return join([leaf(r*.95,r*.55,c,.5,.1,3).rot('y',i*72).at(0,0,0) for i in range(5)]+[cyl(r*.12,r*h,c,n=6,b=0)])
def fruit(n,r=1.,w=0):
    C=lambda c:(BR_ if w==1 else c); q=0
    if n=='wheat': return join([lathe([(.004,-.012)]+[p for q in range(6) for p in((.0205-.0012*q,.004+.021*q),(.012-.001*q,.018+.021*q))]+[(0,.145)],C('#e9bf4e'),7).sc(1,1,.72)]+[tube([(0,.12,0),(.02*s,.205,.01)],.0014,C('#e9c868'),3) for s in(-1,0,1)]).sc(r)
    if n=='corn': return join([sph(1,C('#f6d050'),12,12,(.036,.105,.036)).at(0,.12,0)]+[leaf(.19,.080,C('#a8cc60'),-.15,.5,5).rot('x',-78).rot('y',a).at(0,.01,0) for a in(20,140,260)]+[tube([(0,.22,0),(.02,.28,.01)],[.012,.002],C('#c98a4a'),5)]).sc(r)
    if n=='carrot': return lathe([(.004,-.17),(.022,-.09),(.034,-.02),(.028,.004),(0,.010)],C(OR),14).sc(r)
    if n=='potato': return blob(.055,C('#cfa86a'),2,(1.25,.9,1),.08,5,2).sc(r)
    if n=='cabbage': return join([blob(.135,C('#bce08e'),2,(1,.92,1),.04,4,3).at(0,.12,0)]+[leaf(.21,.20,C('#a4d47c'),-.55,.32,5,.5).rot('x',-52).rot('y',i*72).at(0,.02,0) for i in range(5)]).sc(r)
    if n=='radish': return join([sph(1,C('#e0466a'),14,10,(.036,.036,.036)).at(0,-.02,0),lathe([(0,-.10),(.006,-.055),(.012,-.045),(0,-.044)],C(WH),8)]).sc(r)
    if n=='onion': return join([lathe([(0,-.046),(.030,-.036),(.042,-.008),(.028,.022),(.008,.044),(0,.046)],C('#d99a50'),18),*[tube([(.030*math.cos(a),-.036,.030*math.sin(a)),(.0425*math.cos(a),-.006,.0425*math.sin(a)),(.012*math.cos(a),.036,.012*math.sin(a))],.0012,C('#b87838'),4,6) for a in np.arange(8)*TAU/8]]).sc(r)
    if n=='tomato': return join([sph(1,C(RD),16,10,(.048,.042,.048)).at(0,-.042,0),cap(.034,C(GN)).at(0,-.004,0)]).sc(r)
    if n=='eggplant': return join([lathe([(0,-.175),(.032,-.155),(.040,-.115),(.028,-.045),(.020,-.012),(0,0)],C('#63408c'),16),cap(.034,C(GN)).at(0,-.010,0)]).sc(r)
    if n=='pepper': return join([tube([(0,-.004,0),(.004,-.05,.004),(.012,-.095,.012),(.026,-.125,.020)],[.016,.015,.010,.0015],C('#e03a30'),10,12),cap(.018,C(GN)).at(0,-.002,0)]).sc(r)
    if n=='strawberry': return join([lathe([(0,-.056),(.020,-.036),(.029,-.012),(.022,.002),(0,.004)],C('#e23c40'),14),cap(.022,C(GN)).at(0,.002,0)]+[sph(.0024,C('#f6d878'),4,2).at(.0265*math.cos(a+l),-.016-.014*l,.0265*math.sin(a+l)).sc(1-.16*l,1,1-.16*l) for l in range(3) for a in np.arange(6)*TAU/6]).sc(r)
    if n in('pumpkin','watermelon'):
        if n=='pumpkin': F=lambda v:v*np.c_[1-.09*np.abs(np.sin(5*np.arctan2(v[:,0],v[:,2]))),np.ones(len(v)),1-.09*np.abs(np.sin(5*np.arctan2(v[:,0],v[:,2])))]; return join([sph(.155,C(OR),30,11,(1.1,.80,1.1)).warp(F).at(0,.12,0),tube([(0,.22,0),(.01,.27,0),(.035,.29,.01)],[.022,.015,.017],C(GD),8,8)]).sc(r)
        m=sph(.15,C('#5aa04c'),24,12,(1.12,.98,.98)).at(0,.147,0); g=join([tube([(.169*math.sin(PI*t)*0+.168*math.cos(PI*t),.147+.148*math.sin(PI*t)*math.cos(a),.148*math.sin(PI*t)*math.sin(a)) for t in np.linspace(.04,.96,9)],[.002,.010,.013,.010,.002],C('#2f6a34'),6,18,flat=.4,normal=(0,math.cos(a),math.sin(a))) for a in np.arange(8)*TAU/8]); return join([m,g]).sc(r)
    if n=='cotton': return join([sph(.030,WH if w!=1 else '#d8ccb4',8,5).at(x*.026,.0,z*.026) for x,z in((1,0),(-1,0),(0,1),(0,-1))]+[sph(.031,WH if w!=1 else '#d8ccb4',9,7).at(0,.022,0)]+[leaf(.055,.028,'#8a6a45',-.2,.1,3).rot('x',-20).rot('y',a*90+45).at(0,-.022,0) for a in range(4)]).sc(r)
    if n=='sunflower': return join([cyl(.075,.022,C('#7a4e2c'),n=24,b=.006,base=False),*[leaf(.085,.036,C(YL),.12,.12,4,.35).rot('y',i*360/16).at(.064*math.sin(i*TAU/16),.0,.064*math.cos(i*TAU/16)) for i in range(16)],torus(.045,.006,C('#5c3820'),20,5).at(0,.012,0)]).sc(r)
    if n=='soybean': return join([sph(1,C('#a8c850'),10,7,(.016,.040,.012)).at(0,-.040,0)]+[sph(.0125,C('#bcd868'),8,6).at(0,-.018-.022*i,.004) for i in range(3)]).sc(r)
def lv(L,W,c,a,y=0,x=0,z=0,p=-40,b=.35,f=.2,n=5,base=.4): return leaf(L,W,c,b,f,n,base).rot('x',p).rot('y',a).at(x,y,z)
CROPS=dict(wheat=('小麦','Wheat'),corn=('玉米','Corn'),carrot=('胡萝卜','Carrot'),potato=('土豆','Potato'),cabbage=('卷心菜','Cabbage'),radish=('樱桃萝卜','Radish'),onion=('洋葱','Onion'),tomato=('番茄','Tomato'),eggplant=('茄子','Eggplant'),pepper=('辣椒','Chili'),strawberry=('草莓','Strawberry'),pumpkin=('南瓜','Pumpkin'),watermelon=('西瓜','Watermelon'),cotton=('棉花','Cotton'),sunflower=('向日葵','Sunflower'),soybean=('大豆','Soybean'))
GRASSY=('wheat','corn','onion')
def sprout(k,n):
    g=np.random.default_rng(len(n)*7+ord(n[1])); c=GL
    pts=[(0,0)] if n not in('wheat','carrot','radish','onion','soybean') else [(-.11,-.10),(.10,-.11),(-.10,.11),(.11,.10),(0,0)]
    for i,(x,z) in enumerate(pts):
        s=1. if len(pts)>1 else 1.6; r=g.uniform(0,360)
        if n in GRASSY: k.add(join([lv(.085*s*u,.016*s,(GL,'#a8d070')[j%2],r+j*125,0,0,0,-72,.45,.2,4,.5) for j,u in enumerate((1,.8,.6))]).at(x,0,z),'s')
        else: k.add(join([tube([(0,0,0),(.004,.028*s,0)],.0035*s,'#b4d884',6),*[lv(.045*s,.032*s,c,r+q,.026*s,0,0,-22,.2,.15,4,.6) for q in(0,180)],*[lv(.034*s,.018*s,'#a8d478',r+90+q,.028*s,0,0,-50,.1,.2,3,.5) for q in(0,180)]]).at(x,0,z),'s')
    k.add(blob(.05*(1.6 if len(pts)==1 else 1),SO,3,(1,.22,1),.1,4,1).at(*((pts[-1][0],0,pts[-1][1]))),False)
def grown(k,n,st_,w):
    """st_ 0..1 的长势；w 枯萎"""
    if w:
        k0=k.add
        def add(m,h=None): return k0(m.warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],.004+.010*(v[:,1]<.004)*np.abs(np.sin(v[:,0]*90))),v[:,2]]) if n!='potato' or h!='d' else m,h)
        k=type('K',(),dict(add=staticmethod(add),h=k.h))
    ripe=st_==1 and not w; s=.55+.45*st_; g=np.random.default_rng(ord(n[0])*3+len(n)); C=lambda c:((BR_,BD,'#b89a66')[int(g.integers(3))] if w else c); dr=lambda b:b+(.55 if w else 0); dp=lambda p:p*(.35 if w else 1); F=lambda m,x,y,z,h='f':k.add(m.at(x,y,z),h)
    if n=='wheat':
        for x,z in [(a+g.uniform(-.03,.03),b+g.uniform(-.03,.03)) for a in(-.15,-.05,.05,.15) for b in(-.14,0,.14)]:
            h=(.62+g.uniform(-.06,.06))*s; t=g.uniform(-.04,.04)+(g.choice((-1,1))*.16 if w else 0); c=C('#d8b050' if ripe else '#8cc058'); k.add(tube([(x,0,z),(x+t*.4,h*.6,z),(x+t,h*(1 if not w else .82),z+t*.5)],.0055,c,5,8),False)
            if st_==1: k.add(fruit('wheat',1,w).rot('z',-55*np.sign(t) if w else 0).at(x+t,h*(1 if not w else .82),z+t*.5),False)
            for j in range(2): k.add(lv(.17*s,.018,c,g.uniform(0,360),h*(.25+.25*j),x+t*.25,z,-45,dr(.5),.2,4,.3),False)
        k.h['w']=[np.array([(x,y,z) for x in(-.18,.18) for y in(0,.7*s) for z in(-.18,.18)])]
    elif n=='corn':
        h=1.45*s; k.add(tube([(0,0,0),(.015,h*.5,0),(.10 if w else 0,h*(1 if not w else .9),0)],[.026*s,.021*s,.010],C('#8fb84e'),8,14),'s'); [k.add(lv(.50*s,.072*s,C((GN,'#7fb050')[i%2]),i*137,(.14+i*.145)*s,0,0,dp(-52),dr(.75),.25,8,.3),False) for i in range(8)]
        if st_==1: [k.add(fruit('corn',1.05,w).rot('x',24 if not w else 120).rot('y',a).at(.02*math.sin(math.radians(a)),y,.02*math.cos(math.radians(a))),f'c{a}') for a,y in((40,.60),(215,.80))]; [k.add(tube([(.10*w,h*.97,0),(.10*w+.10*math.sin(a),h*.97+.19*(1 if not w else -.4),.10*math.cos(a))],[.007,.004],C('#e0c070'),5),False) for a in np.arange(6)*TAU/6]
    elif n in('carrot','radish','onion'):
        if st_<1: k.h['v']=[np.array([(x,y,z) for x in(-.16,.16) for y in(0,.14) for z in(-.16,.16)])]
        for i,(x,z) in enumerate(((-.12,-.11),(.12,-.12),(-.11,.12),(.12,.11),(0,0))):
            if st_==1: k.add(fruit(n,1.05,w).at(x,.030 if n!='onion' else .022,z),f'r{i}')
            if n=='carrot': [k.add(lv(.20*s,.050*s,C((GN,GL)[q%2]),q*60+i*23,.03,x,z,dp(-64),dr(.35),.25,5,.2),False) for q in range(6)]
            elif n=='radish': [k.add(lv(.17*s,.060*s,C((GN,'#7ab85a')[q%2]),q*72+i*23,.02,x,z,dp(-56),dr(.35),.2,5,.35),False) for q in range(5)]
            else: [k.add(tube([(x,.05,z),(x+.02*math.sin(q*2.1),.15*s+.03,z+.02*math.cos(q*2.1)),(x+(.07+.08*w)*math.sin(q*2.1),(.29 if not w else .10)*s,z+(.07+.08*w)*math.cos(q*2.1))],[.007,.0065,.001],C(('#6fae58','#86c06a')[q%2]),6,8),False) for q in range(5)]
    elif n=='potato':
        k.add(blob(.23,SO,4,(1.0,.34,1.0),.07,3,2),'d'); [k.add(lv(.19*s,.095*s,C((GN,GL,GD)[i%3]),i*51,.05+.025*(i%4)*s,0,0,dp(-36-12*(i%3)),dr(.35),.2,5,.45),False) for i in range(12)]
        if st_==1: [k.add(fruit('potato',r,w).rot('y',a).at(x,y,z),f'p{i}') for i,(x,y,z,a,r) in enumerate(((.17,.03,.13,30,1),(.02,.02,.21,80,.85),(-.18,.03,.10,10,.95)))]
        if ripe: [k.add(flower(.026,WH,n=5).at(x,.255,z),False) for x,z in((.04,.02),(-.06,.04),(.0,-.06))]
    elif n=='cabbage':
        [k.add(lv(.29*s-.03*r,(.22-.03*r)*s,C(('#74b058','#94c86c')[r]),i*60+30*r,.015+.02*r,0,0,dp(-20-24*r),dr(-.35),.28,6,.5),False) for r in range(2) for i in range(6)]
        if st_==1: k.add(fruit('cabbage',1.05 if not w else .85,w),'h')
        else: k.add(join([lv(.13,.10,'#b4dc88',i*90,.03,0,0,-66,-.3,.3,4,.5) for i in range(4)]),'h')
    elif n in('tomato','eggplant','pepper','cotton','soybean'):
        H=dict(tomato=.92,eggplant=.60,pepper=.55,cotton=.66,soybean=.46)[n]*s; stc=C('#7aa050' if n!='cotton' else '#8a6a45')
        if n=='tomato': k.add(cyl(.015,1.02*s,WL,n=7).at(.02,0,-.03),'s')
        lean=.10 if w and n!='tomato' else 0; k.add(tube([(0,0,0),(.02+lean*.3,H*.4,.01),(-.01+lean,H*.8,0),(lean,H*(1 if not lean else .92),0)],[.013*s,.011*s,.009*s,.005],stc,7,14),'s'); N=dict(tomato=11,eggplant=9,pepper=12,cotton=9,soybean=12)[n]
        for i in range(N):
            y=H*(.22+.72*i/N); a=i*137.5; L=dict(tomato=.19,eggplant=.22,pepper=.15,cotton=.15,soybean=.14)[n]*s; W=dict(tomato=.11,eggplant=.14,pepper=.075,cotton=.13,soybean=.095)[n]*s; k.add(lv(L,W,C((GN,GL,GD)[i%3]),a,y,lean*i/N,0,dp(-26),dr(.4),.2,5,.45),False)
        if st_==1:
            m=dict(tomato=7,eggplant=4,pepper=9,cotton=6,soybean=9)[n]
            for i in range(m):
                a=i*2.4+.5; y=H*(.30+.55*i/m); R=dict(tomato=.115,eggplant=.105,pepper=.09,cotton=.13,soybean=.055)[n]; x,z=R*math.sin(a),R*math.cos(a); k.add(tube([(lean*.5,y+.01,0),(x*.6,y+.045,z*.6),(x,y+.012,z)],.0032,stc,5,8),False); fr=fruit(n,dict(tomato=1,eggplant=.95,pepper=.95,cotton=1,soybean=1)[n]*(1 if not w else .8),w)
                if n=='tomato' and i%4==3 and not w: fr=fr._(fr.v); fr.c=[OR if c.startswith('#') and int(c[1:3],16)>0xb0 and int(c[3:5],16)<0x90 else c for c in fr.c]
                k.add(fr.rot('y',math.degrees(a)).at(x,y+(.02 if n=='cotton' else .012),z),f'f{i}' if n in('tomato','eggplant') else False)
    elif n=='strawberry':
        [k.add(join([leaf(.095*s,.072*s,C((GN,GD)[i%2]),dr(.2),.2,4,.55).rot('y',q) for q in(-50,0,50)]).at(0,0,.09*s).rot('x',dp(-34)).rot('y',i*45).at(0,.03,0),False) for i in range(8)]
        if st_==1: [(k.add(tube([(0,.05,0),(.09*math.sin(a),.13,.09*math.cos(a)),(.175*math.sin(a),.075,.175*math.cos(a))],.004,C('#9cc05a'),5,10),False),k.add(fruit('strawberry',1.1 if not w else .8,w).at(.178*math.sin(a),.070,.178*math.cos(a)),False)) for a in(.4,1.5,2.7,3.9,5.2)]
        if ripe: [k.add(flower(.022,WH,n=5).rot('x',25).at(.09*math.sin(a),.155,.09*math.cos(a)),False) for a in(1.0,3.4)]
        k.h['b']=[np.array([(x,y,z) for x in(-.17,.17) for y in(0,.14*s) for z in(-.17,.17)])]
    elif n in('pumpkin','watermelon'):
        vn=C('#7aa850'); k.add(tube([(-.22,.015,-.12),(-.08,.045,-.17),(.08,.03,-.12),(.21,.02,-.02),(.18,.02,.15),(.05,.03,.21)],.0095*s+.001,vn,7,36),False); [k.add(lv(.15*s,.15*s,C((GN,GD,GL)[i%3]),a,.04,x*(.7+.3*st_),z*(.7+.3*st_),dp(-34),dr(.3),.2,5,.55),False) for i,(x,z,a) in enumerate(((-.20,-.12,230),(-.08,-.17,170),(.08,-.13,140),(.20,-.03,90),(.19,.13,50),(.06,.20,10),(-.15,.05,270),(-.02,-.05,20)))]
        if st_==1: k.add(fruit(n,1.0 if not w else .8,w).at(-.035,0,.045),'f')
        else: k.add(flower(.045,YL,n=5).rot('x',25).at(.0,.09,.05),False)
        if st_<1: k.h['b']=[np.array([(x,y,z) for x in(-.18,.18) for y in(0,.12) for z in(-.18,.18)])]
    elif n=='sunflower':
        h=1.30*s; k.add(tube([(0,0,0),(.012,h*.5,0),(0,h*.92,.0),(0,h,.05)] if not w else [(0,0,0),(.02,h*.5,0),(.01,h*.82,.05),(0,h*.72,.16)],[.019*s,.017*s,.013*s,.011],C('#7aa850'),8,18),'s'); [k.add(lv(.24*s,.17*s,C((GN,GD)[i%2]),i*137,h*(.18+.10*i),0,0,dp(-18),dr(.45),.18,5,.55),False) for i in range(6)]
        if st_==1: k.add(fruit('sunflower',1.35,w).rot('x',78 if not w else 160).at(0,h*(1.0 if not w else .72),.075 if not w else .18),'h')
        else: k.add(sph(1,'#8cc058',10,8,(.036,.040,.036)).at(0,h,.05),'h')
SN=(('1-sprout','发芽','Sprout','刚冒头的{}小苗'),('2-young','生长期','Young','还没结果的{}植株'),('3-ripe','成熟','Ripe','可以收获的{}'),('4-withered','枯萎','Withered','缺水枯死的{}'))
for n,(zh,en) in CROPS.items():
    for i,(sid,sz,se,sd) in enumerate(SN):
        ci(f'grow-{n}-{sid}',f'{zh}（{sz}）',f'{en} {se}',sd.format(zh))(lambda k,n=n,i=i:sprout(k,n) if i==0 else grown(k,n,0 if i==1 else 1,i==3))
# ---------- 种子袋
BAGC=dict(wheat='#e8c878',corn='#f0d070',carrot='#f0b080',potato='#d8c09a',cabbage='#b8d8a0',radish='#f0b0c0',onion='#e8c8a0',tomato='#f0a8a0',eggplant='#c8b0d8',pepper='#f0b0a0',strawberry='#f4b8c0',pumpkin='#f4c088',watermelon='#a8d8a8',cotton='#c8dcec',sunflower='#f8dc88',soybean='#d0dc9c')
def bag(k,n):
    c=BAGC[n]; k.add(box(.125,.165,.030,c,.006)); k.add(box(.127,.022,.032,tone(c,-.22),.004).at(0,.150,0),False); k.add(box(.129,.010,.012,tone(c,-.32),.002).at(0,.170,0),False); k.add(ext([(.047*math.cos(a),.047*math.sin(a)) for a in np.arange(24)*TAU/24],.004,WH,.001).at(0,.080,.0155),False)
    m=fruit(n,1.); 
    if n=='sunflower': m=m.rot('x',80)
    v=m.v; lo,hi=v.min(0),v.max(0); s=.066/max((hi-lo)[:2]); m=m.at(*(-(lo+hi)/2)).sc(s,s,s*.45).rot('z',-18 if n in('carrot','eggplant','pepper','wheat','corn') else 0); k.add(m.at(0,.080,.0185+(hi-lo)[2]*s*.225),False)
for n,(zh,en) in CROPS.items(): item(f'seed-bag-{n}',f'{zh}种子袋',f'{en} Seed Bag','props',f'印着{zh}图案的种子袋',themes=('农场','种植'),maxh=1)(lambda k,n=n:bag(k,n))
# ---------- 1 米地块：上表面在 y=0
def tl(id,zh,en,desc): return item(id,zh,en,'buildings',desc,themes=('农场','地形'),origin='ground',maxh=2)
def slab(k,c,d=.16): k.add(box(1,d,1,c,.012).at(0,-d,0),'g')
def ridges(k,c,hi=.045): [k.add(ext([(-.105,0),(-.06,hi),(.06,hi),(.105,0)],.985,c,.006).at(-.375+.25*i,-.004,0),False) for i in range(4)]
def clods(k,c,n,y,seed=1): g=np.random.default_rng(seed); [k.add(rock(g.uniform(.012,.024),c,i,(1,.7,1),12).at(g.uniform(-.44,.44),y,g.uniform(-.44,.44)),False) for i in range(n)]
@tl('soil-grass-1m','草地地块（1 米）','Grass Tile 1m','没开垦的草地，1 米见方')
def _(k): slab(k,SO); k.add(box(1,.05,1,'#86bc5c',.012).at(0,-.05,0),False); g=np.random.default_rng(2); [k.add(join([lv(.07,.012,('#74ac4e','#9ccc6c')[j%2],j*120+i*40,0,0,0,-68,.4,.2,3,.5) for j in range(3)]).at(g.uniform(-.44,.44),0,g.uniform(-.44,.44)),False) for i in range(13)]
@tl('soil-dirt-1m','裸土地块（1 米）','Dirt Tile 1m','铲掉草皮的裸土，1 米见方')
def _(k): slab(k,'#9a7050'); clods(k,'#86603f',9,-.004)
@tl('soil-tilled-1m','耕好的地（1 米）','Tilled Soil 1m','犁出四道垄的干土，1 米见方')
def _(k): slab(k,'#7d5638'); ridges(k,'#966a48'); clods(k,'#a87a54',8,.02)
@tl('soil-watered-1m','浇过水的地（1 米）','Watered Soil 1m','浇过水的深色耕地，1 米见方')
def _(k): slab(k,'#4a3022'); ridges(k,'#5e4030'); [k.add(box(.05,.004,.94,'g#7ab8d8',0).at(-.25+.25*i,.004,0),False) for i in range(3)]; clods(k,'#6e4c38',6,.02,3)
@tl('soil-fertilized-1m','施过肥的地（1 米）','Fertilized Soil 1m','撒了肥料颗粒的耕地，1 米见方')
def _(k): slab(k,'#6a4a30'); ridges(k,'#80583a'); g=np.random.default_rng(5); [k.add(sph(.010,('#f0e8d0','#d8e8a0','#c8b890')[i%3],6,4,(1,.8,1)).at(-.375+.25*(i%4)+g.uniform(-.05,.05),.046,g.uniform(-.45,.45)),False) for i in range(44)]
@tl('soil-planted-1m','播了种的地（1 米）','Seeded Soil 1m','四个播种坑，一格能种四株')
def _(k):
    slab(k,'#7d5638'); ridges(k,'#966a48',.03)
    for x in(-.25,.25):
        for z in(-.25,.25): k.add(torus(.062,.018,'#a87a54',14,6,flat=.6).at(x,.032,z),False); k.add(cyl(.05,.006,'#5e4030',n=14,b=0).at(x,.028,z),False); [k.add(sph(1,'#e8d09a',7,5,(.012,.008,.017)).rot('y',a*110).at(x+.018*math.sin(a*2.1),.038,z+.018*math.cos(a*2.1)),False) for a in range(3)]
@tl('soil-weeds-1m','长杂草的地（1 米）','Weedy Soil 1m','长满杂草、要重新翻的耕地')
def _(k):
    slab(k,'#8a6244'); ridges(k,'#9a7050',.03); g=np.random.default_rng(7)
    for i in range(12): x,z=g.uniform(-.42,.42,2); h=g.uniform(.10,.22); k.add(join([lv(h,.020,('#6a9a4a','#8ab45c','#5a8a44')[j%3],j*62+i*17,0,0,0,-70+8*(j%3),.5,.2,4,.5) for j in range(6)]).at(x,.01,z),False)
    [k.add(flower(.022,YL,n=6).at(x,.17,z),False) for x,z in((.2,.1),(-.25,-.2))]; [k.add(tube([(x,.0,z),(x,.17,z)],.003,'#7aa850',5),False) for x,z in((.2,.1),(-.25,-.2))]
def chan(k,arms):
    """石砌水渠：arms 是通水的方向。水面在 y=-0.03"""
    k.add(box(1,.10,1,SO,.008).at(0,-.20,0),'g'); d=dict(n=(0,-1),s=(0,1),e=(1,0),w=(-1,0)); W=.17
    for sx in(-1,1):
        for sz in(-1,1): k.add(box(.5-W,.11,.5-W,'#8fbf62',.008).at(sx*(.25+W/2),-.105,sz*(.25+W/2)),f'c{sx}{sz}')
    for a,(x,z) in d.items():
        if a not in arms: k.add(box(2*W+.002 if z else .5-W,.11,.5-W if z else 2*W+.002,'#8fbf62',.008).at(x*(.25+W/2),-.105,z*(.25+W/2)),a)
    k.add(box(2*W,.02,2*W,'g#5ab0d8',0).at(0,-.05,0),False); [k.add(box(2*W if z else .5-W,.02,.5-W if z else 2*W,'g#5ab0d8',0).at(x*(.25+W/2),-.05,z*(.25+W/2)),False) for a,(x,z) in d.items() if a in arms]
    def curb(x0,z0,x1,z1):
        L=math.hypot(x1-x0,z1-z0); m=max(1,round(L/.115)); [k.add(box(.105 if x1!=x0 else .06,.055,.06 if x1!=x0 else .105,(ST,tone(ST,-.10),tone(ST,.12))[(i*2+int(x0*7))%3],.012).at(x0+(x1-x0)*(i+.5)/m,-.03,z0+(z1-z0)*(i+.5)/m),False) for i in range(m)]
    w=W+.03
    for a,(x,z) in d.items():
        if a in arms:
            for s in(-1,1): curb(*((s*w,z*w,s*w,z*.5) if z else (x*w,s*w,x*.5,s*w)))
        else: curb(*((-w-.03,z*w,w+.03,z*w) if z else (x*w,-w-.03,x*w,w+.03)))
for sid,zh,ar in(('straight','直段','ns'),('corner','转角','se'),('tee','三通','nse'),('cross','四通','nsew'),('end','尽头','s')):
    tl(f'canal-{sid}-1m',f'灌溉渠{zh}（1 米）',f'Irrigation Canal {sid.title()} 1m',f'石砌灌溉水渠{zh}，1 米一格能连起来')(lambda k,ar=ar:chan(k,ar))
