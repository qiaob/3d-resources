import numpy as np, math
from scipy.interpolate import CubicSpline, PchipInterpolator
from tex import COL
V=lambda *a: np.array(a,float)
# ---------- 骨骼 (名字, 父, 世界坐标) ; +X=角色左, +Y=上, +Z=前
BONES=[('Root',None,(0,0,0)),('Hips','Root',(0,.27,0)),('Spine','Hips',(0,.33,0)),('Chest','Spine',(0,.41,0)),('Neck','Chest',(0,.50,0)),('Head','Neck',(0,.535,0))]
for s,k in(('L',1),('R',-1)):
    BONES+=[(f'Shoulder_{s}','Chest',(.03*k,.47,0)),(f'UpperArm_{s}',f'Shoulder_{s}',(.075*k,.463,0)),(f'LowerArm_{s}',f'UpperArm_{s}',(.165*k,.373,0)),(f'Hand_{s}',f'LowerArm_{s}',(.247*k,.291,0)),
    (f'UpperLeg_{s}','Hips',(.055*k,.25,0)),(f'LowerLeg_{s}',f'UpperLeg_{s}',(.058*k,.15,.004)),(f'Foot_{s}',f'LowerLeg_{s}',(.06*k,.055,-.005)),
    (f'Ear_{s}','Head',(.135*k,.93,-.02)),(f'EarTip_{s}',f'Ear_{s}',(.165*k,1.01,-.02)),
    (f'HairSide1_{s}','Head',(.225*k,.74,.07)),(f'HairSide2_{s}',f'HairSide1_{s}',(.232*k,.62,.075)),
    (f'Eye_Open_{s}','Head',(.094*k,.665,.19)),(f'Eye_Closed_{s}','Head',(.094*k,.665,.19)),(f'Eye_Happy_{s}','Head',(.094*k,.665,.19)),(f'Brow_{s}','Head',(.092*k,.755,.19))]
BONES+=[('Mouth_Smile','Head',(0,.592,.2)),('Mouth_Open','Head',(0,.592,.2)),('Mouth_O','Head',(0,.592,.2)),
 ('HairFront','Head',(0,.88,.17)),('HairBack','Head',(0,.72,-.18)),('Ahoge1','Head',(0,.965,.02)),('Ahoge2','Ahoge1',(.02,1.035,.02))]
TP=[(0,.285,-.07),(.03,.245,-.17),(.10,.27,-.29),(.18,.40,-.37),(.235,.56,-.39),(.26,.71,-.37),(.285,.84,-.395),(.315,.93,-.45),(.35,.985,-.52)]
BONES+=[(f'Tail{i+1}',f'Tail{i}' if i else 'Hips',TP[i]) for i in range(7)]
BONES+=[(p,'Root',(0,0,0)) for p in('Prop_Acorn','Prop_Cup','Prop_Table','Prop_Cushion','Prop_Spear')]+[('Spear_Tassel1','Prop_Spear',(0,.415,0)),('Spear_Tassel2','Spear_Tassel1',(0,.36,0))]
NAMES=[b[0] for b in BONES]; IDX={n:i for i,n in enumerate(NAMES)}; PAR=[IDX[b[1]] if b[1] else -1 for b in BONES]; POS=np.array([b[2] for b in BONES],float)
HIDE=[f'Eye_{a}_{s}' for a in('Closed','Happy') for s in 'LR']+['Mouth_Open','Mouth_O','Prop_Acorn','Prop_Cup','Prop_Table','Prop_Cushion','Prop_Spear']
# ---------- 网格构建
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.w=[];s.n=0;s.tag=[];s.part=[]
    def add(s,v,f,uv,w,tag=''):
        s.part+=[len(s.v)]*len(v);s.v.append(v);s.f.append(np.asarray(f)+s.n);s.uv.append(uv);s.w.append(w);s.tag+= [tag]*len(v);s.n+=len(v)
    def done(s):
        s.v=np.concatenate(s.v);s.f=np.concatenate(s.f);s.uv=np.concatenate(s.uv);s.w=np.concatenate(s.w);s.tag=np.array(s.tag)
        n=np.zeros_like(s.v);a,b,c=(s.v[s.f[:,i]] for i in range(3));fn=np.cross(b-a,c-a)
        for i in range(3): np.add.at(n,s.f[:,i],fn)
        # 同一部件内重合的点共用法线(收尖处)
        _,iv=np.unique(np.c_[np.round(s.v,6),s.part],axis=0,return_inverse=True); iv=iv.ravel(); g=np.zeros((iv.max()+1,3)); np.add.at(g,iv,n); n=g[iv]; L=np.linalg.norm(n,axis=1,keepdims=True)
        s.nrm=np.where(L>1e-10,n/np.maximum(L,1e-10),[0,1,0]); s.nrm/=np.linalg.norm(s.nrm,axis=1,keepdims=True); return s
