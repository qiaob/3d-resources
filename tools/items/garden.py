"""第二批花坛、园艺小品和树木"""
from kit import *
from plants import blob,leaf,trunk,crown,branch,surf,petals,grassb,bedf,rpts,GR,GD2,GL,SO,BK
from pickups import heartp,starp
WH,RD,YL,GN,PU,PK,OR,BL,IR,DK='#f8f5ee','#d8402f','#f5c23a','#4c9458','#8a5ab0','#f49ab8','#ee8238','#4f7fc8','#4a515e','#262b34'
STN,BRK,TCO='#b0aca2','#b5614a','#c8704a'
def dm(tag,cat='nature'): return lambda *a,**k:item(*a[:3],k.pop('cat',cat),a[3],**(dict(themes=('自然',tag),q=.0011,maxh=14)|k))
fb,hg,od,tr,ft,sp=dm('花坛'),dm('庭院'),dm('庭院','facilities'),dm('树木'),dm('果树'),dm('童话')
FC=(RD,YL,WH,PK,PU)
def rim(k,P,h,t,c,cap=None):
    """沿闭合多边形砌一圈花坛边，里面填土"""
    P=np.array(P); Q=lambda s:[tuple(p) for p in P*s]; out=ext(Q(1),h,c,.008).rot('x',-90).at(0,h/2,0); k.add(out,'rim'); s=1-t/np.abs(P).max(); k.add(ext(Q(s),.02,SO,0).rot('x',-90).at(0,h+.002,0),False); cap and k.add(ext(Q(1.03),.03,cap,.008).rot('x',-90).at(0,h-.02,0),False)
    return s
def inside(P,p):
    n,c=len(P),False
    for i in range(n): (x1,y1),(x2,y2)=P[i],P[i-1]; c^=((y1>p[1])!=(y2>p[1])) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1
    return c
def flower(r,c,cc='#f2c14e',n=5):
    a=np.arange(n*4)*TAU/(n*4); q=r*np.tile((.45,.88,1.,.88),n); m=ext([(x*math.cos(t),x*math.sin(t)) for x,t in zip(q,a)],r*.10,c,0).rot('x',-90); m.v[:,1]+=.35*r*(np.hypot(m.v[:,0],m.v[:,2])/r)**2; return join([m,sph(r*.32,cc,7,4,(1,.6,1)).at(0,r*.10,0)])
def fill(k,P,y,s,step,seed=1,cols=FC,ring=None):
    """在多边形里种花；ring 给定时外圈一种颜色"""
    P=np.array(P); g=np.random.default_rng(seed); L=[(x+g.uniform(-.2,.2)*step,z+g.uniform(-.2,.2)*step) for x in np.arange(P[:,0].min(),P[:,0].max(),step) for z in np.arange(P[:,1].min(),P[:,1].max(),step)]; L=[p for p in L if inside(P*(s-.05),p)]
    for i,(x,z) in enumerate(L): c=ring if ring and not inside(P*.62,(x,z)) else cols[i%len(cols)]; h=g.uniform(.08,.14); k.add(join([blob(step*.42,(GR,GD2)[i%2],i%5,(1,.7,1),.12,14,1).at(0,.02,0),flower(step*.36,c,YL if c!=YL else '#8a5a2a',5).rot('x',g.uniform(-14,22)).at(0,h,0)]).at(x,y,-z),False)
circ=lambda r,n=28:[(r*math.cos(a),r*math.sin(a)) for a in np.arange(n)*TAU/n]
# 花坛
@fb('flower-bed-heart','心形花坛','Heart Flower Bed','心形花坛，外圈白花里面红花')
def _(k): P=[(x*1.0,y*1.0) for x,y in heartp(.95)]; s=rim(k,P,.26,.10,STN,'#c8c4ba'); fill(k,P,.26,s,.165,2,(RD,'#e8586a'),WH)
@fb('flower-bed-star','星形花坛','Star Flower Bed','五角星花坛')
def _(k): P=starp(1.2,.62); s=rim(k,P,.26,.14,'#c8a888','#dcc4a8'); fill(k,P,.26,s,.165,3,(YL,OR),PU)
@fb('flower-bed-crescent','月牙花坛','Crescent Flower Bed','月牙形花坛')
def _(k):
    A=np.linspace(-1.25,1.25,16); P=[(1.3*math.sin(a),1.3*math.cos(a)-1.0) for a in A]+[(.78*math.sin(a)*1.04,.78*math.cos(a)-.86) for a in A[::-1]]; P=P[::-1]; k.add(ext(P,.28,STN,.01).rot('x',-90).at(0,.14,0),'r'); q=[(1.22*math.sin(a),1.22*math.cos(a)-1.0) for a in A*.94]+[(.86*math.sin(a),.86*math.cos(a)-.86) for a in A[::-1]*.94]; k.add(ext(q[::-1],.02,SO,0).rot('x',-90).at(0,.281,0),False); g=np.random.default_rng(3)
    for i,a in enumerate(np.linspace(-1.05,1.05,13)): 
        for j,r in enumerate((.98,1.12)): x,z=r*math.sin(a),r*math.cos(a)-.93; k.add(join([blob(.075,(GR,GD2)[i%2],i%5,(1,.7,1),.12,14,1).at(0,.02,0),flower(.06,(PK,WH,PU)[(i+j)%3],YL,5).rot('x',10).at(0,.11,0)]).at(x,.28,-z),False)
@fb('flower-bed-tiered','三层花坛','Tiered Flower Bed','蛋糕一样的三层花坛')
def _(k):
    for i,(r,c) in enumerate(((1.1,PK),(.74,YL),(.40,PU))): k.add(cyl(r,.24,STN,n=30,b=.012).at(0,.24*i,0),f'{i}'); k.add(cyl(r-.06,.012,SO,n=30,b=0).at(0,.24*i+.236,0),False); n=int(TAU*(r-.16)/.165); [k.add(join([blob(.07,(GR,GD2)[j%2],j%5,(1,.7,1),.12,14,1).at(0,.02,0),flower(.06,c if j%3 else WH,YL if c!=YL else '#8a5a2a',5).rot('x',18).at(0,.10,0)]).at(0,.24*i+.245,r-.16).rot('y',360*j/n),False) for j in range(n)]
    k.add(blob(.18,GR,3,(1,1.1,1),.10,6,2).at(0,.86,0),False); [k.add(flower(.06,RD,YL,5).rot('x',t).rot('y',a).at(.15*math.sin(math.radians(a)),.86+.13*math.cos(math.radians(t)),.15*math.cos(math.radians(a))),False) for a,t in((0,50),(72,45),(144,50),(216,45),(288,50),(30,5))]
