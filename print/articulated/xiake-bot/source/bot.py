"""整机：关节表、零件、舵机，接口与概念模型 robot（shapes.py）一致，动作和仿真程序直接换用这一份"""
import numpy as np, functools
import shapes as _s, armp as A, body as H, parts as Q
from shapes import MAT,ball,box,rbox,cyl,union,spin,weapons as _weapons
from body import D,YV,YB,YP,YK,YA,YR,YS,YN,YH,bx,rod,OUT,CUT,tf
from manifold3d import Manifold
LX=40; Y_AR,Y_AP,Y_KN,Y_HP,Y_HR,Y_HY,Y_W=YR,YA,YK,YP,YB,YV-18.7,H.Y3
SX=77.; Y_SH=YS; Y_UY=A.Y3+D; Y_EL=A.Y4+D; Y_WR=A.Y5+D; Y_WP=A.Y6+D; HX=A.HXY[0]; Y_HAND=Y_WP+A.HXY[1]; Y_F1=Y_WP+A.MY; Y_F2=Y_F1-A.L1; PX=-A.MX; Y_NY=YN+33; Y_NP=YH; GT=0
MAT=dict(MAT,rubber=('#2a2a2d',.0,.9),sm=('#3d4247',.2,.5))
def chain():
    J=[('pelvis',None,(0,Y_W,0),None,0,0),('torso','pelvis',(0,Y_W,0),'y',-60,60),('neck','torso',(0,Y_NY,0),'y',-80,80),('head','neck',(0,Y_NP,0),'x',-12,20)]
    arm=[('shoulder','torso',(47.2,Y_SH,0),'x',-190,70),('armA','shoulder',(SX,Y_SH,0),'z',4,85),('armB','armA',(SX,Y_UY,0),'y',-110,110),('forearm','armB',(SX,Y_EL,0),'x',-105,0),('wrist','forearm',(SX,Y_WR,0),'y',-150,150),('hand','wrist',(SX,Y_WP,0),'x',-18,65),('fA1','hand',(SX+PX,Y_F1,7.6),'z',-95,0),('fA2','fA1',(SX+PX,Y_F2,7.6),'z',-98,0),('fB1','hand',(SX+PX,Y_F1,-7.6),'z',-95,0),('fB2','fB1',(SX+PX,Y_F2,-7.6),'z',-98,0),('th1','hand',(SX+.2,Y_WP,11.8),'y',-85,10)]
    leg=[('hipA','pelvis',(LX,Y_HY,0),'y',-40,40),('hipB','hipA',(LX,Y_HR,0),'z',-20,40),('thigh','hipB',(LX,Y_HP,0),'x',-88,40),('shin','thigh',(LX,Y_KN,0),'x',0,88),('ankle','shin',(LX,Y_AP,0),'x',-44,40),('foot','ankle',(LX,Y_AR,0),'z',-20,20)]
    for s,q in(('L',1),('R',-1)):
        for n,p,o,a,lo,hi in arm+leg:
            if q<0 and a in'yz': lo,hi=-hi,-lo
            J.append((s+n,p if p in('torso','pelvis') else s+p,(o[0]*q,o[1],o[2]),a,lo,hi))
    return J
