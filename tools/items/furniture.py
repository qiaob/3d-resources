from kit import *
def fu(*a,**k): return item(*a[:3],'furniture',a[3],**(dict(themes=('日常','家具'))|k))
CR,NV,TL,RS='#f3ead8','#3f5a7a','#4f8f88','#c8605a'
def legs4(k,w,d,h,t,c,sp=0,name='l',taper=.75,y0=0):
    for sx in(-1,1):
        for sz in(-1,1):
            k.add(box(t,h,t,c,t*.14).warp(lambda v,sx=sx,sz=sz:np.c_[v[:,0]*(taper+(1-taper)*v[:,1]/h)+sx*(w/2-t/2+sp*(1-v[:,1]/h)),v[:,1]+y0,v[:,2]*(taper+(1-taper)*v[:,1]/h)+sz*(d/2-t/2+sp*(1-v[:,1]/h))]))
def planks(w,d,t,n,c,c2=None,axis='z',b=.004,gap=.003):
    """拼板面，n 块"""
    q=(w if axis=='x' else d)/n; ms=[]
    for i in range(n): cc=c2 if c2 and i%2 else c; ms.append(box(q-gap,t,d,cc,b).at(-w/2+q*(i+.5),0,0) if axis=='x' else box(w,t,q-gap,cc,b).at(0,0,-d/2+q*(i+.5)))
    return join(ms)
def soft(w,h,d,c,puff=.12,n=9,seed=0,sq=6):
    """软垫：超椭球，边缘圆润"""
    v=[];f=[];m=n*2
    for i in range(n+1):
        a=PI*i/n-PI/2
        for j in range(m*2): b=TAU*j/(m*2); p=lambda x,e:np.sign(x)*abs(x)**e; e1,e2=.32,.28; v.append((w/2*p(math.cos(a),e1)*p(math.cos(b),e2),h/2*p(math.sin(a),.62),d/2*p(math.cos(a),e1)*p(math.sin(b),e2)))
    for i in range(n):
        for j in range(m*2): j2=(j+1)%(m*2); f.append((i*m*2+j,(i+1)*m*2+j,(i+1)*m*2+j2,i*m*2+j2))
    return M(v,f,c).at(0,h/2,0)
def knob(c=GD,r=.013): return sph(r,c,10,6).at(0,0,r*.8)
def drawer(k,w,h,x,y,z,c,c2=GD,kn=1): k.add(box(w,h,.018,tone(c,.10),.005,False).at(x,y,z),False); [k.add(knob(c2).at(x+q,y,z+.008),False) for q in((0,) if kn==1 else (-w*.25,w*.25))]
@fu('dining-table','餐桌','Dining Table','四人长方形木餐桌')
def _(k): k.add(planks(1.4,.8,.035,5,WL,tone(WL,-.06)).at(0,.715,0),'t'); k.add(box(1.24,.07,.03,WD).at(0,.645,.33),'t'); k.add(box(1.24,.07,.03,WD).at(0,.645,-.33),'t'); [k.add(box(.03,.07,.64,WD).at(s*.60,.645,0),'t') for s in(-1,1)]; legs4(k,1.32,.72,.71,.07,WD)
@fu('round-table','圆桌','Round Table','单柱圆桌，铺着格纹桌布')
def _(k): k.add(cyl(.55,.03,WL,n=32).at(0,.72,0),'t'); k.add(lathe([(.565,.60),(.560,.745),(.545,.757),(0,.757)],'#e9e2d2',32).warp(lambda v:v*np.c_[1+.035*np.cos(8*np.arctan2(v[:,0],v[:,2]))*(v[:,1]<.7),np.ones(len(v)),1+.035*np.cos(8*np.arctan2(v[:,0],v[:,2]))*(v[:,1]<.7)]),'t'); k.add(torus(.545,.008,RS,32,6).at(0,.752,0),False); k.add(lathe([(.05,.05),(.045,.15),(.07,.30),(.04,.45),(.05,.72)],WD,14)); [k.add(tube([(0,.14,.03),(0,.10,.18),(0,.03,.34)],[.035,.03,.026],WD,8,8).rot('y',a),'f') for a in(45,135,225,315)]
@fu('writing-desk','书桌','Writing Desk','带三个抽屉的书桌')
def _(k): k.add(box(1.2,.03,.6,WL,.008).at(0,.72,0),'t'); k.add(box(.36,.66,.54,WD,.010).at(.39,.06,0)); [drawer(k,.31,.18,.39,.62-.205*i,.272,WD) for i in range(3)]; k.add(box(.76,.10,.50,WD,.008).at(-.18,.62,0),'t'); drawer(k,.66,.07,-.18,.67,.252,WD,kn=2); [k.add(box(.05,.72,.05,WD).at(-.55,0,z)) for z in(-.25,.25)]; [k.add(cyl(.02,.06,WK,n=10).at(x,0,z),False) for x in(.25,.53) for z in(-.22,.22)]
@fu('coffee-table','茶几','Coffee Table','客厅矮茶几，下层可放杂志')
def _(k): k.add(box(1.0,.035,.55,WL,.010).at(0,.385,0)); legs4(k,.94,.49,.385,.05,WD,.03); k.add(box(.86,.02,.42,WL,.006).at(0,.15,0)); [k.add(box(.22,.012,.29,c,.003).rot('y',a).at(-.2,.170+i*.012,0),False) for i,(c,a) in enumerate(((RS,4),(TL,-7),('#e8c35a',10)))]
@fu('square-table','八仙桌','Eight Immortals Table','中式方桌，带束腰和牙板',themes=('古风','家具'))
def _(k):
    k.add(box(.95,.035,.95,WR,.010).at(0,.80,0),'t'); k.add(box(.84,.045,.84,tone(WR,-.12),.006).at(0,.757,0),'t'); legs4(k,.88,.88,.76,.06,WR,taper=.85)
    for a in range(4): k.add(ext([(-.38,.76),(.38,.76),(.38,.62),(.34,.62),(.31,.68),(.12,.70),(0,.685),(-.12,.70),(-.31,.68),(-.34,.62),(-.38,.62)],.022,WR,.004).at(0,0,.40).rot('y',a*90),'t')
@fu('school-desk','课桌','School Desk','单人课桌，桌肚里放着书')
def _(k): k.add(box(.60,.022,.40,'#e0b877',.006).at(0,.738,0),'t'); k.add(box(.56,.012,.36,'#8a98a8',.003).at(0,.60,0),'t'); [k.add(box(.012,.14,.36,'#8a98a8',.003).at(s*.274,.60,0),'t') for s in(-1,1)]; k.add(box(.56,.14,.012,'#8a98a8',.003).at(0,.60,-.174),'t'); [k.add(tube([(s*.27,.61,-.15),(s*.27,.015,-.15),(s*.27,.015,.17)],.013,'#5f6f80',8,10),f'{s}') for s in(-1,1)]; k.add(cyl(.010,.54,'#5f6f80',n=8).rot('z',90).at(.27,.12,-.15),False); [k.add(box(.20,.022,.27,c,.003).at(-.12+i*.02,.614+i*.022,-.01),False) for i,c in enumerate((TL,RS))]
def slat_back(k,w,y0,y1,z,c,n=3,t=.02,lean=0): [k.add(box(w,.05,t,c,.005).at(0,y0+(y1-y0)*i/(n-1),z-lean*i/(n-1)),'b') for i in range(n)]
@fu('wooden-chair','木椅','Wooden Chair','四脚靠背木椅')
def _(k):
    k.add(box(.42,.035,.42,WL,.010).at(0,.43,0)); legs4(k,.40,.40,.43,.04,WD,.015)
    for s in(-1,1): k.add(tube([(s*.18,.43,-.185),(s*.18,.70,-.20),(s*.175,.92,-.235)],[.020,.019,.016],WD,8,8),'b')
    [k.add(box(.33,.055,.018,WL,.006).rot('x',-7).at(0,y,z),'b') for y,z in((.60,-.200),(.72,-.210),(.84,-.227))]; [k.add(box(.32,.022,.022,WD).at(0,.18,z),False) for z in(-.18,.18)]
