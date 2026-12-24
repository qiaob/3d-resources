"""建造套件：茅草、木、石、铁四个等级，每级 13 件，尺寸完全一致，可以原地升级。
网格 2 米，层高 2.5 米，墙厚约 0.2 米。原点约定：地基和地板的上表面在 y=0；墙、半墙、栏杆、柱子在底边中点；
屋顶在 2 米格的中心，低的一边在 +Z、高的一边在 -Z，升高 1.4 米；门在合页侧底部"""
from kit import *
W,H,RISE=2.0,2.5,1.4; SL=math.hypot(W,RISE); AN=math.degrees(math.atan2(RISE,W))
T=dict(thatch=('茅草','Thatch',('#dcbc6c','#cfae5c','#e8cc84'),'#7a5636'),wood=('木','Wood',('#c08a54','#b27e4a','#cc9860'),'#7a5030'),stone=('石','Stone',('#a8a49c','#9a968e','#b6b2aa'),'#7e7a74'),metal=('铁','Metal',('#8e9aa8','#828e9c','#9aa6b4'),'#4e5866'))
def clip(p,a,b,c):
    """保留 a*x+b*y<=c 的一侧"""
    o=[]
    for i in range(len(p)):
        q,r=p[i],p[(i+1)%len(p)]; f,g=a*q[0]+b*q[1]-c,a*r[0]+b*r[1]-c
        if f<=1e-9: o.append(q)
        if f*g<-1e-12: t=f/(f-g); o.append((q[0]+(r[0]-q[0])*t,q[1]+(r[1]-q[1])*t))
    return o
def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
def cells(t,x0,y0,x1,y1,roof=False):
    """把矩形铺成该材质的块：[(多边形, 颜色, 厚, 前后偏移)]"""
    C=T[t][2]; o=[]; g=np.random.default_rng(int((x0+3)*50+(y0+3)*7+x1*11)); R=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
    if t=='wood' and not roof:
        n=max(1,round((x1-x0)/.2)); w=(x1-x0)/n; o=[(R(x0+i*w+.003,y0,x0+(i+1)*w-.003,y1),C[int(round((x0+i*w+4)/.2))%3],.10,.006*((i%2)*2-1)) for i in range(n)]
    elif t=='stone' and not roof:
        h=H/8; k0=int(round(y0/h)); ys=[y0]+[y for y in (h*q for q in range(1,9)) if y0+.05<y<y1-.05]+[y1]
        for ya,yb in zip(ys,ys[1:]):
            r=int((ya+yb)/2/h); off=.25 if r%2 else 0; xs=[x0]+[x for x in(-1+off+.5*q for q in range(5)) if x0+.06<x<x1-.06]+[x1]
            for i,(a,b) in enumerate(zip(xs,xs[1:])): o.append((R(a+.006,ya+.006,b-.006,yb-.006),C[(r*2+int((a+2)*4))%3],.20,0))
    elif t=='metal' and not roof:
        ys=[y0]+[y for y in(.83,1.66) if y0+.15<y<y1-.15]+[y1]; xs=[x0]+[x for x in(0,) if x0+.15<x<x1-.15]+[x1]
        for j,(a,b) in enumerate(zip(ys,ys[1:])):
            for i,(c,d) in enumerate(zip(xs,xs[1:])): o.append((R(c+.008,a+.008,d-.008,b-.008),C[(i+j)%3],.10,0))
    elif t=='thatch' or roof:
        h=dict(thatch=.42,wood=.35,stone=.31,metal=99)[t]
        if t=='metal':
            n=max(1,round((x1-x0)/.25)); w=(x1-x0)/n
            for i in range(n): o+=[(R(x0+i*w,y0,x0+(i+1)*w,y1),C[i%2],.05,0),(R(x0+i*w+w*.34,y0,x0+(i+1)*w-w*.34,y1),C[2],.05,.025)]
            return o
        m=max(1,round((y1-y0)/h)); hh=(y1-y0)/m
        for r in range(m):
            a,b=y0+r*hh,y0+(r+1)*hh
            if t=='thatch':
                n=max(2,round((x1-x0)/.10)); w=(x1-x0)/n; lo=max(y0-(.05 if roof else 0),a-.05); z=[(x0+(i+.5*(i%2 if 0 else 1))*w if 0 else x0+i*w/1.,(lo if i%2 else lo+.055)) for i in range(n+1)]; o.append((z+[(x1,b),(x0,b)],C[r%3],.13 if not roof else .10,0 if not roof else .03+.03*((m-r)%2)))
            else:
                w=.25 if t=='wood' else .333; off=w/2 if r%2 else 0; xs=[x0]+[x for x in(x0-off+w*q for q in range(1,14)) if x0+.04<x<x1-.04]+[x1]
                for i,(c,d) in enumerate(zip(xs,xs[1:])): o.append((R(c+.004,max(y0,a-.05+.012*(i%2)),d-.004,b),C[(i+r*2)%3],.045,.018*(r%2)+.012))
    return o
