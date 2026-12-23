"""地块套装：六角战棋地块、2 m 方格地形、地牢墙地、科幻走廊、铁轨"""
from kit import *
from weapons import crystal
from furniture import flame
from plants import blob,grassb,tier,GR,GD2,GL,SO
from structures import drop,tiles,bricks,slab
from pickups import gem
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
WA,WA2,SD_,SN_,SG='#5fb4d8','#8fd0ea','#e6cc90','#f2f6fa','#9a948a'
def hx(id,zh,en,desc): return item(id,zh,en,'buildings',desc,themes=('地块','六角','战棋'),origin='floor',maxh=8,q=.0022,note='六角地块：平边朝左右，外接圆半径 1 m，相邻中心距 1.732 m；地表在 y=0')
def sq(tag,o='floor'): return lambda *a,**k:item(*a[:3],'buildings',a[3],**(dict(themes=('地块','模块',tag),origin=o,maxh=16,q=.0016)|k))
R3=math.sqrt(3)
def hexp(r,a0=PI/6): return [(r*math.cos(a0+TAU*i/6),r*math.sin(a0+TAU*i/6)) for i in range(6)]
def hexb(k,top,side=SO,h=.30,y=0):
    """六角底座，顶面在 y"""
    k.add(ext(hexp(.985),h-.07,side,0).rot('x',-90).at(0,y-.07-(h-.07)/2,0),'base'); k.add(ext(hexp(.985),.09,top,.02).rot('x',-90).at(0,y-.045,0),False)
def tree(x,z,s=1,c=GN,c2=None): return join([cyl(.035*s,.14*s,WD,n=6,b=0).at(x,0,z)]+[lathe([(r*s,y*s),(r*.35*s,(y+.17)*s),(0,(y+.24)*s)],(c,c2 or tone(c,.10))[i%2],7).at(x,0,z) for i,(r,y) in enumerate(((.17,.10),(.135,.23),(.09,.36)))])
def rnd(x,z,s,c): return join([cyl(.03*s,.16*s,WD,n=6,b=0).at(x,0,z),blob(.15*s,c,int(abs(x*31+z*17))%7,(1,.95,1),.10,7/s,2).at(x,.26*s,z)])
def hut(x,z,a,w=.24,c='#f0e2c4',r='#b5533f'): return join([box(w,.17,w*.85,c,.004),ext([(-w*.62,0),(w*.62,0),(0,w*.55)],w*1.05,r,.004).at(0,.165,0),box(w*.22,.10,.01,WD,0).at(0,0,w*.43)]).rot('y',a).at(x,0,z)
def mtn(x,z,r,h,c='#8a8f98',cap=SN_,sd=1): 
    m=lathe([(r,0),(r*.66,h*.36),(r*.34,h*.70),(0,h)],c,7); m.v=m.v*np.c_[1+.14*noise(m.v,3.5,sd),np.ones(len(m.v)),1+.14*noise(m.v,3.5,sd+4)]; t=lathe([(r*.36,h*.68),(r*.20,h*.86),(0,h*1.015)],cap,7) if cap else None; return join([m]+([t] if t else [])).at(x,0,z)