@fu('armchair','扶手椅','Armchair','布面软垫扶手椅')
def _(k): legs4(k,.60,.58,.16,.045,WD,.01); k.add(soft(.62,.18,.62,TL).at(0,.14,0)); k.add(soft(.50,.13,.52,tone(TL,.16)).at(0,.29,.03)); k.add(soft(.62,.58,.17,TL).rot('x',-8).at(0,.28,-.26)); [k.add(soft(.13,.34,.58,TL).at(s*.31,.22,.0)) for s in(-1,1)]; [k.add(sph(.012,tone(TL,-.25),8,5).at(x,.62,-.195),False) for x in(-.12,0,.12)]
@fu('master-chair','太师椅','Taishi Chair','中式太师椅，靠背镶石板',themes=('古风','家具'))
def _(k):
    k.add(box(.62,.04,.48,WR,.008).at(0,.46,0)); legs4(k,.58,.44,.46,.05,WR,taper=.9); k.add(box(.60,.03,.05,WR).at(0,.07,.20),False)
    k.add(ext([(-.29,0),(.29,0),(.29,.34),(.20,.36),(.17,.46),(.08,.48),(0,.53),(-.08,.48),(-.17,.46),(-.20,.36),(-.29,.34)],.03,WR,.006).at(0,.50,-.215),'b'); k.add(ext([(.12*math.cos(t),.12*math.sin(t)) for t in np.arange(8)*TAU/8+PI/8],.036,'#c9d3cf',.004).at(0,.76,-.215),False)
    for s in(-1,1): k.add(ext([(-.21,0),(.20,0),(.20,.20),(.13,.22),(.08,.27),(-.21,.27)],.028,WR,.006).rot('y',-90).at(s*.285,.50,0),f'a{s}'); k.add(ext([(-.14,.05),(.12,.05),(.12,.14),(-.14,.18)],.032,tone(WR,-.22),.002).rot('y',-90).at(s*.285,.50,0),False)
@fu('office-chair','办公椅','Office Chair','五爪滚轮办公椅')
def _(k):
    for i in range(5): k.add(tube([(0,.10,.03),(0,.085,.15),(0,.065,.28)],[.022,.018,.014],'#3f4652',8,6).rot('y',i*72),'f'); k.add(cyl(.028,.022,'#2b3038',n=12).rot('z',90).at(.011,.028,.28).rot('y',i*72),'f')
    k.add(cyl(.028,.32,'#8a94a2',n=12).at(0,.10,0)); k.add(box(.22,.03,.20,'#3f4652').at(0,.40,0),False); k.add(soft(.50,.09,.48,NV).at(0,.42,.01)); k.add(soft(.44,.54,.08,NV).rot('x',-8).at(0,.54,-.24)); k.add(tube([(0,.42,-.12),(0,.42,-.26),(0,.62,-.275)],.018,'#3f4652',8,8),False); [k.add(tube([(s*.2,.42,.0),(s*.29,.44,0),(s*.29,.62,0)],.013,'#3f4652',8,8),False) for s in(-1,1)]; [k.add(box(.06,.025,.24,'#3f4652',.010).at(s*.29,.62,.02)) for s in(-1,1)]
@fu('rocking-chair','摇椅','Rocking Chair','木制摇椅，铺着坐垫')
def _(k):
    for s in(-1,1): k.add(tube([(s*.25,.13,-.46),(s*.25,.03,-.22),(s*.25,.018,.05),(s*.25,.07,.36),(s*.25,.12,.46)],.020,WD,8,22,normal=(1,0,0)),f'r{s}'); k.add(tube([(s*.24,.03,.22),(s*.24,.42,.20),(s*.25,.64,.20)],.018,WD,8,6),f'r{s}'); k.add(tube([(s*.24,.04,-.20),(s*.24,.42,-.20),(s*.23,.78,-.29),(s*.22,1.08,-.38)],[.018,.018,.017,.014],WD,8,12),'b'); k.add(box(.06,.022,.50,WL,.008).at(s*.255,.64,-.02))
    k.add(box(.50,.03,.46,WL,.008).at(0,.39,0)); k.add(soft(.44,.06,.42,RS).at(0,.415,.01),False); [k.add(tube([(x,.42,-.20),(x,.78,-.285),(x,1.02,-.36)],.009,WL,6,8),'b') for x in np.linspace(-.15,.15,5)]; k.add(box(.50,.09,.024,WD,.008).rot('x',-13).at(0,1.0,-.37),'b')
@fu('folding-chair','折叠椅','Folding Chair','金属架折叠椅')
def _(k):
    for s in(-1,1): k.add(tube([(s*.21,0,.24),(s*.21,.45,-.08),(s*.21,.82,-.24)],.012,'#8a94a2',8,8),'a'); k.add(tube([(s*.185,0,-.24),(s*.185,.45,.16)],.012,'#8a94a2',8),f'b{s}'); [k.add(cyl(.016,.02,'#2b3038',n=10).at(s*x,0,z),False) for x,z in((.21,.24),(.185,-.24))]
    k.add(box(.40,.025,.38,'#c84a42',.008).at(0,.44,0)); k.add(box(.42,.17,.020,'#c84a42',.007).rot('x',-22).at(0,.64,-.165),'a'); k.add(cyl(.010,.37,'#8a94a2',n=8,base=False).rot('z',90).at(0,.10,-.15),False)
@fu('round-stool','圆凳','Round Stool','三脚圆木凳')
def _(k): k.add(cyl(.17,.035,WL,n=24).at(0,.42,0)); [k.add(tube([(0,.42,.10),(0,0,.17)],[.021,.017],WD,8).rot('y',i*120+60)) for i in range(3)]; k.add(tube([(.132*math.sin(TAU*i/3+PI/3),.17,.132*math.cos(TAU*i/3+PI/3)) for i in range(3)],.009,WD,6,30,True),False)
@fu('long-bench','长板凳','Long Bench','乡村长条板凳',themes=('古风','日常','家具'))
def _(k): k.add(box(1.10,.045,.17,WL,.010).at(0,.42,0)); [k.add(tube([(sx*.44,.425,sz*.04),(sx*.50,0,sz*.13)],[.024,.022],WD,6)) for sx in(-1,1) for sz in(-1,1)]; [k.add(box(.03,.035,.19,WD,.005).at(sx*.47,.20,0),False) for sx in(-1,1)]
@fu('bar-stool','高脚凳','Bar Stool','吧台高脚凳，带脚踏圈')
def _(k): k.add(lathe([(.14,.70),(.178,.715),(.182,.745),(.165,.772),(0,.780)],RS,26)); k.add(cyl(.165,.02,'#3f4652',n=24).at(0,.695,0),False); [k.add(tube([(0,.70,.09),(0,0,.20)],[.013,.013],'#3f4652',8).rot('y',45+i*90)) for i in range(4)]; k.add(torus(.150,.010,GD,28,8).at(0,.27,0))
@fu('bamboo-stool','竹凳','Bamboo Stool','竹条编面的小矮凳',themes=('古风','日常','家具'))
def _(k):
    b='#c9b25f'; [k.add(cyl(.018,.25,b,n=10).at(sx*.13,0,sz*.10)) for sx in(-1,1) for sz in(-1,1)]; [k.add(cyl(.0205,.008,tone(b,-.15),n=10,b=0).at(sx*.13,y,sz*.10),False) for sx in(-1,1) for sz in(-1,1) for y in(.07,.17)]
    [k.add(cyl(.014,.30,b,n=8,base=False).rot('z',90).at(0,y,sz*.10),False) for sz in(-1,1) for y in(.10,.24)]; [k.add(cyl(.0135,.25,tone(b,.12 if i%2 else -.03),n=8,base=False).rot('x',90).at(-.135+i*.027,.262,0),'t') for i in range(11)]