def fill(k,t,rects,cut=None,z=0,hull='w'):
    for q in rects:
        for p,c,d,dz in cells(t,*q):
            if cut: p=clip(p,*cut)
            if len(p)>2 and area(p)>4e-4: k.add(ext(p,d,c,.010 if t!='stone' else .016).at(0,0,z+dz),False)
        P=[(q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])]; P=clip(P,*cut) if cut else P
        if len(P)>2: k.h.setdefault(f'{hull}{len(k.h)}',[]).append(np.array([(x,y,z+s*.10) for x,y in P for s in(-1,1)]))
def bar(k,t,a,b,w=.10,d=None,h=False):
    """框架：茅草用圆木，木用方木，铁用角钢"""
    c=T[t][3]; a,b=V(*a),V(*b)
    if t=='thatch': k.add(tube([a,b],w*.52,c,8,2),h); return
    L=np.linalg.norm(b-a); m=box(w,L,d or w,c if t!='stone' else '#8a867e',.012,False); u=(b-a)/L; q=np.cross((0,1,0),u); cc=u[1]
    if np.linalg.norm(q)>1e-6: K=np.array([[0,-q[2],q[1]],[q[2],0,-q[0]],[-q[1],q[0],0]]); m=m._(m.v@(np.eye(3)+K+K@K/(1+cc)).T)
    k.add(m.at(*((a+b)/2)),h)
def tie(k,x,y,z=0): k.add(torus(.092,.013,'#e0d0a0',12,5).rot('x',90).at(x,y,z),False)
def bolts(k,P,z):
    for x,y in P:
        for s in(-1,1): k.add(cyl(.016,.012,'#c8d0d8',n=6,b=0).rot('x',90*s).at(x,y,s*z),False)
def frame(k,t,x0,y0,x1,y1,inner=()):
    """墙四周的框，inner 是洞口 (x0,y0,x1,y1)"""
    if t=='stone':
        for a,b,c,d in inner: k.add(box(c-a+.24,.13,.26,'#8a867e',.016).at((a+c)/2,d-.0,0),False); (k.add(box(c-a+.20,.09,.28,'#8a867e',.016).at((a+c)/2,b-.09,0),False) if b>.1 else 0)
        return
    w=dict(thatch=.165,wood=.13,metal=.11)[t]; e=w/2; dd=.16; gap=[q for q in inner if q[1]<=.1]; bar(k,t,(x0,y1-e,0),(x1,y1-e,0),w,dd)
    if gap: a,_,c,_=gap[0]; bar(k,t,(x0,y0+e,0),(a,y0+e,0),w,dd); bar(k,t,(c,y0+e,0),(x1,y0+e,0),w,dd)
    else: bar(k,t,(x0,y0+e,0),(x1,y0+e,0),w,dd)
    for x in(x0+e,x1-e): bar(k,t,(x,y0,0),(x,y1,0),w*1.0,dd)
    for a,b,c,d in inner:
        for x in(a-e*.6,c+e*.6): bar(k,t,(x,b if b>.1 else y0,0),(x,d,0),w*.8,dd)
        for y in((b-e*.6,) if b>.1 else ())+(d+e*.6,): bar(k,t,(a-w*.5,y,0),(c+w*.5,y,0),w*.8,dd)
    if t=='thatch': [tie(k,x,y,0) for x in(x0+e,x1-e) for y in(y0+.14,y1-.14)]
    if t=='metal': bolts(k,[(x,y) for x in(x0+e,x1-e) for y in np.linspace(y0+.14,y1-.14,5)],.082)
