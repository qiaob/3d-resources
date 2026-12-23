"""八种元素武器套装：剑、匕首、斧、锤、矛、弓、杖、盾"""
from kit import *
from plants import leaf
from pickups import starp
from furniture import flame
def gear(r,h,c,n=10,q=.18):
    P=[]
    for i in range(n):
        for d,k in((-.30,1-q),(-.20,1),(.20,1),(.30,1-q)): a=(i+d)*TAU/n; P.append((r*k*math.cos(a),r*k*math.sin(a)))
    return ext(P,h,c,min(.004,h*.2))
def shard(r,h,c,n=6,k=.35): return lathe([(0,-h*.12),(r,h*k),(0,h)],c,n)
def crys(c,s=1,m=5): return join([shard(.022*s,.16*s,c)]+[shard(.015*s,(.10+.02*(i%2))*s,c).rot('z',-38).rot('y',i*360/m) for i in range(m)])
def bolt(s,d,c): return ext([(x*s,y*s) for x,y in((-.10,1),(.30,1),(.08,.30),(.36,.30),(-.18,-1),(-.02,-.06),(-.32,-.06))][::-1],d,c,min(.003,d*.2))
def wing(s,d,c): return ext([(x*s,y*s) for x,y in((0,0),(.35,.28),(1,.42),(.82,.12),(.78,-.10),(.60,.0),(.50,-.24),(.34,-.06),(.18,-.26),(0,-.18))][::-1],d,c,min(.003,d*.2))
def fwing(s,d,c): return join([ext([(0,0),(l*s,.16*s),(l*s*.98,.26*s),(0,.14*s)][::1],d,c,min(.002,d*.2)).rot('z',a) for l,a in((1.0,42),(.88,24),(.72,6),(.54,-12))])
def shell(s,d,c): return join([ext([(0,0)]+[(s*(.92+.08*abs(math.cos(5*a*1.0)))*math.cos(a),s*(.92+.08*abs(math.cos(5*a)))*math.sin(a)) for a in np.linspace(PI*.12,PI*.88,28)],d,c,min(.003,d*.2))]+[tube([(0,.05*s,d*.5),(s*.85*math.cos(a),s*.85*math.sin(a),d*.5)],s*.025,tone(c,-.18),5) for a in np.linspace(PI*.2,PI*.8,6)])
E=dict(
 ember=dict(zh='烈焰',en='Ember',m='#5a3038',b='#e0562e',g='e#ffb23a',t='#ffd24a',h='#3a2a2c'),
 frost=dict(zh='寒冰',en='Frost',m='#c8dcec',b='#8fd0f4',g='e#d4f6ff',t='#5a9ad0',h='#3a5578'),
 verdant=dict(zh='森灵',en='Verdant',m='#8a6440',b='#7cc05a',g='e#d8ff8a',t='#e8d88a',h='#5e432c'),
 storm=dict(zh='雷霆',en='Storm',m='#4a5278',b='#f2cc3c',g='e#fff08a',t='#8fa0d8',h='#2e3350'),
 shadow=dict(zh='暗影',en='Shadow',m='#352b48',b='#5b4280',g='e#c07aff',t='#8a86a0',h='#1f1a2a'),
 radiant=dict(zh='圣光',en='Radiant',m='#e8b848',b='#f7f2e4',g='e#fff4b0',t='#5a8ad0',h='#8a3a44'),
 clock=dict(zh='齿轮',en='Clockwork',m='#b8803a',b='#c4ccd4',g='e#7affd0',t='#7a5230',h='#4a3a30'),
 tide=dict(zh='潮汐',en='Tide',m='#e8dcc4',b='#3fa8b8',g='e#9af0f0',t='#f08a78',h='#2a5a78'))
