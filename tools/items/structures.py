"""建筑模块（2 m 网格，层高 2.8 m，墙厚 0.2 m）、整栋小建筑、地牢机关"""
from kit import *
from weapons import crystal,orient
from furniture import planks,flame,knob,books
from plants import blob,flower,grassb,rk,ore,GR,GL,SO,SN
IR,WH,RD,BL,YL,GN,DK='#4a515e','#f4f1ea','#b5483f','#3f78b0','#f2b93a','#4f9a56','#23272f'
PL,BE,SG='#f0e2c4','#7a4f33','#aaa498'
W,H,T=2.0,2.8,.2
def bd(*a,**k): return item(*a[:3],'buildings',a[3],**(dict(themes=('建筑','模块'),origin='grid',maxh=16,q=.0016)|k))
def pr(*a,**k): return item(*a[:3],'props',a[3],**(dict(themes=('机关','地牢'),maxh=12)|k))
def drop(k,d):
    """整体下移，让地面模块的可走表面落在 y=0"""
    k.p=[m.at(0,-d,0) for m in k.p]; k.h={a:[v-V(0,d,0) for v in x] for a,x in k.h.items()}
def rects(ops,w=W,h=H):
    """把带洞的墙拆成矩形：ops=[(x0,y0,x1,y1)]"""
    X=sorted({-w/2,w/2,*[a for o in ops for a in(o[0],o[2])]}); R=[]
    for a,b in zip(X,X[1:]):
        cuts=sorted((o[1],o[3]) for o in ops if o[0]<=a+1e-6 and o[2]>=b-1e-6); y=0
        for c,d in cuts:
            if c>y+1e-6: R.append((a,y,b,c))
            y=max(y,d)
        if y<h-1e-6: R.append((a,y,b,h))
    out=[]
    for r in R:
        for i,o in enumerate(out):
            if abs(o[2]-r[0])<1e-6 and abs(o[1]-r[1])<1e-6 and abs(o[3]-r[3])<1e-6: out[i]=(o[0],o[1],r[2],r[3]); break
        else: out.append(r)
    return out
def slab(k,ops,c,t=T,h=H):
    """墙体，边缘内缩 4 mm，避免和木架、石块共面闪烁"""
    e=.004; R=rects(ops,W,h)
    if len(ops)==1 and ops[0][1]==0:
        x0,_,x1,y1=ops[0]; a=W/2-e; k.add(ext([(-a,e),(x0,e),(x0,y1),(x1,y1),(x1,e),(a,e),(a,h-e),(-a,h-e)],t,c,0),False); [k.h.setdefault(f'w{i}',[]).append(box(q[2]-q[0],q[3]-q[1],t,c,0).at((q[0]+q[2])/2,q[1],0).v) for i,q in enumerate(R)]; return
    for i,(x0,y0,x1,y1) in enumerate(R): x0,x1=max(x0,e-W/2),min(x1,W/2-e); y0,y1=max(y0,e),min(y1,h-e); k.add(box(x1-x0,y1-y0,t,c,0).at((x0+x1)/2,y0,0),f'w{i}')
def hit(ops,x0,y0,x1,y1): return any(x0<o[2]-.01 and x1>o[0]+.01 and y0<o[3]-.01 and y1>o[1]+.01 for o in ops)
def bricks(k,ops,c,seed=1,t=T,h=H,rh=.28,d=.022,fill=1.,arch=None):
    """石块/砖块贴面，前后两面都有"""
    g=np.random.default_rng(seed); n=round(h/rh)
    for r in range(n):
        x=-W/2; off=r%2
        while x<W/2-.01:
            w=g.uniform(.34,.52) if not(off and x==-W/2) else .22; w=W/2-x if W/2-x-w<.16 else w; X0,Y0=x+.008,r*rh+.008; X1,Y1=x+w-.008,(r+1)*rh-.008; x+=w
            for o in ops:
                if hit([o],X0,Y0,X1,Y1):
                    if Y1>o[1] and Y0<o[3]:
                        if X0<o[0]: X1=o[0]-.004
                        elif X1>o[2]: X0=o[2]+.004
                        else: X1=X0
            if X1-X0>.05 and g.random()<fill:
                cc=tone(c,g.uniform(-.13,.12)); [k.add(box(X1-X0,Y1-Y0,d,cc,.008,False).at((X0+X1)/2,(Y0+Y1)/2,s*(t/2+d/2-.004)),False) for s in(-1,1)]
def timber(k,ops,bars): [k.add(box(L,w,T+.05,BE,.008,False).rot('z',a).at(x,y,0),False) for x,y,L,w,a in bars]
FR=[(0,.07,2.0,.14,0),(0,2.73,2.0,.14,0),(-.93,1.4,2.8,.14,90),(.93,1.4,2.8,.14,90)]
def win(k,x0,y0,x1,y1,c=WH,cross=True,t=.10):
    w,h=x1-x0,y1-y0;x=(x0+x1)/2; [k.add(box(w,.06,t,c,.006).at(x,y,0),False) for y in(y0,y1-.06)]; [k.add(box(.06,h,t,c,.006).at(a,y0,0),False) for a in(x0+.03,x1-.03)]; k.add(box(w-.1,h-.1,.012,'g#cfe6ee',0).at(x,y0+.05,0),'glass')
    if cross: k.add(box(.035,h,t*.7,c,.004).at(x,y0,0),False); k.add(box(w,.035,t*.7,c,.004).at(x,y0+h*.55,0),False)
def door(w,h,c,t=.05,kind='plank',m=IR):
    """门扇，合页在 x=0，向 +x 展开"""
    P=[]
    if kind=='plank':
        n=max(3,round(w/.17)); P+=[box(w/n-.004,h,t,(c,tone(c,-.07))[i%2],.005).at(w*(i+.5)/n,0,0) for i in range(n)]; P+=[box(w*.86,.07,t+.016,m,.004).at(w*.45,y,0) for y in(h*.16,h*.78)]
    else:
        P+=[box(w,h,t,c,.006).at(w/2,0,0)]; P+=[box(pw,ph,t+.014,tone(c,.12),.006).at(px,py,0) for px,py,pw,ph in((w*.29,h*.08,w*.3,h*.34),(w*.71,h*.08,w*.3,h*.34),(w*.29,h*.50,w*.3,h*.42),(w*.71,h*.50,w*.3,h*.42))]
    P+=[torus(.045,.010,m,16,6).rot('x',90).at(w*.88,h*.47,s*(t/2+.014)) for s in(-1,1)] if kind=='plank' else [join([cyl(.012,.04,GD,n=10,base=False).rot('x',90),sph(.028,GD,12,8).at(0,0,s*.03)]).at(w*.9,h*.47,s*(t/2+.02)) for s in(-1,1)]
    return join(P)
# —— 木架灰泥墙
DO=(-.5,0,.5,2.1); WO=(-.55,.95,.55,2.05)
@bd('cottage-wall','木架墙','Timber Wall','半木结构墙板，2 m 模块')
def _(k): slab(k,[],PL); timber(k,[],FR+[(0,1.4,2.6,.12,52)])
@bd('cottage-wall-cross','木架墙（交叉）','Timber Wall Cross','带 X 形木架的墙板，2 m 模块')
def _(k): slab(k,[],PL); timber(k,[],FR+[(0,1.4,2.0,.12,0),(0,.75,1.95,.10,33),(0,.75,1.95,.10,-33),(0,2.05,1.0,.10,90)])
@bd('cottage-wall-window','木架墙（窗）','Timber Wall Window','带窗户和窗台花盒的木架墙，2 m 模块')
def _(k): slab(k,[WO],PL); timber(k,[WO],FR+[(0,.90,2.0,.12,0),(0,2.10,2.0,.12,0),(-.60,1.5,1.2,.10,90),(.60,1.5,1.2,.10,90)]); win(k,*WO); k.add(box(1.0,.16,.16,WD,.01).at(0,.78,.21),False); g=np.random.default_rng(1); [k.add(blob(.085,GL,i,(1.3,.8,.9),.12,4,1).at(-.36+i*.18,.96,.21),False) for i in range(5)]; [k.add(flower(.045,(RD,YL,'#e88ab0')[i%3],n=5).rot('x',50).at(-.42+i*.12,1.0+.02*(i%2),.27),False) for i in range(8)]
@bd('cottage-wall-door','木架墙（门）','Timber Wall Door','带木门的木架墙，2 m 模块；门单独一件见“木板门”')
def _(k): slab(k,[DO],PL); timber(k,[DO],[FR[1],FR[2],FR[3],(0,2.17,2.0,.14,0),(-.57,1.05,2.1,.13,90),(.57,1.05,2.1,.13,90)]); k.add(door(1.0,2.09,'#8a5a3a').at(-.5,0,0),'door')
@bd('cottage-wall-doorway','木架墙（门洞）','Timber Wall Doorway','只有门洞的木架墙，可配单独的门',)
def _(k): slab(k,[DO],PL); timber(k,[DO],[FR[1],FR[2],FR[3],(0,2.17,2.0,.14,0),(-.57,1.05,2.1,.13,90),(.57,1.05,2.1,.13,90)])
@bd('cottage-corner-post','木架转角柱','Timber Corner Post','木架墙转角用的立柱')
def _(k): k.add(box(.26,2.8,.26,BE,.012)); [k.add(box(.30,.12,.30,tone(BE,-.12),.012).at(0,y,0),False) for y in(0,2.68)]
def tiles(k,w,sl,c,th=.035,seed=1,step=.26,b=.006):
    """沿坡面铺瓦：返回函数把 (x, 沿坡距离 s) 映射到位置。坡顶在原点，朝 +z 往下"""
    g=np.random.default_rng(seed);m=max(2,round(sl/step)); P=[]
    for i in range(m):
        nx=round(w/.25); of=.5*(i%2)
        for j in range(nx+(i%2)):
            x=-w/2+w*(j+.5-of)/nx; x0,x1=max(-w/2,x-w/nx/2),min(w/2,x+w/nx/2); P.append(box(x1-x0-.006,th,sl/m+.05,tone(c,g.uniform(-.12,.10)),b,False).rot('x',5).at((x0+x1)/2,th*.6,sl*(i+.5)/m))
    P.append(box(w,.05,sl,BE,0,False).at(0,-.03,sl/2)); return join(P)