@fb('flower-bed-brick-ring','红砖花坛','Brick Ring Flower Bed','立砖围成的圆花坛')
def _(k): n=26; [k.add(box(.17,.30,.10,tone(BRK,(-.08,.06,0)[i%3]),.012).at(0,0,.86).rot('y',i*360/n),False) for i in range(n)]; k.h['r']=[cyl(.91,.29,BRK,n=16).v]; k.add(cyl(.84,.22,SO,n=26,b=0),False); P=circ(.92); fill(k,P,.22,.85,.17,5)
@fb('flower-bed-corner','转角花坛','Corner Flower Bed','L 形转角花坛')
def _(k): P=[(-.9,-.9),(.9,-.9),(.9,-.3),(-.3,-.3),(-.3,.9),(-.9,.9)]; k.add(box(1.8,.30,.60,STN,.015).at(0,0,.60),'a'); k.add(box(.60,.30,1.2,STN,.015).at(-.60,0,-.30),'b'); k.add(box(1.66,.012,.46,SO,0).at(0,.295,.60),False); k.add(box(.46,.012,1.26,SO,0).at(-.60,.2952,-.20),False); L=[(-.72+.18*i,.60+s*.12) for i in range(9) for s in(-1,1)]+[(-.60+s*.12,.28-.18*i) for i in range(6) for s in(-1,1)]; bedf(k,L,.30,4); k.add(blob(.24,GR,2,(1,1.2,1),.09,5,2).at(-.60,.50,.60),'c')
@fb('flower-bed-bench','花坛坐凳','Planter Bench','两头花坛中间木凳')
def _(k):
    for s in(-1,1): k.add(box(.55,.50,.55,'#c4beb2',.02).at(s*.95,0,0),f'{s}'); k.add(box(.45,.012,.45,SO,0).at(s*.95,.494,0),False); k.add(blob(.20,GR,3+s,(1,1.0,1),.10,6,2).at(s*.95,.62,0),f'g{s}'); [k.add(flower(.05,(PK,WH,RD,YL)[i],YL if i!=3 else '#8a5a2a',5).rot('x',50).rot('y',a).at(s*.95+.18*math.sin(math.radians(a)),.68,.18*math.cos(math.radians(a))),False) for i,a in enumerate((20,110,200,290))]
    [k.add(box(1.40,.04,.10,WL,.008).at(0,.40,-.18+.12*i),False) for i in range(4)]; k.h['s']=[box(1.40,.04,.46,WL,0).at(0,.40,0).v]
@fb('planter-barrel','酒桶花盆','Barrel Planter','半只酒桶里种花')
def _(k): k.add(lathe([(.30,0),(.36,.12),(.38,.32),(.34,.32),(0,.30)],'#9a6a3e',22)); [k.add(torus(r,.012,IR,26,5).at(0,y,0),False) for r,y in((.335,.06),(.383,.25))]; k.add(cyl(.33,.012,SO,n=20,b=0).at(0,.295,0),False); bedf(k,rpts(16,.27,3),.30,7)
@fb('planter-wheelbarrow','推车花坛','Wheelbarrow Planter','开满花的小推车')
def _(k): c='#6aa0a8'; k.add(ext([(-.42,.62),(-.28,.30),(.26,.30),(.46,.62)],.50,c,.012)); k.add(box(.76,.012,.42,SO,0).at(.01,.60,0),False); k.add(join([cyl(.16,.05,DK,n=20,b=.01,base=False).rot('x',90),cyl(.09,.056,WL,n=12,base=False).rot('x',90)]).at(.62,.16,0),'w'); [k.add(tube([(.62,.17,s*.06),(.25,.30,s*.18),(-.45,.42,s*.24),(-.90,.50,s*.25)],.020,WL,8,14),False) for s in(-1,1)]; [k.add(tube([(-.30,.36,s*.20),(-.36,0,s*.22)],.018,WL,7),f'{s}') for s in(-1,1)]; bedf(k,[(-.32+.11*i,z) for i in range(7) for z in(-.13,.02,.15)],.605,3)
@fb('planter-tire','轮胎花坛','Tire Planter','彩色旧轮胎花坛')
def _(k): [k.add(torus(.34,.12,c,26,10).sc(1,.9,1).at(x,.11,z),f'{x}') for x,z,c in((-.48,0,RD),(.48,.05,BL),(0,.62,YL))]; [k.add(cyl(.25,.14,SO,n=18,b=0).at(x,0,z),False) for x,z in((-.48,0),(.48,.05),(0,.62))]; [bedf(k,[(x+a,z+b) for a,b in rpts(8,.19,i+1)],.14,i+2) for i,(x,z) in enumerate(((-.48,0),(.48,.05),(0,.62)))]
@fb('planter-rowboat','小船花坛','Boat Planter','旧木船改的花坛')
def _(k): c='#5a8ab0'; P=[(-.95,-.22),(-.95,.22),(-.3,.36),(.4,.32),(1.0,0),(.4,-.32),(-.3,-.36)]; k.add(ext(P[::-1],.34,c,.03).rot('x',-90).at(0,.17,0)); k.add(ext([(x*1.03,y*1.05) for x,y in P[::-1]],.04,WH,.01).rot('x',-90).at(0,.33,0),False); k.add(ext([(x*.92,y*.82) for x,y in P[::-1]],.01,SO,0).rot('x',-90).at(0,.352,0),False); k.add(box(.14,.04,.68,WL,.008).at(-.35,.36,0),False); L=[(x,z) for x in np.arange(-.78,.75,.15) for z in(-.16,0,.16) if abs(x+.35)>.11 and abs(z)<.30-.28*max(0,x)]; bedf(k,L,.355,8)
@fb('planter-urn','石瓮花盆','Stone Urn Planter','欧式石瓮花盆')
def _(k): k.add(box(.44,.10,.44,STN,.015)); k.add(lathe([(.17,.10),(.09,.18),(.10,.24),(.26,.40),(.30,.58),(.34,.62),(.34,.66),(.28,.66),(0,.64)],STN,24)); k.add(cyl(.27,.01,SO,n=20,b=0).at(0,.652,0),False); [k.add(tube([(.22*math.sin(a),.66,.22*math.cos(a)),(.37*math.sin(a),.66,.37*math.cos(a)),(.40*math.sin(a),.42,.40*math.cos(a))],[.016,.014,.004],GR,6,10),False) for a in np.arange(6)*TAU/6]; [k.add(blob(.035,GL,i,(1,1,1),.15,20,1).at((.37+.02*(j%2))*math.sin(a),.64-.075*j,(.37+.02*(j%2))*math.cos(a)),False) for i,a in enumerate(np.arange(6)*TAU/6) for j in range(3)]; bedf(k,rpts(13,.22,2),.66,5)
@fb('planter-hanging-lamp','灯柱吊花','Lamp Post Flower Baskets','挂两只花篮的灯柱',cat='facilities')
def _(k):
    k.add(cyl(.12,.12,IR,n=14,b=.02)); k.add(cyl(.035,2.7,IR,n=10).at(0,.1,0)); k.add(tube([(-.42,2.02,0),(-.2,2.12,0),(0,2.10,0),(.2,2.12,0),(.42,2.02,0)],.016,IR,7,16),False); k.add(join([cyl(.05,.05,IR,n=10),lathe([(.07,.05),(.12,.32),(.10,.33)],'e#ffe8a8',8),lathe([(.15,.33),(.05,.42),(.02,.50),(0,.52)],IR,8)]).at(0,2.78,0),'l')
    for s in(-1,1): k.add(join([lathe([(0,-.18),(.13,-.12),(.17,0),(0,0)],'#8a6a4a',16)]+[tube([(.15*math.cos(a),0,.15*math.sin(a)),(0,.36,0)],.005,IR,4) for a in(0,2.1,4.2)]).at(s*.42,1.66,0),f'b{s}'); g=np.random.default_rng(3+s); [k.add(join([blob(.055,(GR,GL)[i%2],i%5,(1,.8,1),.12,16,1),flower(.045,(PK,PU,WH)[i%3],YL,5).rot('x',50).rot('y',math.degrees(a)).at(.04*math.sin(a),.02,.04*math.cos(a))]).at(s*.42+r*math.sin(a),1.68+.05*(1-r/.15)-(.10 if i%4==0 else 0),r*math.cos(a)),False) for i,(a,r) in enumerate((i*2.4,.16*math.sqrt((i+1)/14)) for i in range(14))]
