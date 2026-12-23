"""四季树、成长阶段、低多边形树、树丛、树坑与花坛第二批"""
from kit import *
from plants import blob,leaf,trunk,crown,branch,tier,petals,surf,frond,grassb,GR,GD2,GL,BK,SO
from garden import flower,rim,fill
from pickups import heartp,starp
WH,RD,YL,PU,PK,OR,DK,IR,STN,BRK,WL='#f7f4ec','#d84a42','#f4c63f','#8f62b8','#f3a2bc','#ec8a3a','#2b3038','#4a5058','#b4b0a6','#b0583f','#a8764a'
def dm(*t): return lambda *a,**k:item(*a[:3],k.pop('cat','nature'),a[3],**(dict(themes=('自然',)+t,q=.0011,maxh=14)|k))
SPE=dict(
 oak=('橡树','Oak',lambda k,s:trunk(k,2.0,.24,'#6f5440',seed=1),[(0,3.45,0,1.15),(1.0,2.8,.2,.86),(-1.0,2.75,-.2,.90),(.15,2.7,-.95,.82),(-.2,2.75,.98,.84)],[(.9,2.75,.2),(-.9,2.7,-.2),(.1,2.7,-.9),(-.15,2.75,.9),(.1,3.6,.05)],('#a8cf62','#5f9a48','#d08a36')),
 birch=('白桦','Birch',lambda k,s:trunk(k,2.8,.11,'#ece7dc',(.10,.04),seed=4,roots=4,top=.5),[(.10,3.5,.04,.72),(.46,2.95,.1,.50),(-.30,2.95,-.1,.52),(.1,2.55,.38,.40),(.05,4.1,0,.44)],[(.5,3.0,.1),(-.35,3.05,-.1),(.1,2.7,.42),(.12,4.0,.0),(-.2,3.6,.25)],('#bfe07a','#8fbb4f','#f2c53a')),
 cherry=('樱桃树','Cherry',lambda k,s:trunk(k,1.35,.16,'#6a4a44',(.18,0),seed=6),[(.18,2.6,0,.88),(.95,2.2,.2,.64),(-.68,2.25,-.2,.70),(.2,2.15,.80,.60),(.1,2.25,-.78,.62)],[(.95,2.2,.2),(-.7,2.25,-.2),(.2,2.2,.8),(.1,2.3,-.75),(.2,2.8,.0)],('#f7c0d4','#5a9a48','#c8552e')),
 maple=('枫树','Maple',lambda k,s:trunk(k,1.55,.16,'#6a4a3a',(-.08,.08),seed=8),[(-.08,3.15,.08,.92),(.78,2.5,.2,.70),(-.82,2.45,.1,.72),(.05,2.4,.8,.64),(-.05,2.45,-.76,.66),(-.05,3.85,.05,.55)],[(.8,2.45,.2),(-.85,2.4,.1),(.05,2.4,.8),(-.05,2.45,-.75),(-.05,3.4,.05)],('#e08a78','#6aa04a','#d8452e')))
def twig(a,b,r,c,snow,seed):
    g=np.random.default_rng(seed); a,b=V(*a),V(*b); d=b-a; L=np.linalg.norm(d); out=[tube([a,(a+b)/2+V(0,-.05*L,0),b],[r,r*.8,r*.45],c,6,7)]
    for i in range(4):
        t=.45+.17*i; p=a+d*t; e=p+(d/L*.45+g.normal(size=3)*np.array([.5,.18,.5])+V(0,.55,0))*L*.34; out.append(tube([p,(p+e)/2+V(0,.02,0),e],[r*.42,r*.3,r*.08],c,5,5))
        if snow: out.append(blob(L*.085,'#f6fafc',seed+i,(1.35,.45,1.1),.1,3,1).at(*((p+e)/2+V(0,.035,0))))
    if snow: out.append(blob(L*.12,'#f6fafc',seed+9,(1.5,.42,1.2),.1,3,1).at(*(a+d*.8+V(0,.05,0))))
    return join(out)