@bd('roof-slope','坡屋顶','Roof Slope','45° 瓦片坡屋顶，2 m 模块，两片背对背即成屋脊')
def _(k): k.add(tiles(k,2.0,1.62,'#b5533f').rot('x',45).at(0,1.12,0))
@bd('roof-ridge','屋脊','Roof Ridge','双坡屋顶带屋脊，2 m 模块，盖 2 m 进深')
def _(k): R=tiles(k,2.0,1.62,'#b5533f'); [k.add(R.rot('x',45).rot('y',a).at(0,1.12,0),f'{a}') for a in(0,180)]; k.add(tube([(-1.0,1.17,0),(1.0,1.17,0)],.075,'#8f3f30',8),False)
@bd('roof-gable','山墙','Roof Gable','三角山墙板，配 2 m 进深屋顶')
def _(k): k.add(ext([(-1.0,0),(1.0,0),(0,1.0)],.18,PL,0)); [k.add(box(1.44,.13,.24,BE,.008,False).rot('z',s*-45).at(s*.5-s*.03,.5-.03,0),False) for s in(-1,1)]; k.add(box(2.0,.12,.24,BE,.008).at(0,0,0),False); k.add(box(.10,.90,.23,BE,.006).at(0,0,0),False); k.add(cyl(.13,.25,WH,n=18,base=False).rot('x',90).at(0,.42,0),False); k.add(cyl(.10,.26,'#6a8aa0',n=18,b=0,base=False).rot('x',90).at(0,.42,0),False); [k.add(box(*a,WH,0,False).at(0,.42,0),False) for a in((.20,.02,.265),(.02,.20,.265))]
@bd('chimney','烟囱','Chimney','红砖烟囱',maxh=6)
def _(k):
    g=np.random.default_rng(2); k.add(box(.46,1.30,.46,'#8f4a3a',0))
    for r in range(10):
        for a in range(4):
            for x in((-.13,.10) if r%2 else (-.10,.13)): k.add(box(.225,.115,.03,tone('#b5604a',g.uniform(-.14,.12)),.005).at(x,.008+r*.128,.232).rot('y',a*90),False)
    k.add(box(.62,.10,.62,'#8a857a',.015).at(0,1.28,0)); [k.add(lathe([(.09,0),(.075,.20),(.085,.22),(.065,.22),(.06,.05),(0,.05)],'#c0704a',14).at(x,1.38,0),False) for x in(-.13,.13)]
# —— 石头 / 城堡
@bd('stone-wall-module','石墙模块','Stone Wall Module','石砌墙，2 m 模块',themes=('建筑','模块','奇幻'))
def _(k): slab(k,[],'#7f7a70'); bricks(k,[],SG)
@bd('stone-wall-window','石墙（窄窗）','Stone Wall Slit','带射箭窄窗的石墙，2 m 模块',themes=('建筑','模块','奇幻'))
def _(k): o=[(-.14,1.0,.14,2.0)]; slab(k,o,'#7f7a70'); bricks(k,o,SG,3); [k.add(box(.12,1.16,T+.07,'#c0bab0',.012).at(s*.19,.92,0),False) for s in(-1,1)]; [k.add(box(.50,.12,T+.07,'#c0bab0',.012).at(0,y,0),False) for y in(.89,2.0)]
@bd('stone-wall-arch','石墙（拱门）','Stone Wall Arch','拱形门洞石墙，2 m 模块',themes=('建筑','模块','奇幻'))
def _(k):
    R=.62;y0=1.45; n=10; sp=lambda r:[(r*math.cos(t),y0+r*math.sin(t)) for t in np.linspace(0,PI,n+1)]; [k.add(box(1.0-R,H,T,'#a09a8e',0).at(s*(1.0+R)/2,0,0),f's{s}') for s in(-1,1)]; A=sp(R)
    for i in range(n): a,b=A[i],A[i+1]; k.add(ext([(b[0],b[1]),(a[0],a[1]),(a[0],H),(b[0],H)],T,'#a09a8e',0),f'a{i//2}')
    bricks(k,[(-R-.2,0,R+.2,2.35)],SG,4); B=sp(R+.22); g=np.random.default_rng(1); [k.add(ext([A[i],B[i],B[i+1],A[i+1]],T+.08,tone('#c0bab0',g.uniform(-.08,.08)),.010),False) for i in range(n)]; [k.add(box(.22,.355,T+.08,tone('#c0bab0',g.uniform(-.08,.08)),.010).at(s*(R+.11),.005+i*.3625,0),False) for s in(-1,1) for i in range(4)]
    [k.add(box(.17,.27,.022,tone(SG,g.uniform(-.1,.1)),.006).at(s*.91,.005+i*.28,q*(T/2+.007)),False) for s in(-1,1) for q in(-1,1) for i in range(0)]
@bd('castle-battlement','城垛','Castle Battlement','城墙顶部的垛口，2 m 模块',themes=('建筑','模块','奇幻'))
def _(k): k.add(box(2.0,.40,.50,SG,.01)); k.add(box(2.0,.10,.60,'#c0bab0',.012).at(0,-.0,0),False); g=np.random.default_rng(3); [k.add(box(.56,.55,.26,tone(SG,g.uniform(-.06,.06)),.02).at(x,.40,.10)) for x in(-.5,.5)]; [k.add(box(.60,.07,.32,'#c0bab0',.012).at(x,.94,.10),False) for x in(-.5,.5)]; [k.add(box(.38,.17,.02,tone(SG,g.uniform(-.15,.1)),.005).at(-.8+i*.4+(.1 if r else 0)-.05,.12+r*.18,.252),False) for r in range(2) for i in range(5-r)]
@bd('castle-tower','城堡塔楼','Castle Tower','圆形石塔楼，带尖顶和旗子',themes=('建筑','奇幻'),maxh=8)
def _(k):
    g=np.random.default_rng(4); k.add(lathe([(1.45,0),(1.45,.3),(1.30,.5),(1.25,4.6)],'#8a857a',28)); n=16
    for r in range(15):
        R=1.275 if r>1 else 1.41-.0*r; y=.02+r*.305
        [k.add(box(TAU*R/n-.02,.285,.06,tone(SG,g.uniform(-.13,.12)),.015).at(0,y,R*math.cos(PI/n)).rot('y',360*(i+.5*(r%2))/n),False) for i in range(n) if g.random()<.86]
    k.add(lathe([(1.25,4.4),(1.62,4.75),(1.62,5.0),(0,5.0)],'#c0bab0',28)); [k.add(box(.42,.45,.18,SG,.02).at(0,5.0,1.50).rot('y',i*36),'b') for i in range(10)]; k.add(cyl(1.15,.5,SG,n=24).at(0,5.0,0),False); k.add(lathe([(1.35,5.45),(1.38,5.50),(.55,7.0),(0,8.2)],BL,24)); [k.add(torus(r,.03,tone(BL,-.2),24,5).at(0,y,0),False) for r,y in((1.10,6.0),(.83,6.5),(.52,7.05))]; k.add(cyl(.03,.9,GD,n=8).at(0,8.0,0),False); k.add(ext([(0,0),(.6,.16),(0,.36)],.02,RD,.002).at(.02,8.45,0),False)
    [k.add(join([box(.30,.75,.1,DK,.0).at(0,-.02,0),box(.42,.10,.16,'#c0bab0',.012).at(0,-.10,0),box(.42,.10,.16,'#c0bab0',.012).at(0,.72,0)]).at(0,y,1.27).rot('y',a),False) for y,a in((2.2,0),(3.4,120),(3.0,240))]; k.add(door(.95,1.9,'#8a5a3a').at(-.475,.02,1.44),False); k.add(box(1.25,.16,.22,'#c0bab0',.02).at(0,1.92,1.42),False); [k.add(box(.15,1.92,.20,'#c0bab0',.02).at(s*.55,0,1.42),False) for s in(-1,1)]
