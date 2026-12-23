from kit import *
from weapons import crystal,orient
from furniture import soft,flame,books
from plants import blob,flower,rk,GR,GL
def fa(*a,**k): return item(*a[:3],'props',a[3],**(dict(themes=('拾取物','奇幻'))|k))
IR,WH,RD,BL,YL,GN,PU='#4a515e','#f4f1ea','#c8433a','#3f78b0','#f2b93a','#4f9a56','#8a5ab0'
CT=dict(themes=('容器','奇幻'))
def barrel(r,h,c=WL,n=18,lid=True):
    f=lambda t:r*(.84+.16*math.sin(PI*t)); p=[(f(t),h*t) for t in np.linspace(0,1,9)]
    b=[lathe(p+[(f(1)*.90,h),(f(1)*.88,h*.965),(0,h*.965)],c,n)]
    b+=[lathe([(f(t0)+.004,h*t0),(f((t0+t1)/2)+.010,h*(t0+t1)/2),(f(t1)+.004,h*t1)],IR,n) for t0,t1 in((.06,.13),(.28,.34),(.66,.72),(.87,.94))]
    return join(b)
def staves(k,r,h,n=18): 
    f=lambda t:r*(.84+.16*math.sin(PI*t))+.001; [k.add(tube([(f(t),h*t,0) for t in np.linspace(.02,.98,7)],.0035,WD,4,8,cap=False).rot('y',360*(i+.5)/n),False) for i in range(n)]
def chest(k,op,c,m,gold=True):
    W,H,D=.72,.34,.46; k.add(box(W,H,D,c,.012)); [k.add(box(W+.006,.006,D+.006,WK,0,False).at(0,H*q,0),False) for q in(.35,.68)]
    [k.add(box(.06,H+.01,D+.022,m,.006).at(x,0,0),False) for x in(-.30,.30)]; k.add(box(W+.02,.04,D+.022,m,.006).at(0,H-.03,0),False); k.add(box(W+.02,.035,D+.022,m,.006),False)
    R=D/2; p=[(R*math.cos(t),R*.72*math.sin(t)) for t in np.linspace(0,PI,13)]; lid=ext(p,W,c,.01).rot('y',90); bands=[ext([(x*1.04,y*1.05) for x,y in p],.06,m,.005).rot('y',90).at(x,0,0) for x in(-.30,.30)]; rim=box(W+.02,.035,D+.022,m,.006); lock=join([box(.11,.12,.03,GD,.01).at(0,-.07,R+.012),cyl(.014,.01,WK,n=10,base=False).rot('x',90).at(0,-.005,R+.030),box(.010,.03,.01,WK,0,False).at(0,-.022,R+.030)])
    T=(lambda q:q.at(0,0,R).rot('x',-62).at(0,H+.005,-R)) if op else (lambda q:q.at(0,H+.005,0))
    k.add(T(join([lid,rim]+bands)),'lid'); k.add(T(lock),False)
    if op:
        k.add(T(box(W-.06,.004,D-.06,WK,0,False).at(0,-.004,0)),False); k.add(blob(.30,GD,4,(1.1,.30,.68),.05,3,2).at(0,H-.02,0),False); g=np.random.default_rng(3)
        [k.add(coin1(.032).rot('x',g.uniform(-70,70)).rot('z',g.uniform(-50,50)).rot('y',g.uniform(0,360)).at(g.uniform(-.27,.27),H+.055+g.uniform(0,.03),g.uniform(-.15,.15)),False) for _ in range(26)]
        [k.add(gem(.04,col).rot('z',a).at(x,H+.09,z),False) for x,z,col,a in((-.16,.08,'#e0405a',25),(.13,.03,'#3fa0e0',-30),(.02,.12,'#45c07a',10))]
def coin(r=.05,c=GD): return join([cyl(r,r*.22,c,n=24,b=r*.04,base=False),torus(r*.82,r*.055,GO,24,5).at(0,r*.11,0),torus(r*.82,r*.055,GO,24,5).at(0,-r*.11,0)])
def coin1(r=.05): return join([cyl(r,r*.22,GD,n=16,b=0,base=False),cyl(r*.72,r*.26,GO,n=12,b=0,base=False)])
def gem(r,c,n=8): return join([lathe([(0,-r*1.0),(r,r*.25),(r*.62,r*.62),(0,r*.62)],c,n,[tone(c,-.12),tone(c,.12),tone(c,.35)])])
def starp(R,r,n=5,a0=PI/2): return [((R if i%2==0 else r)*math.cos(a0+PI*i/n),(R if i%2==0 else r)*math.sin(a0+PI*i/n)) for i in range(2*n)]
def heartp(s=1,n=28):
    t=np.linspace(0,TAU,n,endpoint=False); return [(s*16*math.sin(a)**3/17,s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17) for a in t][::-1]
def puff(poly,d,c,k=.72):
    """有厚度、边缘圆润的图标体"""
    P=np.array(poly);C=P.mean(0);v=[];f=[];cc=[];n=len(P);L=[(k,-1),(.93,-.72),(1,0),(.93,.72),(k,1)]
    for s,z in L: v+=[(*(C+(p-C)*s),z*d/2) for p in P]
    for i in range(4):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; f.append((a,b,b+n,a+n));cc.append(c)
    a=len(v);v+=[(*C,-d/2*1.05),(*C,d/2*1.05)]
    for j in range(n): f+=[(a,(j+1)%n,j),(a+1,4*n+j,4*n+(j+1)%n)];cc+=[c,tone(c,.12)]
    return M(v,f,cc)
@fa('treasure-chest','宝箱（关）','Treasure Chest (Closed)','合上的木宝箱',**CT)
def _(k): chest(k,0,WL,GD)
@fa('treasure-chest-open','宝箱（开）','Treasure Chest (Open)','打开的宝箱，装满金币和宝石',**CT)
def _(k): chest(k,1,WL,GD)
@fa('iron-chest','铁皮宝箱','Iron Chest','深色铁边宝箱',**CT)
def _(k): chest(k,0,'#5c6675','#363c47')
@fa('barrel','木桶','Barrel','带铁箍的木桶',**CT)
def _(k): k.add(barrel(.32,.88)); staves(k,.32,.88)
@fa('barrel-water','水桶（盛水）','Water Barrel','敞口木桶，装满水',**CT)
def _(k): k.add(barrel(.32,.80)); staves(k,.32,.80); k.add(cyl(.235,.012,'#6cbcd8',n=18,b=0).at(0,.772,0),False)
@fa('barrel-tap','酒桶','Wine Barrel','横放在木架上的酒桶，带龙头',**CT)
def _(k): b=barrel(.34,.95); k.add(b.at(0,-.475,0).rot('x',90).at(0,.52,0)); [k.add(ext([(-.36,0),(.36,0),(.33,.24),(.20,.24),(0,.17),(-.20,.24),(-.33,.24)],.07,WD,.01).at(0,0,z)) for z in(-.26,.26)]; k.add(join([cyl(.022,.12,GD,n=10,base=False).rot('x',90),cyl(.014,.07,GD,n=8,base=False).at(0,-.03,.045),box(.07,.014,.018,GD,.004).at(0,.02,.02)]).at(0,.36,.50),False)
@fa('explosive-barrel','炸药桶','Explosive Barrel','红色火药桶，带危险标记和引线',themes=('容器','机关'))
def _(k):
    k.add(barrel(.30,.80,RD)); staves(k,.30,.80); k.add(ext(starp(.105,.055,8),.02,YL,.002).at(0,.40,.303),False); k.add(ext([(0,.05),(-.02,.0),(.0,-.045),(.02,0)],.03,RD,.0).at(0,.40,.306),False); k.add(tube([(0,.77,0),(.03,.86,.02),(.09,.89,.05),(.12,.96,.03)],.010,'#d9c49a',6,14),False); k.add(sph(.022,'e#ffb02e',8,6).at(.12,.97,.03),False)