def weights(t,kn):
    t=np.atleast_1d(t); W=np.zeros((len(t),len(NAMES)))
    if isinstance(kn,str): W[:,IDX[kn]]=1; return W
    ks=[k[0] for k in kn]
    for i,(k,b) in enumerate(kn):
        e=np.zeros(len(kn)); e[i]=1; x=np.interp(t,ks,e); W[:,IDX[b]]+=x*x*(3-2*x)
    return W/W.sum(1,keepdims=True)
def flipfix(v,f):
    a,b,c=(v[f[:,i]] for i in range(3)); return f if np.einsum('ij,ij->i',a-v.mean(0),np.cross(b-v.mean(0),c-v.mean(0))).sum()>0 else f[:,::-1]
def tube(M,P,rb,rn,col,kn,N=(0,0,1),seg=16,n=14,power=1.,vr=(0,1),tag='',round_ends=False,closed=False):
    P=np.array(P,float); k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; k/=k[-1]
    t=np.linspace(0,1,n) if not round_ends else (1-np.cos(np.linspace(0,np.pi,n)))/2
    cs=CubicSpline(k,P,bc_type='periodic' if closed else 'natural'); c=cs(t); T=cs(t,1); T/=np.linalg.norm(T,axis=1,keepdims=True)
    def rad(r):
        r=np.array(r,float); return PchipInterpolator(k if len(r)==len(k) else np.linspace(0,1,len(r)),r)(t)
    rb,rn=rad(rb),rad(rn)
    if round_ends: e=np.sqrt(np.clip(1-(2*t-1)**2,0,1)); 
    if round_ends: rb,rn=rb*e,rn*e
    N=np.broadcast_to(N(c) if callable(N) else np.array(N,float),c.shape); B=np.cross(T,N);B/=np.linalg.norm(B,axis=1,keepdims=True);Nn=np.cross(B,T)
    th=np.arange(seg)/seg*2*np.pi; cc=np.sign(np.cos(th))*abs(np.cos(th))**power; ss=np.sign(np.sin(th))*abs(np.sin(th))**power
    if closed: c,rb,rn,B,Nn,t=(x[:-1] for x in(c,rb,rn,B,Nn,t)); n-=1
    v=(c[:,None]+rb[:,None,None]*cc[None,:,None]*B[:,None]+rn[:,None,None]*ss[None,:,None]*Nn[:,None]).reshape(-1,3)
    f=[]
    for i in range(n if closed else n-1):
        for j in range(seg):
            a=i*seg+j;b=i*seg+(j+1)%seg;p=((i+1)%n)*seg+j;q=((i+1)%n)*seg+(j+1)%seg; f+=[(a,b,q),(a,q,p)]
    tt=np.repeat(t,seg)
    if not closed:
        v=np.r_[v,c[:1],c[-1:]]; tt=np.r_[tt,0,1]
        for j in range(seg): f+=[(n*seg,(j+1)%seg,j),(n*seg+1,(n-1)*seg+j,(n-1)*seg+(j+1)%seg)]
    uv=np.stack([np.full(len(v),COL[col]),np.clip(vr[0]+(vr[1]-vr[0])*tt,.004,.996)],1)
    M.add(v,flipfix(v,np.array(f)),uv,weights(tt,kn),tag)
def ball(M,c,r,col,bone,vr=(0,1),seg=16,tag='',ax=(0,1,0),N=(0,0,1)):
    c=V(*c);a=V(*ax)/np.linalg.norm(ax); tube(M,[c-a*r[1],c,c+a*r[1]],[r[0]]*3,[r[2]]*3,col,bone,N=N,seg=seg,n=11,round_ends=True,vr=vr[::-1],tag=tag)