@bd('portcullis','铁闸门','Portcullis','城门的铁栅栏闸门，配拱门模块',themes=('建筑','机关','奇幻'))
def _(k): [k.add(join([box(.05,2.05,.05,IR,.006).at(x,.12,0),lathe([(0,-.12),(.036,0)],IR,4).rot('y',45).at(x,.12,0)]),'g') for x in np.linspace(-.6,.6,7)]; [k.add(box(1.34,.06,.03,IR,.006).at(0,y,s*.03),'g') for y in(.35,.80,1.25,1.70,2.08) for s in(1,)]; [k.add(sph(.022,SD,8,5).at(x,y+.03,.048),False) for x in np.linspace(-.6,.6,7) for y in(.35,.80,1.25,1.70,2.08)]
@bd('castle-gate','城堡大门','Castle Gate','双开木大门，铁条加固',themes=('建筑','奇幻'))
def _(k): [k.add(door(1.15,2.6,'#7a4f33',.09).sc(s,1,1) if s>0 else door(1.15,2.6,'#7a4f33',.09).rot('y',180),None) for s in(1,)] if 0 else None; [k.add(door(1.15,2.6,'#7a4f33',.09).rot('y',a).at(x,0,0)) for a,x in((0,-1.17),(180,1.17))]; [k.add(sph(.028,SD,8,5).at(s*x,y+.035,.056),False) for s in(-1,1) for x in(.25,.55,.85) for y in(2.6*.16,2.6*.78)]; [k.add(box(.22,3.0,.30,SG,.02).at(s*1.30,0,0)) for s in(-1,1)]; k.add(box(2.82,.26,.34,'#c0bab0',.02).at(0,2.68,0))
# —— 门窗
@bd('door-wood','木板门','Plank Door','单扇木板门，原点在合页侧底部，可直接旋转开关',origin='hinge')
def _(k): k.add(door(.98,2.07,'#8a5a3a'))
@bd('door-panel','室内门','Panel Door','白色格板室内门，原点在合页侧底部',origin='hinge')
def _(k): k.add(door(.88,2.05,WH,.045,'panel'))
@bd('door-red','红色入户门','Front Door','红色入户门带门框、信箱口和小窗',)
def _(k): k.add(door(.92,2.05,RD,.05,'panel').at(-.46,0,0),'d'); k.add(box(.24,.035,.07,GD,.005).at(0,1.0,0),False); [k.add(box(.09,2.16,.16,WH,.01).at(s*.51,0,0)) for s in(-1,1)]; k.add(box(1.11,.09,.16,WH,.01).at(0,2.07,0)); k.add(box(1.11,.03,.30,SN,.01).at(0,-.0,.05),False); k.add(cyl(.05,.07,GD,n=8,base=False).rot('x',90).at(0,1.58,0),False)
@bd('sliding-door','日式推拉门','Shoji Door','纸糊木格推拉门',themes=('建筑','古风'))
def _(k):
    for i,x in enumerate((-.45,.45)): z=.02 if i else -.02; k.add(box(.92,2.0,.012,'#fbf4e2',0).at(x,.05,z),f'{i}'); [k.add(box(.05,2.0,.032,WD,.004).at(x+s*.435,.05,z),False) for s in(-1,1)]; [k.add(box(.92,.05,.032,WD,.004).at(x,y,z),False) for y in(.05,2.0)]; k.add(box(.84,.36,.016,WL,.002).at(x,.10,z),False); [k.add(box(.014,1.54,.022,WD,0).at(x-.28+j*.187,.46,z),False) for j in range(4)]; [k.add(box(.84,.014,.022,WD,0).at(x,.46+j*.257,z),False) for j in range(7)]
    [k.add(box(1.92,.06,.11,WD,.006).at(0,y,0)) for y in(0,2.05)]; [k.add(box(.07,2.11,.11,WD,.006).at(s*.945,0,0)) for s in(-1,1)]
@bd('window-round','圆窗','Round Window','圆形木窗',origin='center')
def _(k): k.add(torus(.36,.045,WD,30,8).rot('x',90)); k.add(cyl(.34,.012,'g#cfe6ee',n=30,b=0,base=False).rot('x',90),'g'); [k.add(box(a,b,.035,WD,.004,False),False) for a,b in((.70,.035),(.035,.70))]
@bd('window-shutter','百叶窗','Shuttered Window','带蓝色百叶窗扇的窗户',origin='center')
def _(k): win(k,-.45,-.6,.45,.6); [k.add(join([box(.40,1.18,.03,BL,.006,False)]+[box(.30,.035,.045,tone(BL,.12),.003,False).rot('x',25).at(0,-.48+i*.08,0) for i in range(13)]).at(-s*.21,0,0).rot('y',-s*-20).at(s*.47+s*.42*0,0,.03).at(s*.41,0,.07)) for s in(-1,1)]; k.add(box(1.02,.05,.20,WH,.006).at(0,-.65,.04))
@bd('stained-glass','彩色玻璃窗','Stained Glass','拱形彩色玻璃窗，图案原创',origin='center',themes=('建筑','奇幻'))
def _(k):
    c=('#e0506a','#f2b93a','#3f8fd0','#5fb86a','#9a6ad0'); R=.40; o=[(-R,-.8),(R,-.8)]+[(R*math.cos(t),.35+R*1.2*math.sin(t)) for t in np.linspace(0,PI,13)]; k.add(tube([(x,y,0) for x,y in o],.04,SG,8,60,closed=True),'f')
    for i in range(12): a0,a1=TAU*i/12,TAU*(i+1)/12; f=lambda r,a:(r*math.sin(a),.28+r*math.cos(a)); k.add(ext([f(.08,a0),f(.08,a1),f(.24,a1),f(.24,a0)][::-1],.012,'g'+c[i%5],0),False)
    k.add(cyl(.08,.014,'g#ffe28a',n=12,b=0,base=False).rot('x',90).at(0,.28,0),False); [k.add(ext([(-R+.2*j,-.8+.18*i),(-R+.2*(j+1),-.8+.18*i),(-R+.2*(j+1),-.62+.18*i),(-R+.2*j,-.62+.18*i)],.010,'g'+c[(i*2+j*3)%5],0),False) for i in range(4) for j in range(4)]; k.add(ext(o,.006,'g#bfe0ee',0).at(0,0,-.006),'f'); [k.add(torus(r,.010,IR,28,5).rot('x',90).at(0,.28,0),False) for r in(.08,.24)]; [k.add(box(.80,.014,.024,IR,0,False).at(0,-.8+.18*i,0),False) for i in range(1,5)]; [k.add(box(.014,.72,.024,IR,0).at(-R+.2*j,-.8,0),False) for j in range(1,4)]
# —— 地面、楼梯
@bd('floor-wood','木地板','Wood Floor','2 m 木地板模块',origin='floor')
def _(k): g=np.random.default_rng(1); [k.add(box(w-.006,.08,.244,tone(WL,g.uniform(-.13,.08)),.005).at(x,0,-.875+i*.25),'f') for i in range(8) for x,w in(((-.5,1.0),(.5,1.0)) if i%2 else ((-.75,.5),(0,1.0),(.75,.5)))]; drop(k,0.08)
@bd('floor-stone','石板地面','Stone Floor','2 m 石板地面模块',themes=('建筑','模块','奇幻'),origin='floor')
def _(k): g=np.random.default_rng(2); k.add(box(2.0,.06,2.0,'#7f7a70',0)); [k.add(box(w-.02,.07,d-.02,tone(SG,g.uniform(-.13,.13)),.012).at(x,.03,z),False) for x,z,w,d in((-.7,-.7,.6,.6),(0,-.75,.8,.5),(.7,-.6,.6,.8),(-.6,-.1,.8,.6),(.1,-.15,.6,.7),(.7,.1,.6,.6),(-.75,.6,.5,.8),(-.1,.6,.8,.8),(.65,.7,.7,.6))]; drop(k,0.1)
@bd('floor-checker','棋盘格地砖','Checker Floor','黑白格地砖，2 m 模块',origin='floor')
def _(k): k.add(box(2.0,.05,2.0,'#8a857a',0)); [k.add(box(.49,.02,.49,(WH,'#3a4250')[(i+j)%2],.004).at(-.75+i*.5,.045,-.75+j*.5),False) for i in range(4) for j in range(4)]; drop(k,0.065)
@bd('floor-grass','草地地块','Grass Tile','2 m 草地地块',themes=('自然','模块'),origin='floor')
def _(k): k.add(box(2.0,.40,2.0,SO,.02)); k.add(box(2.0,.12,2.0,GR,.02).at(0,.34,0),False); g=np.random.default_rng(3); [k.add(ext([(-.12,0),(.12,0),(.07,-.12),(-.05,-.14)][::-1],.02,GR,0).at(x,.36,1.002).rot('y',a*90),False) for a in range(4) for x in(-.75,-.35,.1,.5,.82)]; [k.add(cyl(rr,.006,tone(GR,q),n=9,b=0).sc(1.3,1,1).at(x,.459,z),False) for x,z,rr,q in((-.6,-.5,.18,.10),(.45,-.62,.13,-.08),(.1,.15,.22,.10),(-.5,.6,.14,-.08),(.68,.45,.16,.10))]; [k.add(flower(.035,c,n=5).at(x,.468,z),False) for x,z,c in((-.55,-.45,WH),(.12,.2,YL),(.7,.5,WH),(-.2,-.78,YL),(-.75,.2,'#e88ab0'))]; drop(k,0.46)
@bd('floor-path','小路地块','Path Tile','草地上的石板小路，2 m 模块',themes=('自然','模块'),origin='floor')
def _(k): k.add(box(2.0,.40,2.0,SO,.02)); k.add(box(2.0,.12,2.0,GR,.02).at(0,.34,0),False); k.add(box(1.0,.125,2.0,'#c9a872',.004).at(0,.34,0),False); g=np.random.default_rng(5); [k.add(cyl(r,.035,tone(SG,g.uniform(-.08,.12)),n=7,b=.01).sc(1.15,1,.9).rot('y',g.uniform(0,90)).at(x,.45,z),False) for x,z,r in((-.22,-.78,.20),(.22,-.55,.21),(-.2,-.28,.22),(.24,-.02,.20),(-.23,.22,.20),(.18,.46,.22),(-.2,.74,.21),(.27,.84,.12))]; drop(k,0.46)
@bd('floor-water','水面地块','Water Tile','2 m 水面地块',themes=('自然','模块'),origin='floor')
def _(k): k.add(box(2.0,.30,2.0,SO,.02)); k.add(box(1.99,.04,1.99,'#5fb4d8',0).at(0,.285,0),False); [k.add(tube([(x-w,.327,z),(x,.327,z+.05),(x+w,.327,z)],.012,'#d8f0f8',4,10,flat=.3),False) for x,z,w in((-.4,-.5,.22),(.4,-.1,.25),(-.3,.45,.18),(.55,.65,.15),(.2,-.75,.14))]; drop(k,0.425)
@bd('stairs-wood','木楼梯','Wood Stairs','升高 2.8 m 的木楼梯，配层高',maxh=20)
def _(k):
    n=14; [k.add(box(1.0,.05,.30,WL,.008).at(0,H*(i+1)/n-.05,1.75-i*.25),f's{i}') for i in range(n)]; [k.add(tube([(s*.47,0,1.95),(s*.47,H-.12,-1.62)],.06,WD,4),False) for s in(-1,1)]; [k.add(box(.05,.9,.05,WD,.006).at(s*.47,H*(i+1)/n,1.75-i*.25),False) for s in(-1,1) for i in range(0,n,3)]; [k.add(tube([(s*.47,H/n+.92,1.80),(s*.47,H+.72-.0,-1.35)],.035,WL,8),f'h{s}') for s in(-1,1)]
