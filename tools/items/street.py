from kit import *
from weapons import orient
from furniture import planks,soft,flame,legs4
from plants import blob,grassb,flower,rk,GR,GL,SO,SN
def fa(*a,**k): return item(*a[:3],'facilities',a[3],**(dict(themes=('城市','户外'))|k))
IR,DG,WH,RD,BL,YL='#3f4652','#2f4a44','#f4f1ea','#c8433a','#3f6a9a','#f0b83a'
def text_bar(k,x,y,z,w,c,h=.02): k.add(box(w,h,.004,c,0,False).at(x,y,z),False)
GL_={'S':[[(1,.85),(.75,1),(.25,1),(0,.8),(.2,.55),(.8,.45),(1,.2),(.75,0),(.25,0),(0,.15)]],'T':[[(0,1),(1,1)],[(.5,1),(.5,0)]],'O':[[(.5,1),(.1,.8),(0,.5),(.1,.2),(.5,0),(.9,.2),(1,.5),(.9,.8),(.5,1)]],'P':[[(0,0),(0,1),(.7,1),(1,.75),(.7,.5),(0,.5)]]}
def word(k,t,x,y,z,h,c,w=.02):
    """立体字，笔画为细方条"""
    W=h*.62;g=h*.20;X=x-(len(t)*W+(len(t)-1)*g)/2
    for i,ch in enumerate(t):
        for pl in GL_[ch]:
            for a,b in zip(pl,pl[1:]): p,q=V(X+i*(W+g)+a[0]*W,y-h/2+a[1]*h),V(X+i*(W+g)+b[0]*W,y-h/2+b[1]*h); L=np.linalg.norm(q-p); m=(p+q)/2; k.add(box(L+w*.6,w,.006,c,0,False).rot('z',math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))).at(m[0],m[1],z),False)
@fa('street-lamp','路灯','Street Lamp','现代单臂路灯')
def _(k): k.add(cyl(.13,.12,IR,n=16)); k.add(lathe([(.065,.1),(.05,1.2),(.038,4.2)],IR,14)); k.add(tube([(0,4.1,0),(0,4.6,.10),(0,4.75,.55),(0,4.75,1.0)],[.038,.034,.030,.028],IR,10,18)); k.add(box(.20,.07,.55,IR,.02).at(0,4.70,1.15)); k.add(box(.15,.02,.42,'e#fff0c0',.006).at(0,4.69,1.17),False)
@fa('vintage-lamp','复古路灯','Vintage Street Lamp','欧式双头复古路灯')
def _(k):
    k.add(lathe([(.20,0),(.20,.06),(.13,.12),(.15,.20),(.08,.34),(.055,.50),(.045,1.6),(.06,1.65),(.04,1.72),(.035,2.7),(.06,2.76),(.03,2.84)],DG,16))
    for s in(-1,1): k.add(tube([(0,2.45,0),(s*.20,2.30,0),(s*.42,2.42,0),(s*.44,2.60,0)],[.02,.02,.018,.018],DG,8,18),'a'); T=lambda m:m.at(s*.44,2.6,0); k.add(T(lathe([(.05,0),(.075,.02),(.075,.035),(0,.035)],DG,6)),'a'); k.add(T(lathe([(.065,.035),(.11,.24)],'e#ffe7a6',6)),f'l{s}'); k.add(T(lathe([(.135,.235),(.125,.255),(.05,.33),(.02,.35),(.025,.38),(0,.40)],DG,6)),False)
    k.add(sph(.05,DG,10,7).at(0,2.88,0),False)
@fa('park-bench','公园长椅','Park Bench','铁架木条公园长椅')
def _(k):
    for s in(-1,1): k.add(tube([(s*.62,0,.24),(s*.62,.40,.20),(s*.62,.42,-.14),(s*.62,.84,-.30)],.022,IR,8,20,normal=(1,0,0)),f's{s}'); k.add(tube([(s*.62,.41,-.12),(s*.62,0,-.26)],.022,IR,8),f's{s}'); k.add(tube([(s*.62,.40,.20),(s*.62,.62,.22),(s*.62,.64,-.18)],.018,IR,8,12,normal=(1,0,0)),False)
    [k.add(box(1.50,.032,.075,WL,.008).at(0,.42,.19-i*.088),'seat') for i in range(4)]; [k.add(box(1.50,.075,.03,WL,.008).rot('x',-21).at(0,.52+i*.105,-.185-i*.04),'back') for i in range(3)]
@fa('stone-bench','石凳','Stone Bench','园林石条凳',themes=('古风','户外'))
def _(k): k.add(box(1.30,.10,.42,'#c0bab0',.025).at(0,.38,0)); [k.add(box(.20,.39,.34,'#aca69b',.03).at(s*.42,0,0)) for s in(-1,1)]
@fa('picnic-table','野餐桌','Picnic Table','带长凳的木制野餐桌')
def _(k):
    k.add(planks(1.80,.75,.04,5,WL,tone(WL,-.06)).at(0,.72,0)); [k.add(planks(1.80,.28,.04,2,WL).at(0,.43,s*.68)) for s in(-1,1)]
    for x in(-.65,.65): [k.add(tube([(x,.72,s*.20),(x,0,s*.62)],.030,WD,4),f'l{x}{s}') for s in(-1,1)]; k.add(box(.05,.08,1.60,WD,.01).at(x,.355,0),False); k.add(box(.05,.07,.70,WD,.01).at(x,.65,0),False)
@fa('trash-can','垃圾桶','Trash Can','街边圆形垃圾桶')
def _(k): k.add(cyl(.22,.78,DG,n=24,b=.02)); [k.add(box(.030,.62,.018,tone(DG,.18),.004).at(0,.08,.222).rot('y',i*360/18),False) for i in range(18)]; k.add(lathe([(.245,.76),(.245,.82),(.17,.92),(.10,.95),(.10,.955),(0,.955)],IR,24)); k.add(cyl(.095,.004,'#1f232b',n=18,b=0).at(0,.956,0),False)
@fa('recycling-bins','分类垃圾桶','Recycling Bins','四色分类垃圾桶，带投放口')
def _(k):
    for i,c in enumerate((BL,'#4f8a4a',RD,'#5f6670')): x=-.75+i*.5; k.add(box(.46,.86,.48,c,.03).at(x,.05,0)); k.add(box(.48,.06,.52,tone(c,-.2),.02).at(x,.90,0),False); k.add(box(.30,.12,.02,'#23272f',.006,False).at(x,.78,.236),False); k.add(cyl(.075,.012,WH,n=18,base=False).rot('x',90).at(x,.48,.242),False); [k.add(ext([(0,.05),(-.018,.018),(.018,.018)],.016,c,0).rot('z',a).at(x,.48,.243),False) for a in(0,120,240)]; [k.add(cyl(.03,.05,'#23272f',n=10,base=False).rot('z',90).at(x+s*.16,.03,-.16),False) for s in(-1,1)]
