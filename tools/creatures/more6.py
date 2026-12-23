"""第七批：元素小龙、灵兽、恐龙和更多动物"""
from more5 import *
from animals import SPOT
from monsters import *
from more import DINO,BD,nos
SPR=lambda *a,**k:mo(*a,**(dict(themes=('怪物','灵兽'))|k))
AN=lambda *a,**k:creature(*a,**(dict(themes=('动物','自然'))|k))
PET=lambda *a,**k:creature(*a,**(dict(themes=('动物','宠物'))|k))
SEA=lambda *a,**k:creature(*a,**(dict(themes=('动物','海洋'))|k))
def dragon(c,r,be,sp,hcol):
    quad(c,.20,.34,.125,hr=.140,neck=(.16,.08),lr=.040,col=r,belly=be,snout=(.066,.055,.070),sncol=r,nose=None,ears=('side',.0001),tail=('long',1.15),eyer=.026,neckr=.78); y0=c.info['y0'];hc=c.hc; [c.bind(tube([hc+V(s*.060,.105,-.03),hc+V(s*.090,.175,-.08),hc+V(s*.085,.215,-.14)],[.022,.017,.004],hcol,9,12),'Head') for s in(-1,1)]; [c.bind(sph(.009,tone(r,-.35),7,5).at(s*.024,c.tip[1]+.030,c.tip[2]-.012),'Head',hull=False) for s in(-1,1)]; [c.bind(ext([(-.028,0),(.028,0),(0,.050)],.018,sp,.004).rot('y',90).at(0,y,z),b,hull=False) for y,z,b in((hc[1]+.128,hc[2]-.05,'Head'),(y0+.20,.16,'Neck'),(y0+.118,.05,'Chest'),(y0+.122,-.07,'Hips'),(y0+.10,-.19,'Hips'))]; Q=c.tail; c.bind(ext([(0,.0),(.040,.045),(0,.095),(-.040,.045)],.018,sp,.004).rot('x',-60).at(*Q[3]),'Tail3',hull=False)
    for s,t in((1,'L'),(-1,'R')): c.bone('Wing_'+t,'Chest',s*.065,y0+.105,.07);c.bone('WingTip_'+t,'Wing_'+t,s*.24,y0+.27,.03); p=[(0,0),(.17,.17),(.44,.13),(.38,.02),(.32,.06),(.27,-.04),(.20,.03),(.13,-.05),(.07,.01)]; m=ext(p[::-1],.010,be,.002).at(.065,y0+.105,.05); c.bind(m if s>0 else m.mir('x'),'Wing_'+t,'WingTip_'+t,r=.04,hull=False); [c.bind(tube([(s*(.065+a[0]),y0+.105+a[1],.056),(s*(.065+b[0]),y0+.105+b[1],.056)],[.014,.007],r,7),q,hull=False) for a,b,q in(((0,0),(.17,.17),'Wing_'+t),((.17,.17),(.44,.13),'WingTip_'+t),((.17,.17),(.27,-.035),'WingTip_'+t),((.165,.165),(.13,-.045),'Wing_'+t))]
    quad_clips(c,.9,.44,tailwag=16); W=lambda p,a,b=0:[(p.rot('Wing_'+q,z=s*a),p.rot('WingTip_'+q,z=s*b)) for s,q in((1,'L'),(-1,'R'))]
    def winged(f,n):
        def g(t):
            p=f(t)
            if n in('death','sleep'): [p.rot('Wing_'+q,y=s*72,z=-s*12) for s,q in((1,'L'),(-1,'R'))]
            else: W(p,{'run':-22}.get(n,-14)+(6*wv(t) if n in('idle','walk') else 0)+(56*math.sin(PI*t)*math.sin(TAU*3*t) if n=='jump' else 0),-20)
            return p
        return g
    for n in list(c.clips): d,f,l,nt=c.clips[n]; c.clips[n]=(d,winged(f,n),l,nt)
    D=c.info['D']
    def fly(t,A=46):
        a=wv(t); p=Pose(c); p.mov('Root',y=.85).mov('Hips',y=-.05*a).rot('Hips',x=-4+2*a).rot('Chest',x=-3).rot('Neck',x=6).rot('Head',x=2-3*a); W(p,8+A*a,-26*math.cos(TAU*t)); [p.rot(q,x=8*math.sin(TAU*t-i),y=6*wv(t,-.1*i)) for i,q in enumerate(('Tail1','Tail2','Tail3'))]; blink(p,t,(9,)); W0=p.world('Hips')
        for n,L in c.legs.items(): f=n[0]=='F'; p.rot(L['u'],x=(34 if f else 46)+5*a).rot(L['l'],x=(-58 if f else 30)*1.0).rot(L['f'],x=(22 if f else 26))
        return p
    c.clip('fly',.8,fly); c.clip('glide',2.0,lambda t:fly(t,5))