@bd('stairs-stone','石台阶','Stone Steps','五级石台阶，升高 1 m',themes=('建筑','模块','奇幻'))
def _(k): [k.add(box(2.0,.2*(i+1),.32,tone(SG,(-.05,.05)[i%2]),.014).at(0,0,.64-i*.32)) for i in range(5)]; [k.add(box(2.02,.05,.35,'#c0bab0',.012).at(0,.2*(i+1)-.045,.65-i*.32),False) for i in range(5)]
@bd('stairs-spiral','旋转楼梯','Spiral Stairs','一圈的旋转楼梯，升高 2.8 m',maxh=24)
def _(k):
    n=14; k.add(cyl(.07,3.7,IR,n=14),'p'); P=[]
    for i in range(n): a=360*i/n*.9; y=H*(i+1)/n-.05; k.add(ext([(.05,-.05),(.98,-.24),(1.0,.24),(.05,.05)],.05,WL,.006).rot('x',-90).at(0,y,0).rot('y',a),f'{i}'); t=-math.radians(a); p=(.95*math.cos(t),y,.95*math.sin(t)); k.add(cyl(.013,.92,IR,n=7,b=0).at(*p),False); P.append((p[0],y+.92,p[2]))
    k.add(tube(P,.024,WD,8,60),False)
@bd('ladder-wood','木梯子','Wooden Ladder','靠墙木梯，高 2.8 m')
def _(k): [k.add(box(.06,2.8,.05,WL,.008).at(s*.22,0,0),'l') for s in(-1,1)]; [k.add(cyl(.018,.46,WD,n=8,base=False).rot('z',90).at(0,.25+i*.29,0),'l') for i in range(9)]; [k.add(torus(.045,.008,'#d9c49a',10,5).rot('z',90).rot('x',0).at(s*.22+0*.0,.25+i*.29,0).sc(1,1,1),False) for s in(-1,1) for i in(1,7)]
@bd('trapdoor','活板门','Trapdoor','地板上的活板门，带铁环',themes=('建筑','机关'))
def _(k): [k.add(box(.19,.05,.96,(WL,tone(WL,-.08))[i%2],.005).at(-.4+i*.2,.02,0),'d') for i in range(5)]; [k.add(box(.98,.02,.09,IR,.004).at(0,.068,z),False) for z in(-.30,.30)]; k.add(torus(.06,.012,IR,18,6).rot('x',18).at(0,.10,.36) if 0 else torus(.06,.012,IR,18,6).at(0,.080,.38),False); [k.add(box(1.16,.07,.09,WD,.01).at(0,0,s*.54),'f1') for s in(-1,1)]; [k.add(box(.09,.07,1.0,WD,.01).at(s*.54,0,0),'f1') for s in(-1,1)]
# —— 柱子
@bd('column-greek','罗马柱','Classical Column','带凹槽的古典石柱',themes=('建筑','古典'))
def _(k): c='#e6e0d2'; n=40; k.add(box(.72,.12,.72,c,.012)); k.add(lathe([(.34,.12),(.34,.18),(.28,.24)],c,28)); m=lathe([(.27,.22),(.265,1.0),(.23,2.42)],c,n); k.add(m.warp(lambda v:v*np.c_[1-.05*(np.cos(20*np.arctan2(v[:,0],v[:,2]))<0),np.ones(len(v)),1-.05*(np.cos(20*np.arctan2(v[:,0],v[:,2]))<0)])); k.add(lathe([(.24,2.40),(.26,2.46),(.36,2.58),(.36,2.62)],c,28)); k.add(box(.74,.14,.74,c,.012).at(0,2.62,0))
@bd('column-broken','残破石柱','Broken Column','断裂的古典石柱和碎块',themes=('建筑','废墟'))
def _(k): c='#d8d0be'; k.add(box(.72,.12,.72,c,.012)); k.add(lathe([(.34,.12),(.34,.18),(.28,.24)],c,28)); m=lathe([(.27,.22),(.268,.6),(.262,1.15),(.15,1.22),(0,1.2)],c,40); g=lambda v:np.where((v[:,1]>1.1),v[:,0]*.55+.10*np.sin(v[:,2]*17),0); k.add(m.warp(lambda v:np.c_[v[:,0]*(1-.05*(np.cos(20*np.arctan2(v[:,0],v[:,2]))<0)),v[:,1]+g(v),v[:,2]*(1-.05*(np.cos(20*np.arctan2(v[:,0],v[:,2]))<0))])); k.add(cyl(.25,.55,c,n=20,b=.03,base=False).rot('z',90).rot('y',35).at(.75,.25,.35)); rk(k,[(.55,-.35,.14,1,.7,1),(-.55,.45,.12,1,.7,1),(.2,.62,.09,1,.7,1)],s0=4,hull=False)
@bd('column-dragon-red','红漆木柱','Red Lacquer Column','中式红漆柱，石鼓础',themes=('建筑','古风'))
def _(k): k.add(lathe([(.26,0),(.26,.06),(.30,.16),(.27,.28),(.21,.32)],SG,24)); k.add(cyl(.18,2.4,'#b03a30',n=22).at(0,.30,0)); [k.add(lathe([(.183,y),(.19,y+.03),(.19,y+h-.03),(.183,y+h)],c,22),False) for y,h,c in((2.35,.20,'#3f8f7a'),(2.55,.05,GD),(2.30,.05,GD))]; k.add(box(.60,.14,.26,'#3f8f7a',.02).at(0,2.66,0)); k.add(box(.26,.14,.60,'#3f78b0',.02).at(0,2.66,0),False)
# —— 整栋
def house(k,w,d,h,rh,wall,roof,ov=.25,beam=BE,seed=1):
    k.add(box(w+.16,.22,d+.16,SG,.03)); k.add(box(w,h,d,wall,0).at(0,.2,0)); y=.2+h; k.add(ext([(-w/2,0),(w/2,0),(0,rh)],d,wall,0).at(0,y,0)); a=math.degrees(math.atan2(rh,w/2)); L=math.hypot(rh,w/2)+ov; R=tiles(k,d+2*ov,L,roof,seed=seed,step=.32,b=0); [k.add(R.rot('x',a).rot('y',q).at(0,y+rh+.05,0),f'r{q}') for q in(90,-90)]; k.add(tube([(0,y+rh+.10,-d/2-ov),(0,y+rh+.10,d/2+ov)],.08,tone(roof,-.2),8),False)
    [k.add(box(.15,h,.15,beam,.01).at(sx*(w/2),.2,sz*(d/2)),False) for sx in(-1,1) for sz in(-1,1)]; [k.add(box(w+.05,.14,.13,beam,.01).at(0,yy,s*(d/2)),False) for s in(-1,1) for yy in(.2,y-.1)]; [k.add(box(.13,.14,d,beam,.01).at(s*(w/2),yy,0),False) for s in(-1,1) for yy in(.2,y-.1)]
    return y