def season(sp,s):
    zh,en,tr,B,BR,C=SPE[sp]; si=['spring','summer','autumn','winter'].index(s); Z=('春','夏','秋','冬')[si]
    @dm('四季',Z+'季')(f'tree-{sp}-{s}',f'{zh}·{Z}',f'{en} in {s.title()}',f'{zh}的{Z}季外观，同一树形')
    def _(k):
        top=tr(k,s); bc='#d8d2c4' if sp=='birch' else '#6a4c3c'
        if si==3:
            [k.add(twig((top[0]*.7,top[1]*(.72+.05*i),top[2]*.7),b,.085 if sp!='birch' else .05,bc,True,i*7),False) for i,b in enumerate(BR)]; m=np.array([b[:3] for b in B]); k.h['c']=[sph(1,WH,10,7,(1.0,.8,1.0)).at(*m.mean(0)).v]; k.add(blob(.85,'#f4f8fb',3,(1.1,.14,1),.08,3,1).at(0,.02,0),False); return
        [branch(k,(top[0]*.7,top[1]*.8,top[2]*.7),b,.07 if sp!='birch' else .035,bc) for b in BR[:4]]; crown(k,B,C[si],11+si,2,.12)
        if si==0: [k.add(flower(.10,WH if sp!='cherry' else ('#fde4ec','#f59ab8')[i%2]).at(0,0,0).rot('x',math.degrees(math.acos(max(-1,min(1,d[1]))))).rot('y',math.degrees(math.atan2(d[0],d[2]))).at(*p),False) for i,(p,d) in enumerate(surf(B,34 if sp=='cherry' else 12,5))]; petals(k,14,1.2,0,'#fbd5e0' if sp=='cherry' else '#d8ec9a',3)
        if si==1 and sp=='cherry': [k.add(join([sph(.045,RD,8,6).at(q*.035,-.06,0) for q in(-1,1)]).at(*p),False) for p,d in surf(B,22,6,-.7,.5)]
        if si==2: petals(k,30,1.4,0,C[2],4,.075)
for sp in SPE:
    for s in('spring','summer','autumn','winter'): season(sp,s)
