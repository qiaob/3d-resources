"""小侠客：腿、腰、躯干、头、剑匣的可打印零件。单位毫米；x 朝机器人左边，y 向上，z 向前，脚底 y=0。左侧建模，右侧镜像。"""
import numpy as np,functools,math
import armp as A, shapes as B
from armp import bx,rod,frame,frame3,cradle,cradle_holes,yoke,tf,FIT,HATCH,HR,sts,sts_pocket,STS_EAR,STS_HORN,PLUG
from shapes import loft,rbox,cyl,ball,prism,sweep
from manifold3d import Manifold,CrossSection,OpType
OUT=lambda *a:Manifold.batch_boolean(list(a),OpType.Add) if len(a)>1 else a[0]
CUT=lambda a,*b:Manifold.batch_boolean([a,*b],OpType.Subtract)
D=15.7            # 比概念模型整体抬高
X=40.; YR,YA,YK,YP,YB=21.,65.,135.,210.,250.   # 踝横滚、踝俯仰、膝、胯俯仰、胯横滚
YV=308.7          # 骨盆三只舵机
YS=378+D; YN=369+D; YH=YN+33+19; Y0=YH-6.7     # 肩、颈舵机底面、点头轴、下巴
SV_L=dict(hipA=frame((X,YV,0),(0,-1,0),(0,0,-1)),hipB=frame((X,YB,0),(0,0,1),(0,1,0)),thigh=frame((X,YP,0),(1,0,0),(0,-1,0)),shin=frame((X,YK,0),(1,0,0),(0,1,0)),ankle=frame((X,YA,0),(1,0,0),(0,1,0)),foot=frame((X,YR,0),(0,0,1),(1,0,0)))
WAIST=frame((0,YV,0),(0,1,0),(0,0,-1)); SHL=frame((28.5,YS,0),(1,0,0),(0,-1,0))
NECK=frame3((0,YN,0),(0,1,0),(0,0,-1)); HEAD=frame3((14.,YH,0),(-1,0,0),(0,0,1))
ALL=bx(-300,300,-50,700,-300,300)
def grow(m,d=.3):
    m=m.simplify(.03); return OUT(*[m.translate(tuple(np.array(v)*d)) for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(.6,.6,.6),(-.6,.6,.6),(.6,.6,-.6),(-.6,.6,-.6),(.6,-.6,.6),(-.6,-.6,.6),(.6,-.6,-.6),(-.6,-.6,-.6))])
def swept(m,ax,o,lo,hi,step=5): return OUT(*[B.spin(m,ax,a,o) for a in np.linspace(lo,hi,max(2,int((hi-lo)/step)+1))])
def pocket(F,ext=60): return tf(bx(-35.2-FIT,ext,-12.4-FIT,12.4+FIT,-15.9-FIT,15.9+FIT)+HATCH,F)
def rear(F,d=40): return tf(bx(-30.4,-11,-9.9,9.9,-d,0),F)
def openings(F,ext=60,d=40): return OUT(pocket(F,ext),rear(F,d),tf(cradle_holes(),F))
CR=6.,6.
ENV=OUT(bx(-35.2,10.2,-12.4,12.4,-15.9,15.9),bx(-35,-2,-7.2,7.2,0,17.2),bx(-30,-14,-9.3,9.3,-17.7,0),rod((0,0,15),(0,0,18.7),10),rod((0,0,-15),(0,0,-17.7),10),rod((0,0,0),(0,0,20.3),3),rod((0,0,0),(0,0,-18.4),3.1)) # ST3215 外形包络
# ---------- 腿（左） ----------
def hip_a():
    F=SV_L['hipB']; top=YV-18.7; p=tf(cradle(*CR,te=top-YB-35.2-FIT),F)
    h=OUT(*[rod((X+a,top-6,b),(X+a,top+1,b),1.65)+rod((X+a,top-5,b),(X+a,top-2.6,b),3.2,1.65)+rod((X+a,top-20,b),(X+a,top-5+.01,b),3.2) for a,b in HR])+rod((X,top+1,0),(X,top-1.9,0),3.2)
    return CUT(p,openings(F),h)