@fa('oil-drum','铁油桶','Oil Drum','蓝色工业铁桶',themes=('容器','城市'))
def _(k): c=BL; k.add(lathe([(.285,0),(.29,.02),(.28,.04),(.28,.28),(.295,.295),(.28,.31),(.28,.57),(.295,.585),(.28,.60),(.28,.84),(.29,.86),(.285,.88),(.265,.88),(.265,.862),(0,.862)],c,28)); k.add(cyl(.035,.02,IR,n=12).at(.15,.86,0),False); k.add(cyl(.02,.02,IR,n=10).at(-.17,.86,0),False); k.add(ext([(0,.09),(-.09,-.06),(.09,-.06)],.012,YL,.002).at(0,.44,.283),False); k.add(box(.016,.06,.012,'#23272f',0,False).at(0,.455,.286),False); k.add(box(.016,.016,.012,'#23272f',0,False).at(0,.405,.286),False)
@fa('wooden-crate','木箱','Wooden Crate','带斜撑的木货箱',**CT)
def _(k): crate(k,.70)
def crate(k,s,c=WL,m=None):
    k.add(box(s*.94,s*.94,s*.94,c,.004).at(0,s*.03,0),'c'); m=m or tone(c,-.16); w=s*.13
    for a in range(4): R=lambda q:q.at(0,s/2,s*.485).rot('y',a*90).at(0,0,0); [k.add(R(box(s,w,.03,m,.006,False).at(0,y*(s-w)/2,0)),'c' if a%2==0 else False) for y in(-1,1)]; [k.add(R(box(w,s-2*w,.028,m,.006,False).at(x*(s-w)/2,0,0)),False) for x in(-1,1)]; k.add(R(box(s*1.02,w*.9,.022,tone(m,.06),.004,False).rot('z',45)),False); [k.add(R(box(s*.75,.005,.006,WK,0,False).at(0,y*s*.13,-.013)),False) for y in(-1.5,-.5,.5,1.5)]
    [k.add(box(s,.03,w,m,.006).at(0,s-.022,z*(s-w)/2),False) for z in(-1,1)]; [k.add(box(w,.028,s-2*w,m,.006).at(x*(s-w)/2,s-.022,0),False) for x in(-1,1)]
@fa('crate-stack','木箱堆','Crate Stack','三个大小不一的木箱',**CT)
def _(k):
    for s,x,y,z,a in((.62,-.34,0,0,4),(.54,.34,0,.03,-9),(.46,-.12,.62,.02,16)): q=Item(); crate(q,s); [k.add(m.rot('y',a).at(x,y,z),False) for m in q.p]; k.add(box(s,s,s,WL,0).rot('y',a).at(x,y,z).sc(1,1,1),f'{x}')