# 六角
@hx('hex-grass','六角草地','Hex Grass','草地六角地块')
def _(k): hexb(k,GR); grassb(k,16,.72,.10,(GL,GD2),3); k.add(rock(.06,'#a8a49c',2).at(.4,.02,-.35),False)
@hx('hex-forest','六角森林','Hex Forest','针叶林地块')
def _(k): hexb(k,'#5fa04a'); [k.add(tree(x,z,s,('#3f7f4a','#4a8f54')[i%2]),f't{i%3}' if i<3 else False) for i,(x,z,s) in enumerate(((0,.05,1.25),(.45,.2,1),(-.42,.25,1.05),(.25,-.42,1.1),(-.28,-.38,.95),(.05,.55,.9),(.62,-.2,.8),(-.65,-.08,.85)))]
@hx('hex-woods','六角阔叶林','Hex Woods','阔叶林地块')
def _(k): hexb(k,GR); [k.add(rnd(x,z,s,c),f't{i}' if i<3 else False) for i,(x,z,s,c) in enumerate(((0,0,1.5,GN),(.45,.25,1.2,'#7fb84e'),(-.42,.28,1.25,'#5fa04a'),(.28,-.45,1.3,'#5fa04a'),(-.35,-.38,1.1,'#7fb84e'),(.65,-.15,.9,GN)))]
@hx('hex-hills','六角丘陵','Hex Hills','起伏丘陵地块')
def _(k): hexb(k,GR); [k.add((lambda m:M(np.c_[m.v[:,0],np.maximum(m.v[:,1],-.01),m.v[:,2]],m.f,m.c))(blob(r,c,i,(1.2,.62,1),.04,3,2).at(x,-.02,z))) for i,(x,z,r,c) in enumerate(((-.25,-.15,.42,'#7fb84e'),(.32,.12,.36,GR),(-.05,.42,.26,'#8fc45a')))]; k.add(rnd(-.25,-.15,.7,GN).at(0,.22,0),False)
@hx('hex-mountain','六角雪山','Hex Mountain','雪山地块')
def _(k): hexb(k,'#8a9a7a'); [k.add(mtn(*a),f'm{i}') for i,a in enumerate(((0,-.10,.55,1.05,'#8a8f98',SN_,1),(.42,.22,.36,.62,'#7f848e',SN_,3),(-.42,.25,.34,.55,'#959aa2',SN_,5)))]
@hx('hex-desert','六角沙漠','Hex Desert','沙漠地块')
def _(k): hexb(k,SD_,'#b8945a'); [k.add((lambda m:M(np.c_[m.v[:,0],np.maximum(m.v[:,1],-.01),m.v[:,2]],m.f,m.c))(blob(r,'#ecd49a',i,(1.4,.35,.8),.04,3,2).at(x,-.02,z)),False) for i,(x,z,r) in enumerate(((-.3,-.3,.34),(.25,.28,.38)))]; k.add(join([tube([(.38,0,-.30),(.38,.42,-.30)],[.06,.05],'#5f9a5a',9),sph(.05,'#5f9a5a',9,6).at(.38,.42,-.30),tube([(.38,.18,-.30),(.52,.20,-.30),(.52,.33,-.30)],[.035,.035,.028],'#5f9a5a',7,8)]),'c')
@hx('hex-snow','六角雪原','Hex Snowfield','雪原地块')
def _(k): hexb(k,SN_,'#9ab0c4'); [k.add(join([tree(x,z,s,'#7fa8a0'),lathe([(.10*s,.40*s),(0,.62*s)],SN_,7).at(x,0,z)]),f't{i}') for i,(x,z,s) in enumerate(((-.3,.1,1.1),(.35,-.3,.95)))]; k.add(blob(.20,SN_,2,(1.3,.4,1),.05,4,2).at(.25,.0,.4),False)
@hx('hex-swamp','六角沼泽','Hex Swamp','沼泽地块')
def _(k): hexb(k,'#6a7a45','#4a4434'); [k.add(cyl(1,.012,'#7f9a5a',n=12,b=0).sc(r,1,r*.75).at(x,0,z),False) for x,z,r in((-.25,-.2,.38),(.3,.3,.32),(.4,-.4,.18))]; k.add(tube([(-.45,0,.30),(-.42,.32,.30),(-.50,.60,.28)],[.07,.05,.02],'#5a4a3e',7,8)); [k.add(tube([(-.43,.36,.30),(-.43+dx,.55,.30+dz)],[.03,.008],'#5a4a3e',5),False) for dx,dz in((.18,.05),(-.15,-.08))]; [k.add(cyl(.008,.24,'#8a9a4a',n=4).at(x,0,z),False) for x,z in((.05,.05),(.10,.0),(.0,.12),(.12,.10))]; [k.add(cyl(.018,.08,'#7a4a2c',n=6).at(x,.20,z),False) for x,z in((.05,.05),(.12,.10))]
@hx('hex-water','六角水面','Hex Water','海面地块')
def _(k): k.add(ext(hexp(.985),.23,'#c8a870',0).rot('x',-90).at(0,-.185,0),'base'); k.add(ext(hexp(.985),.05,WA,0).rot('x',-90).at(0,-.055,0),False); [k.add(tube([(x-.14,-.026,z),(x-.05,-.026,z-.04),(x+.05,-.026,z+.02),(x+.14,-.026,z-.02)],.010,WA2,4,10,flat=.3,normal=(0,1,0)),False) for x,z in((-.3,-.3),(.25,-.05),(-.15,.35),(.4,.45),(.3,-.55))]
@hx('hex-coast','六角海岸','Hex Coast','一半沙滩一半海的地块')
def _(k): k.add(ext(hexp(.985),.23,'#c8a870',0).rot('x',-90).at(0,-.185,0),'base'); k.add(ext(hexp(.985),.05,WA,0).rot('x',-90).at(0,-.055,0),False); P=hexp(.985); k.add(ext([P[0],P[1],P[2],(-.853,.05),(-.35,-.08),(.15,.10),(.5,-.02),(.853,.12)],.09,SD_,.015).rot('x',-90).at(0,-.045,0),False); k.add(ext([(.80,.42),(.0,.93),(-.80,.42),(-.4,.34),(.1,.46)],.06,GR,.01).rot('x',-90).at(0,-.025,0),False); k.add(rnd(-.15,-.62,.9,'#7fb84e'),'t'); [k.add(tube([(x-.14,-.026,z),(x,-.026,z-.03),(x+.14,-.026,z)],.010,WH,4,8,flat=.3,normal=(0,1,0)),False) for x,z in((-.4,.25),(.2,.18),(.05,.55))]
@hx('hex-village','六角村庄','Hex Village','小村庄地块')
def _(k): hexb(k,GR); [k.add(hut(x,z,a,w,c,r),f'h{i}') for i,(x,z,a,w,c,r) in enumerate(((-.32,-.25,20,.34,'#f0e2c4','#b5533f'),(.35,-.30,-25,.30,'#e8d0a8','#7a5a8a'),(.30,.35,-10,.32,'#f0e2c4','#4a7a9a'),(-.38,.35,35,.28,'#e8d0a8','#b5533f')))]; k.add(cyl(.17,.012,'#c9a872',n=12,b=0),False); k.add(join([cyl(.07,.09,SG,n=10,b=.005),cyl(.05,.092,WA,n=9,b=0)]),False); k.add(tree(.0,-.62,.8),False)
@hx('hex-castle','六角城堡','Hex Castle','城堡地块')
def _(k): hexb(k,GR); tw=lambda x,z,h,r=.12:join([cyl(r,h,'#a8a8b0',n=10,b=0).at(x,0,z),cyl(r*1.18,.06,'#b8b8c0',n=10,b=.005).at(x,h,z),lathe([(r*1.25,h+.06),(0,h+.32)],BL,10).at(x,0,z)]); [k.add(tw(x*.42,z*.42,.42),f't{x}{z}') for x in(-1,1) for z in(-1,1)]; [k.add(box(.84,.28,.10,'#a8a8b0',.004).at(0,0,.42).rot('y',a),f'w{a}') for a in(0,90,180,270)]; k.add(box(.38,.52,.38,'#b0b0b8',.006),'k'); k.add(tw(0,0,.80,.11),'k'); k.add(ext([(-.08,0),(.08,0),(.08,.11),(0,.18),(-.08,.11)],.12,WD,0).at(0,0,.42),False); k.add(join([cyl(.006,.22,IR,n=4).at(0,1.10,0),box(.12,.07,.006,RD,0).at(.06,1.23,0)]),False)
@hx('hex-farm','六角农田','Hex Farmland','麦田地块')
def _(k): hexb(k,'#a8824f'); [k.add(box(w,.05,.12,'#8a6238',.01).at(0,0,z),False) for z,w in((-.58,.72),(-.36,1.15),(-.14,1.5),(.14,1.5),(.36,1.15),(.58,.72))]; [k.add(lathe([(.02,.04),(.045,.14),(0,.24)],YL,5).at(x,0,z),False) for z,w in((-.58,.6),(-.36,1.0),(-.14,1.36)) for x in np.arange(-w/2,w/2+.01,.15)]; [k.add(blob(.05,'#7fce5a',i%5,(1,.8,1),.1,20,1).at(x,.07,z),False) for z,w in((.14,1.36),(.36,1.0),(.58,.6)) for i,x in enumerate(np.arange(-w/2,w/2+.01,.17))]
@hx('hex-mine','六角矿山','Hex Mine','矿洞地块')
def _(k): hexb(k,'#a09a7a'); k.add(mtn(0,-.22,.66,.85,'#8a7a6a',None,3),'m'); k.add(ext([(-.15,0),(.15,0),(.15,.20),(-.15,.20)],.30,'#1a1618',0).at(0,0,.22),False); k.add(join([box(.04,.24,.06,WD,.004).at(s*.17,0,.40) for s in(-1,1)]+[box(.42,.05,.06,WD,.004).at(0,.22,.40)]),False); [k.add(box(.015,.015,.5,IR,0).at(s*.07,.012,.62),False) for s in(-1,1)]; [k.add(box(.22,.012,.04,WD,0).at(0,0,.42+.12*i),False) for i in range(4)]; [k.add(gem(.045,c).rot('z',20).at(x,.04,z),False) for x,z,c in((.42,.40,'#5ac0f0'),(.52,.30,'#f0c040'),(-.45,.42,'#5ac0f0'))]
@hx('hex-tower','六角瞭望塔','Hex Watchtower','瞭望塔地块')
def _(k): hexb(k,GR); k.add(cyl(.42,.08,SG,n=12,b=.01)); k.add(lathe([(.24,.08),(.19,.75),(.27,.82),(.27,.98),(.22,.98),(.22,.90),(0,.90)],'#a8a8b0',12)); [k.add(box(.09,.08,.06,'#a8a8b0',0).at(0,.98,.245).rot('y',a),False) for a in range(0,360,60)]; k.add(box(.06,.12,.02,DK,0).at(0,.45,.215),False); k.add(flame(.05,.18).at(0,.92,0),False); k.add(tree(-.55,.35,.8),False)
@hx('hex-ruins','六角遗迹','Hex Ruins','断柱遗迹地块')
def _(k): hexb(k,'#8fae6a'); k.add(cyl(.55,.06,'#d8d2c0',n=16,b=.01)); [k.add(join([cyl(.065,h,'#e4dece',n=9,b=0),box(.16,.03,.16,'#e4dece',0)]).at(.40*math.sin(a),.05,.40*math.cos(a)),f'c{i}') for i,(a,h) in enumerate(((0,.55),(1.05,.25),(2.1,.60),(3.14,.60),(4.2,.18),(5.24,.42)))]; k.add(box(.52,.07,.13,'#e4dece',.005).rot('y',30).at(.17,.66,-.375),False); k.add(cyl(.06,.32,'#e4dece',n=9,base=False).rot('z',90).rot('y',35).at(.05,.12,.08),False); [k.add(blob(.08,GN,i,(1.4,.5,1),.14,12,1).at(x,.06,z),False) for i,(x,z) in enumerate(((.3,.1),(-.42,-.2),(-.1,.5)))]
@hx('hex-volcano','六角火山','Hex Volcano','火山地块')
def _(k): hexb(k,'#5a4a48','#3a3030'); m=lathe([(.72,0),(.48,.32),(.26,.68),(.17,.66),(.0,.56)],'#4a3e3e',9); m.v=m.v*np.c_[1+.10*noise(m.v,4,2),np.ones(len(m.v)),1+.10*noise(m.v,4,6)]; k.add(m); k.add(cyl(.18,.03,'e#ff7a2a',n=10,b=0).at(0,.585,0),False); [k.add(tube([(.20*math.sin(a),.66,.20*math.cos(a)),(.38*math.sin(a),.48,.38*math.cos(a)),(.62*math.sin(a),.18,.62*math.cos(a)),(.82*math.sin(a),.02,.82*math.cos(a))],[.035,.045,.045,.03],'e#ff8a2a',5,14,flat=.5),False) for a in(.4,2.6,4.6)]; [k.add(blob(r,'#7a7276',i,(1,.8,1),.08,8,1).at(x,y,0),False) for i,(x,y,r) in enumerate(((0,.82,.10),(.08,.98,.13),(-.03,1.15,.11)))]
def hpath(k,top,inner,w,ends,y,raised=False):
    for a,b in ends:
        pt=lambda i:(.853*math.cos(math.radians(i*60)),.853*math.sin(math.radians(i*60))); p,q=pt(a),pt(b); P=[p,(p[0]*.35,p[1]*.35),(q[0]*.35,q[1]*.35),q] if abs(a-b)!=3 else [p,(0,0),q]; cs=CubicSpline(np.linspace(0,1,len(P)),np.array(P)); N=14; L=[];Rr=[]
        for t in np.linspace(0,1,N): c=cs(t);d=cs(t,1);d=d/np.hypot(*d); n=np.array([-d[1],d[0]])*w/2; L.append(c+n);Rr.append(c-n)
        L[0]=np.array(p)+np.array([-p[1],p[0]])/.853*w/2*(-1);Rr[0]=np.array(p)-np.array([-p[1],p[0]])/.853*w/2*(-1); L[-1]=np.array(q)+np.array([-q[1],q[0]])/.853*w/2;Rr[-1]=np.array(q)-np.array([-q[1],q[0]])/.853*w/2
        v=[(x,y,-z) for x,z in L]+[(x,y,-z) for x,z in Rr]; f=[(i,N+i,N+i+1,i+1) for i in range(N-1)]; m=M(v,f,inner); nn=np.cross(m.v[f[0][1]]-m.v[f[0][0]],m.v[f[0][2]]-m.v[f[0][0]]); k.add(m if nn[1]>0 else m.flip(),False)