def bk(id,zh,en,desc,**kw): return item(id,zh,en,'buildings',desc,**(dict(themes=('建造','求生'),origin='kit',maxh=4)|kw))
WIN=(-.5,.95,.5,1.85); DOR=(-.5,0,.5,2.1)
def p_wall(k,t): fill(k,t,[(-1,0,1,H)]); frame(k,t,-1,0,1,H); (bar(k,t,(-.9,.12,.085),(.9,2.38,.085),.09,.05) if t=='wood' else [bar(k,t,(-1,y,s*.09),(1,y,s*.09),.06) for y in(.85,1.65) for s in(-1,1)] if t=='thatch' else None)
def p_window(k,t):
    a,b,c,d=WIN; fill(k,t,[(-1,0,a,H),(c,0,1,H),(a,0,c,b),(a,d,c,H)]); frame(k,t,-1,0,1,H,[WIN])
    if t=='thatch': [bar(k,t,(x,b,0),(x,d,0),.05) for x in(-.2,.2)]
    elif t=='wood': bar(k,t,(0,b,0),(0,d,0),.05); bar(k,t,(a,1.4,0),(c,1.4,0),.05); k.add(box(.96,.86,.015,'g#bfe4ee',0).at(0,b+.02,0),False)
    elif t=='stone': [k.add(cyl(.018,d-b,'#4e5866',n=8,b=0).at(x,b,0),False) for x in(-.3,-.1,.1,.3)]; k.add(box(1.0,.03,.03,'#4e5866',.004).at(0,1.385,0),False)
    else: k.add(box(.98,.88,.03,'g#9adcf0',0).at(0,b+.01,0),False); [bar(k,t,(x,b,0),(x,d,0),.035,.05) for x in(-.25,.25)]
def p_doorway(k,t): a,b,c,d=DOR; fill(k,t,[(-1,0,a,H),(c,0,1,H),(a,d,c,H)]); frame(k,t,-1,0,1,H,[DOR]) if t!='stone' else frame(k,t,-1,0,1,H,[(a,0,c,d)])
def p_half(k,t): fill(k,t,[(-1,0,1,1.1)]); frame(k,t,-1,0,1,1.1); (k.add(box(2.0,.08,.26,'#8a867e',.016).at(0,1.09,0),False) if t=='stone' else 0)
def p_gable(k,t):
    # 直角三角形：x=-1 处高 0，x=1 处高 RISE；转 180 度就是另一半
    cut=(-RISE,W,RISE); fill(k,t,[(-1,0,1,RISE)],cut); w=.10
    if t!='stone': bar(k,t,(-1,.05,0),(1,.05,0),w,.16); bar(k,t,(-.98,.02,0),(1,RISE-.05,0),w,.16); bar(k,t,(.95,0,0),(.95,RISE-.04,0),w,.16)