def at(c,m,b='Head',p=(0,0,0)): c.bind(m.at(*(c.hc+V(*p))) if b=='Head' else m,b,hull=False)
def flamet(c,col,c2,L=.16):
    Q=c.tail; [c.bind(lathe([(0,-.03),(L*w,.02),(0,L*h)],k,8).rot('x',-48).at(*Q[3]),'Tail3',hull=False) for w,h,k in((.42,1.3,col),(.26,.95,c2))]
@SPR('dragon-frost','冰霜小龙','Frost Dragon','冰晶背刺的四足小龙')
def _(c):
    dragon(c,'#7ab8e8','#e4f4fc','e#c8f2ff','#d8f0fa')
@SPR('dragon-forest','森林小龙','Forest Dragon','长着叶子的绿色小龙')
def _(c):
    dragon(c,'#5fa04a','#e8e8a8','#a8d85a','#8a6240'); hc=c.hc; [c.bind(leaf(.09,.05,'#8fd05a',.1,.1,4,.5).rot('x',-30).rot('y',s*70).at(*(hc+V(s*.09,.10,-.02))),'Head',hull=False) for s in(-1,1)]; c.bind(join([sph(1,'#f4a0c0',8,5,(.018,.010,.018)).at(.022*math.cos(a),0,.022*math.sin(a)) for a in np.arange(5)*TAU/5]+[sph(.012,GD,7,5)]).at(*(hc+V(.05,.135,.03))),'Head',hull=False)
@SPR('dragon-shadow','暗影小龙','Shadow Dragon','紫焰纹的黑色小龙')
def _(c):
    dragon(c,'#3a3248','#8a5ac0','e#c07aff','#6a6078')
@SPR('dragon-gold','黄金小龙','Golden Dragon','金鳞小龙，胸口嵌红宝石')
def _(c):
    dragon(c,'#e0a83a','#fbeec0','#c8483a','#fbf4e0'); y0=c.info['y0']; c.bind(lathe([(0,-.022),(.028,0),(0,.026)],'e#ff5a6a',6).at(0,y0+.015,.205),'Chest',hull=False)