def hip_b():
    f1,f2=SV_L['hipB'],SV_L['thigh']; pl=bx(X-21.2,X+22.2,YB-21.5,YB-17.5,-21.2,22.2)
    g=[Manifold.batch_hull([bx(X-9,X+9,YB-24,YB-21,s*18.7 if s>0 else -21.2,22.2 if s>0 else -17.7),bx(X-9,X+9,YB-21.6,YB-21,-s*0+(12 if s>0 else -21.2),22.2 if s>0 else -12)]) for s in(1,-1)]
    return CUT(OUT(tf(yoke(21.5),f1),tf(yoke(YB-21.5-YP+1),f2),pl),rod((X,YB-30,0),(X,YB,0),6))
def thigh():
    f1,f2=SV_L['thigh'],SV_L['shin']; te=(YP-YK-70.9)
    sh=loft([(157,X,0,21,17.5,3.2),(161,X,.5,24,20.5,3.2),(173,X,1,25,21.5,3),(184,X,.5,24,20.5,3),(189,X,0,21,17.8,3)])
    p=OUT(tf(cradle(*CR,te=te),f1),tf(cradle(*CR,te=te),f2),sh); return CUT(p,openings(f1),openings(f2),*[rod((X+10,173,z),(X+60,173,z),1.35) for z in(-9,9)])
def skirt():
    pl=loft([(142,X+29.4,1,1.6,18,4),(145,X+30,1,2.2,22,4),(172,X+29.8,1,2.4,22,4),(189,X+28.8,0,2.2,18,4),(192,X+28,0,1.5,14,4)]); post=[rod((X+24.6,173,z),(X+29,173,z),3.2) for z in(-9,9)]
    t=CUT(OUT(pl,*[rod((X+24.6,173,z),(X+29.6,173,z),4) for z in(-9,9)]),bx(X-60,X+24.4,100,200,-60,60)); t=CUT(t,thigh()); return CUT(t,OUT(*[rod((X+20,173,z),(X+60,173,z),1.65)+rod((X+29.6,173,z),(X+60,173,z),3.1) for z in(-9,9)]))
def shin():
    fk,fa=SV_L['shin'],SV_L['ankle']; st=OUT(tf(yoke(28.5),fk),tf(bx(24,29,-14,14,-21.2,22.2),fk),tf(cradle(*CR,te=6.6),fa))
    sh=loft([(83,X,0,21,17.5,3.2),(87,X,0,24.5,20.5,3.2),(98,X,-.5,25.5,22,3),(108,X,0,24.5,19.5,3),(114,X,0,21.5,15,3)]); band=loft([(94,X,-.5,26.1,22.6,3),(95,X,-.5,26.5,23,3),(99,X,-.5,26.5,23,3),(100,X,-.5,26.1,22.6,3)])
    kn=loft([(106,X,17.5,9.5,3.5,2.6),(116,X,21.5,13,4,2.6),(133,X,22,11,3,2.4),(142,X,20,5,2,2.2)]); mv=OUT(tf(bx(-35.4,10.4,-15.9,15.9,-18.8,18.8),fk),tf(rod((0,0,-23),(0,0,23),10.6),fk)); sw=swept(mv,'x',(X,YK,0),-115,3,6)
    p=OUT(CUT(OUT(sh,kn,band),sw),st); return CUT(p,openings(fa),tf(OUT(*[rod((x,y,21.2),(x,y,60),3.1)+rod((x,y,-20.2),(x,y,-60),3.1) for x,y in HR]),fk))
AY=frame((X,YR,0),(0,0,1),(0,-1,0))
def ankle():
    return CUT(OUT(tf(yoke(21.5),SV_L['ankle']),bx(X-21.2,X+22.2,YA-21.5,YA-17.5,-21.2,22.2),tf(yoke(YA-21.5-YR+1,wr=(-5,11)),AY)),rod((X-12,YA-30,0),(X-12,YA,0),4.5))
def boot(o=0):
    cx=X+10; return loft([(0,cx,5,29-o,50-o,3.2),(2,cx,5,31-o,52-o,3.2),(9,cx,5,31.5-o,52.5-o,3),(20,cx,3.5,31-o,50-o,2.8),(28,cx,1,29.5-o,44-o,2.8),(35-o,cx,-1,26.5-o,36-o,2.8)])