@fb('vertical-garden','垂直绿化墙','Vertical Garden','格架上的绿植墙')
def _(k): k.add(box(1.5,1.9,.10,WL,.01)); [k.add(box(1.36,.13,.16,'#7a5236',.01).at(0,.22+.40*i,.10),False) for i in range(4)]; g=np.random.default_rng(6); [k.add(blob(.12,(GR,GD2,GL)[(i+j)%3],(i*3+j)%7,(1,.85,.8),.14,8,1).at(-.58+.165*j,.42+.40*i,.12),False) for i in range(4) for j in range(8)]; [k.add(flower(.05,FC[(i+j)%5],YL if (i+j)%5!=1 else '#8a5a2a',5).rot('x',70).at(-.55+.16*j+g.uniform(-.04,.04),.42+.40*i+g.uniform(-.05,.07),.215),False) for i in range(4) for j in range(8) if (i*2+j)%3]
# 庭院
@od('rose-arch','玫瑰拱门','Rose Arch','爬满玫瑰的拱门')
def _(k):
    P=[(-.75,0,0),(-.75,.8,0),(-.75,1.5,0),(-.53,2.03,0),(0,2.25,0),(.53,2.03,0),(.75,1.5,0),(.75,.8,0),(.75,0,0)]; [k.add(tube([(x,y,z) for x,y,_ in P],.022,WH,8,30),False) for z in(-.22,.22)]; k.h['l']=[box(.12,1.6,.5,WH,0).at(-.75,0,0).v]; k.h['r']=[box(.12,1.6,.5,WH,0).at(.75,0,0).v]; k.h['t']=[box(1.4,.5,.5,WH,0).at(0,1.75,0).v]; Q=[(-.75,.3+.24*i) for i in range(6)]+[(.80*math.cos(a),1.45+.80*math.sin(a)) for a in np.linspace(PI*.92,PI*.08,12)]+[(.75,1.5-.24*i) for i in range(6)]; [k.add(box(.02,.02,.46,WH,.002).at(x,y,0),False) for x,y in Q[::2]]; g=np.random.default_rng(4)
    for i,(x,y) in enumerate(Q): k.add(blob(.13,(GR,GD2)[i%2],i%7,(1,1,1.7),.16,8,1).at(x,y,0),False); [k.add(join([sph(1,c,9,6,(.05,.044,.05)),sph(1,tone(c,.18),8,5,(.030,.020,.030)).at(0,.032,0)]).rot('x',g.uniform(40,90)*q).at(x+g.uniform(-.09,.09),y+g.uniform(-.08,.08),q*.215),False) for q in(-1,1) for c in((RD,PK)[(i+(q>0))%2],)]
@od('pergola','花架廊','Pergola','紫藤缠绕的木花架')
def _(k):
    [k.add(box(.12,2.2,.12,WH,.012).at(x,0,z),f'{x}{z}') for x in(-1.1,1.1) for z in(-.7,.7)]; [k.add(box(2.8,.12,.07,WH,.01).at(0,2.2,z),f'b{z}') for z in(-.7,.7)]; [k.add(box(.05,.10,2.0,WH,.008).at(-1.2+.30*i,2.32,0),False) for i in range(9)]; g=np.random.default_rng(3); [k.add(blob(.18,(GR,GL)[i%2],i%7,(1.3,.6,1.2),.15,6,1).at(-1.1+.28*i,2.45,g.uniform(-.6,.6)),False) for i in range(9)]
    for i in range(16): x,z=g.uniform(-1.15,1.15),g.choice([-1,1])*g.uniform(.35,.85); k.add(lathe([(0,0),(.022,-.02),(.055,-.10),(.045,-.22),(.018,-.34),(0,-.40)][::-1],('#b08ae0','#9a72d0','#c8a8f0')[i%3],8).warp(lambda v:v*np.c_[1+.25*np.sin(v[:,1]*70),np.ones(len(v)),1+.25*np.sin(v[:,1]*70)]).at(x,2.32,z),False)
    k.add(tube([(1.1,0,.78),(1.18,.7,.76),(1.03,1.4,.78),(1.12,2.3,.70)],[.035,.03,.026,.02],BK,7,16),False)