@SPR('spirit-fox-fire','火灵狐','Fire Spirit Fox','尾巴燃火的灵狐')
def _(c): o='#e8602a'; quad(c,.17,.28,.085,hr=.115,neck=(.09,.055),lr=.026,col=o,belly='#fbe8c8',sock='#5a2a24',snout=(.040,.036,.062),sncol='#fbe8c8',ears=('point',1.20),earc=o,inner='#fbd070',tail=('bushy',1.35),tailc='#f8a83a',eyer=.021,neckr=.85); flamet(c,'e#ff9a3a','e#ffe27a'); at(c,ext([(-.018,0),(0,-.022),(.018,0),(.008,.012),(0,.05),(-.010,.016)],.010,'e#ffd86a',.0),p=(0,.052,.108)); [c.bind(lathe([(.016,0),(0,.05)],'e#ffb03a',6).at(c.legs[t]['x'],.045,c.legs[t]['z']-.03),L_,hull=False) for t in c.legs for L_ in[c.legs[t]['l']]]; quad_clips(c,.85,.40,tailwag=16)
@SPR('spirit-deer-crystal','晶角灵鹿','Crystal Deer','发光水晶角的白鹿')
def _(c):
    w='#e4ecf8'; quad(c,.46,.52,.135,hr=.118,neck=(.30,.11),lr=.029,col=w,belly='#ffffff',hoof='#8ab0e0',snout=(.048,.044,.07),sncol='#ffffff',ears=('side',1.05),earc=w,inner='#b8d0f0',tail=('pom',.9),tailc='#ffffff',eyer=.022,eyex=.56,neckr=.52); hc=c.hc
    for s in(-1,1): P=[hc+V(s*.04,.10,-.02),hc+V(s*.08,.20,-.06),hc+V(s*.14,.30,-.05),hc+V(s*.13,.40,.0)]; c.bind(tube(P,[.016,.014,.011,.003],'e#8ae0ff',6,12),'Head'); [c.bind(tube([a,b],[.011,.002],'e#c4f2ff',5),'Head',hull=False) for a,b in((P[1],P[1]+V(s*.01,.06,.09)),(P[2],P[2]+V(s*.08,.06,-.01)),(P[2],P[2]+V(-s*.02,.09,.02)))]
    y0=c.info['y0']; [c.bind(lathe([(0,-.014),(.016,0),(0,.020)],'e#a8e8ff',5).rot('x',-e).rot('y',s*90).at(s*.132*math.cos(e/57.3),y0+.132*math.sin(e/57.3),z),'Hips' if z<.03 else 'Chest',hull=False) for s in(-1,1) for e,z in((20,-.17),(38,-.05),(20,.08),(40,.17))]; quad_clips(c,.95,.44,tailwag=8)
