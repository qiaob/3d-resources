"""可采集的资源点：四种树（完整、砍口、树桩、倒木）、八种矿（完整、挖了一半、采空）、浆果丛、草料；以及掉落的原料"""
from kit import *
from plants import blob,leaf
from garden import flower
from living import sup
from cropstage import lv
WH,DK,IR,GO,RD,YL,GN,GL,GD,WL,WD,SO,ST='#f7f4ec','#2a2d36','#474e5a','#dcae48','#cc4a40','#f0c04a','#6aa84f','#93c464','#4f8a46','#c49058','#6e4a34','#8a6244','#9a968e'
nd=lambda *a,**k:item(*a[:3],k.pop('cat','nature'),a[3],**(dict(themes=('自然','采集'),maxh=9)|k))
# ---------- 树：树干半径 r，砍口高度一致，树桩和倒木能接上
TREE=dict(oak=('橡树','Oak','#7a5a3e','#d8b080',.20,3.6),pine=('松树','Pine','#6a4a36','#e0b888',.17,4.4),birch=('桦树','Birch','#ece8de','#ecd8b0',.13,4.0),maple=('枫树','Maple','#80563c','#dcae80',.18,3.7))
def bark(k,sp,m,h='t'):
    k.add(m,h)
def trunk(sp,h0,h1,r):
    c=TREE[sp][2]; T=TREE[sp]; y=lambda t:h0+(h1-h0)*t; return tube([(.02*math.sin(3*y(t)),y(t),.02*math.cos(2*y(t))) for t in np.linspace(0,1,5)],[r*(1-.45*y(t)/T[5]) for t in np.linspace(0,1,5)],c,12,12)
def roots(k,sp,r):
    c=TREE[sp][2]; [k.add(tube([(r*.55*math.sin(a),.20,r*.55*math.cos(a)),(r*1.35*math.sin(a),.06,r*1.35*math.cos(a)),(r*2.0*math.sin(a+.15),-.01,r*2.0*math.cos(a+.15))],[r*.50,r*.34,r*.10],c,8,8),False) for a in np.arange(5)*TAU/5+.4]
def marks(k,sp,r,h0,h1):
    if sp=='birch': g=np.random.default_rng(4); [k.add(box(.05+.05*g.random(),.014,.012,'#4a4642',.003,False).at(0,0,r*(1.0-.42*y/4.0)).rot('y',g.uniform(0,360)).at(.02*math.sin(3*y),y,.02*math.cos(2*y)),False) for y in g.uniform(h0,h1,int(9*(h1-h0)))]
    elif sp!='pine': [k.add(tube([(r*.97*math.sin(a),h0+.04,r*.97*math.cos(a)),(r*.86*math.sin(a+.1)+.02*math.sin(3*(h0+(h1-h0)*.6)),h0+(h1-h0)*.6,r*.86*math.cos(a+.1))],[.010,.004],tone(TREE[sp][2],-.22),5,5),False) for a in np.arange(6)*TAU/6]