def topping(k,t,y0,th,c=None):
    """2x2 米的平面，上表面 y=0"""
    C=T[t][2]
    if t=='thatch': [k.add(tube([(-1,-.05,z),(1,-.05,z)],.052,(T[t][3],tone(T[t][3],.10))[i%2],8,2),False) for i,z in enumerate(np.linspace(-.95,.95,19))]; [k.add(tube([(x,-.12,-1),(x,-.12,1)],.05,tone(T[t][3],-.12),7,2),False) for x in(-.7,.7)]
    elif t=='wood': [k.add(box(2.0,.06,.196,C[i%3],.008).at(0,-.06,-.9+.2*i),False) for i in range(10)]; [k.add(cyl(.010,.002,'#5a4030',n=6,b=0).at(x,0,-.9+.2*i),False) for i in range(10) for x in(-.9,0,.9)]
    elif t=='stone':
        for r in range(4):
            xs=[-1]+[x for x in(-1+(.33 if r%2 else 0)+.66*q for q in range(1 if r%2==0 else 0,4)) if -.95<x<.95]+[1]; [k.add(box(b-a-.012,.08,.488,C[(r+i*2)%3],.014).at((a+b)/2,-.08,-.75+.5*r),False) for i,(a,b) in enumerate(zip(xs,xs[1:]))]
    else: [k.add(box(.985,.05,.985,C[(i+j)%2],.010).at(-.5+i,-.05,-.5+j),False) for i in(0,1) for j in(0,1)]; [k.add(box(.09,.006,.022,C[2],0).rot('y',45*(1 if (a+b)%2 else -1)).at(-.88+a*.22,0,-.88+b*.22),False) for a in range(9) for b in range(9)]
def p_floor(k,t):
    topping(k,t,0,.1); [bar(k,t,(-1,-.125,z),(1,-.125,z),.09,.09) for z in(-.95,.95)]; [bar(k,t,(x,-.125,-1),(x,-.125,1),.09,.09) for x in(-.95,.95)]; k.h['f']=[np.array([(x,y,z) for x in(-1,1) for y in(-.17,0) for z in(-1,1)])]
def p_foundation(k,t):
    topping(k,t,0,.1); C=T[t][2]; k.h['f']=[np.array([(x,y,z) for x in(-1,1) for y in(-.6,0) for z in(-1,1)])]; k.add(box(1.86,.42,1.86,dict(thatch='#8a6a48',wood='#6e4c30',stone='#8a867e',metal='#6e7886')[t],.01).at(0,-.55,0),False)
    if t=='stone': [k.add(box(b-a-.012,.25,.10,C[(r+i)%3],.016).at((a+b)/2,-.34-.26*r,.95).rot('y',q),False) for q in(0,90,180,270) for r in(0,1) for xs in([-1,-.45,.1,.6,1] if r else [-1,-.6,0,.5,1],) for i,(a,b) in enumerate(zip(xs,xs[1:]))]
    else:
        for x in(-.92,.92):
            for z in(-.92,.92): bar(k,t,(x,-.62,z),(x,-.05,z),.15)
        [bar(k,t,(-1,y,z),(1,y,z),.11,.08) for z in(-.96,.96) for y in(-.12,-.48)]; [bar(k,t,(x,y,-1),(x,y,1),.11,.08) for x in(-.96,.96) for y in(-.12,-.48)]
def p_pillar(k,t):
    C=T[t][2]
    if t=='thatch': k.add(cyl(.095,H,T[t][3],n=10,b=.01)); [k.add(torus(.10,.014,'#e0d0a0',14,5).at(0,y,0),False) for y in(.2,.24,2.26,2.30)]
    elif t=='wood': k.add(box(.20,H,.20,C[0],.016)); [k.add(box(.25,.12,.25,T[t][3],.014).at(0,y,0),False) for y in(0,H-.12)]
    elif t=='stone': [k.add(box(.30 if i in(0,7) else .25,H/8-.008,.30 if i in(0,7) else .25,C[i%3],.018).at(0,i*H/8,0),'p') for i in range(8)]
    else: [k.add(box(w,H,d,C[i%2],.006).at(0,0,z),'p') for i,(w,d,z) in enumerate(((.20,.03,.085),(.20,.03,-.085),(.03,.15,0)))]; [k.add(box(.28,.03,.28,T[t][3],.006).at(0,y,0),False) for y in(0,H-.03)]; [k.add(cyl(.014,.05,'#c8d0d8',n=6,b=0).at(x,y,z),False) for x in(-.11,.11) for z in(-.11,.11) for y in(.0,)]
