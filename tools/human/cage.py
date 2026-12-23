"""人体控制网格：一套固定布线，顶点位置由体型参数算出。单位米，Y 朝上，面朝 +Z，T 字姿势，左侧为 +X。"""
import numpy as np, math
from scipy.interpolate import PchipInterpolator, CloughTocher2DInterpolator
PI=math.pi; N=20
def A(*x): return np.array(x,float)
def st(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
class Cage:
    def __init__(s): s.P=[];s.W=[];s.F=[];s.M=[];s.UV=[];s.mark={}
    def v(s,p,w): s.P.append(np.asarray(p,float)); s.W.append(w); return len(s.P)-1
    def f(s,idx,mat,uv,flip=False):
        if flip: idx,uv=idx[::-1],uv[::-1]
        s.F.append(tuple(idx)); s.M.append(mat); s.UV.append([tuple(u) for u in uv])
    def tube(s,a,b,mat,chart,v0,v1,flip,u0=0,skip=()):
        n=len(a)
        for i in range(n):
            if i in skip: continue
            j=(i+1)%n; s.f([a[i],a[j],b[j],b[i]],mat,[chart(i/n,v0),chart((i+1)/n,v0),chart((i+1)/n,v1),chart(i/n,v1)],flip)
def rect(x,y,w,h): return lambda u,v:(x+u*w,y+v*h)
# 贴图展开：互不重叠的矩形
UVR=dict(torso=rect(.01,.01,.48,.30),head=rect(.51,.01,.48,.40),armL=rect(.01,.33,.15,.40),armR=rect(.17,.33,.15,.40),legL=rect(.34,.43,.15,.56),legR=rect(.51,.43,.15,.56),
 handL=rect(.68,.43,.15,.27),handR=rect(.84,.43,.15,.27),faceL=rect(.68,.72,.10,.10),faceR=rect(.79,.72,.10,.10),mouth=rect(.68,.84,.10,.10),earL=rect(.79,.84,.09,.10),earR=rect(.89,.84,.09,.10))
TH=np.radians([0,9.6,27,48.6,70,92,110,128,145,162,180]); EV=np.linspace(0,PI,11)
def colang(k): # k=0 躯干均匀, 1 头部
    a=EV*(1-k)+TH*k; return np.r_[a,2*PI-a[9:0:-1]]
def ring(yf,yb,w,f,b,zc=0,e=2.,k=0.,th=None):
    t=colang(k) if th is None else th; s,c=np.sin(t),np.cos(t); q=2/e; x=w*np.sign(s)*abs(s)**q; z=np.where(c>0,f,b)*np.sign(c)*abs(c)**q+zc; y=yb+(yf-yb)*(1+c)/2; return np.stack([x,y,z],1)
def head_rows(p):
    """头部各环 (yf,yb,w,zf,zb,e)，以头高为 1，下巴 0，头顶 1"""
    j=p['jaw']; ch=p['cheek']; d=p['brow']
    R=[(.050,.20,.225,.12,-.275,2.),(.000,.27,.255*j,.285,-.350,1.62),(.034,.325,.292*j,.376,-.400,1.66),(.105,.365,.330*(.5+.5*j)*ch,.384,-.430,1.80),(.180,.405,.356*ch,.400,-.450,1.98),(.288,.445,.376*ch,.404,-.462,2.15),
            (.355,.490,.386,.397,-.472,2.25),(.445,.545,.392,.392+d*.2,-.475,2.25),(.535,.605,.394,.402+d,-.475,2.2),(.630,.67,.390,.410+d,-.465,2.15),(.745,.755,.366,.388,-.432,2.05),(.872,.862,.288,.302,-.342,2.),(.962,.955,.160,.165,-.200,2.)]
    k=p.get('toon',0)
    if k:  # 卡通头：脸短、眼睛位置低、下巴尖、颅顶圆
        T=[(.040,.19,.200,.12,-.265,2.),(.000,.26,.262*j,.290,-.350,1.62),(.024,.315,.312*j,.372,-.405,1.68),(.080,.350,.356*(.5+.5*j)*ch,.386,-.435,1.86),(.140,.385,.386*ch,.396,-.458,2.05),(.205,.42,.404*ch,.402,-.472,2.2),
           (.275,.455,.412,.400,-.482,2.25),(.415,.525,.416,.396,-.486,2.25),(.560,.605,.414,.406+d*.5,-.486,2.2),(.655,.68,.406,.410+d*.5,-.476,2.15),(.765,.765,.378,.388,-.442,2.05),(.880,.868,.296,.304,-.350,2.),(.964,.957,.165,.170,-.205,2.)]
        R=[tuple(a+(b-a)*k for a,b in zip(x,y)) for x,y in zip(R,T)]
    return R
def head_fn(p):
    R=np.array(head_rows(p)); v=np.arange(len(R)); I=[PchipInterpolator(v,R[:,i]) for i in range(6)]
    def H(vv,t):
        yf,yb,w,f,b,e=(i(vv) for i in I); s,c=np.sin(t),np.cos(t); q=2/e; return np.stack([w*np.sign(s)*abs(s)**q,yb+(yf-yb)*(1+c)/2,np.where(c>0,f*abs(c)**q,b*abs(c)**q)],-1)
    a,b=np.meshgrid(np.linspace(0,12,60),np.radians(np.linspace(-80,80,60))); P=H(a,b).reshape(-1,3); Z=CloughTocher2DInterpolator(P[:,:2],P[:,2])
    n=p['nose']
    def z(x,y): x=np.asarray(x,float);y=np.asarray(y,float); r=Z(x,y); r=np.where(np.isnan(r),0,r); return r+nose(x,y,n,p.get('toon',0))-.012*np.exp(-((abs(x)-p['eye'][0])/.10)**2-((y-p['eye'][1])/.09)**2)*(1-.6*p.get('toon',0))
    return H,z
def nose(x,y,n,k=0): # 鼻梁 + 鼻尖；卡通版只留一个小尖
    c=.292-.072*k; t=np.exp(-((x)/(.031-.008*k))**2-((y-c)/np.where(y>c,.045-.012*k,.022-.004*k))**2)*.088*n; b=np.exp(-(x/.026)**2)*st(c-.02,c+.01,y)*(1-st(.36,.52,y))*.022*n*(1-.8*k); return t+b
EYE8=np.radians([225,270,315,0,45,90,135,180])  # 与眼眶方块边界的顺序对应
def eye_curve(p,ang,sc=1.,blink=0.,low=0.):
    """左眼轮廓点（头高=1）。ang 0=外眼角, 90=上"""
    ex,ey,ew,eh=p['eye']; c,s=np.cos(ang),np.sin(ang); x=ex+ew/2*np.sign(c)*abs(c)**.8*sc; up=s>0
    t=(x-ex)/(ew/2); tilt=p['tilt']*t*ew/2
    yu=ey+eh*.52*abs(s)**.75*sc; yl=ey-eh*.48*abs(s)**.95*sc; yl2=ey-eh*.30*abs(s)**.95
    y=np.where(up,yu*(1-blink)+yl2*blink,yl*(1-blink)+yl2*blink+low*eh*.25*abs(s)); return x,y+tilt
MOUTH=dict(x=(0,)) 
def mouth_curve(p,ang,inner,m):
    """m: (张开高, 半宽倍数, 嘴角上移, 上唇上移)"""
    op,wd,cor,upl=m; w=p['mouth'][1]*wd*(1 if inner else 1.22); c,s=np.cos(ang),np.sin(ang); x=w*np.sign(c)*abs(c)**.8; y=p['mouth'][0]+cor*(abs(x)/w)**2*.03
    th=0 if inner else .020-.009*p.get('toon',0); gap=.0012 if inner else 0
    return x,np.where(s>=0,y+(gap+th+upl*.02)*abs(s)**.7+op*.10*abs(s)**.7,y-(gap+th*1.1)*abs(s)**.7-op*.165*abs(s)**.7)
def wmix(*a):
    d={}
    for b,x in a:
        if x>0: d[b]=d.get(b,0)+x
    t=sum(d.values()); return {k:x/t for k,x in d.items()}
def build(B,ex=None):
    """B: 体型表 (bodies.py)；ex: 表情参数。返回 Cage 和关节"""
    ex=dict(blinkL=0,blinkR=0,lowL=0,lowR=0,mouth=(0,1,0,0))|(ex or {}); C=Cage(); J=B['J']; J['fingers']={}; hh=B['hh']; hp=B['head']; chin=J['chin']; hz=J['headz']
    # ---- 躯干
    rows=[]; T=B['torso']; sw=[[('hips',1)],[('hips',1)],[('hips',.85),('spine',.15)],[('hips',.25),('spine',.75)],[('spine',.65),('chest',.35)],[('chest',.75),('spine',.1),('upperChest',.15)],[('chest',.35),('upperChest',.65)],[('upperChest',1)],[('upperChest',1)],[('upperChest',.95),('neck',.05)],[('upperChest',.5),('neck',.5)],[('neck',.85),('upperChest',.1),('head',.05)]]
    for i,(yf,yb,ys,w,f,b,zc,e) in enumerate(T):
        R=ring(yf,yb,w,f,b,zc,e); t=colang(0); R[:,1]+=(ys-(yf+yb)/2)*np.sin(t)**2; ids=[]
        for j in range(N):
            w0=list(sw[i]); s=math.sin(t[j]); sd='left' if s>0 else 'right'; a=abs(s)
            if i==0: w0=[('hips',.55),(sd+'UpperLeg',.45*min(1,a*3) if a>.05 else 0)]
            if i==1: w0=[('hips',1),(sd+'UpperLeg',.22*a)]
            if 6<=i<=9: k=(.0,.35,.6,.5)[i-6]*st(.55,1,a); w0=[(q,x*(1-k)) for q,x in w0]+[(sd+'Shoulder',k*.7),(sd+'UpperArm',k*.3)]
            if i==6: k=.25*st(.75,1,a); w0=[(q,x*(1-k)) for q,x in w0]+[(sd+'UpperArm',k)]
            ids.append(C.v(R[j],wmix(*w0)))
        rows.append(ids)
    nT=len(rows)
    # ---- 头
    H,Z=head_fn(hp); O=A(0,chin,hz); HR=[]
    for i in range(13):
        k=st(-1,3,i); t=colang(k); wm=(0,0,.5,1,1,.25,0,0,0,0,0,0,0)[i]*np.radians(6.5)*A(0,1,.45,0,0,0,0,0,0,0,0); t=t+np.r_[wm,-wm[9:0:-1]]; em=hp.get('toon',0)*(0,0,0,0,0,.5,1,1,1,.6,.2,0,0)[i]*np.radians(A(0,-5.2,-1,8.5,4,0,0,0,0,0,0)); t=t+np.r_[em,-em[9:0:-1]]; t=np.where(t>PI,t-2*PI,t); P=H(np.full(N,float(i)),t); fr=np.cos(t)>.15; P[fr,2]+=nose(P[fr,0],P[fr,1],hp['nose'],hp.get('toon',0)); a=[('head',1)] if i>1 else [('head',(.55,.9)[i]),('neck',(.45,.1)[i])]; HR.append([C.v(O+hh*q,wmix(*a)) for q in P])
    allr=rows+HR; AH=range(6,9); tor=UVR['torso']; hed=UVR['head']
    for i in range(len(allr)-1):
        hd=i>=nT-1; r=i-nT; ch,v0,v1=(hed,(r+1)/14,(r+2)/14) if hd else (tor,i/(nT-1),(i+1)/(nT-1))
        for j in range(N):
            j2=(j+1)%N
            if not hd and i in AH and j in(4,5,14,15): continue
            if hd and r in(6,7) and j in(1,2,17,18): continue
            if hd and r in(3,4) and j in(19,0): continue
            if hd and r in(6,7) and j in(5,14): continue
            mat='suit' if i<9 else 'skin'
            u=lambda q:((q+10)%20)/20; u0=u(j); C.f([allr[i][j],allr[i][j2],allr[i+1][j2],allr[i+1][j]],mat,[ch(u0,v0),ch(u0+.05,v0),ch(u0+.05,v1),ch(u0,v1)])
    top=C.v(O+hh*A(0,.994,-.02),{'head':1})
    for j in range(N): u0=((j+10)%20)/20; C.f([HR[12][j],HR[12][(j+1)%N],top],'skin',[hed(u0,13/14),hed(u0+.05,13/14),hed(u0+.025,1)])
    # ---- 眼睛
    pol=lambda ch,r:(lambda u,v:ch(.5+r(v)*math.cos(2*PI*u),.5+r(v)*math.sin(2*PI*u)))
    for sd,s,bl,lo in(('left',1,ex['blinkL'],ex['lowL']),('right',-1,ex['blinkR'],ex['lowR'])):
        c=[1,2,3] if s>0 else [19,18,17]; L=[HR[6][c[0]],HR[6][c[1]],HR[6][c[2]],HR[7][c[2]],HR[8][c[2]],HR[8][c[1]],HR[8][c[0]],HR[7][c[0]]]
        def loop(sc,dz,blk,flat=0):
            x,y=eye_curve(hp,EYE8,sc,blk,lo); z=Z(x,y); zc=float(Z(hp['eye'][0],hp['eye'][1])); z=z*(1-flat)+zc*flat+dz; return [C.v(O+hh*A(s*a,b,d),{'head':1}) for a,b,d in zip(x,y,z)]
        ch=pol(UVR['face'+('L' if s>0 else 'R')],lambda v:.5-.48*v)
        l1=loop(1.28-.12*hp.get('toon',0),.001,bl*.55); l2=loop(1.0,.003,bl); l3=loop(.99,-.012,bl); l4=loop(1.10,-.040,0,.5); fl=s<0
        for a,b,m,v0,v1 in((L,l1,'skin',0,.3),(l1,l2,'skin',.3,.55),(l2,l3,'skin',.55,.65),(l3,l4,'white',.65,.8)): C.tube(a,b,m,ch,v0,v1,fl)
        cc=C.v(O+hh*A(s*hp['eye'][0],hp['eye'][1],float(Z(hp['eye'][0],hp['eye'][1]))-.045),{'head':1})
        for i in range(8): C.f([l4[i],l4[(i+1)%8],cc],'white',[ch(i/8,.8),ch((i+1)/8,.8),ch(0,1.04)],fl)
        C.mark['eye'+sd]=l2
    # ---- 嘴
    L=[HR[3][19],HR[3][0],HR[3][1],HR[4][1],HR[5][1],HR[5][0],HR[5][19],HR[4][19]]; ch=pol(UVR['mouth'],lambda v:.5-.48*v)
    def mloop(inner,dz,sc=1):
        x,y=mouth_curve(hp,EYE8,inner,ex['mouth']); z=Z(x,y)+dz; return [C.v(O+hh*A(a*sc,b,d),{'head':1}) for a,b,d in zip(x,y,z)]
    op=ex['mouth'][0]  # 张嘴时下巴跟着往下
    for i,k in((3,.085),(2,.075),(1,.05)):
        for j in(17,18,19,0,1,2,3): C.P[HR[i][j]][1]-=op*k*hh*(1 if j in(19,0,1) else .6 if j in(18,2) else .25)
    for j,sg in((1,1),(19,-1)): C.P[HR[4][j]][0]+=sg*max(0,ex['mouth'][1]-1)*.075*hh; C.P[HR[5][j]][0]+=sg*max(0,ex['mouth'][1]-1)*.05*hh
    m1=mloop(False,.003); m2=mloop(True,.003); m3=mloop(True,-.022,.90); m4=mloop(True,-.10,.70)
    for a,b,m,v0,v1 in((L,m1,'skin',0,.3),(m1,m2,'skin',.3,.55),(m2,m3,'mouth',.55,.7),(m3,m4,'mouth',.7,.9)): C.tube(a,b,'lip' if (a is m1) else m,ch,v0,v1,False)
    C.f(m4,'mouth',[ch(i/8,.9) for i in range(8)]); C.mark['mouth']=m2
    # ---- 耳朵
    for s in(1,-1):
        c=[5,6] if s>0 else [15,14]; L=[HR[6][c[0]],HR[6][c[1]],HR[7][c[1]],HR[8][c[1]],HR[8][c[0]],HR[7][c[0]]]; ch=pol(UVR['ear'+('L' if s>0 else 'R')],lambda v:.5-.48*v)
        base=np.mean([C.P[i] for i in L],0); ec=(base-O)/hh; ec[0]=abs(ec[0]); out=A(.80,0,-.60)*1; e=hp['ear']; ang=np.radians([250,300,0,60,115,180])
        def er(k,o,dy=0): return [C.v(O+hh*A(s*(ec[0]+o*out[0]+.02*math.cos(a)*k*0),ec[1]+dy+.098*e*k*math.sin(a)*(1. if math.sin(a)>0 else .95),ec[2]+o*out[2]-.055*e*k*math.cos(a)),{'head':1}) for a in ang]
        e1=er(.72,.012); e2=er(.98,.055,.008); e3=er(.90,.075,.008); e4=er(.58,.045,.004)
        for a,b,v0,v1 in((L,e1,0,.3),(e1,e2,.3,.5),(e2,e3,.5,.65),(e3,e4,.65,.85)): C.tube(a,b,'skin',ch,v0,v1,s<0)
        C.f(e4,'skin',[ch(i/6,.85) for i in range(6)],s<0)
    # ---- 手臂和手
    for sd,s in(('left',1),('right',-1)):
        c=[4,5,6] if s>0 else [16,15,14]; R=rows; L=[R[9][c[1]],R[9][c[2]],R[8][c[2]],R[7][c[2]],R[6][c[2]],R[6][c[1]],R[6][c[0]],R[7][c[0]],R[8][c[0]],R[9][c[0]]]
        S=A(*J['shoulder']); LA=J['upperArm']; LF=J['lowerArm']; an=np.arange(10)*PI/5; ch=UVR['arm'+sd[0].upper()]; prev=L; ua,la,hd,sh=(sd+x for x in('UpperArm','LowerArm','Hand','Shoulder')); fl=s>0
        AR=B['arm']; nA=len(AR)
        for i,(t,rv,rh,dy,dz) in enumerate(AR):
            x=S[0]+(t*LA if t<=1 else LA+(t-1)*LF); q=[C.v(A(s*(x-(.018*math.cos(a)*(1-min(1,t*4)))),S[1]+dy+rv*math.cos(a),S[2]+dz-rh*math.sin(a)),wmix((sh,max(0,.42-t*2.2)),(ua,st(-.35,.18,t)*(1-st(.80,1.20,t))),(la,st(.80,1.20,t)*(1-st(1.88,2.08,t))),(hd,st(1.88,2.08,t)))) for a in an]
            C.tube(prev,q,'suit' if i<B['sleeve'] else 'skin',ch,i/nA,(i+1)/nA,fl); prev=q
        Wx=S[0]+LA+LF; h=B['hand']; hl=h['L']; y0=S[1]; z0=S[2]; pw=h['w']; th=h['t']; hc=UVR['hand'+sd[0].upper()]
        # 顺序: 手背 5 点(前→后) + 手心 5 点(后→前)；对应手臂环 8,9,0,1,2 | 3,4,5,6,7
        prev=prev[8:]+prev[:8]; hr=[prev]
        for t,wk,tk,dz in((.13,.80,1.10,.000),(.30,1.0,1.08,.004),(.49,1.0,.88,.004)):
            zz=np.linspace(1,-1,5)*pw*wk; arch=(1-np.linspace(-1,1,5)**2)*.22*th; kx=A(.0,.012,.008,-.006,-.030)*hl*(t/.49)**2
            q=[C.v(A(s*(Wx+t*hl+kx[i]),y0+th*tk*.85+arch[i],z0+dz+zz[i]),{hd:1}) for i in range(5)]+[C.v(A(s*(Wx+t*hl+kx[i]),y0-th*tk*1.0+arch[i]*.4,z0+dz+zz[i]),{hd:1}) for i in range(4,-1,-1)]; hr.append(q)
        for k in range(3): C.tube(hr[k],hr[k+1],'skin',lambda u,v:hc(u*.6,v*.4),k/3,(k+1)/3,fl,skip=(9,) if k==1 else ())
        def finger(loop,o,d,up,Ln,rad,bones,u0,rt=1.):
            d=d/np.linalg.norm(d); sdv=np.cross(up,d); sdv/=np.linalg.norm(sdv); up2=np.cross(d,sdv); lq=np.array([C.P[i] for i in loop]); sdv*=np.sign((lq[0]-lq[1])@sdv); up2*=np.sign((lq[0]-lq[3])@up2); pr=loop; nn=8; js=[0,.46,.76]
            for i,(t,rk) in enumerate(((.12,1.0),(.36,.93),(.47,.98),(.60,.88),(.76,.90),(.88,.80),(.97,.62))):
                c=o+d*t*Ln; r=rad*rk; b=[(bones[0],1-st(.36,.56,t)),(bones[1],st(.36,.56,t)*(1-st(.68,.84,t))),(bones[2],st(.68,.84,t))]; q=[C.v(c+sdv*x*r+up2*y*r*.92,wmix(*b)) for x,y in((1,1),(-1,1),(-1,-1),(1,-1))]
                C.tube(pr,q,'skin',lambda u,v:hc(u0+u*.19,.42+v*.56),i/nn,(i+1)/nn,fl); pr=q
            C.f(pr,'skin',[hc(u0+.19*u,.99) for u in(0,.25,.5,.75)],fl)
        fb=lambda n:[sd+n+x for x in('Proximal','Intermediate','Distal')]; K=hr[3]; FJ=J['fingers'][sd]={}
        up=A(0,1,0)
        for fi,(nm,Lf,rf,sp) in enumerate((('Index',.40,.98,.05),('Middle',.445,1.,.012),('Ring',.41,.95,-.028),('Little',.32,.82,-.075))):
            lp=[K[fi],K[fi+1],K[8-fi],K[9-fi]]; o=np.mean([C.P[i] for i in lp],0); d=A(s,-.02,sp); d/=np.linalg.norm(d); Ln=Lf*hl; 
            finger(lp,o,d,up,Ln,h['f']*rf,fb(nm),fi*.2)
            FJ[nm]=[o+d*Ln*t for t in(-.02,.46,.76)]+[o+d*Ln]
        lp=[hr[2][0],hr[1][0],hr[1][9],hr[2][9]]; o=np.mean([C.P[i] for i in lp],0)+A(-s*.10*hl,0,-.10*hl); d=A(s*.70,-.22,.70); d/=np.linalg.norm(d); Ln=.50*hl; upv=A(s*.15,.75,.35)
        # 拇指
        sdv=np.cross(d,upv); sdv/=np.linalg.norm(sdv); up2=np.cross(sdv,d); up2*=np.sign(up2[1]); ax=np.array([C.P[i] for i in lp])-np.mean([C.P[i] for i in lp],0); 
        if (ax[0]@sdv)<0: sdv=-sdv
        pr=lp; bs=[sd+'Thumb'+x for x in('Metacarpal','Proximal','Distal')]
        for i,(t,rk) in enumerate(((.36,1.22),(.52,1.06),(.63,1.08),(.74,1.0),(.86,.98),(.97,.70))):
            c=o+d*t*Ln; r=h['f']*rk*1.06; w=wmix((hd,.4*(1-st(.3,.5,t))),(bs[0],1-st(.44,.62,t)),(bs[1],st(.44,.62,t)*(1-st(.70,.84,t))),(bs[2],st(.70,.84,t))); q=[C.v(c+sdv*x*r+up2*y*r*.88,w) for x,y in((1,1),(-1,1),(-1,-1),(1,-1))]
            C.tube(pr,q,'skin',lambda u,v:hc(.80+u*.19,.42+v*.56),i/7,(i+1)/7,not fl); pr=q
        C.f(pr,'skin',[hc(.80+.19*u,.99) for u in(0,.25,.5,.75)],not fl); FJ['Thumb']=[o+d*Ln*t for t in(.08,.52,.77)]+[o+d*Ln]
    # ---- 腿和脚
    cr=[]
    a,b=C.P[rows[0][0]],C.P[rows[0][10]]
    for k,t in enumerate((.25,.5,.75)): p=a*(1-t)+b*t; p[1]-=B['crotch']*math.sin(PI*t)*1.; cr.append(C.v(p,{'hips':.7,'leftUpperLeg':.15,'rightUpperLeg':.15}))
    ph=np.radians(-90+2*360/14+np.arange(14)*360/14)
    for sd,s in(('left',1),('right',-1)):
        half=[rows[0][j if s>0 else (20-j)%20] for j in range(11)]; prev=half+[cr[2],cr[1],cr[0]]; ch=UVR['leg'+sd[0].upper()]; fl=s>0; ul,ll,ft,te=(sd+x for x in('UpperLeg','LowerLeg','Foot','Toes'))
        hx=J['hip'][0]; LG=B['leg']; ky=J['knee']; ay=J['ankle']; nL=len(LG)+8
        for i,(y,cx,rx,rf,rb,zc) in enumerate(LG):
            k=st(ky+.09,ky-.07,y) if False else 1-st(ky-.075*B['ls'],ky+.075*B['ls'],y); an=1-st(ay-.01,ay+.07*B['ls'],y); up=(y>LG[1][0]-1e-6)
            w=wmix(('hips',.16 if i==0 else .04 if i==1 else 0),(ul,1-k),(ll,k*(1-an)),(ft,k*an)); q=[C.v(A(s*(cx+rx*math.sin(a)),y,zc+(rf if math.cos(a)>0 else rb)*math.cos(a)),w) for a in ph]
            C.tube(prev,q,'suit' if i<B['shorts'] else 'skin',ch,i/nL,(i+1)/nL,fl); prev=q
        fs=B['foot']; cx=LG[-1][1]
        # 脚: 脚背点(高,前后), 脚底点(高,前后), 半宽, 脚趾骨权重
        for i,(yf,zf,yb,zb,rx,tw) in enumerate(((.089,.038,.040,-.050,.0345,0),(.080,.060,.008,-.036,.036,0),(.069,.086,.000,.010,.0375,0),(.057,.112,0,.062,.042,0),(.0435,.142,0,.122,.0465,.55),(.034,.168,0,.158,.043,1),(.0265,.188,.002,.182,.035,1),(.0205,.200,.006,.195,.022,1))):
            q=[]
            for a in ph:
                sn,cs=math.sin(a),math.cos(a); qx=np.sign(sn)*abs(sn)**(.85 if 1<i<7 else 1); t=(1+np.sign(cs)*abs(cs)**(.8 if i>1 else 1))/2; yy=yb+(yf-yb)*t; zz=zb+(zf-zb)*t-.022*max(0,sn)*(i>=4)
                q.append(C.v(A(s*(cx+.004*(i>1)+fs*(rx*qx)),max(0.,yy*fs),J['ankz']+zz*fs),wmix((ft,1-tw),(te,tw))))
            C.tube(prev,q,'skin',ch,(len(LG)+i)/nL,(len(LG)+i+1)/nL,fl); prev=q
        pr=[(1,2),(0,3),(13,4),(12,5),(11,6),(10,7),(9,8)]
        for (a,b),(c2,d) in zip(pr,pr[1:]): C.f([prev[a],prev[b],prev[d],prev[c2]],'skin',[ch(.1*k,1) for k in range(4)],fl)
    C.fing=J['fingers']; C.P=np.array(C.P); C.Z=Z; C.O=O; C.hh=hh; return C