def wbox(k,x,y,z,a,w=.7,h=.8,c=WH,sh=None): 
    P=[box(w,h,.05,'#7fa8c0',.0).at(0,0,0)]+[box(w+.12,.07,.12,c,.008).at(0,yy,0) for yy in(-.06,h-.01)]+[box(.07,h,.12,c,.008).at(s*w/2,0,0) for s in(-1,1)]+[box(.035,h,.08,c,0).at(0,0,0),box(w,.035,.08,c,0).at(0,h*.55,0)]
    if sh: P+=[box(w*.5,h+.04,.05,sh,.008).at(s*(w*.82),-.02,.02) for s in(-1,1)]
    k.add(join(P).at(0,y,z).rot('y',a) if a in(90,-90,180) and x==0 else join(P).rot('y',a).at(x,y,z),False)
HS=dict(themes=('建筑','户外'),origin='base',maxh=8)
@bd('cottage-small','乡村小屋','Small Cottage','红瓦木架小屋',**HS)
def _(k):
    y=house(k,4.0,4.6,2.5,1.9,PL,'#b5533f'); [k.add(box(.12,2.3,.10,BE,.008).at(x,.3,2.30),False) for x in(-.75,.75)]; k.add(door(1.0,2.05,'#7a4f33').at(-.5,.22,2.33),False); k.add(box(1.24,.13,.12,BE,.01).at(0,2.28,2.32),False); [wbox(k,s*1.37,1.05,2.31,0,.62,.85,WH,GN) for s in(-1,1)]; k.add(cyl(.30,.08,WH,n=20,base=False).rot('x',90).at(0,3.35,2.32),False); k.add(cyl(.24,.10,'#7fa8c0',n=20,b=0,base=False).rot('x',90).at(0,3.35,2.32),False); [k.add(box(*b,WH,0,False).at(0,3.35,2.38),False) for b in((.48,.04,.02),(.04,.48,.02))]; [wbox(k,s*2.01,1.05,z,s*90,.8,.85,WH,GN) for s in(-1,1) for z in(-1.0,1.0)]; k.add(box(.55,2.2,.55,'#a5604a',.02).at(1.0,3.2,-1.2),'ch'); k.add(box(.68,.12,.68,SG,.02).at(1.0,5.35,-1.2),False); k.add(box(1.5,.12,.7,SG,.02).at(0,0,2.7)); [k.add(blob(.32,GR,i,(1.2,.9,1),.12,3,2).at(x,.22,2.62),False) for i,x in enumerate((-1.6,-1.15,1.2,1.65))]
@bd('barn-red','红色谷仓','Red Barn','红色木谷仓',themes=('建筑','农场'),origin='base',maxh=8)
def _(k):
    c='#b0423a';w,d,h=5.0,6.0,2.8; P=[(-w/2,0),(w/2,0),(w/2,h),(w*.34,h+1.35),(0,h+2.1),(-w*.34,h+1.35),(-w/2,h)]; k.add(ext(P,d,c,0).at(0,0,0)); [k.add(box(.03,2.75,.02,tone(c,-.15),0).at(-2.4+i*.3,0,s*(d/2+.005)),False) for i in range(17) for s in(-1,1)]
    for s in(-1,1):
        for (x0,y0),(x1,y1) in(((0,h+2.1),(w*.34,h+1.35)),((w*.34,h+1.35),(w/2+.25,h-.45))): L=math.hypot(x1-x0,y1-y0); k.add(box(L+.05,.09,d+.6,'#5c6675',.01,False).rot('z',math.degrees(math.atan2(y1-y0,x1-x0))).at((x0+x1)/2,(y0+y1)/2+.05,0).sc(1,1,1) if s>0 else box(L+.05,.09,d+.6,'#5c6675',.01,False).rot('z',-math.degrees(math.atan2(y1-y0,x1-x0))).at(-(x0+x1)/2,(y0+y1)/2+.05,0),False)
    for s in(-1,1): k.add(box(1.15,2.3,.07,tone(c,.08),.01).at(s*.58,.05,d/2+.03),False); [k.add(box(1.15,.13,.10,WH,.008).at(s*.58,yy,d/2+.04),False) for yy in(.05,2.22)]; [k.add(box(.12,2.3,.10,WH,.008).at(s*(.58+q*.515),.05,d/2+.04),False) for q in(-1,1)]; [k.add(box(2.35,.11,.09,WH,.006,False).rot('z',q*65).at(s*.58,1.20,d/2+.04),False) for q in(-1,1)]
    k.add(box(1.0,.95,.07,tone(c,-.25),0).at(0,3.2,d/2+.03),False); [k.add(box(1.14,.11,.1,WH,.008).at(0,yy,d/2+.04),False) for yy in(3.12,4.12)]; [k.add(box(.11,1.0,.1,WH,.008).at(s*.52,3.2,d/2+.04),False) for s in(-1,1)]; [k.add(tube([(s*w/2,0,d/2+.03),(s*w/2,h,d/2+.03),(s*w*.34,h+1.35,d/2+.03),(0,h+2.1,d/2+.03)],.07,WH,4,3) if 0 else box(.14,h,.10,WH,.01).at(s*(w/2-.05),0,d/2+.02),False) for s in(-1,1)]; [wbox(k,s*2.51,1.2,z,s*90,.7,.7) for s in(-1,1) for z in(-1.6,0,1.6)]
@bd('mushroom-house','蘑菇屋','Mushroom House','童话蘑菇小屋',themes=('建筑','童话'),origin='base',maxh=6)
def _(k): k.add(lathe([(1.05,0),(1.12,.3),(.95,1.3),(.80,2.0)],'#f3ead6',26)); k.add(lathe([(.75,1.85),(1.75,1.75),(1.95,1.95),(1.85,2.5),(1.35,3.2),(.65,3.65),(0,3.78)],'#cf4238',30,['#f0dcc0']+['#cf4238']*5)); [k.add(sph(1,WH,14,8,(r,.07,r)).rot('x',th).rot('y',a).at(R*math.sin(math.radians(a)),y,R*math.cos(math.radians(a))),False) for a,th,R,y,r in((0,58,1.62,2.85,.24),(62,60,1.68,2.75,.18),(125,55,1.60,2.88,.25),(190,60,1.68,2.75,.2),(250,58,1.64,2.82,.24),(310,62,1.70,2.72,.17),(30,28,.95,3.46,.18),(150,26,.92,3.48,.2),(265,28,.95,3.46,.16))]; k.add(ext([(-.36,0),(.36,0),(.36,1.0)]+[(.36*math.cos(t),1.0+.36*math.sin(t)) for t in np.linspace(.2,PI-.2,8)]+[(-.36,1.0)],.12,'#8a5a3a',.02).at(0,.05,1.05),False); k.add(sph(.04,GD,8,6).at(.24,.70,1.13),False); [k.add(join([cyl(.20,.10,WD,n=18,base=False),cyl(.155,.12,'e#ffe6a0',n=18,b=0,base=False),box(.32,.125,.025,WD,0,False),box(.025,.125,.32,WD,0,False)]).rot('x',84).at(0,1.15,1.0).rot('y',a),False) for a in(62,-62)]; k.add(join([cyl(.13,.55,SG,n=12),lathe([(.18,.52),(.18,.60),(0,.75)],'#5c6675',12)]).at(.85,3.2,-.35),False); [k.add(cyl(.22,.07,SG,n=8).at(x,0,z),False) for x,z in((0,1.45),(.15,1.95))]; [k.add(blob(.16,GR,i,(1.2,.9,1),.12,4,1).at(1.18*math.sin(a),.08,1.18*math.cos(a)),False) for i,a in enumerate((.6,.8,2.4,3.6,4.6,5.5))]
@bd('log-cabin','原木小屋','Log Cabin','原木搭的林间小屋，雪顶可选色',**HS)
def _(k):
    c='#a5703f';w,d=3.8,3.2;n=11; k.add(box(w-.1,2.5,d-.1,tone(c,-.25),0)); [k.add(cyl(.125,w+.5,(c,tone(c,-.08))[i%2],n=10,base=False).rot('z',90).at(0,.12+i*.235,s*d/2),False) for i in range(n) for s in(-1,1)]; [k.add(cyl(.125,d+.5,(tone(c,-.05),c)[i%2],n=10,base=False).rot('x',90).at(s*w/2,.12+i*.235+.05,0),False) for i in range(n) for s in(-1,1)]
    k.add(ext([(-d/2,0),(d/2,0),(0,1.3)],w-.1,c,0).rot('y',90).at(0,2.55,0)); R=tiles(k,w+.8,2.35,'#5f7a5a',seed=3,step=.32,b=0); a=math.degrees(math.atan2(1.3,d/2)); [k.add(R.rot('x',a).rot('y',q).at(0,3.95,0),f'r{q}') for q in(0,180)]; k.add(tube([(-w/2-.4,4.0,0),(w/2+.4,4.0,0)],.09,WD,8),False); k.add(box(1.02,2.0,.10,WD,.01).at(-.7,0,d/2+.10),False); k.add(door(.86,1.9,'#8a5a3a').at(-1.13,.02,d/2+.15),False); wbox(k,.95,1.0,d/2+.13,0,.8,.75,WL); k.add(box(.7,3.9,.5,SG,.04).at(-w/2-.32,0,-.4)); k.add(box(.8,.12,.6,tone(SG,.1),.02).at(-w/2-.32,3.88,-.4),False); k.add(box(w+.6,.14,1.2,WD,.01).at(0,0,d/2+.6)); [k.add(cyl(.07,2.35,c,n=9).at(x,.1,d/2+1.05)) for x in(-w/2,w/2)]; k.add(box(w+.8,.07,1.35,'#5f7a5a',.01,False).rot('x',14).at(0,2.55,d/2+.60),'p')