def p_stairs(k,t):
    n=10; C=T[t][2]; hh=H/n; dd=W/n
    if t=='stone': [k.add(box(W/2-.006,hh*(i+1),dd+.004,C[(i+j)%3],.012).at(-.5+j,0,1-dd*(i+.5)),f's{i}' if j==0 else False) for i in range(n) for j in(0,1)]
    else:
        [k.add(tube([(-.95,hh*(i+1)-.04,1-dd*(i+.5)+q),(.95,hh*(i+1)-.04,1-dd*(i+.5)+q)],.045,(T[t][3],tone(T[t][3],.1))[i%2],7,2) if t=='thatch' else box(1.84,.05,dd+.04,C[i%3],.008).at(0,hh*(i+1)-.05,1-dd*(i+.5)),f's{i}' if q<0 or t!='thatch' else False) for i in range(n) for q in((-.05,.05) if t=='thatch' else (0,))]; [bar(k,t,(x,-.0,1.0),(x,H-.12,-1+.05),.10,.20 if t!='thatch' else None) for x in(-.95,.95)]
        [bar(k,t,(x,0,-.94),(x,H-.1,-.94),.09) for x in(-.95,.95)]
def slope(m): return m.rot('x',-90+AN).at(0,0,1)     # 平面 (u,v) → 坡面
def roofcells(k,t,cut=None,f=lambda m:m):
    for p,c,d,dz in cells(t,-1,0,1,SL,True):
        if cut: p=clip(p,*cut)
        if len(p)>2 and area(p)>4e-4: k.add(f(slope(ext(p,d,c,.008).at(0,0,.05+dz))),False)
    P=[(-1,0),(1,0),(1,SL),(-1,SL)]; P=clip(P,*cut) if cut else P; k.add(f(slope(ext(P,.05,tone(T[t][3],-.05),0))),None)
def p_roof(k,t): roofcells(k,t); [k.add(slope(box(.09,SL,.09,T[t][3],.008).at(x,0,-.06)),False) for x in(-.92,.92)]; k.add(slope(box(2.0,.10,.08,T[t][3],.008).at(0,0,-.05)),False)
def p_corner(k,t):
    cut=(1,2/SL,1); sw=lambda m:M(m.v[:,[2,1,0]],[f[::-1] for f in m.f],m.c); roofcells(k,t,cut); roofcells(k,t,cut,sw)
    c=T[t][3] if t!='stone' else '#8a867e'; k.add(tube([(1,.07,1),(-1,RISE+.09,-1)],.065,c,8,2),False)
def p_railing(k,t):
    C=T[t][2]
    if t=='stone': [k.add(box(.22,.95,.22,C[i],.018).at(x,0,0)) for i,x in enumerate((-.89,.89))]; k.add(box(2.0,.10,.24,C[2],.016).at(0,.93,0)); [k.add(lathe([(.075,0),(.055,.08),(.085,.30),(.05,.60),(.075,.82)],C[i%2],8).at(-.6+.3*i,0,0),False) for i in range(5)]; k.h['m']=[np.array([(x,y,z) for x in(-.8,.8) for y in(0,.9) for z in(-.08,.08)])]; return
    [bar(k,t,(x,0,0),(x,1.0,0),.10,h=f'p{x}') for x in(-.94,0,.94)]; [bar(k,t,(-1,y,0),(1,y,0),.075,h=f'r{y}') for y in(.45,.93)]
    if t=='thatch': [tie(k,x,.93) for x in(-.94,0,.94)]
    elif t=='wood': [k.add(box(.07,.44,.03,C[i%3],.006).at(-.78+.312*i,.47,0),False) for i in range(6)]
    else: [k.add(cyl(.011,.44,C[2],n=6,b=0).at(-.82+.164*i,.47,0),False) for i in range(11) if i!=5]
