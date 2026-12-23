"""室内墙地模块、现代外墙和屋顶件（2 m 网格，层高 2.8 m）"""
from kit import *
from structures import slab,bricks,win,door,hit,drop,tiles,W,H,T
from furniture import planks,flame,soft
from plants import blob,flower,grassb,GR,GL,SO
from glyph import glyph,text
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#cf3f38','#3f78b8','#f2b93a','#4c9458','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
CR,MR,BK='#f0e8d8','#e8e6e2','#b5634a'
def md(tag='室内'): return lambda *a,**k:item(*a[:3],'buildings',a[3],**(dict(themes=('建筑','模块',tag),origin='grid',maxh=16,q=.0016)|k))
iw,fl,ex,rf=md('室内'),(lambda *a,**k:md('地板')(*a,**(dict(origin='floor')|k))),md('外墙'),md('屋顶')
F=lambda s,x,y,m:m.at(x,y,s*(T/2)) if s>0 else m.rot('y',180).at(x,y,-T/2)
def trim(k,ops=(),c=WH,base=.12,crown=.10):
    segs=lambda y0,y1:[(a,b) for a,b in _cut(ops,y0,y1)]
    [k.add(F(s,(a+b)/2,y,box(b-a,h,.05,c,.006)),False) for s in(-1,1) for y,h in((0,base),(H-crown,crown)) for a,b in [(q[0]*1,q[1]*1) for q in segs(y,y+h)]]
def _cut(ops,y0,y1):
    X=[(-W/2,W/2)]
    for o in ops:
        if o[1]<y1 and o[3]>y0: X=[p for a,b in X for p in((a,min(b,o[0])),(max(a,o[2]),b)) if p[1]-p[0]>.02]
    return X
def grid(k,ops,c,tw,th,y0=0,y1=H,jit=.05,seed=1,cs=None,d=.012,off=False):
    """方砖贴面"""
    g=np.random.default_rng(seed); n=round(W/tw); m=round((y1-y0)/th)
    for s in(-1,1):
        P=[]
        for j in range(m):
            for i in range(-(1 if off and j%2 else 0),n):
                x0=max(-W/2,-W/2+i*tw+(tw/2 if off and j%2 else 0))+.004; x1=min(W/2,-W/2+(i+1)*tw+(tw/2 if off and j%2 else 0))-.004; b=y0+j*th+.004;t=b+th-.008
                if x1-x0<.02 or hit(ops,s*x0 if s<0 and 0 else x0,b,x1,t): continue
                cc=(cs(i,j) if cs else c); P.append(M([(x0,b,s*(T/2+d)),(x1,b,s*(T/2+d)),(x1,t,s*(T/2+d)),(x0,t,s*(T/2+d))],[(0,1,2,3) if s>0 else (3,2,1,0)],[tone(cc,g.uniform(-jit,jit))]))
        k.add(join(P),False)