@fa('post-box','邮筒','Post Box','圆柱形绿色邮筒')
def _(k): c='#3a7a52'; k.add(cyl(.24,.10,tone(c,-.3),n=26)); k.add(cyl(.21,1.05,c,n=26,b=.01).at(0,.09,0)); k.add(lathe([(.245,1.13),(.25,1.17),(.22,1.22),(.12,1.29),(0,1.31)],c,26)); k.add(box(.22,.035,.03,'#1f2a24',.006,False).at(0,1.02,.205),False); k.add(box(.26,.02,.05,tone(c,.2),.005,False).at(0,1.05,.215),False); k.add(box(.20,.13,.012,WH,.004,False).at(0,.82,.206),False); [text_bar(k,0,.86-i*.035,.214,.13-.03*(i%2),'#6f7a86',.008) for i in range(3)]; k.add(box(.24,.40,.012,tone(c,-.15),.01,False).at(0,.42,.206),False); k.add(cyl(.012,.01,GD,n=10,base=False).rot('x',90).at(.08,.44,.214),False)
@fa('letter-box','家用信箱','Mailbox','院子门口的拱顶信箱，小旗竖起',themes=('日常','户外'))
def _(k): k.add(box(.09,1.0,.09,WD,.012)); p=[(-.10,0),(.10,0),(.10,.11)]+[(.10*math.cos(t),.11+.10*math.sin(t)) for t in np.linspace(.2,PI-.2,9)]+[(-.10,.11)]; k.add(ext(p,.44,BL,.008).at(0,1.0,.04)); k.add(ext([(x*.92,y*.94+.004) for x,y in p],.02,tone(BL,.2),.004).at(0,1.0,.262),False); k.add(box(.03,.012,.03,GD).at(0,1.15,.275),False); k.add(box(.012,.16,.02,RD,.003).at(.108,1.08,.02),False); k.add(box(.012,.06,.09,RD,.003).at(.108,1.20,.055),False)
@fa('fire-hydrant','消防栓','Fire Hydrant','红色消防栓')
def _(k): c=RD; k.add(lathe([(.16,0),(.16,.04),(.11,.05),(.105,.46),(.14,.48),(.14,.52),(.12,.53),(.105,.62),(.05,.69),(0,.70)],c,20)); k.add(cyl(.03,.05,GD,n=6).at(0,.69,0),False); [k.add(join([cyl(.055,.08,c,n=14,base=False),cyl(.065,.03,GD,n=8,base=False).at(0,.045,0)]).rot('z',-90*s).at(s*.13,.36,0)) for s in(-1,1)]; k.add(join([cyl(.07,.08,c,n=14,base=False),cyl(.08,.03,GD,n=8,base=False).at(0,.05,0)]).rot('x',90).at(0,.36,.13)); [k.add(cyl(.013,.02,GD,n=6).at(.138*math.sin(a),.04,.138*math.cos(a)),False) for a in np.arange(6)*TAU/6]
@fa('phone-booth','电话亭','Phone Booth','红色电话亭，内有投币电话')
def _(k):
    c='#c23a34'; k.add(box(.95,.10,.95,tone(c,-.3),.02)); [k.add(box(.09,2.10,.09,c,.012).at(sx*.41,.10,sz*.41),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(.95,.20,.95,c,.02).at(0,2.14,0),'top'); k.add(lathe([(.62,0),(.55,.08),(.30,.15),(0,.17)],c,4).rot('y',45).at(0,2.34,0),'top')
    for a in range(4): R=lambda m:m.rot('y',a*90); k.add(R(box(.60,.11,.02,WH,.004,False).at(0,2.24,.478)),False); k.add(R(box(.74,.26,.04,c,.006).at(0,.10,.41)),f'w{a}' if a else False); k.add(R(box(.74,1.76,.008,'g#cfe6ee',0).at(0,.36,.41)),f'w{a}' if a else False); [k.add(R(box(.03,1.76,.03,c,.004).at(x,.36,.41)),False) for x in(-.125,.125)]; [k.add(R(box(.74,.03,.03,c,.004).at(0,.70+i*.35,.41)),False) for i in range(4)]
    k.add(box(.30,.42,.14,IR,.012).at(0,1.10,-.30),False); k.add(box(.05,.24,.06,'#1f232b',.015).at(-.10,1.20,-.20),False); [k.add(box(.03,.025,.01,WH,.002).at(.02+.045*(i%3),1.38-.045*(i//3),-.23),False) for i in range(12)]; k.add(box(.030,.04,.016,GD).at(.0+.045,1.44,-.23),False)
@fa('bus-stop-sign','公交站牌','Bus Stop Sign','圆形站标加时刻表')
def _(k): k.add(cyl(.15,.05,IR,n=18)); k.add(cyl(.025,2.5,'#8a94a2',n=12)); k.add(cyl(.24,.03,BL,n=30,base=False).rot('x',90).at(0,2.5,0),'t'); k.add(cyl(.20,.034,WH,n=30,b=.001,base=False).rot('x',90).at(0,2.5,0),False); k.add(box(.23,.16,.040,BL,.012,False).at(0,2.52,0),False); [k.add(box(.055,.055,.043,WH,.004,False).at(x,2.545,0),False) for x in(-.07,0,.07)]; [k.add(cyl(.022,.044,'#23272f',n=10,base=False).rot('x',90).at(x,2.445,0),False) for x in(-.07,.07)]; k.add(box(.36,.55,.03,WH,.008).at(0,1.35,.02),'b'); k.add(box(.36,.09,.034,BL,.003).at(0,1.81,.02),False); [text_bar(k,-.02 if i%2 else .02,1.73-i*.06,.038,.26,'#a9b4bf',.018) for i in range(6)]
@fa('bus-shelter','候车亭','Bus Shelter','玻璃候车亭，带长凳和广告灯箱')
def _(k):
    for x in(-1.55,1.55): k.add(box(.09,2.45,.09,IR,.01).at(x,0,-.55)); k.add(box(.07,2.40,.07,IR,.01).at(x,0,.45),False if x>0 else None)
    k.add(box(3.40,.09,1.50,IR,.02).at(0,2.42,0)); k.add(box(3.30,.02,1.40,'e#fff4d8',.0).at(0,2.40,0),False); k.add(box(2.98,1.85,.02,'g#cfe6ee',0).at(0,.35,-.55),'back'); [k.add(box(3.02,.05,.04,IR,.004).at(0,y,-.55),False) for y in(.32,1.25,2.2)]; k.add(box(.14,1.80,1.0,IR,.02).at(1.55,.30,-.05)); [k.add(box(.012,1.62,.84,('e#f2c86a','e#8fc7d8')[i],.002).at(1.55+s*.071,.39,-.05),False) for i,s in enumerate((-1,1))]; k.add(ext([(0,.35),(-.10,.05),(-.32,.05),(-.14,-.12),(-.2,-.38),(0,-.2),(.2,-.38),(.14,-.12),(.32,.05),(.10,.05)],.016,RD,0).rot('y',-90).at(1.475,1.25,-.05),False)
    k.add(planks(1.9,.36,.035,4,WL).at(-.35,.44,-.28),'s'); [k.add(box(.05,.44,.30,IR,.008).at(x,0,-.28),'s') for x in(-1.1,.4)]
@fa('traffic-light','红绿灯','Traffic Light','悬臂式红绿灯，绿灯亮')
def _(k):
    k.add(cyl(.14,.10,IR,n=18)); k.add(lathe([(.07,.08),(.055,3.4)],IR,14)); k.add(tube([(0,3.3,0),(.25,3.42,0),(1.6,3.45,0)],[.045,.04,.034],IR,10,16)); 
    def head(x,y,z): k.add(box(.30,.88,.22,'#23272f',.04).at(x,y,z)); [(k.add(cyl(.095,.03,c,n=20,base=False).rot('x',90).at(x,y+.73-i*.28,z+.115),False),k.add(tube([(.11*math.cos(t),.11*math.sin(t),0) for t in np.linspace(.1,PI-.1,9)],.012,'#23272f',6,14,flat=5).sc(1,1,1).at(x,y+.72-i*.28,z+.165),False)) for i,c in enumerate(('#7a2f2c','#80642a','e#4fe08a'))]
    head(1.55,2.62,.12); head(0,1.75,.16); k.add(box(.05,.05,.10,IR).at(1.55,3.40,.05),False)
def signpole(k,h): k.add(cyl(.025,h,'#8a94a2',n=10)); k.add(cyl(.10,.03,IR,n=16))
@fa('stop-sign','停车标志','Stop Sign','八角形停车让行标志')
def _(k): signpole(k,2.35); o=lambda r,d,c:ext([(r*math.cos(t),r*math.sin(t)) for t in np.arange(8)*TAU/8+PI/8],d,c,.004); k.add(o(.32,.022,WH).at(0,2.3,.035)); k.add(o(.29,.026,RD).at(0,2.3,.035),False); word(k,'STOP',0,2.3,.049,.15,WH,.020)
@fa('wooden-signpost','木路标','Wooden Signpost','指向三个方向的木头路标',themes=('户外','奇幻'))
def _(k):
    k.add(tube([(0,0,0),(.01,1.0,0),(0,2.1,0)],[.055,.05,.045],WD,9,10)); rk(k,[(.10,.05,.10,1,.7,1),(-.09,.06,.08,1,.7,1),(0,-.11,.09,1,.7,1)],s0=5,hull=False)
    for y,a,w,s,c in((1.82,12,.62,1,WL),(1.56,-28,.55,-1,tone(WL,-.08)),(1.31,40,.50,1,WL)): p=[(-.12,-.09),(w-.10,-.09),(w,.0),(w-.10,.09),(-.12,.09),(-.10,.02)]; k.add(ext(p,.035,c,.007).sc(s,1,1).at(0,y,.06).rot('y',a)); [k.add(sph(.009,SD,8,5).at(0,y+q,.082).rot('y',a),False) for q in(-.045,.045)]; [k.add(box(L,.018,.004,WK,0,False).at(s*(w*.42),y+q,.0785).rot('y',a),False) for L,q in((w*.5,.022),(w*.36,-.022))]
@fa('notice-board','告示牌','Notice Board','村口木告示牌，贴着任务单',themes=('奇幻','户外'))
def _(k):
    [k.add(box(.09,1.9,.09,WD,.014).at(s*.68,0,0)) for s in(-1,1)]; k.add(planks(1.30,.05,.80,1,WL,axis='x').at(0,.85,0) if 0 else join([box(1.30,.155,.05,(WL,tone(WL,-.07))[i%2],.006).at(0,.80+i*.16,0) for i in range(5)])); [k.add(box(.95,.045,.34,'#9c4740',.01).rot('z',s*-24).at(s*.40,1.88,0),'roof') for s in(-1,1)]
    g=np.random.default_rng(4)
    for i,(x,y,w,h,a,c) in enumerate(((-.40,1.32,.26,.34,4,'#f5ecd6'),(-.05,1.36,.24,.30,-5,'#fff8e8'),(.36,1.30,.30,.38,3,'#f0e2c0'),(-.32,.99,.30,.22,-4,'#fff8e8'),(.10,.99,.22,.28,6,'#f5ecd6'),(.44,.95,.20,.20,-8,'#f3d9d0'))): T=lambda m:m.rot('z',a).at(x,y,.030); k.add(T(box(w,h,.004,c,0,False)),False); [k.add(T(box(w*(.7-.15*(j%3)),.012,.002,'#a08a6a',0,False).at(0,h*.18-j*.045,.003)),False) for j in range(int(h/.075))]; k.add(sph(.012,(RD,YL,BL)[i%3],8,5).at(x,y+h/2-.03,.036),False)
@fa('traffic-cone','路锥','Traffic Cone','橙白反光路锥',themes=('城市',))
def _(k): k.add(box(.36,.03,.36,'#e8702e',.008)); k.add(lathe([(.135,.03),(.105,.20),(.070,.38),(.060,.44),(.028,.66),(.022,.675),(0,.675)],'#e8702e',20,['#e8702e',WH,'#e8702e',WH,'#e8702e','#e8702e']))
@fa('road-barrier','路障','Road Barrier','红白相间的施工路障，带警示灯',themes=('城市',))
def _(k):
    for y in(.55,.85):
        k.add(box(1.5,.18,.03,WH,.004).at(0,y,0),'b'); [k.add(ext([(-.06,-.09),(.05,-.09),(.12,.09),(.01,.09)],.034,RD,0).at(-.62+i*.245,y+.09,0),False) for i in range(6)]
    [k.add(tube([(s*.62,1.08,0),(s*.62,0,z)],.018,IR,6),f'{s}') for s in(-1,1) for z in(-.28,.28)]; [k.add(join([cyl(.05,.04,IR,n=14),lathe([(.045,.04),(.045,.10),(.02,.13),(0,.135)],'e#ffb52e',14)]).at(s*.62,1.06,0),False) for s in(-1,1)]
@fa('manhole-cover','井盖','Manhole Cover','铸铁圆井盖',themes=('城市',))
def _(k): k.add(cyl(.40,.03,'#5a626e',n=36,b=.006)); k.add(torus(.34,.010,'#7a8490',36,6).at(0,.030,0),False); [k.add(box(.07,.012,.07,'#7a8490',.004).at(-.24+.12*i,.028,-.24+.12*j),False) for i in range(5) for j in range(5) if (i-2)**2+(j-2)**2<7]
FN=dict(themes=('户外','农场'))
@fa('wooden-fence','木栅栏','Wooden Fence','乡村横杆木栅栏，可拼接',**FN)
def _(k): [k.add(lathe([(.065,0),(.060,1.0),(.04,1.06),(0,1.08)],WD,9).at(x,0,0)) for x in(-.95,0,.95)]; [k.add(tube([(-1.08,y+.01,.03),(0,y,.045),(1.08,y-.01,.03)],[.040,.045,.040],WL,8,8,flat=.7)) for y in(.38,.80)]
@fa('picket-fence','白色尖桩栅栏','Picket Fence','花园白色尖桩栅栏，可拼接',**FN)
def _(k): [k.add(ext([(-.045,0),(.045,0),(.045,.78),(0,.86),(-.045,.78)],.022,WH,.005).at(-.875+i*.125*1.0,0,.028),'p') for i in range(15)]; [k.add(box(2.0,.07,.03,WH,.006).at(0,y,0),'p') for y in(.18,.56)]; [k.add(box(.09,.92,.09,WH,.012).at(s*.97,0,-.02),'p') for s in(-1,1)]
@fa('iron-fence','铁艺栏杆','Iron Fence','黑色铁艺尖头栏杆，可拼接',themes=('城市','花园'))
def _(k): [k.add(join([cyl(.011,1.22,IR,n=8,b=0),lathe([(.012,1.20),(.028,1.25),(0,1.36)],GD if 0 else IR,8)]).at(-.90+i*.15,0,0),'f') for i in range(13)]; [k.add(box(2.0,.04,.03,IR,.006).at(0,y,0),'f') for y in(.12,1.04)]; [k.add(join([box(.10,1.35,.10,IR,.014),sph(.06,IR,12,8).at(0,1.40,0)]).at(s*.99,0,0),f'{s}') for s in(-1,1)]; [k.add(torus(.052,.007,IR,16,6).rot('x',90).at(-.825+i*.15,.96,0),False) for i in range(12)]
@fa('stone-wall','石墙','Stone Wall','毛石砌的矮墙，可拼接',themes=('户外','古风'))
def _(k):
    g=np.random.default_rng(6)
    for r in range(4):
        x=-1.0
        while x<.98: w=min(g.uniform(.22,.42),1.0-x); w=1.0-x if 1.0-x-w<.15 else w; k.add(box(w-.012,.215,.34+g.uniform(-.03,.03),tone('#aaa498',g.uniform(-.16,.14)),.035).at(x+w/2,r*.21,g.uniform(-.01,.01)),'w'); x+=w
    [k.add(box(.49,.07,.44,'#c0bab0',.02).at(-.75+i*.5,.84,0),'w') for i in range(4)]; [k.add(blob(r,GL,i,(1.6,.4,1),.12,3,1).at(x,.90,.06),False) for i,(x,r) in enumerate(((-.5,.09),(.62,.07)))]
@fa('bamboo-fence','竹篱笆','Bamboo Fence','竹竿绑扎的篱笆，可拼接',themes=('古风','户外'))
def _(k): b='#b9a656'; g=np.random.default_rng(1); [k.add(join([cyl(.026,h:=g.uniform(1.12,1.24),(b,tone(b,.12),tone(b,-.1))[i%3],n=9,b=.004)]+[torus(.0265,.004,tone(b,-.25),9,5).at(0,y,0) for y in(.3+.05*(i%3),.75+.04*(i%2))]).at(-.95+i*.0905,0,0),'f') for i in range(22)]; [k.add(cyl(.024,2.02,b,n=9,base=False).rot('z',90).at(0,y,s*.045),'f') for y in(.28,.90) for s in(-1,1)]; [k.add(torus(.052,.007,WK,10,5,1.0).rot('x',90).rot('y',45).at(x,y,0),False) for x in(-.86,-.32,.23,.77) for y in(.28,.90)]
@fa('chain-link-fence','铁丝网','Chain-link Fence','菱形铁丝网围栏，可拼接',themes=('城市',),q=.0009)
def _(k):
    [k.add(cyl(.032,1.95,'#8a94a2',n=12).at(s*1.0,0,0),'f') for s in(-1,1)]; [k.add(cyl(.022,2.0,'#8a94a2',n=10,base=False).rot('z',90).at(0,y,0),'f') for y in(.08,1.88)]; n=16;W,H=1.94,1.76
    for i in range(-n,n+1):
        for s in(-1,1):
            x0=i*W/n; pts=[]; 
            for t in(0,1): pts.append([x0+s*t*H,.10+t*H])
            (a,ya),(b,yb)=pts; m=(yb-ya)/(b-a); L,R=max(min(a,b),-W/2),min(max(a,b),W/2)
            if R-L>.05: k.add(tube([(L,ya+m*(L-a),s*.004),(R,ya+m*(R-a),s*.004)],.0045,'#b5bec8',4,cap=False),False)
@fa('fence-gate','木栅栏门','Fence Gate','带斜撑的木栅栏门',**FN)
def _(k): [k.add(join([box(.13,1.35,.13,WD,.018),lathe([(.10,1.35),(.10,1.38),(0,1.48)],WD,4).rot('y',45)]).at(s*.70,0,0)) for s in(-1,1)]; [k.add(box(1.22,.11,.035,WL,.008).at(0,.18+i*.235,0),'g') for i in range(4)]; [k.add(box(.09,.98,.045,WL,.008).at(x,.12,0),'g') for x in(-.57,.57)]; k.add(box(1.36,.09,.03,tone(WL,-.08),.006,False).rot('z',33).at(0,.60,.03),False); [k.add(box(.16,.035,.012,IR,.003).at(-.62,y,.028),False) for y in(.22,.93)]; k.add(torus(.035,.007,IR,16,6).rot('x',90).at(.56,.70,.04),False)
@fa('water-well','水井','Water Well','石砌水井，木架上挂着水桶',themes=('古风','农场'))
def _(k):
    n=12;g=np.random.default_rng(2)
    for r in range(3): [k.add(box(.36,.225,.20,tone('#aaa498',g.uniform(-.14,.12)),.035).at(0,r*.22,.60).rot('y',360*(i+.5*(r%2))/n),f'{i%6}') for i in range(n)]
    [k.add(box(.40,.07,.28,'#c0bab0',.02).at(0,.66,.60).rot('y',360*i/n),False) for i in range(n)]; k.add(cyl(.50,.03,'#4a8aa8',n=24).at(0,.34,0),'w'); [k.add(box(.10,1.75,.10,WD,.016).at(s*.60,.40,0),f'p{s}') for s in(-1,1)]; k.add(cyl(.055,1.30,WL,n=12,base=False).rot('z',90).at(0,1.62,0),'p'); [k.add(torus(.062,.010,'#d9c49a',14,6).rot('z',90).at(-.08+i*.02,1.62,0),False) for i in range(9)]; k.add(tube([(.68,1.62,0),(.78,1.62,0),(.78,1.46,0),(.88,1.46,0)],.014,IR,6,12),False); k.add(cyl(.008,.55,'#d9c49a',n=6,b=0).at(0,1.05,0),False); k.add(bucket(.13,.22).at(0,.80,0),'b')
    for s in(-1,1): [k.add(box(1.62,.03,.20,('#a8523f','#96463a')[i%2],.006).rot('x',s*38).at(0,2.50-.115*i,s*(.075+.148*i)),'roof') for i in range(5)]
def bucket(r,h,c=WL): return join([lathe([(r*.80,0),(r,h),(r*.90,h),(r*.72,h*.12),(0,h*.12)],c,16),torus(r*.86,.008,IR,18,6).at(0,h*.22,0),torus(r*.985,.008,IR,18,6).at(0,h*.80,0),tube([(-r,h*.92,0),(-r*.8,h*1.5,0),(0,h*1.75,0),(r*.8,h*1.5,0),(r,h*.92,0)],.006,IR,6,16)])
@fa('hand-pump','手压水泵','Hand Pump','老式手压水井',themes=('农场','户外'))
def _(k): c='#4a7a6a'; k.add(box(.60,.12,.60,'#b5afa3',.02)); k.add(lathe([(.09,.12),(.09,.15),(.055,.17),(.055,.62),(.085,.66),(.085,.92),(.095,.94),(.05,.98),(0,.985)],c,18)); k.add(tube([(0,.84,.06),(0,.86,.20),(0,.80,.28),(0,.72,.29)],[.032,.030,.030,.034],c,12,14)); k.add(tube([(0,.96,0),(0,1.12,-.03)],.014,c,8),False); k.add(tube([(0,1.10,.05),(0,1.14,-.05),(0,1.0,-.34),(0,.66,-.48)],[.014,.016,.015,.018],IR,8,16)); k.add(bucket(.14,.22,'#8a94a2').at(0,.12,.30) if 0 else bucket(.13,.20,'#8a94a2').at(0,.0,.46),'b')
@fa('fountain','喷泉','Fountain','两层石雕喷泉，水柱半透明',themes=('城市','花园'))
def _(k):
    s='#cfc9bd'; k.add(lathe([(1.55,0),(1.55,.10),(1.42,.14),(1.42,.46),(1.55,.50),(1.55,.58),(1.36,.58),(1.30,.52),(1.30,.16),(0,.16)],s,36),'basin'); k.add(cyl(1.31,.02,'#7fc4dc',n=36,b=0).at(0,.44,0),False); k.add(lathe([(.30,.16),(.26,.40),(.14,.55),(.12,.95),(.20,1.05),(.70,1.18),(.76,1.25),(.70,1.27),(.60,1.22),(0,1.18)],s,28)); k.add(cyl(.62,.02,'#7fc4dc',n=28,b=0).at(0,1.215,0),False); k.add(lathe([(.10,1.18),(.08,1.45),(.12,1.52),(.32,1.62),(.35,1.66),(.30,1.67),(0,1.60)],s,24)); k.add(cyl(.28,.015,'#7fc4dc',n=22,b=0).at(0,1.645,0),False); w='g#c4ecf8'; k.add(tube([(0,1.62,0),(0,2.15,0)],[.035,.012],w,8),False); [k.add(tube([(0,2.10,0),(.12,2.12,0),(.22,1.95,0),(.27,1.66,0)],[.014,.018,.020,.016],w,6,12).rot('y',i*60),False) for i in range(6)]; [k.add(tube([(.32,1.66,0),(.44,1.62,0),(.54,1.45,0),(.58,1.23,0)],[.014,.02,.022,.018],w,6,10).rot('y',i*45),False) for i in range(8)]; [k.add(tube([(.73,1.27,0),(.90,1.20,0),(1.02,.90,0),(1.07,.46,0)],[.016,.022,.026,.022],w,6,12).rot('y',i*36),False) for i in range(10)]
@fa('stone-lantern','石灯笼','Stone Lantern','日式庭院石灯笼',themes=('古风','花园'))
def _(k): s='#a9a59a'; k.add(lathe([(.24,0),(.24,.07),(.16,.13)],s,6)); k.add(lathe([(.09,.12),(.075,.35),(.085,.60)],s,14)); k.add(lathe([(.10,.58),(.21,.68),(.21,.73)],s,6)); [k.add(box(.035,.22,.035,s,.006).at(0,.73,.155).rot('y',60*i),'l') for i in range(6)]; k.add(cyl(.105,.20,'e#ffdf96',n=6,b=0).at(0,.74,0),False); k.add(lathe([(.19,.94),(.34,.97),(.34,1.0),(.20,1.09),(.08,1.17),(0,1.18)],s,6)); k.add(lathe([(.05,1.16),(.065,1.20),(.05,1.25),(0,1.30)],s,12)); k.add(blob(.10,GL,3,(1.4,.35,1),.1,3,1).at(.08,1.09,.08),False)
@fa('swing-set','秋千','Swing Set','双人秋千架',themes=('游乐场','户外'))
def _(k):
    for s in(-1,1): [k.add(tube([(s*1.35,2.15,0),(s*1.55,0,z)],.040,RD,10),f'{s}') for z in(-.62,.62)]; k.add(cyl(.022,.70,YL,n=8,base=False).rot('x',90).at(s*1.46,.98,0),False)
    k.add(cyl(.045,2.80,RD,n=12,base=False).rot('z',90).at(0,2.15,0))
    for x in(-.58,.58): k.add(box(.50,.035,.20,BL,.012).at(x,.46,0)); [k.add(cyl(.009,1.66,'#8a94a2',n=6,b=0).at(x+q,.48,0),False) for q in(-.21,.21)]; [k.add(torus(.05,.012,YL,12,6).rot('z',90).at(x+q,2.15,0),False) for q in(-.21,.21)]
@fa('playground-slide','滑梯','Playground Slide','儿童滑梯',themes=('游乐场','户外'))
def _(k):
    W=.50;P=np.array([(1.42,-.55),(1.40,-.35),(1.05,.15),(.62,.70),(.30,1.15),(.24,1.60)])
    cs=CubicSpline(np.linspace(0,1,6),P); n=18; Q=cs(np.linspace(0,1,n)); D=cs(np.linspace(0,1,n),1); D/=np.linalg.norm(D,axis=1,keepdims=True); up=np.c_[-D[:,1]*-1,D[:,0]*-1]; up=np.c_[np.abs(D[:,1]),-D[:,0]*np.sign(D[:,1])]
    sec=[(-W/2-.03,.16),(-W/2,.16),(-W/2+.01,.02),(W/2-.01,.02),(W/2,.16),(W/2+.03,.16),(W/2+.03,-.02),(-W/2-.03,-.02)]; v=[];f=[];cc=[]
    for (y,z),(uy,uz) in zip(Q,up): v+=[(a,y+b*uy,z+b*uz) for a,b in sec]
    for i in range(n-1):
        for j in range(8): a=i*8+j;b=i*8+(j+1)%8; f.append((a,b,b+8,a+8)); cc.append(tone(YL,.25) if j==2 else YL)
    e=(n-1)*8; f+=[q[::-1] for q in((0,1,2,7),(2,3,6,7),(3,4,5,6))]+[tuple(e+x for x in q) for q in((0,1,2,7),(2,3,6,7),(3,4,5,6))];cc+=[YL]*6; m=M(v,f,cc); k.add(m.flip() if _vol6(m)<0 else m,'slide'); k.add(box(.62,.05,.55,BL,.012).at(0,1.36,-.80)); [k.add(cyl(.028,2.02 if z<-.9 else 1.95,RD,n=10).at(s*.30,0,z),f'{s}{z}') for s in(-1,1) for z in(-1.05,-.56)]; [k.add(tube([(s*.30,1.95,-.56),(s*.30,1.98,-.8),(s*.30,2.0,-1.05)],.022,RD,8,6),False) for s in(-1,1)]; [k.add(cyl(.02,.60,'#8a94a2',n=8,base=False).rot('z',90).at(0,.25+i*.27,-1.05-.0*i),False) for i in range(4)]; [k.add(tube([(s*.18,.70,.62),(s*.22,0,.62)],.022,RD,8),False) for s in(-1,1)]
def _vol6(m):
    s=0
    for f in m.f:
        for i in range(1,len(f)-1): s+=np.dot(m.v[f[0]],np.cross(m.v[f[i]],m.v[f[i+1]]))
    return s
@fa('seesaw','跷跷板','Seesaw','双人跷跷板',themes=('游乐场','户外'))
def _(k): k.add(ext([(-.30,0),(.30,0),(.08,.46),(-.08,.46)],.24,RD,.02)); k.add(cyl(.035,.42,IR,n=12,base=False).rot('x',90).at(0,.46,0),False); T=lambda m:m.rot('z',9).at(0,.50,0); k.add(T(box(2.60,.05,.22,YL,.012,False))); [k.add(T(box(.34,.04,.28,BL,.014,False).at(s*1.12,.045,0)),False) for s in(-1,1)]; [k.add(T(tube([(s*.84,.0,-.10),(s*.84,.26,-.10),(s*.84,.26,.10),(s*.84,.0,.10)],.014,IR,8,16,normal=(1,0,0))),False) for s in(-1,1)]
@fa('sandbox','沙坑','Sandbox','木框沙坑，有沙堡、小桶和铲子',themes=('游乐场','户外'))
def _(k):
    [k.add(box(1.70,.22,.12,(RD,YL)[i],.02).at(0,0,s*.79)) for i,s in enumerate((-1,1))]; [k.add(box(.12,.22,1.46,(BL,'#4f8a4a')[i],.02).at(s*.79,0,0)) for i,s in enumerate((-1,1))]; k.add(box(1.48,.13,1.48,'#ecd48f',.0),'sand'); k.add(blob(.35,'#ecd48f',2,(1.2,.35,1),.08,2,2).at(-.25,.12,-.2),False); [k.add(lathe([(.09,0),(.08,.15),(.06,.15),(.06,.13),(0,.13)],'#e3c67a',12).at(x,.20,z),False) for x,z in((-.38,-.28),(-.12,-.28),(-.25,-.08))]; k.add(cyl(.004,.14,WD,n=5,b=0).at(-.25,.32,-.08),False); k.add(ext([(0,0),(.09,.03),(0,.06)],.004,RD,0).at(-.25,.40,-.08),False); k.add(bucket(.08,.14,BL).at(.38,.13,.25),False); k.add(join([cyl(.010,.16,YL,n=8),box(.07,.10,.012,YL,.004).at(0,-.10,0)]).rot('x',62).at(.12,.17,.42),False)
@fa('climbing-dome','攀爬架','Climbing Dome','半球形攀爬架',themes=('游乐场','户外'))
def _(k):
    R=1.4;v,f=ico(1);v=v@np.array([[1,0,0],[0,.8507,-.5257],[0,.5257,.8507]]).T if 0 else v; E=set()
    q=[(x*R,max(y,-.02)*R,z*R) for x,y,z in v]; N={i for i,(x,y,z) in enumerate(v) if y>-.35}
    for a,b,c in f:
        for i,j in((a,b),(b,c),(c,a)):
            if i in N and j in N: E.add((min(i,j),max(i,j)))
    cl=(RD,YL,BL,'#4f8a4a')
    for n,(i,j) in enumerate(sorted(E)): k.add(tube([q[i],q[j]],.022,cl[n%4],8),False)
    [k.add(sph(.036,IR,10,7).at(*q[i]),'d') for i in N]
@fa('basketball-hoop','篮球架','Basketball Hoop','户外篮球架',themes=('运动','城市'),q=.0012)
def _(k):
    k.add(box(.9,.16,.7,IR,.03).at(0,0,-1.3)); k.add(tube([(0,.1,-1.3),(0,2.4,-1.25),(0,3.1,-.75),(0,3.15,-.15)],[.09,.08,.07,.06],BL,12,24)); k.add(box(1.80,1.05,.04,WH,.01).at(0,2.90,-.08)); [k.add(box(*a,.004,RD,0,False).at(*p,-.058),False) for a,p in(((.60,.045),(0,3.48)),((.60,.045),(0,3.08)),((.045,.44),(-.28,3.28)),((.045,.44),(.28,3.28)),((1.72,.04),(0,3.92)),((1.72,.04),(0,2.94)),((.04,1.0),(-.86,3.43)),((.04,1.0),(.86,3.43)))]; k.add(torus(.225,.012,'#e8702e',28,8).at(0,3.05,.20)); k.add(box(.12,.10,.10,'#e8702e').at(0,3.0,-.03),False)
    for i in range(12):
        for s in(-1,1): P=[]; [P.append((R*math.sin(a),y,.20+R*math.cos(a))) for j,(R,y) in enumerate(((.225,3.05),(.19,2.90),(.15,2.75),(.13,2.62))) for a in [TAU*(i+s*j*.5)/12]]; k.add(tube(P,.0045,WH,4,7,cap=False),False)
@fa('soccer-goal','足球门','Soccer Goal','带球网的小型足球门',themes=('运动','户外'),q=.0010)
def _(k):
    W,H,D=3.0,2.0,1.1; [k.add(cyl(.05,H,WH,n=14).at(s*W/2,0,0)) for s in(-1,1)]; k.add(cyl(.05,W+.1,WH,n=14,base=False).rot('z',90).at(0,H,0)); [k.add(tube([(s*W/2,H-.03,-.02),(s*W/2,H-.05,-.45),(s*W/2,.03,-D),(s*W/2,.03,0)],.024,'#a9b4bf',8,26,normal=(1,0,0)),f'n{s}') for s in(-1,1)]; k.add(cyl(.024,W,'#a9b4bf',n=8,base=False).rot('z',90).at(0,.03,-D),False)
    pr=lambda t:(np.interp(t,[0,.25,1],[H-.03,H-.05,.05]),np.interp(t,[0,.25,1],[-.03,-.45,-D+.01])); [k.add(tube([(x,*pr(t)) for t in(0,.12,.25,.5,.75,1)],.006,WH,4,12,cap=False),False) for x in np.linspace(-W/2+.15,W/2-.15,18)]; [k.add(tube([(-W/2,*pr(t)),(W/2,*pr(t))],.006,WH,4,cap=False),False) for t in np.linspace(.06,.95,13)]
@fa('parasol-set','遮阳伞','Parasol','条纹沙滩遮阳伞',themes=('海滩','户外'))
def _(k):
    k.add(blob(.35,'#ecd9a4',2,(1,.25,1),.08,2,1),False); k.add(cyl(.025,2.25,WH,n=10)); n=8;v=[(0,2.45,0)];f=[];cc=[]; m=6
    for i in range(1,m+1):
        for j in range(n*3): t=i/m;a=TAU*j/(n*3);R=1.15*math.sin(t*1.25)/math.sin(1.25)*(1-.045*abs(math.sin(a*n/2))**.5*0+.0); y=2.45-.62*t**1.9+.05*(1-abs(math.cos(a*n/2)))*t; v.append((R*math.sin(a),y,R*math.cos(a)))
    w=n*3;cl=lambda j:(RD,WH)[(j//3)%2]
    for j in range(w): f.append((0,1+j,1+(j+1)%w));cc.append(cl(j))
    for i in range(m-1):
        for j in range(w): a=1+i*w+j;b=1+i*w+(j+1)%w; f.append((a,a+w,b+w,b));cc.append(cl(j))
    b=len(v);v+=[(x*.99,y-.02,z*.99) for x,y,z in v]; f+=[tuple(x+b for x in q[::-1]) for q in f];cc+=[tone(c,-.12) for c in cc]
    for j in range(w): a=1+(m-1)*w+j;c=1+(m-1)*w+(j+1)%w; f.append((a,a+b,c+b,c));cc.append(cl(j))
    k.add(M(v,f,cc),'top'); k.add(sph(.04,YL,10,7).at(0,2.48,0),False)
@fa('beach-chair','沙滩椅','Beach Chair','木架帆布躺椅',themes=('海滩','户外'))
def _(k):
    [k.add(tube([(s*.29,.0,.62),(s*.29,.92,-.52)],.020,WL,6),f'a{s}') for s in(-1,1)]; [k.add(tube([(s*.26,.02,-.42),(s*.26,.46,.44)],.020,WL,6),f'b{s}') for s in(-1,1)]; [k.add(cyl(.018,.60,WL,n=8,base=False).rot('z',90).at(0,y,z),False) for y,z in((.92,-.52),(.46,.44),(.06,.55))]
    n=16;v=[];f=[];cc=[];P=[(0,.44,.44),(0,.20,.05),(0,.42,-.25),(0,.92,-.52)];cs=CubicSpline(np.linspace(0,1,4),np.array(P)); m=8
    for i in range(n+1):
        for j in range(m+1): p=cs(i/n); v.append((-.255+.51*j/m,p[1],p[2]))
    b=len(v);v+=[(x,y-.012,z) for x,y,z in v]
    for i in range(n):
        for j in range(m): a=i*(m+1)+j;q=(a,a+1,a+m+2,a+m+1);c=(BL,WH)[j%2]; f+=[q,tuple(x+b for x in q[::-1])];cc+=[c,tone(c,-.1)]
        for j in(0,m): a=i*(m+1)+j;q=(a,a+m+1,a+m+1+b,a+b);f.append(q if j==0 else q[::-1]);cc.append(WH)
    k.add(M(v,f,cc),'c')
@fa('camping-tent','帐篷','Camping Tent','双人露营帐篷，门帘掀开',themes=('户外','露营'))
def _(k):
    c='#e08a3f'; W,H,L=1.05,1.35,2.1; 
    for s in(-1,1): k.add(ext([(0,0),(L,0),(L,.03),(0,.03)],.03,c,0).at(0,0,0),False) if 0 else None; m=M([(0,H,-L/2),(0,H,L/2),(s*W,0,L/2),(s*W,0,-L/2),(0,H-.05,-L/2),(0,H-.05,L/2),(s*(W-.05),0,L/2),(s*(W-.05),0,-L/2)],[(0,1,2,3),(7,6,5,4),(0,3,7,4),(1,5,6,2),(0,4,5,1),(3,2,6,7)],[c,'#8a5a2e',c,WH,c,c]); k.add(m if s>0 else m.flip(),f'{s}')
    k.add(outward(M([(0,H-.04,-L/2+.02),(-W+.04,0,-L/2+.02),(W-.04,0,-L/2+.02),(0,H-.04,-L/2+.05),(-W+.04,0,-L/2+.05),(W-.04,0,-L/2+.05)],[(0,1,2),(3,4,5),(0,1,4,3),(0,2,5,3),(1,2,5,4)],tone(c,-.12))),'b'); [k.add(outward(M([(0,H-.06,L/2-.02),(s*(W-.05),0,L/2-.02),(s*.62,0,L/2+.02),(s*.30,.62,L/2+.06),(0,H-.06,L/2-.05),(s*(W-.05),0,L/2-.05),(s*.62,0,L/2-.01),(s*.30,.62,L/2+.03)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'#f0c07a')),False) for s in(-1,1)]; k.add(box(2*W-.1,.02,L-.06,'#4f6a5a',.004),'f'); [k.add(cyl(.022,H+.06,IR,n=8).at(0,0,z),False) for z in(-L/2,L/2)]; [k.add(tube([(0,H,z),(0,.02,z*1.65)],.006,WH,4),False) for z in(-L/2,L/2)]; k.add(soft(.55,.10,1.6,BL).at(-.32,.02,-.05),False); k.add(soft(.55,.10,1.6,'#4f8a4a').at(.32,.02,-.05),False)
@fa('campfire','篝火','Campfire','石头围着的篝火，火焰发光',themes=('户外','露营'))
def _(k): rk(k,[(.42*math.sin(a),.42*math.cos(a),.10+.02*(i%3),1,.8,1) for i,a in enumerate(np.arange(10)*TAU/10)],s0=3,hull='r'); k.add(cyl(.34,.02,'#4a403a',n=20),False); [k.add(tube([(.30*math.sin(a),.04,.30*math.cos(a)),(0,.30,0)],[.045,.038],(WD,WK)[i%2],8),'w') for i,a in enumerate(np.arange(5)*TAU/5)]; [k.add(flame(r,h).rot('y',a).at(x,.08,z),False) for x,z,r,h,a in((0,0,.16,.62,0),(.10,.04,.10,.40,80),(-.09,.05,.10,.44,200))]
@fa('scarecrow','稻草人','Scarecrow','戴草帽的稻草人',themes=('农场','户外'))
def _(k):
    s='#e0be6a'; k.add(cyl(.035,1.75,WD,n=8)); k.add(cyl(.028,1.50,WD,n=8,base=False).rot('z',90).at(0,1.32,0),'a'); k.add(lathe([(.20,.72),(.24,.80),(.20,1.10),(.22,1.35),(.10,1.44),(0,1.45)],'#b5483f',14),'b'); [k.add(tube([(q*.14,1.34,0),(q*.40,1.33,0),(q*.62,1.30,0)],[.10,.085,.095],'#b5483f',10,8),'a') for q in(-1,1)]; [k.add(tube([(q*.61,1.30,0),(q*.80,1.30+.05*math.cos(t),.05*math.sin(t))],[.014,.003],s,5),False) for q in(-1,1) for t in np.arange(7)*TAU/7]; k.add(torus(.215,.018,WK,18,6).at(0,.86,0),False); [k.add(tube([(.12*math.sin(t),.78,.12*math.cos(t)),(.20*math.sin(t),.55,.20*math.cos(t))],[.02,.004],s,5),False) for t in np.arange(14)*TAU/14]; k.add(sph(.16,'#ecd3a0',16,11,(1,1.05,1)).at(0,1.60,0),'h'); [k.add(cyl(.020,.01,'#3a2d26',n=10,base=False).rot('x',84).at(x,1.63,.150),False) for x in(-.055,.055)]; k.add(tube([(-.06,1.56,.148),(0,1.535,.158),(.06,1.56,.148)],.005,'#3a2d26',5,8),False); k.add(lathe([(0,0),(.012,.0),(0,.05)],'#e8853f',8).rot('x',90).at(0,1.59,.155),False); k.add(lathe([(.34,1.70),(.33,1.715),(.16,1.73),(.145,1.86),(.09,1.92),(0,1.93)],s,20),'h'); k.add(torus(.155,.014,RD,20,6).at(0,1.745,0),False); k.add(box(.11,.11,.012,YL,.002,False).rot('x',-8).at(.08,1.0,.212),False)
@fa('hay-bale','干草捆','Hay Bale','圆柱形大草捆',themes=('农场',))
def _(k): s='#dcb95e'; k.add(cyl(.62,1.1,s,n=26,b=.04,base=False).rot('z',90).at(0,.62,0)); [k.add(torus(.625,.010,'#b8904a',26,5).rot('z',90).at(x,.62,0),False) for x in(-.32,0,.32)]; [k.add(torus(r,.012,tone(s,-.15),22,5,.6).rot('z',90).at(q*.552,.62,0),False) for q in(-1,1) for r in(.12,.26,.40,.52)]; g=np.random.default_rng(1); [k.add(tube([(x,.0,z),(x+g.uniform(-.1,.1),.02+g.uniform(0,.05),z+g.uniform(-.1,.1))],.006,s,4),False) for x,z in g.uniform(-.75,.75,(22,2))]
@fa('windmill','小风车','Garden Windmill','农场抽水风车',themes=('农场','户外'))
def _(k):
    [k.add(tube([(sx*.55,0,sz*.55),(sx*.10,3.4,sz*.10)],[.035,.028],WL,6),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]
    for y in(.7,1.5,2.3): r=.55-.45*y/3.4; [k.add(box(2*r+.05,.045,.025,WL,.004).at(0,y,r).rot('y',a*90),False) for a in range(4)]
    k.add(box(.26,.22,.36,IR,.03).at(0,3.38,0)); k.add(cyl(.05,.22,IR,n=12,base=False).rot('x',90).at(0,3.49,.25),False); [k.add(M([(-.03,.10,0),(.05,.10,.03),(.15,.78,.07),(-.05,.80,-.01),(-.03,.10,-.012),(.05,.10,.018),(.15,.78,.058),(-.05,.80,-.022)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],(RD,WH)[i%2]).rot('z',-i*36).at(0,3.49,.36),'rotor') for i in range(10)]; k.add(sph(.075,YL,12,8).at(0,3.49,.38),False); k.add(tube([(0,3.49,-.15),(0,3.49,-.8)],.018,IR,6),False); k.add(ext([(0,-.16),(.42,-.24),(.42,.24),(0,.16)],.012,RD,.002).rot('y',90).at(0,3.49,-.75),'tail')
@fa('bird-house','鸟屋','Bird House','立柱上的小鸟屋',themes=('花园','户外'))
def _(k): k.add(cyl(.035,1.4,WD,n=9)); k.add(ext([(-.13,0),(.13,0),(.13,.22),(0,.36),(-.13,.22)],.24,'#7fb0c8',.01).at(0,1.40,0)); [k.add(box(.25,.022,.34,RD,.006,False).rot('z',s*-47).at(s*.085,1.70,.0),False) for s in(-1,1)]; k.add(cyl(.045,.006,'#3a2d26',n=16,base=False).rot('x',90).at(0,1.58,.121),False); k.add(torus(.047,.007,WH,18,6).rot('x',90).at(0,1.58,.122),False); k.add(cyl(.008,.09,WD,n=7,base=False).rot('x',90).at(0,1.50,.16),False); k.add(box(.30,.02,.34,WL,.006).at(0,1.385,.0),False)
@fa('dog-house','狗屋','Dog House','红顶小狗屋，带食盆',themes=('日常','户外'))
def _(k):
    W=.42; k.add(box(.96,.05,1.0,WD,.01)); [k.add(box(.03,.52,.86,WL,.006).at(s*(W-.015),.05,0),f'{s}') for s in(-1,1)]; k.add(ext([(-W,0),(W,0),(W,.52),(0,.86),(-W,.52)],.03,WL,.005).at(0,.05,-.415),'b'); n=9; k.add(ext([(-W,0),(-.19,0),(-.19,.30)]+[(.19*math.cos(t),.30+.17*math.sin(t)) for t in np.linspace(PI-.1,.1,n)]+[(.19,.30),(.19,0),(W,0),(W,.52),(0,.86),(-W,.52)],.03,WL,.005).at(0,.05,.415),'f'); [k.add(box(.62,.035,1.06,'#b5483f',.010).rot('z',s*-39).at(s*.235,.73,0),'r') for s in(-1,1)]; k.add(box(.09,.05,1.08,'#96382f',.012).at(0,.93,0),False); k.add(box(.26,.08,.012,WH,.004,False).at(0,.68,.435),False); k.add(cyl(.12,.05,BL,n=18,r2=.10).at(.62,0,.55),'d'); k.add(cyl(.085,.01,'#8a5a34',n=16).at(.62,.045,.55),False); k.add(ext([(-.10,-.015),(.10,-.015),(.10,.015),(-.10,.015)],.03,WH,.008).rot('x',-90).rot('y',30).at(.42,.018,.72),False); [k.add(sph(.024,WH,8,6).at(.42+s*.087+q*.012,.02,.72-s*.05+q*.02),False) for s in(-1,1) for q in(-1,1)]
@fa('beehive','蜂箱','Beehive','双层木蜂箱，有几只蜜蜂',themes=('农场','户外'))
def _(k):
    legs4(k,.48,.42,.22,.05,WD); k.add(box(.56,.04,.52,WD,.008).at(0,.20,.03),'b'); [k.add(box(.48,.25,.42,(WH,YL)[i],.012).at(0,.24+i*.255,0),'b') for i in range(2)]; k.add(box(.54,.06,.48,'#8a94a2',.014).at(0,.75,0),'b'); k.add(box(.24,.022,.01,'#3a2d26',.002,False).at(0,.265,.208),False); [k.add(box(.10,.02,.02,WD,.004,False).at(0,y,.215),False) for y in(.40,.655)]
    for x,y,z,a in((.18,.34,.34,20),(-.22,.50,.36,-40),(.10,.62,.42,70),(-.34,.80,.10,120)): k.add(join([sph(.022,YL,10,7,(1,1,1.5)),torus(.0215,.005,'#3a2d26',12,5).rot('x',90),torus(.018,.005,'#3a2d26',12,5).rot('x',90).at(0,0,-.018)]+[leaf(.035,.022,'#e8f2f6',-.1,.1,3,.3).rot('x',-35).rot('y',q*75).at(0,.018,0) for q in(-1,1)]).rot('y',a).at(x,y,z),False)
@fa('clothesline','晾衣绳','Clothesline','两根木杆的晾衣绳，晾着衣服',themes=('日常','户外'))
def _(k):
    [k.add(cyl(.035,1.9,WD,n=9).at(s*1.4,0,0)) for s in(-1,1)]; [k.add(box(.05,.05,.60,WD,.008).at(s*1.4,1.78,0),False) for s in(-1,1)]; [k.add(tube([(-1.4,1.82,z),(0,1.74,z),(1.4,1.82,z)],.005,WH,5,12),False) for z in(-.24,.24)]
    hang=lambda p,x,c,z=.24:(ext(p,.014,c,.003).warp(lambda v:v+np.c_[0*v[:,0],0*v[:,0],.02*np.sin(v[:,0]*14)*np.clip(-v[:,1]*2,0,1)]).at(x,1.755,z)); tee=[(-.18,0),(.18,0),(.32,-.12),(.26,-.22),(.19,-.17),(.19,-.58),(-.19,-.58),(-.19,-.17),(-.26,-.22),(-.32,-.12)]; k.add(hang(tee,-.85,'#6f9ac0'),False); k.add(hang([(-.17,0),(.17,0),(.18,-.72),(.03,-.72),(0,-.25),(-.03,-.72),(-.18,-.72)],-.12,'#3f5a7a'),False); k.add(hang([(-.36,0),(.36,0),(.36,-.62),(-.36,-.62)],.72,'#f0d4d8'),False); k.add(hang([(-.55,0),(.55,0),(.55,-.95),(-.55,-.95)],.1,WH,-.24),False); [k.add(box(.018,.06,.022,YL,.003).at(x,1.735,z),False) for x,z in((-1.0,.24),(-.70,.24),(-.25,.24),(.02,.24),(.42,.24),(1.03,.24),(-.42,-.24),(.62,-.24))]
@fa('vending-machine','自动售货机','Vending Machine','饮料自动售货机，灯箱发光',themes=('城市',))
def _(k):
    k.add(box(.95,1.83,.75,RD,.03)); k.add(box(.62,1.12,.02,'e#eef8fb',.004,False).at(-.10,1.16,.372),False); g=np.random.default_rng(1)
    for r in range(4): k.add(box(.62,.02,.03,'#a9b4bf',.002).at(-.10,.68+r*.27,.385),False); [k.add(cyl(.030,.14,(RD,'#4f8a4a',YL,BL,'#e8853f','#8a5ab0')[g.integers(6)],n=10,b=.008).at(-.36+i*.104,.70+r*.27,.40),False) for i in range(6)]
    k.add(box(.64,1.14,.008,'g#d6ecf4',.0,False).at(-.10,1.16,.435),False); k.add(box(.66,.03,.07,'#8a2f2a',.004).at(-.10,1.725,.40),False); k.add(box(.66,.03,.07,'#8a2f2a',.004).at(-.10,.565,.40),False); [k.add(box(.03,1.16,.07,'#8a2f2a',.004).at(-.10+s*.32,.58,.40),False) for s in(-1,1)]; k.add(box(.15,.10,.01,'e#7fe0a0',.003,False).at(.35,1.50,.378),False); [k.add(box(.035,.03,.012,WH,.004,False).at(.31+.045*(i%3),1.36-.045*(i//3),.378),False) for i in range(9)]; k.add(box(.10,.018,.012,'#23272f',.002,False).at(.35,1.14,.378),False); k.add(box(.50,.20,.03,'#23272f',.008,False).at(-.10,.34,.37),False); k.add(box(.86,.10,.02,WH,.004,False).at(0,.13,.372),False)
@fa('bike-rack','自行车架','Bike Rack','波浪形自行车停放架',themes=('城市',))
def _(k): P=[(-1.0,0,0)]; [P.extend([(-1.0+i*.4+.02,.62,0),(-1.0+i*.4+.20,.80,0),(-1.0+i*.4+.38,.62,0),(-1.0+i*.4+.40,.18 if i<4 else 0,0)]) for i in range(5)]; k.add(tube(P,.024,'#8a94a2',10,120)); [k.add(box(.16,.02,.16,IR,.004).at(s*1.0,0,0),False) for s in(-1,1)]
@fa('flagpole','旗杆','Flagpole','旗杆和飘扬的旗子，原创图案，可换色',themes=('城市','户外'))
def _(k):
    k.add(cyl(.45,.16,SN,n=6)); k.add(cyl(.30,.12,tone(SN,.12),n=6).at(0,.16,0)); k.add(lathe([(.045,.28),(.028,5.0)],'#c9d0d8',12)); k.add(sph(.06,GD,12,8).at(0,5.04,0),False); n,m=20,8;v=[];f=[]
    for i in range(n+1):
        for j in range(m+1): x=1.35*i/n; v.append((.03+x,4.85-.85*j/m-.06*(i/n)**2,.10*math.sin(x*5.2)*(i/n)**.6))
    b=len(v);v+=[(x,y,z-.012) for x,y,z in v];cc=[]
    for i in range(n):
        for j in range(m): a=i*(m+1)+j;q=(a,a+1,a+m+2,a+m+1);c='#f0b83a' if abs(i/n-.5)*1.35+abs(j/m-.5)*.9<.26 else '#3f8f88'; f+=[q,tuple(x+b for x in q[::-1])];cc+=[c,c]
    for i in range(n):
        for j in(0,m): a=i*(m+1)+j;q=(a,a+m+1,a+m+1+b,a+b);f.append(q if j==0 else q[::-1]);cc.append('#3f8f88')
    for j in range(m): a=n*(m+1)+j; f.append((a,a+1,a+1+b,a+b));cc.append('#3f8f88')
    k.add(M(v,f,cc),False)
@fa('market-stall','市集摊位','Market Stall','条纹棚顶的集市摊位，摆着蔬果筐',themes=('古风','城市'))
def _(k):
    W,D=1.9,1.1; [k.add(cyl(.035,2.15 if z<0 else 1.95,WD,n=9).at(s*W/2,0,z*D/2),f'{s}{z}') for s in(-1,1) for z in(-1,1)]; k.add(box(W,.05,.72,WL,.01).at(0,.80,.25),'t'); k.add(box(W-.05,.74,.04,WD,.008).at(0,.06,.56),'t'); [k.add(box(.21,.20,.02,(RD,WH)[i%2],.003).at(-W/2+.105+i*.211,.66,.592),False) for i in range(9)]
    n=9; [k.add(box(W*1.12/n,.03,1.38,(RD,WH)[i%2],.004,False).rot('x',9.5).at(-W*.56+W*1.12*(i+.5)/n,2.09,.05),'roof') for i in range(n)]; [k.add(ext([(-W*.56/n,0),(W*.56/n,0),(W*.56/n,-.10),(0,-.16),(-W*.56/n,-.10)],.02,(RD,WH)[i%2],.003).at(-W*.56+W*1.12*(i+.5)/n,1.985,.735),False) for i in range(n)]
    for x,c,r in((-.62,'#d8382f',.05),(0,'#e8853f',.055),(.62,'#6fae4f',.05)): k.add(lathe([(.17,0),(.22,.12),(.20,.12),(.16,.02),(0,.02)],'#c9a060',16).at(x,.85,.25),False); [k.add(sph(r,c,10,7).at(x+q*math.sin(a),.93+h,.25+q*math.cos(a)),False) for q,a,h in [(.12,TAU*i/6,.0) for i in range(6)]+[(.05,TAU*i/3+.4,.07) for i in range(3)]]
@fa('wooden-bridge','木桥','Wooden Bridge','微拱的小木桥',themes=('户外','古风'))
def _(k):
    L=3.2; y=lambda x:.42*(1-(2*x/L)**2); n=17; [k.add(box(L/n-.012,.05,1.25,(WL,tone(WL,-.08))[i%2],.008,False).rot('z',math.degrees(math.atan(-.42*8*x/L/L))).at(x,y(x)+.10,0),f'd{i//3}') for i in range(n) for x in[-L/2+L*(i+.5)/n]]; [k.add(tube([(x,y(x)+.03,s*.50) for x in np.linspace(-L/2,L/2,7)],.05,WD,6,18),False) for s in(-1,1)]
    for s in(-1,1): [k.add(cyl(.032,.72,WD,n=8).at(x,y(x)+.08,s*.58),f'r{s}') for x in(-1.45,-.75,0,.75,1.45)]; k.add(tube([(x,y(x)+.80,s*.58) for x in np.linspace(-1.55,1.55,7)],.036,WD,8,18),f'r{s}'); k.add(tube([(x,y(x)+.48,s*.58) for x in np.linspace(-1.5,1.5,7)],.022,WD,6,18),False)
@fa('stone-bridge','石拱桥','Stone Arch Bridge','单孔石拱桥',themes=('古风','户外'))
def _(k):
    L,Wd=4.2,1.6; top=lambda x:.95*(1-(2*x/L)**2)**1.0+.12; R=1.15; p=[(-L/2,0)]+[(x,top(x)) for x in np.linspace(-L/2,L/2,17)]+[(L/2,0),(R,0)]+[(R*math.cos(t),R*.72*math.sin(t)) for t in np.linspace(.15,PI-.15,11)]+[(-R,0)]; k.add(ext(p,Wd,'#b5afa3',.02),False); g=np.random.default_rng(1)
    for x0,x1 in((-2.1,-1.4),(-1.4,-.7),(-.7,0),(0,.7),(.7,1.4),(1.4,2.1)): q=Item(); X=np.linspace(x0,x1,4); b=[0 if abs(x)>R else R*.72*math.sqrt(max(0,1-(x/R)**2)) for x in X]; k.h.setdefault(f'{x0}',[]).append(np.array([(x,yy,z) for x,bb in zip(X,b) for yy in(bb,top(x)) for z in(-Wd/2,Wd/2)]))
    for s in(-1,1):
        for i in range(11): t0=PI*i/11;t1=PI*(i+1)/11; f=lambda r,t:(r*math.cos(t),r*.72*math.sin(t)); k.add(ext([f(R,t0),f(R+.20,t0),f(R+.20,t1),f(R,t1)],.06,tone('#c9c3b7',g.uniform(-.1,.08)),.012).at(0,0,s*(Wd/2)),False)
        [k.add(box(.12,.52,.12,'#c9c3b7',.02).at(x,top(x)-.02,s*(Wd/2-.08)),False) for x in(-1.9,-1.27,-.63,0,.63,1.27,1.9)]; k.add(tube([(x,top(x)+.42,s*(Wd/2-.08)) for x in np.linspace(-1.9,1.9,9)],.055,'#c9c3b7',4,20,flat=1.),f'r{s}')
@fa('wooden-dock','木码头','Wooden Dock','伸向水面的木栈桥，可拼接',themes=('水边','户外'))
def _(k): k.add(planks(2.0,1.4,.05,1,WL) if 0 else join([box(.19,.05,1.4,(WL,tone(WL,-.08),tone(WL,.05))[i%3],.008).at(-.90+i*.2,.80,0) for i in range(10)])); [k.add(box(2.0,.10,.08,WD,.01).at(0,.70,s*.55),False) for s in(-1,1)]; [k.add(lathe([(.075,0),(.072,1.10),(.05,1.14),(0,1.15)],WK,10).at(sx*.85,0,sz*.66)) for sx in(-1,1) for sz in(-1,1)]; [k.add(torus(.082,.014,'#d9c49a',14,6).at(-.85,y,.66),False) for y in(.93,.955,.98)]; k.add(tube([(.85,1.0,.66),(.4,.90,.70),(0,.86,.72),(-.4,.90,.70),(-.85,1.0,.66)],.012,'#d9c49a',6,20),False)
@fa('bbq-grill','烧烤架','BBQ Grill','圆形炭烤炉，烤着肉串',themes=('露营','户外'))
def _(k): k.add(lathe([(.06,.60),(.20,.64),(.29,.74),(.31,.86),(.29,.86),(.27,.76),(0,.68)],'#b5433a',26)); k.add(cyl(.27,.02,'e#ff7a2a',n=24).at(0,.77,0),False); [k.add(cyl(.005,2*math.sqrt(.285**2-x*x),'#a9b4bf',n=5,b=0,base=False).rot('x',90).at(x,.865,0),False) for x in np.linspace(-.26,.26,13)]; [k.add(tube([(0,.66,.10),(0,0,.30)],.014,IR,8).rot('y',a)) for a in(0,120,240)]; k.add(torus(.17,.008,IR,24,6).at(0,.30,0),False); [k.add(join([cyl(.004,.34,WL,n=5,b=0,base=False).rot('x',90)]+[box(.035,.030,.035,c,.008,False).at(0,0,-.09+j*.045) for j,c in enumerate(('#9a4a2e','#6fae4f','#9a4a2e','#e8b83a','#9a4a2e'))]).rot('y',a).at(x,.885,0),False) for x,a in((-.12,6),(0,-4),(.12,3))]; [k.add(cyl(.018,.10,WD,n=8,base=False).rot('z',90).at(s*.36,.82,0),False) for s in(-1,1)]
@fa('gravestone','墓碑','Gravestone','圆顶石碑，前面放着花',themes=('恐怖','户外'))
def _(k): s='#9a9c9e'; k.add(box(.70,.14,.36,tone(s,-.1),.02)); k.add(ext([(-.26,0),(.26,0),(.26,.55)]+[(.26*math.cos(t),.55+.24*math.sin(t)) for t in np.linspace(.2,PI-.2,9)]+[(-.26,.55)],.14,s,.02).at(0,.13,-.03)); k.add(box(.045,.22,.02,tone(s,-.28),.003,False).at(0,.68,.044),False); k.add(box(.14,.045,.02,tone(s,-.28),.003,False).at(0,.72,.044),False); [text_bar(k,0,.46-i*.06,.044,.26-.06*i,tone(s,-.28)) for i in range(3)]; k.add(blob(.12,GL,2,(1.6,.4,1),.1,3,1).at(-.16,.90,-.03),False); [k.add(flower(.035,c,n=6).rot('x',30).at(x,.19,.16),False) for x,c in((-.05,'#ffffff'),(.02,'#f3e6ea'),(.09,'#ffffff'))]; k.add(blob(.55,SO,3,(.65,.14,1),.06,2,1).at(0,0,.55),False)
@fa('utility-pole','电线杆','Utility Pole','木质电线杆，带瓷瓶和变压器',themes=('城市','乡村'))
def _(k): k.add(lathe([(.14,0),(.10,6.5),(0,6.52)],WK,12)); [k.add(box(1.9 if i==0 else 1.4,.10,.09,WD,.014).at(0,y,.10)) for i,y in enumerate((6.05,5.45))]; [k.add(lathe([(.02,0),(.045,.03),(.03,.06),(.045,.09),(.03,.13),(0,.14)],'#8fb8c8',12).at(x,y+.10,.10),False) for y,X in((6.05,(-.85,-.45,.45,.85)),(5.45,(-.6,.6))) for x in X]; k.add(join([cyl(.20,.62,'#8a94a2',n=18),lathe([(.05,0),(.03,.10),(0,.11)],'#8fb8c8',10).at(.08,.62,0),lathe([(.05,0),(.03,.10),(0,.11)],'#8fb8c8',10).at(-.08,.62,0)]).at(.0,4.45,.32)); [k.add(tube([(s*.45,6.0,.1),(s*.25,5.0,.25),(s*.08,5.2,.32)],.010,'#23272f',5,12),False) for s in(-1,1)]; [k.add(cyl(.012,.24,IR,n=6,base=False).rot('z',90).at(.14*(-1)**i,1.8+i*.38,0),False) for i in range(6)]
@fa('ev-charger','充电桩','EV Charger','电动车充电桩，带充电枪',themes=('城市',))
def _(k): k.add(box(.60,.08,.42,SN,.015)); k.add(box(.42,1.55,.28,WH,.04).at(0,.08,0)); k.add(box(.42,.14,.285,'#3f9a7a',.03).at(0,1.50,0),False); k.add(box(.27,.22,.02,'#23272f',.006,False).at(0,1.30,.135),False); k.add(box(.23,.18,.024,'e#8fe0c0',.003,False).at(0,1.30,.135),False); k.add(ext([(.01,.09),(-.045,-.01),(-.005,-.01),(-.01,-.09),(.045,.01),(.005,.01)],.024,'#3f9a7a',.002).at(0,1.02,.135),False); k.add(box(.09,.14,.07,'#23272f',.014).at(.24,.92,.03),False); k.add(tube([(.27,1.0,.06),(.27,1.02,.13),(.27,.93,.17)],[.022,.024,.026],'#3f9a7a',8,8),False); k.add(tube([(.27,.93,.06),(.36,.45,.12),(.30,.16,.10),(.21,.30,.06)],.014,'#23272f',8,24),False)
@fa('sundial','日晷','Sundial','花园石日晷',themes=('花园','古典'))
def _(k): s='#c9c3b7'; k.add(cyl(.34,.10,s,n=8)); k.add(lathe([(.16,.10),(.12,.20),(.10,.55),(.13,.80),(.24,.86)],s,16)); k.add(cyl(.28,.05,s,n=32).at(0,.86,0)); k.add(cyl(.23,.006,GD,n=32,b=.001).at(0,.909,0),False); [k.add(box(.010,.004,.04,WK,0).at(0,.915,.19).rot('y',-75+i*15),False) for i in range(11)]; k.add(ext([(-.15,0),(.10,0),(.10,.17)],.012,GO,.002).rot('y',90).at(0,.914,0),False)
@fa('merry-go-round','儿童转盘','Merry-go-round','手推儿童转盘',themes=('游乐场','户外'))
def _(k): k.add(cyl(.16,.20,IR,n=16)); n=8; [k.add(ext([(0,0),(1.05*math.cos(TAU*i/n),1.05*math.sin(TAU*i/n)),(1.05*math.cos(TAU*(i+.5)/n),1.05*math.sin(TAU*(i+.5)/n)),(1.05*math.cos(TAU*(i+1)/n),1.05*math.sin(TAU*(i+1)/n))],.06,(RD,YL,BL,'#4f8a4a')[i%4],.008).rot('x',-90).at(0,.22,0),'d') for i in range(n)]; k.add(cyl(.06,.75,WH,n=14).at(0,.24,0)); k.add(sph(.08,YL,12,8).at(0,1.0,0),False); [k.add(tube([(0,.92,.05),(0,.92,.70),(0,.80,.92),(0,.25,.95)],.022,'#c9d0d8',8,18).rot('y',i*60),f'h{i}') for i in range(6)]
