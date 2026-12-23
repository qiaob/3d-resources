from kit import *
from weapons import crystal,orient
def na(*a,**k): return item(*a[:3],'nature',a[3],**(dict(themes=('自然','户外'))|k))
GR,GD2,GL='#5f9a4a','#3f7a42','#8fbf5a'; BK='#7a5a42'; SO='#5a4232'; TC='#c8754f'; SN='#b0aca2'
def trunk(k,h,r,c=BK,lean=(0,0),flare=1.7,top=.55,roots=5,seed=0,n=11,hull='trunk'):
    g=np.random.default_rng(seed); P=[(0,0,0),(lean[0]*.25,h*.33,lean[1]*.25),(lean[0]*.7,h*.7,lean[1]*.7),(lean[0],h,lean[1])]
    m=tube(P,[r*flare,r*1.12,r,r*.9,r*.8,r*top],c,n,14); k.add(m._(m.v*V(1,1,1)+.06*r*np.c_[noise(m.v/r,2.2,seed),0*m.v[:,0],noise(m.v/r,2.2,seed+1)]),hull)
    for i in range(roots): a=TAU*(i+g.uniform(-.2,.2))/roots; k.add(tube([(r*.5*math.sin(a),h*.07+r*.5,r*.5*math.cos(a)),(r*1.5*math.sin(a),r*.45,r*1.5*math.cos(a)),(r*2.5*math.sin(a),-r*.1,r*2.5*math.cos(a))],[r*.5,r*.42,r*.12],c,7,8),False)
    return V(*P[-1])
def crown(k,B,c,seed=0,sub=2,amp=.11,hull='crown',f=3.4):
    """B: [(x,y,z,r)]"""
    for i,(x,y,z,r) in enumerate(B): k.add(blob(r,tone(c,(-.06,.04,0,.08)[i%4]),seed+i,(1,.88,1),amp,f,sub).at(x,y,z),hull)
def branch(k,a,b,r,c=BK,sag=.0): a,b=V(*a),V(*b); m=(a+b)/2+V(0,-sag,0); k.add(tube([a,m,b],[r,r*.8,r*.45],c,7,8),False)
@na('oak-tree','橡树','Oak Tree','枝叶茂密的大橡树')
def _(k):
    trunk(k,2.3,.26,seed=1); [branch(k,(0,1.7,0),p,.11) for p in((.9,2.8,.2),(-.85,2.7,-.3),(.1,2.7,-.9),(-.1,2.8,.9))]; crown(k,[(0,3.75,0,1.25),(1.05,3.05,.25,.95),(-1.05,3.0,-.25,.98),(.15,2.95,-1.05,.90),(-.2,3.0,1.05,.92),(.75,3.85,-.55,.78),(-.7,3.9,.5,.80)],GR,1)
@na('round-tree','圆冠树','Round Tree','圆球树冠的卡通小树')
def _(k): trunk(k,1.15,.11,seed=2,roots=4); crown(k,[(0,1.95,0,.95)],'#6fae4f',5,3,.07,f=4.2); [k.add(blob(.34,'#7fbb5a',i+20,(1,.85,1),.1,3,1).at(.72*math.sin(a),y,.72*math.cos(a)),'crown') for i,(a,y) in enumerate(((.4,1.6),(2.4,1.75),(4.3,1.55)))]
def tier(k,y,r,h,c,snow=None,n=11,seed=0):
    g=np.random.default_rng(seed); v=[(0,y+h,0)];nn=n*2
    for j in range(nn): a=TAU*j/nn; q=r*(1 if j%2==0 else .80)*g.uniform(.94,1.05); v.append((q*math.sin(a),y+(0 if j%2==0 else h*.11),q*math.cos(a)))
    for j in range(nn): a=TAU*j/nn; v.append((r*.42*math.sin(a),y+h*.52,r*.42*math.cos(a)))
    v.append((0,y+h*.16,0)); f=[];cc=[]
    for j in range(nn): j2=(j+1)%nn; f+=[(0,1+nn+j,1+nn+j2),(1+nn+j,1+j,1+j2,1+nn+j2),(1+2*nn,1+j2,1+j)];cc+=[snow or tone(c,.12),(snow if snow and j%4<2 else c if j%4<2 else tone(c,-.08)),tone(c,-.3)]
    k.add(M(v,f,cc),'crown')
@na('pine-tree','松树','Pine Tree','四层尖塔形松树')
def _(k): trunk(k,1.0,.15,'#6b4a36',roots=4); [tier(k,.75+i*.72,1.15-.24*i,1.25-.08*i,GD2,seed=i) for i in range(4)]
@na('snowy-pine','雪松','Snowy Pine','积雪的松树',themes=('自然','冬季'))
def _(k): trunk(k,1.0,.15,'#6b4a36',roots=4); [tier(k,.75+i*.72,1.15-.24*i,1.25-.08*i,'#4a7f6a','#f4f8fa',seed=i+9) for i in range(4)]; k.add(blob(.9,'#eef4f7',3,(1,.18,1),.08,2,1).at(0,.02,0),False)
@na('birch-tree','白桦树','Birch Tree','白色树皮的细高白桦')
def _(k):
    e=trunk(k,3.0,.11,'#ece7dc',(.12,.05),seed=4,roots=4,top=.5); g=np.random.default_rng(5)
    for i in range(16): y=g.uniform(.2,2.4);a=g.uniform(0,360);x=y/3*.10; r=.115*(1.0-.12*y); k.add(box(g.uniform(.05,.09),g.uniform(.015,.03),.03,'#4a443e',.004,False).at(0,0,r-.010).rot('y',a).at(x,y,.3*x),False)
    crown(k,[(.12,3.55,.05,.70),(.45,3.05,.1,.48),(-.28,3.0,-.1,.50),(.1,2.65,.38,.38),(.05,4.1,0,.42)],'#8fbb4f',11)
def surf(B,n,seed,u0=-.5,u1=.9,k=1.03):
    """在树冠外表面取点，跳过被别的团块挡住的位置"""
    g=np.random.default_rng(seed);out=[]
    for _ in range(n*40):
        i=g.integers(len(B));x,y,z,q=B[i];a=g.uniform(0,TAU);u=g.uniform(u0,u1);w=math.sqrt(1-u*u);d=V(math.sin(a)*w,u,math.cos(a)*w);p=V(x,y,z)+d*q*V(1,.88,1)*k
        if any(j!=i and np.linalg.norm((p-V(X,Y,Z))/V(1,.88,1))<Q*1.02 for j,(X,Y,Z,Q) in enumerate(B)) or any(np.linalg.norm(p-o[0])<.18*q for o in out): continue
        out.append((p,d))
        if len(out)>=n: break
    return out
def petals(k,n,R,y,c,seed,s=.05):
    g=np.random.default_rng(seed)
    for i in range(n): a=g.uniform(0,TAU);r=R*math.sqrt(g.random()); k.add(leaf(s,s*.8,c,.1,.1,2,.3).rot('y',g.uniform(0,360)).at(r*math.sin(a),y+.004+g.uniform(0,.004),r*math.cos(a)),False)
