"""主题场景件：雪地、沙漠、沼泽、火山、海底、洞穴、糖果、秋天；游乐园；露营"""
from kit import *
from weapons import crystal
from furniture import flame,soft,planks
from plants import blob,flower,grassb,rk,tier,trunk,crown,branch,cact,GR,GD2,GL,SO,SN,BK
from pickups import starp,heartp,puff
from vehicles import side,rim,sail
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
SW='#f4f8fb'
def ground(fn):
    def g(k):
        fn(k)
        for m in k.p: m.v=np.c_[m.v[:,0],np.maximum(m.v[:,1],0),m.v[:,2]]
        k.h={q:[np.c_[v[:,0],np.maximum(v[:,1],0),v[:,2]] for v in x] for q,x in k.h.items()}
    return g
def en(tag):
    def mk(*a,**k):
        d=item(*a[:3],k.pop('cat','nature'),a[3],**(dict(themes=(tag,'自然'))|k)); return (lambda f:d(ground(f))) if k.get('origin','base')=='base' else d
    return mk
xd,sm_,zz,hs,hd,dx,tg,qt=map(en,('雪地','沙漠','沼泽','火山','海洋','洞穴','糖果','秋天'))
pk=lambda *a,**k:item(*a[:3],k.pop('cat','facilities'),a[3],**(dict(themes=('游乐园','户外'),maxh=12)|k))
def onsurf(m,c,d,off=.0):
    c=np.array(c,float);d=np.array(d,float);d/=np.linalg.norm(d);best=0
    for f in m.f:
        a=m.v[f[0]]
        for i in range(1,len(f)-1):
            u,w=m.v[f[i]]-a,m.v[f[i+1]]-a;h=np.cross(d,w);det=u@h
            if abs(det)<1e-12: continue
            q=(c-a)@h/det; r=np.cross(c-a,u); z=d@r/det
            if q>=-1e-6 and z>=-1e-6 and q+z<=1+1e-6: best=max(best,w@r/det)
    return tuple(c+d*(best+off))
def snow(k,x,z,r,h=.25): k.add(blob(r,SW,int(abs(x*7+z*3))%9,(1.2,h,1),.06,2.5,2).at(x,0,z),False)
# 雪地
@xd('snow-rock','积雪岩石','Snowy Rock','顶上积雪的岩石')
def _(k): k.add(rock(.55,'#8a949e',3).at(0,.36,0)); k.add(blob(.46,SW,4,(1.05,.30,1),.10,3,3).at(0,.70,0),False); k.add(rock(.28,'#7a848e',5).at(.60,.16,.15)); k.add(blob(.22,SW,2,(1.1,.3,1),.1,3,2).at(.60,.34,.15),False); snow(k,0,0,.85,.12)
@xd('snow-drift','雪堆','Snow Drift','蓬松的雪堆')
def _(k): [k.add(blob(r,SW,i,(1.3,.45,1),.05,2.5,3).at(x,0,z),'s') for i,(x,z,r) in enumerate(((0,0,.62),(.6,.12,.42),(-.55,-.05,.46)))]
@xd('icicles','冰锥','Icicles','挂在檐下的一排冰锥',origin='hang')
def _(k): g=np.random.default_rng(1); k.add(box(1.2,.05,.12,SW,.02).at(0,-.04,0)); [k.add(lathe([(0,-L),(r*.6,-L*.45),(r,0)],'g#bfe6f8',8).at(x,-.03,g.uniform(-.02,.02)),'i' if i%3==0 else False) for i,(x,L,r) in enumerate((x,g.uniform(.14,.46),g.uniform(.022,.042)) for x in np.linspace(-.55,.55,13))]
@xd('snow-bush','积雪灌木','Snowy Bush','盖着雪的灌木')
def _(k): crown(k,[(0,.34,0,.40),(.34,.26,.05,.28),(-.33,.26,-.05,.30)],'#5a8a5a',4); [k.add(blob(r,SW,i,(1.1,.38,1),.08,3,2).at(x,y,z),False) for i,(x,y,z,r) in enumerate(((0,.64,0,.32),(.34,.46,.05,.22),(-.33,.48,-.05,.23)))]
@xd('snow-fort','雪堡','Snow Fort','打雪仗的雪砖墙和雪球')
def _(k):
    for r in range(4):
        n=7-(r%2)-(r==3); [k.add(box(.36,.20,.24,tone(SW,-.05*((i+r)%2)),.03).at(0,r*.20,-1.7).rot('y',(i-(n-1)/2)*13).at(0,0,1.5),f'{i}') for i in range(n) if not(r==3 and i%2)]
    [k.add(sph(.075,SW,12,8).at(x,y,z),False) for x,y,z in((-.15,.075,.30),(.0,.075,.32),(.15,.075,.30),(-.07,.19,.31),(.08,.19,.31),(.0,.30,.31))]