def foot():
    F=SV_L['foot']; o=(X,YR,0); sl=[]
    for z0,z1 in((-25.5,-15.6),(15.6,26.)):
        c=rod((X,YR,z0),(X,YR,z1),11.8); sl+=[c,Manifold.batch_hull([rod((X,YR,z0),(X,YR,z1),11.8),rod((X-60,YR,z0),(X-60,YR,z1),11.8)]),Manifold.batch_hull([rod((X,YR,z0),(X,YR,z1),11.8),bx(X-25,X+25,48,52,z0,z1)]),bx(X-60,X,YR,60,z0,z1)]
    sw=OUT(*sl,swept(bx(X-22.2,X+23.2,YA-22.5,YA-10,-26,27),'z',o,-22,22,4)); slide=hs=bx(-300,-299,0,1,0,1)
    plug=tf(bx(-19,60,-9.6,9.6,-25,-15),F); near=bx(-40,X-9.9,8.4,60,-16.2,16.2)
    p=OUT(boot()^bx(-300,300,2,100,-300,300),tf(cradle(6,6,te=3),F)^bx(-300,X+38.3,0,100,-300,300))
    p=CUT(p,sw,slide,hs,tf(bx(-35.2-FIT,60,-12.4-FIT,12.4+FIT,-15.9-FIT,15.9+FIT)+HATCH,F),rear(F,18.4),plug,near,bx(-50,X-9.9,2,34,-15.3,15.3),*[rod((X-20,5.2,z),(X+6,5.2,z),1.35) for z in(-10,10)],*[rod((X+a,YR+b,s*17),(X+a,YR+b,s*70),2.4) for a,b in HR for s in(-1,1)],*[rod((X+29,YR+b,18),(X+29,YR+b,70),2.2) for b in(-10.25,10.25)],*[rod((X+32.8,YR+b,-17.5),(X+32.8,YR+b,-70),2.2) for b in(-10.25,10.25)]); return max(p.decompose(),key=lambda m:m.volume())
def foot_cap(): p=CUT(bx(X-13.4,X-10.2,2.3,33,-15,15),*[rod((X-20,5.2,z),(X,5.2,z),1.65)+rod((X-20,5.2,z),(X-12,5.2,z),3.1) for z in(-10,10)]); return p
def sole(): return boot(.6)^bx(-300,300,0,2,-300,300)
# ---------- 骨盆 ----------
MIR=lambda m:m.mirror((1,0,0))
def belt(): return loft([(274.5+D,0,-8,54,27,4),(277+D,0,-8,57,30,4),(290+D,0,-8,58,31.5,4),(308+D,0,-8,55,30,4),(310+D,0,-8,53,28,4)])
def horn_open(F): return tf(OUT(bx(-11.8,60,-12.65,12.65,15,30),rod((0,0,15),(0,0,40),12.2),bx(-12,60,-12.65,12.65,-40,-15)),F)
def pelvis():
    L=SV_L['hipA']; c=tf(cradle(*CR,te=3.4),L); p=OUT(c,MIR(c),tf(cradle(*CR,te=3.4),WAIST),belt()^bx(-300,300,YV-18.4,YV+18.4,-38.85,6))
    q=OUT(openings(L),horn_open(L)); return CUT(p,q,MIR(q),openings(WAIST),horn_open(WAIST),*[rod((s*20,y,-8),(s*20,y,7),1.35) for s in(-1,1) for y in(YV-10,YV+10)])
def belt_cover():
    inn=loft([(277+D,0,-8,51.5,24.5,4),(290+D,0,-8,55.6,29,4),(307.8+D,0,-8,52.6,27.6,4)]); f=belt()^bx(-300,300,YV-18.2,YV+17,6.3,100); bo=[rod((s*20,y,6.3),(s*20,y,30),4.2) for s in(-1,1) for y in(YV-10,YV+10)]
    p=OUT(CUT(f,inn),OUT(*bo)^f); sv=OUT(*[tf(ENV,F) for F in(SV_L['hipA'],WAIST)],MIR(tf(ENV,SV_L['hipA']))); return CUT(p,grow(sv,.5),bx(-13,13,YV+14.4,YV+40,-10,20),horn_open(WAIST),horn_open(SV_L['hipA'])^bx(-300,300,0,YV-17,-300,13),MIR(horn_open(SV_L['hipA'])^bx(-300,300,0,YV-17,-300,13)),*[rod((s*20,y,0),(s*20,y,40),1.65)+rod((s*20,y,11),(s*20,y,40),3.1) for s in(-1,1) for y in(YV-10,YV+10)])