@na('cherry-blossom','樱花树','Cherry Blossom Tree','盛开的樱花树，地上落着花瓣',themes=('自然','春季','古风'))
def _(k): trunk(k,1.5,.17,'#6a4a44',(.25,0),seed=6); [branch(k,(.2,1.25,0),p,.09,'#6a4a44') for p in((1.05,2.1,.2),(-.8,2.2,-.2),(.2,2.2,.9))]; crown(k,[(.2,2.85,0,.95),(1.05,2.4,.2,.70),(-.75,2.45,-.2,.76),(.25,2.35,.85,.64),(.1,2.45,-.85,.68),(-.35,3.1,.35,.55)],'#f3b6c8',30); petals(k,46,1.6,0,'#f6c6d4',7)
@na('maple-tree','枫树','Maple Tree','秋天的红枫，地上有落叶',themes=('自然','秋季'))
def _(k):
    trunk(k,1.6,.17,'#6a4a3a',(-.1,.1),seed=8); [branch(k,(0,1.35,0),p,.09,'#6a4a3a') for p in((.8,2.3,.2),(-.85,2.2,.1))]
    B=[(-.1,3.1,.1,.92),(.85,2.55,.2,.74),(-.9,2.5,.1,.76),(.05,2.45,.85,.68),(-.05,2.5,-.8,.70)]; [k.add(blob(r,('#d8582f','#e27a34','#c8432e','#e8963c','#d8582f')[i],40+i,(1,.88,1),.12,3.6,2).at(x,y,z),'crown') for i,(x,y,z,r) in enumerate(B)]; petals(k,26,1.4,0,'#d8582f',9,.08); petals(k,20,1.4,.002,'#e8963c',10,.08)
@na('willow-tree','柳树','Willow Tree','垂柳，枝条垂到水边',themes=('自然','古风'),q=.0011)
def _(k):
    trunk(k,1.9,.20,'#7a6248',(.15,0),seed=10); crown(k,[(.15,2.75,0,.95),(.75,2.5,.2,.6),(-.5,2.5,-.2,.65)],'#8fb84f',50); g=np.random.default_rng(3)
    for i in range(46):
        a=TAU*i/46+g.uniform(-.05,.05); R=g.uniform(.85,1.35); L=g.uniform(1.1,2.1); y=2.75-.25*(R-.8); c=('#8fb84f','#a3c860','#7ba545')[i%3]; o=V(.15,0,0); p=lambda r,h:o+V(r*math.sin(a),h,r*math.cos(a)); k.add(tube([p(R*.55,y+.35),p(R*.95,y+.1),p(R*1.05,y-L*.5),p(R*.98,y-L)],[.03,.05,.055,.008],c,5,9,flat=.35,normal=(math.sin(a),0,math.cos(a))),False)
def frond(L,c,seed=0,n=11,w=.30):
    """棕榈叶：中脉加两侧小叶"""
    ms=[tube([(0,0,0),(0,.16*L,.35*L),(0,.06*L,.72*L),(0,-.28*L,L)],[.020*L,.016*L,.010*L,.003*L],tone(c,.2),5,10)]; cs=CubicSpline([0,.36,.72,1],np.array([(0,0,0),(0,.16*L,.35*L),(0,.06*L,.72*L),(0,-.28*L,L)]))
    for i in range(n):
        t=.12+.86*i/(n-1); p=cs(t); q=w*L*(math.sin(PI*min(1,t*.85+.15))**.7)
        for s in(-1,1): ms.append(leaf(q,.075*L,tone(c,.06*(i%2)),.45,.25,3,.25).rot('y',s*(62-22*t)).at(*p))
    return join(ms)
def palm(k,H,lean,seed,nut=False):
    P=[(0,0,0),(lean*.15,H*.35,0),(lean*.5,H*.7,0),(lean,H,0)]; k.add(tube(P,[.19,.14,.12,.11,.10],'#a3825a',11,22,cols=['#a3825a','#94744e']),'trunk'); k.add(sph(.16,'#7f9a4a',12,8).at(lean,H+.02,0),False)
    for i in range(9): k.add(frond(1.55,('#5f9a4a','#6fa84f')[i%2]).rot('x',-18+22*(i%3)).rot('y',i*40+seed*7).at(lean,H+.08,0),'crown')
    if nut: [k.add(sph(.12,'#8a5a34',12,8,(1,1.1,1)).at(lean+.19*math.sin(a),H-.10,.19*math.cos(a)),False) for a in(.5,2.4,4.2)]
@na('palm-tree','棕榈树','Palm Tree','海边棕榈树',themes=('自然','海滩'),q=.0011)
def _(k): palm(k,3.6,.55,1)
@na('coconut-palm','椰子树','Coconut Palm','弯腰的椰子树，挂着椰子',themes=('自然','海滩'),q=.0011)
def _(k): palm(k,3.0,1.15,2,True); k.add(blob(.7,'#ecd9a4',4,(1,.16,1),.08,2,1),False)
@na('bamboo-clump','竹丛','Bamboo Clump','一小片竹子',themes=('自然','古风'),q=.0011)
def _(k):
    g=np.random.default_rng(12)
    for i in range(11):
        a=g.uniform(0,TAU);R=.55*math.sqrt(g.random());x,z=R*math.sin(a),R*math.cos(a);H=g.uniform(2.6,4.0);r=g.uniform(.030,.042);c=('#7fa84a','#8fb654','#6f9a44')[i%3];lx,lz=x*.5,z*.5;m=int(H/.36)
        for j in range(m): t0,t1=j/m,(j+1)/m; p=lambda t:(x+lx*t*t,H*t,z+lz*t*t); k.add(tube([p(t0),p(t1)],[r*(1.0-.45*t0),r*(1-.45*t1)],c,8,2),'b' if j<m*.8 else False); k.add(torus(r*(1.04-.45*t1),r*.18,tone(c,.3),8,5).at(*p(t1)),False)
        for j in range(8): t=g.uniform(.5,1);p=V(x+lx*t*t,H*t,z+lz*t*t); [k.add(leaf(.30,.045,('#6f9f45','#86b352')[q%2],.55,.1,4).rot('x',g.uniform(-25,15)).rot('y',g.uniform(0,360)).at(*p),False) for q in range(2)]
@na('apple-tree','苹果树','Apple Tree','结满红苹果的果树',themes=('自然','农场'))
def _(k):
    trunk(k,1.2,.14,seed=13); [branch(k,(0,1.0,0),p,.07) for p in((.6,1.8,.1),(-.6,1.75,0))]; B=[(0,2.25,0,.85),(.68,1.9,.2,.60),(-.68,1.88,-.15,.62),(.05,1.85,.65,.55),(0,1.85,-.65,.58)]; crown(k,B,'#5f9f45',60); [k.add(sph(.075,'#d8382f',10,7).at(*p),False) for p,d in surf(B,20,1,-.6,.7)]
@na('dead-tree','枯树','Dead Tree','光秃秃的枯树，适合荒野和墓地',themes=('自然','恐怖'))
def _(k):
    c='#6e6058'; trunk(k,1.7,.19,c,(.18,.05),seed=14,top=.6); g=np.random.default_rng(4)
    def br(p,d,L,r,n):
        p=V(*p);d=d/np.linalg.norm(d); q=p+d*L*.5+V(g.uniform(-.1,.1)*L,.04*L,g.uniform(-.1,.1)*L);e=p+d*L+V(0,.10*L,0); k.add(tube([p,q,e],[r,r*.75,r*.42],c,7,8),'crown' if n>1 else False)
        if n: [br(p+(e-p)*t,d+V(*g.uniform(-.9,.9,3))*V(1,.55,1)+V(0,.25,0),L*g.uniform(.5,.7),r*.5,n-1) for t in(.5,.78,.98)]
    [br((.13,1.45,.04),V(math.sin(a),.75,math.cos(a)),1.05,.095,2) for a in(.6,2.6,4.6)]; br((.17,1.65,.05),V(.1,1,0),.95,.10,2)