JOINTS=chain(); JD={j[0]:j for j in JOINTS}
MIR=H.MIR; AT=lambda m:m.translate(Q.TR)
# 名称 → (装在哪一节, 驱动的关节, 型号, 坐标系, 是否镜像)
def servo_table():
    T=dict(waist=('pelvis','torso','ST3215',H.WAIST,0),neck_yaw=('torso','neck','STS3032',H.NECK,0),neck_pitch=('head','head','STS3032',H.HEAD,0)); L=H.SV_L
    for s,m in(('L',0),('R',1)): T.update({f'{s}_hip_yaw':('pelvis',s+'hipA','ST3215',L['hipA'],m),f'{s}_hip_roll':(s+'hipA',s+'hipB','ST3215',L['hipB'],m),f'{s}_hip_pitch':(s+'thigh',s+'thigh','ST3215',L['thigh'],m),f'{s}_knee':(s+'thigh',s+'shin','ST3215',L['shin'],m),f'{s}_ankle_pitch':(s+'shin',s+'ankle','ST3215',L['ankle'],m),f'{s}_ankle_roll':(s+'foot',s+'foot','ST3215',L['foot'],m),f'{s}_shoulder_pitch':('torso',s+'shoulder','ST3215',H.SHL,m)})
    w=lambda F:np.c_[F[:,:3],F[:,3]+np.array(Q.TR)]; f=lambda F:np.c_[F[:,:3],F[:,3]+np.array(Q.TR)+[0,A.Y6,0]]
    for s,m in(('R',0),('L',1)): T.update({f'{s}_shoulder_roll':(s+'shoulder',s+'armA','ST3215',w(A.S2),m),f'{s}_arm_yaw':(s+'armA',s+'armB','ST3215',w(A.S3),m),f'{s}_elbow':(s+'armB',s+'forearm','ST3215',w(A.S4),m),f'{s}_wrist_yaw':(s+'forearm',s+'wrist','STS3032',w(A.S5),m),f'{s}_wrist_pitch':(s+'wrist',s+'hand','STS3032',w(A.S6),m),f'{s}_finger_a':(s+'hand',s+'fA1','FS0307',f(A.FA),m),f'{s}_finger_b':(s+'hand',s+'fB1','FS0307',f(A.FB),m),f'{s}_thumb':(s+'hand',s+'th1','FS0307',f(A.FT),m)})
    return T
ST=servo_table(); FSA=dict(finger_a=0,finger_b=180,thumb=None)
@functools.lru_cache(None)
def _real(t,k): return A.st3215()+A.PLUG if t=='ST3215' else A.sts() if t=='STS3032' else A.fs(FSA[k])
def real(n):
    """核对用的舵机真实外形（含插头，来自第三方模型，不分发）"""
    l,j,t,F,m=ST[n]; x=tf(_real(t,n[2:] if t=='FS0307' else ''),F); return MIR(x) if m else x
@functools.lru_cache(None)
def _vis(t,k):
    """展示用的舵机：自己按尺寸画的简化外形"""
    if t=='ST3215': c=lambda x0,x1,z0,z1:Manifold.batch_hull([bx(x0,x1,-11.6,11.6,z0,z1),bx(x0+.8,x1-.8,-12.4,12.4,z0,z1)]); b=OUT(c(-35.2,10.2,-15.9,-9.4),c(-35,10,-9.4,9.6),c(-35.2,10.2,9.6,15.9),bx(-34.5,-12,-7,7,15.9,17)); h=OUT(*[CUT(rod((0,0,a),(0,0,b_),10),*[rod((x,y,a-1 if s<0 else b_-1.2),(x,y,a+1.2 if s<0 else b_+1),1.5) for x,y in H.HR],rod((0,0,-19),(0,0,-16.9),3) if s<0 else rod((0,0,17.9),(0,0,19),3)) for a,b_,s in((15.9,18.7,1),(-17.7,-15.9,-1))]); return b,h
    m=_real(t,k); return m,rod((0,0,0),(0,0,.1),.1)
def vis(n):
    l,j,t,F,m=ST[n]; b,h=_vis(t,n[2:] if t=='FS0307' else ''); r=[tf(b,F),tf(h,F)]; return [MIR(x) for x in r] if m else r
ELEC=[('torso','pcb',box(30,65,2,(-12.5,383,-45.2))),('torso','pcb',box(33,42,2,(12,383,-55))),('torso','horn',box(24,30,7,(13,383,-50.4))),('torso','batt',rbox(35,75,21,2,(0,380,-75),8)),('torso','pcb',box(11.5,43,15,(23.8,384,-71.5))),('torso','pcb',box(11.5,43,15,(-23.8,384,-71.5))),('torso','horn',cyl('z',10,4,(6.5,345,22.6))),('head','visor',box(58,35,4,(0,H.Y0+29.5,28.6)))]
WPN={k:v for k,v in _weapons().items()}
def weapons(): return WPN
SOFTK={'scarf'}
P,SOFT,SERVOS={},{},[]
def build():
    if P: return P,SOFT,SERVOS,WPN
    pr,_=Q.load(); [P.setdefault(j[0],{}) for j in JOINTS]
    for k,m in pr.items(): l,mt=Q.T[k][:2]; (SOFT.setdefault(l,{}) if k in SOFTK else P[l]).setdefault(mt,[]).append(m)
    for n,(l,j,t,F,m) in ST.items(): SERVOS.append((l,*vis(n),t,j))
    return P,SOFT,SERVOS,WPN