@bd('igloo','冰屋','Igloo','雪砖砌的冰屋',themes=('建筑','雪地'),origin='base',maxh=6)
def _(k):
    g=np.random.default_rng(1);R=1.6; k.add(sph(R*.97,'#c4d8e6',28,18).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],0),v[:,2]])); ms=7
    for r in range(ms):
        t0,t1=PI/2*r/ms,PI/2*(r+1)/ms; n=max(4,round(TAU*R*math.cos((t0+t1)/2)/.62))
        for i in range(n):
            a0,a1=TAU*(i+.5*(r%2)+.02)/n,TAU*(i+.5*(r%2)+.98)/n; f=lambda q,t,a:(q*math.cos(t)*math.sin(a),q*math.sin(t),q*math.cos(t)*math.cos(a)); t0b,t1b=t0+.012,min(t1-.012,PI/2-.02); m=(a0+a1)/2
            if r<3 and abs((m+PI)%TAU-PI)<.42: continue
            V8=[f(q,t,a) for q in(R*.95,R*1.03) for t,a in((t0b,a0),(t0b,a1),(t1b,a1),(t1b,a0))]; k.add(outward(M(V8,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],tone('#eef5fa',g.uniform(-.06,.0)))),False)
    A=lambda r:[(r*math.cos(t),r*1.05*math.sin(t)) for t in np.linspace(0,PI,11)]
    for z in(1.45,1.75,2.05):
        a,b=A(.52),A(.72); [k.add(ext([a[i],b[i],b[i+1],a[i+1]],.285,tone('#eef5fa',g.uniform(-.07,0)),.012).at(0,.0,z),'t') for i in range(10)]
    k.add(ext(A(.53),.02,'#2f4a66',0).at(0,0,1.62),False)
