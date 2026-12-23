"""体型表。每个体型是一组环的尺寸，列的含义见注释；不同体型之间可以线性混合。单位米。"""
import numpy as np,copy
def male():
    return dict(iris=(.066,.080),lash=.75,brow=(1.05,.560,.0135),hh=.250,ls=1.,crotch=.012,sleeve=0,shorts=3,
     head=dict(jaw=1.05,cheek=.995,brow=.010,nose=.82,eye=(.166,.440,.205,.118),tilt=.05,mouth=(.176,.062),ear=1.0),
     J=dict(chin=1.512,headz=.012,shoulder=(.186,1.408,-.012),upperArm=.275,lowerArm=.250,hip=(.092,.915,0),knee=.485,ankle=.085,ankz=.0,hips=.965,spine=1.06,chest=1.18,upperChest=1.30,neck=1.468,neckz=-.018,shin=.030),
     # 躯干: 前中高, 后中高, 侧面高, 半宽, 前厚, 后厚, 前后偏移, 方圆度
     torso=[(.862,.850,.915,.168,.088,.098,-.002,2.1),(.930,.930,.962,.168,.100,.120,-.004,2.2),(1.000,1.010,1.012,.157,.102,.098,.000,2.3),(1.085,1.095,1.090,.140,.099,.080,.002,2.35),(1.165,1.175,1.170,.151,.108,.086,.002,2.4),(1.245,1.250,1.245,.172,.120,.102,-.002,2.4),
            (1.325,1.325,1.315,.185,.124,.114,-.008,2.35),(1.372,1.375,1.362,.183,.116,.120,-.014,2.3),(1.418,1.425,1.412,.172,.096,.112,-.020,2.2),(1.452,1.470,1.455,.137,.068,.090,-.024,2.05),(1.470,1.505,1.485,.072,.048,.064,-.022,2.0),(1.496,1.530,1.512,.0595,.054,.058,-.012,2.0)],
     # 手臂: 位置(0 肩,1 肘,2 腕), 竖向半径, 前后半径, 上下偏移, 前后偏移
     arm=[(.08,.062,.063,-.003,0),(.25,.058,.058,-.002,0),(.50,.050,.050,-.002,.001),(.75,.043,.044,0,.001),(.92,.040,.042,0,0),(1.06,.040,.043,0,.001),(1.25,.041,.045,-.001,.002),(1.50,.036,.040,0,.001),(1.78,.027,.032,0,0),(1.98,.0235,.031,0,0)],
     hand=dict(L=.188,w=.041,t=.0150,f=.0088),
     # 腿: 高, 中心 x, 左右半径, 前半径, 后半径, 前后偏移
     leg=[(.815,.090,.082,.086,.092,-.002),(.735,.092,.076,.083,.083,0),(.640,.093,.067,.076,.072,.002),(.555,.092,.058,.066,.062,.002),(.505,.091,.053,.060,.056,.000),(.462,.090,.050,.055,.054,-.002),(.410,.090,.049,.048,.058,-.006),(.335,.092,.053,.045,.066,-.010),(.250,.091,.046,.041,.054,-.010),(.165,.089,.035,.036,.040,-.008),(.105,.088,.031,.036,.036,-.006)],
     foot=1.0,feat=dict(pec=.010,bust=0,glute=.018,calf=.004,delt=.006,clav=.0045,abs=.004))