# ---------- 头型(解析), y -> 横截面
CY,A,Bu,Bd,Cz=.725,.225,.215,.205,.205
def hsec(sy):
    lo=np.clip(-sy,0,1); tx=1+.05*np.exp(-((sy+.38)/.25)**2)-.24*lo**2.2; tz=1-.10*lo**2; return tx,tz
def head_pt(sx,sy,sz,k=1.):
    tx,tz=hsec(sy); return np.stack([A*k*sx*tx,CY+np.where(sy>0,Bu,Bd)*k*sy,Cz*k*sz*tz+.015*np.clip(-sy,0,1)],-1)
def face_z(x,y):
    sy=np.clip((y-CY)/np.where(y>CY,Bu,Bd),-.98,.98); tx,tz=hsec(sy); sx=x/(A*tx); return Cz*tz*np.sqrt(np.clip(1-sy**2-sx**2,.01,1))+.015*np.clip(-sy,0,1)
def hsurf(az,y,k=1.08): # 头发路径: 方位角(0=正前,+左) 与高度
    sy=np.clip((y-CY)/((Bu if y>CY else Bd)*k),-1,1); r=math.sqrt(1-sy*sy); return head_pt(r*math.sin(az),np.float64(sy),r*math.cos(az),k)
HC=V(0,CY,0); out=lambda c:(lambda d:d/np.linalg.norm(d,axis=1,keepdims=True))((c-HC)*V(1,.35,1))
def shell(M): # 描边(反向外壳)
    O=Mesh(); th=np.where(np.isin(M.tag,['pin','prop','hand','ear']),.0025,.0034)[:,None]; O.v=M.v+M.nrm*th; O.f=M.f[:,::-1].copy(); O.uv=M.uv; O.w=M.w; O.nrm=M.nrm; O.tag=M.tag; return O
def lathe(M,pr,col,bone,c=(0,0,0),seg=22,vr=(0,1),tag='prop'):
    pr=np.array(pr,float);n=len(pr);th=np.arange(seg)/seg*2*np.pi
    v=np.stack([pr[:,:1]*np.cos(th),np.repeat(pr[:,1:],seg,1),pr[:,:1]*np.sin(th)],-1).reshape(-1,3)+V(*c)
    t=np.repeat(np.linspace(0,1,n),seg); f=[]
    for i in range(n-1):
        for j in range(seg): a=i*seg+j;b=i*seg+(j+1)%seg; f+=[(a,a+seg,b+seg),(a,b+seg,b)]
    M.add(v,np.array(f),np.stack([np.full(len(v),COL[col]),np.clip(vr[0]+(vr[1]-vr[0])*t,.004,.996)],1),weights(t*0,bone),tag)