gw=dm('成长阶段')
@gw('grow-tree-1-seed','树苗·种子','Tree Stage 1 Seed','土堆上刚冒头的种子')
def _(k): k.add(blob(.16,SO,2,(1.2,.42,1.2),.1,4,2)); k.add(sph(1,'#a87848',10,7,(.030,.038,.030)).at(0,.075,0),False); k.add(tube([(0,.10,0),(.008,.125,0),(.022,.135,0)],.006,'#a8d86a',6),False)
@gw('grow-tree-2-sprout','树苗·发芽','Tree Stage 2 Sprout','两片新叶')
def _(k): k.add(blob(.18,SO,2,(1.2,.38,1.2),.1,4,2)); k.add(tube([(0,.04,0),(.01,.12,0),(0,.20,0)],.009,'#8fc85a',7),'s'); [k.add(leaf(.13,.07,'#a4d860',.12,.1,5,.45).rot('x',-24).rot('y',a).at(0,.19,0),False) for a in(90,-90)]
@gw('grow-tree-3-sapling','树苗·幼树','Tree Stage 3 Sapling','带支撑杆的幼树')
def _(k): k.add(blob(.26,SO,2,(1.2,.30,1.2),.1,4,2)); k.add(tube([(0,0,0),(.02,.4,0),(0,.85,0)],[.022,.018,.012],'#8a6a4a',8,10),'t'); [k.add(leaf(.17,.085,('#8fcc58','#7ab84c')[i%2],.12,.12,5,.45).rot('x',-12-8*(i%3)).rot('y',i*78).at(.0,.42+.055*i,0),False) for i in range(9)]; k.add(cyl(.013,.8,WL,n=7).at(.10,0,0),False); k.add(tube([(.10,.55,0),(.05,.56,.02),(.0,.55,0)],.006,'#e8dcc0',5),False)
@gw('grow-tree-4-young','树苗·小树','Tree Stage 4 Young Tree','长出树冠的小树')
def _(k): trunk(k,1.05,.065,'#7a5a44',seed=3,roots=4); crown(k,[(0,1.55,0,.48),(.28,1.32,.1,.32),(-.28,1.34,-.05,.33),(.0,1.30,.28,.30)],'#76b450',7)
@gw('grow-tree-5-mature','树苗·大树','Tree Stage 5 Mature Tree','成熟的大树，结满果实')
def _(k): trunk(k,1.8,.20,'#6f5440',seed=5); B=[(0,3.1,0,1.0),(.85,2.55,.2,.75),(-.85,2.55,-.2,.78),(.1,2.5,-.8,.70),(-.1,2.5,.85,.72)]; [branch(k,(0,1.4,0),(x*.9,y,z*.9),.08) for x,y,z,r in B[1:]]; crown(k,B,'#5f9f48',9); [k.add(join([sph(.085,RD,10,8),cyl(.008,.05,'#6a4a34',n=4).at(0,.07,0)]).at(*p),False) for p,d in surf(B,16,8,-.6,.5)]
@gw('grow-tree-6-ancient','树苗·古树','Tree Stage 6 Ancient Tree','带树洞和青苔的老树')
def _(k): trunk(k,2.0,.52,'#5f4a3a',seed=9,flare=1.9,roots=7,n=14); B=[(0,3.9,0,1.5),(1.5,3.1,.3,1.15),(-1.5,3.05,-.2,1.2),(.2,3.0,-1.4,1.1),(-.2,3.0,1.35,1.05)]; [branch(k,(0,1.6,0),(x*.85,y-.2,z*.85),.20,'#5f4a3a') for x,y,z,r in B[1:]]; crown(k,B,'#4a8644',13); k.add(sph(1,'#241a14',14,9,(.18,.26,.08)).at(0,1.0,.56),False); k.add(torus(.20,.04,'#7a5f4a',18,6).sc(1,1,1.38).rot('x',90).at(0,1.0,.57),False); [k.add(blob(r,'#7fae4f',i,(1.4,.35,1),.1,4,1).at(x,y,z),False) for i,(x,y,z,r) in enumerate(((.65,.40,.55,.16),(-.7,.35,.4,.18),(.2,.25,.95,.14)))]; [k.add(tube([(x,3.0,z),(x*1.05,2.3,z*1.05),(x,1.9-.2*(i%2),z)],.014,'#7fae4f',5,8),False) for i,(x,z) in enumerate(((1.3,.9),(-1.4,.7),(.6,1.6),(-.6,-1.5)))]
lp=dm('低多边形')
def ico2(r,c,s): return blob(r,c,s,(1,.95,1),.10,2.2,1)
def lt(k,h,r,c='#7a5a42',n=6): k.add(cyl(r,h,c,n=n,r2=r*.7,b=0))
@lp('lowpoly-tree-cone','低面数锥形树','Low-poly Cone Tree','少于一百面的锥形树')
def _(k): lt(k,.7,.13); k.add(lathe([(.75,.55),(0,2.6)],'#4f9450',7),'c')
@lp('lowpoly-tree-ball','低面数球形树','Low-poly Ball Tree','低面数圆冠树')
def _(k): lt(k,1.0,.12); k.add(ico2(.80,'#6cb04e',3).at(0,1.65,0),'c')
@lp('lowpoly-tree-tiers','低面数塔松','Low-poly Fir','三层塔松')
def _(k): lt(k,.6,.12,'#6a4a36'); [k.add(lathe([(.80-.2*i,.45+.6*i),(0,1.45+.55*i)],tone('#3f7f4c',.05*i),7).rot('y',25*i),f'c{i}') for i in range(3)]
@lp('lowpoly-tree-autumn','低面数秋树','Low-poly Autumn Tree','橙红色低面数树')
def _(k): lt(k,1.4,.12); [k.add(ico2(r,c,i).at(x,y,z),f'c{i}') for i,(x,y,z,r,c) in enumerate(((0,1.9,0,.72,'#e88a38'),(.48,1.5,.1,.46,'#d8602e'),(-.46,1.52,-.1,.48,'#f0ac42')))]
@lp('lowpoly-tree-snow','低面数雪松','Low-poly Snow Fir','顶着雪的低面数松树')
def _(k): lt(k,.6,.12,'#6a4a36'); [(k.add(lathe([(.80-.2*i,.45+.6*i),(0,1.45+.55*i)],'#4a7f70',7).rot('y',25*i),f'c{i}'),k.add(lathe([((.80-.2*i)*.55,.93+.58*i),(0,1.49+.55*i)],'#f4f8fb',7).rot('y',25*i),False)) for i in range(3)]
@lp('lowpoly-palm','低面数棕榈','Low-poly Palm','低面数棕榈树')
def _(k): k.add(tube([(0,0,0),(.12,1.0,0),(.38,2.1,0)],[.15,.11,.09],'#a8845a',6,4),'t'); [k.add(ext([(0,0),(.45,.16),(1.0,-.05),(1.25,-.38),(.85,-.05),(.4,.0)],.05,('#5fa84c','#4f9444')[i%2],0).sc(1,1,3).rot('y',i*360/7).at(.38,2.1,0),False) for i in range(7)]; [k.add(rock(.10,'#7a5232',i).at(.38+.12*math.cos(i*2.1),2.02,.12*math.sin(i*2.1)),False) for i in range(3)]
@lp('lowpoly-bush','低面数灌木','Low-poly Bush','低面数灌木丛')
def _(k): [k.add(rock(r,c,i,(1,.85,1)).at(x,r*.55,z),f'b{i}') for i,(x,z,r,c) in enumerate(((0,0,.45,'#5f9f4a'),(.42,.1,.32,'#6fb052'),(-.40,.12,.34,'#548f44')))]
@lp('lowpoly-rock-set','低面数岩石','Low-poly Rocks','三块低面数岩石')
def _(k): [k.add(rock(r,c,i+4,(1.1,.8,1)).at(x,r*.45,z),f'b{i}') for i,(x,z,r,c) in enumerate(((0,0,.45,'#9a9ca0'),(.55,.15,.25,'#8a8c92'),(-.42,.25,.18,'#aaacae')))]
gv=dm('树丛')
@gv('grove-pine-cluster','松树丛','Pine Cluster','五棵高低不同的松树')
def _(k):
    for i,(x,z,s) in enumerate(((0,0,1.0),(1.1,.4,.72),(-1.0,.3,.80),(.4,-1.0,.62),(-.4,1.1,.50))):
        q=Item(); trunk(q,1.0,.13,'#6b4a36',roots=0); [tier(q,.7+j*.68,1.0-.22*j,1.15-.08*j,('#3f7a42','#4a8648')[i%2],seed=i*4+j) for j in range(4)]; [k.add(m.sc(s).at(x,0,z),f't{i}') for m in q.p]
    grassb(k,24,1.4,.18,(GR,GL),3)