WO=(-.55,.95,.55,2.05); DO=(-.5,0,.5,2.1)
# 室内墙
@iw('wall-plain-interior','白墙','Plain Interior Wall','带踢脚线的室内白墙')
def _(k): slab(k,[],CR); trim(k)
@iw('wall-interior-door','白墙（门洞）','Interior Wall with Doorway','带门套的室内墙，门扇可开')
def _(k): slab(k,[DO],CR); trim(k,[DO]); [k.add(box(.10,2.16,T+.08,WH,.008).at(s*.53,0,0),False) for s in(-1,1)]; k.add(box(1.16,.10,T+.08,WH,.008).at(0,2.08,0),False); k.part('Door',(-.48,0,0),door(.96,2.06,'#c9935a',.05,'panel',GD).at(-.48,.01,0))
@iw('wall-interior-window','白墙（窗）','Interior Wall with Window','带窗的室内墙')
def _(k): slab(k,[WO],CR); trim(k,[WO]); win(k,*WO); [k.add(F(s,0,.89,box(1.3,.05,.12,WH,.008)),False) for s in(-1,1)]
@iw('wall-wallpaper-stripe','条纹墙纸墙','Striped Wallpaper Wall','条纹墙纸和白色护墙板')
def _(k): slab(k,[],'#a8c4c8'); trim(k); n=10; [k.add(F(s,-W/2+W*(i+.25)/n,.98,box(W/n*.5,H-1.08,.006,'#c4d8da',0)),False) for s in(-1,1) for i in range(n)]; [k.add(F(s,0,.12,box(W,.80,.03,WH,.004)),False) for s in(-1,1)]; [k.add(F(s,0,.92,box(W,.06,.06,WH,.010)),False) for s in(-1,1)]; [k.add(F(s,-.75+.5*i,.22,box(.38,.58,.042,tone(WH,-.05),.008)),False) for s in(-1,1) for i in range(4)]
@iw('wall-wallpaper-floral','碎花墙纸墙','Floral Wallpaper Wall','碎花墙纸墙')
def _(k): slab(k,[],'#f4e4d8'); trim(k,c='#a8704a'); [k.add(F(s,x,y,join([disc_(.028,PK if (i+j)%2 else RD,.0).at(.030*math.cos(a),.030*math.sin(a),.004) for a in np.arange(5)*TAU/5]+[disc_(.018,YL,0).at(0,0,.006)]+[ext([(0,0),(q*.05,.02),(q*.07,.05),(q*.02,.035)][::q],.004,'#7fae6a',0).at(q*.03,-.05,.003) for q in(-1,1)])),False) for s in(-1,1) for j in range(6) for i in range(4) for x,y in((-.80+.5*i+(.25 if j%2 else 0)-(.12 if j%2 else 0),.34+.42*j),)]
def disc_(r,c,b=0,n=6): return cyl(r,.004,c,n=n,b=0,base=False).rot('x',90)
@iw('wall-wood-panel','木饰面墙','Wood Panel Wall','竖条木饰面墙')
def _(k): slab(k,[],'#8a5a3a'); n=16; [k.add(F(s,-W/2+W*(i+.5)/n,.10,box(W/n-.012,H-.20,.03,tone('#a8703f',(-.10,.04,-.03,.09)[(i*3)%4]),.006)),False) for s in(-1,1) for i in range(n)]; trim(k,c='#6a4228',base=.10)
@iw('wall-bath-tile','浴室瓷砖墙','Bathroom Tile Wall','下半瓷砖上半防水漆')
def _(k): slab(k,[],'#eaf2f4'); grid(k,[],'#8fc8d4',.20,.20,0,1.6); [k.add(F(s,0,1.6,box(W,.05,.03,'#3f8a9a',.004)),False) for s in(-1,1)]; [k.add(F(s,0,H-.08,box(W,.08,.04,WH,.004)),False) for s in(-1,1)]
@iw('wall-subway-tile','地铁砖墙','Subway Tile Wall','白色地铁砖墙')
def _(k): slab(k,[],'#b8bcc0'); grid(k,[],'#f4f4f0',.25,.10,0,H,.03,2,off=True)
@iw('wall-exposed-brick','裸露红砖墙','Exposed Brick Wall','工业风红砖墙')
def _(k): slab(k,[],'#8a5040'); grid(k,[],BK,.25,.10,0,H,.13,3,off=True,d=.014)
@iw('wall-chalkboard','黑板墙','Chalkboard Wall','整面黑板墙')
def _(k): slab(k,[],CR); trim(k); [k.add(F(s,0,.75,box(1.92,1.65,.035,'#a8743f',.010)),False) for s in(-1,1)]; [k.add(F(s,0,.82,box(1.78,1.51,.045,'#2f5a48',0)),False) for s in(-1,1)]; [k.add(F(s,0,.72,box(1.8,.04,.10,'#a8743f',.006)),False) for s in(-1,1)]; k.add(F(1,-.45,1.75,text('ABC',.32,WH,.09).at(0,0,.048)),False); k.add(F(1,.40,1.35,text('1+2',.26,YL,.10).at(0,0,.048)),False); [k.add(F(1,.5+.06*i,.775,cyl(.010,.05,c,n=7,base=False).rot('z',90).at(0,0,.06)),False) for i,c in enumerate((WH,YL,PK))]
@iw('wall-glass-partition','玻璃隔断','Glass Partition','黑框玻璃隔断')
def _(k): [k.add(box(.06,H,.08,DK,.004).at(x,0,0),False) for x in(-.97,0,.97)]; [k.add(box(2.0,.06,.08,DK,.004).at(0,y,0),False) for y in(0,.90,H-.06)]; k.add(box(1.94,H-.1,.014,'g#cfe8ee',0).at(0,.05,0),'g'); k.add(box(1.90,.24,.018,'#dfeef2',0).at(0,1.35,0),False)
@iw('wall-curtain-big-window','落地窗帘墙','Curtained Window Wall','落地窗加窗帘')
def _(k):
    O=(-.80,.15,.80,2.35); slab(k,[O],CR); trim(k,[O]); win(k,*O); k.add(cyl(.018,1.96,GD,n=9,base=False).rot('z',90).at(0,2.50,.20),False); [k.add(sph(.035,GD,9,6).at(s*.98,2.50,.20),False) for s in(-1,1)]
    for s in(-1,1): X=np.linspace(0,.42,22); v=[(s*(.96-x),y,.18+.035*math.sin(x*70)) for y in(2.49,.06) for x in X]; n=len(X); f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; f=f if s<0 else [q[::-1] for q in f]; b=len(v); v+=[(x,y,z-.012) for x,y,z in v]; f+=[tuple(b+q for q in t[::-1]) for t in f]; m=M(v,f,['#c85a4a']*len(f)); m2=m; k.add(m if np.cross(m.v[f[0][1]]-m.v[f[0][0]],m.v[f[0][2]]-m.v[f[0][0]])[2]>0 else m.flip(),False)