@od('trellis-vine','爬藤格架','Vine Trellis','扇形爬藤格架')
def _(k): [k.add(box(.03,1.6,.03,WL,.004,False).rot('z',-a).at(.10*a/18+.80*math.sin(math.radians(a)),.02+.80*math.cos(math.radians(a)),0),False) for a in(-18,-9,0,9,18)]; k.h['a']=[ext([(-.12,0),(.12,0),(.62,1.6),(-.62,1.6)],.06,WL,0).v]; [k.add(box(w,.03,.03,WL,.004).at(0,y,.02),False) for y,w in((.35,.50),(.75,.80),(1.15,1.08))]; k.add(tube([(.0,0,.04),(-.15,.4,.05),(.12,.8,.05),(-.2,1.15,.05),(.1,1.5,.05)],[.014,.012,.010,.008,.004],GN,6,26),False); g=np.random.default_rng(2); [k.add(leaf(.13,.10,(GR,GD2)[i%2],.1,.2,4,.3).rot('x',20).rot('z',g.uniform(-90,90)).at(g.uniform(-.1,.1)-.0+.5*(y/1.6)*g.uniform(-1,1),y,.06),False) for i,y in enumerate(np.linspace(.15,1.5,26))]; [k.add(join([lathe([(.005,0),(.012,.03),(.05,.06),(.048,.062),(.008,.03)],'#7a6ae0',10),sph(.010,WH,6,4).at(0,.035,0)]).rot('x',80).at(x,y,.07),False) for x,y in((-.12,.5),(.18,.72),(-.22,.95),(.05,1.15),(.35,1.25),(-.35,1.35),(.02,1.45))]
@od('garden-gnome','花园小矮人','Garden Gnome','红尖帽小矮人摆件')
def _(k): k.add(cyl(.13,.04,GR,n=18,b=.015)); [k.add(sph(1,'#5a3a2a',12,8,(.040,.030,.060)).at(s*.045,.065,.025),False) for s in(-1,1)]; k.add(lathe([(.095,.06),(.10,.16),(.070,.27),(0,.29)],BL,18)); k.add(torus(.096,.012,'#5a3a2a',20,5).at(0,.15,0),False); k.add(sph(.075,'#f6cfa8',16,11).at(0,.32,.0)); k.add(tube([(0,.32,.045),(0,.25,.075),(0,.17,.085)],[.060,.055,.006],WH,12,12),False); k.add(sph(.018,'#f0a888',9,6).at(0,.325,.080),False); [k.add(sph(.008,DK,7,5).at(s*.028,.345,.066),False) for s in(-1,1)]; k.add(tube([(0,.35,-.005),(0,.47,-.02),(.02,.57,-.05)],[.086,.050,.004],RD,16,12),'h'); [k.add(tube([(s*.08,.25,0),(s*.12,.18,.04),(s*.07,.15,.10)],[.028,.026,.022],BL,9,10),False) for s in(-1,1)]; k.add(join([cyl(.006,.36,WL,n=6),box(.05,.05,.012,IR,.004).at(0,.35,0)]).at(-.12,.02,.09),False)
@od('lawn-flamingo','草坪火烈鸟','Lawn Flamingo','两只塑料火烈鸟')
def _(k): F=lambda:join([sph(1,'#f58ab0',16,10,(.07,.075,.13)).rot('x',-14).at(0,.52,0),tube([(0,.55,.09),(0,.66,.15),(0,.76,.13),(0,.82,.17)],[.030,.022,.020,.026],'#f58ab0',9,16),sph(.034,'#f58ab0',10,7).at(0,.83,.18),lathe([(.014,0),(.012,.03),(0,.055)],'#3a3438',8).rot('x',125).at(0,.822,.205),sph(.006,DK,6,4).at(.030,.84,.188),sph(.006,DK,6,4).at(-.030,.84,.188),leaf(.15,.09,'#f0709c',.2,.1,4).rot('x',-160).at(.05,.56,.02),leaf(.15,.09,'#f0709c',.2,.1,4).rot('x',-160).at(-.05,.56,.02)]+[cyl(.006,.48,IR,n=5).at(s*.02,0,0) for s in(-1,1)]); k.add(F().rot('y',30).at(-.16,0,0),'a'); k.add(F().sc(.85).rot('y',-40).at(.18,0,.08),'b')
@od('bird-bath','鸟浴盆','Bird Bath','石头鸟浴盆')
def _(k): k.add(lathe([(.22,0),(.20,.05),(.09,.12),(.07,.45),(.10,.62),(.34,.72),(.38,.80),(.35,.80),(.10,.72),(0,.72)],STN,26)); k.add(cyl(.33,.01,'#7fc8e0',n=26,b=0).at(0,.775,0),False); k.add(join([sph(1,BL,10,7,(.035,.035,.055)).at(0,.04,0),sph(.028,BL,9,6).at(0,.080,.035),lathe([(.008,0),(0,.02)],YL,5).rot('x',90).at(0,.080,.060),leaf(.07,.03,tone(BL,-.15),0,.1,3).rot('y',180).at(0,.045,-.04)]).rot('y',-35).at(.33,.80,.10),False)
@od('garden-light-path','草坪灯','Path Lights','三盏太阳能草坪灯')
def _(k): [k.add(join([cyl(.010,.30,IR,n=7),lathe([(.035,.30),(.045,.40)],'e#fff0b0',10),lathe([(.085,.40),(.03,.45),(0,.455)],IR,14)]).at(x,0,z),f'{x}') for x,z in((-.45,.05),(0,-.05),(.45,.05))]
@od('stone-path-curved','弯石板路','Curved Stone Path','弯曲的石板小路',origin='grid')
def _(k): k.add(box(2,.06,2,'#8fbf5a',.01).at(0,-.06,0)); g=np.random.default_rng(4); [k.add(ext([(r*.21*math.cos(t),r*.17*math.sin(t)) for t,r in zip(np.arange(7)*TAU/7,g.uniform(.85,1.1,7))],.03,tone(STN,g.uniform(-.1,.1)),.008).rot('x',-90).rot('y',math.degrees(-a)+90).at(-1+R_*math.sin(a),.010,1-R_*math.cos(a)),False) for a in np.linspace(.12,1.45,6) for R_ in(.78,1.20)]; [k.add(blob(.05,GD2,i,(1,.7,1),.14,16,1).at(x,.02,z),False) for i,(x,z) in enumerate(((-.7,.6),(.55,-.5),(.8,.2),(-.2,-.8),(-.85,-.6),(.62,.75)))]
@od('hose-reel','水管卷盘','Hose Reel','花园水管车')
def _(k): [k.add(torus(.17,.022,IR,24,6).rot('z',90).at(s*.12,.30,0),False) for s in(-1,1)]; k.h['r']=[cyl(.19,.28,IR,n=14,base=False).rot('z',90).at(0,.30,0).v]; [k.add(torus(.13+.022*(j%2),.022,GN,22,6).rot('z',90).at(-.09+.036*i,.30,0),False) for j in range(2) for i in range(6)]; [k.add(tube([(s*.15,.0,.20),(s*.15,.30,.0),(s*.15,.80,-.22)],.013,IR,7,12),False) for s in(-1,1)]; k.add(tube([(-.15,.80,-.22),(.15,.80,-.22)],.016,OR,8),False); [k.add(cyl(.07,.03,DK,n=14,base=False).rot('z',90).at(s*.17,.07,-.12),f'w{s}') for s in(-1,1)]; k.add(tube([(.08,.14,.0),(.10,.03,.18),(-.10,.02,.36),(.12,.02,.46)],.020,GN,7,20),False); k.add(lathe([(.020,0),(.026,.05),(.012,.10)],OR,10).rot('x',90).rot('y',60).at(.13,.024,.47),False)
@od('compost-bin','堆肥箱','Compost Bin','木条堆肥箱')
def _(k): [k.add(box(.80,.10,.02,tone('#b08a5a',.05*(i%2)),.004).at(0,.03+.13*i,.39).rot('y',a),False) for i in range(5) for a in(0,90,180,270)]; k.h['b']=[box(.80,.70,.80,WL,0).v]; [k.add(box(.06,.72,.06,'#8a6a42',.006).at(x,0,z),False) for x in(-.37,.37) for z in(-.37,.37)]; k.add(blob(.38,SO,3,(1,.35,1),.12,5,2).at(0,.58,0),False); [k.add(leaf(.12,.05,(GR,YL,OR,'#8a5a3a')[i%4],.2,.1,3).rot('x',-20).rot('y',i*77).at(.2*math.sin(i*1.7),.70,.2*math.cos(i*1.7)),False) for i in range(9)]
# 树篱
def hd(k,w,h,d,c=GD2,seed=1,x=0,z=0,hull='h'):
    m=box(w,h,d,c,.05).at(x,0,z); k.add(m,hull); g=np.random.default_rng(seed); n=int((w*h*2+d*h*2+w*d)*14)
    for i in range(n):
        f=g.choice(5,p=np.array([w*h,w*h,d*h,d*h,w*d])/(2*w*h+2*d*h+w*d)); u,v=g.uniform(-.46,.46),g.uniform(.06,.94); p,t,a=((u*w,v*h,d/2),90,0) if f==0 else ((u*w,v*h,-d/2),90,180) if f==1 else ((w/2,v*h,u*d),90,90) if f==2 else ((-w/2,v*h,u*d),90,-90) if f==3 else ((u*w,h,(v-.5)*d),0,0); k.add(sph(1,tone(c,g.uniform(-.06,.16)),6,3,(.05,.014,.05)).rot('x',t).rot('y',a).at(p[0]+x,p[1],p[2]+z),False)