@hx('hex-road-straight','六角直路','Hex Road Straight','穿过草地的直路')
def _(k): hexb(k,GR); hpath(k,GR,'#a88a5a',.46,((0,3),),.004); hpath(k,GR,'#d8bd88',.36,((0,3),),.008); [k.add(rnd(x,z,.8,GN),False) for x,z in((-.2,-.55),(.3,.58))]
@hx('hex-road-curve','六角弯路','Hex Road Curve','草地上的弯路')
def _(k): hexb(k,GR); hpath(k,GR,'#a88a5a',.46,((0,2),),.004); hpath(k,GR,'#d8bd88',.36,((0,2),),.008); [k.add(rnd(x,z,.85,GN),False) for x,z in((-.35,.40),(.0,.62))]
@hx('hex-road-cross','六角岔路','Hex Road Junction','三岔路地块')
def _(k): hexb(k,GR); [hpath(k,GR,c,w,((0,2),(2,4),(4,0)),y+.0004*i) for i,(c,w,y) in enumerate((('#a88a5a',.46,.004),('#d8bd88',.36,.009)))]; k.add(join([cyl(.02,.36,WD,n=6),box(.20,.07,.02,WL,.003).at(.04,.25,.02)]).at(.48,0,-.42),False)
@hx('hex-river-straight','六角直河','Hex River Straight','直河道地块')
def _(k): hexb(k,GR); hpath(k,GR,'#c8b080',.50,((0,3),),.004); hpath(k,GR,WA,.38,((0,3),),.008); hpath(k,GR,WA2,.05,((0,3),),.011); [k.add(rock(.06,'#a8a49c',i).at(x,.02,z),False) for i,(x,z) in enumerate(((-.3,.30),(.35,-.30),(.1,.32)))]
@hx('hex-river-curve','六角弯河','Hex River Curve','弯河道地块')
def _(k): hexb(k,GR); hpath(k,GR,'#c8b080',.50,((0,2),),.004); hpath(k,GR,WA,.38,((0,2),),.008); hpath(k,GR,WA2,.05,((0,2),),.011); [k.add(tree(x,z,.8),False) for x,z in((-.45,.35),(-.1,.60))]
@hx('hex-bridge','六角桥','Hex Bridge','河上有桥的地块')
def _(k): hexb(k,GR); hpath(k,GR,'#c8b080',.50,((0,3),),.004); hpath(k,GR,WA,.38,((0,3),),.008); hpath(k,GR,'#d8bd88',.32,((1,4),),.012); T=lambda m:m.rot('y',30); A=np.linspace(-.42,.42,9); [k.add(T(box(.36,.03,.10,tone(WL,(-.06,.06)[i%2]),.003).rot('x',-math.degrees(math.atan(-.9*z))*.7).at(0,.10-.45*z*z,z)),'b') for i,z in enumerate(A)]; [k.add(T(tube([(s*.19,.10-.45*z*z+.12,z) for z in np.linspace(-.42,.42,5)],.016,WD,5,12)),False) for s in(-1,1)]; [k.add(T(cyl(.014,.14,WD,n=5).at(s*.19,.08-.45*z*z,z)),False) for s in(-1,1) for z in(-.4,0,.4)]
@hx('hex-port','六角港口','Hex Harbour','码头地块')
def _(k): k.add(ext(hexp(.985),.23,'#c8a870',0).rot('x',-90).at(0,-.185,0),'base'); k.add(ext(hexp(.985),.05,WA,0).rot('x',-90).at(0,-.055,0),False); P=hexp(.985); k.add(ext([P[0],P[1],P[2],(-.853,.15),(.853,.15)],.09,GR,.015).rot('x',-90).at(0,-.045,0),False); [k.add(box(.30,.025,.10,tone(WL,(-.06,.06)[i%2]),.003).at(.05,.01,-.10+.115*i),'d') for i in range(7)]; [k.add(cyl(.02,.24,WD,n=6).at(.05+s*.15,-.17,z),False) for s in(-1,1) for z in(.15,.58)]; k.add(hut(-.35,-.42,10,.36),'h'); k.add(join([cyl(.03,.32,WD,n=6),box(.03,.03,.28,WD,0).at(0,.29,.10)]).at(.42,0,-.25),False); k.add(join([sph(1,WD,12,6,(.09,.06,.19)).warp(lambda v:np.c_[v[:,0],np.minimum(v[:,1],.01),v[:,2]]),cyl(.008,.30,WD,n=5),M([(0,.29,0),(0,.05,.0),(0,.06,.16),(.004,.29,0),(.004,.05,0),(.004,.06,.16)],[(0,1,2),(5,4,3)],WH)]).at(-.42,0,.38),False)
# 2 m 方格地形
RV=dict()
def rgrid(k,cx,wfun):
    """带河道的 2 m 地块：河道低 0.12 m"""
    n=20; X=np.linspace(-1,1,n+1); H=np.zeros((n+1,n+1))
    for i,x in enumerate(X):
        for j,z in enumerate(X): d=cx(x,z); H[i,j]=0 if d>.46 else (-.22 if d<.34 else -.22*(1-(d-.34)/.12))
    v=[(x,H[i,j],z) for i,x in enumerate(X) for j,z in enumerate(X)]; f=[];c=[]
    for i in range(n):
        for j in range(n): a=i*(n+1)+j; f.append((a,a+1,a+n+2,a+n+1)); h=[H[i,j],H[i,j+1],H[i+1,j+1],H[i+1,j]]; c.append(GR if min(h)>-.001 else '#c8b080')
    k.add(M(v,f,c),False)
    for s in(-1,1): # 侧面
        for ax in(0,1):
            idx=[(n if s>0 else 0,j) if ax==0 else (j,n if s>0 else 0) for j in range(n+1)]; vv=[];ff=[]
            for i,j in idx: p=(X[i],H[i,j],X[j]); vv+=[p,(p[0],-.50,p[2])]
            ff=[(q*2,q*2+1,q*2+3,q*2+2) for q in range(n)]; m=M(vv,ff,SO); nn=np.cross(m.v[ff[0][1]]-m.v[ff[0][0]],m.v[ff[0][2]]-m.v[ff[0][0]]); ok=nn[0]*s>0 if ax==0 else nn[2]*s>0; k.add(m if ok else m.flip(),False)
    k.add(M([(-1,-.5,-1),(1,-.5,-1),(1,-.5,1),(-1,-.5,1)],[(0,1,2,3)],SO),False); w=[];wf=[]
    for i in range(n):
        for j in range(n):
            if min(cx((X[i]+X[i+1])/2,(X[j]+X[j+1])/2),9)<.42: b=len(w); w+=[(X[i],-.09,X[j]),(X[i],-.09,X[j+1]),(X[i+1],-.09,X[j+1]),(X[i+1],-.09,X[j])]; wf.append((b,b+1,b+2,b+3))
    k.add(M(w,wf,WA),False)
