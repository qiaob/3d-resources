"""中国风摆件、节庆、乐器、桌游棋牌、文具"""
from kit import *
from weapons import crystal
from furniture import flame,soft,planks
from plants import blob,flower,rk,GR,GD2
from pickups import starp,heartp,puff
from structures import tiles
from glyph import glyph,text
WH,RD,BL,YL,GN,DK,IR,GY,OR,PU,PK,CY='#f4f1ea','#c8332f','#3f78b8','#f2b93a','#3f8a5c','#262b34','#4a515e','#9aa4b0','#e87a35','#8a5ab0','#f08ab0','#4fb0b4'
RW,CE,QH='#7a3b2a','#f3f1ea','#2f5fa8'   # 红木 白瓷 青花
JD='#7fbf9a'
cn=lambda *a,**k:item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('古风','中式'))|k))
mu=lambda *a,**k:item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('乐器','音乐'))|k))
bg=lambda *a,**k:item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('桌游','玩具'))|k))
st=lambda *a,**k:item(*a[:3],k.pop('cat','props'),a[3],**(dict(themes=('文具','办公'))|k))
def eave(R,y,h,c,up=.22,n=4,base=True):
    m=lathe([(R,0),(R,.05),(R*.62,h*.34),(R*.28,h*.72),(.05,h),(0,h)],c,24) if n!=4 else None
    N=24;V_=[];F=[];C=[]
    P=[(0,.02),(R,0),(R,.06),(R*.80,h*.14),(R*.55,h*.36),(R*.28,h*.70),(.04,h)]
    def sq(r,j):
        t=(j/N*4)%4; s=int(t);u=(t-s)*2-1; a,b=[(u,1),(1,-u),(-u,-1),(-1,u)][s]; return a*r,b*r,abs(u)
    for r,yy in P:
        for j in range(N): x,z,u=sq(r,j); V_.append((x,y+yy+up*(r/R)**3*u**4,z))
    for i in range(len(P)-1):
        for j in range(N): F.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j)); C.append(tone(c,.05 if j%2 else -.05) if i>1 else tone(c,-.2))
    F.append(tuple((len(P)-1)*N+j for j in range(N))); C.append(c); return M(V_,F,C)
def disc(r,h,c,n=26): return cyl(r,h,c,n=n,b=0,base=False).rot('x',90)
def scr(k,y,r,c,n=6,a0=0,s=1,z=False):
    for i in range(n):
        a=TAU*i/n+a0; k.add(tube([(r*math.sin(a+d)*1.0,y+q*s,r*math.cos(a+d)) for d,q in((-.32,.0),(-.15,.025),(0,0),(.15,-.025),(.32,0))],.0035*max(1,s),c,4,10),False)
# 建筑类
@cn('paifang-gate','牌坊','Paifang Gate','三间彩绘牌坊',cat='buildings',themes=('古风','建筑'),maxh=10)
def _(k):
    for x,h in((-2.6,3.2),(-1.2,4.3),(1.2,4.3),(2.6,3.2)): k.add(cyl(.17,h,RD,n=16).at(x,.35,0)); k.add(box(.55,.45,.75,'#a8a49a',.04).at(x,0,0))
    for x,w,y in((0,2.3,3.7),(-1.9,1.3,2.8),(1.9,1.3,2.8)): k.add(box(w,.38,.16,QH,.01).at(x,y,0)); k.add(box(w,.05,.18,GD,0).at(x,y+.36,0),False); k.add(box(w,.05,.18,GD,0).at(x,y-.02,0),False); [k.add(join([box(.16,.10,.34,GN,.01),box(.10,.09,.46,QH,.01).at(0,.09,0)]).at(x-w/2+w*(i+.5)/5,y+.40,0),False) for i in range(5)]
    for x,w,y in((0,3.0,4.25),(-1.95,1.9,3.35),(1.95,1.9,3.35)):
        m=eave(1,0,.62,'#3f7f6a',.16); k.add(m.sc(w/2,1,.62).at(x,y,0)); k.add(tube([(x-w*.10,y+.62,0),(x,y+.59,0),(x+w*.10,y+.62,0)],.05,GD,7,10),False)
    k.add(box(1.0,.36,.05,'#2a2f55',.01).at(0,3.71,.10),False); k.add(text('大吉',.24,GD,.12,1.3).at(0,3.89,.131),False)
@cn('moon-gate','月亮门','Moon Gate','粉墙黛瓦的圆形门洞',cat='buildings',themes=('古风','建筑'),maxh=8)
def _(k):
    R=1.05;n=36;cy=1.15;T=.14;W,H=2.0,2.7; A=[-PI/2+.42+(TAU-.84)*i/n for i in range(n+1)]; I=[(R*math.cos(a),cy+R*math.sin(a)) for a in A]; I[0]=(I[0][0],0);I[-1]=(I[-1][0],0)
    def o(p,a):
        d=(math.cos(a),math.sin(a)); s=min((W/abs(d[0])) if abs(d[0])>1e-6 else 99,((H-cy)/d[1]) if d[1]>1e-6 else 99,(cy/-d[1]) if d[1]<-1e-6 else 99); return d[0]*s,cy+d[1]*s
    O=[o(p,a) for p,a in zip(I,A)]
    for c in((W,H),(-W,H),(W,0),(-W,0)): j=min(range(n+1),key=lambda q:math.hypot(O[q][0]-c[0],O[q][1]-c[1])); O[j]=c
    N=n+1; v=[(x,y,T) for x,y in I]+[(x,y,T) for x,y in O]+[(x,y,-T) for x,y in I]+[(x,y,-T) for x,y in O]; f=[]
    for i in range(n): f+=[(i,N+i,N+i+1,i+1),(2*N+i+1,3*N+i+1,3*N+i,2*N+i),(i,i+1,2*N+i+1,2*N+i),(N+i+1,N+i,3*N+i,3*N+i+1)]
    f+=[(0,2*N,3*N,N),(n,N+n,3*N+n,2*N+n)]; k.add(M(v,f,[CE]*len(f)),False)
    for i in range(0,n,3): k.h[f'w{i}']=[np.array([(*q[j],z) for q in(I,O) for j in range(i,min(i+4,N)) for z in(-T,T)])]
    [k.add(tube([(x,y,s*.14) for x,y in I],.045,'#6a6f74',6,70),False) for s in(-1,1)]; [k.add(tiles(k,4.2,.42,'#5a6068',step=.14,b=0,seed=3).rot('x',50).rot('y',a).at(0,3.02,0),'r') for a in(0,180)]; k.add(tube([(-2.15,3.10,0),(0,3.05,0),(2.15,3.10,0)],.06,'#4a5058',7,10),False)
@cn('pagoda','宝塔','Pagoda','五层木塔',cat='buildings',themes=('古风','建筑'),maxh=14)
def _(k):
    k.add(box(4.0,.5,4.0,'#a8a49a',.03)); y=.5
    for i in range(5):
        w=2.7-.36*i; h=1.35-.10*i; k.add(box(w,h,w,CE,.0).at(0,y,0)); [k.add(cyl(.09,h,RD,n=9).at(sx*w/2,y,sz*w/2),False) for sx in(-1,1) for sz in(-1,1)]; [k.add(join([box(w*.30,h*.62,.04,RW,.0),box(w*.24,h*.50,.05,'e#ffdf9a',0).at(0,h*.05,0)]+[box(.03,h*.50,.06,RW,0).at(x*w*.06,h*.05,0) for x in(-1,1)]).at(0,y+h*.12,w/2).rot('y',a),False) for a in(0,90,180,270)]; [k.add(box(w+.1,.12,.10,RD,0).at(0,y+h-.12,w/2).rot('y',a),False) for a in(0,90,180,270)]; k.add(eave(w/2+.62,y+h-.02,.62,'#4a5a66',.24)); [k.add(join([lathe([(.02,-.16),(.055,-.13),(.04,-.03),(0,0)],GD,8)]).at(sx*(w/2+.58),y+h+.18,sz*(w/2+.58)),False) for sx in(-1,1) for sz in(-1,1)]; y+=h+.36
    k.add(lathe([(.28,0),(.30,.12),(.12,.22),(.20,.36),(.08,.50),(.15,.62),(.06,.74),(.10,.84),(.03,.95),(0,1.35)],GD,14).at(0,y+.10,0))