def prof(e,L,W,n=22):
    T=np.linspace(0,1,n); R=[]
    for t in T:
        y=t*L; c=0; w=W*(1-.25*t)*min(1,(1-t)*5)**.7
        if e=='ember': c=W*.42*math.sin(t*12)*(t**.5)*(1-t*.4); w=W*(1.05-.55*t)*min(1,(1-t)*6)**.8
        if e=='frost': i=int(t*(n-1)); w=W*(1.15-.55*t)*(1+(.26 if i%4==2 else -.08))*min(1,(1-t)*5)
        if e=='verdant': w=W*(.45+.95*math.sin(PI*min(1,t*.95+.05)**.85))*min(1,(1-t)*6)
        if e=='storm': c=W*.75*(abs((t*3)%2-1)-.5)*(1 if t<.98 else 0); w=W*(.95-.45*t)*min(1,(1-t)*7)
        if e=='shadow': c=W*1.5*(t**2)-W*.3*t; w=W*(1.05-.35*t)*min(1,(1-t)*3)**.8*(1.25 if int(t*(n-1)) in(6,12) else 1)
        if e=='radiant': w=W*(1.0 if t<.82 else 1.0*(1-t)/.18)*(1.18 if t<.06 else 1)
        if e=='clock': w=W*(1.05-.12*int(t*4.99))*min(1,(1-t)*7)
        if e=='tide': c=W*.9*math.sin(t*PI*1.1-.3)*t; w=W*(.85+.35*math.sin(t*PI))*min(1,(1-t)*3.2)**.75
        R.append((y,c-w-.0006,c+w+.0006,W*.38*(1-.55*t)))
    return R
def deco(e,s,c=None):
    x=E[e]; g=c or x['g']
    return {'ember':lambda:flame(.32*s,.95*s).at(0,-.3*s,0),'frost':lambda:crys(g,s*5).at(0,-.2*s,0),'verdant':lambda:join([ext([(0,-.5*s),(.30*s,-.05*s),(.22*s,.3*s),(0,.62*s),(-.22*s,.3*s),(-.30*s,-.05*s)],.10*s,x['b'],.02*s),box(.03*s,.95*s,.13*s,x['t'],0,False).at(0,.02*s,0)]),'storm':lambda:bolt(.62*s,.10*s,g),'shadow':lambda:join([sph(.24*s,g,12,8)]+[wing(.75*s,.05*s,x['b']).at(.12*s,.02*s,0),wing(.75*s,.05*s,x['b']).at(.12*s,.02*s,0).mir('x')]),'radiant':lambda:join([sph(.22*s,g,12,8)]+[ext([(-.07*s,.24*s),(.07*s,.24*s),(0,.60*s)],.05*s,x['m'],.006*s).rot('z',i*45) for i in range(8)]),'clock':lambda:join([gear(.42*s,.10*s,x['m'],10),cyl(.17*s,.14*s,g,n=14,b=0,base=False).rot('x',90)]),'tide':lambda:shell(.62*s,.10*s,x['t']).at(0,-.25*s,0)}[e]()
def guard(e,w):
    x=E[e]; m=x['m']; S=(-1,1); u=lambda f:join([f(1),f(1).mir('x')])
    return {'ember':lambda:u(lambda s:tube([(0,0,0),(w*.55,.0,0),(w*.9,.03,0),(w*.95,.07,0)],[w*.16,w*.13,w*.10,.002],m,8,16)),'frost':lambda:u(lambda s:shard(w*.16,w*1.05,x['t'],6).rot('z',-78)),'verdant':lambda:join([u(lambda s:tube([(0,0,0),(w*.45,-.012,0),(w*.85,.018,0),(w*.72,.045,0)],[w*.13,w*.10,.007,.004],m,8,18)),u(lambda s:leaf(w*.75,w*.34,x['b'],.02,.02,5,.5).rot('z',12).at(w*.25,.012,0))]),'storm':lambda:u(lambda s:ext([(0,-w*.12),(w*.55,-w*.12),(w*.45,.0),(w*1.05,.10*w+.02),(w*.40,w*.16),(0,w*.16)],w*.26,m,.003)),'shadow':lambda:u(lambda s:wing(w*1.05,w*.20,m).at(0,w*.05,0)),'radiant':lambda:join([box(w*1.9,w*.18,w*.24,m,.005,False)]+[sph(w*.15,m,10,7).at(s*w*.95,0,0) for s in S]+[fwing(w*.8,w*.12,x['b']).at(w*.12,0,w*.02),fwing(w*.8,w*.12,x['b']).at(w*.12,0,w*.02).mir('x')]),'clock':lambda:join([box(w*1.5,w*.16,w*.24,m,.004,False)]+[gear(w*.30,w*.20,x['b'],8).at(s*w*.80,0,0) for s in S]),'tide':lambda:u(lambda s:tube([(0,0,0),(w*.5,-.004,0),(w*.95,.02,0),(w*.85,.06,0),(w*.68,.045,0)],[w*.14,w*.12,w*.09,.006,.003],x['t'],8,22))}[e]()