def buckle(): return CUT(OUT(cyl('z',10,4,(0,YV+3,25)),),belt()^bx(-300,300,0,500,-300,300))
# ---------- 躯干 ----------
PF=[(-22,345),(22,345),(0,396.5)]; Y3=YV+18.7
def chest():
    c=tf(cradle(8,8,te=3.2),SHL); p=[c,MIR(c)]
    for s in(-1,1):
        z0,z1=sorted((s*12.65,s*15.65)); p+=[bx(-12.5,12.5,352,405.2,z0,z1),bx(-31,31,Y3+6,356,z0,z1),bx(s*31 if s<0 else 28,-28 if s<0 else 31,Y3+6,356,-15.65,15.65)]+[rod((a,b,s*12.65),(a,b,s*22),4.2) for a,b in PF]+[rod((a,b,s*8),(a,b,s*15),4.2) for a,b in PF[:2]]
    p+=[rod((0,Y3,0),(0,Y3+6.2,0),24,n=64),bx(-31,31,Y3+6,Y3+9,-15.65,15.65),bx(-8.9,8.9,401,405.2,-26,15.65),bx(-8.9,8.9,397,405.2,-26,-17.7),bx(-8.9,8.9,397,405.2,6,13),Manifold.batch_hull([bx(-8.9,8.9,380,381,-15.7,-15),bx(-8.9,8.9,397,398,-26,-15)])]
    q=OUT(openings(SHL),tf(OUT(bx(-12,60,-12.65,12.65,15,18.8),bx(-12,60,-10.6,10.6,-18.7,0)),SHL)); neck=OUT(bx(-6.2,6.2,YN-3,430,-17.5,5.92),bx(-6.4,6.4,YN+20.5,430,-22.4,10.6),*[rod((a,YN+21,-z),(a,YN+10.5,-z),.85) for z,a in STS_EAR])
    w=OUT(bx(-8.5,8.5,366,391,-40,40)^bx(-300,300,0,500,-15.7,40),bx(-8.5,8.5,366,379,-40,0),*[rod((s*40,346,0),(s*20,346,0),6) for s in(-1,1)],bx(-14,14,341,352,-40,40)); scr=OUT(*[rod((a,Y3-1,b),(a,Y3+20,b),1.65)+rod((a,Y3+3.5,b),(a,Y3+80,b),3.1) for a,b in HR],rod((0,Y3-1,0),(0,Y3+1.9,0),3.2),rod((0,Y3,0),(0,Y3+60,0),2.6)); ph=OUT(*[rod((a,b,s*9.),(a,b,s*23),1.35) for a,b in PF for s in(-1,1)])
    ch=OUT(*[tf(ENV,SHL).translate((dx,t,0)) for t in range(0,48,3) for dx in(-.15,.15)]); dr=OUT(*[rod((9,YS-32.8,z),(-60,YS-32.8,z),2.2) for z in(-10.25,10.25)]); return CUT(OUT(*p),q,MIR(q),neck,w,scr,ph,ch,MIR(ch),dr)
def torso(o=0): return loft([(312.5+D+o,0,-2,44-o,27-o,3.6),(315+D+o,0,-2,46-o,29-o,3.6),(335+D,0,-1,46.5-o,30-o,3.4),(362+D,0,0,49-o,32-o,3.4),(384+D-o*.5,0,0,49-o,29-o,3.2),(393+D-o,0,0,43-o,24-o,3),(396+D-o,0,0,36-o,20-o,3)])
_fr=None
def _inside():
    global _fr
    if _fr is None: s=tf(ENV+PLUG,SHL); _fr=OUT(*[OUT(chest(),s,MIR(s),tf(sts(),NECK)).simplify(.06).translate(tuple(np.array(v)*.35)) for v in((1,1,0),(1,-1,0),(-1,1,0),(-1,-1,0),(0,0,1),(0,0,-1))],rod((-60,YS,0),(60,YS,0),15.2),rod((0,405,0),(0,440,0),13))
    return _fr
def shell(f):
    t=torso(); s=CUT(t,torso(2.2)); half=bx(-46.8,46.8,Y3+6.6,430,.15 if f>0 else -100,100 if f>0 else -.15); bo=[rod((a,b,f*22.3),(a,b,f*(60 if f>0 else 37.6)),5) for a,b in PF]
    p=OUT(s,OUT(*bo)^(t if f>0 else ALL))^half; p=CUT(p,_inside(),*[rod((a,b,f*20),(a,b,f*60),1.7) for a,b in PF]); 
    if f>0: p=CUT(p,*[rod((a,b,25),(a,b,60),3.1) for a,b in PF],*[rod((6.5+3.4*i,345+3.4*j,16),(6.5+3.4*i,345+3.4*j,60),1.0) for i in range(-2,3) for j in range(-2,3) if abs(i)+abs(j)<4])
    return max(p.decompose(),key=lambda m:m.volume())