ST_=sq('地形')
@ST_('tile-river-straight','河道直段','River Tile Straight','2 m 草地直河道')
def _(k): rgrid(k,lambda x,z:abs(x),0); [k.h.__setitem__(f's{s}',[box(.54,.5,2,WH,0).at(s*.73,-.5,0).v]) for s in(-1,1)]; k.h['b']=[box(.92,.28,2,WH,0).at(0,-.5,0).v]; [k.add(tube([(x,-.085,z-.18),(x+.03,-.085,z),(x-.02,-.085,z+.18)],.012,WA2,4,8,flat=.3,normal=(0,1,0)),False) for x,z in((-.1,-.5),(.12,.1),(-.05,.65))]
@ST_('tile-river-corner','河道弯段','River Tile Corner','2 m 草地弯河道')
def _(k): rgrid(k,lambda x,z:abs(math.hypot(x-1,z-1)-1),0); k.h['c']=[box(.62,.5,.62,WH,0).at(.69,-.5,.69).v]; k.h['a']=[np.concatenate([np.array([(-1,y,-1),(1,y,-1),(1,y,-.46),(-1,y,-.46)]) for y in(-.5,0)])]; k.h['a2']=[np.concatenate([np.array([(-1,y,-.46),(-.46,y,-.46+.0),(-.46,y,1),(-1,y,1)]) for y in(-.5,0)])]; k.h['b']=[box(2,.28,2,WH,0).at(0,-.5,0).v]
@ST_('tile-pond','池塘地块','Pond Tile','2 m 草地池塘')
def _(k): rgrid(k,lambda x,z:max(0,math.hypot(x,z)-.32),0); k.h['b']=[box(2,.28,2,WH,0).at(0,-.5,0).v]; [k.h.__setitem__(f's{i}',[box(2,.5,.24,WH,0).at(0,-.5,.88).rot('y',a).v]) for i,a in enumerate((0,90,180,270))]; [k.add(cyl(r,.012,GN,n=12,b=0).at(x,-.085,z),False) for x,z,r in((.2,.1,.13),(.05,.28,.09),(-.25,-.15,.11))]; k.add(lathe([(0,0),(.04,.02),(.07,.06),(.02,.05),(0,.05)],PK,8).at(.2,-.07,.1),False); [k.add(cyl(.008,.40,'#8a9a4a',n=4).at(-.62+.05*i,-.05,.55+.04*(i%2)),False) for i in range(5)]
@ST_('tile-hill-slope','草坡','Grass Slope','2 m 草坡，升高 1 m')
def _(k): k.add(ext([(-1,-.5),(1,-.5),(1,0),(-1,1.0)],2.0,SO,0).rot('y',-90)); k.add(M([(-1,.0,1),(1,.0,1),(1,1.0,-1),(-1,1.0,-1)],[(0,1,2,3)],GR).at(0,.004,0),False); [k.add(ext([(-.10,0),(.10,0),(.05,-.12),(-.04,-.14)][::-1],.02,GR,0).rot('y',90*s).at(s*1.0,.92-.5*(z+1)-.0,z),False) for s in(-1,1) for z in(-.8,-.4,0,.4,.8)]
@ST_('tile-snow','雪地地块','Snow Tile','2 m 雪地')
def _(k): k.add(box(2,.40,2,'#8a9ab0',.01)); k.add(box(2,.14,2,SN_,.02).at(0,.30,0),False); [k.add((lambda m:M(np.c_[m.v[:,0],np.maximum(m.v[:,1],.43),m.v[:,2]],m.f,m.c))(blob(r,'#fbfdff',i,(1.3,.4,1),.05,3,2).at(x,.42,z)),False) for i,(x,z,r) in enumerate(((-.5,-.4,.28),(.45,.4,.32)))]; drop(k,.44)
@ST_('tile-sand','沙地地块','Sand Tile','2 m 沙地')
def _(k): k.add(box(2,.40,2,'#b8945a',.01)); k.add(box(2,.14,2,SD_,.02).at(0,.30,0),False); [k.add(tube([(-.8,.442,z),(-.3,.442,z+.08),(.3,.442,z-.05),(.8,.442,z+.04)],.014,'#d2b474',4,16,flat=.3,normal=(0,1,0)),False) for z in(-.65,-.2,.25,.68)]; drop(k,.44)
@ST_('tile-lava-crack','熔岩裂地','Cracked Lava Tile','2 m 裂缝发光的焦土')
def _(k):
    k.add(box(2,.40,2,'e#ff7a2a',0)); k.h={'b':[box(2,.46,2,WH,0).v]}; g=np.random.default_rng(4); from scipy.spatial import Voronoi; P=[(i*.5-1+.25+g.uniform(-.13,.13),j*.5-1+.25+g.uniform(-.13,.13)) for i in range(4) for j in range(4)]; A=np.array(P+[(2*b-x if ax==0 else x,2*b-z if ax==1 else z) for x,z in P for ax,b in((0,1),(0,-1),(1,1),(1,-1))]); Vv=Voronoi(A)
    for i in range(16): q=Vv.vertices[Vv.regions[Vv.point_region[i]]]; c=q.mean(0); q=q[np.argsort(np.arctan2(*(q-c).T[::-1]))]; q=c+(q-c)*.90; q=np.clip(q,-1,1); k.add(ext([(x,-z) for x,z in q][::-1],.40,('#4a3e3e','#544646','#403636')[i%3],.02).rot('x',-90).at(0,.26,0),False)
    drop(k,.46)