@na('ginkgo-tree','银杏树','Ginkgo Tree','金黄的银杏',themes=('自然','秋季'))
def _(k): trunk(k,1.8,.17,'#7a6450',seed=15); crown(k,[(0,4.1,0,.68),(0,3.3,0,.98),(.55,2.55,.2,.76),(-.55,2.55,-.1,.80),(.05,2.5,.6,.70),(0,2.5,-.6,.72)],'#e8bd3a',70); petals(k,50,1.4,0,'#f0cc52',16,.06)
@na('cypress-tree','柏树','Cypress Tree','细长的地中海柏树')
def _(k): trunk(k,.5,.10,roots=4,seed=16); k.add(lathe([(.10,.32),(.40,.55),(.50,1.1),(.46,1.9),(.34,2.8),(.17,3.6),(0,4.1)],'#3f7a4a',18).warp(lambda v:v*np.c_[(1+.10*noise(v,7,3)),np.ones(len(v)),(1+.10*noise(v,7,3))]),'crown'); [k.add(blob(.2,'#4a8a55',i+80,(1,1.5,1),.12,3,1).at(.36*math.sin(a),y,.36*math.cos(a)),False) for i,(a,y) in enumerate(((.3,.8),(1.9,1.1),(3.4,.9),(5.0,1.4),(1.0,1.9),(2.7,2.3),(4.3,2.1)))]
@na('giant-mushroom','巨型蘑菇','Giant Mushroom','童话森林的红伞大蘑菇',themes=('自然','童话'))
def _(k):
    k.add(lathe([(.30,0),(.27,.15),(.20,.6),(.19,1.1),(.24,1.5)],'#f1e6d2',18).warp(lambda v:v+np.c_[.12*np.sin(v[:,1]*1.6),0*v[:,1],0*v[:,1]]),'s'); C=lathe([(.24,1.42),(.95,1.36),(1.02,1.45),(.92,1.75),(.65,2.02),(.30,2.16),(0,2.20)],'#d8402f',28,['#f3dfc2','#f3dfc2']+['#d8402f']*4).at(.08,0,0); k.add(C,'c')
    k.add(lathe([(.20,1.05),(.34,.98),(.33,1.02),(.20,1.12)],'#f8efe0',18).at(.11,0,0),False)
    for a,t,r in((.2,.5,.15),(1.5,.62,.12),(2.7,.45,.16),(3.9,.66,.11),(5.1,.5,.14),(0.9,.88,.10),(3.2,.90,.13),(0,.08,.15)): R=np.interp(t,[0,.3,.6,.85,1],[.10,.50,.82,.97,1.0]);y=np.interp(R,[0,.30,.65,.92,1.02],[2.20,2.16,2.02,1.75,1.45]); n=V(math.sin(a)*R,.55*(1.1-R)+.12,math.cos(a)*R); k.add(orient(sph(r,'#fbf3e6',12,6,(1,.22,1)),n).at(.08+R*math.sin(a),y,R*math.cos(a)),False)
    [k.add(join([lathe([(.05,0),(.035,.12),(.04,.2)],'#f1e6d2',10),lathe([(.04,.18),(.13,.18),(.10,.27),(0,.32)],'#d8402f',14)]).sc(s).at(x,0,z),False) for x,z,s in((.5,.2,1),(-.42,.3,.8),(.35,-.42,1.2))]
@na('tree-stump','树桩','Tree Stump','带年轮的树桩，长着小蘑菇')
def _(k):
    k.add(lathe([(.42,0),(.33,.10),(.29,.25),(.285,.40),(.27,.415)],BK,16).warp(lambda v:v*np.c_[1+.05*noise(v,9,2),np.ones(len(v)),1+.05*noise(v,9,2)]),'s'); [k.add(cyl(r,.004,c,n=18,b=0).at(0,.414+i*.003,0),False) for i,(r,c) in enumerate(((.26,'#d9b27a'),(.20,'#c0965c'),(.175,'#d9b27a'),(.115,'#c0965c'),(.09,'#d9b27a'),(.035,'#c0965c')))]
    for i in range(5): a=TAU*i/5+.4; k.add(tube([(.2*math.sin(a),.16,.2*math.cos(a)),(.42*math.sin(a),.05,.42*math.cos(a)),(.62*math.sin(a),-.02,.62*math.cos(a))],[.10,.075,.02],BK,8,8),False)
    [k.add(join([cyl(.014,.06,'#f1e6d2',n=8),lathe([(.012,.05),(.045,.052),(.035,.085),(0,.10)],'#d98a4a',12)]).sc(s).at(x,y,z),False) for x,y,z,s in((.33,.02,.22,1.2),(.40,.01,.14,.8),(.25,.02,.33,.7))]; k.add(blob(.10,GL,5,(1,.5,1),.1,3,1).at(-.24,.30,.16),False)
@na('fallen-log','倒木','Fallen Log','横倒的空心原木，长着青苔')
def _(k):
    f=lambda v:v+np.c_[.015*noise(v,8,1),.015*noise(v,8,2),0*v[:,0]]; k.add(join([lathe([(.20,-.75),(.235,-.70),(.225,.0),(.235,.70),(.20,.75)],BK,16),lathe([(.15,.752),(.14,.35)],'#4a382c',14).flip(),lathe([(.15,-.752),(.14,-.35)],'#4a382c',14)]).warp(f).rot('z',90).at(0,.215,0)); [k.add(torus(.178,.022,'#d9b27a',18,6,.6).rot('z',90).at(s*.752,.215,0),False) for s in(-1,1)]; [k.add(blob(r,GL,i,(1.4,.35,1),.12,3,1).at(x,.42,z),False) for i,(x,z,r) in enumerate(((-.3,.02,.15),(.2,-.04,.11),(.48,.05,.08)))]; k.add(tube([(.1,.38,.05),(.14,.52,.12),(.16,.60,.13)],[.05,.04,.03],BK,8,6),False); [k.add(join([cyl(.012,.05,'#f1e6d2',n=8),lathe([(.01,.04),(.04,.042),(.03,.07),(0,.08)],'#e0b04f',12)]).at(x,.42,.09),False) for x in(-.05,.02)]
@na('sapling','树苗','Sapling','刚种下的小树苗，带土堆',themes=('自然','农场'))
def _(k): k.add(blob(.22,SO,2,(1,.42,1),.08,3,1).at(0,.02,0)); k.add(tube([(0,.05,0),(.015,.25,0),(0,.48,0)],[.014,.011,.007],BK,7,8),'t'); [k.add(leaf(L,.075,('#7fbb4f','#93cc5c')[i%2],.35,.15,4).rot('x',-28).rot('y',a).at(.008,y,0),False) for i,(a,y,L) in enumerate(((20,.22,.13),(200,.28,.14),(100,.34,.13),(290,.38,.12),(40,.43,.11),(170,.46,.10),(270,.48,.09)))]; k.add(cyl(.012,.55,WL,n=7).at(.07,0,-.02),'t'); k.add(torus(.045,.005,'#e8dcc0',12,5).sc(1,1,.35).at(.035,.30,-.01),False)
@na('bonsai','盆景','Bonsai','松树盆景，栽在浅陶盆里',themes=('自然','古风'))
def _(k):
    k.add(box(.40,.075,.26,'#4f6a78',.018).at(0,.02,0)); [k.add(box(.06,.03,.05,'#4f6a78').at(sx*.14,0,sz*.08),False) for sx in(-1,1) for sz in(-1,1)]; k.add(box(.35,.01,.21,SO,.004).at(0,.09,0),False); k.add(blob(.09,GL,2,(1.5,.35,1),.1,3,1).at(-.06,.10,.02),False)
    k.add(tube([(.03,.09,0),(-.05,.16,.01),(.05,.24,0),(-.02,.32,-.01),(.03,.40,0)],[.032,.026,.022,.016,.010],'#7a5a42',9,20),'t'); [k.add(tube([a,((a[0]+b[0])/2,(a[1]+b[1])/2+.01,(a[2]+b[2])/2),b],[.013,.010,.007],'#7a5a42',7,6),False) for a,b in(((.04,.23,0),(.17,.255,.03)),((-.04,.16,0),(-.17,.225,.0)),((-.015,.31,0),(-.10,.345,-.03)))]; [k.add(blob(r,('#3f7a4a','#4a8a55')[i%2],i+4,(1.25,.5,1),.13,4,2).at(x,y,z),'c') for i,(x,y,z,r) in enumerate(((.03,.42,0,.10),(.19,.275,.03,.085),(-.19,.245,0,.088),(-.12,.365,-.03,.07)))]
    k.add(rock(.035,SN,3).at(.12,.09,.06),False)