@iw('wall-bookshelf-builtin','嵌入式书墙','Built-in Bookshelf Wall','嵌满书的整面书墙')
def _(k):
    k.add(box(2.0,H,.05,'#7a4a30',0).at(0,0,-.10),'w'); [k.add(box(.06,H,.30,'#8a5636',.006).at(x,0,.03),f'v{x}') for x in(-.97,0,.97)]; ys=[0,.10,.62,1.10,1.58,2.06,H-.08]; [k.add(box(2.0,.05 if i else .10,.30,'#8a5636',.006).at(0,y,.03),False) for i,y in enumerate(ys)]; g=np.random.default_rng(5); C=('#7a3a4a','#3a5a8a','#4a7a4a','#b8862f','#5a3a8a','#2f6a70','#c85a3a','#d8c8a0')
    for y in ys[1:-1]:
        for x0 in(-.94,.03):
            x=x0
            while x<x0+.86:
                w=g.uniform(.025,.055);h=g.uniform(.26,.38)
                if g.random()<.86: k.add(box(w-.003,h,g.uniform(.15,.19),C[g.integers(8)],.003).at(x+w/2,y+.05,.05),False)
                x+=w
    k.h['wall']=[box(2.0,H,.34,WH,0).at(0,0,.03).v]
@iw('wall-shoji','障子墙','Shoji Wall','和风障子墙')
def _(k): k.add(box(1.96,2.4,.02,'#fbf6e6',0).at(0,.1,0),'w'); [k.add(box(.07,H,.10,WD,.004).at(x,0,0),False) for x in(-.965,0,.965)]; [k.add(box(2.0,.08,.10,WD,.004).at(0,y,0),False) for y in(0,2.42,H-.08)]; [k.add(box(.022,2.4,.04,WD,0).at(x,.08,0),False) for x in(-.72,-.48,-.24,.24,.48,.72)]; [k.add(box(1.9,.022,.04,WD,0).at(0,y,0),False) for y in(.48,.88,1.28,1.68,2.08)]; k.add(box(1.96,.24,.03,'#e8dcc0',0).at(0,2.50,0),'w')
@iw('wall-corner-interior','白墙转角','Interior Wall Corner','室内墙 90° 转角')
def _(k): k.add(box(T,H,T,CR,.0)); k.add(box(T+.05,.12,T+.05,WH,.005),False); k.add(box(T+.05,.10,T+.05,WH,.005).at(0,H-.10,0),False)
@iw('wall-half','矮墙','Half Wall','带台面的半高隔墙')
def _(k): k.add(box(2.0,.95,T-.008,CR,0)); [k.add(F(s,0,0,box(2.0,.12,.05,WH,.006)),False) for s in(-1,1)]; k.add(box(2.0,.06,T+.12,'#a8743f',.012).at(0,.95,0),'t')
@iw('interior-arch','室内拱门','Interior Archway','白色圆拱门洞')
def _(k):
    n=12; a=.72; y=1.55; P=[(-1.0+.004,0),(-a,0),(-a,y)]+[(-a*math.cos(PI*i/n),y+a*math.sin(PI*i/n)) for i in range(1,n)]+[(a,y),(a,0),(.996,0),(.996,H),(-.996,H)]; k.add(ext(P[::1],T,CR,0),False); [k.add(tube([(-a,yy,s*.10) for yy in(0,.5,1.0,1.4)]+[(-a*math.cos(PI*i/n),y+a*math.sin(PI*i/n),s*.10) for i in range(0,n+1)]+[(a,yy,s*.10) for yy in(1.4,1.0,.5,0)],.035,WH,7,60),False) for s in(-1,1)]; [k.h.__setitem__(f'p{s}',[box(1-a,H,T,CR,0).at(s*(1+a)/2,0,0).v]) for s in(-1,1)]; k.h['t']=[box(2.0,H-y-a,T,CR,0).at(0,y+a,0).v]
