"""小侠客机器人概念模型。单位毫米；x 朝机器人左边，y 向上，z 向前。
所有零件按“站直、手臂自然下垂”的零位建在世界坐标里，再减去所属关节的位置。右侧由左侧镜像。"""
import numpy as np, math, functools
from manifold3d import Manifold, Mesh, CrossSection
from scipy.interpolate import PchipInterpolator
# ---------- 舵机（ST3215 按模型实测；小舵机 STS3032 按商品页 23.2×12.1×28.5） ----------
SV=dict(L=45.4,W=24.8,T=31.8,H=39.6,end=12.5); SM=dict(L=16,W=8.2,T=14.5,H=17,end=4.5); SS=dict(L=23.2,W=12.1,T=25.0,H=28.5,end=6.1)
# ---------- 关节位置 ----------
LX=40; Y_AR=22; Y_AP=54; Y_KN=134; Y_HP=204; Y_HR=240; Y_HY=274; Y_W=311
SX=77; Y_SH=378; Y_UY=354; Y_EL=280; Y_WR=249; Y_WP=225; Y_HAND=201; Y_F2=175; HX=7.1; PX=2; Y_NY=400; Y_NP=416
# 名称, 父, 位置, 轴, 下限, 上限（度，左侧；右侧的 y、z 轴取反）
def chain():
    J=[('pelvis',None,(0,Y_W,0),None,0,0),('torso','pelvis',(0,Y_W,0),'y',-60,60),('neck','torso',(0,Y_NY,0),'y',-80,80),('head','neck',(0,Y_NP,0),'x',-12,20)]
    arm=[('shoulder','torso',(50,Y_SH,0),'x',-190,70),('armA','shoulder',(SX,Y_SH,0),'z',4,100),('armB','armA',(SX,Y_UY,0),'y',-110,110),('forearm','armB',(SX,Y_EL,0),'x',-115,0),('wrist','forearm',(SX,235,0),'y',-150,150),('hand','wrist',(SX,Y_WP,0),'x',-18,70),('fA1','hand',(SX+PX,192,7.6),'z',-95,6),('fA2','fA1',(SX+PX,Y_F2,7.6),'z',-100,0),('fB1','hand',(SX+PX,192,-7.6),'z',-95,6),('fB2','fB1',(SX+PX,Y_F2,-7.6),'z',-100,0),('th1','hand',(SX+3,210,16),'y',-95,12),('th2','th1',(SX+3,210,30),'x',0,80)]
    leg=[('hipA','pelvis',(LX,Y_HY,0),'y',-45,45),('hipB','hipA',(LX,Y_HR,0),'z',-22,45),('thigh','hipB',(LX,Y_HP,0),'x',-98,45),('shin','thigh',(LX,Y_KN,0),'x',0,112),('ankle','shin',(LX,Y_AP,0),'x',-44,40),('foot','ankle',(LX,Y_AR,0),'z',-20,20)]
    for s,q in(('L',1),('R',-1)):
        for n,p,o,a,lo,hi in arm+leg:
            if q<0 and a in'yz': lo,hi=-hi,-lo
            J.append((s+n,p if p in('torso','pelvis') else s+p,(o[0]*q,o[1],o[2]),a,lo,hi))
    return J
JOINTS=chain(); JD={j[0]:j for j in JOINTS}
MAT=dict(shell=('#ece5d8',.0,.55),ink=('#2f3b47',.1,.6),red=('#b9322a',.0,.7),bamboo=('#d3a95c',.0,.75),gold=('#c99a3f',.75,.35),visor=('#080b10',.1,.12),glow=('#69e6ff',.0,.4),steel=('#c3c9ce',.8,.3),wood=('#6b3f27',.0,.6),servo=('#3d4247',.2,.5),horn=('#aeb4b8',.8,.35),batt=('#2f6fb5',.0,.5),pcb=('#1f7a4a',.0,.5))
# ---------- 基本形 ----------
def T(m,x=0,y=0,z=0): return m.translate((x,y,z))
def ball(r,c=(0,0,0),n=24): return Manifold.sphere(r,n).translate(c)
def box(w,h,d,c=(0,0,0)): return Manifold.cube((w,h,d),True).translate(c)
def rbox(w,h,d,r,c=(0,0,0),n=20): return Manifold.batch_hull([ball(r,(sx*(w/2-r)+c[0],sy*(h/2-r)+c[1],sz*(d/2-r)+c[2]),n) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)])
def cyl(ax,r,l,c=(0,0,0),r2=None,n=40):
    m=Manifold.cylinder(l,r,r if r2 is None else r2,n,True)
    return (m.rotate((0,90,0)) if ax=='x' else m.rotate((-90,0,0)) if ax=='y' else m).translate(c)