def female():
    return dict(iris=(.074,.092),lash=1.1,brow=(1.,.575,.0085),hh=.234,ls=.94,crotch=.010,sleeve=0,shorts=3,
     head=dict(jaw=.96,cheek=.985,brow=0.,nose=.62,eye=(.168,.432,.222,.150),tilt=.07,mouth=(.172,.056),ear=.92),
     J=dict(chin=1.406,headz=.012,shoulder=(.146,1.315,-.012),upperArm=.252,lowerArm=.228,hip=(.088,.862,0),knee=.458,ankle=.080,ankz=.0,hips=.905,spine=.995,chest=1.105,upperChest=1.215,neck=1.368,neckz=-.018,shin=.028),
     torso=[(.812,.800,.862,.170,.083,.098,-.002,2.1),(.876,.874,.908,.170,.094,.124,-.004,2.15),(.940,.950,.955,.156,.094,.098,.000,2.2),(1.022,1.032,1.026,.119,.084,.070,.003,2.2),(1.095,1.105,1.100,.123,.090,.072,.003,2.25),(1.165,1.170,1.165,.137,.098,.084,-.001,2.3),
            (1.235,1.235,1.228,.146,.100,.095,-.008,2.25),(1.280,1.283,1.270,.143,.092,.100,-.014,2.2),(1.322,1.330,1.316,.133,.077,.093,-.019,2.1),(1.354,1.370,1.356,.105,.055,.074,-.022,2.0),(1.370,1.400,1.384,.058,.040,.053,-.019,2.0),(1.394,1.425,1.408,.0475,.044,.047,-.010,2.0)],
     arm=[(.08,.049,.050,-.003,0),(.25,.045,.046,-.002,0),(.50,.040,.040,-.001,.001),(.75,.035,.036,0,.001),(.92,.033,.034,0,0),(1.06,.0325,.035,0,.001),(1.25,.033,.036,-.001,.002),(1.50,.029,.032,0,.001),(1.78,.0225,.026,0,0),(1.98,.0195,.0255,0,0)],
     hand=dict(L=.170,w=.0345,t=.0125,f=.0074),
     leg=[(.768,.088,.082,.082,.094,-.002),(.692,.089,.077,.080,.084,0),(.602,.088,.066,.072,.071,.002),(.523,.086,.055,.061,.059,.002),(.476,.085,.049,.055,.052,.000),(.436,.084,.046,.050,.050,-.002),(.387,.084,.045,.043,.053,-.006),(.316,.085,.048,.040,.059,-.009),(.236,.084,.041,.036,.048,-.009),(.156,.082,.031,.032,.035,-.007),(.099,.081,.027,.032,.032,-.005)],
     foot=.90,feat=dict(pec=0,bust=.034,glute=.022,calf=.003,delt=.002,clav=.004,abs=.001))
def mix(a,b,t):
    if isinstance(a,dict): return {k:mix(a[k],b[k],t) for k in a}
    if isinstance(a,(list,tuple)): return type(a)(mix(x,y,t) for x,y in zip(a,b))
    if isinstance(a,int): return a
    return a+(b-a)*t
FT=(1.10,1.13,1.20,1.32,1.28,1.18,1.12,1.06,1.03,1.02,1.12,1.22)
def weight(B,k):
    """胖瘦：k 从 -1 到 1，只改粗细，骨骼不动"""
    B=copy.deepcopy(B); q=k if k>0 else k*.42; belly=(.02,.05,.35,.75,.65,.3,.08,0,0,0,0,0)
    B['torso']=[(a,b,c,w*(1+(f-1)*q*.9),fr*(1+(f-1)*q)+max(0,k)*.045*bl,bk*(1+(f-1)*q),z,e) for (a,b,c,w,fr,bk,z,e),f,bl in zip(B['torso'],FT,belly)]
    B['arm']=[(t,rv*(1+q*f),rh*(1+q*f),dy-rv*q*f*.35,dz) for (t,rv,rh,dy,dz),f in zip(B['arm'],(.16,.26,.32,.28,.22,.22,.24,.20,.12,.08))]
    B['leg']=[(y,cx+rx*q*f*.12,rx*(1+q*f),rf*(1+q*f),rb*(1+q*f),z) for (y,cx,rx,rf,rb,z),f in zip(B['leg'],(.17,.22,.24,.20,.17,.16,.18,.20,.18,.14,.10))]
    h=B['head']; h['jaw']*=1+.16*q; h['cheek']*=1+.055*q; B['hand']['t']*=1+.12*q; B['hand']['f']*=1+.12*q; B['crotch']*=1; return B
def stretch(B,H):
    """身高：只改长度，粗细不变。腿占七成，躯干和手臂按比例跟上"""
    B=copy.deepcopy(B); J=B['J']; H0=J['chin']+B['hh']; d=H-H0; hh=B['hh']; hs=1+(H/H0-1)*.35; hipy=B['torso'][0][0]; neck=B['torso'][9][0]
    B['hh']=hh*hs; dh=B['hh']-hh; dl=(d-dh)*.62; dt=d-dh-dl; mp=lambda y:y*(1+dl/hipy) if y<=hipy else y+dl+dt*min(1,(y-hipy)/(neck-hipy)); ank=J['ankle']; ml=lambda y:mp(y) if y>.13 else y
    def leg(y): return ank+(y-ank)*((hipy+dl-ank)/(hipy-ank)) if y>ank else y
    m=lambda y:leg(y) if y<=hipy else mp(y)
    B['torso']=[(m(a),m(b),m(c),*r) for a,b,c,*r in B['torso']]; B['leg']=[(m(y),*r) for y,*r in B['leg']]
    for k in('chin','hips','spine','chest','upperChest','neck','knee'): J[k]=m(J[k])
    J['hip']=(J['hip'][0],m(J['hip'][1]),J['hip'][2]); s=J['shoulder']; J['shoulder']=(s[0],m(s[1]),s[2]); r=1+(H/H0-1); J['upperArm']*=r; J['lowerArm']*=r; h=B['hand']; h['L']*=1+(r-1)*.8; B['foot']*=1+(r-1)*.6; return B