TOP=.185
def props():
    M=Mesh(); B='Prop_Acorn'
    ball(M,(0,0,0),(.036,.045,.036),'nut',B,tag='prop'); ball(M,(0,.026,0),(.042,.025,.042),'nutcap',B,tag='prop'); tube(M,[(0,.045,0),(.004,.066,0)],[.006,.005],[.006,.005],'nutcap',B,seg=7,n=3,tag='prop')
    B='Prop_Cup' # 原点=杯底
    e=1e-4
    lathe(M,[(e,0),(.024,0),(.027,.002),(.029,.006),(.031,.02),(.032,.035),(.033,.056),(.0325,.059),(.030,.059),(.029,.056),(.028,.03),(.027,.028)],'cup',B,vr=(1,.3))
    lathe(M,[(.0288,.048),(e,.048)],'water',B)
    tube(M,[(.030,.047,0),(.045,.047,0),(.052,.033,0),(.045,.018,0),(.030,.014,0)],[.0055]*5,[.0045]*5,'cup',B,vr=(.9,.9),N=(0,0,1),seg=8,n=12,tag='prop')
    B='Prop_Table' # 原点=地面中心
    sq=dict(N=(0,0,1),seg=36,power=.38,tag='prop')
    tube(M,[(0,TOP-.024,0),(0,TOP-.020,0),(0,TOP-.004,0),(0,TOP,0)],[.245,.25,.25,.245],[.145,.15,.15,.145],'woodtop',B,n=8,**sq)
    tube(M,[(0,TOP-.046,0),(0,TOP-.022,0)],[.215]*2,[.118]*2,'wood',B,n=3,**sq)
    for x in(-1,1):
        for z in(-1,1): tube(M,[(x*.208,.003,z*.112),(x*.200,TOP-.022,z*.106)],[.013,.019],[.013,.019],'wood',B,seg=12,n=4,power=.6,tag='prop')
    tube(M,[(0,.0,0),(0,.004,0),(0,.018,0),(0,.034,0),(0,.040,0)],[.12,.145,.158,.145,.10],[.12,.145,.158,.145,.10],'cush','Prop_Cushion',N=(0,0,1),seg=32,power=.55,n=10,tag='prop')
    for x in(-1,1):
        for z in(-1,1): ball(M,(x*.128,.019,z*.128),(.010,.010,.010),'gold','Prop_Cushion',seg=8,tag='prop')
    B='Prop_Spear' # 原点=握把中心, 枪尖朝+Y, 全长 1.0
    tube(M,[(0,-.45,0),(0,0,0),(0,.43,0)],[.0095,.009,.008],[.0095,.009,.008],'shaft',B,seg=10,n=12,tag='prop')
    lathe(M,[(e,-.468),(.008,-.462),(.012,-.45),(.012,-.425),(.0095,-.42)],'gold',B,seg=12)
    lathe(M,[(.008,.405),(.0125,.41),(.0125,.425),(.009,.43),(.009,.445),(.012,.448),(.010,.455)],'gold',B,seg=12)
    tube(M,[(0,.45,0),(0,.468,0),(0,.487,0),(0,.515,0),(0,.548,0)],[.007,.018,.024,.016,.001],[.006,.008,.008,.006,.001],'steel',B,N=(0,0,1),seg=8,n=14,power=1.5,tag='prop')
    for r,L,m,o in((.016,.115,11,0),(.009,.135,7,.3)):
        for i in range(m):
            a=o+i/m*2*np.pi; d=V(math.cos(a),0,math.sin(a)); y=.418
            tube(M,[d*.006+V(0,y,0),d*(r+.010)+V(0,y-.012,0),d*(r+.022)+V(0,y-L*.55,0),d*(r+.014)+V(0,y-L*(1+.08*(i%3)),0)],[.005,.010,.0115,.0015],[.004,.007,.008,.0015],'red',[(0,B),(.15,'Spear_Tassel1'),(.5,'Spear_Tassel1'),(1,'Spear_Tassel2')],N=d,seg=7,n=9,tag='prop')
    return M