def disc(ax,r,l,c,b=1.2):
    """带倒角的圆盘"""; b=min(b,l/4)
    return Manifold.batch_hull([cyl(ax,r,l-2*b,c),cyl(ax,r-b,l,c)])
def loft(S,ax='y',n=56,k=5):
    """截面放样：每个截面 (位置, 中心a, 中心b, 半宽a, 半宽b, 方圆指数)，中间用保形曲线过渡"""
    S=np.array(S,float); t=np.arange(len(S)); u=np.linspace(0,len(S)-1,(len(S)-1)*k+1); P=PchipInterpolator(t,S)(u)
    th=np.arange(n)*2*math.pi/n; c,s=np.cos(th),np.sin(th); V=[]
    for h,ca,cb,a,b,e in P: V.append(np.stack([ca+a*np.sign(c)*abs(c)**(2/e),np.full(n,h),cb+b*np.sign(s)*abs(s)**(2/e)],1))
    m=len(V); V=np.concatenate(V+[[[P[0,1],P[0,0],P[0,2]],[P[-1,1],P[-1,0],P[-1,2]]]]); F=[]
    for i in range(m-1):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; F+=[(a,a+n,b),(b,a+n,b+n)]
    for j in range(n): F+=[(m*n,j,(j+1)%n),(m*n+1,(m-1)*n+(j+1)%n,(m-1)*n+j)]
    M=Manifold(Mesh(vert_properties=V.astype(np.float32),tri_verts=np.array(F,np.uint32)))
    if M.volume()<0 or M.is_empty(): M=Manifold(Mesh(vert_properties=V.astype(np.float32),tri_verts=np.array(F,np.uint32)[:,::-1]))
    assert not M.is_empty(),M.status()
    return M if ax=='y' else M.rotate((90,0,0)) if ax=='z' else M.rotate((0,0,-90))
def sweep(P,Rs,n=16,flat=1,up=(0,1,0)):
    """沿折线扫出圆或扁椭圆截面，用相邻截面的凸包拼接"""
    P=[np.array(p,float) for p in P]; out=[]; D=[]
    for i,(p,r) in enumerate(zip(P,Rs)):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); a=np.cross(t,up); a/=np.linalg.norm(a)+1e-9; b=np.cross(t,a); th=np.arange(n)*2*math.pi/n
        D.append(p+r*np.outer(np.cos(th),a)+r*flat*np.outer(np.sin(th),b))
    for A,B in zip(D,D[1:]): out.append(Manifold.hull_points(np.concatenate([A,B]).astype(np.float32)))
    return Manifold.batch_boolean(out,__import__('manifold3d').OpType.Add)
def prism(pts,d,z=0):
    """xy 平面多边形沿 z 拉伸，中心在 z"""
    a=np.array(pts,float); ar=(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1)).sum()
    return Manifold.extrude(CrossSection([a if ar>0 else a[::-1]]),d).translate((0,0,z-d/2))
def servo(c,ax,ld,k=SV):
    """c 是输出轴中心；ax 轴向；ld 机身从轴伸出去的方向，如 '+y'。返回（机身，舵盘）"""
    s=1 if ld[0]=='+' else -1; la=ld[1]; dim={ax:k['T'],la:k['L']}; o=({'x','y','z'}-{ax,la}).pop(); dim[o]=k['W']; off={a:0 for a in'xyz'}; off[la]=s*(k['L']/2-k['end'])
    return rbox(dim['x'],dim['y'],dim['z'],1.5,tuple(np.array(c)+[off[a] for a in'xyz']),8),cyl(ax,10 if k is SV else 5 if k is SS else 3,k['H'],c,n=28)