def collar():
    lap=lambda w,o:prism([(44+o,402+D),(44+w+o,402+D),(-24+w*.6+o,312+D),(-24-w*.6+o,312+D)],80,40); t=torso(); big=torso(-1.8); f=bx(-43,43,Y3+7,403,3,100)
    a=(big^lap(9,0))^f; b=(big^(MIR(lap(9,0))^bx(-200,200,371+D-15,500,-200,200)))^f; scr=OUT(*[rod((x,y,20),(x,y,70),3.3) for x,y in PF]); ar=OUT(rod((30,YS,0),(60,YS,0),16),MIR(rod((30,YS,0),(60,YS,0),16)))
    return max(CUT(OUT(a,b),t,scr,ar).decompose(),key=lambda m:m.volume())
ZC=-63.
def pack(o=0): return loft([(318+D+o,0,ZC,29-o,22-o,5),(321+D+o,0,ZC,32-o,25.4-o,5),(380+D,0,ZC,34-o,25.4-o,5),(407+D-o,0,ZC,34-o,25.4-o,5),(411+D-o,0,ZC,32-o,24.5-o,5)])
POSTS=[(s*26,y) for s in(-1,1) for y in(353,414)]; SCB=[372,398]
def backpack():
    b=pack(); inn=pack(2.4); p=OUT(CUT(b,inn),OUT(*[rod((x,y,-79),(x,y,-66),4.2) for x,y in POSTS],*[Manifold.batch_hull([rod((x,y,-66),(x,y,-65),4.2),bx(30,33.5,y-3,y+3,-60,-50) if x>0 else bx(-33.5,-30,y-3,y+3,-60,-50)]) for x,y in POSTS])^b)^bx(-300,300,0,500,-79,0)
    rim=CUT(pack(1.1),pack(2.4))^bx(-300,300,0,500,-79,-76); return CUT(p,*[rod((a,b_,-60),(a,b_,-20),1.7) for a,b_ in PF],rod((0,372,-60),(0,372,-20),9),*[rod((x,y,-80),(x,y,-67),1.35) for x,y in POSTS],*[rod((s*25,y,ZS+3),(s*40,y,ZS+3),1.7) for s in(-1,1) for y in SCB],*[bx(s*26 if s>0 else -40,40 if s>0 else -26,372+i*6,375+i*6,-52,-44) for s in(-1,1) for i in range(4)])
def pack_lid():
    p=OUT(CUT(pack(),pack(2.4)),OUT(*[rod((x,y,-90),(x,y,-79.2),4.2) for x,y in POSTS])^pack(.2))^bx(-300,300,0,500,-100,-79.2); return CUT(p,*[rod((x,y,-95),(x,y,-70),1.7)+rod((x,y,-95),(x,y,-86.6),3.1) for x,y in POSTS],*[bx(-16+i*6,-13+i*6,390,408,-95,-80) for i in range(6)],*[bx(-16+i*6,-13+i*6,342,352,-95,-80) for i in range(6)])
def emblem(): return prism([(0,14),(12,0),(0,-14),(-12,0)],2.2,ZC-26.7).translate((0,371,0))
SX=39.2
ZS=-72.
def scabbard():
    o=loft([(244+D,SX,ZS,3,8,3),(246+D,SX,ZS,4.7,10,3.4),(400+D,SX,ZS,4.9,10.2,3.4),(404+D,SX,ZS,4.9,10.2,3.4)]); i=loft([(248+D,SX,ZS,1.4,5,2.2),(256+D,SX,ZS,2.1,7.3,2.4),(410+D,SX,ZS,2.3,7.6,2.4)]); return CUT(o,i,*[rod((SX-6,y,ZS+3),(SX-1,y,ZS+3),1.35) for y in SCB])