@hg('hedge-maze-straight','迷宫树篱直段','Maze Hedge Straight','两米一格的高树篱',origin='grid')
def _(k): hd(k,2.0,1.9,.6)
@hg('hedge-maze-corner','迷宫树篱转角','Maze Hedge Corner','树篱转角',origin='grid')
def _(k): hd(k,1.3,1.9,.6,x=.35,hull='a'); hd(k,.6,1.9,.70,x=0,z=.65,seed=2,hull='b')
@hg('hedge-maze-tee','迷宫树篱三岔','Maze Hedge Tee','树篱三岔口',origin='grid')
def _(k): hd(k,2.0,1.9,.6,hull='a'); hd(k,.6,1.9,.70,z=.65,seed=2,hull='b')
@hg('hedge-maze-end','迷宫树篱端头','Maze Hedge End','带球形收尾的树篱端头',origin='grid')
def _(k): hd(k,1.3,1.9,.6,x=.35); k.add(blob(.34,GR,2,(1,1,1),.05,8,2).at(-.02,2.15,0),'c')
@hg('hedge-arch','树篱拱门','Hedge Arch','修剪出的树篱拱门',origin='grid')
def _(k): c=GD2; k.add(ext([(-1,0),(-.55,0),(-.55,1.35)]+[(-.55*math.cos(a),1.35+.55*math.sin(a)) for a in np.linspace(.3,PI-.3,8)]+[(.55,1.35),(.55,0),(1,0),(1,2.45),(-1,2.45)],.6,c,.04),False); [k.h.__setitem__(n,[box(w,h,.6,c,0).at(x,y,0).v]) for n,w,h,x,y in(('l',.45,2.4,-.775,0),('r',.45,2.4,.775,0),('t',2.0,.5,0,1.93))]; g=np.random.default_rng(3); [k.add(sph(1,tone(c,g.uniform(-.06,.16)),6,3,(.05,.05,.014)).at(x,y,s*.30),False) for s in(-1,1) for x,y in zip(g.uniform(-.95,.95,70),g.uniform(.05,2.4,70)) if abs(x)>.62 or y>2.0]; [k.add(blob(.18,GR,i,(1,1,1),.06,12,2).at(x,2.55,0),False) for i,x in enumerate((-.8,.8))]
@hg('topiary-spiral','螺旋造型树','Spiral Topiary','螺旋修剪的盆景柏')
def _(k): k.add(lathe([(.17,0),(.22,.24),(.25,.24),(.25,.30),(0,.29)],STN,20)); k.add(cyl(.025,1.7,BK,n=8).at(0,.25,0),False); T=np.linspace(0,1,60); k.add(tube([(.24*(1-.80*t)*math.sin(TAU*3.4*t),.45+1.45*t,.24*(1-.80*t)*math.cos(TAU*3.4*t)) for t in T],[.17*(1-.68*t) for t in np.linspace(0,1,12)],GR,10,90),'t'); k.add(sph(.05,GR,10,7).at(0,1.97,0),False)
@hg('topiary-rabbit','兔子造型树','Rabbit Topiary','修剪成兔子的灌木')
def _(k): c='#5a9a4a'; B=[(0,.36,0,.36,1,1),(0,.88,.10,.25,1,1),(0,.36,-.36,.13,1,1),(-.10,1.28,.04,.085,1,2.6),(.10,1.28,.04,.085,1,2.6),(-.20,.12,.26,.13,1.1,.8),(.20,.12,.26,.13,1.1,.8),(-.17,.55,.25,.09,1,1),(.17,.55,.25,.09,1,1)]; [k.add(blob(r,(c,'#66a854')[i%2],i,(sx,sy,1),.045,9,2).at(x,y,z),'b') for i,(x,y,z,r,sx,sy) in enumerate(B)]; [k.add(sph(.022,DK,7,5).at(s*.08,.94,.325),False) for s in(-1,1)]; k.add(sph(.028,PK,7,5).at(0,.86,.355),False)
@hg('topiary-elephant','大象造型树','Elephant Topiary','修剪成大象的灌木')
def _(k): c='#5a9a4a'; G=lambda r,p,sq,i:k.add(blob(r,(c,'#66a854')[i%2],i,sq,.045,6,2).at(*p),'b'); G(.62,(0,1.05,-.15),(1,.92,1.28),0); G(.42,(0,1.45,.75),(1,1,.95),1); [G(.36,(s*.46,1.45,.62),(.95,1.15,.25),2) for s in(-1,1)]; [G(.20,(s*.32,.42,z),(1,2.1,1),3) for s in(-1,1) for z in(-.62,.32)]; k.add(tube([(0,1.35,1.05),(0,.90,1.28),(0,.62,1.32),(0,.55,1.52)],[.19,.13,.10,.08],c,12,18),'t'); [k.add(tube([(s*.17,1.22,1.02),(s*.22,1.08,1.28),(s*.21,1.16,1.45)],[.05,.04,.008],WH,8,10),False) for s in(-1,1)]; [k.add(sph(.035,DK,8,6).at(s*.24,1.58,1.08),False) for s in(-1,1)]
@hg('hedge-round-row','圆球灌木排','Ball Hedge Row','一排圆球灌木')
def _(k): [k.add(blob(.30,(GR,GD2)[i%2],i,(1,.95,1),.06,6,2).at(-.90+.60*i,.27,0),f'{i}') for i in range(4)]
# 果树
def fruit(id,zh,en,desc,c,fc,r=.075,sq=(1,1,1),n=20,H=1.2,lf=0,seed=5,themes=('自然','果树')):
    @item(id,zh,en,'nature',desc,themes=themes,q=.0011,maxh=8)
    def _(k):
        trunk(k,H,.13,seed=seed); [branch(k,(0,H*.85,0),p,.07) for p in((.6,H+.6,.1),(-.6,H+.55,0))]; B=[(0,H+1.05,0,.84),(.68,H+.70,.2,.60),(-.68,H+.68,-.15,.62),(.05,H+.65,.65,.55),(0,H+.65,-.65,.58)]; crown(k,B,c,seed*7); [k.add(join([sph(1,fc if isinstance(fc,str) else fc[i%len(fc)],10,7,(r*sq[0],r*sq[1],r*sq[2]))]+([leaf(r*1.6,r*.9,GD2,.1,.2,3).rot('x',-30).at(0,r*sq[1]*.8,0)] if lf else [])).at(*p),False) for i,(p,d) in enumerate(surf(B,n,seed,-.6,.7))]