@cn('sedan-chair','花轿','Bridal Sedan','抬新娘的红花轿',cat='vehicles')
def _(k): k.add(box(1.1,.10,1.1,RW,.01).at(0,.12,0)); k.add(box(1.04,1.35,1.04,RD,.02).at(0,.22,0)); [k.add(box(.07,1.5,.07,GD,.01).at(sx*.53,.12,sz*.53),False) for sx in(-1,1) for sz in(-1,1)]; k.add(eave(.70,1.58,.42,RD,.16)); k.add(sph(.10,GD,12,8).at(0,2.05,0),False); [k.add(tube([(s*.62,.62,-1.7),(s*.62,.62,1.7)],.035,RW,9),f'p{s}') for s in(-1,1)]; k.add(box(.60,1.1,.03,tone(RD,.16),.01).at(0,.30,.53),False); [k.add(join([cyl(.10,.02,GD,n=20,base=False).rot('x',90),torus(.13,.012,GD,24,5).rot('x',90)]).at(x,y,.545),False) for x,y in((0,.95),)]; [k.add(join([lathe([(.028,-.14),(.022,-.03),(0,0)],YL,7)]).at(-.55+i*.11,1.60,.66),False) for i in range(11)]; [k.add(puff(heartp(.07),.03,GD).at(s*.38,1.3,.535),False) for s in(-1,1)]; [k.add(box(.03,.5,.5,YL,.01).at(s*.525,.85,0),False) for s in(-1,1)]
@cn('rickshaw','黄包车','Rickshaw','老街黄包车，车轮可转',cat='vehicles',themes=('古风','街道'))
def _(k):
    k.add(soft(.70,.16,.50,RD).at(0,.62,0)); k.add(soft(.70,.62,.14,RD).rot('x',-12).at(0,.70,-.27)); [k.add(ext([(-.30,0),(.28,0),(.32,.20),(-.24,.52),(-.34,.50)],.05,DK,.01).rot('y',-90).at(s*.38,.55,0),f's{s}') for s in(-1,1)]; k.add(box(.72,.05,.40,DK,.01).at(0,.36,.42)); k.add(box(.72,.30,.04,DK,.01).at(0,.36,.24),False)
    [k.add(tube([(s*.34,.52,-.2),(s*.34,.50,.7),(s*.30,.78,1.35),(s*.30,.80,1.9)],.022,WD,8,16),f'h{s}') for s in(-1,1)]; k.add(cyl(.02,.62,WD,n=8,base=False).rot('z',90).at(0,.80,1.82),False)
    A=np.linspace(.15,1.9,9); [k.add(ext([(.78*math.cos(a),.78*math.sin(a)),(.78*math.cos(b),.78*math.sin(b)),(.75*math.cos(b),.75*math.sin(b)),(.75*math.cos(a),.75*math.sin(a))],.78,(DK,'#343a46')[i%2],0).rot('y',90).at(0,.85,-.05),'c') for i,(a,b) in enumerate(zip(A[:-1]+.6,A[1:]+.6))]
    for s in(-1,1): n='L' if s<0 else 'R'; k.part(f'Wheel_{n}',(s*.50,.42,0),join([torus(.40,.022,DK,34,7).rot('z',90),cyl(.05,.07,GD,n=12,base=False).rot('z',90)]+[tube([(0,0,0),(0,.40*math.cos(a),.40*math.sin(a))],.006,SL,4) for a in np.arange(14)*TAU/14]).at(s*.50,.42,0))