# ---------- 颈、头 ----------
def neck():
    y=YH; z0,z1=-11.,11.
    o=Manifold.batch_hull([cyl('x',10.5,3.5,(-20.75,y,0)),bx(-22.5,-19,y-19,y-15.5,z0,z1)]); i=Manifold.batch_hull([cyl('x',7,3,(19.1,y,0)),bx(17.6,20.6,y-19,y-15.5,-8,8)]); b=OUT(bx(-22.5,20.6,y-19,y-15.5,z0,z1),rod((0,y-19,0),(0,y-15.5,0),12))
    s=OUT(*[rod((-18,y+a,c),(-24,y+a,c),1.15)+rod((-21.3,y+a,c),(-30,y+a,c),2.1) for a,c in STS_HORN]); h=OUT(*[rod((a,y-20,c),(a,y-10,c),1.15)+rod((a,y-17.2,c),(a,y-10,c),2.2) for a,c in STS_HORN],rod((0,y-20,0),(0,y-17.2,0),2.7),rod((0,y-20,0),(0,y-10,0),1.6))
    return CUT(OUT(o,i,b),s,h,bx(-21.0,-18,y,y+20,-2.7,2.7),rod((-18,y,0),(-21,y,0),2.7),rod((-18,y,0),(-30,y,0),2.2),rod((16,y,0),(30,y,0),1.7))
_nk=None
def NKS():
    global _nk
    if _nk is None: # 颈部支架各放大 0.7 的凸体，绕点头轴扫一遍
        y=YH; e=.7; n=[Manifold.batch_hull([cyl('x',10.5+e,3.5+2*e,(-20.75,y,0)),bx(-22.5-e,-19+e,y-19-e,y-15.5+e,-11-e,11+e)]),Manifold.batch_hull([cyl('x',7+e,3+2*e,(19.1,y,0)),bx(17.6-e,20.6+e,y-19-e,y-15.5+e,-8-e,8+e)]),bx(-22.5-e,20.6+e,y-19-e,y-15.5+e,-11-e,11+e),rod((0,y-19-e,0),(0,y-15.5+e,0),12+e,n=32),rod((-26,y,0),(24,y,0),6.7,n=32)]
        _nk=OUT(*[B.spin(m,'x',a,(0,y,0)) for m in n for a in np.linspace(-22,14,13)])
    return _nk
def skull(kx=0,ky=0,kz=0,k=6):
    y=Y0; return loft([(y-ky*.3,0,-1,24+kx,22+kz,2.6),(y+4,0,0,33+kx,30+kz,2.8),(y+18,0,1,41.5+kx,37+kz,3),(y+38,0,1,43+kx,38+kz,3),(y+54+ky*.4,0,0,38+kx,34+kz,2.8),(y+63+ky,0,-1,24+kx,22+kz,2.4),(y+65+ky,0,-1,14+kx,13+kz,2.2)],k=k)
WG=[(-32,12),(32,12),(0,-24)]; YW=YH+9.7
def head_mount():
    y=YH; p=rbox(23.8,18.1,33.3,2,(5.4,y+.65,5.75),12)^OUT(bx(-6.5,17.3,y-8.4,y+9.7,-30,30)); w=skull(-3.2,-3,-3.2)^bx(-300,300,YW-3,YW,-27,26.3); p=OUT(p,w); 
    q=OUT(tf(sts_pocket(),HEAD),tf(OUT(*[rod((a,b,21),(a,b,9),.85) for a,b in STS_EAR]),HEAD),rod((10,y,0),(20,y,0),1.35),tf(A.sts_wire(1),HEAD)^bx(-60,60,y-30,y,-60,60))
    scr=OUT(rod((-29,YW-4,12),(-29,YW+1,12),0.01) if False else rod((-20,YW-5,-14),(-20,YW+2,-14),6),rod((22,YW-5,-12),(22,YW+2,-12),5)); return CUT(p,q,NKS(),scr,tf(OUT(bx(-13,24,-9,9,20.5,40)),HEAD)^bx(-60,-6.6,0,YW-3.05,-60,60),bx(-60,-6.6,YW-8,YW+3,-6.5,6.5),*[rod((a,YW-9,b),(a,YW+5,b),1.7) for a,b in WG])