# ---------- 零件 ----------
P={}      # 连杆 -> 材质 -> [实体]
SERVOS=[] # (连杆, 机身, 舵盘, 型号, 关节)
SOFT={}   # 软质件（TPU 或布），不参加硬碰撞
def add(l,m,*s): P.setdefault(l,{}).setdefault(m,[]).extend(s)
def soft(l,m,*s): SOFT.setdefault(l,{}).setdefault(m,[]).extend(s)
def sv(l,j,c,ax,ld,k=SV): b,h=servo(c,ax,ld,k); SERVOS.append((l,b,h,'ST3215' if k is SV else 'STS3032' if k is SS else '2g',j))
def fork(ax,c,r,gap,t=3,**k): return [disc(ax,r,t,tuple(np.array(c)+np.eye(3)['xyz'.index(ax)]*s*(gap+t/2)),.8) for s in(-1,1)]
def leg():
    X=LX
    # 胯：偏航舵机在骨盆里；这里是横滚舵机的壳
    add('LhipA','ink',rbox(30,47,37,5,(X,250.2,0))); sv('LhipA','LhipB',(X,Y_HR,0),'z','+y')
    # 横滚 → 俯仰 的十字支架
    b=[]
    for s in(-1,1):
        b.append(Manifold.batch_hull([cyl('z',11,3,(X,Y_HR,s*22)),box(38,5,3,(X,224.5,s*22))]))
        b.append(Manifold.batch_hull([box(3,5,36,(X+s*23,224.5,0)),cyl('x',12,3,(X+s*23,Y_HP,0))]))
        b.append(Manifold.batch_hull([box(4,5,3,(X+s*18,224.5,q*22)) for q in(-1,1)]+[box(3,5,36,(X+s*23,224.5,0))]))
        add('LhipB','gold',disc('z',5,2.4,(X,Y_HR,s*24.2)),disc('x',5.5,2.4,(X+s*25.2,Y_HP,0)))
    add('LhipB','ink',*b)
    # 大腿：两只舵机头尾相对
    sv('Lthigh','Lthigh',(X,Y_HP,0),'x','-y'); sv('Lthigh','Lshin',(X,Y_KN,0),'x','+y')
    add('Lthigh','ink',Manifold.batch_hull([cyl('x',14.5,35.5,(X,Y_HP,0)),box(35.5,4,31,(X,186,0))]),Manifold.batch_hull([cyl('x',14.5,35.5,(X,Y_KN,0)),box(35.5,4,31,(X,157,0))]))
    add('Lthigh','shell',loft([(150,X,0,21,17.5,3.2),(156,X,1,24,20.5,3.2),(172,X,1.5,25.5,22,3),(186,X,1,24.5,21,3),(193,X,0,21.5,18.5,3)]))
    # 裙甲跟着大腿走，抬腿时不会和骨盆打架
    pl=loft([(141,X+29,1,1.6,18,4),(144,X+30,1,2.4,22,4),(170,X+29.8,1,2.6,22,4),(190,X+28.5,0,2.4,18,4),(193,X+27.8,0,1.5,14,4)]); add('Lthigh','red',pl); add('Lthigh','gold',box(9,2.4,60,(X+30,149,1)) ^ pl.translate((.8,0,0)))
    # 小腿
    sv('Lshin','Lankle',(X,Y_AP,0),'x','+y')
    c=[Manifold.batch_hull([cyl('x',12.5,3,(X+s*22.6,Y_KN,0)),box(3,6,26,(X+s*22.6,111,0))]) for s in(-1,1)]
    add('Lshin','ink',*c,Manifold.batch_hull([cyl('x',14.5,35.5,(X,Y_AP,0)),box(35.5,4,30,(X,74,0))]))
    add('Lshin','gold',*[disc('x',6,2.4,(X+s*24.8,Y_KN,0)) for s in(-1,1)])
    sh=loft([(70,X,-1,21,17.5,3),(76,X,-1,25,20.5,3),(94,X,-2,26,23,2.8),(108,X,-1,25,20,3),(115,X,0,22,16,3)])
    add('Lshin','shell',sh); band=sh.scale((1.035,1,1.035)).translate((-X*.035,0,0))
    add('Lshin','red',band^box(80,4,80,(X,103,0)),band^box(80,2.4,80,(X,82,0)))
    kn=loft([(108,X,17.5,9,3,2.6),(118,X,21,13,4,2.6),(133,X,20,11,3.5,2.4),(141,X,17.5,5,2,2.2)]); add('Lshin','shell',kn)
    # 踝：俯仰 → 横滚
    b=[]
    for s in(-1,1):
        b.append(Manifold.batch_hull([cyl('x',11.5,3,(X+s*22.6,Y_AP,0)),box(3,4,34,(X+s*22.6,38.2,0))]))
        b.append(Manifold.batch_hull([box(44,4,3,(X,38.2,s*22)),cyl('z',10.5,3,(X,Y_AR,s*22))]))
        b.append(Manifold.batch_hull([box(3,4,34,(X+s*22.6,38.2,0))]+[box(6,4,3,(X+s*19,38.2,q*22)) for q in(-1,1)]))
        add('Lankle','gold',disc('x',5,2.2,(X+s*24.8,Y_AP,0)))
    add('Lankle','ink',*b)
    # 靴子：横滚舵机横躺在里面，向外侧偏；前后留出支架的活动槽
    sv('Lfoot','Lfoot',(X,Y_AR,0),'z','+x'); cx=X+8
    bt=loft([(0,cx,5,28,50,3.2),(2,cx,5,30,52,3.2),(9,cx,5,30.5,52.5,3),(20,cx,3.5,30,50,2.8),(28,cx,1,28.5,44,2.8),(33.5,cx,-1,25.5,36,2.8)])
    slot=[Manifold.batch_hull([cyl('z',14,6,(X,Y_AR,s*22)),box(66,8,6,(X,46,s*22)),box(56,3,6,(X,33,s*22))]) for s in(-1,1)]
    bt=bt-Manifold.batch_boolean(slot,__import__('manifold3d').OpType.Add)-box(90,20,50,(X,46.4,0)); sole=bt.scale((1.02,1,1.02)).translate((-cx*.02,0,-5*.02))^box(300,5,300,(0,2.5,0)); up=bt-box(300,10,300,(0,0,0))
    toe=up^box(200,60,40,(X,30,56)); add('Lfoot','ink',sole,up-box(200,60,40,(X,30,56)));add('Lfoot','shell',toe)