for a in(('orange-tree','橙子树','Orange Tree','结满橙子的果树','#4f9146','#f28a24',.075,(1,1,1),22,1.2,1,3),('lemon-tree','柠檬树','Lemon Tree','挂满柠檬的果树','#6aa84a','#f7d83a',.065,(.85,1.2,.85),22,1.0,1,4),('peach-tree','桃树','Peach Tree','粉嫩桃子的果树','#7aa850',('#f7a88a','#f58a86'),.08,(1,1,1),18,1.1,1,5),('pear-tree','梨树','Pear Tree','黄绿色梨子树','#5f9a48','#d0d04a',.07,(.95,1.25,.95),18,1.3,0,6),('cherry-tree-fruit','樱桃树','Cherry Fruit Tree','红樱桃成串的果树','#5a9a4a',('#d0203a','#e0344a'),.045,(1,1,1),34,1.2,0,8),('persimmon-tree','柿子树','Persimmon Tree','秋天挂满柿子的树','#c89a4a','#ee6a24',.08,(1.1,.85,1.1),22,1.3,0,9),('plum-tree-fruit','李子树','Plum Tree','紫李子树','#5a8a50',('#7a3a8a','#8a4a9a'),.06,(1,1.1,1),24,1.1,0,10),('mango-tree','芒果树','Mango Tree','大芒果树','#3f8a48',('#f5a83a','#e8703a'),.085,(.9,1.25,.8),18,1.4,0,11),('pomegranate-tree','石榴树','Pomegranate Tree','红石榴树','#6f9f50','#d0383a',.08,(1,1,1),16,1.0,0,12)): fruit(*a)
# 树木
@tr('jacaranda-tree','蓝花楹','Jacaranda','满树蓝紫花的蓝花楹')
def _(k): trunk(k,1.5,.16,'#6a564a',(.15,0),seed=3); [branch(k,(.12,1.25,0),p,.085,'#6a564a') for p in((1.0,2.1,.2),(-.85,2.2,-.1),(.1,2.3,.8))]; crown(k,[(.1,2.75,0,.90),(1.05,2.35,.2,.72),(-.85,2.45,-.2,.75),(.2,2.3,.85,.66),(.1,2.4,-.85,.68)],'#9a7ae0',40); petals(k,46,1.6,0,'#b09af0',9)
@tr('wisteria-tree','紫藤树','Wisteria Tree','垂满紫藤花的树')
def _(k):
    c='#6a564a'; trunk(k,1.7,.17,c,(.12,0),seed=8); B=[(.12,2.45,0,.85),(.85,2.25,.2,.62),(-.75,2.3,-.1,.64),(.1,2.2,.75,.58),(.1,2.25,-.75,.58)]; crown(k,B,'#8fae5a',51); g=np.random.default_rng(4)
    for i in range(46): a=i*2.39996; r=1.35*math.sqrt((i+3)/49); L=g.uniform(.45,.85); k.add(lathe([(0,0),(.03,-.03),(.062,-.12),(.045,-L*.6),(0,-L)][::-1],('#a884e4','#c0a0f2','#d8c4fa','#9470d4')[i%4],7).warp(lambda v:v*np.c_[1+.25*np.sin(v[:,1]*45),np.ones(len(v)),1+.25*np.sin(v[:,1]*45)]).at(.1+r*math.sin(a),2.18+.10*math.cos(r*2),r*math.cos(a)*.95),False)