@bd('watchtower-wood','木瞭望塔','Wooden Watchtower','营地木瞭望塔',themes=('建筑','奇幻'),origin='base',maxh=14)
def _(k): [k.add(tube([(sx*1.05,0,sz*1.05),(sx*.80,3.4,sz*.80),(sx*.78,5.4,sz*.78)],.09,WD,8,6),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; [k.add(tube([(-r1,y1,r1),(r2,y2,r2)],.05,WL,6).rot('y',a*90),False) for a in range(4) for r1,y1,r2,y2 in((1.03,.3,.90,1.9),(.90,1.9,.82,3.2))]; [k.add(box(2*r,.09,.07,WL,.006).at(0,y,r).rot('y',a*90),False) for a in range(4) for y,r in((1.85,.92),)]; [k.add(box(.295,.08,2.4,(WL,tone(WL,-.08))[i%2],.006).at(-1.05+i*.30,3.4,0),'f') for i in range(8)]; [k.add(box(.17,.85,.05,(WL,tone(WL,-.08))[i%2],.006).at(-1.08+i*.18,3.45,1.13).rot('y',a*90),f'w{a}') for a in range(4) for i in range(13) if not(a==2 and 4<i<8)]; k.add(lathe([(1.75,5.2),(1.75,5.28),(0,6.5)],'#c9a85a',4).rot('y',45)); [k.add(box(.05,3.4,.06,WD,.005).at(s*.22,0,-1.32),False) for s in(-1,1)]; [k.add(cyl(.02,.44,WL,n=7,base=False).rot('z',90).at(0,.3+i*.32,-1.32),False) for i in range(10)]; k.add(cyl(.02,.9,WD,n=6).at(0,6.4,0),False); k.add(ext([(0,0),(.55,.14),(0,.30)],.015,RD,.001).at(.02,6.95,0),False)
@bd('windmill-dutch','风车磨坊','Windmill Mill','田园风车磨坊',themes=('建筑','农场'),origin='base',maxh=8)
def _(k):
    k.add(lathe([(1.75,0),(1.75,.5),(1.60,.6)],SG,8)); k.add(lathe([(1.58,.6),(1.05,4.6)],PL,8)); [k.add(tube([(1.60*math.sin(a),.6,1.60*math.cos(a)),(1.07*math.sin(a),4.6,1.07*math.cos(a))],.06,BE,4),False) for a in np.arange(8)*TAU/8]; k.add(lathe([(1.30,4.55),(1.30,4.68),(.75,5.5),(0,5.95)],'#8f5a3f',16)); k.add(cyl(.12,.7,BE,n=10,base=False).rot('x',90).at(0,4.95,1.25),False)
    for a in range(4):
        B=lambda m:m.rot('z',a*90+20).at(0,4.95,1.55); k.add(B(box(.10,3.0,.07,BE,.006)),f's{a}'); [k.add(B(box(.62,.045,.04,WL,0).at(.26,.55+i*.40,0)),False) for i in range(7)]; k.add(B(box(.045,2.5,.04,WL,0).at(.56,.52,0)),False); k.add(B(box(.50,2.38,.012,'#f7efdd',0).at(.30,.58,-.02)),f's{a}')
    k.add(sph(.16,GD,12,8).at(0,4.95,1.60),False); R=1.46; k.add(door(.9,1.9,'#7a4f33').at(-.45,0,0).rot('x',-7).at(0,.45,1.47),False); [k.add(join([box(.5,.65,.10,WH,.01),box(.38,.53,.12,'#7fa8c0',0).at(0,.06,0),box(.38,.03,.13,WH,0).at(0,.30,0),box(.03,.53,.13,WH,0).at(0,.06,0)]).rot('x',-7).at(0,y,z).rot('y',a),False) for y,z,a in((3.0,1.16,0),(1.9,1.30,90),(1.9,1.30,-90))]; [k.add(box(1.3,.16*(3-i),.3,SG,.02).at(0,0,1.75+i*.3),False) for i in range(3)]
@bd('gazebo','凉亭','Gazebo','白色六角花园凉亭',themes=('建筑','花园'),origin='base',maxh=12)
def _(k):
    s=lambda i,r:(r*math.sin(TAU*i/6),r*math.cos(TAU*i/6)); k.add(cyl(1.75,.20,SG,n=6)); k.add(cyl(1.60,.05,WL,n=6).at(0,.19,0),False); [k.add(join([cyl(.075,2.3,WH,n=12),cyl(.11,.10,WH,n=12),cyl(.11,.10,WH,n=12).at(0,2.2,0)]).at(s(i,1.45)[0],.22,s(i,1.45)[1])) for i in range(6)]; k.add(lathe([(1.95,2.45),(1.95,2.55),(1.0,3.15),(.35,3.75),(0,3.85)],'#4f8f86',6)); k.add(sph(.09,GD,10,7).at(0,3.92,0),False)
    for i in range(6):
        a,b=np.array(s(i,1.45)),np.array(s(i+1,1.45)); k.add(tube([(a[0],2.42,a[1]),(b[0],2.42,b[1])],.07,WH,4),False)
        if i in(0,5): continue
        [k.add(tube([(a[0],y,a[1]),(b[0],y,b[1])],.03,WH,6),f'r{i}') for y in(.40,1.05)]; [k.add(cyl(.02,.65,WH,n=6,b=0).at(*(lambda p:(p[0],.40,p[1]))(a+(b-a)*t)),False) for t in np.linspace(.12,.88,7)]
@bd('torii-gate','鸟居','Torii Gate','红色鸟居',themes=('建筑','古风'),origin='base')
def _(k): c='#c8433a'; [k.add(join([cyl(.16,3.3,c,n=16,r2=.14),cyl(.20,.35,DK,n=16)]).at(s*1.4,0,0)) for s in(-1,1)]; k.add(box(3.5,.22,.20,c,.02).at(0,2.55,0)); k.add(box(3.9,.22,.26,c,.01).warp(lambda v:v+np.c_[0*v[:,0],.035*v[:,0]**2,0*v[:,0]]).at(0,3.22,0) if 0 else tube([(-2.0,3.48,0),(-1,3.36,0),(0,3.32,0),(1,3.36,0),(2.0,3.48,0)],.13,c,4,16),'t'); k.add(tube([(-2.15,3.66,0),(-1,3.52,0),(0,3.48,0),(1,3.52,0),(2.15,3.66,0)],[.12]*5,DK,4,16,flat=1.6),'t'); k.add(box(.30,.55,.14,c,.01).at(0,2.76,0),False); k.add(box(.22,.45,.16,DK,.006).at(0,2.81,0),False)
@bd('pagoda-pavilion','中式亭子','Chinese Pavilion','翘角四方亭',themes=('建筑','古风'),origin='base',maxh=10)
def _(k):
    k.add(box(3.4,.30,3.4,SG,.03)); [k.add(join([cyl(.12,2.5,'#b03a30',n=14),lathe([(.17,0),(.18,.08),(.14,.14)],tone(SG,.1),14)]).at(sx*1.3,.30,sz*1.3)) for sx in(-1,1) for sz in(-1,1)]; [k.add(box(2.6,.18,.12,('#3f8f7a','#3f78b0')[a%2],.01).at(0,2.62,1.3).rot('y',a*90),False) for a in range(4)]; [k.add(box(2.6,.05,.10,GD,.004).at(0,2.55,1.3).rot('y',a*90),False) for a in range(4)]; n=9;m=16;v=[];f=[];cc=[]
    def P(u,t,dy=0):
        """u 沿边 -1..1；t 从檐口 0 到顶 1"""
        w=2.15*(1-t)**1.0; lift=.55*abs(u)**3.5*(1-t)**2; ex=1+.10*abs(u)**4*(1-t); return (u*w*ex,2.78+1.75*t**1.45+lift+dy,w*ex)
    R=[]
    for a in range(4):
        vs=[P(-1+2*i/m,j/n) for j in range(n+1) for i in range(m+1)]; nn=len(vs); vs+=[P(-1+2*i/m,j/n,-.07) for j in range(n+1) for i in range(m+1)]; fs=[];cs=[]
        for j in range(n):
            for i in range(m): q=j*(m+1)+i; fs.append((q,q+1,q+m+2,q+m+1));cs.append('#4a6a72' if i%2 else '#5a7d85'); fs.append((nn+q,nn+q+m+1,nn+q+m+2,nn+q+1));cs.append('#8a4a36')
        for i in range(m): fs.append((i,nn+i,nn+i+1,i+1));cs.append('#c9a24a')
        k.add(M(vs,fs,cs).rot('y',a*90),'roof')
        k.add(tube([tuple(np.array(P(1,j/n,.04))) for j in range(n+1)],.05,'#3a525a',6,18).rot('y',a*90),False)
    k.add(lathe([(.16,0),(.20,.10),(.10,.20),(.15,.34),(0,.55)],GD,14).at(0,4.50,0),False); [k.add(box(2.4,.10,.34,'#8a4a36',.01).at(0,.68,1.12).rot('y',a),False) for a in(90,180,270)]; [k.add(box(.10,.40,.28,'#8a4a36',.01).at(x,.30,1.12).rot('y',a),False) for a in(90,180,270) for x in(-1,1)]; k.add(box(1.4,.15,.40,SG,.02).at(0,0,1.88))
# —— 地牢机关
@pr('spike-trap','地刺陷阱','Spike Trap','从石板里弹出的地刺')
def _(k): k.add(box(1.0,.08,1.0,'#7f7a70',.01)); [k.add(join([cyl(.055,.012,DK,n=12,b=0).at(0,.078,0),lathe([(.032,.08),(0,.46)],SD,8)]).at(-.36+i*.24,0,-.36+j*.24),'s') for i in range(4) for j in range(4)]
@pr('swinging-axe','摆斧陷阱','Swinging Axe','天花板摆动的大斧，原点在转轴',origin='pivot')
def _(k): k.add(cyl(.05,.40,IR,n=12,base=False).rot('z',90) if 0 else cyl(.05,.30,IR,n=12,base=False).rot('x',90)); k.add(box(.05,1.7,.05,IR,.006).at(0,-1.72,0)); P=[(0,.10),(.12,.13),(.42,.26),(.48,.02),(.42,-.24),(.12,-.10),(0,-.10)][::-1]; k.add(ext([(x,y) for x,y in P]+[(-x,y) for x,y in P[::-1]][1:-1] if 0 else [(-.48,.02),(-.42,-.24),(-.12,-.10),(.12,-.10),(.42,-.24),(.48,.02),(.42,.26),(.12,.13),(-.12,.13),(-.42,.26)],.035,SD,.008).at(0,-1.65,0),'b')
@pr('saw-blade-trap','锯片陷阱','Saw Blade Trap','地槽里的圆锯片')
def _(k): k.add(box(1.5,.09,.46,'#7f7a70',.01)); k.add(box(1.3,.012,.10,DK,0).at(0,.085,0),False); n=16; k.add(ext([(r*math.cos(TAU*(i+o)/n),r*math.sin(TAU*(i+o)/n)) for i in range(n) for r,o in((.36,0),(.29,.12))],.022,SD,.003).at(0,.17,0)); k.add(cyl(.10,.035,RD,n=18,base=False).rot('x',90).at(0,.17,0),False); k.add(cyl(.03,.05,GD,n=10,base=False).rot('x',90).at(0,.17,0),False)
@pr('lever-switch','拉杆开关','Lever Switch','石座上的拉杆开关')
def _(k): k.add(box(.32,.10,.24,SG,.02)); k.add(box(.24,.05,.14,IR,.01).at(0,.10,0),False); k.add(box(.17,.012,.03,DK,0).at(0,.148,0),False); k.add(tube([(0,.10,0),(.14,.46,0)],.014,SD,8)); k.add(sph(.036,RD,14,9).at(.147,.48,0))
@pr('pressure-plate','压力板','Pressure Plate','踩下触发的石头压力板')
def _(k): k.add(box(1.0,.05,1.0,'#7f7a70',.008)); k.add(box(.76,.06,.76,tone(SG,.06),.014).at(0,.045,0)); k.add(torus(.22,.012,tone(SG,-.25),28,5,.6).at(0,.105,0),False); k.add(ext([(.10*math.cos(a),.10*math.sin(a)) for a in np.arange(4)*PI/2],.008,tone(SG,-.25),0).rot('x',-90).at(0,.108,0),False)
@pr('brazier','火盆','Brazier','三脚铁火盆',themes=('地牢','奇幻'))
def _(k): k.add(lathe([(.08,.62),(.24,.70),(.32,.86),(.34,.88),(.30,.88),(.22,.76),(0,.74)],IR,20)); [k.add(tube([(.20*math.sin(a),.70,.20*math.cos(a)),(.14*math.sin(a),.40,.14*math.cos(a)),(.30*math.sin(a),0,.30*math.cos(a))],.020,IR,8,12)) for a in(0,TAU/3,2*TAU/3)]; k.add(torus(.145,.012,IR,20,6).at(0,.40,0),False); k.add(blob(.22,'#4a3a34',2,(1,.35,1),.15,4,1).at(0,.83,0),False); [k.add(flame(r,h).rot('y',a).at(x,.84,z),False) for x,z,r,h,a in((0,0,.13,.46,0),(.09,.04,.08,.30,70),(-.08,.05,.08,.32,200))]
@pr('coffin','棺材','Coffin','六边形木棺，盖子错开',themes=('地牢','恐怖'))
def _(k):
    P=[(-.20,-1.0),(.20,-1.0),(.36,.45),(.22,1.0),(-.22,1.0),(-.36,.45)][::1]; Z=lambda s:[(x*s,z*(1-(1-s)*.35)) for x,z in P]; E=lambda p,h,c,b=.01:ext(p,h,c,b).rot('x',-90); o,i=Z(1),Z(.88); v=[(x,y,-z) for p in(o,i) for y in(0,.40) for x,z in p]; n=6;f=[];
    for a in range(n): b=(a+1)%n; f+=[(a,b,n+b,n+a),(2*n+b,2*n+a,3*n+a,3*n+b),(n+a,n+b,3*n+b,3*n+a),(b,a,2*n+a,2*n+b)]
    k.add(M(v,f,WD),'b'); k.add(E(i,.03,RD,0).at(0,.03,0),False); k.add(join([E(Z(1.05),.06,tone(WD,.08)),box(.05,.02,.70,GD,.003).at(0,.03,-.30),box(.30,.02,.05,GD,.003).at(0,.03,-.45)]).rot('y',14).at(.20,.44,.04),'lid')
@pr('skull-pile','骷髅堆','Skull Pile','几颗卡通骷髅头和骨头',themes=('地牢','恐怖'))
def _(k): c='#ece4d0'; S=join([sph(.10,c,16,11,(1,.95,1.08)).at(0,.13,0),box(.11,.06,.09,c,.018).at(0,.015,.045)]+[sph(.030,DK,10,7,(1,1.1,.5)).at(s*.042,.125,.090) for s in(-1,1)]+[ext([(0,.018),(-.011,0),(.011,0)],.01,DK,0).at(0,.080,.103)]+[box(.003,.03,.004,DK,0).at(x,.018,.091) for x in(-.03,-.01,.01,.03)]); [k.add(S.rot('y',a).rot('z',b).at(x,y,z)) for x,y,z,a,b in((-.13,0,.02,14,0),(.13,0,-.01,-22,0),(0,.0,-.15,170,0),(.0,.18,-.03,6,6))]; bn=join([cyl(.014,.24,c,n=10,base=False)]+[sph(.022,c,8,6).at(sx*.014,sy*.12,0) for sx in(-1,1) for sy in(-1,1)]).rot('z',90); [k.add(bn.rot('y',a).at(x,.022+y,z),False) for x,y,z,a in((.02,0,.20,18),(.10,.03,.21,-35),(-.24,0,.17,60))]
@pr('cage-iron','铁笼','Iron Cage','吊挂的圆形铁笼')
def _(k): n=14;R=.42; k.add(cyl(R+.03,.05,IR,n=24)); [k.add(tube([(R,.04,0),(R,1.2,0),(R*.6,1.5,0),(0,1.62,0)],.013,IR,7,16).rot('y',i*360/n),'c') for i in range(n)]; [k.add(torus(R+.004,.018,IR,28,6).at(0,y,0),False) for y in(.62,1.2)]; k.add(torus(.06,.014,IR,16,6).rot('x',90).at(0,1.69,0),False); [k.add(torus(.04,.010,IR,12,5).rot('x',90).rot('y',90*(i%2)).sc(1,1.3,1).at(0,1.80+i*.075,0),False) for i in range(5)]
@pr('magic-portal','传送门','Magic Portal','石环传送门，中间发光漩涡',themes=('奇幻','机关'))
def _(k):
    R=1.1;n=16;g=np.random.default_rng(1); k.add(box(1.9,.22,.9,SG,.03)); C=1.28
    for i in range(n): a0,a1=TAU*(i+.03)/n,TAU*(i+.97)/n; f=lambda r,a:(r*math.sin(a),r*math.cos(a)); k.add(ext([f(R,a0),f(R,a1),f(R+.26,a1),f(R+.26,a0)][::-1],.34,tone('#6a7082',g.uniform(-.1,.1)),.02).at(0,C,0),f'r{i//2}'); k.add(ext([f(R+.10,(a0+a1)/2-.05),f(R+.10,(a0+a1)/2+.05),f(R+.17,(a0+a1)/2)][::-1],.36,'e#9affff',0).at(0,C,0),False)
    k.add(cyl(R,.02,'e#6a58e8',n=32,b=0,base=False).rot('x',90).at(0,C,0),False); [k.add(tube([(r*math.cos(t+b),C+r*math.sin(t+b),.02) for r,t in zip(np.linspace(1.0,.08,16),np.linspace(0,4.2,16))],np.linspace(.055,.012,6).tolist(),('e#b49cff','e#7fe0ff')[i%2],5,40,flat=.4) if 0 else tube([(r*math.cos(t+b),C+r*math.sin(t+b),.02) for r,t in zip(np.linspace(1.0,.08,16),np.linspace(0,4.2,16))],.035,('e#b49cff','e#7fe0ff')[i%2],5,40),False) for i,b in enumerate(np.arange(4)*PI/2)]; k.add(sph(.14,'e#ffffff',14,9,(1,1,.4)).at(0,C,0),False)
@pr('altar-stone','石祭坛','Stone Altar','刻着发光符文的石祭坛',themes=('奇幻','地牢'))
def _(k): k.add(box(1.7,.14,1.0,tone(SG,-.12),.02)); k.add(box(1.2,.62,.60,SG,.02).at(0,.13,0)); k.add(box(1.6,.15,.85,tone(SG,.08),.025).at(0,.74,0)); [k.add(torus(r,.010,'e#7fe8ff',28,5).rot('x',90).at(0,.44,.302),False) for r in(.10,.17)]; [k.add(box(.012,.09,.01,'e#7fe8ff',0,False).at(0,.135,0).rot('z',a).at(0,.44,.304),False) for a in range(0,360,60)]; [k.add(join([lathe([(.035,0),(.030,h),(0,h+.004)],'#f2ead6',12),flame(.018,.06).at(0,h+.005,0)]).at(x,.89,z),False) for x,z,h in((-.62,.2,.16),(-.54,.28,.10),(.62,.2,.18),(.55,.29,.09))]
@pr('statue-knight','骑士石像','Knight Statue','拄剑的骑士石像',themes=('地牢','奇幻'))
def _(k): s='#9a9c98'; k.add(box(.80,.28,.70,tone(s,-.12),.03)); k.add(box(.66,.10,.58,s,.02).at(0,.27,0),False); [k.add(tube([(x,.37,0),(x*1.05,.80,.01),(x*.8,1.15,0)],[.09,.085,.10],s,10,8),'l') for x in(-.13,.13)]; [k.add(box(.15,.09,.24,s,.03).at(x,.36,.04),False) for x in(-.14,.14)]; k.add(lathe([(.21,1.08),(.17,1.22),(.25,1.55),(.20,1.70),(.08,1.76)],s,16).sc(1,1,.75)); [k.add(sph(.115,s,14,9).at(x,1.60,0),False) for x in(-.27,.27)]; [k.add(tube([(q*.29,1.55,0),(q*.30,1.30,.12),(q*.05,1.16,.24)],[.07,.065,.05],s,10,12),f'a{q}') for q in(-1,1)]; k.add(lathe([(.10,1.72),(.135,1.80),(.14,1.95),(.10,2.06),(0,2.10)],s,16)); k.add(box(.19,.025,.05,DK,.004).at(0,1.90,.115),False); k.add(tube([(0,2.08,.03),(0,2.18,-.06),(0,2.10,-.18)],[.03,.045,.02],tone(s,-.12),8,10),False); k.add(join([ext([(0,0),(.04,.08),(.04,.72),(-.04,.72),(-.04,.08)],.022,tone(s,.12),.006),box(.26,.05,.05,s,.01).at(0,.71,0),cyl(.022,.14,s,n=8).at(0,.75,0)]).at(0,.37,.29),'sw'); k.add(ext([(-.24,0),(.24,0),(.20,1.15),(-.20,1.15)],.03,tone(s,-.08),.01).rot('x',5).at(0,.42,-.20),False)
@pr('treasure-pedestal','宝物台','Treasure Pedestal','托着发光宝石的石台',themes=('奇幻','地牢'))
def _(k): k.add(cyl(.34,.10,tone(SG,-.1),n=8)); k.add(lathe([(.24,.10),(.18,.20),(.16,.80),(.26,.92)],SG,8)); k.add(cyl(.31,.08,tone(SG,.08),n=8).at(0,.92,0)); k.add(cyl(.20,.03,RD,n=20,b=.01).at(0,.995,0),False); k.add(lathe([(0,0),(.10,.13),(.065,.19),(0,.19)],'e#6fe0ff',8).at(0,1.12,0),'g'); [k.add(torus(.17,.006,'e#c8f4ff',26,5).rot('x',a).at(0,1.23,0),False) for a in(20,-20)]
@pr('gravel-minecart','矿车','Minecart','装满矿石的矿车和一段轨道',themes=('地牢','工业'))
def _(k):
    [k.add(box(.05,.05,1.6,IR,.006).at(s*.30,.05,0),'rail') for s in(-1,1)]; [k.add(box(.95,.05,.14,WD,.008).at(0,0,-.65+i*.325),'rail') for i in range(5)]; v=[(-.30,.32,-.42),(.30,.32,-.42),(.30,.32,.42),(-.30,.32,.42),(-.42,.86,-.56),(.42,.86,-.56),(.42,.86,.56),(-.42,.86,.56)]; k.add(outward(M(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],WL)),'c'); [k.add(box(.90,.06,.05,IR,.006).at(0,.83,s*.56),False) for s in(-1,1)]; [k.add(box(.05,.06,1.16,IR,.006).at(s*.42,.83,0),False) for s in(-1,1)]; [k.add(tube([(sx*.31,.30,sz*.43),(sx*.43,.88,sz*.57)],.030,IR,4),False) for sx in(-1,1) for sz in(-1,1)]; [k.add(join([cyl(.12,.05,SD,n=18,base=False),cyl(.135,.015,SD,n=18,base=False).at(0,-.02,0),cyl(.04,.07,IR,n=10,base=False)]).rot('z',-90*s).at(s*.30,.225,z),False) for s in(-1,1) for z in(-.26,.26)]; k.add(box(.5,.07,.7,IR,.01).at(0,.25,0),False)
    g=np.random.default_rng(3); [k.add(rock(g.uniform(.10,.16),(SG,'#8a857a',GD,'#5fb8d0')[i%4 if i%4<2 or i%3==0 else 0],i).at(x,.88+g.uniform(0,.08),z),False) for i,(x,z) in enumerate((a,b) for a in(-.25,0,.25) for b in(-.36,-.12,.12,.36))]
@pr('cobweb','蜘蛛网','Cobweb','墙角蜘蛛网，原点在墙角',origin='corner',themes=('地牢','恐怖'),q=.0008)
def _(k):
    c='#f2f2f0'; A=np.linspace(0,PI/2,6); L=[.95,.80,.88,.78,.90,.95]; [k.add(tube([(0,0,0),(L[i]*math.cos(a),-L[i]*math.sin(a),0)],.0035,c,4,cap=False),'w') for i,a in enumerate(A)]
    for r in(.18,.34,.50,.66):
        for i in range(5): a,b=A[i],A[i+1]; m=(a+b)/2; k.add(tube([(r*math.cos(a),-r*math.sin(a),0),(r*.88*math.cos(m),-r*.88*math.sin(m),0),(r*math.cos(b),-r*math.sin(b),0)],.0028,c,4,6,cap=False),False)
    k.add(join([sph(.035,DK,10,7),sph(.020,DK,8,6).at(0,-.045,0)]+[tube([(0,-.03,0),(s*.05,-.03+q*.03+.02,.02),(s*.085,-.05+q*.045,0)],.0035,DK,4,6) for s in(-1,1) for q in(-1,0,1,2)]).at(.36,-.36,.015),False)