def win(o=0): return Manifold.batch_hull([cyl('z',13+o,70,(sx*17.5,Y0+27+sy*4.5,45)) for sx in(-1,1) for sy in(-1,1)])
FR=lambda:prism([(-60,Y0+90),(60,Y0+90),(60,Y0+48),(30,Y0+44.5),(16,Y0+49),(2,Y0+44),(-10,Y0+50),(-28,Y0+45),(-60,Y0+49)],160,60)
def _mask(): return OUT(bx(-200,200,Y0+7,Y0+90,-200,-6),bx(-200,200,Y0+48,Y0+90,-200,200)^FR(),FR())
def _low(): return OUT(bx(-27,27,Y0-20,YW-3.4,-27,27),NKS())
def face():
    s=CUT(skull(),skull(-2.2,-2,-2.2)); lug=OUT(*[rod((a,YW+.2,b),(a,YW+9,b),4) for a,b in WG[:2]],*[Manifold.batch_hull([rod((a,YW+1,b),(a,YW+9,b),4),rod((a*1.2,YW+3,b),(a*1.2,YW+9,b),4)]) for a,b in WG[:2]])
    p=OUT(s,lug^skull(-.5,0,-.5)); p=CUT(p,_mask(),win(),_low(),bx(-200,200,0,900,-200,-6),*[rod((a,Y0-9,b),(a,YW-1,b),2.6) for a,b in WG[:2]],*[rod((a,YW-1,b),(a,YW+8,b),1.35) for a,b in WG[:2]],bx(-30,30,Y0+46,Y0+90,-100,30),bx(-29.4,29.4,Y0+11.6,Y0+47.4,20,30.9)); return max(p.decompose(),key=lambda m:m.volume())
def visor(): return CUT(skull(.4,0,.6),skull(-1.2,0,-1.2))^win(-.25)^bx(-200,200,0,900,0,200)
def eyes(): g=CUT(skull(.7,0,1.),skull(.35,0,.55)); e=[Manifold.batch_hull([cyl('z',4.6,60,(q*14,Y0+27+d,45)) for d in(-4.5,4.5)]) for q in(1,-1)]; br=[B.box(12,2.2,60,(0,0,45)).rotate((0,0,q*14)).translate((q*14.5,Y0+36.6,0)) for q in(1,-1)]; return OUT(*e,*br)^g
def hair():
    h=skull(2.2,2.6,2.6); m=_mask(); boss=OUT(*[rod((a,YW+.2,b),(a,YW+12,b),4) for a,b in WG[2:]],Manifold.batch_hull([rod((0,YW+2,-24),(0,YW+12,-24),4),bx(-4,4,YW+2,YW+16,-36,-33)]),rod((0,Y0+56,-4),(0,Y0+66,-4),6)); s=CUT(h^m,skull(-2.2,-2,-2.2)); fr=CUT(skull(.3,.3,.3),skull(-2.6,-2.6,-2.6))^bx(-200,200,0,900,-5.7,200)
    lock=lambda q:(lambda b:OUT(*[Manifold.batch_hull([b[i],b[i+1]]) for i in range(len(b)-1)]))([ball(1,(0,0,0),16).scale((r*.55,r,r)).translate((q*x,Y0+y,z)) for x,y,z,r in((42.8,50,4,5),(44.6,36,7,5.4),(43.8,20,9,4.4),(41.6,9,10,2.6))])
    side=[lock(q) for q in(1,-1)]
    p=CUT(OUT(s,boss^h,*[x^bx(-200,200,0,900,-200,200) for x in side]),fr,OUT(*[(skull(.35,.3,.3)^bx(-200,200,0,Y0+48,-5.7,200)).translate((0,0,t)) for t in(0,4,8,12,16,20)]),_low(),rod((0,YW-1,-24),(0,YW+9,-24),1.35),OUT(rod((0,Y0+50,-4),(0,Y0+80,-4),1.35))); return max(p.decompose(),key=lambda m:m.volume())
HP=lambda m:m.rotate((-11,0,0)).translate((0,Y0+61.5,-4))
def hat():
    pr=[(0,40),(3,39.5),(10,33),(26,21.5),(46,10),(63,2.5),(66,0),(65,-1.6),(45,6.5),(25,17.5),(0,30)]; h=Manifold.revolve(CrossSection([np.array(pr[::-1],float)]),72).rotate((-90,0,0))
    ribs=[sweep([(3,40,0),(10,33.6,0),(26,22,0),(46,10.6,0),(64,2.4,0)],[1.1]*5,6).rotate((0,a,0)) for a in range(0,360,20)]; rings=[Manifold.revolve(CrossSection([np.array([(r-1.1,q),(r,q-1),(r+1.1,q),(r,q+1.1)],float)]),72).rotate((-90,0,0)) for r,q in((14,30.6),(24,23),(35,16.4),(46,10.4),(56,5.8))]
    return CUT(HP(CUT(OUT(h,*ribs,*rings,cyl('y',7,12,(0,30,0))),rod((0,10,0),(0,60,0),1.7),rod((0,36,0),(0,60,0),3.1))),grow(skull(2.2,2.6,2.6),.3))