@gv('grove-birch-cluster','白桦丛','Birch Cluster','三棵细高白桦')
def _(k):
    for i,(x,z,s) in enumerate(((0,0,1.0),(.8,.5,.82),(-.75,.35,.88))): q=Item(); trunk(q,2.6,.10,'#ece7dc',seed=i,roots=0,top=.5); crown(q,[(0,3.1,0,.60),(.35,2.6,.1,.42),(-.28,2.65,-.1,.42)],('#9ac454','#aed060','#8ab84c')[i],i*5); [q.add(box(.07,.022,.03,'#4a443e',.004,False).at(0,0,.095).rot('y',a).at(0,y,0),False) for a,y in((20,.5),(130,.9),(250,1.3),(80,1.7),(300,.7))]; [k.add(m.sc(s).at(x,0,z),f't{i}') for m in q.p]
    grassb(k,24,1.2,.18,(GR,GL),3)
@gv('grove-forest-backdrop','远景树林','Forest Backdrop','远景用的一排树，面数很低')
def _(k): g=np.random.default_rng(4); [k.add((lathe([(h*.26,h*.18),(0,h)],c,7) if i%3 else ico2(h*.30,c,i).sc(1,1.25,1).at(0,h*.52,0)).at(x,0,z),f'b{i%5}') for i,(x,z,h,c) in enumerate([(-3+.46*j,g.uniform(-.4,.4),g.uniform(1.8,3.2),('#3f7a4a','#4f8f4c','#5f9f50','#35694a')[j%4]) for j in range(14)])]; k.add(box(6.6,.5,1.0,'#3a6f42',.1),'g')
@gv('grove-palm-group','棕榈丛','Palm Group','三棵棕榈')
def _(k):
    for i,(x,z,h,l) in enumerate(((0,0,3.0,.6),(-.5,.35,2.2,-.7),(.35,-.4,1.7,.2))): k.add(tube([(x,0,z),(x+l*.3,h*.5,z),(x+l,h,z)],[.15,.10,.08],'#a08060',9,12),f't{i}'); [k.add(frond(.95-.1*i,('#5a9a4a','#6fae55')[j%2],n=9).rot('y',j*45).at(x+l,h,z),False) for j in range(8)]
    k.add(blob(.8,'#ecd9a4',4,(1.2,.16,1),.08,2,1),False)