@ST_('tile-farm-soil','耕地地块','Tilled Soil Tile','2 m 垄沟耕地')
def _(k): k.add(box(2,.40,2,SO,.01)); [k.add(ext([(-.17,0),(.17,0),(.09,.10),(-.09,.10)],1.98,tone('#8a6238',(-.05,.05)[i%2]),.015).rot('y',0).at(-.80+.40*i,.38,0),False) for i in range(5)]; drop(k,.44)
# 地牢
DG=sq('地牢','grid'); DF=sq('地牢')
def stones(k,y,c,seed,n=5,jit=.10,skip=()): 
    g=np.random.default_rng(seed); s=2/n; [k.add(box(s-.016,.07,s-.016,tone(c,g.uniform(-jit,jit)),.012).at(-1+s*(i+.5),y+g.uniform(-.008,.008),-1+s*(j+.5)),False) for i in range(n) for j in range(n) if (i,j) not in skip]
@DF('dungeon-floor','地牢地面','Dungeon Floor','2 m 石砖地面')
def _(k): k.add(box(2,.14,2,'#4a4a54',0)); stones(k,.12,'#7a7a88',3); drop(k,.19)
@DF('dungeon-floor-broken','破损地牢地面','Broken Dungeon Floor','缺砖长草的石砖地面')
def _(k): k.add(box(2,.14,2,'#4a4a54',0)); stones(k,.12,'#7a7a88',5,skip=((1,1),(2,1),(3,3),(4,0))); [k.add(blob(.10,GR,i,(1.4,.4,1.2),.15,9,1).at(x,.15,z),False) for i,(x,z) in enumerate(((-.4,-.4),(.0,-.4),(.45,.42)))]; [k.add(rock(.07,'#8a8a98',i).at(x,.18,z),False) for i,(x,z) in enumerate(((.8,-.8),(.4,.3),(-.2,-.5)))]; drop(k,.19)
@DF('dungeon-pit','地牢陷坑','Dungeon Pit','2 m 深坑，坑底有尖刺')
def _(k): [k.add(box(2,1.2,.25,'#5a5a66',0).at(0,-1.0,.875).rot('y',a),f'w{a}') for a in(0,90,180,270)]; [k.add(box(.48,.07,.23,tone('#7a7a88',(-.06,.06)[i%2]),.01).at(-.75+.5*i,.16,.875).rot('y',a),False) for a in(0,90,180,270) for i in range(4)]; k.add(box(2,.06,2,'#2a2a32',0).at(0,-1.06,0),'f'); [k.add(lathe([(.06,0),(0,.42)],SL,6).at(-.5+.33*i,-1.0,-.5+.33*j),False) for i in range(4) for j in range(4)]; drop(k,.23)
@DG('dungeon-wall','地牢石墙','Dungeon Wall','2 m 地牢墙，层高 2.8 m')
def _(k): slab(k,[],'#4a4a54'); bricks(k,[],'#7a7a88',7)
@DG('dungeon-wall-torch','地牢火把墙','Dungeon Torch Wall','挂火把的地牢墙')
def _(k): slab(k,[],'#4a4a54'); bricks(k,[],'#7a7a88',8); k.add(join([box(.10,.24,.05,IR,.006).at(0,1.45,.13),tube([(0,1.5,.14),(0,1.52,.28)],.018,IR,6),cyl(.035,.32,WD,n=8,r2=.045).rot('x',14).at(0,1.42,.26),cyl(.055,.05,IR,n=10).rot('x',14).at(0,1.70,.33)]),False); k.add(flame(.05,.20).at(0,1.74,.345),False)
@DG('dungeon-wall-broken','破损地牢墙','Broken Dungeon Wall','塌了一角的地牢墙')
def _(k): g=np.random.default_rng(5); H_=[2.8,2.5,1.9,1.35,1.0]; [k.add(box(.40,h,.19,'#4a4a54',0).at(-.80+.40*i,0,0),f'w{i}') for i,h in enumerate(H_)]; [k.add(box(w-.016,.264,.25,tone('#7a7a88',g.uniform(-.12,.10)),.012,False).at(x,.14+.28*r,0),False) for r in range(10) for x,w in((-.80,.40),(-.40,.40),(0,.40),(.40,.40),(.80,.40)) if .28*(r+1)<=H_[int(round((x+.8)/.4))]+.05]; [k.add(rock(r,'#7a7a88',i).at(x,r*.5,z),False) for i,(x,z,r) in enumerate(((.7,.32,.15),(.35,.38,.11),(.85,-.3,.13),(.1,.3,.08)))]
@DG('dungeon-arch','地牢拱门','Dungeon Archway','石拱门洞')
def _(k): O=[(-.62,0,.62,1.95)]; slab(k,O,'#4a4a54'); bricks(k,O,'#7a7a88',9); n=9; [k.add(ext([(.62*math.cos(a),.62*math.sin(a)),(.86*math.cos(a),.86*math.sin(a)),(.86*math.cos(b),.86*math.sin(b)),(.62*math.cos(b),.62*math.sin(b))],.30,tone('#8a8a9a',(-.05,.06)[i%2]),.008).at(0,1.42,0),False) for i,(a,b) in enumerate(zip(np.linspace(0,PI,n+1)[:-1],np.linspace(0,PI,n+1)[1:]))]; [k.add(box(.24,.35,.30,tone('#8a8a9a',(-.05,.06)[i%2]),.01).at(s*.74,.355*i,0),False) for s in(-1,1) for i in range(4)]; [k.add(ext([(s*.62,1.40),(s*.62,1.97),(s*.05,1.97),(s*.30,1.92),(s*.50,1.74)][::-s],.19,'#4a4a54',0),False) for s in(-1,1)]
@DG('dungeon-pillar','地牢石柱','Dungeon Pillar','方形地牢柱')
def _(k): c='#7a7a88'; k.add(box(.60,.26,.60,tone(c,-.08),.02)); [k.add(box(.44,.44,.44,tone(c,(-.05,.05)[i%2]),.02).at(0,.26+.455*i,0),'p') for i in range(5)]; k.add(box(.60,.27,.60,tone(c,-.08),.02).at(0,2.53,0))
@DG('dungeon-cell-alcove','壁龛墙','Alcove Wall','带壁龛和骷髅烛台的墙')
def _(k): O=[(-.45,.85,.45,1.85)]; slab(k,O,'#4a4a54'); bricks(k,O,'#7a7a88',11); k.add(box(.92,1.02,.05,'#2f2f3a',0).at(0,.84,-.07),'b'); k.add(box(.98,.07,.32,'#8a8a9a',.01).at(0,.79,.02),False); b='#e8e0cc'; k.add(join([sph(1,b,14,9,(.10,.095,.10)).at(0,.98,.02),box(.10,.05,.09,b,.014).at(0,.86,.05)]+[sph(1,DK,8,5,(.026,.028,.014)).at(s*.038,.98,.108) for s in(-1,1)]),False); [k.add(join([cyl(.028,h,'#f0e6cc',n=9),flame(.012,.045).at(0,h,0)]).at(x,.86,.02),False) for x,h in((-.28,.16),(.27,.11),(.35,.07))]
# 科幻走廊
SF=sq('科幻','grid')
def cor(k,open_):
    """2 m 走廊：open_ 里的方向是通道（0=+Z 90=+X 180 270）"""
    k.add(box(2,.12,2,'#5a6472',0).at(0,-.12,0),'f'); k.add(box(1.5,.02,1.5,'#7a8694',0).at(0,-.012,0),False); k.add(box(2,.12,2,'#8a96a4',0).at(0,2.6,0),'c'); [k.add(box(.10,.03,1.2,'e#d8f4ff',0).at(x,2.575,0),False) for x in(-.35,.35)]
    for a in(0,90,180,270):
        T=lambda m:m.rot('y',a)
        if a in open_: None
        else: k.add(T(box(2,2.6,.12,'#c8d0d8',0).at(0,0,.94)),f'w{a}'); k.add(T(box(2,.45,.16,'#8a96a4',.02).at(0,0,.90)),False); k.add(T(box(1.9,.05,.03,'e#6ae0ff',0).at(0,.52,.875)),False); [k.add(T(box(.60,1.35,.03,'#dfe6ec',.02).at(x,.75,.87)),False) for x in(-.62,0,.62)]; k.add(T(box(.16,.10,.02,'e#6ae0ff',0).at(.62,1.6,.85)),False)
    [k.add(box(.22,2.6,.22,'#6a7684',.03).at(sx*.89,0,sz*.89),f'p{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]
for i_,zh_,en_,o_ in(('corridor-straight','科幻走廊直段','Sci-fi Corridor Straight',(0,180)),('corridor-corner','科幻走廊转角','Sci-fi Corridor Corner',(0,90)),('corridor-tee','科幻走廊三通','Sci-fi Corridor T-junction',(0,90,270)),('corridor-cross','科幻走廊四通','Sci-fi Corridor Crossing',(0,90,180,270)),('corridor-end','科幻走廊尽头','Sci-fi Corridor End',(0,))):
    SF(i_,zh_,en_,'2 m 科幻走廊模块，净高 2.6 m')((lambda o:lambda k:cor(k,o))(o_))
@SF('corridor-window','科幻走廊观景窗','Sci-fi Corridor Window','带舷窗的走廊直段')
def _(k): cor(k,(0,180,90)); T=lambda m:m.rot('y',90); [k.add(T(m),h) for m,h in((box(2,.80,.12,'#c8d0d8',0).at(0,0,.94),'a'),(box(2,.45,.12,'#c8d0d8',0).at(0,2.15,.94),'b'),(box(2,1.35,.04,'g#8ac8e8',0).at(0,.80,.94),'g'),(box(2,.10,.20,IR,.01).at(0,.76,.92),False),(box(2,.10,.20,IR,.01).at(0,2.12,.92),False),(box(.08,1.35,.14,IR,.01).at(0,.80,.93),False))]
# 铁轨
RL=sq('铁路')
def rail(k,path,n,L):
    cs=CubicSpline(np.linspace(0,1,len(path)),np.array(path)); T_=np.linspace(0,1,24)
    k.add(tube([(*cs(t)[:1],-.045,cs(t)[1]) for t in np.linspace(0,1,12)],.62,'#a8a098',4,24,flat=.07,normal=(0,1,0)),None)
    for t in (np.arange(n)+.5)/n: c=cs(t);d=cs(t,1); a=math.degrees(math.atan2(d[0],d[1])); k.add(box(1.05,.07,.15,'#7a5236',.006).rot('y',a).at(c[0],-.02,c[1]),False)
    for s in(-1,1): k.add(tube([(cs(t)[0]+s*.36*cs(t,1)[1]/np.hypot(*cs(t,1)),.10,cs(t)[1]-s*.36*cs(t,1)[0]/np.hypot(*cs(t,1))) for t in np.linspace(0,1,14)],.032,'#8a93a0',4,28),False)
@RL('rail-straight','铁轨直段','Rail Straight','2 m 铁轨直段，轨距 0.72 m')
def _(k): rail(k,[(0,-1),(0,-.3),(0,.3),(0,1)],5,2)
@RL('rail-curve','铁轨弯段','Rail Curve','4 m 格 90° 铁轨弯道，半径 2 m')
def _(k): rail(k,[(2*math.cos(a)-2,2*math.sin(a)) for a in np.linspace(0,PI/2,7)],8,3.14)
@RL('rail-bumper','铁轨车挡','Rail Bumper','铁轨尽头的车挡')
def _(k): rail(k,[(0,-1),(0,-.3),(0,.3),(0,1)],5,2); [k.add(join([box(.10,.75,.12,IR,.01).at(s*.36,.08,.62),box(.08,.10,.75,IR,.01).rot('x',-42).at(s*.36,.42,.33)]),f'{s}') for s in(-1,1)]; n=6; [k.add(box(1.2/n,.24,.10,(RD,WH)[i%2],0).at(-.6+1.2*(i+.5)/n,.62,.55),'b') for i in range(n)]
@RL('rail-crossing','铁路道口','Rail Crossing','铁轨和公路的平交道口')
def _(k): k.add(box(2,.12,2,'#4a4f58',0).at(0,-.10,0)); [k.add(box(.03,.10,2,DK,0).at(s*.36-s*.06,.0,0),False) for s in(-1,1)]; [k.add(box(.045,.10,2,'#8a93a0',0).at(s*.36,.015,0),False) for s in(-1,1)]; [k.add(box(.30,.012,.10,YL,0).at(sx*.80,.020,z),False) for sx in(-1,1) for z in np.linspace(-.8,.8,6)]