def rim(): c=CrossSection([np.array([(65+1.9*math.cos(a),-.6+1.9*math.sin(a)) for a in np.arange(12)*math.pi/6])]); return CUT(HP(Manifold.revolve(c,72).rotate((-90,0,0))),hat())
def knob(): return CUT(HP(CUT(ball(5,(0,41.5,0)),bx(-20,20,20,39.6,-20,20))),hat())
def scarf():
    """软围巾（TPU），松套在颈部支架外面，搭在胸壳上"""
    ang=np.radians(np.arange(0,360,15)); sec=lambda t:ball(4.2,(33.5*math.sin(t),414.6+1.2*math.sin(3*t),30.5*math.cos(t)-1),12).scale((1,1,1)); L=[sec(t) for t in ang]; ring=OUT(*[Manifold.batch_hull([L[i],L[(i+1)%len(L)],L[i].translate((0,3.2,0)),L[(i+1)%len(L)].translate((0,3.2,0))]) for i in range(len(L))])
    kn=Manifold.batch_hull([ball(5,(20,411,27.5),12),ball(5,(25,409,24),12)]); tail=lambda dx,l:Manifold.batch_hull([bx(18+dx,25+dx,405,409,30,33.2),bx(15+dx*2,27+dx*2,405-l,407-l,33.4,36.4)])
    p=CUT(OUT(ring,kn,tail(-2,30),tail(3,21)),rod((0,400,0),(0,430,0),27),bx(-60,60,400,440,-60,-37.8)^bx(-60,60,400,440,-60,-37.8),torso(-.3),collar().translate((0,0,.3)),collar(),bx(-60,60,380,408.5,-60,24)); return max(p.decompose(),key=lambda m:m.volume())
# 名称：(函数, 连杆, 材质)
LEG=dict(hip_a=(hip_a,'hipA','ink'),hip_b=(hip_b,'hipB','ink'),thigh=(thigh,'thigh','shell'),skirt=(skirt,'thigh','red'),shin=(shin,'shin','shell'),ankle=(ankle,'ankle','ink'),foot=(foot,'foot','ink'),foot_cap=(foot_cap,'foot','ink'),sole=(sole,'foot','rubber'))
MID=dict(pelvis=(pelvis,'pelvis','ink'),belt_cover=(belt_cover,'pelvis','red'),buckle=(buckle,'pelvis','gold'),chest=(chest,'torso','ink'),chest_front=(lambda:shell(1),'torso','shell'),chest_back=(lambda:shell(-1),'torso','shell'),collar=(collar,'torso','ink'),backpack=(backpack,'torso','wood'),pack_lid=(pack_lid,'torso','wood'),emblem=(emblem,'torso','red'),scarf=(scarf,'torso','red'),neck=(neck,'neck','ink'),head_mount=(head_mount,'head','ink'),face=(face,'head','shell'),visor=(visor,'head','visor'),eyes=(eyes,'head','glow'),hair=(hair,'head','ink'),hat=(hat,'head','bamboo'),hat_rim=(rim,'head','wood'),hat_knob=(knob,'head','red'))
if __name__=='__main__':
    import time,sys; from multiprocessing import Pool
    def one(k):
        t=time.time(); f=({**LEG,**MID,'scabbard':(scabbard,)}[k])[0]
        try: m=f()
        except Exception as e: return k,'出错 '+repr(e)[:200]
        b=np.array(m.bounding_box()); d=m.decompose(); return k,'%6.1f cm3 块数%d 尺寸%s 范围%s %.1fs %s'%(m.volume()/1000,len(d),(b[3:]-b[:3]).round(1),b.round(1),time.time()-t,[round(x.volume(),1) for x in d][:6] if len(d)>1 else '')
    import builtins; globals()['one']=one
    from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p:
        for k,s in p.imap(one,(sys.argv[1:] or [*LEG,*MID,"scabbard"])): print('%-12s'%k,s,flush=True)