# ---------- 两种风格 × 8 个体型
# heads 头身比; limb 四肢粗细; tor 躯干宽; sh 肩宽; neck 脖子; leg 腿占比增减; hand/foot 手脚; st 腰身拉直程度(儿童)
P_=lambda heads,limb,tor,sh,neck,leg,hand=1.,foot=1.,st=0.: dict(heads=heads,limb=limb,tor=tor,sh=sh,neck=neck,leg=leg,hand=hand,foot=foot,st=st)
STYLES={
 'anime':{'toddler':P_(4.0,1.10,1.02,.84,.86,-.045,1.0,1.02,.9),'child':P_(4.9,.88,.88,.84,.76,-.012,1.0,1.02,.7),'teen-male':P_(5.9,.76,.85,.86,.76,.020),'teen-female':P_(5.85,.76,.86,.90,.80,.022),
          'adult-male':P_(6.29,.80,.90,.887,.80,.022),'adult-female':P_(6.25,.80,.90,.887,.80,.022),'elder-male':P_(6.0,.76,.93,.86,.78,.005),'elder-female':P_(5.9,.82,.98,.90,.86,.000)},
 'chibi':{'toddler':P_(2.9,1.22,1.05,.84,.95,-.045,1.10,1.18,.9),'child':P_(3.4,1.02,.95,.84,.90,-.03,1.10,1.18,.7),'teen-male':P_(4.05,.90,.90,.88,.90,-.012,1.12,1.16),'teen-female':P_(4.0,.90,.91,.92,.92,-.012,1.12,1.16),
          'adult-male':P_(4.34,.92,.92,.906,.92,-.010,1.12,1.16),'adult-female':P_(4.32,.92,.92,.906,.92,-.010,1.12,1.16),'elder-male':P_(4.2,.88,.95,.88,.90,-.015,1.12,1.16),'elder-female':P_(4.1,.94,1.0,.92,.94,-.02,1.12,1.16)}}
# 身高(米), 女性程度, 是否女性脸, 眼高倍数, 眼宽倍数, 眼高位置, 鼻, 睫毛, 眉(长,粗), 脸颊, 下巴, 嘴宽
BODY={'toddler':(.95,.5,True,.98,1.06,.392,.24,.85,(.80,.0085),1.05,.95,.036),'child':(1.22,.5,True,1.0,1.04,.402,.30,.95,(.90,.0090),1.03,.93,.039),
 'teen-male':(1.64,.22,False,1.06,1.02,.412,.45,.95,(1.05,.0120),1.0,.95,.045),'teen-female':(1.57,.80,True,1.03,1.02,.410,.36,1.25,(1.0,.0085),1.0,.90,.041),
 'adult-male':(1.76,0,False,1.0,1.0,.415,.55,.95,(1.08,.0135),1.0,.98,.047),'adult-female':(1.64,1,True,1.0,1.0,.415,.42,1.25,(1.02,.0085),1.0,.90,.042),
 'elder-male':(1.69,.10,False,.72,.94,.420,.80,.70,(1.15,.0175),1.0,1.03,.050),'elder-female':(1.55,.92,True,.70,.94,.418,.55,.80,(1.02,.0105),1.03,.98,.043)}