@gv('grove-mushroom-forest','蘑菇林','Mushroom Forest','比人高的彩色蘑菇丛')
def _(k): [k.add(join([lathe([(.16*s,0),(.10*s,.5*s),(.11*s,1.5*s)],'#f0e4cc',12),lathe([(.10*s,1.42*s),(.72*s,1.30*s),(.78*s,1.42*s),(.60*s,1.80*s),(.25*s,2.02*s),(0,2.06*s)],c,18)]+[sph(1,WH,8,5,(.10*s,.05*s,.10*s)).at(.48*s*math.cos(a),1.86*s,.48*s*math.sin(a)) for a in(0,1.5,3.0,4.6)]).at(x,0,z),f'm{i}') for i,(x,z,s,c) in enumerate(((0,0,1.2,RD),(1.2,.5,.8,PU),(-1.1,.4,.9,'#4fa0c8'),(.2,1.2,.5,OR)))]
wd=dm('木材')
@wd('stump-axe','插斧树桩','Stump with Axe','插着斧头的树桩')
def _(k): k.add(lathe([(.36,0),(.29,.10),(.28,.42),(0,.42)],BK,14)); k.add(cyl(.265,.012,'#dcb484',n=18,b=0).at(0,.415,0),False); [k.add(torus(r,.005,'#b88a58',18,4,.5).at(0,.428,0),False) for r in(.07,.13,.19)]; k.add(join([box(.035,.75,.045,WL,.01),ext([(-.02,0),(.0,-.10),(.15,-.15),(.17,.08),(.0,.05)],.03,'#a8b0b8',.004).rot('y',90).at(0,.05,.03)]).rot('x',-32).at(0,.44,-.02),'a'); [k.add(box(.10,.05,.26,'#c89a68',.01).rot('y',a).at(x,0,z),False) for x,z,a in((.45,.2,30),(.42,-.15,-20),(-.40,.30,60))]
@wd('stump-mushroom-seat','蘑菇树桩凳','Mushroom Stump Seat','长蘑菇的树桩座位')
def _(k): k.add(lathe([(.30,0),(.24,.08),(.23,.38),(0,.38)],BK,14)); k.add(cyl(.215,.05,'#7fae4f',n=18,b=.02).at(0,.37,0)); [k.add(join([cyl(.014,.09,'#f0e4cc',n=8),lathe([(.05,.075),(.045,.10),(0,.125)],c,12)]).at(x,0,z),False) for x,z,c in((.30,.12,RD),(.34,.02,OR),(-.28,.16,RD))]
@wd('log-hollow-moss','中空倒木','Hollow Log','可钻过去的中空倒木')
def _(k):
    n=18; L=2.4; g=np.random.default_rng(3); T=np.arange(n)*TAU/n; W=1+.05*np.sin(T*5); V_=[]; F=[]; C=[]
    for x,r in((-L/2,.56),(L/2,.56),(L/2,.44),(-L/2,.44)): V_+=[(x,.54+r*w*math.sin(t),r*w*math.cos(t)) for t,w in zip(T,W)]
    for a,c in enumerate((BK,'#dcb484','#4a3628','#dcb484')):
        b=(a+1)%4
        for i in range(n): F.append((a*n+i,b*n+i,b*n+(i+1)%n,a*n+(i+1)%n)); C.append(tone(c,.06*(i%2)))
    m=M(np.array(V_),F,C); k.add(m,False); [k.h.__setitem__(f's{i}',[box(L,.20,.12,BK,0,False).rot('x',-math.degrees(t)+90).at(0,.54+.50*math.sin(t),.50*math.cos(t)).v]) for i,t in enumerate(np.arange(10)*TAU/10)]
    [k.add(blob(r,'#7fae4f',i,(1.5,.4,1),.12,4,1).at(x,1.06,z),False) for i,(x,z,r) in enumerate(((-.6,.05,.24),(.2,-.05,.30),(.85,.08,.18)))]; k.add(tube([(.4,.9,.35),(.55,1.25,.55),(.5,1.45,.62)],[.09,.06,.045],BK,8),False)