def sofa(k,w,c,n,p=None):
    [k.add(cyl(.024,.08,WK,n=10,r2=.03).at(sx*(w/2-.08),0,sz*.32),False) for sx in(-1,1) for sz in(-1,1)]; k.add(box(w,.20,.84,c,.03).at(0,.08,0)); k.add(soft(w-.06,.58,.24,c).rot('x',-6).at(0,.26,-.30)); q=(w-.40)/n
    for i in range(n): x=-w/2+.20+q*(i+.5); k.add(soft(q-.01,.17,.62,tone(c,.12)).at(x,.27,.08),'s'); k.add(soft(q-.03,.40,.16,tone(c,.12)).rot('x',-12).at(x,.40,-.19),False)
    [k.add(soft(.20,.40,.84,c).at(s*(w/2-.10),.18,.01)) for s in(-1,1)]
    if p: k.add(soft(.36,.36,.14,p).rot('x',-20).rot('z',12).at(-w/2+.38,.42,.0),False)
@fu('sofa','双人沙发','Sofa','布艺双人沙发，带抱枕')
def _(k): sofa(k,1.70,'#6f8fae',2,'#e8c35a')
@fu('sofa-single','单人沙发','Single Sofa','皮质单人沙发')
def _(k): sofa(k,.92,'#9a5a3c',1)
@fu('beanbag','懒人沙发','Beanbag','豆袋懒人沙发')
def _(k): k.add(lathe([(0,0),(.36,.0),(.45,.10),(.44,.24),(.36,.40),(.24,.56),(.12,.68),(.05,.73),(0,.73)],'#e08a4a',26).warp(lambda v:np.c_[v[:,0]*(1+.03*np.cos(6*np.arctan2(v[:,0],v[:,2]))),v[:,1]-.16*np.exp(-((v[:,2]-.16)/.17)**2-(v[:,0]/.2)**2)*(v[:,1]>.2),v[:,2]*(1+.03*np.cos(6*np.arctan2(v[:,0],v[:,2])))-.10*np.clip(v[:,1]-.2,0,1)])); k.add(tube([(-.03,.72,-.06),(0,.77,-.06),(.03,.72,-.06)],.010,tone('#e08a4a',-.25),6,8),False)
def bed(k,w,L,c,blanket,n):
    k.add(box(w,.10,L,c,.012).at(0,.22,0)); legs4(k,w,L,.24,.07,c); k.add(box(w+.04,.62,.06,c,.016).at(0,.30,-L/2-.0),'h'); k.add(box(w+.04,.16,.05,c,.014).at(0,.28,L/2)); k.add(soft(w-.06,.22,L-.08,'#f4f0e6').at(0,.29,0)); k.add(soft(w-.0,.23,L*.68,blanket).at(0,.305,L*.14),False); k.add(soft(w-.02,.055,.22,tone(blanket,.35)).at(0,.485,-L*.145),False)
    for i in range(n): x=(i-(n-1)/2)*(w/n); k.add(soft(w/n*.78,.13,.36,'#ffffff').rot('x',12).at(x,.47,-L/2+.27),False)
@fu('single-bed','单人床','Single Bed','木架单人床，蓝色被子')
def _(k): bed(k,1.0,2.0,WD,'#6f9ac0',1)
@fu('double-bed','双人床','Double Bed','木架双人床，双枕头')
def _(k): bed(k,1.6,2.05,WR,'#c97f86',2)
@fu('bunk-bed','上下铺','Bunk Bed','带梯子的双层床')
def _(k):
    w,L=.95,2.0; [k.add(box(.07,1.70,.07,WL,.012).at(sx*w/2,0,sz*L/2)) for sx in(-1,1) for sz in(-1,1)]
    for y,b in((.28,'#6f9ac0'),(1.12,'#e3a24f')): k.add(box(w,.10,L,WL,.010).at(0,y,0)); k.add(soft(w-.06,.15,L-.08,'#f4f0e6').at(0,y+.09,0),False); k.add(soft(w-.02,.16,L*.64,b).at(0,y+.10,L*.16),False); k.add(soft(.56,.10,.30,'#ffffff').at(0,y+.21,-L/2+.24),False)
    [k.add(box(.03,.06,L*.66,WL).at(w/2,1.42+q,-.22),'r') for q in(0,.14)]; [k.add(box(w,.06,.03,WL).at(0,y,s*L/2),False) for s in(-1,1) for y in(.62,1.42,1.56)]; [k.add(box(.03,.06,L,WL).at(-w/2,1.42+q,0),False) for q in(0,.14)]
    [k.add(box(.04,1.50,.04,WD).at(w/2+.03,0,z),'d') for z in(.60,.92)]; [k.add(cyl(.016,.30,WD,n=8,base=False).rot('x',90).at(w/2+.03,.24+i*.25,.76),False) for i in range(5)]