def grip(e,L,r): x=E[e]; return join([cyl(r,L,x['h'],n=12,b=.002).at(0,-L,0)]+[torus(r*1.04,r*.16,x['m'],14,4).at(0,-L*(.18+.21*i),0) for i in range(4)])
def rod(e,L,r,y0=0): x=E[e]; return join([cyl(r,L,x['h'],n=11,b=.003).at(0,y0,0)]+[cyl(r*1.22,.035,x['m'],n=12,b=.003).at(0,y0+q*L,0) for q in(.0,.42,.60,.965)])
def reg(kind,zh,en,fn,**kw):
    for e,x in E.items():
        def f(k,e=e): fn(k,e,E[e])
        item(f'{e}-{kind}',x['zh']+zh,f"{x['en']} {en}",'weapons',f"{x['zh']}元素{zh}",**(dict(themes=('元素套装',x['zh']),maxh=4,origin='grip')|kw))(f)
def sword(k,e,x):
    k.add(blade(prof(e,.82,.040),x['b'],edge=tone(x['b'],.35)).at(0,.03,0)); k.add(guard(e,.135)); k.add(grip(e,.19,.0155),'g'); k.add(sph(.026,x['m'],12,8).at(0,-.205,0),False); k.add(deco(e,.075).at(0,.0,.028),False)
    P=prof(e,.82,.040); [k.add(M(np.array([[ (a[1]+a[2])/2-.0035,a[0]+.03,s*(a[3]/2+.0012)],[(a[1]+a[2])/2+.0035,a[0]+.03,s*(a[3]/2+.0012)],[(b[1]+b[2])/2+.0035,b[0]+.03,s*(b[3]/2+.0012)],[(b[1]+b[2])/2-.0035,b[0]+.03,s*(b[3]/2+.0012)]]),[(0,1,2,3) if s>0 else(3,2,1,0)],[x['g']]),False) for a,b in zip(P[2:15],P[3:16]) for s in(-1,1)]
def dagger(k,e,x): k.add(blade(prof(e,.24,.024,16),x['b'],edge=tone(x['b'],.35)).at(0,.015,0)); k.add(guard(e,.062)); k.add(grip(e,.11,.012),'g'); k.add(deco(e,.05,).at(0,-.125,0) if e not in('ember','verdant') else sph(.017,x['g'],10,7).at(0,-.122,0),False); k.add(sph(.010,x['g'],8,6).at(0,0,.014),False)
AX=dict(ember=[(0,-.05),(.07,-.10),(.13,-.20),(.17,-.09),(.23,-.10),(.21,-.01),(.26,.05),(.20,.08),(.21,.17),(.13,.13),(.08,.09),(0,.06)],
 frost=[(0,-.05),(.09,-.07),(.12,-.19),(.18,-.12),(.23,-.05),(.21,.02),(.25,.12),(.15,.14),(.11,.20),(.08,.08),(0,.06)],
 verdant=[(0,-.04),(.08,-.06),(.14,-.15),(.21,-.12),(.25,0),(.21,.12),(.14,.15),(.08,.06),(0,.05)],
 storm=[(0,-.05),(.10,-.05),(.07,-.20),(.21,-.08),(.17,-.03),(.27,.04),(.19,.07),(.23,.20),(.09,.09),(0,.06)],
 shadow=[(0,-.04),(.07,-.06),(.08,-.16),(.10,-.25),(.19,-.14),(.23,.0),(.20,.12),(.12,.21),(.14,.10),(.08,.06),(0,.05)],
 radiant=[(0,-.05),(.06,-.07),(.10,-.19),(.19,-.16),(.24,0),(.19,.16),(.10,.19),(.06,.07),(0,.05)],
 clock=[(0,-.06),(.08,-.06),(.08,-.16),(.17,-.16),(.17,-.12),(.21,-.12),(.21,-.05),(.24,-.05),(.24,.05),(.21,.05),(.21,.12),(.17,.12),(.17,.16),(.08,.16),(.08,.06),(0,.06)],
 tide=[(0,-.04),(.08,-.07),(.10,-.19),(.19,-.17),(.25,-.05),(.24,.06),(.16,.09),(.20,.15),(.13,.19),(.08,.12),(.06,.05),(0,.05)])