@SPR('spirit-rabbit-moon','月兔灵','Moon Rabbit','额头有月牙的灵兔')
def _(c): w='#d8dcf4'; quad(c,.105,.17,.090,hr=.096,neck=(.060,.034),lr=.027,col=w,belly='#ffffff',snout=(.032,.028,.014),nose='#a08ad0',ears=('long',1.35),earc=w,inner='#a8a0e0',tail=('pom',1.1),tailc='#ffffff',eyer=.020,eyex=.56,rump=1.18,neckr=.82); A=np.linspace(-.9,PI+.9,12); at(c,ext([(.026*math.cos(a),.026*math.sin(a)) for a in A]+[(.020*math.cos(a),.010+.020*math.sin(a)) for a in A[::-1]],.008,'e#ffe89a',0).rot('z',200),p=(0,.058,.082)); quad_clips(c,.8,.40,run_kind='hop' if 0 else 'gallop')
@SPR('spirit-wolf-thunder','雷灵狼','Thunder Wolf','背脊带电光的狼')
def _(c): b='#3f4a78'; quad(c,.34,.44,.135,hr=.135,neck=(.13,.11),lr=.040,col=b,belly='#a8b4e0',sock='#a8b4e0',snout=(.056,.050,.090),sncol='#a8b4e0',ears=('point',1.05),earc=b,inner='e#ffe86a',tail=('bushy',1.0),tailc='#5a68a0',eyer=.018,neckr=.92,chest=1.1); y0=c.info['y0']; [c.bind(ext([(-.020,0),(.020,0),(.006,.040),(.022,.042),(-.012,.105),(-.004,.052),(-.020,.050)],.012,'e#ffe86a',0).rot('y',90).at(0,y0+.115,z),k,hull=False) for z,k in((.16,'Chest'),(.04,'Chest'),(-.08,'Hips'),(-.20,'Hips'))]; at(c,ext([(-.012,.0),(.016,0),(.004,-.018),(.014,-.018),(-.010,-.056),(-.002,-.024),(-.014,-.024)][::-1],.008,'e#ffe86a',0),p=(0,.105,.105)); quad_clips(c,.9,.42,tailwag=12)
@SPR('spirit-turtle-island','背岛灵龟','Island Turtle','背着小岛和树的灵龟')
def _(c):
    g='#6a9a7a'; quad(c,.10,.30,.150,bw=1.25,hr=.085,neck=(.035,.09),lr=.048,col=g,belly='#d8d8a8',sock='#5a8a6a',snout=(.042,.038,.020),sncol=g,nose=None,ears=('side',.0001),tail=('stub',.6),eyer=.015,eyex=.62,neckr=.55); y0=c.info['y0']; m=sph(1,'#7a6248',26,14,(.250,.150,.270)).at(0,y0+.03,0); m.v[:,1]=np.maximum(m.v[:,1],y0-.005); c.bind(m,'Hips',hull='s'); c.bind(sph(1,'#7ab850',22,10,(.215,.070,.230)).at(0,y0+.135,0),'Hips',hull='g'); from plants import blob
    c.bind(tube([(.02,y0+.18,-.03),(.03,y0+.30,-.03),(.0,y0+.38,-.02)],[.024,.017,.012],'#7a5236',8),'Hips',hull=False); [c.bind(blob(r,k,i,(1,.8,1),.10,4,1).at(x,y0+y,z),'Hips',hull=False) for i,(x,y,z,r,k) in enumerate(((0,.42,-.02,.095,'#f0a0b8'),(.07,.38,.02,.062,'#f8b8c8'),(-.06,.375,-.05,.066,'#f4acc0')))]; c.bind(join([box(.055,.045,.050,'#f4ead0',.004),ext([(-.036,0),(.036,0),(0,.034)],.060,'#c8503f',.002).at(0,.045,0)]).at(-.09,y0+.185,.07),'Hips',hull=False); c.bind(sph(1,'#6ac0e0',12,5,(.045,.008,.035)).at(.08,y0+.187,.10),'Hips',hull=False); quad_clips(c,2.2,1.4,tailwag=4)