def grassb(k,n,R,h,cols,seed,w=.028,y=0,bend=.5):
    g=np.random.default_rng(seed)
    for i in range(n): a=g.uniform(0,TAU);r=R*math.sqrt(g.random());H=h*g.uniform(.65,1.05); k.add(leaf(H,w*g.uniform(.8,1.2),cols[i%len(cols)],bend*g.uniform(.5,1.2),.1,4,.7).rot('x',-90+g.uniform(8,34)).rot('y',math.degrees(a)+g.uniform(-40,40)).at(r*math.sin(a),y-.01,r*math.cos(a)),False if i else 'g')
@na('bush','灌木丛','Bush','圆润的绿色灌木')
def _(k): crown(k,[(0,.38,0,.45),(.38,.28,.08,.32),(-.36,.28,-.05,.34),(.06,.26,.32,.30),(-.05,.28,-.32,.31)],GR,90)
@na('flowering-bush','开花灌木','Flowering Bush','开满粉花的灌木')
def _(k):
    B=[(0,.40,0,.46),(.38,.30,.08,.33),(-.36,.30,-.05,.35),(.06,.27,.34,.31)]; crown(k,B,'#5a9350',95); [k.add(orient(flower(.042,('#f08aa8','#f7b6c8','#ffffff')[i%3],n=5),d).at(*p),False) for i,(p,d) in enumerate(surf(B,34,2,-.1,.98,1.05))]
def flower(r,c,cc='#f2c14e',n=6,cup=25,wd=.95,L=1.): return join([leaf(r*L,r*wd,c,-.1,.12,3,.25).rot('x',-cup).rot('y',i*360/n) for i in range(n)]+[sph(r*.34,cc,8,5,(1,.6,1)).at(0,r*.12,0)])
@na('hedge','树篱','Hedge','修剪整齐的方形树篱，可以拼接',themes=('自然','花园'))
def _(k):
    g=np.random.default_rng(3); m=box(1.5,.85,.45,GR,.06); k.add(m); 
    for i in range(70):
        f=g.integers(0,4); x,y,z=g.uniform(-.70,.70),g.uniform(.08,.80),g.uniform(-.18,.18); p,n=((x,y,.225),(0,0,1)) if f==0 else ((x,y,-.225),(0,0,-1)) if f==1 else ((x,.85,z),(0,1,0)) if f==2 else ((np.sign(x)*.75,y,z),(np.sign(x),0,0)); k.add(orient(blob(g.uniform(.05,.09),(GL,GR,GD2)[i%3],i,(1,.5,1),.15,3,1),V(*n)).at(*p),False)
@na('topiary','球形修剪树','Topiary Tree','三层球形修剪树，种在石盆里',themes=('自然','花园'))
def _(k): k.add(lathe([(.16,0),(.19,.02),(.15,.06),(.23,.30),(.26,.33),(.26,.38),(.21,.38),(.20,.34),(0,.34)],SN,20),'p'); k.add(cyl(.028,1.5,BK,n=9).at(0,.32,0),'t'); [k.add(blob(r,GR,i+7,(1,.95,1),.035,6,3).at(0,y,0)) for i,(y,r) in enumerate(((.72,.34),(1.28,.26),(1.72,.18)))]
@na('berry-bush','浆果丛','Berry Bush','结着蓝紫色浆果的矮丛，可采集',themes=('自然','拾取物'))
def _(k):
    B=[(0,.30,0,.36),(.28,.22,.08,.25),(-.27,.22,.0,.27),(.02,.20,.26,.24)]; crown(k,B,'#4f8a4a',100); g=np.random.default_rng(6); [k.add(sph(.022,('#5a4a9a','#7a5ab8')[j%2],8,5).at(*(p+V(*g.uniform(-.02,.02,3)))),False) for p,d in surf(B,24,6,-.3,.9,1.02) for j in range(3)]
@na('grass-tuft','草丛','Grass Tuft','一小簇青草')
def _(k): grassb(k,26,.10,.30,(GR,GL,'#6fae4f'),1)
@na('tall-grass','高草丛','Tall Grass','可以藏身的高草，带草穗',q=.0013)
def _(k):
    grassb(k,44,.24,.95,(GR,'#7fae4f','#6a9a45'),2,.045,bend=.4); g=np.random.default_rng(9)
    for i in range(7): a=g.uniform(0,TAU);r=.18*g.random();x,z=r*math.sin(a),r*math.cos(a);H=g.uniform(.9,1.15); k.add(tube([(x,0,z),(x*1.6,H*.6,z*1.6),(x*2.6,H,z*2.6)],.006,'#a9b85a',5,6),False); k.add(lathe([(.004,0),(.018,.04),(.014,.12),(0,.17)],'#d9c27a',7).at(x*2.6,H-.02,z*2.6),False)
@na('reeds','芦苇','Reeds','水边的香蒲芦苇',themes=('自然','水边'),q=.0013)
def _(k):
    grassb(k,24,.16,1.05,('#7fa04a','#94b25a'),4,.035,bend=.25); g=np.random.default_rng(5)
    for i in range(8): a=TAU*i/8+.3;r=.12*g.uniform(.3,1);x,z=r*math.sin(a),r*math.cos(a);H=g.uniform(1.0,1.5); k.add(tube([(x,0,z),(x*1.3,H,z*1.3)],.007,'#8a9a4a',5),False); k.add(lathe([(.004,0),(.024,.015),(.024,.16),(.004,.175)],'#7a4a2e',9).at(x*1.3,H-.12,z*1.3),False); k.add(cyl(.003,.09,'#c9b27a',n=5,b=0).at(x*1.3,H+.05,z*1.3),False)