def axe(k,e,x):
    k.add(rod(e,.92,.015,-.30)); P=np.array(AX[e]); C=np.array([.09,0]); H=lambda:join([ext([tuple(p) for p in P],.022,tone(x['b'],.30),.002),ext([tuple(C+(p-C)*np.array([.80,.80])) for p in P],.036,x['b'],.004)]); dbl=e in('radiant','shadow','storm','frost'); k.add(H().at(.012,.52,0),'a')
    if dbl: k.add(H().at(.012,.52,0).sc(1 if e!='shadow' else .7,1,1).mir('x') if e!='shadow' else H().sc(.65,.65,1).at(.012,.52,0).mir('x'),'b')
    else: k.add(shard(.022,.14,x['m'],6).rot('z',90).at(-.02,.52,0),False)
    k.add(box(.05,.13,.05,x['m'],.008).at(0,.455,0),False); k.add(deco(e,.11).at(.0,.52,.034),False); k.add(shard(.018,.11,x['m'],8).at(0,.63,0),False)
def hammer(k,e,x):
    k.add(rod(e,1.02,.019,-.34)); y=.62; m,b,g,t=x['m'],x['b'],x['g'],x['t']; S=(-1,1); X=lambda M_:M_.rot('z',90)
    H={'ember':lambda:join([box(.34,.17,.17,m,.03,False)]+[box(.05,.20,.20,b,.02,False).at(s*.16,0,0) for s in S]+[box(.20,.012,.176,g,0,False).at(0,-.05+.05*i,0) for i in range(3)]+[box(.20,.176,.012,g,0,False).at(0,0,-.05+.05*i) for i in range(3)]),
    'frost':lambda:join([X(shard(.10,.24,b,6,.45)),X(shard(.10,.24,b,6,.45)).mir('x'),X(cyl(.095,.10,t,n=6,b=.01,base=False))]+[shard(.03,.13,g,6).rot('z',-18*s).at(s*.05,.07,0) for s in S]),
    'verdant':lambda:join([X(cyl(.095,.34,m,n=12,b=.015,base=False))]+[X(cyl(.080,.345,'#e0c08a',n=12,b=0,base=False)),X(cyl(.045,.350,'#c89a5a',n=12,b=0,base=False))]+[X(torus(.098,.010,b,18,5)).at(x_,0,0) for x_ in(-.08,.08)]+[leaf(.12,.06,b,.03,.02,4,.5).rot('x',-50).rot('y',a).at(.03*math.cos(a),.09,.0) for a in range(0,360,72)]),
    'storm':lambda:join([box(.30,.17,.17,m,.02,False)]+[ext([(-.085,-.085),(.085,-.085),(.085,.085),(-.085,.085)],.04,t,.01).rot('y',90).at(s*.15,0,0) for s in S]+[bolt(.075,.176,g)]+[bolt(.07,.03,b).rot('z',-s*65).at(s*.20,.0,.0) for s in S]),
    'shadow':lambda:join([sph(1,m,16,11,(.13,.11,.11))]+[X(shard(.035,.17,x['b'],6)).at(-.09,y_,z_) for y_,z_ in((0,0),(.05,.05),(-.05,.05),(.05,-.05),(-.05,-.05))]+[X(shard(.035,.17,x['b'],6)).at(-.09,y_,z_).mir('x') for y_,z_ in((0,0),(.05,.05),(-.05,.05),(.05,-.05),(-.05,-.05))]+[sph(1,g,10,7,(.022,.032,.02)).rot('z',s*24).at(s*.045,.02,.100) for s in S]),
    'radiant':lambda:join([X(lathe([(0,-.17),(.10,-.17),(.10,-.11),(.065,-.07),(.065,.07),(.10,.11),(.10,.17),(0,.17)],b,8))]+[X(torus(.097,.010,m,16,5)).at(s*.14,0,0) for s in S]+[X(cyl(.06,.355,m,n=8,b=.004,base=False))]),
    'clock':lambda:join([X(cyl(.085,.24,m,n=16,b=.01,base=False))]+[gear(.115,.05,b,12).rot('y',90).at(s*.13,0,0) for s in S]+[X(cyl(.05,.33,t,n=12,b=.006,base=False)),cyl(.022,.10,b,n=9).at(.05,.06,0),cyl(.030,.02,m,n=9).at(.05,.16,0)]+[sph(.035,g,10,7).at(0,0,.075)]),
    'tide':lambda:join([X(lathe([(0,-.18),(.06,-.17),(.115,-.10),(.075,0),(.115,.10),(.06,.17),(0,.18)],b,14))]+[X(torus(.112,.008,m,20,4)).at(s*.10,0,0) for s in S]+[X(torus(.080,.012,x['t'],20,5))]+[sph(.016,m,7,5).at(s*.10,.108*math.cos(a),.108*math.sin(a)) for s in S for a in np.arange(6)*PI/3])}[e]()
    k.add(H.at(0,y,0),'h'); k.add(lathe([(.03,0),(.026,.03),(0,.045)],m,10).at(0,y+.09,0),False)
    if e in('radiant','tide','ember'): k.add(deco(e,.12).at(0,y,.075 if e!='ember' else .10),False)