@SPR('spirit-cat-lucky','福运灵猫','Fortune Cat Spirit','挂着金铃铛的招财灵猫')
def _(c): w='#fbf6ea'; quad(c,.15,.23,.082,hr=.115,neck=(.065,.045),lr=.027,col=w,belly=w,snout=(.032,.026,.016),sncol=w,nose='#e87a8a',ears=('point',1.05),earc='#e8783a',inner='#f8c0c0',tail=('up',1.2),tailc='#e8783a',eyer=.022,eyex=.46,pat=lambda p,n,q:'#e8783a' if noise(np.array([p]),8,5)[0]>.42 else q); nk=c.info['y0']; hc=c.hc; q=c.bones['Neck'][1] if 0 else None; c.bind(torus(.066,.013,'#d8303a',22,6).rot('x',38).at(0,hc[1]-.085,hc[2]-.028),'Neck',hull=False); c.bind(sph(.026,GD,12,8).at(0,hc[1]-.128,hc[2]+.032),'Neck',hull=False); at(c,sph(1,'e#ff6a4a',10,6,(.012,.016,.006)),p=(0,.055,.103)); quad_clips(c,.8,.4,tailwag=14)
@DINO('dino-parasaur','副栉龙','Parasaurolophus','长头冠的副栉龙')
def _(c): g='#d88a4a'; quad(c,.34,.52,.180,hr=.115,neck=(.20,.17),lr=.058,col=g,belly='#f6e4b8',hoof='#c8a878',snout=(.066,.050,.105),sncol='#e8a868',nose=None,ears=('side',.0001),tail=('down',1.15),eyer=.019,eyex=.62,neckr=.62,rump=1.18,pat=lambda p,n,q:'#a85a34' if n[1]>.35 and math.sin(p[2]*34)>.35 else q); hc=c.hc; nos(c,.008,.026,.014,-.008,'#7a4a2a'); c.bind(tube([hc+V(0,.05,.03),hc+V(0,.135,-.07),hc+V(0,.205,-.20),hc+V(0,.215,-.27)],[.050,.044,.036,.020],'#c8503a',12,18),'Head'); quad_clips(c,1.1,.56,tailwag=10)
@DINO('dino-baby-bronto','小雷龙','Baby Bronto','圆眼睛的小雷龙')
def _(c): g='#7ab0d0'; quad(c,.20,.32,.150,hr=.115,neck=(.32,.10),lr=.052,col=g,belly='#e8f0d8',hoof='#d8e0d0',snout=(.058,.048,.045),sncol=g,nose=None,ears=('side',.0001),tail=('down',1.2),eyer=.026,eyex=.56,neckr=.62,rump=1.08,pat=SPOT('#5a8ab0',4,16,.40)); nos(c,.006,.022,.016,-.006,'#4a6a88'); y0=c.info['y0']; [c.bind(sph(1,'#f0c860',9,6,(.022,.030,.026)).at(0,y0+.150,z),k,hull=False) for z,k in((.10,'Chest'),(0,'Hips'),(-.10,'Hips'))]; quad_clips(c,1.1,.56,tailwag=12)
@AN('panther-black','黑豹','Black Panther','黑亮的豹子')
def _(c): k='#2a2834'; quad(c,.34,.48,.140,hr=.130,neck=(.10,.12),lr=.040,col=k,belly='#34323f',snout=(.052,.044,.040),sncol='#34323f',nose='#5a4a58',ears=('round',.70),earc=k,inner='#5a4a58',tail=('long',1.2),eyer=.0,neckr=.85); [(c.bind(sph(1,'#d8e04a',12,8,(.020,.020,.010)).rot('y',s*24).at(*(hp(c,'Eye_'+t)+V(0,0,.002))),'Eye_'+t,hull=False),c.bind(sph(1,DK,8,6,(.006,.015,.006)).at(0,0,.009).rot('y',s*24).at(*(hp(c,'Eye_'+t)+V(0,0,.002))),'Eye_'+t,hull=False)) for s,t in((1,'L'),(-1,'R'))]; quad_clips(c,.95,.44,tailwag=10)
@AN('bison','美洲野牛','Bison','厚肩毛的野牛')
def _(c): b='#7a5234'; quad(c,.36,.78,.290,hr=.205,neck=(.0,.16),lr=.066,col=b,belly='#5a3a28',sock='#3a2620',hoof='#2a2026',snout=(.105,.090,.09),sncol='#4a3024',nose=None,ears=('side',.6),earc='#4a3024',tail=('down',.6),tailc='#3a2620',eyer=.020,eyex=.66,neckr=.95,chest=1.22,rump=.88); y0=c.info['y0']; hc=c.hc; from plants import blob; [c.bind(blob(r,'#4a2f22',i,(1,1.05,.9),.12,5,2).at(x,y0+y,z),k,hull=False) for i,(x,y,z,r,k) in enumerate(((0,.10,.30,.27,'Chest'),(.12,-.05,.34,.20,'Chest'),(-.12,-.05,.34,.20,'Chest')))]; c.bind(blob(.155,'#3a241c',4,(1.1,.75,.9),.12,6,2).at(*(hc+V(0,.115,-.03))),'Head',hull=False); c.bind(lathe([(.075,0),(.05,-.09),(0,-.16)][::-1],'#3a241c',10).at(*(c.tip+V(0,-.06,-.06))),'Head',hull=False); [c.bind(horn([hc+V(s*.15,.08,-.0),hc+V(s*.23,.09,.0),hc+V(s*.245,.17,.0)],[.032,.026,.004],'#d8ccb8'),'Head') for s in(-1,1)]; quad_clips(c,1.1,.52,tailwag=8)
@AN('ram-bighorn','盘羊','Bighorn Ram','大卷角的盘羊')
def _(c):
    b='#a88460'; quad(c,.36,.50,.165,hr=.120,neck=(.16,.12),lr=.036,col=b,belly='#efe2cc',sock='#efe2cc',hoof='#3a3034',snout=(.056,.050,.075),sncol='#efe2cc',ears=('side',.7),earc=b,tail=('stub',.7),eyer=.019,eyex=.62,neckr=.72); hc=c.hc; [c.bind(tube([hc+V(s*(.075+.012*i),.035+(.100-.006*i)*math.sin(1.35+.64*i),-.055+(.100-.006*i)*math.cos(1.35+.64*i)) for i in range(10)],[.034,.036,.036,.034,.031,.027,.022,.016,.010,.003],'#d8c090',10,40),'Head',hull='h') for s in(-1,1)]; quad_clips(c,.95,.44,tailwag=6)