NAMES={'toddler':'幼儿','child':'儿童','teen-male':'少年男','teen-female':'少年女','adult-male':'成年男','adult-female':'成年女','elder-male':'老年男','elder-female':'老年女'}
PRESETS=list(BODY); STYLE_NAMES={'anime':'动漫','chibi':'Q 版'}
HAIR={'toddler':('tuft0','#6b4a38'),'child':('bob','#3f3431'),'teen-male':('short0','#6a5140'),'teen-female':('long','#4a3a4c'),'adult-male':('short0','#54443c'),'adult-female':('bob','#9a6242'),'elder-male':('receding0','#c9c5c0'),'elder-female':('bun','#bdb8b6')}
def toon(name,style):
    """写实比例表 → 卡通比例。先在表格的身高下改比例，最后由 sc 整体缩放到目标身高"""
    H1,fm,fem,eh,ew,ey,nz,la,br,ck,jw,mo=BODY[name]; c=STYLES[style][name]; B=mix(male(),female(),fm); B['shorts']=3; B['sleeve']=0; J=B['J']; H=J['chin']+B['hh']; hh=H/c['heads']; young=c['st']>0; big=style=='chibi'
    cy=B['torso'][0][0]; ch=J['chin']; q=(H-hh)/ch; leg=cy*q*(1+c['leg']*2); top=H-hh; an=J['ankle']
    m=lambda y:(an+(y-an)*(leg-an)/(cy-an) if y>an else y) if y<=cy else leg+(y-cy)*(top-leg)/(ch-cy)
    k=c['limb']; t0,s0,n0=c['tor'],c['sh'],c['neck']; tw=[t0]*5+[t0*.7+s0*.3,s0,s0,s0,s0*1.02,n0*1.05,n0]; dp=.94*(t0/.9)**.7; td=[dp]*9+[dp*.98,n0*1.05,n0]; T=B['torso']; hipw=T[1][3]*t0
    st=lambda i,w:w+(hipw*(.97,.96,.94,.94,.93,.92,.90)[i]-w)*c['st']*.9 if i<7 and young else w
    B['torso']=[(m(a),m(b),m(z),st(i,w*u),f*v*(1+(.10*c['st'] if 1<i<5 else 0)),bk*v*(1-(.18*c['st'] if i in(0,1) else 0)),zc,e) for i,((a,b,z,w,f,bk,zc,e),u,v) in enumerate(zip(T,tw,td))]
    ex=lambda i:k+.10*max(0,1-i/4); B['leg']=[(m(y),cx*t0,rx*ex(i),rf*ex(i),rb*ex(i),zc) for i,(y,cx,rx,rf,rb,zc) in enumerate(B['leg'])]
    B['arm']=[(t,rv*k,rh*k,dy,dz) for t,rv,rh,dy,dz in B['arm']]
    for z in('chin','hips','spine','chest','upperChest','neck','knee'): J[z]=m(J[z])
    J['hip']=(J['hip'][0]*t0,m(J['hip'][1]),J['hip'][2]); S=J['shoulder']; J['shoulder']=(S[0]*s0,m(S[1]),S[2]); al=.5+.5*q; al*=(1-.10*c['st']); J['upperArm']*=al; J['lowerArm']*=al; h=B['hand']; h['L']*=c['hand']*al; h['w']*=c['hand']*al*.94*(1+.12*c['st']); h['t']*=al*c['hand']*.94*(1+.15*c['st']); h['f']*=al*c['hand']*.92*(1+.18*c['st']); B['foot']*=c['foot']*(.4+.6*q); B['hh']=hh; B['ls']*=q
    f=B['feat']; f.update(pec=f['pec']*.35*(not young),abs=0,clav=f['clav']*.4*(not young),bust={'adult-female':.027,'elder-female':.020,'teen-female':.006}.get(name,0),glute=f['glute']*(1 if name[:5]=='adult' else .55),delt=0)
    old=name[:5]=='elder'; eyew=(.232 if fem else .222)*ew; eyeh=((.215 if fem else .178)+(.012 if big else 0))*eh
    B['head']=dict(toon=1.,jaw=jw,cheek=ck*(1.02 if big else 1),nose=nz,brow=0 if fem else .006,ear=.92*(1.12 if old else 1),eye=(.168,ey,eyew,eyeh),tilt=-.02 if old else (.05 if fem else .03),mouth=(.138,mo))
    B['iris']=((.078 if fem else .072)*ew,(.112 if fem else .094)*(eh if not old else .82)); B['lash']=la; B['brow']=(br[0],.600 if fem else .572,br[1]); B['sc']=H1/H; B['name']=name; B['style']=style
    B['blush']=dict(toddler=.55,child=.45).get(name,dict(toddler=.50,child=.40).get(name.split('-')[0],.28 if fem else .12)); B['old']=old; return B
BODY.update({'toddler-boy':(.96,.35,False,1.12,1.04,.392,.26,.70,(.78,.0105),1.05,.97,.036),'toddler-girl':(.94,.65,True,1.0,1.08,.392,.22,1.05,(.80,.0075),1.05,.93,.035),
 'child-boy':(1.23,.35,False,1.14,1.02,.402,.32,.80,(.92,.0115),1.03,.95,.040),'child-girl':(1.21,.65,True,1.02,1.05,.402,.28,1.15,(.90,.0080),1.03,.91,.038)})
for _s in STYLES.values():
    for _a in('toddler','child'):
        for _g in('boy','girl'): _s[f'{_a}-{_g}']=_s[_a]
def get(i,height=None,w=0,style=None):
    if not style: B=dict(zip(('adult-male','adult-female'),(male,female)))[i](); sc=1.
    else: B=toon(i,style); sc=B['sc']
    B=weight(B,w) if w else B; return stretch(B,height/sc) if height else B