def spear(k,e,x): k.add(rod(e,1.75,.0145,-.85)); k.add(blade(prof(e,.36,.042,18),x['b'],edge=tone(x['b'],.35)).at(0,.93,0)); k.add(guard(e,.10).at(0,.92,0),False); k.add(deco(e,.085).at(0,.94,.022),False); k.add(shard(.018,.10,x['m'],8).rot('x',180).at(0,-.85,0),False)
def bow(k,e,x):
    m,b,g,t=x['m'],x['b'],x['g'],x['t']; P=[(0,0),(.05,.18),(.035,.42),(-.10,.62),(-.075,.70)]; F=dict(storm=[(0,0),(.10,.16),(.02,.30),(.06,.48),(-.10,.64)],frost=[(0,0),(.08,.20),(.05,.44),(-.10,.64)],radiant=[(0,0),(.04,.14),(.09,.34),(.0,.56),(-.10,.66)],shadow=[(0,0),(.09,.16),(.06,.40),(-.04,.55),(-.13,.72)],clock=[(0,0),(.06,.20),(.05,.40),(-.08,.60)],tide=[(0,0),(.05,.16),(.10,.36),(.0,.56),(-.12,.62),(-.10,.54)]).get(e,P); tip=F[-1] if e not in('tide',) else(-.12,.62)
    def lm(): 
        if e in('storm','frost','clock'): return join([ext([(-.014,0),(.014,0),(.009,1),(-.009,1)],.026,b if i%2 else m,0).sc(1,L+.012,1).rot('z',a).at(p[0],p[1],0) for i,(p,q) in enumerate(zip(F[:-1],F[1:])) for L,a in[(math.hypot(q[0]-p[0],q[1]-p[1]),math.degrees(math.atan2(p[0]-q[0],q[1]-p[1])))]])
        return tube([(px,py,0) for px,py in F],[.017,.019,.015,.010,.006][:len(F)] if len(F)<=5 else [.017,.019,.016,.011,.007,.004],b if e in('ember','radiant','tide') else m,9,30,flat=1.2 if e!='verdant' else 1)
    U=lm(); k.add(U,'u'); k.add(U.rot('x',180),'d'); k.add(cyl(.019,.15,x['h'],n=11,b=.003).at(0,-.075,0),'g'); [k.add(torus(.020,.004,m,14,4).at(0,y,0),False) for y in(-.075,.075)]; k.add(tube([(tip[0],tip[1],0),(tip[0],-tip[1],0)],.0022,g if e in('storm','frost','shadow','radiant','ember') else '#f0e8d8',4),False)
    q=F[1]; [k.add((deco(e,.085).rot('z',0) if s>0 else deco(e,.085).rot('x',180)).at(q[0]+.018,s*q[1],0),False) for s in(-1,1)]
    if e=='verdant': [k.add(leaf(.09,.035,b,.02,.02,4,.5).rot('z',r).at(.045,s*y,0),False) for s in(-1,1) for y,r in((.28,s*30),(.38,s*50))]
    if e=='frost': [k.add(shard(.014,.09,g,6).rot('z',-90+s*30).at(.06,s*.40,0),False) for s in(-1,1)]