@wd('log-seat-half','半剖原木凳','Half-log Bench','半根原木做的长凳')
def _(k): k.add(ext([(.24*math.cos(a),.24*math.sin(a)) for a in np.linspace(PI,TAU,12)],1.8,BK,.004).rot('y',90).at(0,.52,0)); k.add(box(1.8,.012,.46,'#dcb484',0).at(0,.515,0),False); [k.add(cyl(.17,.32,BK,n=12).at(s*.62,0,0),f'{s}') for s in(-1,1)]
@wd('firewood-shelter','柴火棚','Firewood Shelter','堆满木柴的小棚')
def _(k):
    [k.add(box(.08,h,.08,WL,.01).at(sx*.95,0,z),f'{sx}{z}') for sx in(-1,1) for z,h in((.3,1.55),(-.3,1.35))]; k.add(box(2.2,.06,.95,'#7a5a42',.01).rot('x',18.4).at(0,1.42,0),'r'); g=np.random.default_rng(2); [k.add(join([cyl(.075,.55,tone(BK,g.uniform(-.1,.1)),n=8,b=0,base=False).rot('x',90),cyl(.062,.556,'#dcb484',n=8,b=0,base=False).rot('x',90)]).at(-.82+.165*i+(.08 if j%2 else 0),.12+.142*j,0),False) for j in range(7) for i in range(11-(j%2))]; k.h['w']=[box(1.8,1.05,.55,BK,0).at(0,.05,0).v]; k.add(box(1.95,.05,.6,WL,.01),'b')