def arm():
    X=SX
    # 肩：俯仰舵机在躯干里；这里带着横滚舵机和护肩
    sv('Lshoulder','LarmA',(X,Y_SH,0),'z','+y')
    add('Lshoulder','ink',cyl('x',12,9,(56,Y_SH,0)),rbox(29,47,36,4,(X,Y_SH+9.5,0)))
    pa=loft([(392,X+1,0,17,20.5,3),(394,X+1.5,0,19.5,23.5,3),(404,X+1.5,0,19.5,23.5,2.8),(413,X,0,15.5,19,2.6),(418,X-1,0,8,11,2.4)]); add('Lshoulder','shell',pa)
    add('Lshoulder','red',(pa.scale((1.04,1,1.04)).translate((-(X+1.5)*.04,0,0)))^box(90,3,90,(X,397,0)))
    # 上臂上段：偏航舵机
    b=[]
    for s in(-1,1):
        b.append(Manifold.batch_hull([cyl('z',11,3,(X,Y_SH,s*21.8)),box(25,4,3,(X,356,s*21.8))])); add('LarmA','gold',disc('z',5,2.4,(X,Y_SH,s*24)))
    sv('LarmA','LarmB',(X,336,0),'y','-z')
    add('LarmA','ink',*b,rbox(30,38,50,4,(X,336,-10.2)))
    # 上臂下段：肘舵机
    sv('LarmB','Lforearm',(X,Y_EL,0),'x','+y')
    add('LarmB','ink',Manifold.batch_hull([cyl('x',14,35.5,(X,Y_EL,0)),box(35.5,4,28,(X,300,0))]))
    add('LarmB','shell',loft([(293,X,0,20,15.5,3),(297,X,0,22,18,3),(306,X,0,22,18.5,3),(313,X,0,20.5,17,3),(315.5,X,0,18,15,3)]))
    # 前臂：护腕里是转腕小舵机
    c=[Manifold.batch_hull([cyl('x',11.5,3,(X+s*22,Y_EL,0)),box(3,4,20,(X+s*20.5,260,0))]) for s in(-1,1)]
    fa=loft([(235,X,0,14.5,14.5,3),(237.5,X,0,16.5,17,3),(247,X,0,18.5,19,3),(258,X,0,21,18,3),(263,X,0,20,14.5,3)])
    add('Lforearm','ink',*c); add('Lforearm','shell',fa); add('Lforearm','gold',*[disc('x',5.5,2.4,(X+s*24,Y_EL,0)) for s in(-1,1)])
    w=fa.scale((1.05,1,1.05)).translate((-X*.05,0,0)); add('Lforearm','red',*[w^box(80,2.6,80,(X,y,0)) for y in(239,244.5,250)])
    sv('Lforearm','Lwrist',(X,Y_WR,1),'y','-z',SS)
    # 腕：转腕之后是摆腕（刀剑的劈、挑靠它）
    add('Lwrist','ink',Manifold.batch_hull([cyl('x',8.6,26.4,(X,Y_WP,0)),box(26.4,14.4,3,(X,Y_WP,17))]),Manifold.batch_hull([box(18,2,18,(X,231,3)),cyl('y',11,1.4,(X,234.2,0))])); sv('Lwrist','Lhand',(X,Y_WP,0),'x','+z',SS)
    # 手掌：三只微型舵机并排；掌心凹槽里有磁铁
    XP=X+PX; pal=Manifold.batch_hull([rbox(19.5,22,31,4,(X+7.4,200,0),14),box(17,3,27,(X+7,210.8,0))])
    ck=[Manifold.batch_hull([cyl('x',7.5,2.6,(X+s*15,Y_WP,0)),box(2.6,3,15,(X+s*15,211.5,0))]) for s in(-1,1)]+[rbox(22,3.6,15,1.5,(X-5.5,211.3,0),10)]
    cut=[cyl('z',5,60,(X-HX,Y_HAND,0))]+[cyl('z',4.3,15.2,(XP,192,z)) for z in(7.6,-7.6)]+[box(12,6,15.2,(XP-4,187.5,z)) for z in(7.6,-7.6)]+[ball(5,(X+3,210,16))]
    add('Lhand','ink',functools.reduce(lambda a,b:a-b,cut,pal),*ck); add('Lhand','gold',*[disc('x',4,2,(X+s*17,Y_WP,0)) for s in(-1,1)])
    bk=(pal.scale((1.05,.86,.9)).translate((-(X+7.4)*.05+.9,200*.14,0)))^box(8,60,60,(X+17.5,200,0)); add('Lhand','shell',bk); add('Lhand','red',prism([(0,6),(5,0),(0,-6),(-5,0)],1.4).rotate((0,90,0)).translate((X+18.6,200,0)))
    add('Lhand','steel',cyl('x',3.5,1.5,(X-1.4,Y_HAND,0)))
    for z in(-8.8,0,8.8): sv('Lhand','L手指',(X+7.2,199,z),'x','+y',SM)
    cap=lambda a,b,r,r2=None:Manifold.batch_hull([ball(r,a,16),ball(r2 or r,b,16)])
    for g,zs in(('fA',(11.4,3.8)),('fB',(-3.8,-11.4))):
        for z in zs:
            l=14 if abs(z)<5 else 12.6 if z>0 else 11
            add('L'+g+'1','ink',cap((XP,192,z),(XP,Y_F2,z),3.5)); add('L'+g+'1','shell',rbox(2.6,11,5.4,1.2,(XP+3,183,z),8)); add('L'+g+'2','ink',cap((XP,Y_F2,z),(XP,Y_F2-l,z),3.4,2.9))
    add('Lth1','ink',cap((X+3,210,16),(X+3,210,30),3.9)); add('Lth1','shell',rbox(5.6,2.2,9,1,(X+3,212.7,23.5),8)); add('Lth2','ink',cap((X+3,210,30),(X+3,210,42),3.7,3.1))