@tr('olive-tree','橄榄树','Olive Tree','扭曲树干的橄榄树')
def _(k): c='#8a7a68'; k.add(tube([(0,0,0),(.12,.5,.05),(-.05,1.0,0),(.15,1.5,.05)],[.24,.16,.15,.10],c,10,20),'t'); [branch(k,(.05,1.1,0),p,.08,c) for p in((.75,1.8,.1),(-.65,1.8,-.1))]; crown(k,[(.1,2.15,0,.70),(.75,1.95,.15,.52),(-.65,1.95,-.1,.54),(.1,1.9,.55,.48),(.05,1.9,-.55,.48)],'#8fa27a',61,amp=.15); g=np.random.default_rng(2); [k.add(sph(1,('#4a4a5a','#6a7a3a')[i%2],7,5,(.028,.038,.028)).at(*p),False) for i,(p,d) in enumerate(surf([(.1,2.15,0,.70),(.75,1.95,.15,.52),(-.65,1.95,-.1,.54)],24,2,-.6,.6))]
@tr('cedar-tree','雪松','Cedar Tree','层层平展的雪松')
def _(k): trunk(k,4.3,.20,'#6a5040',seed=4,top=.25); g=np.random.default_rng(6); [k.add(blob(r,('#3f7a5a','#4a8a66')[i%2],i,(1.3,.20,1.1),.14,2.4,2).rot('y',i*50).at(.30*r*math.sin(i*2.1),y,.30*r*math.cos(i*2.1)),'c') for i,(y,r) in enumerate(((1.2,1.15),(1.7,1.10),(2.2,.95),(2.65,.82),(3.1,.66),(3.5,.50),(3.9,.32),(4.2,.18)))]
@tr('redwood-tree','红杉','Redwood','高耸的红杉树')
def _(k): k.add(lathe([(.75,0),(.50,.35),(.42,1.2),(.34,3.5),(.20,7.0),(.06,9.2)],'#9a5a3e',14).warp(lambda v:v*np.c_[1+.10*np.sin(7*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.10*np.sin(7*np.arctan2(v[:,0],v[:,2]))]),'t'); [k.add(lathe([(r,0),(r*.55,.55),(0,1.15)],(GD2,'#4a8a50')[i%2],11).warp(lambda v:v+.10*np.c_[noise(v,2,i),0*v[:,0],noise(v,2,i+3)]).at(0,y,0),'c') for i,(y,r) in enumerate(((4.0,1.35),(4.8,1.30),(5.6,1.15),(6.4,1.0),(7.2,.82),(8.0,.62),(8.7,.42)))]
@tr('dragon-blood-tree','龙血树','Dragon Blood Tree','伞形树冠的龙血树',themes=('自然','沙漠'))
def _(k):
    c='#b09a84'; k.add(cyl(.20,1.3,c,n=12,r2=.15,b=0),'t'); E=[]
    for a in np.arange(7)*TAU/7: p=V(.75*math.sin(a),2.05,.75*math.cos(a)); k.add(tube([(0,1.25,0),(.30*math.sin(a),1.62,.30*math.cos(a)),tuple(p)],[.10,.07,.05],c,7,10),False); [(k.add(tube([tuple(p),(p[0]*q+.25*math.cos(a)*s,2.40,p[2]*q-.25*math.sin(a)*s)],[.045,.025],c,6),False)) for s,q in((-1,1.15),(1,1.15),(0,.55))]
    k.add(blob(1.45,'#4f8a4a',3,(1,.24,1),.10,3,3).at(0,2.55,0),'c'); [k.add(blob(.32,('#5a9a50','#468044')[i%2],i,(1,.45,1),.14,5,1).at(r*math.sin(a),2.78-.10*(r>.9),r*math.cos(a)),False) for i,(a,r) in enumerate([(i*TAU/11,1.1) for i in range(11)]+[(i*TAU/6,.55) for i in range(6)]+[(0,0)])]
@tr('weeping-cherry','垂枝樱','Weeping Cherry','枝条垂地的樱花',themes=('自然','春季'))
def _(k):
    c='#6a4a44'; trunk(k,1.7,.15,c,(.1,0),seed=9); crown(k,[(.1,2.3,0,.72),(.55,2.15,.1,.5),(-.4,2.15,-.1,.52)],'#f6c0d0',33); g=np.random.default_rng(5)
    for i in range(24): a=i*TAU/24+g.uniform(-.1,.1); R_=g.uniform(1.0,1.45); y1=g.uniform(.35,1.0); P=[(.1+.4*math.sin(a),2.45,.4*math.cos(a)),(.1+R_*.8*math.sin(a),2.35,R_*.8*math.cos(a)),(.1+R_*math.sin(a),1.6,R_*math.cos(a)),(.1+R_*1.03*math.sin(a),y1,R_*1.03*math.cos(a))]; k.add(tube(P,[.05,.075,.065,.02],('#f6b8cc','#fad0dc','#f3a6c0')[i%3],6,14),False)
    petals(k,46,1.5,0,'#f6c6d4',4)
@tr('birch-autumn','秋白桦','Autumn Birch','金叶白桦',themes=('自然','秋季'))
def _(k): k.add(tube([(0,0,0),(.03,1.3,0),(0,2.9,0)],[.10,.08,.04],'#f0ece0',10,14),'t'); g=np.random.default_rng(3); [k.add(box(.07,.018,.02,'#3a3638',.003).at(0,0,.082-.012*y).rot('y',g.uniform(0,360)).at(.02,y,0),False) for y in np.linspace(.2,1.9,14)]; crown(k,[(0,3.2,0,.55),(0,2.6,0,.72),(.38,2.2,.1,.46),(-.38,2.15,-.1,.48)],'#f0b63a',22); petals(k,34,1.1,0,'#f2c04a',5)
@tr('eucalyptus-tree','桉树','Eucalyptus','斑驳树干的桉树')
def _(k): k.add(paintm(tube([(0,0,0),(.1,1.4,0),(-.05,2.8,.05),(.1,3.8,0)],[.17,.13,.10,.05],'#e0d4c4',11,26),('#e0d4c4','#c8a88a','#b8c0b0')),'t'); [branch(k,a,b,.06,'#d8c8b4') for a,b in(((0,2.6,0),(.8,3.4,.1)),((0,2.9,0),(-.7,3.7,-.1)))]; crown(k,[(.1,4.2,0,.62),(.8,3.65,.1,.52),(-.7,3.9,-.1,.55),(.1,3.6,.5,.42)],'#7fa890',31,amp=.16)
def paintm(m,C): m.c=[C[0] if (n:=noise(np.array([m.v[list(f)].mean(0)]),3,4)[0])<.15 else C[1] if n<.45 else C[2] for f in m.f]; return m
@tr('dead-tree-hollow','空心枯树','Hollow Dead Tree','带树洞的老枯树',themes=('自然','墓园'))
def _(k): c='#7a6a5c'; k.add(lathe([(.62,0),(.42,.30),(.36,1.0),(.40,1.6),(.30,2.0)],c,14).warp(lambda v:v*np.c_[1+.10*np.sin(5*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.10*np.sin(5*np.arctan2(v[:,0],v[:,2]))]),'t'); k.add(sph(1,'#2a2226',16,10,(.17,.26,.10)).at(0,.95,.33),False); k.add(torus(1,.16,tone(c,-.12),20,6).rot('x',90).sc(.18,.27,.22).at(0,.95,.375),False); [k.add(tube([a,b,d],[.17,.09,.015],c,8,12),f'b{i}') for i,(a,b,d) in enumerate((((.05,1.8,0),(.45,2.5,.1),(1.1,2.8,.2)),((-.05,1.8,0),(-.40,2.6,0),(-.55,3.4,-.1)),((0,1.9,-.05),(.1,2.7,-.3),(.35,3.3,-.55))))]; [k.add(tube([a,b],[.05,.008],c,6),False) for a,b in(((.6,2.6,.12),(.75,3.1,.2)),((-.48,2.9,-.05),(-1.0,3.2,.1)),((.12,2.8,-.33),(-.2,3.2,-.6)))]; [k.add(sph(.022,'e#ffd84a',7,5).at(x,.98,.425),False) for x in(-.045,.045)]
@tr('tree-swing-oak','大树秋千','Oak with Swing','挂着木板秋千的大橡树，秋千可摇')
def _(k): c='#7a5a42'; trunk(k,2.0,.28,c,seed=2); k.add(tube([(0,1.9,0),(.9,2.55,.0),(1.9,2.75,.0)],[.16,.12,.07],c,9,14),'b'); branch(k,(0,1.8,0),(-1.0,2.9,.2),.12,c); crown(k,[(0,3.5,0,1.15),(1.1,3.3,.2,.85),(-1.0,3.2,-.1,.90),(.1,3.0,.95,.75),(0,3.1,-.95,.80),(1.8,3.1,0,.55)],'#5f9f45',71); k.part('Swing',(1.35,2.66,0),join([tube([(1.35+s*.20,.55,0),(1.35+s*.20,2.68,0)],.010,'#c8a872',5) for s in(-1,1)]+[box(.50,.035,.20,WL,.006).at(1.35,.53,0)]),'s')
# 童话树
@sp('tree-cube','方块树','Cube Tree','方块造型的树')
def _(k): k.add(box(.22,.9,.22,'#8a5a3a',.015)); [k.add(box(w,h,d,c,.04).at(x,y,z),'c') for w,h,d,x,y,z,c in((1.1,.9,1.1,0,.85,0,GR),(.7,.6,.7,.05,1.6,.0,GL),(.45,.4,.45,-.55,.95,.45,GL),(.4,.4,.4,.55,1.35,-.35,GR))]
@sp('tree-cone-stack','三角松','Cone Tree','低面数三角松')
def _(k): k.add(cyl(.10,.5,'#8a5a3a',n=7)); [k.add(lathe([(r,0),(0,h)],c,7).at(0,y,0),'c') for r,h,y,c in((.62,.80,.40,'#3f8a5a'),(.50,.72,.82,'#4a9a66'),(.36,.62,1.22,'#58aa74'))]
@sp('tree-cloud','云朵树','Cloud Tree','粉色云朵一样的树')
def _(k): k.add(tube([(0,0,0),(.06,.6,0),(0,1.2,0)],[.11,.075,.06],'#c8a088',10,14),'t'); [k.add(sph(r,c,16,11).at(x,y,z),'c') for x,y,z,r,c in((0,1.65,0,.50,'#ffd0e0'),(.45,1.50,.10,.34,'#ffc0d8'),(-.45,1.50,-.05,.36,'#ffe0ec'),(.10,1.45,.40,.32,'#ffd8e8'),(.05,2.05,-.05,.32,'#ffe8f0'))]
@sp('tree-crystal','水晶树','Crystal Tree','发光水晶叶的树',themes=('自然','奇幻'))
def _(k): c='#5a5478'; trunk(k,1.2,.13,c,seed=2); B=[((0,1.0,0),(.55,1.7,.1)),((0,1.0,0),(-.55,1.65,0)),((0,1.1,0),(.05,2.0,-.1)),((0,1.0,0),(.1,1.6,.55))]; [branch(k,a,b,.07,c) for a,b in B]; [k.add(lathe([(0,-.16),(.075,0),(0,.30)],('e#8fe8ff','e#b8a0ff','e#a0ffe0')[(i+j)%3],5).rot('x',30*(j>0)).rot('y',j*72+i*20).at(x+.12*math.sin(j*1.257)*(j>0),y+.05*(j==0),z+.12*math.cos(j*1.257)*(j>0)),False) for i,(_,(x,y,z)) in enumerate(B) for j in range(6)]; k.h['c']=[sph(.8,c,8,6).at(0,1.85,.1).v]
@sp('tree-balloon','气球树','Balloon Tree','长满气球的树')
def _(k): trunk(k,1.1,.10,'#a8784a',seed=3); C=(RD,YL,BL,GN,PK,PU,OR); [(k.add(tube([(0,1.0,0),(x*.6,1.35,z*.6),(x,y-.22,z)],.008,'#a8784a',5,8),False),k.add(join([sph(1,C[i%7],14,10,(.19,.23,.19)),lathe([(.02,-.25),(0,-.21)],C[i%7],6)]).at(x,y,z),'c')) for i,(x,y,z) in enumerate([(0,2.35,0)]+[(.48*math.sin(a),1.95+.10*(i%2),.48*math.cos(a)) for i,a in enumerate(np.arange(6)*TAU/6)]+[(.40*math.sin(a+.5),1.55,.40*math.cos(a+.5)) for a in np.arange(4)*TAU/4])]
@sp('tree-face-friendly','笑脸树','Friendly Tree','有笑脸的卡通大树')
def _(k): c='#9a6a44'; trunk(k,1.6,.32,c,seed=5); crown(k,[(0,2.45,0,.95),(.75,2.2,.1,.65),(-.75,2.2,-.1,.67),(.1,2.15,.6,.55),(0,2.95,0,.55)],'#6fb84f',44); [k.add(join([sph(1,WH,12,8,(.075,.095,.035)),sph(1,DK,9,6,(.036,.050,.020)).at(.0,-.005,.028),sph(.012,WH,6,4).at(.012,.022,.046)]).at(s*.115,1.08,.265),False) for s in(-1,1)]; k.add(tube([(-.11,.80,.30),(-.06,.745,.325),(0,.725,.335),(.06,.745,.325),(.11,.80,.30)],.016,DK,6,12),False); [k.add(sph(1,'#f09a8a',9,5,(.045,.030,.015)).rot('y',s*40).at(s*.20,.88,.235),False) for s in(-1,1)]; [k.add(tube([(s*.22,1.15,0),(s*.62,1.25,.10),(s*.85,1.62,.12)],[.085,.06,.035],c,8,12),f'a{s}') for s in(-1,1)]; k.add(sph(1,tone(c,.08),10,7,(.045,.050,.060)).at(0,.93,.33),False)