fb=dm('花坛')
@fb('flower-bed-path-strip','路边花带','Path Flower Strip','两米长条花带，可首尾拼接',origin='grid')
def _(k): P=[(-1,-.25),(1,-.25),(1,.25),(-1,.25)]; k.add(box(2,.12,.5,SO,.01)); [k.add(box(.245,.16,.07,tone(STN,.05*(i%2)),.015).at(-.875+.25*i,0,s*.24),False) for i in range(8) for s in(-1,1)]; g=np.random.default_rng(3); [k.add(join([blob(.075,GR,i,(1,.7,1),.15,5,1).at(0,.15,0),flower(.075,(RD,YL,WH,PK)[(i+j)%4]).at(0,.215,0)]).at(-.9+.2*i,0,-.10+.20*j),False) for i in range(10) for j in range(2)]
@fb('flower-bed-tree-pit','树池座椅','Tree Pit Bench','围着大树的圆形座椅树池')
def _(k): k.add(lathe([(1.05,0),(1.05,.40),(.70,.40),(.70,.05)],STN,32),'b'); k.add(cyl(.72,.30,SO,n=26,b=0),'s'); [k.add(box(.105,.05,.34,tone(WL,.05*(i%2)),.008).at(0,.41,.88).rot('y',i*360/44),False) for i in range(44)]; trunk(k,1.9,.12,seed=4,roots=0); crown(k,[(0,2.7,0,.85),(.6,2.3,.2,.6),(-.6,2.3,-.2,.62),(0,2.25,.6,.55)],'#6fae4f',5); [k.add(flower(.08,(PK,WH,PU)[i%3]).at(.52*math.cos(i*.9),.36,.52*math.sin(i*.9)),False) for i in range(7)]; [k.add(blob(.12,GR,i,(1,.6,1),.12,4,1).at(.50*math.cos(i*.7),.30,.50*math.sin(i*.7)),False) for i in range(9)]
@fb('flower-bed-hex-modular','六边形花箱','Hexagon Planters','三个可拼接的六边形花箱',origin='grid')
def _(k):
    for i,(x,z,h,c) in enumerate(((0,0,.55,'#c8d0d4'),(.78,.45,.38,'#aab8c0'),(-.0,.90,.26,'#dce2e4'))): k.add(lathe([(.44,0),(.45,h),(.38,h),(.38,h-.08),(0,h-.08)],c,6).rot('y',30).at(x,0,z),f'h{i}'); k.add(cyl(.36,.02,SO,n=6,b=0).rot('y',30).at(x,h-.06,z),False); [k.add(join([blob(.11,(GR,GD2)[j%2],j,(1,.75,1),.14,5,1),flower(.085,((YL,WH),(PU,PK),(RD,OR))[i][j%2]).at(0,.095,0)]).at(x+.20*math.cos(j*1.05),h+.02,z+.20*math.sin(j*1.05)),False) for j in range(6)]