GT=0  # 兵器与掌面平行，抬角交给摆腕关节
def body():
    # 骨盆：左右腿偏航舵机和腰舵机并排
    sv('pelvis','torso',(0,292.5,0),'y','-z')
    for q in(1,-1): sv('pelvis',('L' if q>0 else 'R')+'hipA',(q*LX,293,0),'y','-z')
    pv=loft([(274.5,0,-8,54,27,4),(277,0,-8,57,30,4),(290,0,-8,58,31.5,4),(308,0,-8,55,30,4),(310,0,-8,53,28,4)]); add('pelvis','ink',pv)
    sa=pv.scale((1.03,1,1.05)); add('pelvis','red',(sa^box(300,13,300,(0,300,0))))
    add('pelvis','gold',disc('z',10,4,(0,300,25.5))); add('pelvis','glow',disc('z',5.5,2,(0,300,27.8),.6))
    pn=loft([(196,0,25.5,8,1.3,5),(200,0,25.8,10.5,1.5,5),(240,0,26,12,1.6,5),(294,0,24,13,1.8,5)]); soft('pelvis','shell',pn); soft('pelvis','red',pn.scale((1.02,1,1)).translate((0,0,.5))^box(80,3,80,(0,206,20)))
    pb=loft([(196,0,-41,12,1.3,5),(200,0,-41,15,1.5,5),(240,0,-41,17,1.6,5),(294,0,-39.5,18,1.8,5)]); soft('pelvis','shell',pb)
    # 腰侧垂下的红绦
    soft('pelvis','red',sweep([(-13,296,25),(-15,285,29),(-16.5,262,29),(-17,240,28.5)],[4,3.5,3,3.6],10,.45,(0,0,1)))
    # 躯干
    for q in(1,-1): sv('torso',('L' if q>0 else 'R')+'shoulder',(q*28.5,Y_SH,0),'x','-y')
    to=loft([(312.5,0,-2,44,27,3.6),(315,0,-2,46,29,3.6),(335,0,-1,46.5,30,3.4),(362,0,0,49,32,3.4),(384,0,0,49,29,3.2),(393,0,0,43,24,3),(396,0,0,36,20,3)])
    add('torso','shell',to); big=to.scale((1.03,1,1.045)); front=box(200,200,60,(0,360,30))
    # 交领右衽：左襟压右襟
    lap=lambda w,o:prism([(44+o,402),(44+w+o,402),(-24+w*.6+o,312),(-24-w*.6+o,312)],80,40)
    r=lap(9,0).mirror((1,0,0)); r=r^box(200,200,200,(0,451,0)); add('torso','ink',(big.scale((.995,1,.99))^r)^front,(big^lap(9,0))^front)
    add('torso','red',(big.scale((1.004,1,1.006))^lap(2.4,8))^front)
    for y in(322,328,334): pass
    add('torso','ink',*[cyl('z',1.6,6,(26+dx,322+dy,26.5),n=14) for dx in(-9,-3,3,9) for dy in(-3,3)])  # 喇叭孔（示意）
    # 围巾：软质
    ring=[(37*math.cos(a),399.5+2.5*math.sin(a),31*math.sin(a)-1) for a in np.linspace(0,2*math.pi,29)]; soft('torso','red',sweep(ring,[9.2+1.2*math.sin(3*a) for a in np.linspace(0,2*math.pi,29)],14,.85))
    soft('torso','red',sweep([(26,398,24),(31,390,31),(30,374,36),(33,356,37),(31,342,36.5)],[7,6.5,8,9,6.5],12,.38,(0,0,1)))
    # 剑匣：主板、电池、两把兵器
    zc=-63; bx=loft([(314,0,zc,29,22,5),(317,0,zc,32,25.5,5),(380,0,zc,34,26.5,5),(407,0,zc,34,26.5,5),(411,0,zc,32,24.5,5)])
    slots=[box(9,60,17,(q*21,404,zc-11)) for q in(1,-1)]; bx=bx-slots[0]-slots[1]
    for q in(1,-1): add('torso','ink',loft([(246,q*21,-74,2.5,7,3),(249,q*21,-74,4,9,3),(316,q*21,-74,4.6,9.5,3)])); add('torso','gold',loft([(245,q*21,-74,3,8,3),(247,q*21,-74,4.8,10,3),(256,q*21,-74,4.9,10.2,3)]))
    add('torso','wood',bx,box(40,66,14,(0,358,-33)))
    bb=bx.scale((1.02,1,1.02)).translate((0,0,zc*-.02)); add('torso','gold',*[bb^box(90,4,90,(0,y,zc)) for y in(323,401)]); add('torso','red',prism([(0,14),(12,0),(0,-14),(-12,0)],2,zc-26.8).translate((0,362,0)))
    # 颈：偏航小舵机夹在两只肩舵机中间
    sv('torso','neck',(0,390,0),'y','-z',SS); add('neck','ink',cyl('y',12,7,(0,409,0))); sv('head','head',(0,Y_NP+5,0),'x','+y',SS)