@xd('ice-spikes','冰刺丛','Ice Spikes','从地面刺出的冰柱')
def _(k): [k.add(crystal(r,h,c).rot('x',a).rot('y',b).at(x,0,z)) for x,z,r,h,a,b,c in((0,0,.16,1.15,0,0,'#a8dcf4'),(.18,.06,.11,.80,18,80,'#c4eafa'),(-.18,.05,.12,.72,20,-75,'#b4e2f6'),(.04,.20,.09,.52,28,10,'#d4f2fc'),(-.05,-.18,.10,.62,24,190,'#a8dcf4'))]; snow(k,0,0,.48,.18)
@xd('snowy-log','雪地枯木','Snowy Log','积雪的倒木')
def _(k): k.add(cyl(.16,1.5,'#6a4a36',n=12,b=.01,base=False).rot('z',90).at(0,.16,0)); k.add(cyl(.13,1.51,'#d0a878',n=12,b=0,base=False).rot('z',90).at(0,.16,0),False); k.add(blob(.5,SW,3,(1.35,.16,.32),.06,4,3).at(0,.30,0),False); k.add(cyl(.045,.22,'#6a4a36',n=8).rot('x',35).at(.3,.24,.06),False); snow(k,0,.1,.7,.08)
# 沙漠
@sm_('sand-dune','沙丘','Sand Dune','起伏的沙丘')
def _(k): k.add(blob(1.6,'#e6c98a',2,(1.25,.32,1),.05,1.6,3).at(0,0,0)); [k.add(tube([(-1.2,.40-.12*i,.45+.28*i),(0,.50-.12*i,.62+.28*i),(1.2,.38-.12*i,.42+.28*i)],.012,'#d2b06e',4,14),False) for i in range(3)]
@sm_('desert-rock-arch','风蚀拱岩','Desert Rock Arch','沙漠里的天然石拱',maxh=8)
def _(k): A=np.linspace(-.12,math.pi+.12,16); m=tube([(1.35*math.cos(a),2.1*math.sin(a),0) for a in A],[.62,.60,.56,.50,.46,.42,.40,.40,.40,.42,.44,.48,.52,.58,.64,.66],'#c8804f',14,34); m=m.warp(lambda v:v+.16*np.c_[noise(v,1.6,3),noise(v,1.7,5),noise(v,1.5,8)]); y=m.v[:,1]; m.c=[('#c8804f','#d89262','#b87044')[int(3.2*np.mean([m.v[q][1] for q in f])+9)%3] for f in m.f]; k.add(m,False); [k.h.setdefault(f'a{i}',[]).append(m.v[(np.arctan2(m.v[:,1]/2.1,m.v[:,0]/1.35)>=q-.02)&(np.arctan2(m.v[:,1]/2.1,m.v[:,0]/1.35)<=q+.47)]) for i,q in enumerate(np.arange(7)*.4488)]; k.add(blob(1.3,'#e6c98a',3,(1.6,.12,.9),.05,2,2),False)
@sm_('animal-skull','兽骨头颅','Animal Skull','沙漠里的牛头骨')
def _(k): c='#ece2ca'; k.add(tube([(0,.16,-.12),(0,.17,0),(0,.12,.16),(0,.08,.28)],[.10,.115,.075,.055],c,14,16)); [k.add(tube([(s*.08,.20,-.08),(s*.22,.24,-.10),(s*.33,.34,-.06),(s*.34,.44,-.0)],[.032,.028,.018,.003],'#d8c49a',9,18)) for s in(-1,1)]; [k.add(sph(1,DK,12,7,(.030,.034,.03)).at(s*.072,.175,.055),False) for s in(-1,1)]; [k.add(sph(1,DK,8,5,(.012,.016,.012)).at(s*.018,.105,.315),False) for s in(-1,1)]; k.add(blob(.30,'#e6c98a',3,(1.2,.16,1),.06,2,2),False)
@sm_('desert-shrub','沙漠灌木','Desert Shrub','干枯的沙漠灌木')
def _(k): g=np.random.default_rng(3); [k.add(tube([(0,.02,0),(.12*math.sin(a),h*.55,.12*math.cos(a)),(.30*math.sin(a+.3),h,.30*math.cos(a+.3))],[.014,.009,.002],'#a08a5a',5,10),'b' if i<5 else False) for i,(a,h) in enumerate(zip(np.arange(20)*2.4,g.uniform(.28,.55,20)))]; [k.add(sph(.022,'#b8a868',7,5).at(.30*math.sin(a+.3),h,.30*math.cos(a+.3)),False) for a,h in zip(np.arange(20)*2.4,np.random.default_rng(3).uniform(.28,.55,20))]
@sm_('pyramid','金字塔','Pyramid','砖石金字塔',cat='buildings',themes=('建筑','沙漠'))
def _(k): n=12; [k.add(box(8-.62*i,.42,8-.62*i,tone('#e0c284',(-.05,.05)[i%2]),0).at(0,.42*i,0),'p') for i in range(n)]; k.add(lathe([(.62,5.04),(0,5.6)],GD,4).rot('y',45),False); k.add(box(1.3,1.5,.6,tone('#e0c284',-.12),.02).at(0,0,3.85),False); k.add(box(.8,1.2,.62,DK,0).at(0,0,3.86),False); k.add(blob(5,'#e6c98a',2,(1.15,.03,1.15),.04,1,2),False)
@sm_('sphinx-statue','狮身人面像','Sphinx','沙岩狮身人面像',cat='buildings',themes=('建筑','沙漠'))
def _(k): c='#dcb878'; k.add(box(1.5,.35,3.6,tone(c,-.12),.03)); k.add(box(1.0,.75,2.4,c,.14).at(0,.35,-.35)); [k.add(box(.32,.28,1.4,c,.07).at(s*.36,.35,1.05)) for s in(-1,1)]; [k.add(sph(1,c,14,9,(.28,.42,.45)).at(s*.42,.70,-1.05),False) for s in(-1,1)]; k.add(box(.62,.75,.55,c,.12).at(0,1.05,.62)); k.add(sph(1,c,18,12,(.32,.38,.32)).at(0,1.95,.72)); k.add(ext([(-.58,-.55),(.58,-.55),(.42,.30),(.22,.46),(-.22,.46),(-.42,.30)],.34,'#c99a4a',.05).at(0,1.88,.56),False); [k.add(box(1.02-.05*i,.05,.36,BL,.005).at(0,1.42+i*.14,.56),False) for i in range(5)]; [k.add(sph(1,DK,9,6,(.045,.025,.02)).at(s*.12,2.0,1.02),False) for s in(-1,1)]; k.add(box(.06,.10,.08,c,.02).at(0,1.86,1.02),False); k.add(box(.12,.02,.03,tone(c,-.4),0).at(0,1.78,1.02),False); k.add(box(.09,.26,.09,'#c99a4a',.02).at(0,1.42,.96),False)
@sm_('oasis-palm-pool','绿洲','Oasis','有棕榈的小水池',maxh=8)
def _(k): from plants import palm; k.add(blob(1.7,'#e6c98a',2,(1.1,.07,1),.05,1.5,2),'g'); k.add(cyl(1,.03,'#5fb8d0',n=26,b=0).sc(1.0,1,.62).at(-.1,.095,.55),False); q=type(k)(); palm(q,2.4,.5,1); [k.add(m.at(-.95,.06,-.5),'t' if i==0 else False) for i,m in enumerate(q.p)]; q=type(k)(); palm(q,1.8,-.4,2); [k.add(m.at(.95,.06,-.6),'t2' if i==0 else False) for i,m in enumerate(q.p)]; grassb(k,26,.25,.34,(GR,GL),3); k.p[-26:]=[m.at(1.0,.06,.45) for m in k.p[-26:]] if len(k.p)>26 else k.p[-26:]; rk(k,[(-1.0,.75,.14,1,.7,1),(-.75,.90,.10,1,.7,1),(.4,.95,.12,1,.7,1)],s0=4,hull=False)
# 沼泽
@zz('swamp-tree','沼泽枯树','Swamp Tree','垂着藤蔓的沼泽怪树',maxh=8)
def _(k): c='#5a5044'; trunk(k,2.0,.26,c,(.25,0),flare=2.2,roots=7,seed=8); B=[((.22,1.6,0),(1.1,2.5,.2)),((.2,1.7,0),(-.7,2.6,-.2)),((.24,1.9,0),(.4,3.0,-.4)),((.2,1.4,0),(-.9,1.9,.5))]; [branch(k,a,b,.10,c) for a,b in B]; [k.add(blob(.42,'#6f7f45',i,(1.5,.35,1.2),.16,3,2).at(*b),'c') for i,(a,b) in enumerate(B)]; [k.add(tube([(x,y,z),(x+.03,y-.4*L,z+.02),(x-.02,y-L,z)],[.012,.010,.003],'#7f8f4a',5,10),False) for x,y,z,L in((1.2,2.4,.3,1.0),(.9,2.4,.1,.7),(-.5,2.5,-.1,.9),(-.9,2.5,-.3,1.1),(.5,2.9,-.5,.8),(-1.1,1.85,.6,.8),(-.7,1.85,.4,.6))]
@zz('swamp-puddle','沼泽水洼','Swamp Puddle','冒泡的绿色水洼')
def _(k): k.add(blob(1.0,'#4a4a34',2,(1.2,.08,1),.07,2,3),'g'); k.add(blob(.82,'#7f9a4a',5,(1.2,.05,1),.08,2,3).at(0,.055,0),False); [k.add(sph(r,'#a8c062',10,7).at(x,.09,z),False) for x,z,r in((.2,.1,.07),(-.35,-.15,.05),(.45,-.25,.04),(-.1,.35,.045))]; [k.add(sph(1,GN,12,4,(.13,.008,.13)).at(x,.105,z),False) for x,z in((-.55,.2),(.6,.25),(-.2,-.42))]
@zz('cattails','香蒲','Cattails','水边的香蒲')
def _(k): g=np.random.default_rng(2); [k.add(join([tube([(0,0,0),(t*.4,h*.6,0),(t,h,0)],[.010,.008,.005],'#7f9a45',6,8),cyl(.028,.20,'#7a4a2c',n=10,b=.012).at(t,h-.02,0),cyl(.004,.09,'#c9b070',n=5).at(t,h+.18,0)]).rot('y',a).at(x,0,z),'s' if i<4 else False) for i,(x,z,h,t,a) in enumerate(zip(g.uniform(-.25,.25,9),g.uniform(-.2,.2,9),g.uniform(.8,1.35,9),g.uniform(-.1,.12,9),g.uniform(0,360,9)))]; grassb(k,22,.30,.75,('#7f9a45','#93ae55'),4)
@zz('witch-hut','女巫小屋','Witch Hut','沼泽里歪歪的高脚屋',cat='buildings',themes=('建筑','奇幻'),maxh=8)
def _(k):
    from structures import tiles; c='#6a5a4a'; [k.add(tube([(sx*1.1,0,sz*1.0),(sx*.95,1.4,sz*.85)],[.12,.10],'#5a4636',7),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(2.8,.16,2.6,'#5a4636',.02).at(0,1.35,0)); k.add(box(2.1,1.8,1.9,c,.03).rot('z',2).at(0,1.5,-.15)); [k.add(box(.06,1.78,1.93,tone(c,-.12),0).rot('z',2).at(-.95+i*.38,1.51,-.15),False) for i in range(6)]; L=1.95; [k.add(tiles(k,2.7,L,'#5a4a7a',step=.32,b=0,seed=q+93).rot('x',52).rot('y',q).rot('z',3).at(0,4.72,-.15),f'r{q}') for q in(90,-90)]; k.add(ext([(-1.05,0),(1.05,0),(0,1.35)],1.85,c,0).rot('z',2).at(0,3.2,-.15),False); k.add(box(.72,1.35,.08,'#4a3426',.01).at(-.35,1.52,.83),False); k.add(sph(.035,GD,8,6).at(-.08,2.15,.90),False); k.add(join([cyl(.24,.08,'#4a3426',n=16,base=False),cyl(.19,.10,'e#c8ff7a',n=16,b=0,base=False),box(.40,.11,.03,'#4a3426',0,False),box(.03,.11,.40,'#4a3426',0,False)]).rot('x',90).at(.55,2.5,.82),False); k.add(tube([(.65,3.9,-.5),(.68,4.6,-.5),(.80,5.0,-.5),(.78,5.4,-.5)],[.16,.14,.13,.16],'#7a7468',9,14),False); [k.add(box(.7,.05,.22,'#5a4636',.006).at(-.35,.18+i*.24,1.95-i*.17),False) for i in range(5)]; k.add(join([lathe([(.05,0),(.08,.10)],'e#ffd86a',6),lathe([(.10,.10),(0,.18)],DK,6)]).at(1.1,2.1,1.05),False)
# 火山
@hs('volcano','火山','Volcano','山口冒岩浆的小火山')
def _(k): v=lathe([(2.6,0),(1.9,.7),(1.25,1.6),(.80,2.5),(.62,2.55),(.45,2.35),(0,2.3)],'#5a4a48',22).warp(lambda v:v*np.c_[1+.10*noise(v,1.6,3),np.ones(len(v)),1+.10*noise(v,1.6,3)]); k.add(v); k.add(cyl(.62,.03,'e#ff7a2a',n=18,b=0).at(0,2.40,0),False); [k.add(tube([(.55*math.sin(a),2.50,.55*math.cos(a)),(.92*math.sin(a+.05),2.30,.92*math.cos(a+.05)),(1.32*math.sin(a-.05),1.62,1.32*math.cos(a-.05)),(1.75*math.sin(a+.05),1.02,1.75*math.cos(a+.05)),(2.15*math.sin(a),.55,2.15*math.cos(a))],[.10,.13,.12,.11,.07],'e#ff8a2a',7,24,flat=.6),False) for a in(.5,2.4,4.5)]; [k.add(sph(r,c,14,9).at(x,y,z),False) for x,y,z,r,c in((0,3.0,0,.40,'#8a8482'),(.25,3.45,.1,.46,'#9a9492'),(-.15,3.95,0,.42,'#aaa4a2'))]
@hs('lava-rock','熔岩石','Lava Rock','裂缝发光的岩石')
def _(k): m=rock(.48,'#463c3e',4).at(0,.34,0); k.add(m); C=(0,.34,0); D=lambda a,e:(math.cos(e)*math.sin(a),math.sin(e),math.cos(e)*math.cos(a)); [k.add(tube([onsurf(m,C,D(a0+da*t+.12*math.sin(t*9),e0+de*t),.004) for t in np.linspace(0,1,9)],.020,'e#ff8a2a',5,16),False) for a0,e0,da,de in((-.9,-.3,.5,1.3),(.2,-.4,-.3,1.3),(1.1,-.3,.4,1.2),(2.2,-.3,-.4,1.3),(3.4,-.3,.4,1.2),(4.6,-.3,.3,1.4),(-.4,.35,1.2,-.1),(2.6,.3,1.3,.1))]
@hs('lava-pool','岩浆池','Lava Pool','石头围着的岩浆池')
def _(k): k.add(cyl(.95,.03,'e#ff7a2a',n=26,b=0),False); [k.add(rock(r,('#4a4042','#574a4c')[i%2],i).at(x,r*.5,z),f'{i%5}') for i,(x,z,r) in enumerate((1.02*math.sin(a),1.02*math.cos(a),.20+.05*(i%3)) for i,a in enumerate(np.arange(15)*TAU/15))]; [k.add(sph(1,'e#ffd24a',12,7,(r,r*.55,r)).at(x,.03,z),False) for x,z,r in((.3,.2,.13),(-.35,-.25,.10),(.0,-.5,.08),(-.4,.4,.07))]
@hs('ash-tree','焦枯树','Burnt Tree','烧焦的树，余烬发光')
def _(k): c='#36302f'; trunk(k,1.3,.15,c,(.1,0),seed=4); [branch(k,a,b,.07,c) for a,b in(((.08,1.1,0),(.7,1.9,.1)),((.08,1.2,0),(-.5,2.0,-.1)),((.09,1.25,0),(.2,2.3,-.3)),((.45,1.55,.05),(.95,1.75,.4)),((-.25,1.6,0),(-.8,1.75,.2)))]; [k.add(tube([(.14*math.sin(a),y,.14*math.cos(a)),(.13*math.sin(a+.2),y+.14,.13*math.cos(a+.2))],.010,'e#ff8a2a',4),False) for a,y in((.2,.3),(1.6,.5),(3.0,.25),(4.4,.6),(.6,.75))]
# 海底
@hd('seaweed','海草','Seaweed','摇曳的海草丛')
def _(k): g=np.random.default_rng(1); [k.add(tube([(x,0,z)]+[(x+.05*math.sin(q*1.6+p),h*q/4,z+.03*math.cos(q*1.3+p)) for q in range(1,5)],[.020,.022,.020,.014,.003],('#3f8f5f','#5fae6a')[i%2],7,18,flat=.4),'w' if i<4 else False) for i,(x,z,h,p) in enumerate(zip(g.uniform(-.22,.22,12),g.uniform(-.22,.22,12),g.uniform(.5,1.2,12),g.uniform(0,6,12)))]; rk(k,[(.16,.12,.09,1,.7,1),(-.14,-.10,.11,1,.7,1)],s0=2,hull='r')
@hd('coral-brain','脑珊瑚','Brain Coral','圆球状脑珊瑚')
def _(k): k.add(sph(1,'#d8a05a',26,14,(.36,.28,.36)).at(0,.18,0)); [k.add(tube([(.362*math.cos(e+.08*math.sin(a*6))*math.sin(a),.18+.282*math.sin(e+.08*math.sin(a*6)),.362*math.cos(e+.08*math.sin(a*6))*math.cos(a)) for a in np.linspace(0,TAU,40)],.013,'#b87f3e',5,80),False) for e in(.05,.32,.60,.88,1.15)]
@hd('coral-fan','扇珊瑚','Fan Coral','紫色扇形珊瑚')
def _(k):
    c='#a85ac0'; k.add(cyl(.10,.06,SN,n=10))
    def br(a,l,p,r,d): q=p+V(math.sin(a)*l,math.cos(a)*l,.02*math.sin(d*3)); k.add(tube([p,(p+q)/2+V(.01,0,0),q],[r,r*.85,r*.7],c,6,6),'f' if d<2 else False); [br(a+s,l*.80,q,r*.72,d+1) for s in((-.42,.42) if d<4 else ())]
    [br(a,.20,V(0,.04,0),.026,0) for a in(-.5,0,.5)]
@hd('coral-tube','管珊瑚','Tube Coral','橙粉色管状珊瑚')
def _(k): [k.add(join([lathe([(r*.7,0),(r*.85,h*.5),(r,h),(r*.72,h),(r*.60,h*.7),(0,h*.7)],c,14)]).rot('x',a).rot('y',b).at(x,0,z)) for x,z,r,h,a,b,c in((0,0,.085,.62,0,0,OR),(.13,.03,.065,.46,12,80,PK),(-.12,.04,.070,.40,14,-70,OR),(.03,.13,.055,.30,18,10,PK),(-.04,-.12,.060,.50,12,190,'#f2a05a'))]; k.add(blob(.26,SN,2,(1,.22,1),.1,3,2),False)
@hd('anemone','海葵','Sea Anemone','粉紫色海葵')
def _(k): k.add(lathe([(.14,0),(.12,.10),(.15,.17),(0,.18)],'#c86a9a',18)); [k.add(tube([(r*math.sin(a),.15,r*math.cos(a)),(r*1.7*math.sin(a),.28,r*1.7*math.cos(a)),(r*2.0*math.sin(a+.15),.38-.03*q,r*2.0*math.cos(a+.15))],[.018,.016,.018],('#f0a0c8','#e888b8')[i%2],7,10),False) for q,(n,r) in enumerate(((6,.04),(11,.085),(15,.125))) for i,a in enumerate(np.arange(n)*TAU/n+q*.3)]
@hd('giant-clam','大砗磲','Giant Clam','张开的大贝壳和珍珠，上壳可开合')
def _(k):
    def sh(c,s): P=[(0,0)]+[((.42+.035*math.cos(q*7))*math.sin(q),(.42+.035*math.cos(q*7))*math.cos(q)*.8) for q in np.linspace(-1.35,1.35,34)]; return ext(P[::-1],.05,c,.012).rot('x',90).warp(lambda v:v+np.c_[0*v[:,0],s*.42*np.maximum(0,(.16-(np.hypot(v[:,0],v[:,2]-.02))**2)),0*v[:,0]])
    k.add(sh('#a8b8c0',-1).at(0,.10,-.15)); k.add(sph(1,'#e8a0b8',20,8,(.30,.05,.20)).at(0,.10,.02),False); k.add(sph(.065,'#fbf4ee',16,11).at(0,.17,.06),False); k.part('Lid',(0,.13,-.16),sh('#b8c8d0',1).rot('x',-42).at(0,.13,-.16),'l')
@hd('sunken-treasure','沉船残骸','Shipwreck','半埋的船骨和宝箱',maxh=8)
def _(k): c='#6a5240'; k.add(blob(1.7,'#dcc48a',2,(1.2,.10,.8),.05,1.5,2),'g'); k.add(tube([(-1.5,.10,0),(0,.05,0),(1.4,.35,0),(1.75,.95,0)],[.08,.10,.09,.06],c,8,24)); [k.add(tube([(x,.10,0),(x+.02,.35,s*.42*w),(x+.05,h,s*.52*w)],[.05,.045,.03],c,7,12),f'{i}') for i,(x,h,w) in enumerate(((-1.1,.7,.8),(-.6,1.0,1),(-.1,1.1,1.05),(.4,.9,1),(.9,.95,.75))) for s in(-1,1) if not(i==2 and s>0)]; [k.add(box(1.4,.10,.03,tone(c,.1),.004).rot('z',4).at(-.4,.45+i*.2,-.50),False) for i in range(3)]; q=type(k)(); from pickups import chest; chest(q,1,WL,GD); [k.add(m.sc(.8,.8,.8).rot('z',-8).rot('y',25).at(.35,.08,.75),'ch' if i==0 else False) for i,m in enumerate(q.p)]
@hd('sunken-column','海底石柱','Sunken Column','长满海藻的断柱')
def _(k): c='#a8b4a8'; k.add(box(.5,.14,.5,c,.02)); k.add(cyl(.18,1.1,c,n=20,r2=.165,b=0).at(0,.12,0)); [k.add(box(.03,1.08,.02,tone(c,-.12),0).at(0,.13,.176).rot('y',i*30),False) for i in range(12)]; k.add(cyl(.17,.55,c,n=20,b=.02,base=False).rot('z',90).rot('y',28).at(.62,.17,.25)); [k.add(blob(.13,'#5f9a6a',i,(1.3,.5,1),.15,4,1).at(x,y,z),False) for i,(x,y,z) in enumerate(((.08,1.22,.05),(-.15,.16,.18),(.6,.34,.25)))]; [k.add(tube([(.17*math.sin(a),1.1-q*.2,.17*math.cos(a)),(.20*math.sin(a),.8-q*.2,.20*math.cos(a)),(.19*math.sin(a),.5-q*.2,.19*math.cos(a))],[.012,.012,.003],'#5f9a6a',5,10),False) for a,q in((.4,0),(2.2,.5),(4.0,0))]
# 洞穴
@dx('stalagmites','石笋','Stalagmites','地面石笋群')
def _(k): [k.add(lathe([(r,0),(r*.72,h*.3),(r*.40,h*.65),(0,h)],('#8a8078','#9a9088')[i%2],10).warp(lambda v:v*np.c_[1+.07*np.sin(v[:,1]*22),np.ones(len(v)),1+.07*np.sin(v[:,1]*22)]).at(x,0,z)) for i,(x,z,r,h) in enumerate(((0,0,.24,1.3),(.34,.1,.17,.8),(-.30,.14,.19,.65),(.1,.34,.14,.45),(-.08,-.32,.16,.9)))]
@dx('stalactites','钟乳石','Stalactites','洞顶钟乳石群',origin='hang')
def _(k): [k.add(lathe([(0,-h),(r*.40,-h*.65),(r*.72,-h*.3),(r,0)],('#8a8078','#9a9088')[i%2],10).at(x,0,z)) for i,(x,z,r,h) in enumerate(((0,0,.22,1.2),(.32,.1,.16,.7),(-.30,.12,.18,.85),(.1,.30,.13,.4),(-.08,-.30,.15,.6)))]
@dx('cave-entrance','洞口','Cave Entrance','岩石围成的山洞口',maxh=10)
def _(k): c='#7f7a74'; m=ico(2.0,2,c) if 0 else blob(2.0,c,3,(1.15,1.25,.75),.10,2,3).at(0,.6,-.9); k.add(m); k.add(ext([(-.85,0),(.85,0),(.95,1.0),(.62,1.75),(0,2.0),(-.62,1.75),(-.95,1.0)],.9,'#17141a',0).at(0,0,.35),False); [k.add(rock(r,(c,'#8f8a84','#6f6a64')[i%3],i).at(x,y,.62)) for i,(x,y,r) in enumerate(((-1.20,.38,.50),(-1.22,1.05,.42),(-.95,1.65,.42),(-.45,2.10,.40),(.12,2.25,.42),(.65,2.02,.40),(1.05,1.55,.42),(1.25,.95,.42),(1.22,.34,.50)))]; [k.add(blob(.42,GR,i,(1.5,.45,1.1),.14,4,2).at(x,y,z),False) for i,(x,y,z) in enumerate(((-.7,2.85,-.3),(.8,2.75,-.4),(-1.7,1.5,-.2),(0,3.05,-.9)))]; [k.add(tube([(x,2.1,.98),(x+.03,1.9-l*.5,1.0),(x,1.9-l,.98)],[.018,.014,.003],GN,5,8),False) for x,l in((-.45,.35),(.2,.5),(.55,.25))]
@dx('crystal-cave-cluster','彩晶丛','Rainbow Crystal Cluster','彩色发光水晶丛')
def _(k): rk(k,[(0,0,.32,1.2,.4,1)],s0=3); [k.add(crystal(r,h,'e'+c).rot('x',a).rot('y',b).at(x,.10,z),f'{i%4}') for i,(x,z,r,h,a,b,c) in enumerate(((0,0,.10,.80,0,0,'#c08aff'),(.12,.03,.075,.58,20,80,'#7fd8ff'),(-.12,.03,.08,.52,22,-80,'#ff9ad8'),(.03,.12,.06,.38,30,10,'#9affc0'),(-.03,-.12,.07,.46,24,190,'#ffd86a'),(.17,-.08,.05,.32,34,120,'#ff9ad8')))]
@dx('mine-entrance','矿洞入口','Mine Entrance','木架支撑的矿洞口和铁轨',cat='buildings',themes=('洞穴','建筑'),maxh=10)
def _(k): m=blob(2.0,'#8a7f70',5,(1.15,1.35,.75),.10,2,3).at(0,.6,-1.0); k.add(m); [k.add(box(.22,2.2,.26,WD,.02).at(s*.95,0,.75)) for s in(-1,1)]; k.add(box(2.5,.26,.30,WD,.02).at(0,2.15,.75)); k.add(box(1.75,2.15,1.0,'#17141a',0).at(0,0,.22),False); [k.add(rock(r,('#7f7a74','#8f8a84')[i%2],i).at(x,y,.55)) for i,(x,y,r) in enumerate(((-1.5,.35,.48),(-1.42,1.05,.40),(1.45,1.0,.42),(1.5,.35,.46)))]; [k.add(box(.05,.05,2.0,IR,0).at(s*.30,.05,1.6),False) for s in(-1,1)]; [k.add(box(.95,.05,.14,WD,.006).at(0,0,.85+i*.38),False) for i in range(5)]; k.add(join([lathe([(.05,0),(.08,.12)],'e#ffd86a',6),lathe([(.10,.12),(0,.20)],DK,6)]).at(-.70,1.75,.98),False); k.add(box(.9,.32,.05,WL,.01).rot('z',-3).at(0,2.40,.93),False); [k.add(blob(.4,GR,i,(1.5,.4,1.1),.14,4,2).at(x,y,z),False) for i,(x,y,z) in enumerate(((-.8,3.0,-.5),(.8,2.95,-.6)))]
# 糖果
@tg('candy-tree-lollipop','棒棒糖树','Lollipop Tree','漩涡棒棒糖树',themes=('糖果','童话'))
def _(k): k.add(cyl(.05,1.6,WH,n=12)); [k.add(torus(.0505,.012,PK,14,5).rot('x',18).at(0,.12+i*.18,0),False) for i in range(8)]; k.add(cyl(.55,.16,PK,n=34,b=.05,base=False).rot('x',90).at(0,2.05,0)); [k.add(tube([(r*math.cos(t),2.05+r*math.sin(t),s*.078) for r,t in zip(np.linspace(.03,.48,30),np.linspace(0,TAU*2.4,30))],.035,WH,7,90),False) for s in(-1,1)]; k.add(blob(.30,'#a8e0c8',2,(1.2,.25,1),.07,3,2),False)
@tg('cotton-candy-tree','棉花糖树','Cotton Candy Tree','粉蓝棉花糖树',themes=('糖果','童话'))
def _(k): k.add(tube([(0,0,0),(.05,.7,0),(0,1.3,0)],[.10,.075,.06],WH,12,14)); [k.add(blob(r,c,i,(1,.9,1),.06,3,3).at(x,y,z),'c') for i,(x,y,z,r,c) in enumerate(((0,1.75,0,.55,'#f8b8d4'),(.45,1.55,.1,.38,'#b8d8f8'),(-.45,1.6,-.05,.40,'#f8cce0'),(.1,2.2,0,.38,'#b8d8f8'),(0,1.5,.40,.32,'#f8b8d4')))]
@tg('candy-cane-arch','拐杖糖拱门','Candy Cane Arch','两根拐杖糖拱门',themes=('糖果','童话'))
def _(k):
    for s in(-1,1): m=tube([(s*.95,0,0),(s*.95,.8,0),(s*.95,1.6,0),(s*.72,2.05,0),(s*.32,2.05,0),(s*.12,1.75,0)],.09,WH,14,54); n=14; m.c=[RD if ((i//n)+(i%n)*.55)%9<4.5 else WH for i in range(len(m.f))]; k.add(m,None)
    k.add(tube([(-.10,1.95,.06),(-.28,2.12,.10),(-.30,1.88,.08),(0,1.92,.10),(.30,1.88,.08),(.28,2.12,.10),(.10,1.95,.06)],.04,GN,8,30),False); [k.add(blob(.26,'#a8e0c8',i,(1.1,.4,1),.08,3,2).at(s*.95,0,0),False) for i,s in enumerate((-1,1))]
@tg('chocolate-fountain','巧克力喷泉','Chocolate Fountain','三层巧克力喷泉',cat='facilities',themes=('糖果','童话'))
def _(k): C,D='#6a3f28','#8a5636'; k.add(lathe([(1.0,0),(1.0,.30),(1.08,.36),(.92,.36),(.88,.12),(0,.12)],'#f3d79c',30)); k.add(cyl(.89,.02,C,n=28,b=0).at(0,.26,0),False); k.add(cyl(.10,1.6,'#f3d79c',n=14).at(0,.1,0)); [k.add(lathe([(.08,y),(r,y+.10),(r*1.03,y+.14),(r*.9,y+.13),(0,y+.10)],'#f3d79c',26),'t') for r,y in((.55,.72),(.36,1.18))]; [k.add(cyl(r*.92,.02,C,n=24,b=0).at(0,y,0),False) for r,y in((.55,.84),(.36,1.30))]; k.add(sph(1,C,14,8,(.12,.14,.12)).at(0,1.72,0),False); [k.add(tube([(r0*math.sin(a),y0,r0*math.cos(a)),(r0*1.12*math.sin(a),(y0+y1)/2+.05,r0*1.12*math.cos(a)),(r0*1.15*math.sin(a),y1,r0*1.15*math.cos(a))],[.045,.04,.05],D,7,10),False) for r0,y0,y1,n in((.10,1.68,1.32,5),(.35,1.30,.86,9),(.54,.84,.28,13)) for a in np.arange(n)*TAU/n]
@tg('gumdrop-hills','软糖山','Gumdrop Hills','彩色软糖小丘',themes=('糖果','童话'))
def _(k): [k.add(join([lathe([(r*.92,0),(r,r*.18),(r*.72,r*.85),(r*.35,r*1.12),(0,r*1.18)],c,22)]+[sph(.018,WH,6,4).at(r*.88*math.sin(a)*q,r*(.95-.55*q),r*.88*math.cos(a)*q) for a,q in zip(np.arange(14)*2.4,np.linspace(.35,1.0,14))]).at(x,0,z)) for x,z,r,c in((0,0,.48,'#f0708a'),(.62,.12,.34,'#7fd08a'),(-.58,.10,.38,'#f7c04a'),(.18,.48,.26,'#8fa8f0'))]
@tg('gummy-bear','小熊软糖','Gummy Bear','半透明的大号小熊软糖',cat='props',themes=('糖果','玩具'))
def _(k): c='g#ff5a6a'; k.add(join([sph(1,c,16,11,(.085,.10,.07)).at(0,.11,0),sph(1,c,16,11,(.070,.065,.06)).at(0,.235,.005)]+[sph(.024,c,10,7).at(s*.045,.290,0) for s in(-1,1)]+[sph(1,c,10,7,(.028,.026,.040)).at(s*.060,.155,.050) for s in(-1,1)]+[sph(1,c,10,7,(.034,.030,.050)).at(s*.048,.040,.050) for s in(-1,1)]+[sph(1,c,9,6,(.026,.020,.018)).at(0,.222,.058)])); [k.add(sph(.007,'#8a2030',6,5).at(s*.024,.250,.056),False) for s in(-1,1)]
@tg('ice-cream-mountain','冰淇淋山','Ice Cream Mountain','三色冰淇淋山',themes=('糖果','童话'))
def _(k): [k.add(blob(r,c,i,(1,.80,1),.05,3,3).at(x,y,z)) for i,(x,y,z,r,c) in enumerate(((-.42,.28,.0,.52,'#f7a8bf'),(.45,.26,.05,.50,'#8a5636'),(0,.70,-.05,.50,'#fbeec4')))]; k.add(tube([(.02,1.05,0),(.3,.95,.25),(.35,.6,.42)],[.10,.09,.05],'#6a3f28',8,12),False); k.add(sph(.12,RD,14,9).at(0,1.18,-.05),False); k.add(tube([(0,1.28,-.05),(.06,1.42,-.05)],.012,GN,5),False); [k.add(tube([(-.35,.9,-.3),(-.55,1.5,-.45)],.07,'#d99a4e',12),False)]; [k.add(cyl(.012,.09,cc,n=6,b=.002,base=False).rot('z',70).rot('y',i*50).at(.42*math.sin(i*1.7),.78+.12*math.cos(i),.30*math.cos(i*1.7)),False) for i,cc in enumerate((RD,YL,BL,GN,PK,WH,RD,YL))]
@tg('donut-ring-gate','甜甜圈门','Donut Gate','可穿过的甜甜圈',themes=('糖果','关卡'))
def _(k): T=lambda m:m.rot('x',90).at(0,1.25,0); k.add(T(torus(.95,.30,'#e0a860',40,12)),False); k.add(T(torus(.95,.305,PK,40,12).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],.03+.05*np.sin(7*np.arctan2(v[:,0],v[:,2]))),v[:,2]])),False); g=np.random.default_rng(2); [k.add(T(cyl(.025,.14,c,n=7,b=.005,base=False).rot('z',90).rot('y',g.uniform(0,180)).at((.95+q)*math.sin(a),.31-abs(q)*.45,(.95+q)*math.cos(a))),False) for a,q,c in((TAU*i/26,g.uniform(-.12,.12),(WH,YL,CY,'#8fce62')[i%4]) for i in range(26))]; [k.h.setdefault(f'd{i}',[]).append(np.array([((.95+rr)*math.cos(a),1.25+(.95+rr)*math.sin(a),z) for rr in(-.28,.28) for a in(TAU*i/10,TAU*(i+1)/10) for z in(-.28,.28)])) for i in range(10)]
# 秋天
@qt('maple-red','红枫树','Red Maple','火红的枫树',maxh=8)
def _(k): trunk(k,1.5,.16,'#6a4a3a',(.1,0),seed=5); [branch(k,(.08,1.2,0),p,.08,'#6a4a3a') for p in((.7,1.9,.1),(-.65,2.0,-.1),(.1,2.1,.6))]; crown(k,[(.1,2.55,0,.80),(.75,2.15,.1,.58),(-.70,2.25,-.1,.62),(.15,2.15,.65,.52),(0,2.2,-.65,.55)],'#d8502f',12); g=np.random.default_rng(3); [k.add(leaf(.09,.07,('#d8502f','#e87a35','#c03a28')[i%3],.2,.2,3,.5).rot('y',g.uniform(0,360)).at(x,.01,z),False) for i,(x,z) in enumerate(g.uniform(-1.1,1.1,(26,2)))]
@qt('leaf-pile','落叶堆','Leaf Pile','扫成堆的落叶')
def _(k): g=np.random.default_rng(5); k.add(blob(.55,'#c8702f',2,(1.1,.45,1),.10,4,3)); [k.add(leaf(.15,.11,('#d8502f','#e8a03a','#c8702f','#b8862f')[i%4],.3,.2,3,.5).rot('x',g.uniform(-40,20)).rot('y',g.uniform(0,360)).at(.60*q*math.cos(a),.27*math.sqrt(max(0,1-q*q))+.01,.55*q*math.sin(a)),False) for i,(a,q) in enumerate(zip(g.uniform(0,TAU,60),np.sqrt(g.uniform(0,1.4,60))))]
@qt('pumpkin-pile','南瓜堆','Pumpkin Pile','丰收的南瓜堆')
def _(k): F=lambda v:v*np.c_[1-.08*np.abs(np.sin(5*np.arctan2(v[:,0],v[:,2]))),np.ones(len(v)),1-.08*np.abs(np.sin(5*np.arctan2(v[:,0],v[:,2])))]; [k.add(join([sph(r,c,30,11,(1.1,.80,1.1)).warp(F),tube([(0,r*.70,0),(.01,r*1.0,0)],[r*.15,r*.11],GN,7)]).rot('z',a).at(x,y,z)) for x,y,z,r,c,a in((-.26,.20,0,.25,OR,0),(.27,.18,.03,.22,'#d8642a',6),(.02,.17,.34,.20,'#f0a04a',-5),(.02,.52,.06,.20,OR,10),(-.42,.10,.36,.12,'#f3e2c0',0))]
# 游乐园
@pk('ferris-wheel','摩天轮','Ferris Wheel','十二舱摩天轮，转轮可转')
def _(k):
    H=6.2;R=5.0; [k.add(tube([(sx*2.4,0,sz*1.1),(0,H,sz*.7)],.14,WH,8),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(6.0,.25,3.2,GY,.04)); P=[]; n=12
    for z in(-.45,.45): P+=[torus(R,.07,RD,60,6).rot('x',90).at(0,H,z),torus(R*.62,.05,YL,48,5).rot('x',90).at(0,H,z)]+[tube([(0,H,z),(R*math.cos(a),H+R*math.sin(a),z)],.045,WH,5) for a in np.arange(n)*TAU/n]
    P+=[cyl(.30,1.6,GD,n=20,base=False).rot('x',90).at(0,H,0)]+[sph(.09,'e#ffe08a',8,6).at(R*math.cos(a),H+R*math.sin(a),s*.50) for a in np.arange(24)*TAU/24 for s in(-1,1)]; k.part('Wheel',(0,H,0),join(P),False); k.h['wh']=[np.array([(R*math.cos(a),H+R*math.sin(a),z) for a in np.arange(12)*TAU/12 for z in(-.5,.5)])]
    for i in range(n): a=TAU*i/n; p=V(R*math.cos(a),H+R*math.sin(a),0); c=(RD,YL,BL,GN,OR,PU)[i%6]; k.part(f'Cabin_{i+1:02d}',tuple(p),join([cyl(.05,1.0,IR,n=8,base=False).rot('x',90),lathe([(.30,-1.0),(.46,-.85),(.46,-.55)],c,12),lathe([(.44,-.55),(.44,-.25)],'g#cfeaf4',12),lathe([(.52,-.25),(.40,-.10),(0,-.02)],c,12)]+[cyl(.025,.32,WH,n=5,b=0).at(.44*math.cos(q),-.56,.44*math.sin(q)) for q in np.arange(4)*TAU/4]).at(*p),False)
@pk('carousel','旋转木马','Carousel','六匹木马的旋转木马，转台可转')
def _(k):
    k.add(cyl(2.4,.20,'#d8b878',n=30,b=.03)); k.part('Turntable',(0,.2,0),join([cyl(2.2,.10,WL,n=30).at(0,.2,0),cyl(.42,2.7,WH,n=18).at(0,.3,0)]+[box(.30,.9,.02,(PK,CY)[i%2],0).at(0,.9,.425).rot('y',i*60) for i in range(6)]+[join([lathe([(2.45,3.0),(2.45,3.12),(1.2,3.75),(.12,4.35),(0,4.4)],PK,24,None),sph(.14,GD,10,7).at(0,4.48,0)])]+[ext([(-.32,0),(.32,0),(.32,-.16),(0,-.30),(-.32,-.16)][::-1],.03,(WH,YL)[i%2],0).at(0,3.05,2.42).rot('y',i*15) for i in range(24)]+[sph(.055,'e#ffe08a',7,5).at(2.46*math.sin(a),3.06,2.46*math.cos(a)) for a in np.arange(24)*TAU/24]),False); k.h['c']=[lathe([(2.45,3.0),(2.45,3.12),(0,4.4)],PK,12).v]; k.h['p']=[cyl(.42,2.7,WH,n=10).at(0,.3,0).v]
    def horse(c): return join([tube([(0,.95,-.36),(0,.97,-.15),(0,.95,.10),(0,1.02,.28)],[.13,.17,.17,.13],c,12,14),tube([(0,1.02,.26),(0,1.25,.40),(0,1.42,.44)],[.13,.09,.08],c,10,10),tube([(0,1.42,.40),(0,1.42,.54),(0,1.34,.68)],[.09,.08,.055],c,10,8),tube([(0,1.50,.42),(0,1.42,.30),(0,1.20,.22)],[.03,.045,.02],GD,7,10),tube([(0,1.0,-.44),(0,.95,-.62),(0,.70,-.68)],[.05,.055,.01],GD,7,10),soft(.32,.07,.34,RD).at(0,1.10,-.06),cyl(.025,2.75,GD,n=8).at(0,.30,-.02)]+[tube([(s*.09,.90,z),(s*.11,.68,z+d),(s*.11,.50,z+d*.4)],[.055,.045,.04],c,8,8) for s in(-1,1) for z,d in((-.28,-.10),(.18,.14))]+[ext([(-.025,0),(.025,0),(0,.08)],.02,c,.004).at(s*.045,1.49,.42) for s in(-1,1)]+[sph(.016,DK,7,5).at(s*.078,1.43,.52) for s in(-1,1)])
    for i in range(6): a=60*i; p=(1.55*math.sin(math.radians(a)),0,1.55*math.cos(math.radians(a))); k.part(f'Horse_{i+1}',p,horse((WH,'#f3d79c','#c9a0d8','#a8d8e8','#f7c0c8','#d8c0a0')[i]).rot('y',90).at(0,0,1.55).rot('y',a),False); k.h[f'h{i}']=[box(.4,1.3,1.2,WH,0).rot('y',90).at(0,.4,1.55).rot('y',a).v]
@pk('roller-coaster','过山车','Roller Coaster','一段轨道和一节可单独移动的车厢',maxh=10)
def _(k): P=[(-3.0,.5,0),(-1.8,.6,0),(-.6,1.4,0),(.6,2.1,0),(1.8,1.9,0),(3.0,1.1,0)]; cs=CubicSpline(np.linspace(0,1,6),np.array(P)); [k.add(tube([tuple(cs(t)+V(0,0,s*.38)) for t in np.linspace(0,1,24)],.05,RD,7,50),False) for s in(-1,1)]; k.add(tube([tuple(cs(t)-V(0,.24,0)) for t in np.linspace(0,1,24)],.08,RD,8,50),'t'); [k.add(join([tube([tuple(cs(t)+V(0,0,-.38)),tuple(cs(t)-V(0,.24,0)),tuple(cs(t)+V(0,0,.38))],.028,YL,5,6)]),False) for t in np.linspace(.02,.98,17)]; [k.add(join([cyl(.08,p[1]-.25,WH,n=9).at(p[0],0,0),cyl(.2,.08,GY,n=12).at(p[0],0,0)])) for p in(cs(t) for t in(.05,.35,.65,.95))]; p=tuple(cs(.80)); T=cs(.80,1); a=math.degrees(math.atan2(T[1],T[0])); k.part('Cart',p,join([ext([(-.62,.12),(.70,.12),(.86,.34),(.60,.56),(-.62,.62)],.78,BL,.05),box(.42,.50,.62,DK,.04).at(-.22,.50,0),box(.10,.10,.78,YL,.02).at(.62,.30,0)]+[box(.10,.42,.56,RD,.04).at(-.42,.60,0)]+[cyl(.09,.08,IR,n=12,base=False).rot('x',90).at(x,.09,s*.38) for x in(-.4,.45) for s in(-1,1)]).rot('z',a).at(*p),'cart')
@pk('ticket-booth','售票亭','Ticket Booth','红白条纹售票亭')
def _(k): k.add(box(1.5,.12,1.5,GY,.02)); n=10; [k.add(box(1.36/n,1.0,1.36,(RD,WH)[i%2],0).at(-.68+1.36*(i+.5)/n,.12,0),'b') for i in range(n)]; k.add(box(1.0,.05,.32,WL,.01).at(0,1.08,.75),False); [k.add(box(.09,1.1,.09,WH,.01).at(sx*.64,1.1,sz*.64),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; [k.add(box(1.2,.9,.015,'g#cfe6ee',0).at(0,1.2,.62).rot('y',a),False) for a in(0,90,180,270)]; k.add(lathe([(1.12,2.2),(1.12,2.30),(.4,2.85),(0,3.1)],RD,4).rot('y',45)); k.add(sph(.09,GD,10,7).at(0,3.14,0),False); k.add(box(.95,.28,.05,YL,.02).at(0,2.30,.80),False); [k.add(puff(starp(.08,.036),.03,RD,.5).at(x,2.44,.83),False) for x in(-.3,0,.3)]
@pk('bumper-car','碰碰车','Bumper Car','紫色碰碰车',cat='vehicles')
def _(k): c=PU; k.add(torus(.55,.13,DK,30,8).sc(1,1,1.35).at(0,.22,0)); k.add(sph(1,c,24,12,(.52,.36,.72)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.12),v[:,2]]).at(0,.30,0)); k.add(sph(1,DK,16,7,(.34,.10,.34)).at(0,.60,-.08),False); k.add(soft(.56,.46,.14,YL).rot('x',-10).at(0,.45,-.38)); k.add(join([torus(.14,.02,DK,18,6),box(.26,.02,.03,DK,0,False)]).rot('x',38).at(0,.80,.22),False); k.add(cyl(.018,1.6,GY,n=7).at(0,.5,-.56)); k.add(sph(.05,YL,8,6).at(0,2.12,-.56),False); [k.add(cyl(.07,.04,'e#fff2c0',n=14,base=False).rot('x',74).at(s*.24,.46,.62),False) for s in(-1,1)]; k.add(puff(starp(.12,.055),.03,YL,.5).rot('x',-52).at(0,.60,.50),False)
@pk('circus-tent','马戏团帐篷','Circus Tent','红白条纹马戏团大帐篷')
def _(k):
    n=32; cl=lambda j:(RD,WH)[(j//2)%2]
    def st(P): m=lathe(P,RD,n); r=len(P)-1; return m
    for P,h in(([(3.6,0),(3.6,2.2)],'w'),([(4.0,2.15),(2.4,3.1),(1.0,4.4),(.12,5.6),(0,5.62)],'r')):
        v=[];f=[];cc=[]; [v.extend([(rr*math.sin(TAU*j/n),y,rr*math.cos(TAU*j/n)) for j in range(n)]) for rr,y in P]
        for i in range(len(P)-1):
            for j in range(n):
                if h=='w' and j in(0,1,31,30) : 
                    if j in(0,31): continue
                f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)); cc.append(cl(j))
        b=len(v); v+=[(x*.985,y-.03,z*.985) for x,y,z in v]; f+=[tuple(b+q for q in t[::-1]) for t in f]; cc+=[tone(c,-.2) for c in cc]; k.add(M(v,f,cc),h)
    [k.add(ext([(-.38,0),(.38,0),(.38,-.18),(0,-.34),(-.38,-.18)][::-1],.04,(YL,BL)[i%2],0).at(0,2.18,4.0).rot('y',(i+.5)*360/n*1.0),False) for i in range(n)]; k.add(cyl(.05,1.2,GD,n=7).at(0,5.5,0),False); k.add(ext([(0,0),(.7,.2),(0,.42)],.03,YL,0).at(.04,6.25,0),False); [k.add(cyl(.06,2.3,GD,n=8).at(s*.75,0,3.55),False) for s in(-1,1)]
@pk('pendulum-ship','海盗船','Pirate Ship Ride','摇摆海盗船，船身可摆')
def _(k): H=4.2; [k.add(tube([(sx*2.2,0,sz*1.3),(0,H,sz*1.0)],.13,YL,8),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(cyl(.14,2.3,GY,n=12,base=False).rot('x',90).at(0,H,0),False); k.add(box(5.0,.15,3.0,GY,.03)); p=[(-2.1,1.75),(-1.7,.9),(-.8,.62),(.8,.62),(1.7,.9),(2.1,1.75),(1.7,1.55),(-1.7,1.55)]; k.part('Ship',(0,H,0),join([ext(p,1.3,'#8a5636',.06),ext([(x*1.02,y+.0) for x,y in p[:6]]+[(1.9,1.80),(-1.9,1.80)] if 0 else p,1.32,'#8a5636',0)]+[box(3.5,.10,1.42,GD,.02).at(0,1.50,0)]+[tube([(sx*1.5,1.55,sz*.62),(0,H,sz*.62)],.05,WH,6) for sx in(-1,1) for sz in(-1,1)]+[box(.18,.5,1.1,RD,.04).at(x,1.40,0) for x in(-1.3,-.65,0,.65,1.3)]+[sph(.20,GD,12,8).at(2.15,1.95,0)]),'sh')
@pk('game-booth','射击摊位','Game Booth','挂着毛绒奖品的射击摊位')
def _(k): W=2.4; [k.add(box(.09,2.4,.09,WH,.01).at(sx*W/2,0,sz*.7),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(W+.1,.95,.12,BL,.01).at(0,0,.70)); k.add(box(W+.3,.06,.45,WL,.01).at(0,.95,.72),False); k.add(box(W,2.2,.06,'#3f4a7a',0).at(0,.1,-.70)); n=9; [k.add(box((W+.4)/n,.03,1.9,(BL,WH)[i%2],0,False).rot('x',10).at(-(W+.4)/2+(W+.4)*(i+.5)/n,2.5,.1),'r') for i in range(n)]; [k.add(join([cyl(.16,.03,WH,n=20,base=False),cyl(.11,.035,RD,n=18,base=False),cyl(.05,.04,WH,n=14,base=False)]).rot('x',90).at(x,1.35+.35*(i%2),-.64),False) for i,x in enumerate((-.8,-.4,0,.4,.8))]; [k.add(join([sph(.10,c,12,8),sph(.075,c,12,8).at(0,.14,.01),sph(.028,c,8,6).at(-.05,.20,0),sph(.028,c,8,6).at(.05,.20,0),sph(.010,DK,6,4).at(-.025,.15,.07),sph(.010,DK,6,4).at(.025,.15,.07)]).at(x,2.05,.62),False) for x,c in((-.9,PK),(-.45,'#b57a48'),(0,YL),(.45,CY),(.9,PU))]; k.add(join([box(.04,.05,.42,WD,.006),cyl(.014,.35,IR,n=8,base=False).rot('x',90).at(0,.05,-.25)]).at(.4,1.02,.70),False)
# 露营
cm=lambda *a,**k:item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('露营','户外'))|k))
@cm('sleeping-bag','睡袋','Sleeping Bag','摊开的橙色睡袋')
def _(k): k.add(soft(.72,.13,1.75,OR)); k.add(soft(.60,.10,.34,WH).at(0,.09,-.68),False); k.add(box(.02,.02,1.2,IR,0).at(.24,.125,.15),False); k.add(box(.72,.02,.10,YL,.005).at(0,.118,-.42),False)
@cm('camping-chair','露营折叠椅','Camping Chair','布面折叠椅',cat='furniture')
def _(k): c=BL; k.add(tube([(0,.42,.24),(0,.36,.0),(0,.46,-.20),(0,.86,-.34)],[.02]*4,c,4,18,flat=18,normal=(0,1,0)) if 0 else join([soft(.52,.05,.46,c).rot('x',6).at(0,.38,.02),soft(.52,.48,.05,c).rot('x',-14).at(0,.42,-.22)])); [k.add(tube([(s*.28,0,.28),(-s*.0+s*.28,.42,-.24)],.012,IR,6),f'l{s}') for s in(-1,1)]; [k.add(tube([(s*.28,0,-.26),(s*.28,.62,.24)],.012,IR,6),False) for s in(-1,1)]; [k.add(tube([(s*.28,.40,-.22),(s*.28,.92,-.36)],.012,IR,6),False) for s in(-1,1)]; [k.add(box(.06,.03,.46,c,.01).at(s*.28,.61,.0),False) for s in(-1,1)]
@cm('camp-stove-pot','野炊吊锅','Campfire Cooking Pot','三脚架吊锅和火堆')
def _(k): [k.add(tube([(.45*math.sin(a),0,.45*math.cos(a)),(0,1.15,0)],.018,WD,7),f'{i}') for i,a in enumerate((0,TAU/3,2*TAU/3))]; k.add(cyl(.006,.42,IR,n=6).at(0,.72,0),False); k.add(lathe([(.06,.40),(.15,.44),(.17,.55),(.16,.62),(.14,.62),(.13,.52),(0,.48)],IR,20)); k.add(cyl(.145,.01,'#e0a04a',n=18,b=0).at(0,.585,0),False); k.add(tube([(-.16,.61,0),(-.10,.72,0),(0,.76,0),(.10,.72,0),(.16,.61,0)],.007,IR,6,14),False); [k.add(tube([(.20*math.sin(a),.03,.20*math.cos(a)),(0,.16,0)],.028,(WD,WK)[i%2],7),False) for i,a in enumerate(np.arange(4)*TAU/4+.4)]; [k.add(flame(r,h).at(x,.08,z),False) for x,z,r,h in((0,0,.07,.24),(.05,.02,.045,.17),(-.05,.02,.045,.18))]
@cm('thermos','保温壶','Thermos','绿色保温壶和杯子')
def _(k): k.add(lathe([(.045,0),(.05,.006),(.05,.20),(.038,.225)],GN,20)); k.add(cyl(.042,.06,SL,n=20,b=.005).at(0,.222,0)); k.add(tube([(.05,.17,0),(.085,.16,0),(.085,.06,0),(.05,.05,0)],.008,DK,7,16),False); [k.add(torus(.0505,.004,SL,20,5).at(0,y,0),False) for y in(.02,.185)]; k.add(lathe([(.032,0),(.036,.05),(.031,.05),(.028,.02),(0,.02)],SL,18).at(.14,0,.04)); k.add(cyl(.030,.002,'#7a4a2c',n=16,b=0).at(.14,.040,.04),False)
@cm('flashlight','手电筒','Flashlight','黄色手电筒',origin='grip')
def _(k): k.add(lathe([(0,-.09),(.018,-.085),(.018,.05),(.030,.085),(.032,.115),(0,.115)],YL,18)); [k.add(torus(.0183,.002,DK,16,4).at(0,-.06+i*.018,0),False) for i in range(5)]; k.add(cyl(.028,.004,'e#fffbe0',n=18,b=0).at(0,.1135,0),False); k.add(box(.010,.026,.008,RD,.002).at(0,.02,.019),False)
@cm('marshmallow-stick','烤棉花糖','Marshmallow Stick','串着棉花糖的树枝',origin='grip')
def _(k): k.add(tube([(0,-.10,0),(.008,.15,0),(0,.42,0)],[.008,.007,.003],WD,7,14)); [k.add(cyl(.022,.034,c,n=14,b=.007).at(0,y,0)) for y,c in((.34,'#fbf6ec'),(.378,'#e8c89a'))]
@cm('canoe-paddle','船桨','Paddle','单叶木船桨',origin='grip')
def _(k): k.add(cyl(.016,1.05,WL,n=10,base=False)); k.add(ext([(-.03,-.52),(-.085,-.62),(-.08,-.92),(0,-.98),(.08,-.92),(.085,-.62),(.03,-.52)][::1],.022,WL,.006)); k.add(box(.12,.035,.035,WD,.010,False).at(0,.54,0)); [k.add(box(.165,.03,.0235,RD,0).at(0,-.80-i*.05,0),False) for i in range(2)]