@fu('baby-crib','婴儿床','Baby Crib','四面护栏婴儿床，带小音乐铃')
def _(k):
    w,L,c=.62,1.12,'#f5efe2'; [k.add(box(.05,.92,.05,c,.010).at(sx*w/2,0,sz*L/2),f'{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(w,.06,L,c).at(0,.34,0),'m'); k.add(soft(w-.06,.09,L-.06,'#bfdbe8').at(0,.39,0),'m')
    for s in(-1,1): k.add(box(.03,.05,L,c).at(s*w/2,.82,0),f's{s}'); k.add(box(w,.05,.03,c).at(0,.82,s*L/2),False); [k.add(cyl(.010,.46,c,n=8).at(s*w/2,.38,z),f's{s}') for z in np.linspace(-.46,.46,9)]; [k.add(cyl(.010,.46,c,n=8).at(x,.38,s*L/2),False) for x in(-.2,-.1,0,.1,.2)]
    k.add(tube([(0,.86,-.56),(0,1.28,-.56),(0,1.36,-.46),(0,1.36,-.30)],.010,WL,8,16),False); [ (k.add(tube([(0,1.36,-.30),(.09*math.sin(a),1.33,-.30+.09*math.cos(a)),(.09*math.sin(a),1.20,-.30+.09*math.cos(a))],.003,WL,6,8),False),k.add(sph(.024,cc,10,7).at(.09*math.sin(a),1.18,-.30+.09*math.cos(a)),False)) for a,cc in zip((0,TAU/3,2*TAU/3),('#f0a8b0','#f5d76e','#8fc7a8'))]
@fu('hammock','吊床','Hammock','带木架的条纹吊床',themes=('日常','户外','家具'))
def _(k):
    n=16;m=9;v=[];f=[];cc=[]
    for i in range(n+1):
        t=i/n*2-1; x=t*1.05; w=.40*(1-abs(t)**4*.75)
        for j in range(m): q=j/(m-1)*2-1; v.append((x,.42+.50*t*t+.12*q*q*(1-t*t*.6),q*w))
    b=len(v); v+=[(a,y-.012,z) for a,y,z in v]
    for i in range(n):
        for j in range(m-1): a=i*m+j; q=(a,a+1,a+m+1,a+m); c=('#f3ead8','#d9604f')[j%2]; f+=[q,tuple(x+b for x in q[::-1])];cc+=[c,tone(c,-.1)]
        for j in(0,m-1): a=i*m+j; q=(a,a+m,a+m+b,a+b); f.append(q if j==0 else q[::-1]);cc.append('#f3ead8')
    for i in(0,n):
        for j in range(m-1): a=i*m+j; q=(a,a+b,a+1+b,a+1); f.append(q if i==0 else q[::-1]);cc.append('#f3ead8')
    k.add(M(v,f,cc)); [k.add(tube([(s*1.04,.92,z),(s*1.36,1.16,0)],.004,'#cdb98a',6),False) for s in(-1,1) for z in(-.09,-.04,0,.04,.09)]; [k.add(tube([(s*1.36,1.18,0),(s*1.22,.55,0),(s*.80,.06,0)],[.03,.035,.035],WD,8,12)) for s in(-1,1)]; k.add(box(1.8,.06,.07,WD).at(0,.02,0)); [k.add(box(.07,.05,.95,WD).at(s*.80,0,0)) for s in(-1,1)]
@fu('wardrobe','衣柜','Wardrobe','双开门木衣柜，底部一个抽屉')
def _(k): k.add(box(1.10,1.86,.56,WD,.014).at(0,.06,0)); k.add(box(1.18,.05,.62,WL,.014).at(0,1.90,0),False); [k.add(box(.505,1.42,.022,WL,.008).at(s*.263,.42,.284),False) for s in(-1,1)]; [k.add(box(.36,.58,.012,tone(WL,.12),.005).at(s*.263,y,.298),False) for s in(-1,1) for y in(.50,1.16)]; [k.add(box(.018,.16,.022,GD,.005).at(s*.040,1.02,.30),False) for s in(-1,1)]; drawer(k,1.03,.24,0,.24,.286,WL,kn=2); [k.add(box(.08,.07,.08,WK).at(sx*.48,0,sz*.21),False) for sx in(-1,1) for sz in(-1,1)]
BK=('#c8605a','#4f8f88','#e0b04f','#3f5a7a','#8a6a9a','#d98a5a','#6f9a5f','#efe6d4')
def books(k,x0,x1,y,z,h,d,seed):
    g=np.random.default_rng(seed); x=x0
    while True:
        w=g.uniform(.022,.045); H=h*g.uniform(.72,.98)
        if x+w>x1: break
        c=BK[g.integers(len(BK))]; k.add(box(w-.002,H,d*g.uniform(.8,1),c,.003).at(x+w/2,y,z),False)
        if g.random()<.5: k.add(box(w-.004,.012,d*1.004,tone(c,.5),0).at(x+w/2,y+H*.78,z),False)
        x+=w
def shelf(k,w,h,d,n,c,t=.025,back=True):
    [k.add(box(t,h,d,c,.005).at(s*(w-t)/2,0,0),f's{s}') for s in(-1,1)]; [k.add(box(w-t*2,t,d,c,.005).at(0,.04+(h-t-.04)*i/n,0),f'p{i}') for i in range(n+1)]
    if back: k.add(box(w-t,h-.02,.012,tone(c,-.18),0).at(0,.01,-d/2+.008),False)
@fu('bookshelf','书架','Bookshelf','五层书架，摆满书和小摆件')
def _(k):
    shelf(k,.90,1.80,.30,5,WL)
    for i,(a,b,s) in enumerate(((-.41,.40,1),(-.41,.12,2),(-.14,.40,3),(-.41,.20,4),(-.05,.40,5))): books(k,a,b,.066+.347*i,.0,.30,.20,s)
    k.add(lathe([(.03,0),(.055,.05),(.05,.10),(.022,.15),(.03,.18),(0,.18)],TL,14).at(.28,.413,.02),False); k.add(sph(.065,'#6f9ac0',14,9).at(-.28,.066+.694+.09,.02),False); k.add(cyl(.04,.02,GD,n=14).at(-.28,.760,.02),False); k.add(box(.14,.18,.02,GD,.005).rot('x',-10).at(.30,1.107,.02),False); k.add(sph(.05,'#6fae5f',10,7).at(-.24,1.56,.02),False); k.add(cyl(.032,.06,'#c8754f',n=12,r2=.042).at(-.24,1.454,.02),False)
@fu('nightstand','床头柜','Nightstand','双抽屉床头柜')
def _(k): k.add(box(.46,.44,.40,WD,.010).at(0,.10,0)); k.add(box(.50,.025,.44,WL,.008).at(0,.535,0),False); [drawer(k,.40,.17,0,.21+.205*i,.204,WL) for i in range(2)]; legs4(k,.44,.38,.11,.04,WK,.01)
@fu('dresser','五斗柜','Dresser','五层抽屉柜')
def _(k): k.add(box(.80,1.02,.44,WL,.010).at(0,.08,0)); k.add(box(.85,.03,.48,WD,.010).at(0,1.10,0),False); [drawer(k,.73,.175,0,.185+.198*i,.224,WL,kn=2) for i in range(5)]; [k.add(box(.06,.09,.06,WD).at(sx*.35,0,sz*.17),False) for sx in(-1,1) for sz in(-1,1)]
def shoe(c,x,y,z=0,L=.25): return (box(.085,.016,L,'#f3efe8',.006)+soft(.080,.050,L*.62,c).at(0,.012,L*.17)+box(.074,.075,L*.42,c,.018).at(0,.012,-L*.27)+box(.05,.003,L*.30,tone(c,-.45),0).at(0,.0865,-L*.27)).at(x,y,z)
@fu('shoe-cabinet','鞋柜','Shoe Cabinet','玄关鞋柜，顶上放着一双拖鞋')
def _(k):
    shelf(k,.90,.80,.32,3,'#e6d3b0'); g=((-.30,.075,'#c8605a'),(-.02,.075,'#3f5a7a'),(.27,.075,'#5a3d2c'),(-.28,.32,'#efe6d4'),(.02,.32,'#4f8f88'))
    for x,y,c in g: [k.add(shoe(c,x+s*.048,y),False) for s in(-1,1)]
    [k.add(soft(.085,.05,.24,'#e08a9a').at(-.24+s*.05,.80,.0),False) for s in(-1,1)]
@fu('tv-stand','电视柜','TV Stand','低矮电视柜，上面有台平板电视',themes=('现代','日常','家具'))
def _(k): k.add(box(1.60,.38,.40,WL,.010).at(0,.08,0)); [drawer(k,.50,.28,x,.27,.204,WL) for x in(-.53,.53)]; k.add(box(.50,.30,.02,'#3a2d26',.004,False).at(0,.27,.193),False); k.add(box(.32,.06,.22,'#3f4652',.010).at(0,.14,.08),False); legs4(k,1.5,.34,.09,.05,WK); k.add(box(1.22,.70,.045,'#23262e',.012).at(0,.55,-.02)); k.add(box(1.16,.635,.006,'#4a6a88',.002).at(0,.585,.0035),False); k.add(box(.40,.02,.22,'#23262e',.006).at(0,.46,-.02),False); k.add(box(.10,.08,.04,'#23262e').at(0,.475,-.03),False); k.add(ext([(-.5,-.28),(-.2,-.28),(.12,.28),(-.18,.28)],.002,'#7f9ab2',0).at(0,.90,.007),False)
@fu('display-cabinet','玻璃展示柜','Display Cabinet','玻璃门展示柜，内有奖杯和摆件')
def _(k):
    k.add(box(.80,.40,.40,WR,.010),'a'); [drawer(k,.36,.28,s*.19,.20,.204,WR) for s in(-1,1)]; [k.add(box(.04,1.30,.04,WR,.006).at(sx*.38,.40,sz*.18),'b') for sx in(-1,1) for sz in(-1,1)]; k.add(box(.86,.06,.46,WR,.014).at(0,1.68,0),'b'); [k.add(box(.72,.012,.34,'g#bfe0ea',.002).at(0,y,0),False) for y in(.82,1.24)]; k.add(box(.74,1.27,.012,'#5a3029',0).at(0,.41,-.185),False); k.add(box(.70,1.26,.008,'g#cfeaf2',.001).at(0,.41,.185),False)
    k.add(lathe([(.06,0),(.055,.03),(.015,.05),(.015,.10),(.05,.14),(.065,.24),(.058,.24),(.04,.15),(0,.13)],GD,16).at(0,.832,0),False); k.add(lathe([(.05,0),(.08,.09),(.06,.16),(.025,.20),(.035,.23),(0,.23)],TL,16).at(-.2,.40,0),False); k.add(lathe([(.05,0),(.07,.06),(.075,.10),(.065,.10),(0,.03)],'#e8e2d2',16).at(.18,.40,0),False); k.add(sph(.055,'#c8605a',12,8).at(.2,1.31,0),False); k.add(box(.12,.16,.02,GD).at(-.2,1.252,0),False)
@fu('storage-rack','置物架','Storage Rack','铁架木板四层置物架，放着纸箱和收纳筐',themes=('现代','日常','家具'))
def _(k):
    [k.add(box(.03,1.70,.03,'#3f4652',.003).at(sx*.44,0,sz*.18),f'{sx}') for sx in(-1,1) for sz in(-1,1)]; [k.add(box(.92,.025,.40,WL,.004).at(0,y,0)) for y in(.12,.62,1.12,1.62)]; [k.add(tube([(s*.44,.15,-.18),(s*.44,1.1,.18)],.006,'#3f4652',6),False) for s in(-1,1)]
    k.add(box(.34,.24,.30,'#c99a62',.006).at(-.22,.145,0),False); k.add(box(.05,.243,.302,'#e0c08a',0).at(-.22,.146,0),False); k.add(box(.28,.18,.26,'#c99a62',.006).at(.20,.145,.02),False); k.add(cyl(.12,.20,'#d9b877',n=18,r2=.14).at(-.24,.645,0),False); k.add(box(.32,.20,.28,TL,.02).at(.17,.645,0),False); books(k,-.40,-.02,1.145,0,.28,.2,8); k.add(cyl(.06,.16,'#e8e2d2',n=16).at(.2,1.145,0),False)
@fu('wall-shelf','墙上搁板','Wall Shelf','墙面隔板，放着书和小盆栽',origin='wall')
def _(k): k.add(box(.70,.028,.20,WL,.005).at(0,0,0)); [k.add(ext([(-.10,0),(.09,0),(.09,-.02),(-.075,-.13),(-.10,-.13)],.022,WD,.004).rot('y',-90).at(s*.26,0,0),False) for s in(-1,1)]; books(k,-.32,.02,.028,0,.23,.15,11); k.add(cyl(.04,.07,'#c8754f',n=14,r2=.05).at(.22,.028,0),False); [k.add(leaf(.13,.045,'#5f9a4f',.5).rot('x',-50).rot('y',a).at(.22,.09,0),False) for a in range(0,360,60)]
@fu('vanity-table','梳妆台','Vanity Table','带镜子的梳妆台和小凳')
def _(k): c='#f1e2dc'; k.add(box(.95,.03,.42,c,.010).at(0,.73,0)); k.add(box(.90,.12,.38,c,.006).at(0,.61,0),False); [drawer(k,.26,.09,x,.67,.194,c) for x in(-.30,0,.30)]; legs4(k,.88,.36,.62,.045,c,.0,taper=.55); k.add(ext([(.27*math.cos(t),.33*math.sin(t)) for t in np.arange(24)*TAU/24],.03,GD,.008).at(0,1.12,-.17)); k.add(ext([(.235*math.cos(t),.295*math.sin(t)) for t in np.arange(24)*TAU/24],.034,'#cfe4ea',.003).at(0,1.12,-.17),False); k.add(cyl(.018,.07,GD,n=10).at(0,.755,-.17),False); k.add(lathe([(.02,0),(.028,.05),(.008,.07),(.012,.09),(0,.10)],'#e08a9a',12).at(-.33,.76,0),False); k.add(cyl(.03,.03,'#c97f86',n=14).at(.32,.76,.02),False); k.add(cyl(.17,.03,WL,n=20).at(0,.38,.42),'s'); k.add(soft(.34,.07,.34,'#e8a0a8').at(0,.40,.42),'s'); [k.add(tube([(0,.39,.10),(0,0,.14)],[.016,.012],c,8).rot('y',45+90*i).at(0,0,.42),'s') for i in range(4)]
@fu('coat-rack','衣帽架','Coat Rack','立式衣帽架，挂着帽子和围巾')
def _(k):
    k.add(tube([(0,.05,0),(0,1.72,0)],[.022,.018],WD,10)); k.add(sph(.030,WD,12,8).at(0,1.74,0),False); [k.add(tube([(0,.22,0),(0,.10,.12),(0,.015,.24)],[.018,.016,.014],WD,8,10).rot('y',45+i*90),'f') for i in range(4)]
    for i in range(6): y=1.62 if i%2 else 1.42; k.add(tube([(0,y,0),(0,y+.02,.09),(0,y+.09,.14)],[.012,.010,.009],WD,8,10).rot('y',i*60),'h'); k.add(sph(.014,GD,8,6).at(0,y+.095,.143).rot('y',i*60),False)
    k.add(lathe([(.155,0),(.150,.012),(.085,.018),(.080,.085),(.06,.10),(0,.103)],'#8a6a4a',22).rot('x',18).at(.0,1.68,.145).rot('y',60),False); k.add(torus(.084,.008,'#c8323a',22,6,1.4).rot('x',18).at(0,1.705,.15).rot('y',60),False); k.add(tube([(0,1.50,.10),(.05,1.45,.155),(.055,1.2,.15),(.05,.98,.145)],[.03,.045,.05,.05],'#4f8f88',8,14,flat=.25).rot('y',240),False)
@fu('folding-screen','屏风','Folding Screen','四扇折叠屏风，绘有山水',themes=('古风','家具'))
def _(k):
    for i in range(4):
        s=1 if i%2 else -1; x=-.72+.48*i; T=lambda m:m.rot('y',s*16).at(x,0,0); [k.add(T(box(.04,1.70,.04,WR,.008).at(q*.23,0,0)),f'{i}') for q in(-1,1)]; [k.add(T(box(.46,h,.035,WR,.006).at(0,y,0)),f'{i}') for y,h in((.10,.05),(.46,.04),(1.62,.06))]; k.add(T(box(.42,1.12,.012,'#f3ead8',.001).at(0,.50,0)),False); k.add(T(box(.42,.32,.012,tone(WR,-.15),.001).at(0,.14,0)),False)
        g=np.random.default_rng(i+3); p=[(-.21,.52)]+[(-.21+.42*j/6,.62+.26*g.random()*(1 if j%2 else .4)) for j in range(7)]+[(.21,.52)]; k.add(T(ext(p,.016,'#7fa39a',.001)),False); p2=[(-.21,.52)]+[(-.21+.42*j/5,.56+.12*g.random()) for j in range(6)]+[(.21,.52)]; k.add(T(ext(p2,.019,'#54807a',.001)),False)
    k.add(cyl(.07,.016,'#d9604f',n=20,b=0,base=False).rot('x',90).at(0,1.38,0).rot('y',16).at(.24,0,0),False)
@fu('floor-mirror','落地镜','Floor Mirror','可调角度的全身镜')
def _(k): k.add(join([ext([(-.24,-.78),(.24,-.78),(.24,.68),(.16,.78),(-.16,.78),(-.24,.68)],.035,WL,.008),ext([(-.20,-.74),(.20,-.74),(.20,.66),(.14,.74),(-.14,.74),(-.20,.66)],.040,'#cfe4ea',.002)]).rot('x',-8).at(0,.95,0)); [k.add(box(.04,1.10,.04,WD,.008).at(s*.29,.03,0),'f') for s in(-1,1)]; [k.add(box(.05,.045,.50,WD,.010).at(s*.29,0,0),'f') for s in(-1,1)]; k.add(box(.58,.035,.03,WD).at(0,.16,0),'f'); [k.add(sph(.022,GD,10,7).at(s*.30,.97,0),False) for s in(-1,1)]
@fu('desk-lamp','台灯','Desk Lamp','可折臂台灯，灯泡发光',themes=('现代','日常','家具'))
def _(k): c='#d9604f'; k.add(cyl(.085,.022,c,n=22)); k.add(tube([(0,.02,0),(0,.20,-.07)],.008,'#8a94a2',8)); k.add(tube([(0,.20,-.07),(0,.38,.05)],.008,'#8a94a2',8)); k.add(sph(.015,c,10,7).at(0,.20,-.07),False); k.add(join([lathe([(.072,0),(.070,.01),(.030,.075),(.022,.11),(0,.113)],c,20),lathe([(0,.030),(.026,.024),(.024,.006),(0,-.006)],'e#fff2c0',14),lathe([(.066,.004),(0,.05)],'#f6e8c8',20).flip()]).rot('x',-35).at(0,.345,.105))
@fu('floor-lamp','落地灯','Floor Lamp','布罩落地灯，暖光')
def _(k): k.add(cyl(.14,.025,WK,n=24)); k.add(cyl(.013,1.30,GD,n=10).at(0,.02,0)); k.add(lathe([(.21,1.26),(.205,1.262),(.135,1.55),(.128,1.55)],'e#f7dfa6',26)); k.add(torus(.208,.006,WK,26,6).at(0,1.262,0),False); k.add(torus(.132,.005,WK,26,6).at(0,1.55,0),False); k.add(tube([(.05,1.26,.03),(.05,1.10,.03)],.002,GD,6),False); k.add(sph(.009,GD,8,5).at(.05,1.09,.03),False)
HG=dict(origin='hang')
@fu('pendant-lamp','吊灯','Pendant Lamp','金属罩单头吊灯',**HG)
def _(k): k.add(cyl(.05,.02,'#3f4652',n=18).at(0,-.02,0),False); k.add(cyl(.004,.50,'#3f4652',n=6).at(0,-.52,0),False); k.add(lathe([(.18,-.74),(.178,-.735),(.13,-.64),(.05,-.58),(.028,-.52),(0,-.515)],TL,26)); k.add(lathe([(.172,-.738),(0,-.62)],'#f6e8c8',26).flip(),False); k.add(sph(.042,'e#ffedb0',12,8).at(0,-.70,0),False)
@fu('chandelier','枝形吊灯','Chandelier','六头蜡烛枝形吊灯',themes=('奇幻','家具'),**HG)
def _(k):
    [k.add(tube([(.009*math.cos(a),.014*math.sin(a),0) for a in np.arange(8)*TAU/8],.003,GD,6,12,True).rot('y',90*(i%2)).at(0,-.02-i*.024,0),False) for i in range(10)]; k.add(lathe([(.006,-.72),(.03,-.68),(.05,-.60),(.025,-.52),(.018,-.40),(.035,-.34),(.012,-.26),(0,-.25)],GD,16)); k.add(sph(.022,'e#ffd98a',10,7,(1,1.3,1)).at(0,-.75,0),False)
    for i in range(6): k.add(join([tube([(0,-.56,.03),(0,-.66,.16),(0,-.62,.30),(0,-.53,.34)],[.012,.011,.010,.009],GD,8,16),lathe([(.012,-.54),(.040,-.515),(.038,-.505),(0,-.51)],GD,14).at(0,0,.34),cyl(.014,.10,'#f6efe0',n=10).at(0,-.51,.34),lathe([(0,-.405),(.011,-.39),(.008,-.37),(0,-.345)],'e#ffbe4a',8).at(0,0,.34)]).rot('y',i*60),f'{i%3}')
@fu('wall-sconce','壁灯','Wall Sconce','铜制壁灯，玻璃罩',origin='wall')
def _(k): k.add(ext([(.06*math.cos(t),.10*math.sin(t)) for t in np.arange(16)*TAU/16],.02,GD,.006)); k.add(tube([(0,-.03,.01),(0,-.06,.08),(0,.0,.13)],.010,GD,8,12),'l'); k.add(lathe([(.02,0),(.045,.012),(.04,.02),(0,.02)],GD,16).at(0,0,.13),'l'); k.add(lathe([(.035,.02),(.062,.08),(.050,.15),(.055,.17),(.051,.17),(.046,.15),(.058,.08),(.031,.024)],'g#ffe9b8',18).at(0,0,.13),'l'); k.add(sph(.026,'e#ffdf8a',10,8,(1,1.4,1)).at(0,.075,.13),False)
@fu('paper-lantern','红灯笼','Paper Lantern','中式红灯笼，带流苏',themes=('古风','节日','家具'),**HG)
def _(k):
    n=24;pr=[(.085+.095*math.sin(PI*i/10)**.7,-.42+.28*i/10) for i in range(11)]; k.add(lathe(pr,'e#d83a2f',n).warp(lambda v:v*np.c_[1+.025*np.cos(12*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.025*np.cos(12*np.arctan2(v[:,0],v[:,2]))])); [k.add(cyl(.088,.022,GD,n=20).at(0,y,0),False) for y in(-.155,-.437)]; k.add(tube([(-.06,-.135,0),(0,-.03,0),(.06,-.135,0)],.004,GO,6,10),False); k.add(cyl(.003,.05,GO,n=6).at(0,-.05,0),False); k.add(sph(.016,GD,10,7).at(0,-.45,0),False); [k.add(tube([(.010*math.sin(a),-.455,.010*math.cos(a)),(.018*math.sin(a),-.62,.018*math.cos(a))],[.005,.003],'#c8323a',5),False) for a in np.arange(9)*TAU/9]
@fu('oil-lantern','马灯','Oil Lantern','提手油灯，探险常用',themes=('户外','奇幻','家具'))
def _(k): c='#4a5a54'; k.add(lathe([(.075,0),(.085,.01),(.082,.05),(.05,.065),(.045,.075),(0,.075)],c,20)); k.add(lathe([(.045,.075),(.062,.12),(.055,.18),(.042,.21),(.039,.21),(.051,.18),(.058,.12),(.041,.077)],'g#ffeec0',18)); k.add(lathe([(0,.085),(.016,.10),(.012,.13),(0,.16)],'e#ffae3a',10),False); k.add(lathe([(.05,.205),(.056,.215),(.040,.245),(.022,.265),(.022,.285),(0,.29)],c,18)); [k.add(tube([(s*.078,.04,0),(s*.085,.13,0),(s*.050,.225,0)],.005,c,6,10),False) for s in(-1,1)]; k.add(tube([(-.055,.23,0),(-.06,.32,0),(0,.37,0),(.06,.32,0),(.055,.23,0)],.004,ST,6,20),False); k.add(cyl(.012,.02,GD,n=10).rot('z',90).at(-.075,.03,.0),False)
@fu('candelabra','烛台','Candelabra','三头烛台，蜡烛点燃',themes=('奇幻','家具'))
def _(k):
    k.add(lathe([(.075,0),(.078,.012),(.030,.030),(.014,.06),(.022,.12),(.012,.17),(.016,.28),(.012,.30)],GD,18))
    for s in(-1,0,1):
        if s: k.add(tube([(0,.19,0),(s*.06,.165,0),(s*.115,.20,0),(s*.12,.26,0)],[.009,.009,.008,.008],GD,8,14),'a')
        x,y=s*.12,(.30 if s==0 else .26); k.add(lathe([(.008,0),(.028,.012),(.026,.018),(0,.016)],GD,14).at(x,y,0),False); k.add(cyl(.011,.11,'#f6efe0',n=10).at(x,y+.014,0),'c'); k.add(lathe([(0,0),(.009,.012),(.006,.028),(0,.048)],'e#ffbe4a',8).at(x,y+.126,0),False)
@fu('candle','蜡烛','Candle','融化的蜡烛，立在小碟里',themes=('日常','家具'))
def _(k): k.add(lathe([(.040,0),(.058,.010),(.060,.016),(.054,.016),(.040,.008),(0,.008)],GO,18)); k.add(lathe([(.026,.008),(.024,.02),(.0235,.09),(.021,.095),(0,.090)],'#f6ecd4',14)); [k.add(tube([(.0225*math.sin(a),.094,.0225*math.cos(a)),(.0255*math.sin(a),.094-h*.6,.0255*math.cos(a)),(.0255*math.sin(a),.094-h,.0255*math.cos(a))],[.004,.0045,.006],'#fbf4e2',6,6),False) for a,h in((.3,.04),(1.8,.06),(3.4,.03),(4.8,.055))]; k.add(cyl(.0015,.015,'#3a2d26',n=5,b=0).at(0,.090,0),False); k.add(lathe([(0,.100),(.0095,.112),(.006,.130),(0,.152)],'e#ffbe4a',10),False)
@fu('wall-torch','壁挂火把','Wall Torch','地牢墙上的火把，火焰发光',themes=('奇幻','家具'),origin='wall')
def _(k): k.add(box(.09,.18,.02,SD,.005,False)); k.add(tube([(0,-.02,.01),(0,-.05,.09),(0,.0,.13)],.010,SD,8,10),'t'); k.add(torus(.034,.007,SD,16,6).rot('x',20).at(0,.03,.14),False); T=lambda m:m.rot('x',20).at(0,-.16,.06); k.add(T(lathe([(.012,0),(.020,.10),(.028,.30),(.034,.34),(0,.345)],WD,12)),'t'); k.add(T(lathe([(.034,.30),(.044,.33),(.046,.40),(.036,.42),(0,.42)],'#5a4a3a',12)),'t'); k.add(T(flame(.05,.20).at(0,.40,0)),False)
def flame(r,h,seed=0):
    f=lambda R,H,c,tw:lathe([(R*.55,0),(R,H*.22),(R*.85,H*.45),(R*.45,H*.72),(0,H)],c,10).warp(lambda v:v+np.c_[R*.28*np.sin(v[:,1]/H*5+tw),0*v[:,1],R*.22*np.cos(v[:,1]/H*4+tw)]*(v[:,1:2]/H)); return f(r,h,'e#ff7a2a',0)+f(r*.72,h*.72,'e#ffb43a',1).at(0,0,r*.38)+f(r*.42,h*.45,'e#fff0a0',2).at(0,0,r*.72)
@fu('rug','长方形地毯','Rug','带花边和流苏的地毯')
def _(k): k.add(box(2.0,.012,1.3,'#9c4740',.004)); k.add(box(1.84,.0135,1.14,'#e6d3b0',.002),False); k.add(box(1.74,.015,1.04,'#3f5a7a',.002),False); k.add(ext([(.62,0),(0,.36),(-.62,0),(0,-.36)],.016,'#e0b04f',.002).rot('x',-90).at(0,.008,0),False); k.add(ext([(.48,0),(0,.28),(-.48,0),(0,-.28)],.018,'#9c4740',.002).rot('x',-90).at(0,.009,0),False); [k.add(box(.05,.006,.018,'#e6d3b0',.001).at(s*1.02,.002,-.62+i*.0477),False) for s in(-1,1) for i in range(27)]
@fu('round-rug','圆地毯','Round Rug','同心圆编织地毯')
def _(k):
    for i,(r,c) in enumerate(((.80,'#4f8f88'),(.66,'#f3ead8'),(.54,'#e0b04f'),(.40,'#f3ead8'),(.28,'#c8605a'),(.14,'#f3ead8'))): k.add(cyl(r,.012+i*.0012,c,n=40,b=.003),None if i==0 else False)
@fu('wall-clock','挂钟','Wall Clock','圆形挂钟，指向十点十分',origin='wall')
def _(k): k.add(cyl(.16,.035,WD,n=32,base=True).rot('x',90)); k.add(cyl(.138,.038,'#f7f1e3',n=32,b=.001).rot('x',90),False); [k.add(box(.006 if i%3 else .010,.018 if i%3 else .028,.003,'#3a2d26',0,False).at(0,.115,.0395).rot('z',-i*30),False) for i in range(12)]; [k.add(box(w,L,.004,'#3a2d26',.001).rot('z',a).at(0,0,z),False) for w,L,a,z in((.011,.070,55,.042),(.008,.10,-60,.045))]; k.add(box(.003,.11,.003,'#c8323a',0).rot('z',-150).at(0,0,.048),False); k.add(sph(.009,GD,8,6).at(0,0,.045),False)
@fu('grandfather-clock','落地摆钟','Grandfather Clock','老式落地钟，带钟摆',themes=('古典','家具'))
def _(k): k.add(box(.50,.34,.32,WR,.014)); k.add(box(.38,1.06,.24,WR,.010).at(0,.34,0)); k.add(box(.50,.46,.32,WR,.014).at(0,1.40,0)); k.add(ext([(-.27,0),(.27,0),(.24,.06),(.10,.10),(0,.17),(-.10,.10),(-.24,.06)],.34,WR,.012).at(0,1.86,0),False); k.add(box(.26,.86,.02,'#3a211c',.003).at(0,.44,.112),False); k.add(cyl(.005,.62,GD,n=6).at(0,.62,.126),False); k.add(cyl(.065,.014,GD,n=22,base=False).rot('x',90).at(0,.60,.13),False); [k.add(cyl(.018,.15,GO,n=10).at(s*.07,.86,.13),False) for s in(-1,1)]; k.add(box(.24,.84,.004,'g#cfeaf2',0).at(0,.45,.142),False); k.add(cyl(.165,.016,GD,n=30,base=False).rot('x',90).at(0,1.63,.162),False); k.add(cyl(.145,.020,'#f7f1e3',n=30,b=.001,base=False).rot('x',90).at(0,1.63,.163),False); [k.add(box(.008,.022,.003,'#3a2d26',0,False).at(0,.122,0).rot('z',-i*30).at(0,1.63,.1745),False) for i in range(12)]; [k.add(box(w,L,.004,'#3a2d26',.001).rot('z',a).at(0,1.63,.176),False) for w,L,a in((.012,.075,55),(.008,.11,-60))]
@fu('picture-frame','挂画','Picture Frame','风景画，金色画框',origin='wall')
def _(k): k.add(box(.62,.48,.03,GD,.010,False)); k.add(box(.52,.38,.034,'#bfe0ea',.001,False),False); k.add(ext([(-.26,-.19),(.26,-.19),(.26,-.04),(.12,.08),(.02,-.02),(-.10,.12),(-.26,-.05)],.037,'#7fa39a',0),False); k.add(ext([(-.26,-.19),(.26,-.19),(.26,-.11),(.05,-.07),(-.12,-.11),(-.26,-.08)],.040,'#7fae5a',0),False); k.add(cyl(.035,.039,'#f2c14e',n=18,b=0,base=False).rot('x',90).at(.13,.12,0),False)
@fu('vase','花瓶','Vase','青瓷花瓶，插着几枝花')
def _(k):
    k.add(lathe([(.05,0),(.055,.006),(.095,.09),(.090,.15),(.040,.22),(.036,.25),(.052,.275),(.046,.275),(.030,.25),(.0,.24)],'#8fbfb2',24)); k.add(torus(.093,.004,'#5a8f84',26,6).at(0,.10,0),False); k.add(torus(.081,.003,'#5a8f84',26,6).at(0,.165,0),False)
    for a,t,h,c in((20,12,.26,'#e8707a'),(140,16,.21,'#f2c14e'),(250,9,.31,'#f3e6ea'),(320,22,.17,'#e8707a')):
        T=lambda m:m.rot('x',t).rot('y',a).at(0,.25,0); k.add(T(cyl(.004,h,'#5f8f4a',n=6,b=0)),False); k.add(T(join([sph(.014,'#e0a030',8,6).at(0,h+.008,0)]+[leaf(.045,.030,c,-.15,.1,4,.2).rot('x',-20).rot('y',i*60).at(0,h,0) for i in range(6)])),False); k.add(T(leaf(.08,.028,'#6fa355',.5).rot('x',-35).at(0,h*.45,0)),False)
@fu('fireplace','壁炉','Fireplace','石砌壁炉，炉火正旺',themes=('古典','日常','家具'))
def _(k):
    c='#b9b1a4'; g=np.random.default_rng(1)
    for s in(-1,1):
        for r in range(6): w=.26; k.add(box(w,.145,.42,tone(c,g.uniform(-.12,.12)),.014).at(s*.53,.08+r*.15,0),f'{s}')
    for i in range(5): k.add(box(.258,.17,.42,tone(c,g.uniform(-.1,.12)),.014).at(-.53+i*.265,.98,0),'t')
    k.add(box(1.46,.075,.50,WD,.014).at(0,1.15,0),'t'); k.add(box(1.44,.08,.62,tone(c,-.1),.014).at(0,0,.06)); k.add(box(.82,.92,.03,'#3a312d',0).at(0,.07,-.19),False); k.add(box(.80,.01,.36,'#3a312d',0).at(0,.08,0),False); [k.add(cyl(.045,.50,WK if i%2 else WD,n=10,base=False).rot('z',90).rot('y',a).at(0,y,z),False) for i,(a,y,z) in enumerate(((8,.13,.06),(-10,.13,-.06),(25,.20,0)))]; [k.add(flame(.09,h).at(x,.20,z),False) for x,z,h in((-.10,.02,.26),(.09,.03,.30),(0,-.05,.38))]; k.add(lathe([(.03,0),(.05,.05),(.02,.10),(.03,.13),(0,.13)],TL,14).at(-.5,1.225,.05),False); [k.add(cyl(.02,h,'#f6efe0',n=10).at(x,1.225,.05),False) for x,h in((.42,.12),(.50,.08))]
@fu('window-curtain','窗帘','Curtain','双开布窗帘，中间束起',origin='wall')
def _(k):
    k.add(cyl(.014,1.70,GD,n=10,base=False).rot('z',90).at(0,.02,.05),False); [k.add(sph(.028,GD,10,7).at(s*.86,.02,.05),False) for s in(-1,1)]
    for s in(-1,1):
        n,m=26,14;v=[];f=[]
        for i in range(m+1):
            t=i/m; w=.72*(1-.62*math.exp(-((t-.62)/.17)**2)); x0=.80-.0*t
            for j in range(n+1): u=j/n; x=x0-w*u; v.append((s*x,-1.50*t,.05+.028*math.cos(u*PI*9)*(1-.4*math.exp(-((t-.62)/.1)**2))))
        b=len(v);v+=[(a,y,z-.010) for a,y,z in v]
        for i in range(m):
            for j in range(n): a=i*(n+1)+j;q=(a,a+1,a+n+2,a+n+1);q=q if s>0 else q[::-1]; f+=[q,tuple(x+b for x in q[::-1])]
        for i in range(m):
            for j in(0,n): a=i*(n+1)+j;q=(a,a+n+1,a+n+1+b,a+b);f.append(q if (j==0)==(s>0) else q[::-1])
        for i in(0,m):
            for j in range(n): a=i*(n+1)+j;q=(a,a+b,a+b+1,a+1);f.append(q if (i==0)==(s>0) else q[::-1])
        k.add(M(v,f,'#c97f86')); k.add(torus(.15,.018,GD,18,6,1.4).sc(1,1,.36).at(s*.665,-.93,.045),False)
@fu('waste-basket','纸篓','Waste Basket','办公室纸篓，装着废纸团',themes=('现代','日常'))
def _(k): k.add(lathe([(.10,0),(.105,.006),(.135,.28),(.142,.285),(.138,.292),(.128,.285),(.098,.012),(0,.012)],'#6f8fae',24)); [k.add(torus(.108+.027*y/.28,.003,tone('#6f8fae',-.2),24,6).at(0,y,0),False) for y in(.07,.14,.21)]; [k.add(rock(r,'#f3efe4',i,(1,.95,1),16,False).at(x,y,z),False) for i,(x,y,z,r) in enumerate(((-.04,.27,.02,.055),(.05,.28,-.03,.05),(.01,.31,.045,.045)))]
@fu('umbrella-stand','雨伞架','Umbrella Stand','玄关雨伞桶，插着两把伞')
def _(k):
    k.add(lathe([(.10,0),(.11,.01),(.11,.46),(.116,.48),(.106,.48),(.098,.02),(0,.02)],WD,20)); [k.add(torus(.111,.006,GD,22,6).at(0,y,0),False) for y in(.06,.42)]
    for x,a,c in((-.03,5,'#c8323a'),(.04,-7,'#3f5a7a')): T=lambda m:m.rot('z',a).at(x,.03,0); k.add(T(lathe([(.006,0),(.012,.04),(.040,.52),(.030,.60),(.008,.64)],c,10)),False); k.add(T(tube([(0,.60,0),(0,.78,0),(.012,.82,0),(.040,.82,0),(.052,.785,0)],.0085,WL,8,18)),False)