def headp():
    y0=415
    hd=loft([(y0,0,-1,24,22,2.6),(y0+4,0,0,33,30,2.8),(y0+18,0,1,41.5,37,3),(y0+38,0,1,43,38,3),(y0+54,0,0,38,34,2.8),(y0+63,0,-1,24,22,2.4),(y0+65,0,-1,14,13,2.2)],k=6)
    add('head','shell',hd); vis=hd.scale((1.012,1,1.03))^Manifold.batch_hull([cyl('z',13,60,(sx*17.5,y0+27+sy*4.5,40)) for sx in(-1,1) for sy in(-1,1)])
    add('head','visor',vis); eye=lambda q:Manifold.batch_hull([cyl('z',4.6,60,(q*14,y0+27+d,40)) for d in(-4.5,4.5)]); g=hd.scale((1.02,1,1.045))
    add('head','glow',*[g^eye(q) for q in(1,-1)],)
    # 眉：微微压低，有侠气
    for q in(1,-1): add('head','glow',g^box(12,2.2,60,(0,0,40)).rotate((0,0,q*14)).translate((q*14.5,y0+41,0)))
    # 头发：后脑和鬓角，前额刘海
    hair=hd.scale((1.045,1.0,1.06)); back=hair^box(200,58,80,(0,y0+42,-36.5)); top=hair^box(200,40,200,(0,y0+67,0))
    fr=hair^Manifold.batch_boolean([prism([(-46,y0+66),(46,y0+66),(46,y0+48),(30,y0+44.5),(16,y0+49),(2,y0+44),(-10,y0+50),(-28,y0+45),(-46,y0+49)],80,40)],__import__('manifold3d').OpType.Add)
    add('head','ink',back,top,fr); 
    for q in(1,-1): add('head','ink',sweep([(q*42,y0+50,10),(q*44.5,y0+36,14),(q*43.5,y0+20,17),(q*39.5,y0+7,19)],[5,5.5,4,1],12,.55,(1,0,0)))
    # 斗笠：竹编，后仰 11°，从上往下看也能看到脸
    pr=[(0,40),(3,39.5),(10,33),(26,21.5),(46,10),(63,2.5),(66,0),(65,-1.6),(45,6.5),(25,17.5),(0,30)]
    hat=Manifold.revolve(CrossSection([np.array(pr[::-1],float)]),72).rotate((-90,0,0)); assert hat.volume()>0
    ribs=[sweep([(3,40,0),(10,33.6,0),(26,22,0),(46,10.6,0),(64,2.4,0)],[1.1]*5,6).rotate((0,a,0)) for a in range(0,360,20)]
    rings=[Manifold.revolve(CrossSection([np.array([(r-1.1,h),(r,h-1),(r+1.1,h),(r,h+1.1)],float)]),72).rotate((-90,0,0)) for r,h in((14,30.6),(24,23),(35,16.4),(46,10.4),(56,5.8))]
    rim=Manifold.revolve(CrossSection([np.array([(65+1.9*math.cos(a),-.6+1.9*math.sin(a)) for a in np.arange(10)*2*math.pi/10])]),72).rotate((-90,0,0))
    pose=lambda m:m.rotate((-11,0,0)).translate((0,y0+59,-4))
    add('head','bamboo',pose(hat),*[pose(m) for m in ribs+rings]); add('head','wood',pose(rim)); add('head','red',pose(ball(4.2,(0,41,0))))
    for q in(1,-1): soft('head','red',sweep([(q*44,y0+50,2),(q*45.5,y0+34,6),(q*40,y0+14,10),(q*26,y0-1,16)],[1.3]*4,8))