def crown(k,sp,base,H):
    if sp=='pine': [k.add(lathe([(r0,0),(r0*.93,.05),(r0*.42,h*.62),(.03 if i<4 else 0,h)],c,14).warp(lambda v,r0=r0:v*np.c_[1+.07*np.sin(7*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.07*np.sin(7*np.arctan2(v[:,0],v[:,2]))]).rot('y',i*31).at(0,y,0),f'c{i}') for i,(r0,h,y,c) in enumerate(((1.12,1.15,1.05,'#3f7a4a'),(.96,1.08,1.72,'#478652'),(.78,.98,2.38,'#3f7a4a'),(.58,.88,3.02,'#52925a'),(.36,.80,3.62,'#5a9e62')))]; return
    G=dict(oak=('#5f9a4e','#528a44','#74ae5c'),birch=('#8cc060','#7cb052','#a0d070'),maple=('#d8703a','#c85a34','#e88c48'))[sp]; w=dict(oak=1.,birch=.72,maple=.95)[sp]; hh=dict(oak=1.,birch=1.25,maple=1.05)[sp]
    [k.add(blob(r*w,G[c],i+3,(1,.84*hh,1),.10,4.5,2).at(x*w,H*.72+y*hh,z*w),f'c{i}') for i,(x,y,z,r,c) in enumerate(((0,.42,0,.92,0),(.62,.05,.16,.62,1),(-.58,.10,.26,.64,2),(.06,.02,-.62,.62,1),(-.10,-.05,.62,.56,2),(.02,.85,.05,.58,2)))]
    [k.add(tube([(0,H*.45+i*.12,0),(.30*w*math.sin(a),H*.56+i*.1,.30*w*math.cos(a)),(.55*w*math.sin(a),H*.68+i*.1,.55*w*math.cos(a))],[.06,.045,.025],TREE[sp][2],7,8),False) for i,a in enumerate((.6,2.7,4.8))]
def ringtop(k,sp,r,y,ax=None):
    c=TREE[sp][3]; m=join([cyl(r*.90,.012,c,n=20,b=0)]+[torus(r*t,.0045,tone(c,-.20),20,4).at(0,.012,0) for t in(.28,.52,.74)]); return m
for sp,(zh,en,bc,ic,r,H) in TREE.items():
    def full(k,sp=sp,r=r,H=H): bark(k,sp,trunk(sp,-.02,H*.80,r)); roots(k,sp,r); marks(k,sp,r,.25,H*.5); crown(k,sp,0,H)
    def cut(k,sp=sp,r=r,H=H):
        ic=TREE[sp][3]; a,b=.50,.80; f=lambda y:r*(1-.45*y/TREE[sp][5]); bark(k,sp,trunk(sp,-.02,a,r)); bark(k,sp,trunk(sp,b,H*.80,r)); roots(k,sp,r); marks(k,sp,r,.95,H*.5); crown(k,sp,0,H)
        k.add(lathe([(f(a)*1.005,a-.004),(f(a)*.62,a+.09),(f(a)*.40,a+.15),(f(b)*.62,b-.09),(f(b)*1.005,b+.004)],ic,12,[ic,tone(ic,-.14),tone(ic,-.14),tone(ic,.12)]).at(.02*math.sin(3*.65),0,.02*math.cos(2*.65)),'t'); [k.add(torus(f(y)*1.012,.007,tone(TREE[sp][2],-.25),14,4).at(.02*math.sin(3*y),y,.02*math.cos(2*y)),False) for y in(a,b)]
        g=np.random.default_rng(2); [k.add(box(.05,.012,.03,(ic,tone(ic,-.12))[i%2],.003,False).rot('y',g.uniform(0,360)).rot('z',g.uniform(-14,14)).at(g.uniform(-.35,.35),.008,.28+g.uniform(0,.35)),False) for i in range(11)]
    def stump(k,sp=sp,r=r):
        bark(k,sp,trunk(sp,-.02,.42,r)); roots(k,sp,r); marks(k,sp,r,.10,.40) if sp=='birch' else 0; k.add(ringtop(k,sp,r*1.0,0).rot('x',5).at(.02,.415,-.005),False); k.add(ext([(-r*.5,0),(-r*.15,.09),(0,.03),(r*.2,.12),(r*.5,0)],.03,TREE[sp][3],.004).at(0,.41,-r*.55),False)
        g=np.random.default_rng(3); [k.add(box(.05,.012,.03,(TREE[sp][3],tone(TREE[sp][3],-.12))[i%2],.003,False).rot('y',g.uniform(0,360)).at(g.uniform(-.4,.4),.007,.25+g.uniform(0,.25)),False) for i in range(8)]
    def felled(k,sp=sp,r=r,H=H):
        L=2.4; T=TREE[sp]; m=tube([(-L/2,r*.92,0),(-L/6,r*.90+.01,.03),(L/5,r*.82,-.02),(L/2,r*.74,0)],[r,r*.90,r*.80,r*.70],T[2],12,14); k.add(m,'t'); [k.add(ringtop(k,sp,rr*1.02,0).rot('z',90*s).at(s*(-L/2-.002) if s>0 else L/2+.002,yy,0),False) for s,rr,yy in((1,r,r*.92),(-1,r*.70,r*.74))]
        if sp=='birch': g=np.random.default_rng(5); [k.add(box(.014,.012,.09,'#4a4642',.003,False).at(0,r*.86,0).rot('x',g.uniform(-95,95)).at(x,r*.86,0),False) for x in g.uniform(-1.1,1.1,20)]
        for x,a,b in((.35,40,.34),(-.15,-55,.28),(.80,-30,.25)): k.add(tube([(x,r*.85,0),(x+.10,r*.85+b*math.cos(math.radians(a)),b*math.sin(math.radians(a)))],[r*.30,r*.20],T[2],8,3),False); k.add(cyl(r*.19,.008,T[3],n=10,b=0,base=False).rot('x',a).at(x+.10,r*.85+b*math.cos(math.radians(a))+.002,b*math.sin(math.radians(a))),False)
    nd(f'tree-{sp}-1-full',f'{zh}（可砍）',f'{en} Tree Choppable',f'完整的{zh}，砍口、树桩、倒木配套')(full)
    nd(f'tree-{sp}-2-notched',f'{zh}（砍了一半）',f'{en} Tree Notched',f'树干上有斧头砍口的{zh}')(cut)
    nd(f'tree-{sp}-3-stump',f'{zh}树桩',f'{en} Stump',f'砍倒后留下的{zh}树桩',maxh=2)(stump)
    nd(f'tree-{sp}-4-log',f'{zh}倒木',f'{en} Felled Log',f'砍倒的一段{zh}树干，2.4 米长',maxh=3)(felled)
# ---------- 矿：石头里露出矿物
ORE=dict(stone=('石头','Stone','#a29e96',None,0),coal=('煤矿','Coal','#8a867e','#2e2e36',1),copper=('铜矿','Copper','#94897e','#e08a4e',1),iron=('铁矿','Iron','#8e8a86','#c8a088',1),gold=('金矿','Gold','#948c7e','#f6c63a',1),crystal=('水晶矿','Crystal','#84808e','#8ad8f0',2),sulfur=('硫磺矿','Sulfur','#96907e','#ecdc50',1),clay=('黏土堆','Clay','#c08a62','#d8a47c',3))
def veins(k,c,R,dirs,seed,s=1.,cr=False):
    """把矿粒贴到石头表面：从石头中心往 dirs 方向射出去，落在最外层"""
    g=np.random.default_rng(seed); H=[(ConvexHull(m.v),m.v.mean(0)) for m in R]
    def hit(h,o,d): n,b=h.equations[:,:3],h.equations[:,3]; q=n@d; ok=q>1e-6; t=((-b-n@o)[ok]/q[ok]); i=t.argmin(); return o+d*t[i],n[ok][i]
    for ri,d in dirs:
        h,o=H[ri]; d0=V(*d)
        for j in range(4):
            e=d0+g.normal(size=3)*.20; e/=np.linalg.norm(e); p,n=hit(h,o,e)
            if any((h2.equations[:,:3]@p+h2.equations[:,3]).max()<-.02 for q,(h2,_) in enumerate(H) if q!=ri) or p[1]<.05: continue
            if cr: hh=(.20+.14*g.random())*s; a=n+g.normal(size=3)*.22; a/=np.linalg.norm(a); k.add(orient(lathe([(.040*s,0),(.046*s,hh*.62),(0,hh)],(c,tone(c,.25))[j%2],6),a).at(*(p-n*.045)),False)
            else: k.add(rock((.080+.035*g.random())*s,(c,tone(c,.18),tone(c,-.12))[j%3],int(g.integers(99)),(1,.9,1),14,False).at(*(p-n*.018)),False)
def orient(m,a):
    y=V(0,1,0); v=np.cross(y,a); c=y@a; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return m._(m.v@(np.eye(3)+K+K@K/(1+c+1e-9)).T)
def orenode(k,n,stg):
    _,_,rc,vc,kind=ORE[n]; sd=ord(n[0])
    if kind==3:
        S=(1,.66,.30)[stg]; k.add(blob(.62,rc,2,(1.15,.62*S,1),.10,3.4,3).at(0,.14*S,0),'a'); 
        if stg<2: k.add(blob(.36*S,vc,5,(1.1,.75,1),.12,4,2).at(.22,.34*S,.18),'b'); [k.add(ext([(-.10,0),(.10,0),(.07,.07),(-.07,.07)],.09,vc,.012).rot('y',a).at(x,.0,z),f'l{i}') for i,(x,z,a) in enumerate(((.72,.45,20),(-.62,.60,70)))]
        else: [k.add(rock(.08,vc,i,(1.2,.8,1),14).at(x,0,z),False) for i,(x,z) in enumerate(((.4,.42),(-.45,.3),(.1,-.55),(-.2,.55)))]
        return
    if stg==0:
        A=[rock(.70,rc,sd,(1,.98,.92),30),rock(.44,tone(rc,-.06),sd+1,(1,.9,1),24).at(.55,0,.30),rock(.36,tone(rc,.05),sd+2,(1,.8,1),22).at(-.56,0,.36)]; [k.add(m,'abc'[i]) for i,m in enumerate(A)]; k.add(rock(.17,rc,sd+4,(1,.8,1),18).at(.12,0,.86),'d')
        if vc: veins(k,vc,A,((0,(.1,.35,1)),(0,(-.5,.9,.4)),(0,(.6,.9,.1)),(0,(0,.6,-1)),(0,(-1,.3,-.3)),(1,(.9,.6,.6)),(2,(-.6,.6,.8))),3,1.15,kind==2)
    elif stg==1:
        A=[rock(.62,rc,sd+7,(1,.62,.95),28),rock(.30,tone(rc,-.06),sd+1,(1,.8,1),22).at(.58,0,.28)]; [k.add(m,'ab'[i]) for i,m in enumerate(A)]; [k.add(rock(r,rc,sd+9+i,(1,.75,1),16).at(x,0,z),False) for i,(x,z,r) in enumerate(((-.55,.45,.15),(.18,.78,.13),(-.20,.82,.09),(.72,-.25,.11)))]
        if vc: veins(k,vc,A,((0,(.2,.5,1)),(1,(.6,.9,.6)),(0,(-.7,.9,.2))),4,.95,kind==2)
    else:
        g=np.random.default_rng(sd); [k.add(rock(r,(rc,tone(rc,-.10),tone(rc,.08))[i%3],sd+i,(1,.6,1),18).at(x,0,z),'a' if r>.16 else False) for i,(x,z,r) in enumerate([(-.10,.02,.30),(.28,.18,.20),(-.38,.25,.17),(.10,-.32,.18)]+[(*g.uniform(-.62,.62,2),g.uniform(.05,.10)) for _ in range(9)])]
        if vc: [k.add(rock(.045,vc,i,(1,.9,1),12).at(x,0,z),False) for i,(x,z) in enumerate(((.42,-.2),(-.15,.5),(.2,.55)))]
for n,(zh,en,*_) in ORE.items():
    for s,(sid,sz,se,sd) in enumerate((('1-full','（完整）','Node Full','没挖过的{}，资源点'),('2-half','（挖了一半）','Node Half','挖了一半、有裂痕的{}'),('3-depleted','（采空）','Node Depleted','{}采空后的碎石'))): nd(f'node-{n}-{sid}',zh+sz,f'{en} {se}',sd.format(zh),themes=('采集','矿石'),maxh=3)(lambda k,n=n,s=s:orenode(k,n,s))
# ---------- 浆果丛和草料
for n,zh,en,c in(('red','红浆果丛','Red Berry Bush','#e0403c'),('blue','蓝浆果丛','Blue Berry Bush','#4a62c0'),('gold','金浆果丛','Golden Berry Bush','#f4b83a')):
    def bush(k,full,c=c):
        [k.add(blob(r,g,i+2,(1,.86,1),.12,5,2).at(x,y,z),f'b{i}') for i,(x,y,z,r,g) in enumerate(((0,.42,0,.44,'#5a9648'),(.34,.30,.10,.30,'#4e8640'),(-.32,.31,.14,.31,'#68a854'),(.04,.27,.34,.28,'#68a854'),(-.05,.30,-.33,.30,'#4e8640')))]
        if full:
            g=np.random.default_rng(6)
            for i in range(17):
                a=g.uniform(0,TAU); e=g.uniform(.05,1.15); R=.60; p=V(R*math.cos(e)*math.sin(a),.34+.52*math.sin(e),R*math.cos(e)*math.cos(a)*.95); k.add(join([sph(.030,c,8,6).at(x*.026,y*.026,z*.026) for x,y,z in((-1,0,.3),(1,.2,.3),(0,-1.2,.6))]).rot('y',math.degrees(a)).at(*p),False)
    nd(f'bush-{n}-berry-ripe',zh+'（可采）',en+' Ripe','结满果子、可以采集的'+zh,maxh=3)(lambda k,f=bush:f(k,1)); nd(f'bush-{n}-berry-picked',zh+'（采过）',en+' Picked','采完果子、等着再长的'+zh,maxh=3)(lambda k,f=bush:f(k,0))
@nd('node-fiber-grass','纤维草','Fiber Grass','割下来能搓绳子的高草',maxh=2)
def _(k): g=np.random.default_rng(1); [k.add(lv(g.uniform(.45,.80),.035,('#a8b858','#8ca848','#c0c870')[i%3],i*49,0,x,z,-76+g.uniform(-8,12),.45,.25,6,.5),'g' if i%5==0 else False) for i,(x,z) in enumerate(g.uniform(-.12,.12,(30,2)))]
@nd('node-herb-patch','野生草药','Wild Herb Patch','开紫花的药草丛',maxh=2)
def _(k): g=np.random.default_rng(3); [k.add(lv(g.uniform(.16,.26),.075,(GN,GL,'#5aa08a')[i%3],i*51,.0,0,0,-34-(i%3)*12,.3,.2,5,.5),'g' if i%5==0 else False) for i in range(15)]; [(k.add(tube([(x*.4,0,z*.4),(x,h,z)],.005,GN,5),False),[k.add(sph(.013,('#a878d0','#c090e0')[q%2],7,5).at(x+.014*math.sin(q*2.2),h-.015*q,z+.014*math.cos(q*2.2)),False) for q in range(7)]) for x,z,h in((.05,.03,.38),(-.08,.06,.32),(.02,-.09,.35))]
@nd('node-branches','地上的树枝','Fallen Branches','散落在地上可以捡的树枝',maxh=2)
def _(k): [k.add(tube([(-L/2,.018,0),(0,.026,.02),(L/2,.02,-.01)],[.014,.016,.007],(WD,'#80583e')[i%2],7,8).rot('y',a).at(x,.022*(i>2),z),f'b{i}' if i<3 else False) for i,(L,a,x,z) in enumerate(((.62,10,0,0),(.50,65,.10,.10),(.55,-40,-.12,.05),(.40,120,.0,-.06)))]; [k.add(tube([(x,.03,z),(x+.07,.05,z+.06)],[.007,.003],WD,6),False) for x,z in((.12,.02),(-.10,.10),(.02,-.10))]; [k.add(lv(.07,.04,GN,a,.03,x,z,-15),False) for x,z,a in((.30,-.03,60),(-.28,.12,200))]
@nd('node-loose-stones','地上的石块','Loose Stones','散落在地上可以捡的石块和燧石',maxh=2)
def _(k): [k.add(rock(r,c,i,(1.15,.75,1),16).at(x,0,z),f's{i}' if i<3 else False) for i,(x,z,r,c) in enumerate(((0,0,.11,ST),(.19,.08,.075,'#b0aca2'),(-.15,.12,.085,'#8a867e'),(.05,.20,.05,'#4a4a54'),(-.06,-.16,.055,'#56565e'),(.22,-.10,.04,ST)))]
@nd('node-reeds','芦苇丛','Reed Clump','水边能割的芦苇',maxh=4)
def _(k): g=np.random.default_rng(8); [(k.add(tube([(x,0,z),(x*1.3,h*.6,z*1.3),(x*1.8,h,z*1.8)],[.010,.008,.004],'#a8b060',6,8),'r' if i%3==0 else False),k.add(lathe([(.004,0),(.021,.025),(.021,.13),(.004,.15)],'#8a5a38',8).at(x*1.8,h-.02,z*1.8),False) if i%2==0 else 0,k.add(lv(.65,.035,'#94b058',i*47,.05,x,z,-74,.5,.25,6,.4),False)) for i,(x,z,h) in enumerate([(*g.uniform(-.16,.16,2),g.uniform(1.1,1.6)) for _ in range(12)])]
@nd('node-bird-nest','鸟窝','Bird Nest','有三个蛋的鸟窝，可以掏蛋',maxh=2)
def _(k): [k.add(torus(.14-.012*i,.030,(WD,'#96704a','#b08a5a')[i],22,6,flat=.8).rot('y',i*20).at(0,.03+.028*i,0),'n') for i in range(3)]; k.add(cyl(.12,.03,'#96704a',n=16,b=.004).at(0,.01,0),False); g=np.random.default_rng(1); [k.add(tube([(.13*math.cos(a),.03+.05*g.random(),.13*math.sin(a)),(.18*math.cos(a+.5),.05+.06*g.random(),.18*math.sin(a+.5))],.005,('#b08a5a',WD)[i%2],5),False) for i,a in enumerate(np.arange(14)*TAU/14)]; [k.add(sph(1,'#cfe6e8',12,9,(.036,.047,.036)).rot('x',70).rot('y',a).at(.045*math.sin(math.radians(a)),.075,.045*math.cos(math.radians(a))),False) for a in(0,120,240)]
@nd('node-hive-wild','野蜂窝','Wild Beehive','挂在树枝上的野蜂窝，流着蜂蜜',maxh=3)
def _(k): k.add(tube([(-.40,1.02,0),(0,1.06,0),(.45,1.0,.02)],[.035,.030,.020],WD,9,12),'b'); k.add(lathe([(0,.45),(.10,.47),(.17,.56),(.205,.68),(.19,.80),(.12,.92),(.05,1.03),(0,1.04)],'#d8a04a',20,[c for c in('#c88c3c','#e0ac58')*4][:7]),'h'); k.add(cyl(.035,.02,DK,n=12,b=0,base=False).rot('x',84).at(0,.62,.190),False); [k.add(join([tube([(x,.53,z),(x*1.02,.44,z)],[.012,.006],'#f4b030',7),sph(.014,'#f4b030',8,6).at(x*1.02,.435,z)]),False) for x,z in((.08,.11),(-.07,.13))]; [k.add(join([sph(1,YL,8,6,(.014,.013,.020)),sph(1,DK,8,5,(.0145,.0135,.005)),*[sph(1,WH,6,4,(.010,.002,.007)).at(s*.012,.013,0) for s in(-1,1)]]).rot('y',a).at(x,y,z),False) for x,y,z,a in((.26,.78,.12,40),(-.24,.60,.16,-60),(.10,.36,.24,20))]
# ---------- 掉落的原料：小件，随地捡
mt=lambda id,zh,en,desc,**k:item(id,zh,en,'props',desc,**(dict(themes=('材料','采集'),maxh=1)|k))
@mt('mat-plank','木板（单块）','Single Plank','一块锯好的木板')
def _(k): k.add(box(.60,.028,.12,'#d8a870',.004)); [k.add(box(.56,.0012,.003,'#b8864e',0).at(0,.0275,z),False) for z in(-.03,.005,.035)]; [k.add(cyl(.005,.0015,IR,n=8,b=0).at(x,.0275,z),False) for x in(-.27,.27) for z in(-.03,.03)]
@mt('mat-stick','木棍（单根）','Stick','能做工具柄的木棍')
def _(k): k.add(tube([(-.22,.014,0),(-.05,.017,.008),(.10,.015,-.004),(.23,.014,.004)],[.013,.015,.013,.010],'#96683e',8,14)); [k.add(cyl(.010,.002,'#dcb482',n=8,b=0,base=False).rot('z',90).at(s*.226,.014,.002),False) for s in(-1,1)]; k.add(tube([(.06,.02,0),(.10,.045,.02)],[.007,.004],'#96683e',6),False)
@mt('mat-fiber','植物纤维','Plant Fiber','扎好的一束纤维')
def _(k): g=np.random.default_rng(1); [k.add(tube([(-.16+g.uniform(-.02,.02),.03+y,z),(0,.032+y*.6,z*.45),(.16+g.uniform(-.02,.03),.03+y,z*1.1)],.0052,('#c8c070','#a8b058','#dcd48c')[i%3],5,8),'f' if i%6==0 else False) for i,(y,z) in enumerate([(g.uniform(-.018,.022),g.uniform(-.045,.045)) for _ in range(30)])]; k.add(torus(.028,.007,'#8a6a40',16,6).rot('z',90).at(0,.032,0),False)
@mt('mat-rope','麻绳（小捆）','Rope Bundle','搓好的一小捆麻绳')
def _(k): [k.add(torus(.075-.004*(i%2),.013,('#d0ac70','#bc9658')[i%2],26,7).at(0,.013+.022*i,0),'r') for i in range(4)]; k.add(tube([(.075,.08,0),(.11,.03,.05),(.13,.010,.11)],.011,'#d0ac70',7,12),False); k.add(torus(.040,.012,'#8a6a40',14,6).rot('x',90).at(-.075,.045,0),False)
@mt('mat-stone','石料','Stone Chunk','挖下来的石料')
def _(k): [k.add(rock(r,c,i+2,(1.1,.85,1),18).at(x,0,z)) for i,(x,z,r,c) in enumerate(((0,0,.085,'#a8a49a'),(.10,.05,.055,'#94908a'),(-.06,.09,.05,'#b8b4aa')))]
@mt('mat-flint','燧石','Flint','打火和做箭头用的燧石')
def _(k): k.add(rock(.065,'#4a4c58',4,(1.3,.6,.8),14)); k.add(rock(.040,'#6a6e7c',9,(1.4,.5,.8),12).at(.075,0,.04)); k.add(rock(.028,'#8a90a0',2,(1.4,.4,.8),12).at(-.05,0,.065),False)
@mt('mat-coal','煤块','Coal Lump','能当燃料的煤块')
def _(k): [k.add(rock(r,c,i+5,(1.1,.85,1),16).at(x,0,z)) for i,(x,z,r,c) in enumerate(((0,0,.075,'#33333c'),(.09,.04,.050,'#26262e'),(-.05,.075,.045,'#40404a')))]
@mt('mat-charcoal','木炭','Charcoal','烧好的木炭条')
def _(k): [k.add(join([cyl(.020,.15,'#33302f',n=9,b=.003,base=False).rot('z',90),cyl(.013,.151,'#5a5654',n=9,b=0,base=False).rot('z',90)]).rot('y',a).at(x,y,z)) for a,x,y,z in((8,0,.020,-.03),(-12,0,.020,.03),(48,0,.058,0))]
@mt('mat-clay','黏土块','Clay Lump','挖来的湿黏土')
def _(k): k.add(blob(.075,'#c48a64',2,(1.2,.75,1),.12,4,3).at(0,.052,0)); k.add(blob(.04,'#d8a07a',5,(1.2,.8,1),.1,4,2).at(.10,.03,.04)); [k.add(ext([(-.02,0),(.02,0),(.012,.004),(-.012,.004)],.012,'#a87250',0).rot('y',a).at(.0,.106,.0),False) for a in(20,70)]
@mt('mat-sand','沙子','Sand Pile','一小堆沙子，烧玻璃用')
def _(k): k.add(lathe([(.13,0),(.115,.012),(.05,.062),(.015,.080),(0,.082)],'#ecd69a',18).warp(lambda v:v*np.c_[1+.05*np.sin(4*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.05*np.sin(3*np.arctan2(v[:,0],v[:,2]))])); g=np.random.default_rng(1); [k.add(sph(.004,('#d8bc78','#f8ecc4')[i%2],5,3).at(.10*math.sin(a),.022+.02*g.random(),.10*math.cos(a)*.9),False) for i,a in enumerate(g.uniform(0,TAU,14))]
@mt('mat-glass','玻璃片','Glass Pane','烧好的方玻璃')
def _(k): [k.add(box(.20,.010,.16,'g#b8e4ee',.002).rot('y',a).at(x,y,z),'g') for a,x,y,z in((0,0,0,0),(14,.02,.0115,.01))]; k.add(ext([(-.06,0),(-.045,0),(.02,.09),(.005,.09)],.0012,'g#ffffff',0).rot('x',-90).rot('y',14).at(.02,.0225,.05),False)
@mt('mat-nails','铁钉','Iron Nails','一小把铁钉')
def _(k): g=np.random.default_rng(2); [k.add(join([cyl(.0035,.060,'#a8b0ba',n=6,b=0,base=False),cyl(.0085,.004,'#c4ccd4',n=8,b=.001).at(0,.028,0),lathe([(0,-.040),(.0035,-.030)],'#a8b0ba',6)]).rot('z',90).rot('y',a).at(x,.009+.009*(i>6),z),'n') for i,(a,x,z) in enumerate([(g.uniform(0,360),*g.uniform(-.035,.035,2)) for _ in range(11)])]
@mt('mat-sulfur','硫磺','Sulfur','做火药的黄色硫磺')
def _(k): [k.add(rock(r,c,i+3,(1,.9,1),15).at(x,0,z)) for i,(x,z,r,c) in enumerate(((0,0,.07,'#ecd840'),(.08,.04,.045,'#f8ec70'),(-.05,.07,.04,'#d0b830')))]
@mt('mat-resin','树脂','Resin','半透明的琥珀色树脂')
def _(k): k.add(blob(.055,'g#f0a030',2,(1.1,.9,1),.08,4,3).at(0,.046,0)); k.add(blob(.03,'g#f4b850',4,(1,.9,1),.06,4,2).at(.07,.024,.03)); k.add(sph(.010,'#8a5020',8,6).at(.0,.045,.01),False); k.add(sph(.010,WH,7,5).at(-.022,.080,.030),False)
@mt('mat-seeds','种子（一把）','Seeds','一小撮混合种子')
def _(k): g=np.random.default_rng(4); [k.add(sph(1,('#e0c080','#c89858','#8a6a40','#f0dca8')[i%4],7,5,(.010,.006,.014)).rot('y',g.uniform(0,360)).at(x,.005+.007*(i>14),z),'s') for i,(x,z) in enumerate([(g.normal()*.030,g.normal()*.030) for _ in range(22)])]
@mt('mat-wool','羊毛团','Wool','剪下来的一团羊毛')
def _(k): [k.add(blob(r,c,i+2,(1.1,.85,1),.14,6,2).at(x,y,z)) for i,(x,y,z,r,c) in enumerate(((0,.065,0,.085,'#f8f4ea'),(.085,.05,.02,.058,'#efe8da'),(-.08,.05,.03,.060,'#efe8da'),(.01,.05,.08,.055,'#fffaf0'),(0,.115,0,.055,'#fffaf0')))]
@mt('mat-egg','鸡蛋（单个）','Egg','一个棕壳鸡蛋')
def _(k): k.add(lathe([(0,0),(.013,.0025),(.0205,.012),(.0225,.024),(.0195,.040),(.011,.053),(0,.057)],'#e8c09a',18)); [k.add(sph(.0012,'#c89468',5,3).at(.0215*math.sin(a),.022+.006*math.sin(a*3),.0215*math.cos(a)),False) for a in np.arange(9)*.7]
@mt('mat-meat-raw','生肉','Raw Meat','带骨的生肉')
def _(k): k.add(sup((0,.026,0),14,30,(.095,.025,.066),.8).warp(lambda v:v*np.c_[1+.12*np.sin(v[:,2]*30),np.ones(len(v)),1+.10*np.sin(v[:,0]*24)]) if 0 else ext([(-.095,-.02),(-.06,-.060),(.02,-.065),(.085,-.035),(.095,.02),(.05,.060),(-.03,.055),(-.085,.030)],.042,'#d8505a',.010).rot('x',-90).at(0,.021,0)); k.add(ext([(-.075,-.012),(-.05,-.040),(.015,-.045),(.062,-.022),(.068,.012),(.035,.040),(-.025,.036),(-.065,.018)],.0445,'#e87078',.004).rot('x',-90).at(0,.021,0),False); k.add(cyl(.018,.046,'#f4ead8',n=14,b=.003).at(-.02,0,0),False); k.add(cyl(.009,.0468,'#c88070',n=10,b=0).at(-.02,0,0),False); [k.add(tube([(x,.0442,z),(x+.03,.0442,z+.012)],.0024,'#f8d8d0',4,4),False) for x,z in((.02,-.02),(.025,.015),(-.06,.012))]
@mt('mat-meat-cooked','熟肉排','Cooked Steak','烤好的肉排')
def _(k): k.add(ext([(-.090,-.02),(-.057,-.057),(.02,-.062),(.080,-.033),(.090,.02),(.048,.057),(-.028,.052),(-.080,.028)],.040,'#8a4a2c',.010).rot('x',-90).at(0,.020,0)); [k.add(box(.012,.002,L,'#4a281a',0).rot('y',-34).at(x,.0405,0),False) for x,L in((-.045,.055),(-.015,.080),(.018,.085),(.050,.055))]; k.add(cyl(.017,.044,'#ecdcc0',n=14,b=.003).at(-.02,0,.0),False)
@mt('mat-berries','浆果（一把）','Berries','采来的红蓝浆果')
def _(k): g=np.random.default_rng(3); [k.add(sph(.014,('#d83a40','#4a5ec0','#e8505a')[i%3],9,7).at(x,.013+.020*(i>8),z),'b') for i,(x,z) in enumerate([(.030*(i%3-1)+.004*(i//3),.030*(i//3-1)) for i in range(9)]+[(.015,.012),(-.012,.014),(.0,-.014)])]; [k.add(lv(.05,.03,GN,a,.02,x,z,-10),False) for a,x,z in((40,.035,.03),(200,-.03,-.03))]
@mt('mat-bone','骨头（单根）','Bone','一根兽骨')
def _(k): k.add(tube([(-.085,.020,0),(0,.020,0),(.085,.020,0)],[.013,.010,.013],'#f0e8d4',9,8)); [k.add(sph(.018,'#f4ecda',10,7).at(s*.090,.019,z)) for s in(-1,1) for z in(-.013,.013)]
@mt('mat-hide','生兽皮','Raw Hide','刚剥下、卷起来的兽皮')
def _(k): k.add(cyl(.045,.24,'#a06a42',n=16,b=.006,base=False).rot('z',90).at(0,.045,0)); k.add(torus(.028,.006,'#e0b890',16,5).rot('z',90).at(.1205,.045,0),False); k.add(torus(.014,.005,'#e0b890',12,5).rot('z',90).at(.1205,.045,0),False); [k.add(torus(.047,.006,'#d8c09a',18,5).rot('z',90).at(x,.045,0),False) for x in(-.06,.06)]; [k.add(sph(1,'#7a4a2c',8,5,(.022,.004,.014)).at(x,.089,z),False) for x,z in((0,.008),(-.095,-.005),(.095,.01))]
@mt('mat-gear-part','机械零件','Machine Part','齿轮和轴，做机器用')
def _(k): n=10; P=[(r*math.cos(a),r*math.sin(a)) for i in range(n) for r,a in((.050,i*TAU/n-.16),(.064,i*TAU/n-.10),(.064,i*TAU/n+.10),(.050,i*TAU/n+.16))]; k.add(ext(P,.022,'#b8864a',.003).rot('x',-90).at(0,.011,0)); k.add(cyl(.020,.034,'#8a929c',n=14,b=.003),False); k.add(cyl(.010,.12,'#a8b0ba',n=10,b=.002,base=False).rot('z',90).rot('y',30).at(.05,.010,.075)); [k.add(cyl(.007,.0235,'#7a5428',n=8,b=0).at(.036*math.cos(a),0,.036*math.sin(a)),False) for a in np.arange(5)*TAU/5]