@fb('flower-bed-fountain','喷泉花坛','Fountain Flower Bed','中间带小喷泉的圆花坛')
def _(k): k.add(lathe([(1.4,0),(1.42,.35),(1.28,.35),(1.28,.10)],STN,36),'o'); k.add(cyl(1.30,.24,SO,n=32,b=0),'s'); k.add(lathe([(.62,.20),(.66,.50),(.56,.50),(.54,.36),(0,.36)],'#d0ccc0',28),'f'); k.add(cyl(.555,.02,'#6cc4e0',n=26,b=0).at(0,.43,0),False); k.add(lathe([(.10,.36),(.06,.65),(.26,.80),(.28,.86),(.22,.86),(0,.80)],'#d0ccc0',20),False); k.add(lathe([(.03,.82),(.05,1.05),(.10,1.18),(.0,1.24)],'#bfeaf6',12),False); [k.add(tube([(.06*math.cos(a),1.15,.06*math.sin(a)),(.22*math.cos(a),1.18,.22*math.sin(a)),(.38*math.cos(a),.45,.38*math.sin(a))],[.016,.014,.010],'#bfeaf6',5,10),False) for a in np.arange(8)*TAU/8]; [k.add(join([blob(.13,(GR,GD2)[i%2],i,(1,.65,1),.12,4,1),flower(.095,c).at(0,.10,0)]).at(r*math.cos(a),.28,r*math.sin(a)),False) for r,n,c in((.84,13,PK),(1.10,17,PU)) for i in range(n) for a in[i*TAU/n]]
@fb('flower-bed-wave','波浪花坛','Wavy Flower Bed','曲线边的彩带花坛')
def _(k):
    X=np.linspace(-1.5,1.5,25); f=lambda x:.22*math.sin(x*2.2); P=[(x,f(x)-.55) for x in X]+[(x,f(x)+.55) for x in X[::-1]]; k.add(ext(P,.22,STN,.02).rot('x',-90).at(0,.11,0)); k.add(ext([(x*.955,f(x)-.44) for x in X]+[(x*.955,f(x)+.44) for x in X[::-1]],.04,SO,0).rot('x',-90).at(0,.215,0),False)
    for j,c in enumerate((RD,YL,WH,'#6a8ad8')): [k.add(join([blob(.09,GR,i,(1,.6,1),.12,4,1),flower(.085,c).at(0,.075,0)]).at(x,.24,-(f(x)-.32+.21*j)),False) for i,x in enumerate(np.linspace(-1.34,1.34,15))]
@fb('flower-bed-stairs','阶梯花架','Stair Flower Stand','三层木阶梯摆满盆花')
def _(k): [k.add(box(1.4,.04,.28,WL,.008).at(0,.22+.26*i,.30-.28*i),f's{i}') for i in range(3)]; [k.add(box(.05,.80,.05,WL,.006,False).rot('x',-44).at(s*.62,.40,.05),False) for s in(-1,1)]; [k.add(box(.05,.24+.26*i-.02,.05,WL,.006).at(s*.62,0,.30-.28*i),False) for s in(-1,1) for i in range(3)]; [k.add(join([lathe([(.055,0),(.085,.12),(.07,.12),(0,.11)],('#c8704a','#e8e2d6','#5a8ab0')[(i+j)%3],14),blob(.10,(GR,GD2)[i%2],i+j,(1,.75,1),.14,5,1).at(0,.18,0)]+[flower(.06,(RD,YL,PK,PU,WH)[(i*2+j)%5]).at(.05*math.cos(a),.25,.05*math.sin(a)) for a in(0,2.1,4.2)]).at(-.52+.26*i,.26+.26*j,.30-.28*j),False) for i in range(5) for j in range(3)]
@fb('flower-bed-clock','花钟','Floral Clock','指针可转的大花钟',origin='center')
def _(k):
    T=lambda m:m.rot('x',22); k.add(cyl(1.6,.30,STN,n=40,b=.03).rot('x',22)); k.add(T(cyl(1.48,.02,GR,n=36,b=0).at(0,.30,0)),False); [k.add(T(join([blob(.10,(GR,GD2)[i%2],i,(1,.6,1),.12,4,1),flower(.10,c).at(0,.07,0)]).at(r*math.sin(a),.33,r*math.cos(a))),False) for r,n,c in((1.36,30,RD),(.42,10,PU)) for i in range(n) for a in[i*TAU/n]]; [k.add(T(box(.10,.10,.26 if i%3 else .38,(WH,YL)[i%3==0],.02).at(0,.31,1.02).rot('y',i*30)),False) for i in range(12)]
    c=T(M(np.array([[0,.42,0.]]),[],[])).v[0]; [k.part(n,tuple(c),T(join([box(w,.03,L,DK,.008).at(0,.42+.03*q,-L/2+.08)]).rot('y',a).at(0,0,0)),n) for q,(n,w,L,a) in enumerate((('HourHand',.09,.68,-50),('MinuteHand',.06,1.05,60)))]; k.add(T(cyl(.09,.10,YL,n=14).at(0,.42,0)),False)