@AN('tapir','貘','Tapir','黑白配色的貘')
def _(c): k='#33303a'; quad(c,.26,.54,.200,hr=.130,neck=(.05,.13),lr=.046,col=k,belly=k,sock=k,snout=(.056,.052,.070),sncol=k,nose=None,ears=('round',.8),earc=k,inner='#f0eef0',tail=('stub',.4),eyer=.015,eyex=.64,neckr=.86,pat=lambda p,n,q:'#ecebee' if -.30<p[2]<.12 and p[1]>.24 else q); t=c.tip; c.bind(tube([t+V(0,.0,-.04),t+V(0,-.010,.02),t+V(0,-.045,.050)],[.048,.038,.026],k,12,14),'Head',hull=False); [c.bind(sph(.007,'#6a6474',6,4).at(*(t+V(s*.012,-.055,.066))),'Head',hull=False) for s in(-1,1)]; quad_clips(c,1.15,.56,tailwag=6)
@PET('guinea-pig','豚鼠','Guinea Pig','三色圆滚滚的豚鼠')
def _(c): quad(c,.030,.13,.068,hr=.062,neck=(.010,.042),lr=.014,col='#fbf4e8',belly='#fbf4e8',sock='#f0b8a8',snout=(.028,.026,.014),sncol='#fbf4e8',nose='#e89a98',ears=('round',.6),earc='#8a5636',inner='#e8a8a0',tail=('stub',.02),eyer=.011,eyex=.62,neckr=.98,rump=1.05,pat=lambda p,n,q:'#c8803f' if p[2]>.03 and p[0]>.005 else '#3f3230' if p[2]<-.045 else q); quad_clips(c,.5,.30)
@PET('ferret','雪貂','Ferret','细长身子的雪貂')
def _(c): quad(c,.055,.25,.048,hr=.054,neck=(.050,.042),lr=.014,col='#d8c4a0',belly='#f0e4cc',sock='#5a4236',snout=(.026,.023,.024),sncol='#fbf4e4',nose='#d88a8a',ears=('round',.6),earc='#e8d8b8',inner='#e0a8a0',tail=('long',.85),tailc='#5a4236',eyer=.0105,eyex=.5,neckr=.90,rump=1.1); quad_clips(c,.6,.32,tailwag=12)
@PET('dog-dachshund','腊肠狗','Dachshund','长身子短腿的腊肠狗')
def _(c): b='#8a4a2a'; quad(c,.075,.38,.078,hr=.092,neck=(.095,.055),lr=.023,col=b,belly='#b87040',sock='#b87040',snout=(.040,.036,.080),sncol='#a05a34',ears=('flop',1.15),earc='#6a3520',tail=('long',.7),eyer=.016,neckr=.72); quad_clips(c,.65,.34,tailwag=22)
@PET('dog-bulldog','斗牛犬','Bulldog','垮脸斗牛犬')
def _(c): b='#e8cfa8'; quad(c,.125,.25,.118,hr=.132,neck=(.045,.060),lr=.038,col=b,belly='#fbf4e6',sock='#fbf4e6',snout=(.072,.052,.026),sncol='#fbf4e6',ears=('flop',.55),earc='#b8804a',tail=('stub',.4),eyer=.021,eyex=.52,neckr=.95,chest=1.18,rump=.90,pat=SPOT('#b8804a',6,9,.44)); t=c.tip; [c.bind(sph(1,'#f8ecd8',10,7,(.034,.036,.024)).at(*(t+V(s*.034,-.036,-.012))),'Head',hull=False) for s in(-1,1)]; [c.bind(lathe([(.007,0),(0,.018)],WH,6).at(*(t+V(s*.026,-.058,.008))),'Head',hull=False) for s in(-1,1)]; c.bind(torus(.103,.014,'#c8383a',24,6).rot('x',34).at(0,c.hc[1]-.092,c.hc[2]-.040),'Neck',hull=False); quad_clips(c,.8,.40,tailwag=18)
@PET('dog-samoyed','萨摩耶','Samoyed','微笑的白色萨摩耶')
def _(c): w='#fbfaf4'; quad(c,.23,.36,.155,hr=.145,neck=(.09,.08),lr=.040,col=w,belly=w,snout=(.054,.048,.060),sncol=w,ears=('point',.80),earc=w,inner='#f4d8d0',tail=('bushy',1.15),tailc=w,eyer=.020,neckr=.95,chest=1.12); t=c.tip; c.bind(tube([t+V(-.040,-.034,-.030),t+V(-.018,-.052,-.006),t+V(0,-.042,.0),t+V(.018,-.052,-.006),t+V(.040,-.034,-.030)],.005,DK,5,16),'Head',hull=False); c.bind(sph(1,'#f08a9a',9,6,(.016,.022,.007)).rot('x',20).at(*(t+V(0,-.066,-.006))),'Head',hull=False); quad_clips(c,.85,.42,tailwag=22)
@PET('cat-persian','波斯猫','Persian Cat','扁脸长毛波斯猫')
def _(c): g='#c8ccd4'; quad(c,.115,.23,.110,hr=.122,neck=(.050,.050),lr=.030,col=g,belly='#e8eaee',snout=(.040,.030,.010),sncol='#e8eaee',nose='#d8808a',ears=('round',.62),earc=g,inner='#f0c0c0',tail=('bushy',.95),tailc='#b8bcc6',eyer=.0,eyex=.48,neckr=.98,chest=1.12); [(c.bind(sph(1,'#e89a3a',12,8,(.024,.025,.012)).rot('y',s*22).at(*(hp(c,'Eye_'+t)+V(0,0,.002))),'Eye_'+t,hull=False),c.bind(sph(1,DK,8,6,(.011,.016,.007)).at(0,0,.009).rot('y',s*22).at(*(hp(c,'Eye_'+t)+V(0,0,.002))),'Eye_'+t,hull=False)) for s,t in((1,'L'),(-1,'R'))]; quad_clips(c,.85,.42,tailwag=12)
@BD('pelican','鹈鹕','Pelican','大喉囊的鹈鹕')
def _(c): bird(c,.10,.155,1.40,14,(.24,.05),.062,col='#fbf8f0',wing='#e4e0d8',beak=(.21,.028),bc='#f0a83a',lc='#e8863a',nr=.42,span=1.3,tail=(.08,.06,18),eyer=.012,lr=.015); hc=c.hc; c.bind(tube([hc+V(0,-.020,.05),hc+V(0,-.060,.12),hc+V(0,-.045,.20),hc+V(0,-.020,.255)],[.030,.044,.032,.006],'#f4c060',12,16),'Head',hull=False); bird_clips(c,.85,waddle=1)
@BD('cockatoo','凤头鹦鹉','Cockatoo','黄冠白羽的凤头鹦鹉')
def _(c): bird(c,.038,.062,1.5,34,(.045,.020),.044,col='#fbfaf4',wing='#f0eee6',beak=(.026,.018),bc='#3a3840',lc='#6a6870',nr=.80,span=1.15,tail=(.09,.035,6),tailc='#fbf4d8',eyer=.0095,lr=.0065); hc=c.hc; [c.bind(leaf(.070-.006*i,.018,'#f8d84a',.25,.15,4,.5).rot('x',-62-15*i).at(*(hc+V(0,.036-.004*i,-.004-.010*i))),'Head',hull=False) for i in range(4)]; bird_clips(c,.6)
@BD('emu','鸸鹋','Emu','长腿蓬毛的鸸鹋')
def _(c): b='#7a6450'; bird(c,.52,.24,1.35,8,(.44,.11),.070,col=b,belly='#8a7460',wing='#6a5444',beak=(.070,.026),bc='#4a4448',lc='#8a7a68',nr=.34,span=.40,wingw=.40,tail=(.05,.10,-18),eyer=.017,lr=.018); hc=c.hc; c.bind(sph(1,'#4a90c0',12,8,(.034,.055,.034)).at(0,hc[1]-.085,hc[2]-.012),'Neck' if 'Neck' in c.bones else 'Head',hull=False); bird_clips(c,.75,fly=False)
@BD('dodo','渡渡鸟','Dodo','胖乎乎的渡渡鸟')
def _(c): b='#8a94a4'; bird(c,.13,.175,1.20,14,(.13,.07),.088,col=b,belly='#c8ccd4',wing='#6a7484',beak=(.105,.046),bc='#e8d08a',lc='#e8b04a',nr=.60,span=.45,wingw=.45,tail=(.05,.06,40),tailc='#f4f4f0',eyer=.017,lr=.020); hc=c.hc; c.bind(sph(1,'#c8a04a',10,7,(.024,.026,.028)).at(0,hc[1]-.030,hc[2]+.165),'Head',hull=False); bird_clips(c,.8,fly=False,waddle=1)
@SEA('fish-goldfish-fantail','扇尾金鱼','Fantail Goldfish','大裙尾金鱼')
def _(c): fish(c,.16,.045,.040,'#f07a2a',belly='#fbd890',fin='#fbb04a',tailh=.075,dorsal=.040,eyer=.012,pec=.040); c.bind(ext([(0,.018),(-.050,.060),(-.105,.045),(-.085,.0),(-.110,-.060),(-.050,-.050),(0,-.018)],.003,'#fbc06a',.0006).rot('y',-90).rot('z',24).at(0,0,-.070),'S3',hull=False)
@SEA('fish-piranha','食人鱼','Piranha','龇牙的卡通食人鱼')
def _(c): fish(c,.24,.075,.036,'#4a6a80',belly='#e0503a',fin='#c8402e',tailh=.070,dorsal=.040,eyer=.014,pec=.050,headz=.33); [c.bind(lathe([(.0055,0),(0,.016)],WH,5).rot('x',18).at(x,-.030,.092-.55*abs(x)),'S0',hull=False) for x in(-.020,-.010,0,.010,.020)]
@SEA('fish-angelfish','神仙鱼','Angelfish','竖条纹的神仙鱼')
def _(c): fish(c,.16,.075,.016,'#f4f0e0',fin='#f8d85a',tailh=.050,dorsal=.090,eyer=.0085,pec=.030,band=lambda p:'#2f2c3a' if any(abs(p[2]-z)<w for z,w in((.040,.006),(.0,.009),(-.038,.007))) else None); c.bind(ext([(.020,0),(-.030,0),(-.075,-.100)][::-1],.003,'#f8d85a',.0006).rot('y',-90).at(0,-.055,0),'S1','S2',r=.02,hull=False)