def staff(k,e,x):
    k.add(rod(e,1.45,.0155,-.75)); y=.72; m,b,g,t=x['m'],x['b'],x['g'],x['t']; S=(-1,1)
    H={'ember':lambda:join([lathe([(.03,0),(.085,.05),(.095,.10),(.08,.10),(0,.05)],m,8)]+[ext([(0,0),(.03,.02),(.012,.10)],.02,m,.002).at(.075,.08,0).rot('y',a) for a in range(0,360,60)]+[flame(.075,.26).at(0,.07,0)]),
    'frost':lambda:join([lathe([(.02,0),(.05,.05),(0,.07)],t,6),crys(b,1.7,6).at(0,.06,0),shard(.03,.24,g,6).at(0,.06,.0)]),
    'verdant':lambda:join([tube([(0,0,0),(.09,.08,0),(.10,.20,0),(.0,.29,0),(-.08,.21,0),(-.04,.13,0)],[.02,.018,.016,.013,.010,.006],m,9,32),sph(.036,g,12,8).at(.012,.175,0)]+[leaf(.11,.05,b,.02,.02,4,.5).rot('z',r).at(px,py,0) for px,py,r in((.10,.16,20),(.06,.27,60),(-.06,.26,130),(.06,.05,-30))]),
    'storm':lambda:join([ext([(math.cos(a)*.115,math.sin(a)*.115+.13) for a in np.linspace(-2.2,4.2-PI*.33,24)]+[(math.cos(a)*.088,math.sin(a)*.088+.13) for a in np.linspace(4.2-PI*.33,-2.2,24)],.028,m,.003),bolt(.10,.026,g).at(0,.13,0),box(.05,.05,.05,m,.008)]+[ext([(-.014,0),(.014,0),(0,.06)],.02,b,.002).at(0,.112,0).rot('z',a).at(0,.13,0) for a in(0,50,-50,100,-100)]),
    'shadow':lambda:join([tube([(0,0,0),(.05,.06,0),(.12,.14,0),(.09,.26,0),(.03,.31,0)],[.02,.020,.018,.012,.002],m,8,22),tube([(0,0,0),(-.05,.06,0),(-.12,.14,0),(-.09,.26,0),(-.03,.31,0)],[.02,.020,.018,.012,.002],m,8,22),sph(.048,g,14,10).at(0,.155,0),torus(.068,.005,b,22,4).rot('x',24).at(0,.155,0)]+[wing(.14,.012,b).at(.02,.03,0),wing(.14,.012,b).at(.02,.03,0).mir('x')]),
    'radiant':lambda:join([torus(.10,.012,m,28,6).rot('x',90).at(0,.13,0),sph(.045,g,14,10).at(0,.13,0)]+[ext([(-.014,.112),(.014,.112),(0,.165+.03*(i%2==0))],.018,m,.002).rot('z',i*30).at(0,.13,0) for i in range(12) if i!=6]+[fwing(.15,.016,b).at(.02,.0,0),fwing(.15,.016,b).at(.02,.0,0).mir('x')]),
    'clock':lambda:join([gear(.11,.026,m,14,.14).at(0,.13,0),gear(.06,.04,b,9).at(.0,.13,0),cyl(.028,.06,g,n=14,b=0,base=False).rot('x',90).at(0,.13,0),gear(.045,.02,b,9).at(.125,.055,.0),gear(.038,.02,t,8).at(-.115,.06,0),cyl(.012,.07,b,n=8).at(0,.235,0),box(.06,.05,.05,t,.008)]),
    'tide':lambda:join([tube([(0,0,0),(.07,.06,0),(.12,.17,0),(.03,.27,0),(-.07,.22,0),(-.05,.13,0),(.0,.13,0)],[.02,.03,.032,.028,.020,.013,.006],b,10,40),sph(.034,g,12,8).at(.02,.165,.0),torus(.022,.007,x['t'],14,5).at(0,.0,0)]+[sph(.012,'#f4ffff',7,5).at(a_,b_,0) for a_,b_ in((-.10,.26),(-.13,.21),(-.09,.31))])}[e]()
    k.add(H.at(0,y-.02,0),'h'); k.add(shard(.017,.08,m,8).rot('x',180).at(0,-.74,0),False)