def build():
    M=Mesh()
    # 头
    n,m=26,36; ph=np.linspace(0,np.pi,n)[1:-1]; th=np.arange(m)/m*2*np.pi; p,q=np.meshgrid(ph,th,indexing='ij')
    v=np.r_[head_pt(np.sin(p)*np.sin(q),np.cos(p),np.sin(p)*np.cos(q)).reshape(-1,3),head_pt(V(0,0),V(1,-1),V(0,0))]
    f=[];R=n-2
    for i in range(R-1):
        for j in range(m): a=i*m+j;b=i*m+(j+1)%m; f+=[(a,a+m,b+m),(a,b+m,b)]
    for j in range(m): f+=[(R*m,j,(j+1)%m),(R*m+1,(R-1)*m+(j+1)%m,(R-1)*m+j)]
    M.add(v,flipfix(v,np.array(f)),np.stack([np.full(len(v),COL['skin']),np.full(len(v),.3)],1),weights(np.zeros(len(v)),'Head'),'head')
    # 发帽: 前高后低的发际线
    m=48;n=18; th=np.arange(m)/m*2*np.pi-np.pi; end=np.interp(abs(th),[0,.7,1.2,1.7,2.3,np.pi],[.92,1.0,1.5,2.0,2.2,2.25]); v=[];uv=[]
    for i in range(n):
        pp=.02+(end-.02)*i/(n-1); v.append(head_pt(np.sin(pp)*np.sin(th),np.cos(pp),np.sin(pp)*np.cos(th),1.085+.03*np.sin(np.pi*min(1,i/(n-1)))))
        z=pp/1.9+.016*np.where(np.arange(m)%4<2,1,-1)*(.35<i/(n-1)); uv.append(np.stack([np.full(m,COL['cap']),z.clip(.004,.996)],1))
    v=np.concatenate(v);uv=np.concatenate(uv);f=[]
    for i in range(n-1):
        for j in range(m): a=i*m+j;b=i*m+(j+1)%m; f+=[(a,a+m,b+m),(a,b+m,b)]
    v=np.r_[v,head_pt(V(0),V(1),V(0),1.085)];uv=np.r_[uv,[[COL['cap'],.004]]]; f+=[(n*m,j,(j+1)%m) for j in range(m)]
    M.add(v,flipfix(v,np.array(f)),uv,weights(np.zeros(len(v)),'Head'),'hair')
    def lock(a0,y0,a1,y1,w,d,kn,k0=1.08,k1=1.16,flare=0,tipw=.12,bend=0,n=12):
        P=[]
        for s in np.linspace(0,1,5):
            a=a0+(a1-a0)*s+bend*math.sin(math.pi*s); y=y0+(y1-y0)*s; p=hsurf(a,max(y,CY-.09) if flare>=0 else y,k0+(k1-k0)*math.sin(min(1,s*1.3)*math.pi/2)); p[1]=y
            low=max(0,(CY-.09)-y); p[[0,2]]*=1+flare*s*s-low*.9*(1 if flare<=.05 else 0); P.append(p)
        tube(M,P,[w*.55,w*.95,w,w*.72,w*tipw],[d*.6,d,d,d*.8,d*.2],'hair',kn,N=out,seg=10,n=n,tag='hair',power=.92)
    D=math.radians
    # 后发(两层)
    for i,a in enumerate(np.linspace(-84,84,8)): lock(D(180+a*.92),.86,D(180+a),.545+.012*(i%2),.082,.030,[(0,'Head'),(.35,'Head'),(1,'HairBack')],1.06,1.12,flare=.10)
    for i,a in enumerate(np.linspace(-74,74,5)): lock(D(180+a*.9),.90,D(180+a),.60+.015*(i%2),.080,.026,[(0,'Head'),(.4,'Head'),(1,'HairBack')],1.08,1.17,flare=.13)
    # 鬓发
    for s,k in(('L',1),('R',-1)):
        lock(D(68*k),.88,D(80*k),.535,.034,.026,[(0,'Head'),(.35,'Head'),(.62,f'HairSide1_{s}'),(1,f'HairSide2_{s}')],1.09,1.15,flare=.0,n=16)
        lock(D(96*k),.86,D(108*k),.57,.056,.028,[(0,'Head'),(.4,'Head'),(1,f'HairSide1_{s}')],1.09,1.15,flare=.08)
    # 刘海
    B=[(-6,-62,.755,.040),(-4,-43,.725,.046),(-2,-24,.735,.046),(2,-4,.715,.044),(6,15,.745,.044),(10,34,.73,.046),(14,56,.760,.042)]
    for i,(a0,a1,y,w) in enumerate(B): lock(D(a1*.55+a0*.3),.922,D(a1),y+.012,w,.022,[(0,'Head'),(.35,'Head'),(1,'HairFront')],1.10,1.155,flare=.0,bend=D(-4),n=12)
    # 呆毛
    tube(M,[(0,.945,.02),(0,.99,.025),(.02,1.035,.03),(.065,1.055,.035),(.10,1.03,.04)],[.012,.013,.015,.013,.002],[.009,.010,.010,.008,.002],'cap',[(0,'Head'),(.1,'Ahoge1'),(.5,'Ahoge1'),(.8,'Ahoge2'),(1,'Ahoge2')],N=(0,0,1),seg=8,n=12,tag='hair')
    for s,k in(('L',1),('R',-1)):
        E=lambda n1,n2:[(0,'Head'),(.18,n1),(.5,n1),(1,n2)]
        kn=E(f'Ear_{s}',f'EarTip_{s}')
        tube(M,[(.115*k,.885,-.02),(.140*k,.95,-.02),(.160*k,1.01,-.022),(.178*k,1.065,-.028),(.190*k,1.115,-.036)],[.055,.062,.052,.026,.002],[.034,.032,.026,.015,.002],'ear',kn,seg=14,n=14,tag='ear')
        tube(M,[(.122*k,.905,.004),(.141*k,.955,.003),(.158*k,1.005,-.002),(.170*k,1.042,-.012)],[.034,.040,.030,.004],[.012,.013,.011,.003],'earin',kn,seg=10,n=10,tag='ear')
        # 手臂: 皮肤/袖子/袖口/手
        d=V(k,-1,0)/2**.5; sh=V(.050*k,.478,0);el=V(.165*k,.373,0);wr=V(.247*k,.291,0)
        arm=[(0,'Chest'),(.12,f'Shoulder_{s}'),(.30,f'UpperArm_{s}'),(.50,f'UpperArm_{s}'),(.68,f'LowerArm_{s}'),(1,f'LowerArm_{s}')]
        tube(M,[sh,V(.105*k,.433,0),el,V(.215*k,.323,0),wr-d*.004],[.040,.047,.047,.053,.056],[.040,.045,.045,.050,.053],'hood',arm,seg=16,n=18,tag='cloth')
        tube(M,[wr-d*.016,wr-d*.004,wr+d*.010,wr+d*.016],[.050,.059,.055,.040],[.047,.056,.052,.038],'cream',f'LowerArm_{s}',seg=16,n=8,tag='cloth')
        h=wr+d*.040
        ball(M,h,(.033,.042,.028),'skin',f'Hand_{s}',(.3,.3),tag='hand',ax=d,seg=14)
        ball(M,h+V(-.006*k,.004,.030),(.013,.024,.013),'skin',f'Hand_{s}',(.3,.3),tag='hand',ax=(k*.6,-.6,.6),seg=8)
        # 腿
        x=.056*k; U,L,F=f'UpperLeg_{s}',f'LowerLeg_{s}',f'Foot_{s}'
        tube(M,[(x*.9,.262,0),(x,.225,0),(x*1.06,.182,0),(x*1.06,.176,0)],[.052,.060,.063,.054],[.060,.064,.063,.054],'short',[(0,'Hips'),(.5,U),(1,U)],seg=16,n=8,tag='cloth')
        tube(M,[(x,.21,0),(x*1.04,.15,.004),(x*1.07,.09,0),(x*1.07,.06,-.004)],[.044,.041,.037,.036],[.044,.041,.037,.036],'skin',[(0,U),(.25,U),(.6,L),(1,L)],vr=(.3,.3),seg=14,n=12,tag='leg')
        tube(M,[(x*1.07,.128,0),(x*1.07,.122,0),(x*1.07,.09,0)],[.040,.044,.041],[.040,.044,.041],'cream',L,seg=14,n=7,tag='cloth')
        tube(M,[(x*1.07,.100,-.002),(x*1.07,.092,-.002),(x*1.07,.05,-.002),(x*1.07,.032,0)],[.040,.049,.047,.040],[.040,.050,.048,.040],'boot',[(0,L),(.45,F),(1,F)],seg=14,n=9,tag='boot')
        tube(M,[(x*1.07,.036,-.052),(x*1.08,.038,.0),(x*1.11,.037,.05),(x*1.13,.034,.088)],[.036,.046,.053,.046],[.028,.034,.031,.024],'boot',F,N=(0,1,0),seg=14,n=13,round_ends=True,tag='boot')
        tube(M,[(x*1.07,.009,-.056),(x*1.08,.009,.0),(x*1.11,.009,.05),(x*1.13,.009,.092)],[.040,.049,.056,.049],[.010]*4,'sole',F,N=(0,1,0),seg=12,n=13,round_ends=True,tag='boot')
        # 帽绳
        tube(M,[(.024*k,.470,.062),(.027*k,.44,.088),(.029*k,.40,.100)],[.0055]*3,[.0055]*3,'cream','Chest',seg=7,n=7,tag='cloth')
        ball(M,(.029*k,.394,.102),(.009,.011,.009),'cream','Chest',seg=8,tag='cloth')
    tube(M,[(0,.478,0),(0,.50,0),(0,.56,0)],[.042,.036,.036],[.042,.036,.036],'skin',[(0,'Chest'),(.4,'Neck'),(1,'Head')],vr=(1,1),seg=14,n=7,tag='neck')
    # 裤腰 + 卫衣
    tube(M,[(0,.198,0),(0,.215,0),(0,.26,0),(0,.29,0)],[.05,.095,.106,.10],[.045,.074,.088,.085],'short','Hips',seg=24,n=8,tag='cloth')
    tq=[(0,'Hips'),(.12,'Hips'),(.40,'Spine'),(.68,'Chest'),(1,'Chest')]
    tube(M,[(0,.238,0),(0,.262,0),(0,.30,0),(0,.36,0),(0,.42,0),(0,.465,0),(0,.492,0)],[.112,.121,.124,.116,.100,.082,.055],[.092,.101,.104,.098,.084,.070,.052],'hood',tq,vr=(1,0),seg=28,n=20,tag='cloth')
    tube(M,[(0,.231,0),(0,.236,0),(0,.254,0),(0,.260,0)],[.100,.119,.123,.110],[.082,.100,.103,.092],'cream',tq[:1]+[(1,'Hips')],seg=28,n=7,tag='cloth')
    # 前口袋
    tube(M,[(-.062,.302,.076),(-.035,.305,.096),(0,.306,.103),(.035,.305,.096),(.062,.302,.076)],[.030,.034,.036,.034,.030],[.010]*5,'hood',[(0,'Spine'),(1,'Spine')],vr=(0,0),N=(0,0,1),seg=12,n=15,round_ends=False,tag='cloth')
    # 帽子(领圈, 背后厚)
    C=[];rb=[];rn=[]
    for a in np.linspace(0,2*np.pi,13):
        b=(1-math.cos(a))/2; C.append((.074*math.sin(a)*(1+.25*b),.474+.022*b,.052*math.cos(a)-.035*b)); rb.append(.017+.026*b); rn.append(.017+.020*b)
    C[-1]=C[0]; tube(M,C,rb,rn,'hood','Chest',vr=(1,1),N=(0,1,0),seg=12,n=33,closed=True,tag='cloth')
    # 尾巴
    tk=[(0,'Tail1')]+[(i/8,f'Tail{i+1}') for i in range(1,7)]+[(1,'Tail7')]
    tube(M,TP,[.026,.046,.080,.108,.118,.110,.094,.066,.006],[.026,.046,.084,.116,.126,.118,.098,.068,.006],'tail',tk,N=(1,0,.3),seg=20,n=34,tag='tail')
    # 橡果发夹
    g=hsurf(D(48),.835,1.24); o=g-HC; o/=np.linalg.norm(o); up=V(.35,.93,-.1)
    ball(M,g,(.024,.030,.020),'nut','Head',seg=12,tag='pin',ax=up,N=o); ball(M,g+up*.016+o*.001,(.028,.017,.024),'nutcap','Head',seg=12,tag='pin',ax=up,N=o)
    tube(M,[g+up*.03,g+up*.044],[.005,.004],[.005,.004],'nutcap','Head',seg=6,n=3,tag='pin',N=o)
    for q in(-1,1): 
        e=np.cross(up,o)*q; tube(M,[g+up*.02+o*.004,g+up*.036+e*.026+o*.006,g+up*.036+e*.056],[.004,.015,.001],[.003,.005,.001],'leaf','Head',N=o,seg=8,n=8,tag='pin')
    M.done(); P=props().done(); O=shell(M); PO=shell(P)
    
    # 表情贴片
    F=Mesh()
    def patch(cx,cy,w,h,ci,cj,bone,flip=False,off=.0035,n=13):
        a=np.linspace(-.5,.5,n);yy,xx=np.meshgrid(-a,a,indexing='ij');x=cx+xx*w;y=cy+yy*h; v=np.stack([x,y,face_z(x,y)+off],-1).reshape(-1,3)
        u=(xx+.5); u=1-u if flip else u; uv=np.stack([(ci+u)/4,(cj+.5-yy)/3],-1).reshape(-1,2); f=[]
        for i in range(n-1):
            for j in range(n-1): p=i*n+j; f+=[(p,p+n,p+n+1),(p,p+n+1,p+1)]
        F.add(v,np.array(f),uv,weights(np.zeros(len(v)),bone),bone)
    for s,k in(('L',1),('R',-1)):
        patch(.132*k,.600,.075,.045,1,2,'Head',off=.0022)
        patch(.094*k,.668,.118,.152,1 if k>0 else 0,0,f'Eye_Open_{s}')
        patch(.094*k,.645,.112,.112,2,0,f'Eye_Closed_{s}',k<0,.0042); patch(.094*k,.655,.112,.112,3,0,f'Eye_Happy_{s}',k<0,.0042)
        patch(.096*k,.768,.070,.046,0,2,f'Brow_{s}',k<0,.0042)
    patch(0,.590,.060,.060,0,1,'Mouth_Smile');patch(0,.583,.068,.068,1,1,'Mouth_Open',off=.0042);patch(0,.586,.062,.062,2,1,'Mouth_O',off=.0042);patch(0,.625,.016,.016,2,2,'Head')
    return M,O,F.done(),P,PO