@cn('stone-guardian-pillar','拴马桩','Hitching Post','带石狮头的拴马石柱',cat='facilities')
def _(k): c='#a8a49a'; k.add(box(.42,.16,.42,c,.03)); k.add(box(.22,1.0,.22,c,.03).at(0,.15,0)); k.add(box(.30,.08,.30,tone(c,-.1),.02).at(0,1.12,0)); k.add(sph(.15,c,16,11,(1,.95,1.05)).at(0,1.32,0)); [k.add(sph(.045,tone(c,-.08),8,6).at(.15*math.sin(a),1.32+.10*math.cos(b),.13*math.cos(a)-.03),False) for a,b in((1.3,0),(-1.3,0),(1.8,1.2),(-1.8,1.2),(2.6,.3),(-2.6,.3),(3.1,1.4),(1.1,2),(-1.1,2))]; k.add(sph(.065,c,10,7,(1.2,.8,1)).at(0,1.28,.13),False); [k.add(sph(.018,DK,7,5).at(s*.055,1.35,.135),False) for s in(-1,1)]; k.add(torus(.07,.013,IR,18,6).rot('x',90).at(0,.75,.13),False)
@cn('koi-pond','锦鲤池','Koi Pond','石头围边的锦鲤小池',cat='facilities',themes=('古风','庭院'))
def _(k): k.add(cyl(1.0,.06,'#5fb0c4',n=28,b=0).sc(1.25,1,.95),False); [k.add(blob(r,('#9a968c','#aaa69c','#8a867c')[i%3],i,(1.1,.75,1),.08,2,2).at(1.28*math.sin(a),.08,.98*math.cos(a)),f'{i%6}') for i,(a,r) in enumerate(zip(np.arange(20)*TAU/20,[.20,.16,.23,.18,.21]*4))]; [k.add(join([sph(1,c,14,8,(.05,.018,.15)),ext([(0,0),(.05,-.09),(0,-.06),(-.05,-.09)][::-1],.008,c,0).rot('x',90).at(0,0,-.13),sph(1,d,8,5,(.04,.012,.05)).at(.004,.010,.03)]).rot('y',r).at(x,.066,z),False) for x,z,r,c,d in((.3,.2,40,WH,RD),(-.4,.1,160,OR,WH),(.05,-.4,-70,WH,OR),(-.2,.45,100,RD,RD))]; [k.add(join([cyl(r,.012,GN,n=16,b=0,base=False)]).at(x,.07,z),False) for x,z,r in((.65,-.3,.17),(.45,-.5,.12),(-.7,-.35,.15))]; k.add(lathe([(0,0),(.05,.02),(.09,.07),(.03,.05),(0,.05)],PK,8).at(.65,.08,-.3),False)
@cn('bamboo-fountain','竹流水','Bamboo Water Spout','庭院竹筒流水和石钵，竹筒可摆动',cat='facilities',themes=('庭院','日式'))
def _(k): c='#8fae5a'; k.add(cyl(.055,1.1,c,n=14).at(-.30,0,-.12)); [k.add(torus(.056,.006,tone(c,-.15),16,5).at(-.30,y,-.12),False) for y in(.3,.65,1.0)]; k.add(tube([(-.30,.88,-.12),(-.02,.80,0)],.03,c,10)); k.add(lathe([(.26,0),(.32,.12),(.30,.28),(.23,.28),(.20,.16),(0,.14)],'#8a867c',18).at(.30,0,.05)); k.add(cyl(.22,.01,'#8fd0e0',n=18,b=0).at(.30,.24,.05),False); k.part('Spout',(.02,.52,.02),join([tube([(-.22,.60,.0),(.02,.52,.02),(.24,.42,.04)],.038,c,12,8),torus(.040,.005,tone(c,-.15),14,5).rot('z',72).at(.02,.52,.02)])); [k.add(tube([(.02,0,.02+s*.06),(.02,.56,.02+s*.06)],.012,WD,7),False) for s in(-1,1)]; rk(k,[(-.05,.22,.10,1,.7,1),(-.45,.10,.12,1,.7,1),(.0,-.25,.13,1,.7,1)],s0=3,hull=False)
@cn('incense-stand-table','供桌','Altar Table','摆着供果香炉的供桌',cat='furniture')
def _(k): k.add(box(1.5,.06,.5,RW,.012).at(0,.80,0)); [k.add(box(.08,.80,.08,RW,.01).at(sx*.66,0,sz*.18),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; k.add(box(1.35,.16,.04,tone(RW,.1),.01).at(0,.64,.20),False); k.add(box(.72,.46,.02,RD,.004).at(0,.40,.255),False); k.add(torus(.11,.014,GD,24,5).rot('x',90).at(0,.62,.27),False); k.add(lathe([(.05,0),(.11,.05),(.10,.13),(.12,.15),(.09,.15),(0,.13)],'#8a6a3a',16).at(0,.86,0),'t'); [k.add(join([cyl(.003,.18,RD,n=5),sph(.005,'e#ff9a4a',5,4).at(0,.18,0)]).at(x,.98,0),False) for x in(-.03,0,.03)]; [k.add(join([lathe([(.04,0),(.02,.03),(.02,.05),(.12,.07),(.12,.08),(0,.075)],CE,18)]+[sph(.045,c,10,7).at(.05*math.sin(a),.12,.05*math.cos(a)) for a in(0,2.1,4.2)]+[sph(.045,c,10,7).at(0,.18,0)]).at(s*.35,.86,0),False) for s,c in((-1,OR),(1,'#f0a0a0'))]; [k.add(join([cyl(.03,.02,GD,n=12),cyl(.016,.20,RD,n=10).at(0,.02,0),flame(.012,.04).at(0,.22,0)]).at(s*.62,.86,0),False) for s in(-1,1)]
# 摆件
@cn('blue-white-vase','青花瓷瓶','Blue and White Vase','缠枝纹青花瓶')
def _(k): k.add(lathe([(.065,0),(.075,.01),(.13,.17),(.12,.26),(.05,.34),(.042,.42),(.065,.46),(.055,.46),(.035,.42),(0,.40)],CE,28)); [k.add(torus(r,.004,QH,28,5).at(0,y,0),False) for r,y in((.075,.015),(.095,.065),(.103,.285),(.055,.33),(.046,.39),(.062,.455))]; [k.add(tube([((.131+.002)*math.sin(a+d)*q,y,.133*math.cos(a+d)*q) for d,y,q in((-.45,.15,.975),(-.25,.20,1.0),(0,.16,.99),(.2,.21,.995),(.42,.16,.985))],.0055,QH,5,18),False) for a in np.arange(6)*TAU/6]; [k.add(sph(1,QH,8,5,(.020,.020,.006)).at(0,.185,.134).rot('y',30+i*60),False) for i in range(6)]
@cn('celadon-jar','青瓷罐','Celadon Jar','带盖青瓷罐')
def _(k): c='#a8cbb0'; k.add(lathe([(.06,0),(.07,.008),(.115,.09),(.11,.155),(.075,.185)],c,26)); k.add(lathe([(.082,.182),(.084,.195),(.05,.225),(0,.232)],tone(c,-.06),26)); k.add(sph(.014,tone(c,-.12),10,7).at(0,.242,0),False); [k.add(torus(r,.0022,tone(c,-.14),26,4).at(0,y,0),False) for r,y in((.114,.075),(.115,.10))]
@cn('jade-ruyi','玉如意','Jade Ruyi','祥云头玉如意',origin='center')
def _(k): k.add(tube([(0,-.17,.0),(0,-.08,.025),(0,.02,.03),(0,.10,.01),(0,.15,-.005)],[.012,.011,.012,.013,.014],JD,10,22)); P=[(0,.055),(.030,.050),(.062,.030),(.066,.0),(.045,-.018),(.022,-.012),(0,-.035),(-.022,-.012),(-.045,-.018),(-.066,0),(-.062,.030),(-.030,.050)][::-1]; k.add(puff(P,.028,JD,.7).rot('x',18).at(0,.17,-.0)); k.add(sph(1,tone(JD,.15),10,7,(.016,.022,.008)).at(0,-.155,.008),False); k.add(sph(.012,RD,8,6).at(0,-.185,0),False); k.add(lathe([(.016,-.08),(.010,-.01),(0,0)],RD,8).at(0,-.19,0),False)
@cn('jade-pendant','玉佩','Jade Pendant','镂空环形玉佩',origin='center')
def _(k): k.add(lathe([(.014,-.004),(.036,-.004),(.038,0),(.036,.004),(.014,.004),(.014,-.004)],JD,30).rot('x',90)); [k.add(torus(r,.0012,tone(JD,-.18),26,4).rot('x',90).at(0,0,.004),False) for r in(.018,.033)]; k.add(tube([(0,.036,0),(-.008,.07,0),(0,.10,0),(.008,.07,0),(0,.036,0)],.002,RD,5,18),False); k.add(sph(.006,RD,8,6).at(0,-.044,0),False); k.add(lathe([(.009,-.06),(.006,-.008),(0,0)],RD,8).at(0,-.047,0),False)
@cn('sycee-gold','金元宝','Gold Sycee','金元宝')
def _(k): k.add(sph(1,GD,28,14,(.055,.034,.034)).warp(lambda v:np.c_[v[:,0]*(1+.5*np.clip(v[:,1]/.034,0,1)),np.maximum(v[:,1],-.020)+.42*np.abs(v[:,0])**1.35*np.clip(v[:,1]/.034+.6,0,1),v[:,2]]).at(0,.020,0)); k.add(sph(1,'#ffdc7a',18,10,(.026,.022,.022)).at(0,.046,0),False)
@cn('red-envelope','红包','Red Envelope','烫金红包')
def _(k): T=lambda m:m.rot('x',-90).at(0,.004,0) if 0 else m.rot('x',-12).at(0,.0,0); k.add(T(box(.09,.17,.008,RD,.002).at(0,.0,0))); k.add(T(ext([(-.044,0),(.044,0),(.03,-.035),(-.03,-.035)][::-1],.003,tone(RD,-.14),.0005).at(0,.168,.005)),False); k.add(T(cyl(.027,.003,GD,n=26,base=False).rot('x',90).at(0,.080,.005)),False); k.add(T(glyph('福',.034,RD,.11).at(0,.080,.0068)),False); [k.add(T(box(.076,.002,.001,GD,0).at(0,y,.0045)),False) for y in(.012,.030)]
@cn('spring-couplets','春联','Spring Couplets','贴在门边的春联和福字菱形贴',origin='wall')
def _(k): [k.add(box(.24,1.3,.008,RD,.001,False).at(s*.62,0,0)) for s in(-1,1)]; k.add(box(1.0,.25,.008,RD,.001,False).at(0,.83,0)); k.add(box(.42,.42,.009,RD,.001,False).rot('z',45).at(0,.20,0)); k.add(glyph('福',.30,GD,.11).at(0,.20,.0056),False); [k.add(glyph(ch,.19,GD,.11).at(x,.46-.305*i,.0052),False) for x,t in((.62,'出入平安'),(-.62,'万事大吉')) for i,ch in enumerate(t)]; [k.add(glyph(ch,.18,GD,.11).at(-.33+.22*i,.83,.0052),False) for i,ch in enumerate('平安大吉')]
@cn('lion-dance-head','舞狮头','Lion Dance Head','喜庆的舞狮狮头')
def _(k):
    c=RD; k.add(sph(1,c,26,16,(.34,.30,.32)).warp(lambda v:np.c_[v[:,0],np.maximum(v[:,1],-.16),v[:,2]]).at(0,.40,0)); k.add(sph(1,tone(c,-.12),20,8,(.30,.08,.26)).at(0,.15,.07)); k.add(box(.40,.02,.05,WH,.005).at(0,.235,.27),False); k.add(sph(1,DK,16,7,(.27,.045,.10)).at(0,.21,.22),False)
    [k.add(join([sph(.085,WH,14,9),sph(.045,DK,10,7).at(0,0,.055),torus(.09,.022,GD,20,6).rot('x',90).at(0,0,.0)]).at(s*.15,.47,.25),False) for s in(-1,1)]; [k.add(blob(.075,WH,i,(1.3,.55,.7),.12,8,2).at(s*.15,.585,.22),False) for i,s in enumerate((-1,1))]; k.add(sph(1,GD,14,9,(.08,.055,.06)).at(0,.36,.32),False); k.add(join([cyl(.055,.02,'#cfe6ee',n=20,base=False).rot('x',90),torus(.058,.012,GD,20,6).rot('x',90)]).at(0,.60,.25),False)
    k.add(tube([(0,.66,.10),(0,.82,.14),(.0,.90,.10)],[.05,.035,.012],GN,9,10),False); [k.add(join([ext([(-.05,0),(.05,0),(0,.18)],.03,c,.006),ext([(-.03,.015),(.03,.015),(0,.13)],.034,YL,0)]).rot('z',-s*38).at(s*.27,.60,.02),False) for s in(-1,1)]; [k.add(blob(.055,(WH,YL)[i%2],i,(1,1,.7),.15,9,1).at(.36*math.sin(a),.40+.31*math.cos(a),-.02),False) for i,a in enumerate(np.linspace(-2.1,2.1,17)) if abs(a)>.45]; [k.add(blob(.05,WH,i,(1,1.2,.6),.15,9,1).at(-.24+i*.08,.10,.24-.10*abs(i-3)/3),False) for i in range(7)]; [k.add(sph(.03,c2,9,6).at(x,.72,.17),False) for x,c2 in((-.12,YL),(.12,YL),(-.20,GN),(.20,GN))]
@cn('dragon-boat','龙舟','Dragon Boat','端午龙舟',cat='vehicles',maxh=8)
def _(k):
    n=20; X=np.linspace(-3,3,n+1); w=lambda x:.42*max(.03,1-abs(x/3)**2.6)**.6; y0=lambda x:.10*abs(x/3)**3; F=[];V_=[];C=[]
    sec=[(-1,.42),(-.85,.12),(-.4,0),(.4,0),(.85,.12),(1,.42),(.86,.42),(.7,.16),(-.7,.16),(-.86,.42)]
    for x in X: V_+= [(x,y0(x)+yy+.0,q*w(x)) for q,yy in sec]
    m=len(sec); [ (F.append((i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m)),C.append((RD,RD,RD,RD,RD,GD,WL,WL,WL,GD)[j])) for i in range(n) for j in range(m)]; F+=[tuple(range(m)),tuple(n*m+j for j in range(m))[::-1]]; C+=[RD,RD]; k.add(M(V_,F,C)); [k.add(box(.22,.04,w(x)*1.7,WL,.005).at(x,.32,0),False) for x in np.linspace(-2.1,2.1,8)]
    k.add(tube([(2.7,.45,0),(3.05,.70,0),(3.1,1.05,0),(3.35,1.25,0)],[.17,.14,.12,.13],GN,12,16),'h'); k.add(join([sph(1,GN,16,10,(.24,.16,.16)),sph(1,GN,12,8,(.16,.09,.12)).at(.22,-.03,0),sph(1,RD,12,6,(.15,.03,.09)).at(.22,-.10,0)]+[sph(.04,WH,9,6).at(.08,.12,s*.10) for s in(-1,1)]+[sph(.02,DK,7,5).at(.115,.13,s*.105) for s in(-1,1)]+[tube([(-.05,.12,s*.08),(-.20,.28,s*.12),(-.30,.30,s*.14)],[.025,.018,.004],GD,7,10) for s in(-1,1)]+[tube([(.33,-.02,s*.08),(.48,.05,s*.16),(.55,-.05,s*.20)],[.010,.008,.002],YL,5,10) for s in(-1,1)]+[ext([(-.10,0),(.0,0),(-.10,.14)],.02,RD,0).at(-.02-.1*i,.13-.02*i,0) for i in range(3)]).at(3.42,1.30,0),'hd')
    k.add(tube([(-2.7,.45,0),(-3.05,.70,0),(-3.15,1.05,0),(-3.05,1.30,0)],[.16,.12,.08,.02],GN,10,14),'t'); k.add(ext([(0,0),(-.28,.12),(-.18,.22),(-.30,.40),(-.05,.34),(.06,.46),(.10,.2)][::-1],.04,RD,0).at(-3.08,1.12,0),False); k.add(join([cyl(.20,.28,RD,n=20),cyl(.19,.30,WH,n=20,b=0).at(0,-.005,0),torus(.202,.012,GD,20,5).at(0,.02,0),torus(.202,.012,GD,20,5).at(0,.26,0)]).at(1.9,.42,0),'d'); [k.add(tube([(x,.75,s*.34),(x-.15,.10,s*.95)],[.014,.016],WL,6),False) for x in np.linspace(-1.7,1.4,6) for s in(-1,1)]
@cn('copper-kettle-teahouse','长嘴铜壶','Long Spout Teapot','茶馆长嘴铜壶')
def _(k): c='#c8803f'; k.add(lathe([(.075,0),(.085,.01),(.105,.08),(.085,.16),(.05,.19),(.05,.205),(.055,.21),(.02,.235),(0,.238)],c,24)); k.add(sph(.013,GD,9,6).at(0,.245,0),False); k.add(tube([(.09,.06,0),(.25,.18,0),(.55,.38,0),(.80,.55,0),(.84,.55,0)],[.018,.012,.008,.006,.005],c,9,26)); k.add(tube([(-.05,.19,0),(-.12,.28,0),(-.16,.18,0),(-.10,.08,0)],.010,WD,8,18),'h'); [k.add(torus(.107,.004,GD,24,5).at(0,.08,0),False)]
@cn('gaiwan','盖碗','Gaiwan','盖碗茶，碗盖是独立节点')
def _(k): k.add(lathe([(.030,0),(.034,.003),(.058,.012),(.057,.015),(.030,.006),(0,.006)],CE,24)); k.add(lathe([(.020,.007),(.022,.013),(.040,.045),(.050,.065),(.047,.065),(.035,.043),(0,.030)],CE,24)); k.add(cyl(.041,.002,'#c8a050',n=20,b=0).at(0,.054,0),False); [k.add(torus(r,.0014,QH,24,4).at(0,y,0),False) for r,y in((.0565,.0145),(.049,.0635))]; [k.add(sph(1,QH,7,5,(.007,.007,.003)).at(0,.040,.0375).rot('y',i*60),False) for i in range(6)]; k.part('Lid',(0,.066,0),join([lathe([(.044,0),(.046,.002),(.030,.013),(.012,.018),(.010,.024),(.014,.027),(.010,.026),(0,.024)],CE,24),torus(.045,.0014,QH,24,4).at(0,.002,0)]).rot('z',0).at(0,.066,0))
@cn('scholar-screen-fan-stand','团扇','Round Silk Fan','绣花团扇',origin='grip')
def _(k): k.add(cyl(.006,.17,RW,n=10,base=False).at(0,-.02,0)); k.add(cyl(.105,.003,'#f6e8d6',n=36,b=0,base=False).rot('x',90).at(0,.17,0)); k.add(torus(.105,.004,RW,36,6).rot('x',90).at(0,.17,0),False); [k.add(join([tube([(-.05,-.06,0),(-.01,-.01,0),(.04,.04,0)],.002,WD,4,10)]+[join([sph(1,PK,6,4,(.008,.008,.002)).at(x+.008*math.cos(a),y+.008*math.sin(a),0) for a in np.arange(5)*TAU/5]+[sph(.003,YL,5,4).at(x,y,0)]) for x,y in((-.02,-.0),(.025,.045),(.045,.02),(-.045,-.035))]).at(0,.17,s*.003),False) for s in(-1,1)]; k.add(lathe([(.008,-.07),(.005,-.01),(0,0)],RD,8).at(0,-.108,0),False)
@cn('palace-lantern','宫灯','Palace Lantern','六角木框宫灯',origin='hang')
def _(k): c=RW; k.add(cyl(.17,.26,'e#ffe6b0',n=6,b=0).at(0,-.42,0)); k.add(join([cyl(.20,.03,c,n=6,b=.004).at(0,-.45,0),cyl(.24,.03,c,n=6,b=.004).at(0,-.16,0),cyl(.14,.05,c,n=6,b=.004).at(0,-.13,0)])); [k.add(join([box(.018,.27,.018,c,0)]).at(.175*math.sin(a),-.43,.175*math.cos(a)),False) for a in np.arange(6)*TAU/6+0]; [k.add(join([torus(.035,.004,GD,16,4).rot('x',90)]).at(0,-.29,.155).rot('y',30+60*i),False) for i in range(6)]; [k.add(join([sph(.010,GD,7,5),lathe([(.014,-.13),(.008,-.01),(0,0)],RD,7)]).at(.225*math.sin(a),-.17,.225*math.cos(a)),False) for a in np.arange(6)*TAU/6]; k.add(cyl(.004,.10,GD,n=5).at(0,-.09,0),False); k.add(join([sph(.02,GD,8,6),lathe([(.026,-.20),(.012,-.01),(0,0)],RD,9)]).at(0,-.46,0),False)
@cn('sky-lantern','孔明灯','Sky Lantern','发光的孔明灯')
def _(k): k.add(lathe([(.19,0),(.20,.02),(.28,.34),(.24,.48),(.10,.55),(0,.56)],'e#ffb055',10)); k.add(torus(.192,.008,WD,24,5).at(0,.008,0),False); [k.add(tube([(.192*math.sin(a),.01,.192*math.cos(a)),(0,.03,0)],.003,WD,4),False) for a in np.arange(4)*TAU/4]; k.add(flame(.035,.10).at(0,.03,0),False); k.add(glyph('福',.17,RD,.11).rot('x',14).rot('y',18).at(.082,.22,.253),False)
@cn('lotus-lamp','荷花灯','Lotus Lantern','漂在水面的荷花灯')
def _(k): k.add(cyl(.12,.02,GN,n=22,b=.005)); [k.add(leaf(.13,.07,(PK,tone(PK,.12))[q],.55,.25,5).rot('x',55-22*q).rot('y',i*360/n+q*18).at(0,.02,0) if 0 else sph(1,(PK,tone(PK,.14))[q],10,7,(.034,.075,.012)).at(0,.055,0).rot('x',50-24*q).at(0,.015,.035-.01*q).rot('y',i*360/n+q*18),'p' if q==0 else False) for q,n in((0,10),(1,8)) for i in range(n)]; k.add(cyl(.02,.05,'#fff0c8',n=12).at(0,.02,0),False); k.add(flame(.012,.04).at(0,.07,0),False)
@cn('abacus','算盘','Abacus','红木算盘')
def _(k): W,D=.34,.17; [k.add(box(W,.022,.014,RW,.002).at(0,0,s*D/2)) for s in(-1,1)]; [k.add(box(.014,.022,D,RW,.002).at(s*W/2,0,0)) for s in(-1,1)]; k.add(box(W,.018,.008,RW,.001).at(0,.002,-.025),False); [k.add(cyl(.002,D,WL,n=5,base=False).rot('x',90).at(x,.011,0),False) for x in np.linspace(-.145,.145,11)]; [k.add(lathe([(.004,-.006),(.011,0),(.004,.006)],DK,10).rot('x',90).at(x,.011,z),False) for i,x in enumerate(np.linspace(-.145,.145,11)) for z in[-.070+.013*(i%2)]+[-.057+.013*(i%2)+.0]+[.070-.013*j for j in range(5-(i%3))]+[-.010+.013*j for j in range(i%3)]]
@cn('brush-stand','毛笔架','Brush Rack','挂着毛笔的红木笔架')
def _(k): k.add(box(.26,.02,.10,RW,.005)); [k.add(cyl(.007,.26,RW,n=10).at(s*.11,.018,0),f'{s}') for s in(-1,1)]; k.add(tube([(-.13,.285,0),(-.10,.275,0),(0,.29,0),(.10,.275,0),(.13,.285,0)],.007,RW,8,18)); [k.add(join([cyl(.004,.13,c,n=8,base=False),cyl(.0055,.02,WH,n=8,base=False).at(0,-.07,0),lathe([(0,-.045),(.006,-.022),(.0045,0)],d,8).at(0,-.08,0)]).at(x,.20,0),False) for x,c,d in((-.07,WL,DK),(-.025,RW,'#c9a872'),(.02,'#8fae5a',DK),(.065,DK,WH))]
@cn('ink-seal','印章','Seal Stamp','兽钮玉印和印泥盒')
def _(k): k.add(box(.035,.035,.035,JD,.003)); k.add(cyl(.012,.012,JD,n=14,b=.002).at(0,.034,0)); k.add(sph(1,JD,14,9,(.014,.011,.014)).at(0,.054,0)); k.add(torus(.0135,.0016,tone(JD,-.15),16,4).at(0,.046,0),False); k.add(box(.033,.003,.033,RD,0).at(0,-.0005,0),False); k.add(lathe([(.030,0),(.033,.004),(.033,.014),(.029,.014),(.027,.010),(0,.010)],CE,22).at(.075,0,0)); k.add(cyl(.027,.003,RD,n=20,b=0).at(.075,.0095,0),False); k.add(torus(.0332,.0012,QH,24,4).at(.075,.008,0),False)
@cn('water-bucket-shoulder-pole','扁担水桶','Shoulder Pole and Buckets','扁担挑两只水桶')
def _(k): k.add(tube([(-.75,.88,0),(0,.96,0),(.75,.88,0)],.022,WL,8,18,flat=.6)); [k.add(join([lathe([(.13,0),(.16,.28),(.145,.28),(.12,.03),(0,.03)],WD,18)]+[torus(r,.006,IR,20,5).at(0,y,0) for r,y in((.137,.06),(.155,.22))]).at(s*.70,0,0),f'{s}') for s in(-1,1)]; [k.add(cyl(.142,.01,'#8fd0e0',n=18,b=0).at(s*.70,.23,0),False) for s in(-1,1)]; [k.add(tube([(s*.70,.27,q*.15),(s*.70,.89,0)],.006,'#c9a872',5),False) for s in(-1,1) for q in(-1,1)]
@cn('zongzi','粽子','Zongzi','粽叶包的三角粽',themes=('食物','节日'))
def _(k): c='#5f8a4a'; k.add(ext([(-.045,0),(.045,0),(0,.075)],.055,c,.010)); [k.add(ext(P,.0555,tone(c,t),0),False) for P,t in(([(-.043,.001),(-.018,.001),(-.001,.072)],-.1),([(.012,.001),(.043,.001),(.001,.072)],.1))]; [k.add(box(.09*(1-y/.075)+.004,.0028,.0575,WH,.0008).at(0,y,0),False) for y in(.018,.032,.046)]; k.add(tube([(0,.073,0),(.008,.088,0),(.022,.092,0)],.0016,WH,5),False)
@cn('tanghulu','冰糖葫芦','Tanghulu','一串冰糖葫芦',themes=('食物','街道'),origin='grip')
def _(k): k.add(cyl(.0035,.30,WL,n=7).at(0,-.06,0)); [k.add(join([sph(.019,RD,14,9).at(0,.055+i*.034,0),sph(1,'#ff9a90',7,5,(.006,.004,.003)).at(-.007,.063+i*.034,.0165)])) for i in range(6)]; k.add(lathe([(.019,-.01),(.026,.0),(.012,.014),(0,.016)],'g#ffe0a0',12).at(0,.243,0),False)
@cn('mooncake-box','月饼礼盒','Mooncake Gift Box','打开的月饼礼盒',themes=('食物','节日'))
def _(k): k.add(box(.30,.05,.30,RD,.004)); k.add(box(.28,.004,.28,YL,0).at(0,.049,0),False); [k.add(join([cyl(.052,.028,'#c8803f',n=16,b=.006).warp(lambda v:v*np.c_[1+.04*np.cos(8*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.04*np.cos(8*np.arctan2(v[:,0],v[:,2]))]),torus(.034,.003,'#a8622a',18,5).at(0,.028,0),cyl(.012,.004,'#a8622a',n=8,b=0).at(0,.027,0)]).at(x*.068,.050,z*.068),False) for x in(-1,1) for z in(-1,1)]; k.part('Lid',(0,.05,-.15),join([box(.30,.03,.30,RD,.004).at(0,.0,.15),torus(.09,.004,GD,28,5).at(0,.031,.15),torus(.06,.003,GD,24,5).at(0,.031,.15)]).rot('x',-105).at(0,.05,-.155))
@cn('straw-raincoat','蓑衣','Straw Raincoat','挂在木架上的蓑衣')
def _(k): k.add(cyl(.14,.03,WD,n=16)); k.add(cyl(.018,1.25,WD,n=9)); k.add(cyl(.015,.46,WD,n=8,base=False).rot('z',90).at(0,1.18,0),False); [k.add(lathe([(r,y),(r*1.02,y+.03),(r*.62,y+h),(r*.5,y+h)],c,26).warp(lambda v:v*np.c_[1+.05*np.sin(13*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),.62+.05*np.sin(13*np.arctan2(v[:,0],v[:,2]))])) for r,y,h,c in((.36,.35,.45,'#b0904a'),(.33,.60,.42,'#c4a45a'),(.30,.86,.36,'#b0904a'))]; k.add(tube([(-.05,1.21,.12),(0,1.15,.15),(.05,1.21,.12)],.008,WD,5,8),False)
# 乐器
@mu('guqin','古琴','Guqin','七弦古琴和琴桌')
def _(k): k.add(ext([(-.58,-.075),(.50,-.095),(.60,-.085),(.60,.085),(.50,.095),(-.58,.075)],.045,'#4a2a22',.012).rot('x',90).at(0,.74,0)); [k.add(tube([(-.57,.768,-.045+i*.015),(.52,.772,-.055+i*.0183)],.0012,WH,4),False) for i in range(7)]; [k.add(cyl(.005,.002,WH,n=10,b=0).at(-.45+i*.078,.7665,-.066),False) for i in range(13)]; k.add(box(.02,.014,.18,DK,.002).at(.50,.760,0),False); k.add(box(1.35,.04,.42,RW,.008).at(0,.67,0)); [k.add(box(.06,.67,.34,RW,.01).at(s*.56,0,0)) for s in(-1,1)]; k.add(box(1.1,.08,.03,tone(RW,.1),.004).at(0,.58,.15),False)
@mu('pipa','琵琶','Pipa','四弦琵琶',origin='center')
def _(k): P=[(.0,-.36),(.10,-.35),(.155,-.27),(.15,-.16),(.09,-.02),(.035,.12),(.022,.20)]; O=[(-x,y) for x,y in P[::-1]]+P[1:]; O=O[::-1]; O=O if sum(O[i][0]*O[(i+1)%len(O)][1]-O[(i+1)%len(O)][0]*O[i][1] for i in range(len(O)))>0 else O[::-1]; k.add(puff(O,.07,RW,.86).at(0,0,-.012)); k.add(ext([(x*.93,y*.985) for x,y in O],.012,'#e0bd84',.002).at(0,0,.024),False); k.add(box(.034,.20,.024,RW,.004,False).at(0,.28,.008)); k.add(tube([(0,.37,.004),(0,.44,-.02),(0,.47,-.055)],[.020,.018,.014],RW,8,8)); [k.add(lathe([(.004,0),(.009,.045),(.006,.055),(0,.056)],DK,8).rot('z',-90*s).at(s*.016,.385+.022*i,-.004-.006*i),False) for i,s in enumerate((-1,1,-1,1))]; [k.add(tube([(-.015+i*.010,-.27,.036),(-.010+i*.0066,.36,.024)],.0010,WH,4),False) for i in range(4)]; [k.add(box(.06+.10*max(0,-y/.15),.006,.010,'#e8d6b0',.001).at(0,y,.034),False) for y in(-.12,-.08,-.04,0,.04,.08)]; k.add(box(.10,.012,.014,DK,.002).at(0,-.275,.034),False)
@mu('bamboo-flute','竹笛','Bamboo Flute','系红穗的竹笛',origin='center')
def _(k): c='#c9a65a'; k.add(cyl(.012,.62,c,n=16,b=.002,base=False).rot('z',90)); [k.add(torus(.0122,.0016,RW,14,4).rot('z',90).at(x,0,0),False) for x in(-.30,-.22,-.10,.05,.18,.27,.30)]; [k.add(sph(1,DK,8,5,(.005,.001,.0035)).at(x,.012,0),False) for x in(-.17,-.05,.0,.035,.075,.11,.145)]; k.add(join([sph(.007,RD,7,5),lathe([(.012,-.12),(.006,-.01),(0,0)],RD,8)]).at(.28,-.02,0),False)
@mu('big-drum','中国大鼓','Chinese Drum','架上的红色大鼓和鼓槌')
def _(k): T=lambda m:m.rot('x',62).at(0,.85,0); k.add(T(lathe([(.34,-.22),(.40,0),(.34,.22)],RD,30))); k.add(T(join([cyl(.345,.46,'#f0e2c4',n=30,b=.006,base=False)])),False); [k.add(T(sph(.010,GD,6,4).at(.352*math.sin(a),y,.352*math.cos(a))),False) for a in np.arange(26)*TAU/26 for y in(-.20,.20)]; [k.add(tube([(sx*.45,0,sz*.34),(sx*.40,.72,sz*.10)],.028,RW,8),f'{sx}{sz}') for sx in(-1,1) for sz in(-1,1)]; [k.add(box(.05,.05,.66,RW,.008).at(s*.45,.16,0),False) for s in(-1,1)]; k.add(box(.9,.05,.05,RW,.008).at(0,.18,0),False); [k.add(join([cyl(.010,.32,WL,n=8,base=False).rot('z',80),sph(.028,RD,9,6).at(.16,.02,0)]).rot('y',s*25).at(s*.05,1.10-.02*s,.13),False) for s in(-1,1)]
@mu('saxophone','萨克斯','Saxophone','金色萨克斯')
def _(k): k.add(tube([(-.10,.62,0),(-.06,.655,0),(0,.60,0),(.01,.40,0),(.01,.15,0),(.04,.06,0),(.11,.05,0),(.155,.12,0),(.175,.28,0),(.20,.34,0)],[.010,.012,.016,.022,.032,.040,.044,.048,.060,.085],GD,18,46)); k.add(cyl(.074,.004,'#5a4320',n=22,b=0).rot('z',-28).at(.203,.338,0),False); k.add(lathe([(.012,0),(.010,.05),(.004,.06),(0,.06)],DK,10).rot('z',68).at(-.085,.635,0),False); [k.add(join([cyl(.015,.008,'#ffe08a',n=14,base=False).rot('x',90),torus(.015,.002,GO,14,4).rot('x',90)]).at(.008,y,.030+.010*(1-(y-.2)/.35)),False) for y in(.20,.25,.30,.36,.41,.46)]; [k.add(cyl(.0035,.34,SL,n=6).at(x,.18,.024),False) for x in(-.022,)]
@mu('dj-turntable','DJ 打碟机','DJ Turntable','双唱盘打碟机')
def _(k): k.add(box(.90,.07,.36,DK,.012)); [k.add(join([cyl(.125,.012,GY,n=32),cyl(.115,.016,'#15181e',n=32),cyl(.040,.018,c,n=22,b=0),cyl(.004,.03,SL,n=6)]).at(s*.29,.07,0),False) for s,c in((-1,OR),(1,CY))]; [k.add(torus(r,.0012,'#3a404a',30,4).at(s*.29,.087,0),False) for s in(-1,1) for r in(.06,.08,.10)]; k.add(box(.20,.012,.32,'#343a46',.004).at(0,.068,0),False); [k.add(cyl(.011,.014,c,n=10).at(-.06+.04*i,.080,z),False) for i in range(4) for z,c in((-.12,WH),(-.07,'e#6adfff'))]; [k.add(join([box(.006,.002,.10,DK,0),box(.022,.014,.014,WH,.002).at(0,0,q)]).at(-.05+.05*i,.080,.06),False) for i,q in enumerate((-.02,.01,.03))]; [k.add(tube([(s*.29+.14,.075,-.13),(s*.29+.14,.105,-.10),(s*.29+.12,.105,.05),(s*.29+.07,.095,.07)],.005,SL,6,12),False) for s in(-1,1)]
@mu('speaker-stack','音箱','Speaker','舞台音箱')
def _(k): k.add(box(.60,1.1,.50,'#2a2f3a',.02)); [k.add(join([cyl(r,.02,'#15181e',n=30,base=False),torus(r,.018,GY,30,6),lathe([(r*.86,.012),(r*.35,-.02+.03),(r*.30,.04),(0,.055)],'#3a414e',26)]).rot('x',90).at(0,y,.255),False) for y,r in((.34,.24),(.80,.16))]; k.add(cyl(.05,.02,GY,n=18,base=False).rot('x',90).at(.20,1.0,.255),False); [k.add(box(.03,.03,.02,'e#6adfff',.002).at(-.24+i*.05,1.02,.25),False) for i in range(3)]; [k.add(box(.05,.06,.05,GY,.01).at(sx*.28,y,sz*.23),False) for sx in(-1,1) for sz in(-1,1) for y in(0,1.045)]
@mu('microphone-stand','麦克风架','Microphone Stand','立式麦克风')
def _(k): k.add(lathe([(.15,0),(.15,.02),(.03,.035),(.018,.05)],DK,26)); k.add(cyl(.011,1.32,SL,n=12,b=0).at(0,.03,0)); k.add(cyl(.016,.10,DK,n=12).at(0,.85,0),False); M_=join([lathe([(.013,-.13),(.019,.02)],DK,14),torus(.021,.004,GD,16,5).at(0,.025,0),sph(.030,GY,14,9,(1,1.05,1)).at(0,.052,0)]); k.add(M_.rot('x',35).at(0,1.42,.04))
@mu('xylophone','木琴','Xylophone','彩色木琴和琴槌',themes=('乐器','玩具'))
def _(k): [k.add(ext([(-.20,-.09+.0*s),(.20,-.05),(.20,-.035),(-.20,-.075)] if s<0 else [(-.20,.075),(.20,.035),(.20,.05),(-.20,.09)],.025,WL,.002).rot('x',90).at(0,.0125,0)) for s in(-1,1)]; [k.add(box(.040,.010,.26-.022*i,c,.004).at(-.175+i*.050,.026,0)) for i,c in enumerate((RD,OR,YL,'#8fce62',GN,CY,BL,PU))]; [k.add(sph(.004,SL,6,4).at(-.175+i*.050,.037,s*(.10-.008*i)),False) for i in range(8) for s in(-1,1)]; [k.add(join([cyl(.004,.20,WL,n=6,base=False).rot('z',90),sph(.012,RD,9,6).at(.10,0,0)]).rot('y',a).at(0,.052,z),False) for a,z in((15,.02),(-12,-.03))]
# 桌游棋牌
@bg('xiangqi-board','中国象棋','Chinese Chess','棋盘和摆好的 32 枚棋子',themes=('桌游','古风'))
def _(k):
    s=.045; k.add(box(9.2*s,.022,10.2*s,WL,.004)); L=lambda x,z,w,d:k.add(box(w,.0008,d,DK,0).at(x,.022,z),False); [L(0,(j-4.5)*s,8*s,.0014) for j in range(10)]; [L((i-4)*s,q*2.5*s,.0014,4*s) for i in range(9) for q in(-1,1)]; [L(q*4*s,0,.0014,9*s) for q in(-1,1)]; [k.add(box(2.83*s,.0008,.0014,DK,0).rot('y',a).at(0,.022,z*3.5*s),False) for a in(45,-45) for z in(-1,1)]
    for q,c,row,can,pw in((1,RD,'車马相仕帅仕相马車','炮','兵'),(-1,DK,'車马象士将士象马車','炮','卒')):
        for x,z,ch in[(i-4,4.5,row[i]) for i in range(9)]+[(-3,2.5,can),(3,2.5,can)]+[(i-4,1.5,pw) for i in(0,2,4,6,8)]: k.add(join([cyl(.0185,.010,'#ecd3a0',n=18,b=.002),glyph(ch,.022,c,.12).rot('x',-90).rot('y',0 if q>0 else 180).at(0,.0104,0)]).at(x*s,.022,q*z*s),False)
@bg('mahjong-set','麻将','Mahjong Tiles','一副牌墙和散落的牌',themes=('桌游','中式'))
def _(k):
    t=lambda f=None:join([box(.026,.011,.034,GN,.002),box(.026,.010,.034,'#f6f0e0',.002).at(0,.010,0)]+(f or [])); up=[join([cyl(.0035,.0006,c,n=8,b=0).at(x,.020,z) for x,z,c in L]) for L in([(0,0,RD)],[(-.006,-.008,GN),(.006,.008,GN)],[(-.006,-.009,QH),(0,0,RD),(.006,.009,QH)],[(x*.006,z*.009,(QH,GN)[z>0]) for x in(-1,1) for z in(-1,1)],[(x*.006,z*.010,(QH,RD,GN)[z+1]) for x in(-1,1) for z in(-1,0,1)])]+[glyph('中',.022,RD,.12).rot('x',-90).at(0,.0203,0)]
    down=join([box(.026,.010,.034,'#f6f0e0',.002),box(.026,.011,.034,GN,.002).at(0,.010,0)]); [k.add(down.at(-.121+i*.027,j*.0212,-.06),'w') for i in range(10) for j in range(2)]; g=np.random.default_rng(6); [k.add(t([up[i%6]]).rot('y',g.uniform(-25,25)).at(-.105+.042*(i%6),0,.02+.045*(i//6)),'t' if i<6 else False) for i in range(11)]; [k.add(join([box(.026,.034,.010,'#f6f0e0',.002),box(.026,.034,.011,GN,.002).at(0,0,-.010)]+[cyl(.0035,.0006,(QH,RD,GN)[i%3],n=8,b=0,base=False).rot('x',90).at(0,.017+q*.009,.0054) for q in((0,) if i%2 else(-1,1))]).at(-.10+i*.027,0,.135),'s') for i in range(8)]
@bg('domino-line','多米诺骨牌','Dominoes','排成一列、正要倒下的骨牌')
def _(k): [k.add(join([box(.028,.055,.009,(WH,RD,YL,BL,GN)[i%5],.002)]+[box(.022,.0012,.0004,DK,0).at(0,.027,.0048)]+[cyl(.0024,.0004,DK,n=8,b=0,base=False).rot('x',90).at(x*.007,y,.0048) for x,y in((0,.040),(-1,.014),(1,.014))]).rot('x',max(0,48-14*i)).rot('y',90+i*6).at(-.20+i*.030,0,.05*math.sin(i*.35))) for i in range(14)]
@bg('jigsaw-puzzle','拼图','Jigsaw Puzzle','差一块就拼好的拼图')
def _(k):
    n=4;s=.05; g=np.random.default_rng(2); C=[['#8fd0f0']*4,['#8fd0f0','#fff2b0','#8fd0f0','#a8dcf4'],['#6fae5a','#7fbe6a','#6fae5a','#7fbe6a'],['#5f9e4a','#e87a8a','#5f9e4a','#6fae5a']]
    def pc(i,j,c):
        def E(sg): return [(-.5,0),(-.12,0),(-.17,.10*sg),(-.10,.20*sg),(.10,.20*sg),(.17,.10*sg),(.12,0)] if sg else [(-.5,0)]
        P=[]
        for q,(sg) in enumerate((0 if j==0 else (1 if (i+j)%2 else -1),0 if i==n-1 else (-1 if (i+j)%2 else 1),0 if j==n-1 else (1 if (i+j)%2 else -1),0 if i==0 else (-1 if (i+j)%2 else 1))):
            for x,y in E(sg): X,Y=x,-.5-y; [0]; a=q*PI/2; P.append((X*math.cos(a)-Y*math.sin(a),X*math.sin(a)+Y*math.cos(a)))
        return ext([(x*s*.985,y*s*.985) for x,y in P],.006,c,.0012).rot('x',-90)
    [k.add(pc(i,j,C[j][i]).at((i-1.5)*s,.003,(j-1.5)*s*-1 if 0 else (1.5-(n-1-j))*s*-1*-1),'p' if (i,j) in((0,0),(3,0),(0,3),(1,3)) else False) for i in range(n) for j in range(n) if (i,j)!=(3,3)]; k.add(pc(3,3,C[3][3]).rot('y',28).at(.155,.003,.10),'q')
@bg('token-pawns','棋子小人','Game Pawns','六色桌游棋子')
def _(k): [k.add(lathe([(.012,0),(.013,.003),(.010,.008),(.005,.020),(.004,.025),(.008,.029),(.0085,.035),(.005,.041),(0,.042)],c,16).at(-.045+.03*(i%4) if i<4 else -.03+.03*(i-4)+.015,0,.0 if i<4 else .03)) for i,c in enumerate((RD,BL,YL,GN,PU,WH))]
@bg('flying-chess-board','飞行棋','Aeroplane Chess','四色飞行棋盘')
def _(k):
    s=.026; n=15; k.add(box(n*s+.02,.012,n*s+.02,WH,.004)); C4=(RD,YL,BL,GN); sq=lambda i,j,c:k.add(box(s*.92,.0014,s*.92,c,0).at((i-7)*s,.012,(j-7)*s),False)
    for q,(sx,sz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): k.add(box(5.6*s,.0014,5.6*s,C4[q],0).at(sx*4.6*s,.012,sz*4.6*s),False); k.add(cyl(2.1*s,.0024,WH,n=26,b=0).at(sx*4.6*s,.012,sz*4.6*s),False); [k.add(join([cyl(.009,.010,C4[q],n=14,b=.002),box(.004,.004,.020,C4[q],.001).at(0,.010,0),box(.020,.003,.006,C4[q],.001).at(0,.010,.0),box(.008,.003,.004,C4[q],.001).at(0,.011,-.009)]).at(sx*4.6*s+a*s*.9,.0144,sz*4.6*s+b*s*.9),False) for a in(-1,1) for b in(-1,1)]
    P=[(i,j) for i in range(15) for j in range(15) if (6<=i<=8 or 6<=j<=8) and not(6<=i<=8 and 6<=j<=8)]
    for i,j in P: mid=i==7 or j==7; sq(i,j,(C4[1] if j<7 and i==7 else C4[3] if i==7 else C4[0] if i<7 else C4[2]) if mid and i not in(0,14) and j not in(0,14) else C4[(i+j)%4])
    [k.add(ext([(0,0),(1.5*s,1.5*s),(-1.5*s,1.5*s)],.0014,C4[q],0).rot('x',-90).rot('y',[90,0,-90,180][q]).at(0,.0127,0),False) for q in range(4)]
@bg('roulette-lucky-wheel','幸运大转盘','Prize Wheel','抽奖转盘，盘面可转',themes=('活动','玩具'))
def _(k):
    H=1.05;n=12; k.add(box(.60,.05,.40,WD,.01)); k.add(box(.09,H,.07,WD,.01).at(0,.04,-.06)); P=[cyl(.50,.03,WD,n=48,b=0,base=False).rot('x',90)]+[ext([(0,0)]+[(.48*math.cos(a),.48*math.sin(a)) for a in np.linspace(TAU*i/n,TAU*(i+1)/n,5)],.012,(RD,YL,CY,WH,PU,OR)[i%6],0).at(0,0,.018) for i in range(n)]+[sph(.014,GD,7,5).at(.48*math.cos(a),.48*math.sin(a),.03) for a in np.arange(n)*TAU/n]+[cyl(.06,.03,GD,n=20,base=False).rot('x',90).at(0,0,.03)]+[puff(starp(.045,.02),.012,DK if i%6==3 else WH,.5).at(.33*math.cos(TAU*(i+.5)/n),.33*math.sin(TAU*(i+.5)/n),.027) for i in range(n)]; k.part('Wheel',(0,H,0),join(P).at(0,H,0)); k.add(ext([(-.035,.08),(.035,.08),(0,-.05)][::-1],.03,RD,.006).at(0,H+.52,.03),False); k.add(box(.05,.16,.05,WD,.005).at(0,H+.50,-.03),False)
@bg('rubik-cube','魔方','Puzzle Cube','三阶魔方，拧开一层')
def _(k):
    s=.019; FC={(0,1):YL,(0,-1):WH,(1,1):BL,(1,-1):GN,(2,1):OR,(2,-1):RD}
    def cb(p):
        L=[box(s*.97,s*.97,s*.97,'#1c2028',.002,False)]
        for (ax,sg),c in FC.items():
            i={0:1,1:0,2:2}[ax]
            if p[i]==sg: b=box(s*.80,.0012,s*.80,c,0,False).at(0,s*.49,0); b=b.rot('x',180) if ax==0 and sg<0 else b; b=b.rot('z',-90*sg) if ax==1 else b; b=b.rot('x',90*sg) if ax==2 else b; L.append(b)
        return join(L).at(*(V(*p)*s))
    G=lambda y:join([cb((x,y,z)) for x in(-1,0,1) for z in(-1,0,1)]); k.add(join([G(-1),G(0)]).at(0,.0285,0)); k.add(G(1).rot('y',28).at(0,.0285,0))
@bg('playing-chips','筹码堆','Token Chips','彩色桌游筹码堆')
def _(k): [k.add(join([cyl(.019,.0032,c,n=20,b=.0005).at(0,j*.0034,0) for j in range(h)]+[box(.0015,.0033,.006,WH,0).at(0,j*.0034,.0187).rot('y',a*45+j*9).at(0,0,0) for j in range(h) for a in range(8)]+[torus(.012,.0008,WH,18,4).at(0,h*.0034,0)]).at(x,0,z)) for x,z,c,h in((0,0,RD,9),(.045,.005,BL,6),(.022,.040,GN,4),(-.040,.018,DK,7))]
# 文具
@st('stapler','订书机','Stapler','红色订书机')
def _(k): k.add(box(.036,.012,.15,DK,.004)); k.add(ext([(-.075,0),(.070,0),(.075,.012),(.03,.026),(-.06,.030),(-.075,.018)],.030,RD,.004).rot('y',-90).rot('x',-9).at(0,.022,0)); k.add(box(.018,.010,.14,SL,.001).rot('x',-9).at(0,.014,0),False); k.add(cyl(.010,.034,DK,n=12,base=False).rot('z',90).at(0,.020,-.066),False)
@st('scissors','剪刀','Scissors','蓝柄剪刀',origin='center')
def _(k): [k.add(join([ext([(-.004,-.01),(.012,-.01),(.010,.05),(0,.115),(-.004,.05)],.0025,SL,.0005),tube([(.004,-.01,0),(.016,-.035,0),(.030,-.050,0)],.0055,BL,7,8),torus(.021,.0055,BL,20,7).rot('x',90).sc(.85,1.25,1).at(.030,-.076,0)]).sc(s,1,1).at(0,0,s*.0016) if s>0 else join([ext([(-.012,-.01),(.004,-.01),(.004,.05),(0,.115),(-.010,.05)],.0025,SL,.0005),tube([(-.004,-.01,0),(-.016,-.035,0),(-.030,-.050,0)],.0055,BL,7,8),torus(.021,.0055,BL,20,7).rot('x',90).sc(.85,1.25,1).at(-.030,-.076,0)]).at(0,0,-.0016)) for s in(-1,1)]; k.add(cyl(.005,.009,GY,n=10,base=False).rot('x',90),False)
@st('ruler-triangle','尺子和三角板','Ruler and Set Square','直尺和三角板')
def _(k): k.add(box(.21,.003,.030,'#f5d76a',.0006).at(0,0,.05)); [k.add(box(.0006,.0004,.010 if i%5==0 else .006,DK,0).at(-.10+i*.0067,.003,.041),False) for i in range(31)]; k.add(join([ext(P,.003,'g#8fd0e8',0) for P in([(-.08,-.05),(.09,-.05),(.055,-.035),(-.065,-.035)],[(.09,-.05),(-.08,.07),(-.065,.045),(.055,-.035)],[(-.08,.07),(-.08,-.05),(-.065,-.035),(-.065,.045)])]).rot('x',-90).at(0,.0025,-.03))
@st('sticky-notes','便利贴','Sticky Notes','三色便利贴')
def _(k): [k.add(box(.075,.014,.075,c,.001).at(x,0,z)) for x,z,c in((-.045,0,'#ffe26a'),(.045,-.01,'#ff9ab8'),(0,.085,'#8fe0c0'))]; k.add(box(.074,.0008,.074,'#ffee9a',0).at(0,0,.037).rot('x',-14).at(-.045,.0142,-.037),False)
@st('clipboard','写字板','Clipboard','夹着表格的写字板')
def _(k): k.add(box(.23,.006,.32,'#a87848',.003)); k.add(box(.205,.003,.275,WH,.0005).at(0,.006,.012),False); k.add(box(.085,.012,.030,SL,.003).at(0,.006,-.138),False); k.add(tube([(-.03,.016,-.150),(-.02,.022,-.165),(.02,.022,-.165),(.03,.016,-.150)],.003,SL,6,10),False); [k.add(join([box(.010,.001,.010,GN if i<3 else GY,0).at(-.080,0,0),box(.13-.02*(i%3),.001,.004,GY,0).at(.0,0,0)]).at(0,.0092,-.085+i*.035),False) for i in range(6)]
@st('globe-pencil-sharpener','卷笔刀','Pencil Sharpener','卷笔刀和木屑')
def _(k): k.add(ext([(-.013,0),(.013,0),(.010,.022),(-.010,.022)],.028,RD,.002)); k.add(box(.016,.002,.024,SL,.0005).rot('z',0).at(0,.022,0),False); k.add(cyl(.005,.001,DK,n=12,base=False).rot('x',90).at(0,.011,.0145),False); k.add(join([cyl(.004,.10,YL,n=6,b=0,base=False).rot('x',90).at(0,.011,.085),lathe([(.004,0),(.0012,.014)],'#e8c79a',6).rot('x',-90).at(0,.011,.036)]),'p'); [k.add(tube([(.03+.006*i,.002,-.01+.012*i),(.036+.006*i,.008,-.004+.012*i),(.044+.006*i,.003,.0+.012*i)],.004,'#e8c79a',4,8,flat=.2),False) for i in range(3)]
@st('calculator','计算器','Calculator','桌面计算器')
def _(k): k.add(box(.10,.014,.15,'#3f4856',.005).rot('x',6).at(0,.006,0)); T=lambda m:m.at(0,.020,0).rot('x',6); k.add(T(box(.080,.002,.028,'e#b8dcae',.001).at(0,0,-.050)),False); [k.add(T(box(.015,.005,.014,OR if i==3 else (RD if (i,j)==(0,0) else WH),.002).at(-.030+i*.020,0,-.020+j*.020)),False) for i in range(4) for j in range(5)]
@st('desk-calendar','台历','Desk Calendar','三角台历')
def _(k): k.add(ext([(-.055,0),(.055,0),(0,.15)],.20,RD,.001).rot('y',90)); T=lambda m:m.rot('x',-20.1).at(0,0,.0575); k.add(T(box(.185,.125,.002,WH,0).at(0,.012,.0)),False); k.add(T(box(.185,.026,.003,BL,0).at(0,.112,.0)),False); [k.add(T(box(.014,.010,.003,RD if i in(0,6) else ('#c9cdd2' if (i+j)%3 else GY),0).at(-.075+i*.025,.018+j*.018,.0)),False) for i in range(7) for j in range(5)]; [k.add(torus(.008,.0012,SL,12,4).rot('z',90).at(-.08+i*.016,.150,0),False) for i in range(11)]
@st('eraser-tape','胶带座','Tape Dispenser','胶带座')
def _(k): k.add(ext([(-.07,0),(.07,0),(.075,.035),(.045,.020),(.015,.020),(-.010,.055),(-.050,.055),(-.07,.03)],.045,CY,.005)); k.add(cyl(.032,.020,'#f0e2b0',n=26,b=.002,base=False).rot('x',90).at(-.030,.056,0)); k.add(cyl(.016,.050,WH,n=18,base=False).rot('x',90).at(-.030,.056,0),False); k.add(box(.075,.001,.018,'#f0e2b0',0).rot('z',-26).at(.036,.060,0),False); k.add(box(.004,.012,.030,SL,0).at(.073,.030,0),False)