@iw('interior-staircase','室内木楼梯','Interior Staircase','带扶手的室内木楼梯，正好上一层',maxh=16)
def _(k): n=14;h=H/n;d=.27; [k.add(box(1.2,.045,d+.03,'#a8703f',.006).at(0,h*(i+1)-.045,-d*i),False) for i in range(n)]; [k.add(box(1.16,h-.04,.02,WH,0).at(0,h*i,-d*i+d/2-.01),False) for i in range(n)]; [k.h.__setitem__(f's{i}',[box(1.2,h,d,WH,0).at(0,h*i,-d*i).v]) for i in range(n)]; P=[(d/2+.02,0),(d/2+.02,h),(-d*(n-1)-d/2,H),(-d*(n-1)-d/2,H-.35),(d/2-.35,0)]; [k.add(ext(P[::-1] if 0 else P,.05,WH,.005).rot('y',-90).at(s*.62,0,0),False) for s in(-1,1)]; [k.add(cyl(.018,.88,WH,n=7).at(.56,h*(i+1),-d*i),False) for i in range(n)]; k.add(tube([(.56,h+.90,.05),(.56,H+.90,-d*(n-1)-.05)],.035,'#8a5636',9),False); [k.add(box(.09,1.05,.09,'#8a5636',.01).at(.56,y,z),False) for y,z in((h*.0,.08),(H,-d*(n-1)-.05))]
# 地面
@fl('floor-herringbone','人字拼木地板','Herringbone Floor','人字拼木地板')
def _(k):
    k.add(box(2.0,.05,2.0,'#8a5a34',0)); L,w=.40,.10; g=np.random.default_rng(2); P=[]
    for i in range(-16,17):
        for j in range(-16,17):
            for q in(0,1):
                u=i*w+j*L if 0 else 0
    r=math.sqrt(.5); c0=[]
    for a in range(-14,15):
        for b in range(-4,5):
            x,y=a*w+b*L*1.0,a*w-b*L*1.0; c0+=[(x,y,L,w),(x+L-w if 0 else x-w,y+0 if 0 else y+w,w,L)] if 0 else [(x,y,L,w),(x+L,y+w-L,w,L)]
    def clip(poly):
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
            o=[]
            for p,q in zip(poly,poly[1:]+poly[:1]):
                dp,dq=1-.002-s*p[ax],1-.002-s*q[ax]
                if dp>=0: o.append(p)
                if dp*dq<0: t=dp/(dp-dq); o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
            poly=o
            if len(poly)<3: return None
        return poly
    m=[]
    for n,(x,y,lw,lh) in enumerate(c0):
        e=.004; R_=[(x+e,y+e),(x+lw-e,y+e),(x+lw-e,y+lh-e),(x+e,y+lh-e)]; R_=[((a-b)*r,(a+b)*r) for a,b in R_]; p=clip(R_)
        if p: m.append(M([(a,.056,-b) for a,b in p],[tuple(range(len(p)))],[tone('#c9935a',g.uniform(-.13,.10))]))
    k.add(join(m),False); drop(k,.056)
@fl('floor-marble','大理石地面','Marble Floor','抛光大理石地砖')
def _(k): k.add(box(2.0,.05,2.0,'#b8b4ac',0)); g=np.random.default_rng(4); [k.add(box(.99,.012,.99,tone(MR,g.uniform(-.04,.03)),.003).at(x,.045,z),False) for x in(-.5,.5) for z in(-.5,.5)]; [k.add(tube([(x+d*t,.0575,z+.45*(t-.5)*2*.45+.05*math.sin(t*7+x*3)) for t in np.linspace(0,1,7)],.006,'#c8c4bc',4,12,flat=.2,normal=(0,1,0)),False) for x,z,d in((-.92,-.5,.75),(.10,-.6,.7),(-.9,.45,.6),(.15,.5,.75))]; k.add(box(.20,.0135,.20,'#4a5058',.002).rot('y',45).at(0,.045,0),False); drop(k,.057)
@fl('floor-carpet','地毯地面','Carpet Floor','满铺格纹地毯')
def _(k): k.add(box(2.0,.05,2.0,'#8a3f48',0)); [k.add(box(.22,.006,.22,'#a85a5a',0).rot('y',45).at(-.75+.5*i,.047,-.75+.5*j),False) for i in range(4) for j in range(4)]; [k.add(box(.09,.008,.09,YL,0).rot('y',45).at(-.75+.5*i,.047,-.75+.5*j),False) for i in range(4) for j in range(4)]; [k.add(box(.05,.006,.05,YL,0).rot('y',45).at(-.5+.5*i,.047,-.5+.5*j),False) for i in range(3) for j in range(3)]; drop(k,.05)
@fl('floor-tatami','榻榻米','Tatami Floor','两张榻榻米')
def _(k): [k.add(join([box(1.96 if a==0 else 1.96,.05,.97,'#c8c088',.003),box(1.97,.052,.05,'#3f5a48',0).at(0,0,.46),box(1.97,.052,.05,'#3f5a48',0).at(0,0,-.46)]+[box(.004,.0505,.86,'#b4ac74',0).at(-.93+.098*i,0,0) for i in range(20)]).at(0,0,z)) for a,z in((0,-.5),(0,.5))]; drop(k,.05)
@fl('floor-bath-mosaic','马赛克地砖','Mosaic Tile Floor','蓝白马赛克地砖')
def _(k): k.add(box(2.0,.045,2.0,'#a8b0b4',0)); n=12;s=2/n; g=np.random.default_rng(3); k.add(join([M([(x-s*.47,.05,z+s*.47),(x+s*.47,.05,z+s*.47),(x+s*.47,.05,z-s*.47),(x-s*.47,.05,z-s*.47)],[(0,1,2,3)],[tone(('#eef4f6','#7fb8cc','#4f8aa8')[0 if (i+j)%2 else (1 if (i%4+j%4)%3 else 2)],g.uniform(-.04,.04))]) for i in range(n) for j in range(n) for x,z in((-1+s*(i+.5),-1+s*(j+.5)),)]),False); drop(k,.05)
@fl('floor-terracotta','陶砖地面','Terracotta Floor','六角陶砖地面')
def _(k):
    k.add(box(2.0,.045,2.0,'#d8c0a0',0)); g=np.random.default_rng(6); r=.20; P=[]
    for i in range(-7,8):
        for j in range(-7,8):
            x=i*r*1.5;z=(j+(i%2)/2)*r*math.sqrt(3); q=[(np.clip(x+.94*r*math.cos(TAU*a/6),-.998,.998),.05,np.clip(z-.94*r*math.sin(TAU*a/6),-.998,.998)) for a in range(6)]
            if abs(x)<1+r and abs(z)<1+r:
                m=M(q,[tuple(range(6))],[tone('#c8704a',g.uniform(-.12,.10))])
                if np.ptp(m.v[:,0])>.02 and np.ptp(m.v[:,2])>.02: P.append(m)
    k.add(join(P),False); drop(k,.05)