def _sh(f,n=40): return [f(a) for a in np.linspace(0,TAU,n,endpoint=False)]
hs=[(-.24,.30),(-.12,.34),(0,.31),(.12,.34),(.24,.30),(.25,.02),(.16,-.22),(0,-.38),(-.16,-.22),(-.25,.02)][::-1]
SH=dict(ember=[(0,-.40),(.12,-.28),(.22,-.22),(.20,-.12),(.29,.0),(.22,.08),(.29,.24),(.17,.22),(.10,.38),(0,.26),(-.10,.38),(-.17,.22),(-.29,.24),(-.22,.08),(-.29,0),(-.20,-.12),(-.22,-.22),(-.12,-.28)],
 frost=_sh(lambda a:((.30 if int(round(a/TAU*12))%2==0 else .23)*math.cos(a),(.38 if int(round(a/TAU*12))%2==0 else .28)*math.sin(a)),12),
 verdant=[(0,-.40),(.16,-.26),(.27,-.06),(.27,.12),(.17,.28),(0,.40),(-.17,.28),(-.27,.12),(-.27,-.06),(-.16,-.26)],
 storm=[(0,-.40),(.20,-.18),(.15,-.10),(.30,.06),(.24,.12),(.30,.32),(.10,.26),(0,.36),(-.10,.26),(-.30,.32),(-.24,.12),(-.30,.06),(-.15,-.10),(-.20,-.18)],
 shadow=[(0,-.42),(.10,-.26),(.22,-.24),(.24,-.06),(.34,.10),(.28,.36),(.18,.24),(.08,.28),(0,.20),(-.08,.28),(-.18,.24),(-.28,.36),(-.34,.10),(-.24,-.06),(-.22,-.24),(-.10,-.26)],
 radiant=hs,clock=_sh(lambda a:((.31+(.025 if math.cos(a*12)>0 else -.01))*math.cos(a),(.31+(.025 if math.cos(a*12)>0 else -.01))*math.sin(a)),96),
 tide=[(0,-.34)]+[(.34*(.93+.07*abs(math.cos(a*4.5)))*math.cos(a)*1.0,.36*(.93+.07*abs(math.cos(a*4.5)))*math.sin(a)-.0) for a in np.linspace(-.45,PI+.45,40)])
def shield(k,e,x):
    P=np.array(SH[e]); q=lambda s:[tuple(p*s) for p in P]; dome=lambda M_,h=.05:M_.warp(lambda v:np.c_[v[:,0],v[:,1],v[:,2]+h*(1-(v[:,0]**2+v[:,1]**2)/.12)])
    k.add(dome(ext(q(1),.030,x['m'],.006))); k.add(dome(ext(q(.86),.044,x['b'],.005)),False); k.add(deco(e,.36 if e!='tide' else .30).at(0,.01,.080+.02*(e=='shadow')),False); k.add(tube([(0,.10,.0),(0,.06,-.05),(0,-.06,-.05),(0,-.10,.0)],.011,x['h'],7,18),False)
    n=len(P); [k.add(sph(.013,x['g'],8,6).at(*(P[i]*.93),.034+.05*(1-(P[i]*.93)@(P[i]*.93)/.12)),False) for i in range(0,n,max(1,n//8))]
reg('sword','长剑','Sword',sword); reg('dagger','匕首','Dagger',dagger); reg('axe','战斧','Axe',axe); reg('hammer','战锤','Hammer',hammer); reg('spear','长矛','Spear',spear); reg('bow','长弓','Bow',bow); reg('staff','法杖','Staff',staff); reg('shield','盾牌','Shield',shield)