def weapons():
    """兵器坐标：握点在原点，尖端朝 +z，刃朝 -y。软头、轻量"""
    W={}
    blade=Manifold.batch_hull([prism([(-1.4,0),(0,6.5),(1.4,0),(0,-6.5)],1,18),prism([(-1.1,0),(0,5),(1.1,0),(0,-5)],1,144),ball(1,(0,0,160),8)]).translate((0,0,12))
    W['sword']=dict(steel=[blade],gold=[rbox(7,17,5,2,(0,-3.7,27),10),ball(5.2,(0,0,-22),16)],wood=[cyl('z',4.3,48,(0,0,2))],red=[sweep([(0,0,-25),(0,-8,-31),(0,-22,-33),(0,-36,-32)],[1.4,2.4,3.2,3.8],10,.6,(1,0,0))])
    sec=[]; pts=[(16,0,6),(60,2,7),(110,7,8.5),(140,13,7),(158,20,.8)]
    for (z,y,r),(z2,y2,r2) in zip(pts,pts[1:]): sec.append(Manifold.batch_hull([box(1.6,2*r,.5,(0,y,z)),box(1.6,2*r2,.5,(0,y2,z2))]))
    W['dao']=dict(steel=[x.translate((0,0,12)) for x in sec],gold=[disc('z',10,3.5,(0,0,26))^box(40,40,40,(0,-15.2,26)),ball(5,(0,0,-23),16)],ink=[cyl('z',4.4,50,(0,0,1))],red=[sweep([(0,0,-26),(0,-9,-33),(0,-24,-35),(0,-38,-33)],[1.4,2.8,3.6,4.2],10,.5,(1,0,0))])
    W['spear']=dict(wood=[cyl('z',4,330,(0,0,35))],steel=[Manifold.batch_hull([prism([(-1.5,0),(0,5),(1.5,0),(0,-5)],1,203),prism([(-1.8,0),(0,8),(1.8,0),(0,-8)],1,214),ball(.8,(0,0,246),8)])],gold=[cyl('z',5.2,8,(0,0,199)),ball(4.6,(0,0,-131),14)],red=[loft([(178,0,0,9.5,9.5,2),(182,0,0,11,11,2),(196,0,0,5,5,2)],n=18).rotate((90,0,0)).mirror((0,1,0)) if False else cyl('z',11,16,(0,0,187),r2=5,n=18)])
    W['staff']=dict(red=[cyl('z',4.6,250)],gold=[cyl('z',5.4,38,(0,0,s*140)) for s in(-1,1)])
    return W