@fl('floor-concrete-factory','工厂水泥地','Factory Floor','带黄线的水泥地')
def _(k): k.add(box(2.0,.05,2.0,'#8f9296',0)); [k.add(box(2.0,.004,.10,YL,0).at(0,.048,s*.85),False) for s in(-1,1)]; [k.add(tube([(x,.0505,z),(x+.2,.0505,z+.12),(x+.35,.0505,z+.08),(x+.5,.0505,z+.25)],.004,'#6a6e74',4,8,flat=.2,normal=(0,1,0)),False) for x,z in((-.8,-.4),(.2,.1))]; [k.add(box(.004,.003,2.0,'#7a7e84',0).at(x,.048,0),False) for x in(0,)]; drop(k,.05)
@fl('floor-rubber-play','儿童软垫地面','Play Mat Floor','彩色拼接软垫')
def _(k): C=(RD,YL,CY,GN); [k.add(box(.496,.05,.496,C[(i+2*j)%4],.008).at(-.75+.5*i,0,-.75+.5*j),'f') for i in range(4) for j in range(4)]; drop(k,.05)
@fl('floor-metal-grate','金属格栅地面','Metal Grate Floor','可透视的格栅地面')
def _(k): [k.add(box(2.0,.06,.05,IR,0).at(0,0,z),False) for z in(-.975,-.325,.325,.975)]; [k.add(box(.05,.06,2.0,IR,0).at(x,0,0),False) for x in(-.975,0,.975)]; [k.add(box(.012,.04,1.94,GY,0).at(-.90+i*.075,.02,0),False) for i in range(25)]; [k.add(box(1.94,.02,.012,GY,0).at(0,.035,-.85+.17*i),False) for i in range(11)]; k.h['f']=[box(2.0,.06,2.0,IR,0).v]; drop(k,.06)
# 外墙
@ex('facade-office-window','写字楼外墙','Office Facade','玻璃幕墙单元')
def _(k): k.add(box(2.0,.70,T-.008,'#5a6472',0)); k.add(box(2.0,.30,T-.008,'#5a6472',0).at(0,H-.30,0)); k.add(box(1.94,1.80,.04,'#7fb8d8',0).at(0,.70,0),'g'); [k.add(box(.06,H,T+.04,'#c8d0d8',.004).at(x,0,0),False) for x in(-.97,-.32,.32,.97)]; [k.add(box(2.0,.06,T+.04,'#c8d0d8',.004).at(0,y,0),False) for y in(.66,1.70,2.48)]; [k.add(ext([(0,0),(.12,0),(.50,.95),(.38,.95)],.045,'#a8d4e8',0).at(-.90+.64*i,.74,0),False) for i in range(3)]
@ex('facade-apartment-balcony','公寓阳台外墙','Apartment Balcony Facade','带阳台和推拉门的外墙')
def _(k): O=(-.75,.1,.75,2.2); slab(k,[O],'#e8d8c0'); win(k,*O,cross=False); k.add(box(.05,2.0,.09,WH,.003).at(0,.12,0),False); k.add(box(2.0,.14,1.0,'#c8c0b4',.01).at(0,0,.60),'b'); [k.add(cyl(.012,.85,IR,n=6).at(x,.14,1.05),False) for x in np.linspace(-.95,.95,14)]; [k.add(cyl(.012,.85,IR,n=6).at(s*.95,.14,z),False) for s in(-1,1) for z in np.linspace(.2,.95,6)]; [k.add(tube([a,b],.022,IR,7),False) for a,b in(((-.95,1.0,.10),(-.95,1.0,1.07)),((-.97,1.0,1.05),(.97,1.0,1.05)),((.95,1.0,1.07),(.95,1.0,.10)))]; k.h['r']=[box(2.0,.9,.05,IR,0).at(0,.14,1.05).v]; k.add(join([lathe([(.09,0),(.12,.18),(.10,.18),(0,.15)],'#c8704a',14),blob(.16,GR,3,(1,.9,1),.14,8,2).at(0,.30,0)]).at(-.68,.14,.80),False)
@ex('facade-shopfront','商店橱窗外墙','Shopfront Facade','大橱窗、门和遮阳篷')
def _(k): k.add(box(2.0,.45,T,GN,.004)); k.add(box(2.0,.62,T,GN,.004).at(0,H-.62,0)); k.add(box(1.06,1.72,.03,'g#cfe6ee',0).at(-.42,.45,0),'g'); [k.add(box(.08,1.75,T+.02,tone(GN,-.12),.004).at(x,.44,0),False) for x in(-.96,.14,.96)]; k.part('Door',(.20,0,.02),join([box(.72,2.12,.05,tone(GN,-.12),.006).at(.56,.02,.02),box(.52,1.45,.06,'g#cfe6ee',0).at(.56,.55,.02),box(.03,.26,.10,GD,.004).at(.85,.95,.04)]),'d'); n=9; [k.add(box(2.0/n,.025,.75,(RD,WH)[i%2],0,False).rot('x',24).at(-1.0+2.0*(i+.5)/n,2.13,.42),False) for i in range(n)]; [k.add(ext([(-1/n,0),(1/n,0),(1/n,-.10),(0,-.16),(-1/n,-.10)][::-1],.02,(RD,WH)[i%2],0).at(-1.0+2.0*(i+.5)/n,1.98,.765),False) for i in range(n)]; k.add(box(1.5,.34,.05,DK,.01).at(0,2.36,.11),False); k.add(text('SHOP',.22,YL,.14,1.1).at(0,2.53,.138),False)
@ex('facade-garage-door','车库门外墙','Garage Door Facade','卷帘车库门，门片可上移')
def _(k): O=(-.85,0,.85,2.3); slab(k,[O],'#d8d0c4'); [k.add(box(.08,2.34,T+.05,WH,.005).at(s*.88,0,0),False) for s in(-1,1)]; k.add(box(1.84,.08,T+.05,WH,.005).at(0,2.30,0),False); k.part('Shutter',(0,0,0),join([box(1.70,.36,.05,tone('#c8ccd0',(-.04,.04)[i%2]),.010).at(0,.01+.38*i,0) for i in range(6)]+[box(.30,.03,.04,DK,.004).at(0,.22,.04)]+[box(.30,.18,.055,'#7fb8d8',0).at(-.6+.4*j,1.62,0) for j in range(4)]),'d')
@ex('facade-stucco-round-door','地中海外墙','Mediterranean Facade','蓝门白墙的外墙')
def _(k): slab(k,[],'#fbf8f0'); d=ext([(-.45,0),(.45,0),(.45,1.55)]+[(.45*math.cos(a),1.55+.45*math.sin(a)) for a in np.linspace(.2,PI-.2,9)]+[(-.45,1.55)],.05,BL,.004); k.add(ext([(-.55,0),(.55,0),(.55,1.55)]+[(.55*math.cos(a),1.55+.55*math.sin(a)) for a in np.linspace(.2,PI-.2,9)]+[(-.55,1.55)],.04,'#d8c8a8',.006).at(-.25,0,T/2),False); k.add(d.at(-.25,0,T/2+.03),False); [k.add(box(.012,1.9,.055,tone(BL,-.2),0).at(-.25+x,.02,T/2+.03),False) for x in(-.22,0,.22)]; k.add(sph(.030,GD,9,6).at(.08,.95,T/2+.08),False); k.add(join([box(.46,.62,.05,BL,.006),box(.36,.52,.06,'#9ad0e8',0).at(0,.05,0),box(.03,.52,.07,BL,0).at(0,.05,0)]).at(.66,1.35,T/2),False); k.add(join([box(.56,.14,.18,'#c8704a',.01)]+[blob(.08,(PK,RD,GR)[i%3],i,(1,.9,1),.14,12,2).at(-.20+.10*i,.19,0) for i in range(5)]).at(.66,1.14,T/2+.09),False)
@ex('facade-fire-escape','消防梯外墙','Fire Escape Facade','红砖墙加铁制消防梯')
def _(k): slab(k,[WO],'#8a5040'); grid(k,[WO],BK,.25,.10,0,H,.13,3,off=True,d=.014); win(k,*WO); k.add(box(2.0,.05,.95,IR,0).at(0,.55,.60),'p'); [k.add(cyl(.012,.9,IR,n=6).at(x,.6,1.04),False) for x in np.linspace(-.97,.97,9)]; [k.add(tube([a,b],.014,IR,6),False) for y in(1.05,1.48) for a,b in(((-.97,y,.12),(-.97,y,1.05)),((-.98,y,1.04),(.98,y,1.04)),((.97,y,1.05),(.97,y,.12)))]; [k.add(box(.05,.03,1.95,IR,0).rot('x',-52).at(.35+s*.22,1.45,.55) if 0 else tube([(.35+s*.22,.60,.95),(.35+s*.22,2.78,.30)],.018,IR,5),False) for s in(-1,1)]; [k.add(box(.44,.02,.12,IR,0).at(.35,.85+.27*i,.88-.080*i),False) for i in range(7)]
@ex('awning-striped','条纹遮阳篷','Striped Awning','可贴墙的遮阳篷',origin='wall',maxh=8)
def _(k): n=11; [k.add(box(2.0/n,.025,.95,(CY,WH)[i%2],0,False).rot('x',26).at(-1.0+2.0*(i+.5)/n,0,.43),'a') for i in range(n)]; [k.add(ext([(-1/n,0),(1/n,0),(1/n,-.12),(0,-.19),(-1/n,-.12)][::-1],.02,(CY,WH)[i%2],0).at(-1.0+2.0*(i+.5)/n,-.19,.865),False) for i in range(n)]; k.add(box(2.0,.08,.08,WH,.01).at(0,.17,.02),False); [k.add(tube([(s*.95,-.35,0),(s*.95,-.18,.80)],.012,GY,6),False) for s in(-1,1)]
@ex('revolving-door','旋转门','Revolving Door','四扇旋转门，门芯可转',maxh=10)
def _(k): R=1.05; A=[np.linspace(.45,PI-.45,10),np.linspace(PI+.45,TAU-.45,10)]; [k.add(join([ext([(R*math.cos(p),R*math.sin(p)),(R*math.cos(q),R*math.sin(q)),((R+.03)*math.cos(q),(R+.03)*math.sin(q)),((R+.03)*math.cos(p),(R+.03)*math.sin(p))],2.3,'g#cfe6ee',0).rot('x',90).rot('y',90).at(0,1.2,0) for p,q in zip(a[:-1],a[1:])]),f's{i}') for i,a in enumerate(A)]; k.add(cyl(R+.10,.35,IR,n=30,b=.02).at(0,2.35,0),'t'); k.add(cyl(R+.06,.05,IR,n=30,b=0),False); k.add(cyl(R-.02,.055,'#8f949a',n=30,b=0),False); [k.add(cyl(.045,2.35,GD,n=9).at((R+.02)*math.sin(a),0,(R+.02)*math.cos(a)),False) for a in(.45,-.45,PI-.45,PI+.45)]; k.part('Rotor',(0,0,0),join([cyl(.05,2.28,GD,n=12).at(0,.06,0)]+[join([box(.92,2.2,.02,'g#cfe6ee',0).at(.50,.10,0),box(.05,2.2,.05,GD,.004).at(.95,.10,0),box(.94,.06,.05,GD,.004).at(.50,.10,0),box(.94,.06,.05,GD,.004).at(.50,2.24,0),box(.5,.05,.08,GD,.01).at(.55,1.05,0)]).rot('y',a) for a in(45,135,225,315)]),'r')
# 屋顶
@rf('roof-flat','平屋顶','Flat Roof','带防水层的平屋顶块')
def _(k): k.add(box(2.0,.20,2.0,'#9a9ea4',0)); k.add(box(1.99,.02,1.99,'#6a6f76',0).at(0,.195,0),False); [k.add(box(.03,.012,1.99,'#5a5f66',0).at(x,.21,0),False) for x in(-.33,.33)]
@rf('roof-parapet','女儿墙','Roof Parapet','平屋顶边缘矮墙')
def _(k): k.add(box(2.0,.70,T,CR,.0)); k.add(box(2.0,.10,T+.14,'#c8c0b4',.012).at(0,.70,0),'t')
@rf('roof-parapet-corner','女儿墙转角','Parapet Corner','女儿墙的转角柱')
def _(k): k.add(box(T+.10,.80,T+.10,CR,.0)); k.add(box(T+.26,.12,T+.26,'#c8c0b4',.012).at(0,.78,0),'t')
@rf('roof-skylight','天窗','Skylight','平屋顶上的斜天窗')
def _(k): k.add(ext([(-.60,0),(.60,0),(.60,.28),(-.60,.62)],1.3,WH,.01).rot('y',-90)); T_=lambda m:m.rot('x',math.degrees(math.atan2(.34,1.2))).at(0,.455,0); k.add(T_(box(1.34,.05,1.32,IR,.01)),False); [k.add(T_(box(.56,.06,1.12,'#7fb8d8',0).at(s*.31,.0,0)),False) for s in(-1,1)]
@rf('roof-dormer','老虎窗','Dormer Window','斜屋顶上的老虎窗')
def _(k): k.add(ext([(.60,0),(.60,1.05),(-.75,1.05)],1.1,CR,0).rot('y',-90).rot('y',0)); k.add(ext([(-.55,0),(.55,0),(0,.48)],1.5,CR,0).at(0,1.05,-.15)); [k.add(tiles(k,1.75,.86,'#b5533f',step=.2,b=0,seed=3).rot('x',41).rot('y',a).at(0,1.62,-.15),f'r{a}') for a in(90,-90)]; k.add(join([box(.76,.82,.06,WH,.006),box(.62,.68,.08,'#9ad0e8',0).at(0,.07,0),box(.04,.68,.09,WH,0).at(0,.07,0),box(.62,.04,.09,WH,0).at(0,.40,0)]).at(0,.16,.60),False)
@rf('roof-ac-unit','屋顶空调机组','Rooftop AC Unit','屋顶空调外机，风扇可转')
def _(k): k.add(box(1.3,.80,1.0,'#c8ccd0',.02).at(0,.12,0)); [k.add(box(.12,.14,1.0,IR,0).at(x,0,0),False) for x in(-.5,.5)]; [k.add(box(1.1,.03,.012,'#8a9096',0).at(0,.24+.08*i,.503),False) for i in range(8)]; [k.add(torus(.24,.025,IR,26,6).at(x,.93,0),False) for x in(-.32,.32)]; [k.part(n,(x,.93,0),join([cyl(.05,.04,IR,n=12).at(x,.92,0)]+[ext([(-.03,.04),(.05,.04),(.07,.21),(-.02,.22)],.008,GY,0).rot('x',-78).rot('y',a*90).at(x,.94,0) for a in range(4)])) for x,n in((-.32,'Fan_L'),(.32,'Fan_R'))]
@rf('roof-water-tank','屋顶水箱','Rooftop Water Tank','架在屋顶的蓝色水箱')
def _(k): [k.add(box(.07,.5,.07,IR,.004).at(sx*.45,0,sz*.45),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(1.1,.06,1.1,IR,.004).at(0,.48,0)); k.add(lathe([(.50,.54),(.52,.60),(.52,1.45),(.40,1.62),(.14,1.68),(.14,1.74),(0,1.75)],BL,26)); [k.add(torus(.523,.014,tone(BL,-.12),26,5).at(0,y,0),False) for y in(.80,1.02,1.24)]; k.add(tube([(.50,.70,0),(.68,.70,0),(.70,.4,0),(.70,0,0)],.03,GY,8,12),False)
@rf('rooftop-neon-sign','霓虹招牌架','Rooftop Neon Sign','屋顶霓虹招牌',themes=('建筑','城市'))
def _(k): [k.add(tube([(s*.8,0,-.35),(s*.8,1.6,0)],.035,IR,6),f'b{s}') for s in(-1,1)]; [k.add(box(.06,1.7,.06,IR,.004).at(s*.8,0,0),f'{s}') for s in(-1,1)]; [k.add(box(1.8,.05,.05,IR,0).at(0,y,0),False) for y in(.55,1.62)]; k.add(join([ext([(x,y) for x,y in((-1.0,0),(1.0,0),(1.0,.95),(-1.0,.95))],.07,'#2a2440',.01)]).at(0,.62,.05),'s'); T_=text('OPEN',.42,'e#ff6ac0',.13,1.05); k.add(T_.at(0,1.12,.095),False); [k.add(sph(.030,'e#ffe06a',7,5).at(x,y,.095),False) for x,y in[(-.92+.23*i,yy) for i in range(9) for yy in(.68,1.51)]+[(s*.94,.80+.20*j) for s in(-1,1) for j in range(4)]]