@fa('open-crate','敞口木箱','Open Crate','装着苹果和稻草的木条箱',**CT)
def _(k):
    W,H,D=.62,.34,.42; [k.add(box(W,.095,.018,WL,.004).at(0,.01+i*.115,s*D/2),'c') for i in range(3) for s in(-1,1)]; [k.add(box(.018,.095,D,WL,.004).at(s*W/2,.01+i*.115,0),'c') for i in range(3) for s in(-1,1)]; [k.add(box(.035,H+.02,.035,WD,.005).at(sx*(W/2-.03),0,sz*(D/2-.03)),False) for sx in(-1,1) for sz in(-1,1)]; k.add(box(W-.03,.20,D-.03,'#dcb95e',.02),False); g=np.random.default_rng(2)
    [k.add(join([lathe([(0,-.045),(.03,-.045),(.052,-.01),(.048,.025),(.025,.042),(0,.032)],('#d8382f','#d8382f','#8ab83f')[i%3],14),cyl(.004,.03,WD,n=5,b=0).at(0,.030,0)]).rot('x',g.uniform(-30,30)).rot('z',g.uniform(-30,30)).at(-.21+.14*(i%4)+g.uniform(-.01,.01),.25+.06*(i//8),-.12+.12*((i//4)%3)),False) for i in range(12)]
@fa('sack','麻袋','Sack','扎口的麻袋',**CT)
def _(k): c='#c9a872'; k.add(lathe([(.17,0),(.25,.05),(.27,.20),(.22,.38),(.10,.48),(.065,.51),(.10,.56),(.13,.62),(.10,.60),(0,.55)],c,18).warp(lambda v:v*np.c_[1+.05*np.sin(5*np.arctan2(v[:,0],v[:,2])+v[:,1]*6),np.ones(len(v)),1+.05*np.cos(4*np.arctan2(v[:,0],v[:,2]))])); k.add(torus(.070,.013,WD,16,6).at(0,.51,0),False); k.add(box(.12,.11,.01,tone(c,.18),.002,False).rot('x',-8).at(.03,.20,.268),False)
@fa('sack-grain','粮食袋','Grain Sack','敞口布袋，装满麦粒',**CT)
def _(k): c='#d8bf90'; k.add(lathe([(.18,0),(.25,.05),(.26,.24),(.23,.40),(.25,.44),(.265,.41),(.255,.37)],c,20)); k.add(blob(.215,YL,2,(1,.40,1),.03,6,2).at(0,.40,0),False); [k.add(sph(.012,tone(YL,.2),6,4,(1,.7,1.6)).rot('y',i*50).at(.18*math.sin(i*2.4)*math.sqrt(i/26),.485-.05*(i/26),.18*math.cos(i*2.4)*math.sqrt(i/26)),False) for i in range(26)]
@fa('clay-pot','陶罐','Clay Pot','双耳陶罐',**CT)
def _(k): c='#c0704a'; k.add(lathe([(.10,0),(.12,.02),(.21,.18),(.20,.32),(.11,.43),(.10,.47),(.135,.51),(.115,.51),(.08,.46),(.08,.30),(0,.28)],c,24,[c]*3+['#e8c79a',c,c,c,c,WK,WK])); [k.add(tube([(s*.115,.46,0),(s*.20,.46,0),(s*.23,.39,0),(s*.19,.32,0)],.016,c,8,14),False) for s in(-1,1)]
@fa('clay-jar','封口坛子','Sealed Jar','红布封口的酒坛',themes=('容器','古风'))
def _(k): c='#6a4a3a'; k.add(lathe([(.13,0),(.20,.08),(.23,.20),(.19,.33),(.12,.38),(0,.38)],c,24)); k.add(lathe([(.17,.345),(.155,.36),(.125,.385),(.13,.43),(.08,.47),(0,.475)],RD,22)); k.add(torus(.130,.010,GD,20,6).at(0,.385,0),False); k.add(ext([(.10,0),(0,.10),(-.10,0),(0,-.10)],.008,'#d8463c',.001).rot('x',-3).at(0,.20,.228),False); k.add(ext([(.03,.03),(-.03,.03),(-.03,-.03),(.03,-.03)],.014,GD,.001).rot('x',-3).at(0,.20,.228),False)
PT=dict(themes=('拾取物','奇幻'))
def bottle(k,prof,c,n=20,h=0,cork=.014,fill=.6,glow=False):
    """半透明玻璃瓶 + 里面的液体 + 木塞；prof 由下到上"""
    P=np.array(prof); top=P[-1]; ym=P[-1][1]*fill; X=np.linspace(0,1,30); r=np.interp(np.linspace(0,ym,12),P[:,1],P[:,0]) if (np.diff(P[:,1])>=0).all() else None
    ys=np.linspace(.004,ym,12); k.add(lathe([(0,.004)]+[(max(.002,np.interp(y,P[:,1],P[:,0])-.004),y) for y in ys]+[(0,ym)],('e' if glow else '')+c,n),False); k.add(lathe([(0,0)]+[tuple(p) for p in prof]+[(prof[-1][0]*.8,prof[-1][1]),(prof[-1][0]*.8,prof[-1][1]*.9)],'g#dff2f6',n)); k.add(cyl(top[0]*.86,.035,WL,n=12,b=.003).at(0,top[1]-.014,0),False); k.add(torus(top[0]*1.04,.0035,'#e6f4f8',n,6).at(0,top[1],0),False)
for id,zh,en,c,pr,g in (('potion-health','生命药水','Health Potion','#e0324a',[(.045,0),(.062,.02),(.068,.055),(.055,.09),(.024,.115),(.022,.15),(.030,.158)],0),('potion-mana','魔法药水','Mana Potion','#3f7ff0',[(.050,0),(.052,.01),(.020,.10),(.018,.145),(.026,.152)],0),('potion-stamina','体力药水','Stamina Potion','#4fc05a',[(.036,0),(.040,.008),(.040,.10),(.020,.12),(.019,.145),(.026,.152)],0),('potion-poison','毒药','Poison Vial','#9a4fd0',[(.03,0),(.055,.03),(.04,.065),(.05,.09),(.022,.115),(.020,.145),(.028,.152)],1),('elixir-large','大瓶灵药','Grand Elixir','#ffb53a',[(.06,0),(.085,.03),(.095,.08),(.075,.13),(.032,.165),(.028,.215),(.040,.225)],1)):
    @fa(id,zh,en,f'{zh}，半透明玻璃瓶',**PT)
    def _(k,c=c,pr=pr,g=g,id=id):
        bottle(k,pr,c,glow=g)
        if id=='potion-health': k.add(puff(heartp(.022),.008,WH).at(0,.052,.068),False)
        if id=='potion-poison': k.add(join([sph(.013,WH,10,7).at(0,.006,0),box(.014,.012,.012,WH,.002,False).at(0,-.008,0)]+[sph(.0042,'#23272f',6,5).at(s*.005,.006,.011) for s in(-1,1)]).at(0,.034,.056),False)
        if id=='potion-mana': k.add(box(.05,.03,.004,'#f0e2c0',.001,False).rot('x',-19).at(0,.045,.042),False); k.add(ext(starp(.011,.005),.004,YL,0).rot('x',-19).at(0,.045,.045),False)
        if id=='elixir-large': [k.add(torus(r,.004,GD,24,6).at(0,y,0),False) for y,r in((.03,.087),(.13,.077),(.17,.034))]
        if id=='potion-stamina': k.add(ext([(.006,.022),(-.012,-.002),(-.001,-.002),(-.006,-.022),(.012,.002),(.001,.002)],.004,WH,0).at(0,.05,.041),False)
@fa('coin','金币','Gold Coin','单枚金币，中间是星星',origin='center',**PT)
def _(k): k.add(coin(.05).rot('x',90)); [k.add(ext(starp(.024,.011),.004,GO,.0005).at(0,0,s*.0068),False) for s in(-1,1)]
@fa('coin-stack','金币堆','Coin Pile','叠起来的几摞金币',**PT)
def _(k):
    g=np.random.default_rng(5)
    for i,(x,z,n) in enumerate(((0,0,9),(.095,.03,6),(-.06,.085,4),(-.09,-.03,7),(.05,-.09,3),(.045,.11,2))): k.add(join([coin1(.045).at(x+g.uniform(-.004,.004),.005+j*.0102,z+g.uniform(-.004,.004)) for j in range(n)]),f'{i}')
    [k.add(coin1(.045).rot('x',a).rot('y',b).at(x,y,z),False) for x,y,z,a,b in((.16,.016,.08,18,30),(-.16,.005,.09,0,0),(.0,.03,.17,-35,10))]
@fa('coin-pouch','钱袋','Coin Pouch','装满金币的皮钱袋',**PT)
def _(k): c='#9a6238'; k.add(lathe([(.05,0),(.095,.02),(.11,.065),(.085,.115),(.042,.145),(.040,.155),(.065,.185),(.058,.180),(.03,.155),(0,.15)],c,20).warp(lambda v:v*np.c_[1+.05*np.sin(7*np.arctan2(v[:,0],v[:,2])),np.ones(len(v)),1+.05*np.sin(7*np.arctan2(v[:,0],v[:,2]))])); k.add(torus(.042,.006,GD,18,6).at(0,.148,0),False); [k.add(tube([(0,.148,.043),(s*.03,.135,.075),(s*.028,.10,.105)],.0035,GD,5,8),False) for s in(-1,1)]; k.add(coin(.024).rot('x',82).at(0,.066,.112),False); [k.add(coin(.028).rot('x',a).at(x,.007+y,z),False) for x,y,z,a in((.13,0,.03,0),(.11,.01,.075,20),(-.12,0,.06,0))]
for id,zh,en,c,n in(('gem-ruby','红宝石','Ruby','#e0304e',8),('gem-sapphire','蓝宝石','Sapphire','#2f7fe0',6),('gem-emerald','绿宝石','Emerald','#2fb468',4),('gem-amethyst','紫水晶','Amethyst','#9a56d8',5),('gem-topaz','黄宝石','Topaz','#f5b52e',10)):
    @fa(id,zh,en,f'切面{zh}拾取物',origin='center',**PT)
    def _(k,c=c,n=n):
        if n==4: k.add(join([lathe([(0,-.05),(.030,-.045),(.045,-.02),(.045,.02),(.030,.045),(0,.05)],c,8,[tone(c,.25),tone(c,-.1),c,tone(c,.18),tone(c,.4)]).sc(.85,1.35,.55)]))
        elif n==5: k.add(lathe([(0,-.07),(.032,-.03),(.036,.03),(0,.085)],c,6,[tone(c,-.12),c,tone(c,.28)]))
        else: k.add(gem(.055,c,n))
@fa('gem-pile','宝石堆','Gem Pile','几颗彩色宝石',**PT)
def _(k): [k.add(gem(r,c,n).rot('z',a).rot('x',b).at(x,r*.62+y,z)) for x,y,z,r,c,n,a,b in((0,0,0,.055,'#e0304e',8,160,10),(.10,0,.02,.045,'#2f7fe0',6,-60,30),(-.09,0,.03,.045,'#2fb468',8,60,-20),(.02,0,.10,.040,'#f5b52e',8,180,0),(.03,0,-.10,.048,'#9a56d8',6,40,40),(.02,.065,.02,.036,'#4fd0d8',8,20,20))]
@fa('mana-crystal','魔力水晶','Mana Crystal','发光的蓝色水晶簇',**PT)
def _(k): rk(k,[(0,0,.10,1.2,.45,1)],s0=2); [k.add(lathe([(r*.85,0),(r,h*.70),(0,h)],'e'+c,6).rot('x',a).rot('y',b).at(x,.03,z),False) for r,h,x,z,a,b,c in((.032,.26,0,0,0,0,'#7fd0ff'),(.024,.18,.04,.01,24,80,'#5cb4ff'),(.022,.16,-.035,.02,22,-60,'#a6e0ff'),(.018,.12,.01,.05,34,10,'#5cb4ff'),(.018,.13,-.01,-.04,30,190,'#7fd0ff'))]; k.add(cyl(.09,.24,WH,n=8,r2=.02),'c') if 0 else None
@fa('heart-pickup','爱心','Heart Pickup','生命值拾取物',origin='center',**PT)
def _(k): k.add(puff(heartp(.13),.10,'#ea3a52')); k.add(sph(.024,'#ffb0ba',10,7,(1,.7,.4)).rot('z',35).at(-.062,.068,.047),False)
@fa('star-pickup','星星','Star Pickup','圆润的金色星星',origin='center',**PT)
def _(k): k.add(puff(starp(.15,.078),.08,GD,.55)); k.add(ext(starp(.062,.032),.094,'#ffdc7a',.004),False)
@fa('lightning-pickup','闪电','Energy Bolt','能量拾取物',origin='center',**PT)
def _(k): k.add(ext([(.035,.15),(-.075,-.015),(-.012,-.015),(-.035,-.15),(.075,.025),(.012,.025)],.045,YL,.008))
@fa('shield-pickup','护盾图标','Shield Pickup','护甲拾取物',origin='center',**PT)
def _(k): p=[(-.10,.11),(0,.13),(.10,.11),(.10,.0),(.07,-.075),(0,-.13),(-.07,-.075),(-.10,0)][::-1]; k.add(ext(p,.035,SD,.006)); k.add(ext([(x*.82,y*.82) for x,y in p],.045,BL,.004),False); k.add(box(.022,.17,.052,WH,.003,False),False); k.add(box(.13,.022,.052,WH,.003,False).at(0,.025,0),False)
@fa('exp-orb','经验球','Experience Orb','发光经验球，外圈光环',origin='center',**PT)
def _(k): k.add(sph(.05,'e#a6f06a',18,12)); k.add(sph(.075,'g#c8ffa0',18,12),False); [k.add(torus(.095,.0045,'e#d8ffb0',32,6).rot('x',a).rot('z',b),False) for a,b in((20,15),(-60,30))]
def keyb(c,s=1,n=2): return join([torus(.030,.0075,c,22,8).rot('x',90).at(0,.085,0),cyl(.0075,.13,c,n=10,b=.002).at(0,-.075,0),lathe([(.0075,0),(.013,.006),(.0075,.012)],c,12).at(0,.040,0),lathe([(.0075,0),(.012,.005),(.0075,.010)],c,12).at(0,.022,0)]+[box(.026,.013,.010,c,.002).at(.016,-.072+i*.022,0) for i in range(n)])
@fa('key-gold','金钥匙','Golden Key','金色古典钥匙',origin='center',**PT)
def _(k): k.add(keyb(GD)); k.add(gem(.013,'#e0304e',8).rot('x',90).at(0,.085,0),False); k.add(box(.012,.016,.006,GO,.001,False).at(0,.105,0),False) if 0 else None
@fa('key-iron','铁钥匙','Iron Key','普通铁钥匙',origin='center',**PT)
def _(k): k.add(keyb('#7d8794',n=3))
@fa('key-ring','钥匙串','Key Ring','大铁环上挂着三把钥匙',origin='center',**PT)
def _(k): k.add(torus(.075,.006,IR,30,8).rot('x',90).at(0,.09,0),False); [k.add(keyb(c,n=2).at(0,-.115,0).rot('y',a*.8).rot('z',a).at(.075*math.sin(math.radians(a*.55)),.012,z),f'{a}') for a,c,z in((-26,'#7d8794',.006),(0,GD,0),(26,'#b5703a',-.006))]
@fa('padlock','挂锁','Padlock','黄铜挂锁',themes=('道具',))
def _(k): k.add(box(.09,.075,.032,GD,.010)); k.add(tube([(-.028,.07,0),(-.028,.105,0),(0,.132,0),(.028,.105,0),(.028,.07,0)],.0075,SL,10,20),False); k.add(cyl(.010,.006,'#3a2d20',n=12,base=False).rot('x',90).at(0,.044,.016),False); k.add(ext([(-.004,0),(.004,0),(.007,-.018),(-.007,-.018)],.006,'#3a2d20',0).at(0,.042,.016),False)
@fa('scroll','卷轴','Scroll','系着红绳的羊皮卷',**PT)
def _(k): c='#ecdcb4'; k.add(cyl(.026,.26,c,n=18,base=False).rot('z',90).at(0,.030,0)); [k.add(join([cyl(.020,.012,WD,n=14,base=False),lathe([(.011,0),(.016,.012),(0,.030)],WD,12)]).rot('z',-90*s).at(s*.136,.030,0),False) for s in(-1,1)]; k.add(torus(.0275,.005,RD,20,6).rot('z',90).at(0,.030,0),False); k.add(cyl(.016,.007,'#b52f2a',n=12,base=False).rot('x',62).at(0,.045,.024),False)
@fa('scroll-open','展开的卷轴','Open Scroll','摊开的羊皮纸，写着字',**PT)
def _(k): c='#ecdcb4'; k.add(box(.24,.004,.30,c,.001).at(0,.004,0)); [k.add(cyl(.018,.25,tone(c,-.06),n=16,base=False).rot('z',90).at(0,.018,s*.155),'r') for s in(-1,1)]; [k.add(cyl(.009,.30,WD,n=10,base=False).rot('z',90).at(0,.018,s*.155),False) for s in(-1,1)]; [k.add(box(.17-.05*(i%3==2),.001,.006,'#6a5236',0).at(-.025*(i%3==2),.0085,-.10+i*.024),False) for i in range(8)]; k.add(cyl(.018,.006,RD,n=12).at(.075,.007,.105),False)
@fa('treasure-map','藏宝图','Treasure Map','画着路线和红叉的藏宝图',themes=('拾取物','海盗'))
def _(k):
    c='#e6cf9c'; g=np.random.default_rng(1); P=[(x,-.13+g.uniform(-.005,.005)) for x in np.linspace(-.18,.18,8)]+[(.18+g.uniform(-.005,.005),z) for z in np.linspace(-.09,.09,5)]+[(x,.13+g.uniform(-.005,.005)) for x in np.linspace(.18,-.18,8)]+[(-.18+g.uniform(-.005,.005),z) for z in np.linspace(.09,-.09,5)]; F=lambda v:v+np.c_[0*v[:,0],.010*np.sin(v[:,0]*17+1)+.012,0*v[:,0]]
    v=[];n,m=14,8; T=lambda q:q.warp(F); 
    gx=np.linspace(-.18,.18,n+1);gz=np.linspace(-.13,.13,m+1); vv=[(x*(1+.02*math.sin(i*2.1+j)),0,z*(1+.03*math.sin(j*1.7+i*1.3))) for i,x in enumerate(gx) for j,z in enumerate(gz)]; b=len(vv);vv+=[(x,-.003,z) for x,y,z in vv];f=[];cc=[]
    for i in range(n):
        for j in range(m): a=i*(m+1)+j;q=(a,a+1,a+m+2,a+m+1);e=i in(0,n-1) or j in(0,m-1); f+=[q,tuple(x+b for x in q[::-1])];cc+=[tone(c,-.10) if e else c,tone(c,-.2)]
    k.add(T(M(vv,f,cc)),None); k.add(T(ext([(-.12,-.06),(-.03,-.085),(.06,-.07),(.12,-.02),(.11,.05),(.03,.075),(-.05,.06),(-.13,.02)],.002,'#c9b070',0).rot('x',-90).at(0,.002,0)),False); [k.add(T(box(.016,.002,.005,'#6a4a30',0).rot('y',a).at(x,.004,z)),False) for x,z,a in((-.10,.01,-30),(-.075,.0,-10),(-.045,.0,10),(-.015,.008,20),(.012,.0,-40),(.030,-.018,-50))]; [k.add(T(box(.038,.003,.009,RD,0).rot('y',a).at(.065,.004,-.032)),False) for a in(45,-45)]; [k.add(T(ext([(-.012,0),(.012,0),(0,.022)],.002,'#7a8a52',0).rot('x',-90).at(x,.004,z)),False) for x,z in((-.07,.04),(-.05,.045),(-.03,-.05))]
@fa('spellbook','魔法书','Spellbook','镶宝石的厚魔法书',**PT)
def _(k): c='#5a3a8a'; k.add(box(.20,.012,.27,c,.004)); k.add(box(.20,.012,.27,c,.004).at(0,.055,0)); k.add(box(.185,.045,.25,'#f0e6cc',.002).at(.004,.011,0),False); k.add(tube([(-.10,.006,0),(-.112,.033,0),(-.10,.061,0)],.004,c,6) if 0 else box(.014,.067,.27,c,.006).at(-.098,0,0),False); [k.add(box(.04,.015,.04,GD,.003).at(sx*.082,y,sz*.117),False) for sx in(-1,1) for sz in(-1,1) for y in(-.0015,.0545)]; k.add(torus(.045,.004,GD,28,6).at(0,.067,0),False); k.add(gem(.022,'#4fd0ff').at(0,.066,0),False); k.add(box(.03,.07,.05,GD,.004).at(.095,-.0015,0),False); [k.add(box(.018,.069,.012,GD,.003).at(-.098,-.001,z),False) for z in(-.09,0,.09)]
@fa('open-book','摊开的书','Open Book','翻开的旧书',themes=('道具','日常'))
def _(k):
    k.add(box(.36,.008,.25,'#8a3f35',.003)); X=np.linspace(0,.165,9)
    for s in(-1,1):
        h=lambda x:.010+.026*math.sin(PI*min(1,x/.165*.92+.08))**.7; p=[(0,.008)]+[(.165,.008)]+[(x,h(x)) for x in X[::-1]]; k.add(ext([(s*x,y) for x,y in p][::s],.235,'#f4ead2',.0),False); [k.add(box(.115-.03*(i%4==3),.001,.004,'#a08a6a',0,False).rot('z',-s*0).at(s*.085,h(.085)+.0005,-.085+i*.021),False) for i in range(9)]
    k.add(ext([(-.006,0),(.006,0),(.006,.30),(0,.288),(-.006,.30)],.002,RD,0).rot('x',90).at(.0,.018,-.13),False)
@fa('magic-orb','水晶球','Crystal Ball','占卜水晶球，金色底座',**PT)
def _(k): k.add(lathe([(.075,0),(.075,.012),(.05,.025),(.045,.04),(.065,.062)],GD,20)); [k.add(sph(.012,GO,8,6).rot('y',a).at(.068*math.sin(math.radians(a)),.010,.068*math.cos(math.radians(a))),False) for a in(45,135,225,315)]; k.add(sph(.095,'g#c4b0f0',24,16).at(0,.145,0)); k.add(blob(.05,'e#a878ff',3,(1,1,1),.35,2.2,2).at(0,.145,0),False); [k.add(ext(starp(.010,.004,4),.004,'e#ffffff',0).at(x,.145+y,z),False) for x,y,z in((.05,.03,.04),(-.045,-.02,.05),(.01,.06,.02))]
@fa('ring-ruby','宝石戒指','Ruby Ring','镶红宝石的金戒指，放大比例便于拾取',**PT)
def _(k): k.add(torus(.045,.007,GD,28,8).rot('x',90).at(0,.052,0)); k.add(lathe([(.010,0),(.020,.012),(.017,.012)],GD,8).at(0,.098,0),False); k.add(gem(.022,'#e0304e').at(0,.121,0),'g')
@fa('amulet','护身符','Amulet','金链蓝宝石护身符',origin='center',**PT)
def _(k): [k.add(sph(.0065,GD,7,5).at(.075*math.sin(a),.085+.095*math.cos(a)-.0,0),False) for a in np.linspace(-PI*.93,PI*.93,44)]; k.add(cyl(.042,.012,GD,n=24,base=False).rot('x',90).at(0,-.05,0)); k.add(torus(.036,.005,GO,24,6).rot('x',90).at(0,-.05,.006),False); k.add(gem(.022,'#2f7fe0').rot('x',90).at(0,-.05,.005),False)
@fa('crown-gold','国王王冠','King\'s Crown','金色王冠，红色内衬',**PT)
def _(k):
    n=48;v=[];f=[];cc=[]; h=lambda i:.055+.060*max(0,1-abs(((i%6)-3)/3)*1.0)**1.0 if 1 else 0
    for r in(.096,.090):
        for y in(0,1): v+=[((r+.010*y)*math.sin(TAU*i/n),(h(i) if y else 0),(r+.010*y)*math.cos(TAU*i/n)) for i in range(n)]
    for i in range(n): j=(i+1)%n; f+=[(i,j,n+j,n+i),(3*n+i,3*n+j,2*n+j,2*n+i),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j)];cc+=[GD,GO,GD,GD]
    k.add(M(v,f,cc)); k.add(torus(.097,.006,GO,40,6).at(0,.008,0),False); k.add(torus(.098,.004,GO,40,6).at(0,.042,0),False); [k.add(sph(.010,(RD,'#ffffff')[i%2],8,6).rot('y',45*i).at(.106*math.sin(TAU*(i+.5)/8),.120,.106*math.cos(TAU*(i+.5)/8)),False) for i in range(8)]; [k.add(gem(.011,('#e0304e','#2f7fe0','#2fb468')[i%3],8).rot('x',90).at(0,.025,.097).rot('y',45*i),False) for i in range(8)]; k.add(blob(.082,'#b52f3a',3,(1,.55,1),.05,3,2).at(0,.045,0),False)
@fa('trophy-cup','冠军奖杯','Champion Trophy','金色双耳冠军奖杯',themes=('道具','运动'))
def _(k): k.add(box(.13,.05,.13,WK,.006)); k.add(box(.07,.024,.004,GD,.001,False).at(0,.025,.066),False); k.add(lathe([(.045,.05),(.045,.058),(.016,.075),(.013,.115),(.022,.125),(.035,.135),(.070,.185),(.080,.255),(.084,.260),(.076,.260),(.066,.19),(0,.15)],GD,26)); [k.add(tube([(s*.076,.240,0),(s*.115,.245,0),(s*.115,.205,0),(s*.070,.180,0)],.006,GD,8,16),False) for s in(-1,1)]; k.add(ext(starp(.026,.012),.008,GO,.001).rot('x',-8).at(0,.215,.076),False)
@fa('medal','奖牌','Medal','蓝白绶带金牌',origin='center',themes=('道具','运动'))
def _(k): k.add(coin(.045).rot('x',90).at(0,-.05,0)); k.add(ext(starp(.022,.010),.013,GO,.001).at(0,-.05,0),False); [k.add(box(.030,.12,.003,c,0,False).rot('z',s*18).at(s*.018,.048,s*.002),False) for s,c in((-1,BL),(1,BL))]; [k.add(box(.010,.12,.004,WH,0,False).rot('z',s*18).at(s*.018,.048,s*.0021),False) for s in(-1,1)]; k.add(torus(.009,.0025,GO,14,6).rot('x',90).at(0,-.002,0),False)
@fa('backpack','双肩包','Backpack','带卷毯的冒险背包',themes=('道具','户外'))
def _(k): c='#9a6a42'; k.add(soft(.34,.42,.18,c)); k.add(soft(.26,.18,.09,tone(c,-.12)).at(0,.04,.115)); k.add(soft(.36,.14,.22,tone(c,-.2)).at(0,.30,.005),False); [k.add(box(.028,.17,.012,GD if 0 else LD,.003).at(x,.20,.125),False) for x in(-.09,.09)]; [k.add(box(.036,.026,.014,GD,.003).at(x,.215,.128),False) for x in(-.09,.09)]; k.add(cyl(.062,.40,'#5a8a6a',n=16,b=.012,base=False).rot('z',90).at(0,.48,0),'roll'); [k.add(torus(.064,.007,LD,18,6).rot('z',90).at(x,.48,0),False) for x in(-.11,.11)]; [k.add(tube([(x,.40,-.09),(x*1.15,.34,-.16),(x*1.15,.16,-.15),(x,.05,-.09)],.014,LD,6,14,flat=.4),False) for x in(-.10,.10)]
@fa('first-aid-kit','急救箱','First Aid Kit','白色急救箱，绿色十字',themes=('道具','日常'))
def _(k): k.add(box(.30,.20,.13,WH,.018)); k.add(box(.303,.008,.133,'#c9cdd2',0,False).at(0,.125,0),False); [k.add(box(a,b,.006,GN,.001,False).at(0,.088,.066),False) for a,b in((.09,.03),(.03,.09))]; k.add(tube([(-.05,.195,0),(-.05,.235,0),(.05,.235,0),(.05,.195,0)],.009,'#5f6670',8,16),False); [k.add(box(.03,.035,.01,'#8a94a2',.002,False).at(x,.128,.066),False) for x in(-.10,.10)]
@fa('bandage-roll','绷带','Bandage','一卷白绷带',themes=('道具','日常'))
def _(k): k.add(cyl(.032,.06,WH,n=22,base=False).rot('x',90).at(0,.032,0)); [k.add(torus(r,.0015,'#c9c2b4',20,5).rot('x',90).at(0,.032,.030),False) for r in(.010,.018,.025)]; k.add(box(.08,.003,.058,WH,.0005).at(.045,0,0),False)
@fa('lantern-hand','手提灯','Hand Lantern','铁框手提油灯，灯芯发光',themes=('道具','户外'))
def _(k): k.add(lathe([(.07,0),(.07,.02),(.055,.04),(.055,.055)],IR,16)); k.add(lathe([(.045,.05),(.058,.09),(.052,.15),(.040,.175)],'g#fff0c8',18)); k.add(flame(.018,.06).at(0,.06,0),False); k.add(lathe([(.060,.172),(.060,.182),(.035,.205),(.030,.225),(0,.23)],IR,16)); [k.add(tube([(.056*s,.05,0),(.070*s,.11,0),(.056*s,.178,0)],.0035,IR,6,8).rot('y',a),False) for s in(-1,1) for a in(0,90)]; k.add(tube([(-.055,.185,0),(-.06,.25,0),(0,.29,0),(.06,.25,0),(.055,.185,0)],.004,IR,6,18),False)
@fa('torch','火把','Torch','手持火把，火焰发光',origin='grip',themes=('道具','奇幻'))
def _(k): k.add(lathe([(.012,-.16),(.016,-.14),(.017,.20),(.024,.24)],WD,10)); k.add(lathe([(.024,.22),(.036,.25),(.036,.31),(.024,.33),(0,.33)],'#c9a872',12)); [k.add(torus(.036,.004,WK,14,5).at(0,y,0),False) for y in(.265,.295)]; k.add(flame(.055,.20).at(0,.30,0),False)
@fa('bomb-round','圆炸弹','Bomb','卡通圆形炸弹，引线冒火',themes=('道具','机关'))
def _(k): k.add(sph(.12,'#2f3542',22,15).at(0,.12,0)); k.add(cyl(.035,.03,'#5c6675',n=14).at(0,.225,0),False); k.add(tube([(0,.25,0),(.01,.30,0),(.05,.32,.01),(.07,.36,0)],.007,'#d9c49a',6,12),False); k.add(ext(starp(.030,.013,6),.012,'e#ffb02e',.0).at(.072,.372,0),False); k.add(sph(.022,'#7a8496',10,7,(1,.7,.4)).rot('z',35).rot('y',-20).at(-.045,.175,.092),False)
@fa('dynamite','炸药捆','Dynamite','三根一捆的雷管炸药',themes=('道具','机关'))
def _(k): [k.add(join([cyl(.024,.20,RD,n=14,b=.004),cyl(.022,.005,'#e8d0a8',n=14,b=0).at(0,.198,0)]).at(.026*math.sin(a),0,.026*math.cos(a)),'d') for a in(0,TAU/3,2*TAU/3)]; [k.add(torus(.052,.005,'#3a3226',24,6).at(0,y,0),False) for y in(.05,.15)]; [k.add(tube([(.026*math.sin(a),.20,.026*math.cos(a)),(0,.24,0),(.02,.28,0)],.0035,'#d9c49a',5,8),False) for a in(0,TAU/3,2*TAU/3)]; k.add(sph(.012,'e#ffb02e',8,6).at(.02,.285,0),False)
@fa('compass','指南针','Compass','黄铜指南针，盖子打开',themes=('道具','海盗'))
def _(k): k.add(cyl(.045,.016,GD,n=28)); k.add(cyl(.039,.002,WH,n=28,b=0).at(0,.0155,0),False); [k.add(box(.0025,.001,.007,'#3a3226',0).at(0,.0175,.033).rot('y',i*30),False) for i in range(12)]; [k.add(ext([(-.005,0),(.005,0),(0,.028)],.002,c,0).rot('x',-90).rot('y',a+30).at(0,.0195,0),False) for a,c in((0,RD),(180,SD))]; k.add(sph(.004,GO,8,5).at(0,.020,0),False); k.add(join([cyl(.045,.006,GD,n=28,base=False),cyl(.036,.007,GO,n=28,b=.001,base=False)]).at(0,0,-.045).rot('x',68).at(0,.019,-.046),'lid'); k.add(torus(.010,.0025,GD,14,6).rot('x',90).at(0,.008,.054) if 0 else torus(.010,.0025,GD,14,6).at(0,.008,.054),False)
@fa('spyglass','单筒望远镜','Spyglass','黄铜伸缩望远镜',themes=('道具','海盗'),origin='center')
def _(k): k.add(join([lathe([(.030,-.15),(.032,-.145),(.032,-.03),(.028,-.02)],LE,20),lathe([(.025,-.03),(.025,.07),(.022,.075)],GD,20),lathe([(.020,.06),(.020,.145),(.024,.15),(.024,.16),(0,.16)],LE,20),cyl(.028,.004,'#8fd0e0',n=20,b=0,base=False).at(0,-.148,0)]+[torus(r,.004,GD,22,6).at(0,y,0) for r,y in((.032,-.145),(.032,-.035),(.025,.068),(.022,.15))]).rot('z',90))
@fa('hourglass','沙漏','Hourglass','木框沙漏',themes=('道具','日常'))
def _(k): [k.add(cyl(.05,.012,WD,n=20).at(0,y,0)) for y in(0,.158)]; [k.add(cyl(.005,.15,WL,n=8,b=0).at(.041*math.sin(a),.01,.041*math.cos(a)),False) for a in(0,TAU/3,2*TAU/3)]; k.add(lathe([(.030,.013),(.032,.03),(.024,.06),(.005,.085),(.024,.11),(.032,.14),(.030,.157)],'g#dff2f6',20)); k.add(lathe([(.027,.013),(.028,.028),(0,.050)],YL,18),False); k.add(lathe([(0,.090),(.020,.115),(.020,.118),(0,.112)],YL,18),False); k.add(cyl(.0015,.05,YL,n=5,b=0).at(0,.045,0),False)
@fa('rope-coil','绳圈','Rope Coil','盘好的麻绳',themes=('道具','户外'))
def _(k): c='#cfae74'; [k.add(torus(.13-.004*(i%2),.017,(c,tone(c,-.08))[i%2],30,8).at(.004*(i%3),.017+i*.027,.003*(i%2)),'r') for i in range(4)]; k.add(tube([(.10,.10,.09),(.20,.05,.13),(.25,.016,.05),(.33,.016,.10)],.016,c,8,16),False); [k.add(tube([(.13*math.cos(a)+.028*math.cos(b),.057+.055*math.sin(b),.13*0+0) for b in np.linspace(0,TAU,13)],.007,WD,5).rot('y',math.degrees(a)*0),False) for a in(0,)] if 0 else None
@fa('fishing-rod','鱼竿','Fishing Rod','带线轮的鱼竿和浮漂',origin='grip',themes=('道具','户外'))
def _(k): k.add(lathe([(.012,-.16),(.013,-.15),(.012,.14)],'#c9a872',12)); k.add(tube([(0,.13,0),(0,.8,.0),(0,1.35,.07),(0,1.75,.25)],[.009,.006,.004,.0025],'#7a3f30',8,26),False); k.add(join([cyl(.026,.022,IR,n=18,base=False).rot('z',90),torus(.022,.006,'#e6e0d0',16,6).rot('z',90),tube([(.012,0,0),(.03,0,0),(.03,.028,.01),(.045,.028,.01)],.003,SL,6,8)]).at(0,.09,.034),'reel'); [k.add(torus(.008,.0015,SL,10,5).at(0,y,z),False) for y,z in((.55,.012),(.95,.022),(1.33,.075),(1.74,.252))]; k.add(tube([(0,1.74,.25),(0,1.3,.33),(0,.75,.35)],.0012,WH,4,12),False); k.add(join([sph(.022,RD,12,8),lathe([(.0225,-.0),(.017,-.015),(0,-.0225)],WH,12),cyl(.003,.03,WH,n=6,b=0).at(0,.018,0)]).at(0,.75,.35),False); k.add(tube([(0,.73,.35),(0,.66,.35),(0,.648,.36),(0,.655,.37)],.0015,SL,5,10),False)
@fa('letter-sealed','信封','Sealed Letter','火漆封口的信',themes=('道具','日常'))
def _(k): k.add(box(.20,.006,.13,'#f4e8cc',.001)); k.add(ext([(-.098,-.063),(.098,-.063),(0,.012)],.002,'#e6d5ae',0).rot('x',90).at(0,.007,0),False); k.add(cyl(.016,.005,RD,n=14).at(0,.007,-.010),False); k.add(puff(heartp(.007),.003,'#e87a70').rot('x',-90).at(0,.013,-.010),False)
@fa('dice-pair','骰子','Dice','两颗骰子，点数正确，放大比例',themes=('道具','玩具'))
def _(k):
    s=.06;pp={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}
    def die():
        q=[box(s,s,s,WH,.009,False)]
        for n,(ax,d) in {5:('z',0),2:('x',-90)}.items(): pass
        for n,R in((1,lambda m:m.rot('x',-90)),(6,lambda m:m.rot('x',90)),(2,lambda m:m),(5,lambda m:m.rot('y',180)),(3,lambda m:m.rot('y',90)),(4,lambda m:m.rot('y',-90))): q+=[R(cyl(.0085 if n==1 else .0058,.002,RD if n==1 else '#2a2f3a',n=10,b=0,base=False).rot('x',90).at(x*.0155,y*.0155,s/2)) for x,y in pp[n]]
        return join(q)
    k.add(die().rot('y',20).at(-.045,s/2,0)); k.add(die().rot('x',90).rot('y',-28).at(.05,s/2,.025))
@fa('playing-cards','扑克牌','Playing Cards','一叠牌和摊开的几张，图案原创',themes=('道具','玩具'))
def _(k):
    k.add(box(.063,.018,.088,WH,.002).rot('y',8).at(-.06,0,0)); k.add(box(.052,.001,.077,'#b5433a',0).rot('y',8).at(-.06,.018,0),False); k.add(ext(starp(.012,.005,4),.001,WH,0).rot('x',-90).rot('y',8).at(-.06,.0195,0),False)
    for i,(a,c,sh) in enumerate(((26,RD,'h'),(4,'#2a2f3a','d'),(-18,RD,'d'))): T=lambda m:m.at(0,0,-.05).rot('y',a).at(.05,.001+i*.0022,.055); k.add(T(box(.063,.0012,.088,WH,.0003)),'c'); p=heartp(.013) if sh=='h' else [(0,.017),(-.012,0),(0,-.017),(.012,0)]; k.add(T(ext(p,.0008,c,0).rot('x',-90).at(0,.0014,0)),False); [k.add(T(ext([(x*.35,y*.35) for x,y in p],.0008,c,0).rot('x',-90).at(s*.022,.0014,s*.034)),False) for s in(-1,1)]
@fa('gift-box','礼物盒','Gift Box','系着丝带的礼物盒',themes=('道具','节日'))
def _(k): c,r='#e0506a',YL; k.add(box(.24,.17,.24,c,.006)); k.add(box(.26,.055,.26,tone(c,.12),.006).at(0,.165,0)); [k.add(box(*d,r,.002).at(0,-.0005,0),False) for d in((.04,.223,.264),(.264,.223,.04))]; [k.add(tube([(0,.225,0),(s*.06,.285,.012),(s*.105,.26,0),(s*.06,.225,-.008),(0,.225,0)],.013,r,6,18,flat=2.0,normal=(0,0,1)),False) for s in(-1,1)]; k.add(sph(.020,r,10,7).at(0,.235,0),False)
@fa('balloon-bunch','气球束','Balloon Bunch','三只彩色气球',themes=('道具','节日'))
def _(k):
    for x,y,z,c in((-.16,1.42,.02,RD),(.15,1.50,-.03,BL),(.0,1.70,.03,YL)): k.add(join([lathe([(0,-.17),(.05,-.14),(.115,-.05),(.13,.03),(.10,.12),(.05,.155),(0,.165)],c,20),lathe([(.018,-.19),(.006,-.168),(0,-.165)],c,8),sph(.02,tone(c,.55),8,6,(1,1.5,.5)).rot('y',-25).at(-.055,.07,.092)]).at(x,y,z)); k.add(tube([(x,y-.18,z),(x*.6,1.0,z*.5),(0,.45,0)],.0025,WH,4,14),False)
    k.add(tube([(0,.46,0),(.015,.25,.01),(0,.09,0)],.004,WH,5,8),False); k.add(join([box(.09,.07,.09,PU,.01)]),'w'); k.add(torus(.012,.004,PU,12,6).rot('x',90).at(0,.08,0),False)
@fa('slime-jar','史莱姆罐','Slime Jar','玻璃罐里装着小史莱姆',**PT)
def _(k): k.add(lathe([(.075,0),(.082,.01),(.082,.15),(.065,.175),(.065,.19)],'g#dff2f6',22)); k.add(lathe([(.07,.185),(.072,.20),(.070,.215),(0,.217)],WL,20)); k.add(lathe([(.060,.006),(.066,.03),(.052,.07),(.025,.095),(0,.10)],'#6fce6a',20),False); [k.add(sph(.008,'#23302a',8,6,(1,1.4,.6)).at(s*.018,.048,.058),False) for s in(-1,1)]; k.add(tube([(-.009,.032,.064),(0,.028,.066),(.009,.032,.064)],.0018,'#23302a',5,6),False)
@fa('feather-quill','羽毛笔','Quill & Ink','羽毛笔和墨水瓶',themes=('道具','奇幻'))
def _(k): k.add(lathe([(.035,0),(.038,.01),(.036,.04),(.018,.052),(.018,.064),(.022,.066),(.014,.066),(.014,.05),(0,.05)],'#3a4a6a',8)); L=lambda m:m.rot('z',-24).at(.0,.03,0); k.add(L(tube([(0,0,0),(.004,.12,0),(.02,.25,0)],[.0022,.003,.0015],WH,6,10)),False); k.add(L(leaf(.20,.050,'#e8eef4',.10,.2,8,.3).rot('x',-90).rot('y',90) if 0 else ext([(0,.06),(-.018,.10),(-.022,.17),(-.004,.24),(.018,.255),(.026,.20),(.018,.12)][::-1],.003,'#dfe8f2',.0008)),'q')