@na('fern','蕨类','Fern','林下蕨类植物',q=.0013)
def _(k): [k.add(frond(.52 if i%2 else .62,('#5a9a4a','#6fae55')[i%2],n=10,w=.26).rot('x',-42 if i%2 else -18).rot('y',i*36).at(0,.02,0),'f' if i<6 else False) for i in range(10)]
def cact(k,H,r,arms,c='#5a9a5a',seed=0,hull='c'):
    rib=lambda v:v*np.c_[1+.07*np.cos(8*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.07*np.cos(8*np.arctan2(v[:,0],v[:,2]))]; k.add(lathe([(r*.85,0),(r,.10*H),(r,.85*H),(r*.8,.94*H),(r*.4,.99*H),(0,H)],c,32,None).warp(rib),hull)
    for s,y,o,h in arms: k.add(tube([(0,y,0),(s*(r+o*.6),y-.01,0),(s*(r+o),y+.10*H,0),(s*(r+o),y+h,0)],[r*.6,r*.62,r*.62,r*.55],c,12,18),hull+str(s)); k.add(sph(r*.55,c,12,8).at(s*(r+o),y+h,0),False)
    g=np.random.default_rng(seed)
    for i in range(int(26*H/1.2)): a=TAU*g.integers(0,8)/8; y=g.uniform(.1,.9)*H; [k.add(lathe([(.004,0),(0,.05)],'#f3ead0',4).rot('x',90+t).at(0,0,r*1.05).rot('y',math.degrees(a)+u).at(0,y,0),False) for t,u in((0,0),(-25,14),(-25,-14))]
@na('saguaro-cactus','巨人柱仙人掌','Saguaro Cactus','沙漠里的高大仙人掌，顶上开花',themes=('自然','沙漠'))
def _(k): cact(k,1.9,.16,((-1,.75,.18,.55),(1,1.0,.15,.42))); [k.add(flower(.07,'#f08a9a',n=6).at(x,y,0),False) for x,y in((0,1.90),(-.34,1.38),(.31,1.50))]
@na('barrel-cactus','金琥仙人球','Barrel Cactus','圆球形仙人掌',themes=('自然','沙漠'))
def _(k):
    r=.20; k.add(sph(r,'#6fa455',40,12,(1,.9,1)).warp(lambda v:v*np.c_[1+.06*np.cos(10*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.06*np.cos(10*np.arctan2(v[:,0],v[:,2]))]).at(0,.16,0))
    for i in range(10):
        for j in range(5): a=TAU*i/10;e=-.25+j*.36;n=V(math.sin(a)*math.cos(e),math.sin(e)*.9,math.cos(a)*math.cos(e)); [k.add(orient(lathe([(.003,0),(0,.042)],'#f0d98a',4),n+V(*q)).at(*(V(0,.16,0)+n*r*1.05)),False) for q in((0,0,0),(.4,.2,0),(-.4,.2,0))]
    [k.add(flower(.045,'#f2c14e','#e08a3a',7).at(.05*math.sin(a),.335,.05*math.cos(a)),False) for a in(0,2.1,4.2)]
def pot(k,r,h,c=TC,soil=True): k.add(lathe([(r*.68,0),(r*.72,h*.03),(r*.92,h*.78),(r*1.05,h*.78),(r*1.05,h),(r*.90,h),(r*.86,h*.86),(0,h*.86)],c,22,[c]*3+[tone(c,.1)]*2+[c]*2),'pot'); soil and k.add(cyl(r*.87,h*.03,SO,n=20,b=0).at(0,h*.86,0),False)
@na('flower-pot','陶花盆','Flower Pot','空的陶土花盆，已装土',themes=('自然','花园'))
def _(k): pot(k,.15,.24); k.add(cyl(.17,.02,tone(TC,-.1),n=22),'pot')
@na('potted-cactus','仙人掌盆栽','Potted Cactus','窗台上的小仙人掌',themes=('自然','日常'))
def _(k): pot(k,.055,.09,'#e8dcc8'); q=Item(); cact(q,.16,.030,((1,.07,.022,.05),(-1,.05,.02,.045)),seed=3); [k.add(m.at(0,.075,0),'c') for m in q.p[:5]]; k.add(flower(.022,'#f08a9a').at(0,.236,0),False)
@na('succulent-pot','多肉盆栽','Succulent Pot','莲座状多肉植物',themes=('自然','日常'))
def _(k):
    pot(k,.065,.075,'#6f9ac0')
    for j,(n,L,t,y) in enumerate(((9,.075,-12,.068),(8,.062,-32,.074),(6,.048,-54,.080),(4,.032,-72,.084))): [k.add(sph(1,('#8fc09a','#9fcfa8','#b4dcb0','#cfe8c0')[j],10,6,(L*.26,L*.13,L*.5)).at(0,0,L*.5).rot('x',t).rot('y',i*360/n+j*18).at(0,y,0),'s' if i==0 else False) for i in range(n)]
@na('monstera-pot','龟背竹盆栽','Monstera Pot','客厅大型绿植',themes=('自然','日常'))
def _(k):
    pot(k,.17,.30,'#efe9dc')
    def mon(L,c):
        o=[(0,0),(.16,.04)];[o.extend([(.44*math.sin(PI*(t+.12)),t),(.18*math.sin(PI*(t+.12))+.03,t+.055)]) for t in(.16,.33,.50,.66)]; o+=[(.10,.88),(0,1)]; p=o+[(-x,y) for x,y in o[-2:0:-1]]; return ext([(x*L,y*L) for x,y in p],.006,c,.0015).warp(lambda v:v+np.c_[0*v[:,0],0*v[:,0],-.35*(v[:,1]**2)/L+.12*abs(v[:,0])])
    for i,(a,t,h,L) in enumerate(((0,18,.50,.34),(72,32,.40,.32),(150,22,.58,.33),(215,34,.36,.30),(290,26,.48,.33),(35,46,.24,.26),(180,50,.22,.26))): e=V(h*math.sin(math.radians(t)),0,0); T=lambda m:m.rot('x',t).rot('y',a).at(0,.27,0); k.add(T(tube([(0,0,0),(0,h*.6,.01),(0,h,.03)],[.009,.007,.006],'#6f9a4f',6,6)),False); k.add(T(mon(L,('#3f8a50','#4f9a58')[i%2]).rot('x',62).at(0,h,.02)),'l' if i<4 else False)
@na('sunflower','向日葵','Sunflower','一株向日葵')
def _(k):
    k.add(tube([(0,0,0),(.02,.6,0),(0,1.25,.0),(0,1.36,.05)],[.022,.018,.015,.013],'#6f9a45',8,14),'s'); H=join([leaf(.13,.05,('#f2b92e','#f7cc4a')[i%2],.05,.1,4,.35).rot('y',i*22.5).at(0,(i%2)*.006,0).warp(lambda v,i=i:v+V(.075*math.sin(TAU*i/16),0,.075*math.cos(TAU*i/16))) for i in range(16)]+[lathe([(.095,-.012),(.098,.0),(.085,.018),(.05,.026),(0,.024)],'#6a4228',20),cyl(.055,.030,'#8a5a34',n=18)]); k.add(H.rot('x',72).at(0,1.36,.07),'h'); [k.add(leaf(.28,.17,GR,.45,.12,5).rot('x',-22).rot('y',a).at(.01,y,0),False) for a,y in((60,.45),(230,.62),(140,.85),(320,.98))]
@na('tulips','郁金香','Tulips','五支彩色郁金香')
def _(k):
    for i,(x,z,h,c) in enumerate(((0,0,.40,'#e0483f'),(.11,.05,.34,'#f2c14e'),(-.10,.06,.36,'#e88aa8'),(.05,-.10,.37,'#f3ece0'),(-.07,-.08,.31,'#8a5ab0'))): k.add(tube([(x,0,z),(x*1.15,h,z*1.15)],.007,'#6fa355',6),'s'); k.add(join([lathe([(.006,0),(.030,.018),(.036,.045),(.028,.075)],c,12)]+[leaf(.085,.050,tone(c,.08),-.02,.35,4,.4).rot('x',-86).rot('y',j*60).at(.028*math.sin(TAU*j/6),.012,.028*math.cos(TAU*j/6)) for j in range(6)]).at(x*1.15,h-.005,z*1.15),False); [k.add(leaf(h*.75,.045,('#5f9a50','#74ad5c')[j%2],.3,.25,5,.5).rot('x',-68).rot('y',a+i*50).at(x,0,z),False) for j,a in enumerate((0,170))]
@na('daisies','雏菊','Daisies','一片白色小雏菊')
def _(k):
    g=np.random.default_rng(7); grassb(k,18,.18,.12,(GR,GL),3,.022)
    for i in range(11): a=g.uniform(0,TAU);r=.20*math.sqrt(g.random());x,z=r*math.sin(a),r*math.cos(a);h=g.uniform(.12,.21); k.add(cyl(.003,h,'#6fa355',n=5,b=0).at(x,0,z),False); k.add(flower(.034,'#ffffff','#f2b92e',9,8,.42).rot('x',g.uniform(-5,28)).rot('y',g.uniform(-60,60)).at(x,h,z),False)
@na('lavender','薰衣草','Lavender','一丛薰衣草')
def _(k):
    g=np.random.default_rng(8); grassb(k,20,.10,.24,('#7fa07a','#8fb08a'),5,.016)
    for i in range(18): a=g.uniform(0,TAU);r=.11*math.sqrt(g.random());x,z=r*math.sin(a),r*math.cos(a);h=g.uniform(.34,.48);X,Z=x*2.0,z*2.0; k.add(tube([(x,0,z),(X,h,Z)],.0035,'#7fa07a',5),False); [k.add(sph(.016-.0018*j,('#8a6ac0','#a184d4')[j%2],8,5,(1,.85,1)).at(X,h+.017*j,Z),'l' if j==0 and i<9 else False) for j in range(6)]
@na('rose','玫瑰','Rose','单支红玫瑰',origin='base')
def _(k):
    k.add(tube([(0,0,0),(.01,.22,0),(0,.42,0)],[.006,.0055,.005],'#4f7f45',7,10)); [k.add(lathe([(.004,0),(0,.014)],'#6a8a4a',4).rot('x',80).rot('y',a).at(.005,y,0),False) for a,y in((0,.10),(140,.18),(250,.27),(60,.33))]; k.add(lathe([(0,.41),(.022,.422),(.034,.445),(.033,.47),(.022,.485),(0,.48)],'#a8202c',14),'f')
    for j,(n,r,y,t,L) in enumerate(((3,.010,.44,-88,.060),(4,.020,.432,-78,.060),(5,.026,.424,-62,.058))): [k.add(leaf(L,.056,('#8a1822','#b8242f','#d43a42')[j],-.18+.25*(j==2),.28,4,.45).rot('x',t).rot('y',i*360/n+j*31).at(r*.5*math.sin(TAU*i/n+j*.54),y,r*.5*math.cos(TAU*i/n+j*.54)),False) for i in range(n)]
    [k.add(leaf(.030,.012,'#5f8f4a',.6,.1,3).rot('y',i*72).at(0,.425,0),False) for i in range(5)]; [k.add(leaf(.09,.05,('#4f8a45','#5f9a52')[i],.35,.15,4).rot('x',-25).rot('y',a).at(.008,y,0),False) for i,(a,y) in enumerate(((70,.20),(250,.29)))]
@na('lotus','荷花','Lotus','水面上的荷花和荷叶',themes=('自然','水边','古风'))
def _(k):
    pad(k,0,0,.34,0); pad(k,.46,.22,.22,40); T=lambda m:m.at(.02,.05,.02)
    for j,(n,t,L) in enumerate(((8,-12,.19),(8,-34,.18),(6,-58,.16),(4,-74,.12))): [k.add(T(leaf(L,.085,('#f2a0b8','#f6b8ca','#f9ccd9','#fce0e8')[j],-.28,.22,5,.3).rot('x',t).rot('y',i*360/n+j*22)),'f' if i==0 else False) for i in range(n)]
    k.add(T(cyl(.028,.05,'#e8c84a',n=12,r2=.034)),False)
def pad(k,x,z,R,a): p=[(0,0)]+[(R*math.cos(t),R*math.sin(t)) for t in np.linspace(.18,TAU-.18,26)]; k.add(ext(p,.014,'#5f9f55',.004).rot('x',-90).rot('y',a).at(x,.010,z)); [k.add(box(.006,.003,R*.82,tone('#5f9f55',.25),0).at(0,.0165,R*.44).rot('y',b+a).at(x,0,z),False) for b in range(120,421,50)]
@na('lily-pads','睡莲叶','Lily Pads','漂在水面的睡莲叶，青蛙落脚用',themes=('自然','水边'))
def _(k): pad(k,0,0,.30,20); pad(k,.45,.12,.22,150); pad(k,.12,-.44,.18,260); [k.add(leaf(.09,.045,('#ffffff','#f3e6f0')[j%2],-.2,.2,4,.3).rot('x',-30-22*(j%2)).rot('y',j*36).at(.12,.022,-.44),False) for j in range(10)]; k.add(sph(.016,'#f2c14e',8,5).at(.12,.04,-.44),False)
@na('mushroom-cluster','蘑菇簇','Mushroom Cluster','一簇林间蘑菇，可采集',themes=('自然','拾取物'))
def _(k): [k.add(join([lathe([(.022,0),(.016,.03),(.015,.09)],'#f3e9d6',10),lathe([(.014,.085),(.058,.078),(.062,.088),(.045,.120),(.018,.136),(0,.138)],c,16,['#e8d8bc']*2+[c]*3)]).sc(s).rot('z',t).at(x,0,z),'m' if i<3 else False) for i,(x,z,s,t,c) in enumerate(((0,0,1.25,3,'#c86a3f'),(.09,.03,.9,-9,'#d98a4a'),(-.08,.04,.8,10,'#c86a3f'),(.03,.09,.62,-4,'#d98a4a'),(-.03,-.08,.7,6,'#d98a4a')))]; grassb(k,8,.12,.10,(GR,GL),6,.018)
def rk(k,L,c=SN,s0=0,hull=None): [k.add(rock(r,tone(c,(0,.06,-.05)[i%3]),s0+i,(sx,sy,sz)).rot('y',i*47).at(x,-.03*r,z),hull) for i,(x,z,r,sx,sy,sz) in enumerate(L)]
@na('boulder','大石头','Boulder','半人高的大石头，长着青苔')
def _(k): rk(k,[(0,0,.62,1.1,.85,.95),(.62,.22,.28,1,.8,1),(-.55,.30,.20,1,.7,1)]); [k.add(blob(r,GL,i,(1.3,.25,1),.12,3,1).at(x,y,z),False) for i,(x,y,z,r) in enumerate(((.02,.74,-.02,.24),(-.28,.66,.16,.13)))]; grassb(k,7,.10,.18,(GR,GL),8,.02); 
@na('rock-pile','碎石堆','Rock Pile','一堆小石块')
def _(k): rk(k,[(0,0,.20,1,.8,1),(.22,.05,.15,1,.8,1),(-.20,.08,.16,1,.75,1),(.05,.22,.13,1,.8,1),(-.06,-.20,.15,1,.8,1),(.28,-.16,.09,1,.8,1),(-.30,-.10,.08,1,.8,1)],s0=20,hull='r'); k.add(rock(.13,tone(SN,.08),40).at(.02,.20,.0),'r')
@na('stepping-stones','汀步石','Stepping Stones','五块铺路石板',themes=('自然','花园'))
def _(k):
    g=np.random.default_rng(2)
    for i in range(5): p=[((.24+.05*g.random())*math.cos(t),(.20+.04*g.random())*math.sin(t)) for t in np.arange(9)*TAU/9]; k.add(ext(p,.06,tone(SN,g.uniform(-.1,.1)),.012).rot('x',-90).rot('y',g.uniform(0,90)).at(.10*(-1)**i,.03,-1.16+i*.58))
@na('rock-pillar','岩柱','Rock Pillar','峡谷里的层叠岩柱',themes=('自然','沙漠'))
def _(k):
    y=0;g=np.random.default_rng(4)
    for i,(r,h) in enumerate(((.95,.5),(.78,.55),(.70,.5),(.55,.6),(.62,.42),(.42,.35))): k.add(lathe([(r*.95,0),(r*1.03,h*.25),(r*.98,h*.8),(r*.86,h)],('#c9824f','#b86f42','#d89560')[i%3],9).warp(lambda v,i=i:v*np.c_[1+.10*noise(v,4,i),np.ones(len(v)),1+.10*noise(v,4,i+9)]).rot('y',i*23).at(g.uniform(-.06,.06),y,g.uniform(-.06,.06))); y+=h*.97
    rk(k,[(1.05,.3,.22,1,.8,1),(-.9,.5,.18,1,.8,1)],'#b86f42',50,False)
@na('crystal-cluster','水晶簇','Crystal Cluster','发光的紫色水晶簇',themes=('奇幻','自然'))
def _(k): rk(k,[(0,0,.30,1.2,.45,1)],'#6a6478',60); [k.add(crystal(r,h,c).rot('x',t).rot('y',a).at(.08*math.sin(math.radians(a))*(t>5),.10,.08*math.cos(math.radians(a))*(t>5)),'c') for a,t,r,h,c in((0,0,.085,.62,'e#a06ae8'),(40,24,.06,.42,'e#b88af2'),(130,28,.065,.45,'e#8a5ad8'),(215,22,.055,.38,'e#b88af2'),(300,32,.06,.40,'e#a06ae8'),(85,45,.04,.25,'e#cfa8f8'),(260,50,.042,.26,'e#8a5ad8'))]
def ore(k,c,seed):
    k.add(rock(.42,'#7d7a80',seed,(1.1,.9,1),30)); k.add(rock(.22,'#8a878e',seed+1).at(.40,0,.16)); g=np.random.default_rng(seed); H=ConvexHull(k.p[0].v); 
    pts=[]; 
    for s,e in zip(H.simplices,H.equations):
        if e[1]<-.3: continue
        A=k.p[0].v[s]; ar=np.linalg.norm(np.cross(A[1]-A[0],A[2]-A[0]))/2
        for _ in range(max(1,int(ar/.018))): pts.append((g.dirichlet((1.5,1.5,1.5))@A,e[:3]))
    for i,(p,n) in enumerate(pts): k.add(orient(rock(g.uniform(.035,.065),c,seed+i,(1,.9,1),12,False),n).at(*p),False)
@na('gold-ore','金矿石','Gold Ore','可开采的金矿石',themes=('自然','矿洞','拾取物'))
def _(k): ore(k,'#f0be3a',70)
@na('iron-ore','铁矿石','Iron Ore','可开采的铁矿石',themes=('自然','矿洞','拾取物'))
def _(k): ore(k,'#d08a62',80)
@na('ice-rock','冰块','Ice Rock','半透明的尖冰块',themes=('自然','冬季'))
def _(k): [k.add(crystal(r,h,c,5).rot('x',t).rot('y',a),'i') for a,t,r,h,c in((0,3,.24,1.05,'#bfe6f2'),(70,18,.17,.70,'#d6f0f7'),(190,20,.19,.78,'#a9d9ea'),(300,16,.15,.60,'#d6f0f7'))]; k.add(blob(.48,'#f2f8fb',3,(1,.22,1),.08,2,1),False)
@na('coral','珊瑚','Coral','海底的彩色珊瑚',themes=('自然','海底'))
def _(k):
    g=np.random.default_rng(6); rk(k,[(0,0,.26,1.3,.4,1)],'#a89a8a',90)
    def br(p,d,L,r,n,c):
        p=V(*p);d=d/np.linalg.norm(d);e=p+d*L; k.add(tube([p,(p+e)/2+V(*g.uniform(-.02,.02,3)),e],[r,r*.9,r*.8],c,8,6),'c' if n>1 else False); k.add(sph(r*.85,tone(c,.25),8,6).at(*e),False)
        if n: [br(e,d+V(g.uniform(-.8,.8),g.uniform(.1,.5),g.uniform(-.5,.5)),L*.75,r*.78,n-1,c) for _ in range(2)]
    br((0,.06,0),V(-.1,1,0),.17,.035,3,'#f07a6a'); br((.20,.05,.08),V(.4,1,.2),.12,.026,2,'#f2b04a'); [k.add(lathe([(.02,0),(.035,h*.7),(.045,h),(.03,h),(.02,h*.7),(0,h*.6)],'#b07ac8',12).at(x,.05,z),False) for x,z,h in((-.22,.10,.17),(-.29,.03,.12),(-.18,.19,.10))]
@na('seashell','贝壳和海星','Seashell and Starfish','沙滩上的贝壳、海螺和海星',themes=('自然','海滩','拾取物'))
def _(k):
    n=9;v=[(0,0,0)];f=[];cc=[]; k.add(blob(.26,'#ecd9a4',2,(1,.16,1),.06,2,1),'s')
    p=[(0,0)]+[(.075*math.cos(t)*(1 if i%2 else .93),.012+.082*math.sin(t)*(1 if i%2 else .93)) for i,t in enumerate(np.linspace(.15,PI-.15,15))]; k.add(ext(p,.022,'#f3c0b0',.008).warp(lambda v:v+np.c_[0*v[:,0],0*v[:,0],-3.2*(v[:,1]-.04)**2]).rot('x',-62).at(-.09,.045,.06),False); st5=[((.075 if i%2==0 else .032)*math.sin(TAU*i/10),(.075 if i%2==0 else .032)*math.cos(TAU*i/10)) for i in range(10)][::-1]; k.add(ext(st5,.024,'#e8853f',.010).rot('x',-86).at(.09,.055,.05),False); [k.add(sph(.005,'#f7c07a',6,4).at(.09+.03*math.sin(a),.069,.05+.03*math.cos(a)),False) for a in np.arange(5)*TAU/5]
    k.add(join([lathe([(0,0),(.034-.006*i,.010),(.034-.006*i,.020),(.026-.006*i,.026)],('#e8d0b0','#d9b08a')[i%2],14).at(0,i*.017,0) for i in range(5)]+[lathe([(.006,.09),(0,.112)],'#d9b08a',8)]).rot('z',68).at(.05,.075,-.09),False)
def bedf(k,pts,y,seed,cols=('#e0483f','#f2c14e','#f3ece0','#e88aa8','#8a5ab0')):
    g=np.random.default_rng(seed)
    for i,(x,z) in enumerate(pts):
        h=g.uniform(.13,.21);c=cols[i%len(cols)]; k.add(cyl(.004,h,'#6fa355',n=5,b=0).at(x,y,z),False); k.add(flower(.050,c,'#f2b92e' if c!='#f2c14e' else '#c8703a',6,20).rot('x',g.uniform(-8,20)).rot('y',g.uniform(-70,70)).at(x,y+h,z),False); [k.add(leaf(.11,.032,(GR,GL)[j%2],.4,.1,3,.4).rot('x',-48).rot('y',g.uniform(0,360)).at(x,y,z),False) for j in range(3)]
def rpts(n,R,seed,r0=0): g=np.random.default_rng(seed); return [((r:=math.sqrt(g.uniform((r0/R)**2,1))*R)*math.sin(a:=2.39996*i),r*math.cos(a)) for i in range(n)]
FB=dict(themes=('自然','花园','城市'))
@na('round-flower-bed','圆形花坛','Round Flower Bed','石砌圆花坛，中间一棵小树',**FB)
def _(k):
    n=16; [k.add(box(.39,.36,.20,tone(SN,(-.06,.05)[i%2]),.025).at(0,0,.98).rot('y',360*i/n),'r' if 0 else f'{i%8}') for i in range(n)]; [k.add(box(.44,.06,.28,tone(SN,.12),.018).at(0,.34,.98).rot('y',360*(i+.5)/n),False) for i in range(n)]; k.add(cyl(.93,.30,SO,n=24,b=.02),'soil'); q=Item(); trunk(q,.75,.06,roots=0); crown(q,[(0,1.15,0,.42),(.2,.95,.1,.26),(-.2,.97,0,.27)],GR,3); [k.add(m.at(0,.26,0),'tree') for m in q.p]; bedf(k,rpts(30,.80,1,.28),.30,2)
@na('square-flower-bed','方形花坛','Square Flower Bed','砖砌长方形花坛，三排花',**FB)
def _(k):
    c='#b5614a'; g=np.random.default_rng(3); W,D=1.6,.8
    for r in range(3):
        for s in(-1,1):
            off=.10 if r%2 else 0; [k.add(box(.19,.095,.10,tone(c,g.uniform(-.12,.10)),.010).at(-W/2+.10+i*.2+off*(i<7),r*.10,s*(D/2-.05)),f'z{s}') for i in range(8)]; [k.add(box(.10,.095,.19,tone(c,g.uniform(-.12,.10)),.010).at(s*(W/2-.05),r*.10,-D/2+.2+i*.2),f'x{s}') for i in range(3)]
    [k.add(box(W+.06,.04,.14,'#d9cfbd',.010).at(0,.30,s*(D/2-.05)),False) for s in(-1,1)]; [k.add(box(.14,.04,D-.18,'#d9cfbd',.010).at(s*(W/2-.05),.30,0),False) for s in(-1,1)]; k.add(box(W-.2,.27,D-.2,SO,.01),'soil'); bedf(k,[(-.58+i*.165,-.20+j*.20) for j in range(3) for i in range(8)],.27,4,('#e0483f','#f2c14e','#e88aa8'))
@na('planter-box','木花箱','Planter Box','街边木制长花箱，种着灌木和花',**FB)
def _(k): [k.add(box(1.20,.13,.03,WL if i%2 else tone(WL,-.08),.006).at(0,.05+i*.14,s*.20),f'{s}') for i in range(3) for s in(-1,1)]; [k.add(box(.03,.42,.37,WL,.006).at(s*.585,.05,0)) for s in(-1,1)]; [k.add(box(.06,.50,.06,WD,.010).at(sx*.59,0,sz*.20),False) for sx in(-1,1) for sz in(-1,1)]; k.add(box(1.14,.36,.36,SO,.01).at(0,.05,0),'soil'); [k.add(blob(r,(GR,'#6fae4f')[i%2],i+3,(1,.85,1),.1,3.4,2).at(x,.50,0),'b') for i,(x,r) in enumerate(((-.40,.19),(0,.22),(.40,.19)))]; bedf(k,[(-.55+.1*i,.12*(1 if i%2 else -1)) for i in range(12)],.41,6)
@na('window-box','窗台花箱','Window Box','挂在窗下的花箱，垂着花',origin='wall',**FB)
def _(k):
    k.add(box(.80,.18,.20,'#5a7f9a',.012).at(0,0,0)); k.add(box(.84,.03,.23,tone('#5a7f9a',.2),.008).at(0,.165,0),False); [k.add(ext([(0,0),(.10,0),(0,-.10)],.02,SD,.003).rot('y',-90).at(s*.3,0,-.10),False) for s in(-1,1)]; k.add(box(.74,.02,.15,SO,0).at(0,.18,0),False); bedf(k,[(-.34+.068*i,.045*(1 if i%2 else -1)) for i in range(11)],.18,8,('#e0483f','#f3ece0','#e88aa8')); g=np.random.default_rng(2)
    for x,L in((-.30,.16),(-.14,.07),(.06,.13),(.22,.05),(.33,.18)): k.add(tube([(x,.19,.09),(x,.20,.13),(x+g.uniform(-.03,.03),.02-L*.4,.145),(x+g.uniform(-.05,.05),-L,.14)],.005,GR,5,10),False); [k.add(leaf(.055,.035,(GR,GL)[j%2],.2,.1,3,.3).rot('x',30).rot('y',g.uniform(-70,70)).at(x+g.uniform(-.02,.02),.13-(L+.1)*j/6,.145),False) for j in range(7)]
@na('vegetable-patch','菜地','Vegetable Patch','一畦菜地，种着三排青菜',themes=('自然','农场'))
def _(k):
    for i in range(3):
        z=-.55+i*.55; k.add(box(1.9,.18,.42,SO,.07).at(0,0,z)); 
        for j in range(6): x=-.78+j*.31; [k.add(leaf(.17 if a%2 else .13,.10,('#7fbb4f','#93cc5c','#6fae4f')[a%3],.25,.25,4,.35).rot('x',-32 if a%2 else -58).rot('y',a*51).at(x,.17,z),False) for a in range(7)]
@na('grass-tile','草坪块','Grass Tile','1 米见方的草坪，可以拼接',themes=('自然','地面'))
def _(k):
    k.add(box(1.0,.10,1.0,SO,.0)); k.add(box(1.0,.03,1.0,'#6fae4f',.0).at(0,.10,0)); g=np.random.default_rng(3)
    for i in range(26): x,z=g.uniform(-.44,.44,2); [k.add(leaf(g.uniform(.05,.09),.014,(GR,GL)[j%2],.4,.1,3,.7).rot('x',-65).rot('y',g.uniform(0,360)).at(x,.128,z),False) for j in range(3)]
    [k.add(flower(.022,'#ffffff',n=6).at(x,.15,z),False) for x,z in((.2,.3),(-.3,.1),(-.05,-.33))]
@na('ivy-wall','常春藤','Climbing Ivy','贴墙攀爬的常春藤，可贴在墙面',origin='wall',themes=('自然','花园'),q=.0013)
def _(k):
    g=np.random.default_rng(11)
    for q in range(5):
        x=-.35+q*.17;P=[(x,0,.01)]; [P.append((P[-1][0]+g.uniform(-.09,.09),P[-1][1]+g.uniform(.20,.30),.012)) for _ in range(5)]; k.add(tube(P,[.010,.004],'#6a5a3a',5,20),False); cs=CubicSpline(np.linspace(0,1,6),np.array(P))
        for i in range(24): t=g.uniform(0,1);p=cs(t); k.add(leaf(g.uniform(.07,.12),g.uniform(.06,.10),(GR,GD2,GL)[i%3],.15,.12,3,.45).rot('x',g.uniform(20,75)).rot('z',g.uniform(-60,60)).at(p[0]+g.uniform(-.06,.06),p[1]+g.uniform(-.04,.04),.02+g.uniform(0,.025)),'l')