def mirror_all():
    for D in(P,SOFT):
        for l in[k for k in D if k[0]=='L']: D['R'+l[1:]]={m:[s.mirror((1,0,0)) for s in v] for m,v in D[l].items()}
    for s in[s for s in SERVOS if s[0][0]=='L']: SERVOS.append(('R'+s[0][1:],s[1].mirror((1,0,0)),s[2].mirror((1,0,0)),s[3],'R'+s[4][1:]))
def spin(m,ax,d,o): return m.translate(tuple(-np.array(o,float))).rotate({'x':(d,0,0),'y':(0,d,0),'z':(0,0,d)}[ax]).translate(tuple(np.array(o,float)))
def carve(l,mats,by,j,step=4,over=3):
    """外壳避让：把 l 上的外壳，减去对方连杆绕关节 j 转过整个行程扫过的地方"""
    _,_,o,a,lo,hi=JD[j]; other=union([m for x in by for v in P[x].values() for m in v]+[b for x in by for a_,b,h,k,q in SERVOS if a_==x]); sgn=1 if j==by[0] else -1
    c=np.array(other.bounding_box()); mid=(c[:3]+c[3:])/2; other=other.translate(tuple(-mid)).scale(tuple(1+1.6/(c[3:]-c[:3]))).translate(tuple(mid))
    sw=[spin(other,a,sgn*d,o) for d in np.arange(lo-over,hi+over+.1,step)]
    for m in mats: P[l][m]=[functools.reduce(lambda x,y:x-y,sw,q) for q in P[l][m]]
def wedge(l,mats,o,up,front,ang):
    """关节折起一侧切斜面：过转轴、离肢体轴线 ang 度的平面以外切掉"""
    w=box(200,200,200,(0,0,100*front)); w=w.rotate((front*up*ang,0,0)).translate(tuple(np.array(o,float)))
    for m in mats: P[l][m]=[q-w for q in P[l][m]]
def clearances():
    wedge('LarmB',['shell'],(SX,Y_EL,0),1,1,36); carve('Lforearm',['shell','red'],['LarmB'],'Lforearm')
    wedge('Lthigh',['shell'],(LX,Y_KN,0),1,-1,38); carve('Lshin',['shell','red'],['Lthigh'],'Lshin')
    carve('Lthigh',['shell','ink'],['LhipB'],'Lthigh'); carve('Lthigh',['shell','red','gold'],['LhipA'],'Lthigh'); carve('Lfoot',['ink','shell'],['Lshin'],'Lankle'); carve('Lhand',['ink','shell','gold'],['Lwrist'],'Lhand')
def build(): leg(); arm(); body(); headp(); clearances(); mirror_all(); return P,SOFT,SERVOS,weapons()
# 电子件（示意占位）：剑匣里树莓派 5 和 3S 电池，头里 2 英寸屏，胸口喇叭
ELEC=[('torso','pcb',box(56,85,17,(0,361,-50))),('torso','batt',box(34,75,17.5,(0,366,-72)) if False else rbox(26,74,20,2,(0,355,-74),8)),('head','pcb',box(58,36,3,(0,442,31))),('torso','servo',cyl('z',14,8,(26,323,20)))]
def union(l): return Manifold.batch_boolean(l,__import__('manifold3d').OpType.Add)
if __name__=='__main__':
    import trimesh,time; t=time.time(); p,so,sv_,w=build(); print('build %.1fs'%(time.time()-t),'links',len(p),'servos',len(sv_),{k:sum(s[3]==k for s in sv_) for k in('ST3215','STS3032','2g')})
    lo=np.min([m.bounding_box()[:3] for d in p.values() for v in d.values() for m in v],0); hi=np.max([m.bounding_box()[3:] for d in p.values() for v in d.values() for m in v],0); print('size',(hi-lo).round(1),'tris',sum(m.num_tri() for d in p.values() for v in d.values() for m in v))
    for l,b,h,k,j in sv_:
        if l[0]=='R': continue
        u=union([m for v in p[l].values() for m in v]); out=(b-u).volume()/b.volume(); 
        if out>.02: print('舵机露出外壳',l,'->',j,'%.0f%%'%(100*out))
    m=trimesh.load('/dl/servo.stl'); m.apply_scale(1000); c=m.vertices[(m.vertices[:,2]>17)]; print('horn center x',c[:,0].min(),c[:,0].max(),'mid',(c[:,0].min()+c[:,0].max())/2)