def p_door(k,t):
    C=T[t][2]; w,h=.98,2.08; c=T[t][3]
    if t=='thatch': [k.add(ext([(x if i%2 else x,(-.0 if i%2 else .03)) for i,x in enumerate(np.linspace(.04,.94,11))]+[(.94,h),(.04,h)],.07,C[0],.008),'d')]; [k.add(tube([(.02,y,z),(.96,y,z)],.028,c,7,2),False) for y in(.25,1.05,1.85) for z in(-.045,.045)]; [k.add(tube([(x,0,0),(x,h,0)],.040,c,8,2),False) for x in(.04,.94)]; k.add(torus(.05,.010,'#e0d0a0',14,5).rot('x',90).at(.85,1.0,.07),False)
    elif t=='wood': [k.add(box(.19,h,.055,C[i%3],.008).at(.105+.193*i,0,0),'d') for i in range(5)]; [k.add(box(.94,.14,.02,c,.006).at(.49,y,s*.036),False) for y in(.22,1.72) for s in(-1,1)]; [k.add(torus(.055,.011,'#474e5a',16,6).rot('x',90).at(.86,1.02,s*.05),False) for s in(-1,1)]; [k.add(box(.40,.045,.012,'#474e5a',.003).at(.22,y,s*.048),False) for y in(.27,1.77) for s in(-1,1)]
    elif t=='stone': [k.add(box(.19,h,.07,('#8a5e3a','#7e5434','#966844')[i%3],.008).at(.105+.193*i,0,0),'d') for i in range(5)]; [k.add(box(.97,.09,.09,'#4e5866',.006).at(.49,y,0),False) for y in(.15,.72,1.30,1.86)]; [k.add(cyl(.018,.10,'#8a94a0',n=8,b=.003,base=False).rot('x',90).at(.10+.196*i,y+.045,0),False) for i in range(5) for y in(.15,.72,1.30,1.86)]; [k.add(torus(.06,.013,'#8a94a0',16,6).rot('x',90).at(.86,1.10,s*.065),False) for s in(-1,1)]
    else: k.add(box(w,h,.07,C[0],.012).at(w/2,0,0),'d'); [k.add(box(.74,.72,.012,C[1],.004).at(.49,y,s*.038),False) for y in(.14,1.0) for s in(-1,1)]; [k.add(box(.50,.16,.075,'g#9adcf0',0).at(.49,1.80,0),False)]; [k.add(box(.05,.24,.03,'#dcae48',.006).at(.88,.96,s*.055),False) for s in(-1,1)]; bolts(k,[(x,y) for x in(.06,.92) for y in np.linspace(.1,1.98,5)],.036)
PC=(('foundation','地基','Foundation','2×2 米{}地基，上表面在 y=0',p_foundation),('floor','地板','Floor','2×2 米{}楼板，也能当天花板',p_floor),('wall','墙','Wall','2 米宽、2.5 米高的{}墙',p_wall),('wall-window','窗墙','Window Wall','带窗洞的{}墙',p_window),('wall-doorway','门洞墙','Doorway Wall','带 1 米门洞的{}墙，配同级的门',p_doorway),('wall-half','半墙','Half Wall','1.1 米高的{}矮墙',p_half),('gable','山墙','Gable','封屋顶侧面的{}三角墙，转 180 度是另一半',p_gable),('pillar','柱子','Pillar','2.5 米高的{}柱子',p_pillar),('stairs','楼梯','Stairs','一层高的{}楼梯，占一格',p_stairs),('roof','斜屋顶','Roof','一格{}斜屋顶，升高 1.4 米',p_roof),('roof-corner','屋顶转角','Roof Corner','{}屋顶的外转角',p_corner),('railing','栏杆','Railing','2 米长的{}栏杆',p_railing),('door','门','Door','{}门扇，原点在合页侧底部，可直接旋转开关',p_door))
for t,(zh,en,_,_) in T.items():
    mz={'thatch':'茅草','wood':'木制','stone':'石制','metal':'铁皮'}[t]
    for pid,pz,pe,pd,fn in PC: bk(f'base-{t}-{pid}' if t!='metal' else f'base-iron-{pid}',f'{mz}{pz}',f'{en if t!="metal" else "Iron"} {pe}',pd.format(mz))(lambda k,t=t,fn=fn:fn(k,t))
