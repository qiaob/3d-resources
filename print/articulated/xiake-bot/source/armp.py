"""小侠客右臂 + 灵巧手：可打印零件。单位毫米。
坐标：x 朝身体内侧（掌心方向），y 向上，z 向前；零位 = 手臂自然下垂。原点在肩部横滚轴正下方，高度沿用整机坐标。"""
import numpy as np, functools, math
import shapes as B
from shapes import box,cyl,rbox,disc,loft,ball
from manifold3d import Manifold,Mesh
OUT=lambda *a:functools.reduce(lambda p,q:p+q,a)
CUT=lambda a,*b:functools.reduce(lambda p,q:p-q,b,a)
def bx(x0,x1,y0,y1,z0,z1): return box(x1-x0,y1-y0,z1-z0,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
def rod(a,b,r,r2=None,n=32):
    """从 a 到 b 的圆柱"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross([0,1,0] if abs(z[1])<.9 else [1,0,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); return Manifold.cylinder(L,r,r if r2 is None else r2,n).transform(np.c_[np.stack([x,y,z],1),a])
cap=lambda a,b,r,r2=None,n=20:Manifold.batch_hull([ball(r,a,n),ball(r if r2 is None else r2,b,n)])
def frame(c,front,body):
    """舵机坐标：原点在输出轴，-X 指向机身远端，Y 横向，Z 指向主舵盘"""
    f,b=np.array(front,float),np.array(body,float); return np.c_[np.stack([-b,np.cross(f,-b),f],1),np.array(c,float)]
# ---------- 配合间隙 ----------
FIT=.25   # 舵机和壳之间，单边
SLIDE=.15 # 转动件孔的单边间隙
# ---------- 关节位置 ----------
Y1=378.; Y3=336.; Y4=276.8; Y5=Y4-18; Y6=Y5-33-9.7      # 肩、上臂旋转、肘、转腕舵机底面、摆腕轴
XS=29.8                                                  # 肩舵机主舵盘面
S1=frame((XS+18.7,Y1,0),(-1,0,0),(0,-1,0)); S2=frame((0,Y1,0),(0,0,1),(0,1,0)); S3=frame((0,Y3,0),(0,-1,0),(0,0,-1)); S4=frame((0,Y4,0),(-1,0,0),(0,1,0))
# STS3032 坐标：原点在机壳底面的轴心，Z 指向输出轴，X 指向机身长的一端
def frame3(c,front,body): f,b=np.array(front,float),np.array(body,float); return np.c_[np.stack([b,np.cross(f,b),f],1),np.array(c,float)]
X6=14.; S5=frame3((0,Y5,0),(0,-1,0),(0,0,-1)); S6=frame3((X6,Y6,0),(-1,0,0),(0,0,1))
# ---------- ST3215 ----------
_st=None
def st3215():
    """按公开的实物模型；加上插头和出线占位"""
    global _st
    if _st is None:
        import trimesh; m=trimesh.load('/dl/servo.stl'); m.apply_scale(1000 if m.extents.max()<1 else 1); v=np.array(m.vertices)-[12.5,0,0]; _st=Manifold(Mesh(vert_properties=v.astype(np.float32),tri_verts=np.array(m.faces,np.uint32))); assert not _st.is_empty()
    return _st
PLUG=bx(-17.2,-10.8,-8.8,8.8,-23.5,-15.5)
HR=[(s*4.95,q*4.95) for s in(-1,1) for q in(-1,1)]
HATCH=bx(-35.1,60,-7.3,7.3,0,17.25) # 正面凸起的盖板
def cradle(xo=6.,xi=None,tw=3.,te=3.):
    """五面壳：舵机从轴这一端推入，远端 4 颗 M2 自攻螺丝固定。xo/xi：两侧壁伸到轴的哪里"""
    xi=xo if xi is None else xi; g=FIT; W=12.4+g; o=bx(-35.2-g-te,-11.8,-W-tw,W+tw,-19.15,18.45)+bx(-12,xo,-W-tw,-W,-16.9,18.0)+bx(-12,xi,W,W+tw,-16.9,18.0)
    o=CUT(o,bx(-35.2-g,60,-W,W,-15.9-g,15.9+g),bx(-30.4,-11,-9.9,9.9,-30,0),bx(-30.4,-11,-W,W,-30,-15),HATCH)
    return o
def cradle_holes():
    h=[]
    for q in(-10.25,10.25): h+=[rod((-29,q,14),(-29,q,19.4),1.15),rod((-29,q,17.2),(-29,q,60),2.3),rod((-32.8,q,-14),(-32.8,q,-20),1.15),rod((-32.8,q,-17.9),(-32.8,q,-60),2.3)]
    return OUT(*h)
def horn_holes(z0,z1,head,s=1):
    """M3 过孔 + 螺丝头沉孔。z0→z1 从舵盘面往外；head 处开始是沉孔"""
    return OUT(*[rod((x,y,z0-s),(x,y,z1+s),1.65)+rod((x,y,head),(x,y,z1+s*40),3.1) for x,y in HR])
def yoke(bar,wf=(-11,11),wr=(-11,11),t=3.5):
    """双侧叉臂，从轴一端滑上去；bar：横梁离轴多远（+X）。wf/wr 前后臂的 Y 向范围"""
    f=OUT(cyl('z',11,t,(0,0,18.7+t/2)),bx(0,bar,wf[0],wf[1],18.7,18.7+t)); r=OUT(cyl('z',10,t,(0,0,-17.7-t/2)),bx(0,bar,wr[0],wr[1],-17.7-t,-17.7))
    f=CUT(f,horn_holes(18.7,18.7+t,18.7+t-1.0),rod((0,0,18),(0,0,30),3.1),bx(-20,0,-3,3,18,20.5)); r=CUT(r,horn_holes(-17.7,-17.7-t,-17.7-t+1.0,-1),bx(-20,0,-3.2,3.2,-18.6,-17),rod((0,0,-17),(0,0,-18.6),3.2))
    return f+r
# ---------- STS3032（官方图纸） ----------
def sts(plug=True):
    m=OUT(bx(-5.71,17.29,-6,6,0,27.5),CUT(bx(-10.21,21.79,-6,6,20.5,22),*[rod((x,y,20),(x,y,23),1.25) for x in(-8.21,19.79) for y in(-3.57,3.57)]),rod((0,0,27.5),(0,0,28.5),4.4),rod((0,0,28.5),(0,0,31),3.5),CUT(rod((0,0,31),(0,0,33),9),*[rod((6*math.cos(a),6*math.sin(a),30),(6*math.cos(a),6*math.sin(a),34),.8) for a in np.arange(8)*math.pi/4]),rod((0,0,33),(0,0,34.5),2.2))
    return m
STS_EAR=[(x,y) for x in(-8.21,19.79) for y in(-3.57,3.57)]
STS_HORN=[(6*math.cos(a),6*math.sin(a)) for a in(np.arange(4)*math.pi/2+math.pi/4)]
sts_pocket=lambda g=.2:bx(-5.71-g,17.29+g,-6-g,6+g,-g,20.6)
sts_wire=lambda q:bx(8.2,14.2,min(0,q*40),max(0,q*40),2,17)
# ---------- FS0307（官方尺寸 20×8.3×17.3；轴心、舵臂按图量） ----------
def fs(arm=0.,ears=False):
    """原点在底面轴心，Z 是输出轴，X 指向机身长端；舵臂已剪成单臂，arm 是舵臂角度"""
    m=OUT(bx(-4.9,15.1,-4.15,4.15,0,17.3),rod((0,0,17.3),(0,0,18.3),3),rod((0,0,18.3),(0,0,22.9),2.2)); a=Manifold.batch_hull([rod((0,0,21.6),(0,0,22.8),2.9),rod((6.7,0,21.6),(6.7,0,22.8),1.1)]).rotate((0,0,arm or 0)); return m if arm is None else a if ears else m+a
# ---------- 手 ----------
MX,MY=3.7,-46.; HXY=(12.8,-37.); L1=17.; FZ=dict(index=11.4,middle=3.8,ring=-3.8,little=-11.4); L2=dict(index=12.6,middle=14.,ring=12.6,little=11.)
FA=frame3((-15.8,-35.8,-11.3),(1,0,0),(0,0,1)); FB=frame3((-15.8,-27.2,-1.1),(1,0,0),(0,0,-1)); FT=frame3((-.2,-40.1,11.8),(0,1,0),(-1,0,0))
def tf(m,F): return m.transform(F)
def at(m,y): return m.translate((0,y,0))
def link_a():
    """肩座：接肩舵机，里面装横滚舵机，外形带护肩"""
    c=tf(cradle(6,6),S2); col=OUT(cyl('x',14,XS-2-12.65,((XS-2+12.65)/2,Y1,0)),cyl('x',11,2.1,(XS-1.05,Y1,0)),bx(12.65,15.65,Y1-14,Y1,-14,14))
    pad=loft([(391.5,-1,0,18.5,21.5,4),(394,-1,0,21.2,24.6,4),(409,-1,0,21.2,24.6,4),(414,-.6,0,20.2,23.6,4),(417.5,-.3,0,18.4,21.8,4),(420.5,0,0,14,17,3.5)]); band=loft([(396,-1,0,21.4,24.8,4),(396.6,-1,0,22,25.4,4),(399.4,-1,0,22,25.4,4),(400,-1,0,21.4,24.8,4)])
    p=OUT(c,col,pad,band); g=FIT
    p=CUT(p,tf(bx(-35.2-g,60,-12.4-g,12.4+g,-15.9-g,15.9+g)+HATCH,S2),tf(bx(-30.4,-11,-9.9,9.9,-24.0,0),S2),tf(bx(-19,-11,-9.9,9.9,-40,0),S2),tf(cradle_holes(),S2))
    # 到肩舵盘的螺丝：从壳里面拧，刀从开口外侧伸进来
    h=OUT(*[rod((XS+1,Y1+a,b),(12,Y1+a,b),1.65)+rod((XS-3.5,Y1+a,b),(0,Y1+a,b),3.1) for a,b in HR])+rod((XS+1,Y1,0),(XS-2.2,Y1,0),3.2)+rod((XS+1,Y1,0),(0,Y1,0),2.0)
    dr=OUT(*[rod((-10,Y1+a,b),(-40,Y1+a,b),2.4) for a,b in HR]); return CUT(p,h,dr)
def link_b():
    """上臂上段：夹住横滚舵机，里面装上臂旋转舵机"""
    y=tf(yoke(Y1-354.9,wf=(-11,11),wr=(-11,6)),S2); c=tf(cradle(11,11),S3)
    roof=bx(-15.65,15.65,354.9,358.4,-21.2,22.2); fr=[Manifold.batch_hull([bx(-15.65,15.65,354.9,358.4,z0,z1),bx(-11,11,358,364,z0,z1)]) for z0,z1 in((18.7,22.2),)]
    p=OUT(y,c,roof,*fr); g=FIT
    lo=tf(bx(-35.2-g,60,-12.4-g,12.4+g,-15.9-g,18.6),S3) # 让舵机和背面副舵盘能从前面推进来
    p=CUT(p,tf(bx(-35.2-g,60,-12.4-g,12.4+g,-15.9-g,15.9+g)+HATCH,S3),tf(bx(-13,60,-10.6,10.6,-18.7,0),S3),bx(-9.6,9.6,350,370,-17.5,-10.3),bx(-9.2,9.2,350,355.7,-11,40),tf(cradle_holes(),S3),tf(horn_clear(),S2)); return p
def horn_clear(): return OUT(*[rod((x,y,21.2),(x,y,60),3.1) for x,y in HR])
def link_c():
    """上臂下段：顶面接旋转舵盘，里面装肘舵机"""
    top=316.3; c=tf(cradle(3,3,te=4.),S4); sh=loft([(290,0,0,19.2,16,3.4),(293,0,0,21,17.6,3.2),(305,0,0,21,18,3.2),(313,0,0,20,17,3.2),(top,0,0,18,15.2,3)]); p=OUT(c,sh,cyl('y',11,top+1-312,(0,(top+1+312)/2,0))); g=FIT
    hs=OUT(*[rod((a,310,b),(a,320,b),1.65)+rod((a,314.0,b),(a,300,b),3.1) for a,b in HR])+rod((0,319,0),(0,315,0),3.2)+rod((0,319,0),(0,300,0),2.)
    p=CUT(p,tf(bx(-35.2-g,60,-12.4-g,12.4+g,-15.9-g,15.9+g)+HATCH,S4),tf(bx(-30.4,-11,-9.9,9.9,-40,0),S4),tf(cradle_holes(),S4),hs)
    # 前侧下沿切掉，给弯肘让位
    p=CUT(p,bx(-40,40,200,Y4+13,12.6,40),*[Manifold.batch_hull([rod((s*18.2,Y4,0),(s*40,Y4,0),11.9),rod((s*18.2,Y4,0),(s*40,Y4,0),11.9).translate((0,-20,0))]) for s in(1,-1)],bx(-40,-15.9,200,Y4+11.9,-40,40)); return p
def link_d():
    """前臂护腕：夹住肘舵机，里面装转腕舵机"""
    y=tf(yoke(18,wf=(-11,8.5),wr=(-11,5.5)),S4) # S4 坐标里 +Y 是弯肘的方向
    sh=loft([(226.6,0,-5.5,16.5,15.5,3),(229,0,-5.5,18.5,17.8,3),(240,0,-5.5,20,18.6,3),(250,0,-6,21.6,17.5,3.2),(258,0,-7,22,15.5,3.4),(261.8,0,-7,21.6,14.5,3.4)]); rg=[loft([(h-1.5,0,-5.5,w,d,3),(h-1,0,-5.5,w+.8,d+.8,3),(h+1,0,-5.5,w+.8,d+.8,3),(h+1.5,0,-5.5,w,d,3)]) for h,w,d in((231.5,18.7,17.9),(236.5,19.6,18.4),(241.5,20.1,18.6))]
    y=y^bx(-60,60,Y4-18,400,-60,60); arms=[bx(-22.2,-18.7,250,Y4,-11,8.5),bx(17.7,21.2,250,Y4,-11,5.5)]
    p=OUT(sh,*rg,*[Manifold.batch_hull([a^bx(-60,60,255,266,-60,60)]) for a in arms],y)
    p=CUT(p,tf(sts_pocket(),S5),tf(bx(-10.7,22.3,-6.4,6.4,20.5,60),S5),cyl('y',10.2,12,(0,Y5-31,0)),tf(sts_wire(1),S5),tf(sts_wire(-1),S5),tf(OUT(*[rod((a,b,21),(a,b,9),.85) for a,b in STS_EAR]),S5),tf(OUT(*[rod((x,yy,18),(x,yy,60),1.65)+rod((x,yy,21.2),(x,yy,60),3.1)+rod((x,yy,-17),(x,yy,-60),1.65)+rod((x,yy,-20.2),(x,yy,-60),3.1) for x,yy in HR]),S4))
    return p
def link_e():
    """腕座：顶面接转腕舵盘，里面装摆腕舵机"""
    y=Y6; p=OUT(rbox(17.3+6.5,16.2+1.9,33.3,2,((17.3-6.5)/2,y+.65-.0,5.75),12),Manifold.batch_hull([cyl('y',10.5,3.5,(0,y+7.95,0)),bx(-6.5,6,y+6.2,y+9.7,-9,9)])); p=p^bx(-20,17.3,y-8.4,y+9.7,-30,30); p=p^OUT(bx(-6.5,60,y-20,y+20,-60,60),bx(-20,60,y+6.3,y+20,-60,60))
    return CUT(p,tf(sts_pocket(),S6),tf(OUT(*[rod((a,b,21),(a,b,9),.85) for a,b in STS_EAR]),S6),OUT(*[rod((a,y+5,b),(a,y+12,b),1.15)+rod((a,y+6,b),(a,y+7.6,b),2.2,1.15)+rod((a,y+6.05,b),(a,y-20,b),2.35) for a,b in STS_HORN]),cyl('y',2.6,20,(0,y+8,0)),rod((10,y,0),(20,y,0),1.35),tf(sts_wire(1),S6)^bx(-60,60,y-30,y,-60,60),bx(-2.5,12,y+5,y+12,10.8,15.5))
def hand_yoke():
    """手的叉架：一侧接摆腕舵盘，另一侧用 M3 螺丝当轴"""
    y=Y6; z0,z1=-13.5,4.5
    o=Manifold.batch_hull([cyl('x',10.5,3.5,(-20.75,y,0)),bx(-22.5,-19,y-19,y-15.5,z0,z1)]); i=Manifold.batch_hull([cyl('x',7,3,(19.1,y,0)),bx(17.6,20.6,y-19,y-15.5,z0+3,z1)]); b=bx(-22.5,20.6,y-19,y-15.5,z0,z1)
    s=OUT(*[rod((-18,y+a,b_),(-24,y+a,b_),1.15)+rod((-21.3,y+a,b_),(-30,y+a,b_),2.1) for a,b_ in STS_HORN])
    return CUT(OUT(o,i,b),s,bx(-21.0,-18,y,y+20,-2.7,2.7),rod((-18,y,0),(-21,y,0),2.7),rod((-18,y,0),(-30,y,0),2.2),rod((16,y,0),(30,y,0),1.7),OUT(*[rod((a,y-20,b_),(a,y-10,b_),1.65)+rod((a,y-17.3,b_),(a,y-15.4,b_),1.65,3.2)+rod((a,y-15.45,b_),(a,y-14,b_),3.2) for a,b_ in PM]))
PM=[(-11,-10),(3,-10),(-11,1),(3,1)]
FHOLE=6.4
def palm():
    y=Y6; W=17.7; p=rbox(26.3+8,22.5,2*W,3.5,((-17.3+9+8)/2,y-30.25,0),14)^bx(-30,7.5,y-60,y,-60,60)
    lug=[Manifold.batch_hull([rod((MX,y+MY,s*15.25),(MX,y+MY,s*W),3.3),bx(MX-5,MX+3.8,y-42,y-40,min(s*15.25,s*W),max(s*15.25,s*W))]) for s in(-1,1)]
    c=[at(tf(bx(-5.1,15.3,-4.3,4.3,-.2,60),FA),y),at(tf(bx(-5.1,15.3,-4.3,4.3,-.2,60),FB),y),bx(1.7,60,y-40.05,y-22.9,-16.4,4.1)] # 两只手指舵机 + 舵臂活动空间
    c+=[at(tf(bx(-5.1,15.3,-4.3,4.3,-.2,17.6),FT),y),bx(-15.5,60,y-40.2,y-22.6,7.5,16.1),bx(-3.6,60,y-30,y,8.3,15.3),bx(4.9,60,y-40.05,y-22.9,3,8)] # 拇指舵机从掌心侧放入
    c+=[rod((FHOLE,y-38,z),(FHOLE,y-45,z),.9) for z in FZ.values()]
    c+=[rod((MX,y+MY,-30),(MX,y+MY,30),1.0),bx(-30,-10,y-30,y-24,-13,-8),bx(-30,-10,y-38,y-30,-6,1),bx(-30,-8,y-36,y-28,9,14)]
    c+=[rod((a,y-24,b),(a,y-15,b),1.35) for a,b in PM]+[rod((0,y-20.95,z),(20,y-20.95,z),.85) for z in(-15.9,5.8)]
    c+=[bx(4.6,8,y-60,y-40.9,-15,15).translate((3.0,0,0))]
    c+=[bx(5.3,8,y-21.7,y-15,15.1,20)] # 给拇指根让位
    return CUT(OUT(p,*lug),*c)
def palm_cover():
    y=Y6; W=17.7; p=(rbox(26.3+8,22.5,2*W,3.5,((-17.3+9)/2-4,y-30.25,0),14)^bx(7.5,9.2,y-60,y,-60,60))
    post=[bx(1.65,7.6,y-39.9,y-31.8,a,b) for a,b in((.6,3.9),)]+[bx(1.65,7.6,y-31.3,y-23.1,-15.9,-13.5) if False else bx(1.65,7.6,y-31.3,y-23.1,5.9-2.0,3.95)][:0]+[bx(4.95,7.6,y-39.5,y-36.5,12.9,15.9),bx(4.95,7.6,y-27,y-23,8.3-.6,9.2)]
    post+=[bx(1.65,7.6,y-31.2,y-23.2,-16.2,-7.2+0)] if False else [bx(1.65,7.6,y-27.5,y-23.1,-16.2,-9.5)]
    g=rod((HXY[0],y+HXY[1],-30),(HXY[0],y+HXY[1],30),4.4); return CUT(OUT(p,*post),g,*[rod((6,y-20.95,z),(12,y-20.95,z),1.15)+rod((8.2,y-20.95,z),(12,y-20.95,z),1.15,2.6) for z in(-15.9,5.8)],bx(8,30,y-20,y-10,8.3,15.3),bx(5,30,y-22.7,y-10,9.4,14.2))
def finger(n):
    """返回（近节，远节）；x 正方向是掌心侧。绳孔贯穿，背面走弹力绳"""
    y=Y6+MY; z=FZ[n]; w=7.1; lg=L2[n]; y2=y-L1; X=MX
    body=lambda a,b,r0,r1:Manifold.batch_hull([rod((X,a,z-w/2),(X,a,z+w/2),r0),rod((X,b,z-w/2),(X,b,z+w/2),r1)])
    p=body(y,y2+5.6,3.9,3.9)+Manifold.batch_hull([bx(X-3.9,X+3.9,y2+4,y2+8,z-w/2,z+w/2)])+OUT(*[Manifold.batch_hull([rod((X,y2,z+s*1.75),(X,y2,z+s*w/2),3.4),bx(X-3.4,X+3.4,y2+4,y2+7,min(z+s*1.75,z+s*w/2),max(z+s*1.75,z+s*w/2))]) for s in(-1,1)])
    p=p+bx(X-3.9,X-.5,y,y+4.2,z-w/2,z+w/2) # 背侧挡块：伸直时顶住手掌
    p=CUT(p,rod((X,y,z-9),(X,y,z+9),1.0+SLIDE),rod((X,y2,z-9),(X,y2,z+9),.98),rod((X+2.4,y+9,z),(X+2.4,y2-9,z),.7),rod((X-2.5,y+9,z),(X-2.5,y2-9,z),.6),rod((X,y2,z-1.75),(X,y2,z+1.75),3.9),bx(X+.6,X+9,y+1.2,y+9,z-9,z+9),bx(X+1.7,X+9,y-3,y+9,z-1.1,z+1.1)) # 绳槽：弯曲时绳子始终在轴的掌心侧
    tg=1.6; e=y2-lg; q=OUT(rod((X,y2,z-tg),(X,y2,z+tg),3.3),Manifold.batch_hull([bx(X-3,X+3,y2-6,y2-4.4,z-tg,z+tg),rod((X,y2,z-tg),(X,y2,z+tg),3.0)]),Manifold.batch_hull([bx(X-3.6,X+3.6,y2-6.5,y2-4.2,z-w/2,z+w/2),rod((X+.4,e,z-w/2),(X+.4,e,z+w/2),2.3),rod((X+.4,e,z-2.5),(X+.4,e,z+2.5),3.1)]))
    q=q+bx(X-3.4,X-1.2,y2,y2+3.5,z-tg,z+tg)
    q=CUT(q,rod((X,y2,z-9),(X,y2,z+9),1.0+SLIDE),rod((X+2.2,y2+9,z),(X+2.2,e+1.5,z),.7),rod((X+2.2,e+1.5,z),(X+9,e+1.5,z),.7),rod((X-2.4,y2+9,z),(X-2.4,e+3,z),.6),rod((X-2.4,e+3,z),(X-9,e+3,z),.6),bx(X-9,X-1.8,y2-4.3,y2+9,z-.8,z+.8),rod((X+3.2,e+1.5,z),(X+6,e+1.5,z),1.5),bx(X+1.6,X+9,y2-4.3,y2+9,z-.9,z+.9))
    return p,q
def thumb():
    """整体式拇指：直接装在舵臂上；零位指向前方"""
    y=Y6; c=(-.2,0,11.8); P=lambda a,b,d:(c[0]+a,y+b,c[2]+d)
    m=OUT(Manifold.batch_hull([rod(P(0,-18.8,0),P(0,-15.4,0),5.2),rod(P(0,-18.8,11),P(0,-15.6,11),3.3)]),cap(P(0,-17.6,10),P(0,-20.5,17),3.6),cap(P(0,-20.5,17),P(0,-29.5,20.2),3.6,3.2))
    m=m^bx(-60,60,y-60,y-15.4,-60,60)
    return CUT(m,Manifold.batch_hull([rod(P(0,-22,0),P(0,-17.2,0),3.1),rod(P(0,-22,6.7),P(0,-17.2,6.7),1.45)]),rod(P(0,-22,0),P(0,-10,0),1.3),rod(P(0,-16.2,0),P(0,-10,0),2.2),rod(P(0,-22,5.4),P(0,-10,5.4),.6))
def stand_head():
    p=OUT(tf(cradle(8,8,te=8.),S1)); X=XS+18.7; yb=Y1-35.2-FIT-8; fl=bx(X-24,X+24,yb,yb+5,-26,26); web=[Manifold.batch_hull([bx(X-19,X+18.4,yb,yb+1,s*15.7-(1.5 if s>0 else 1.5),s*15.7+1.5),bx(X-19,X+18.4,yb+4,yb+5,s*24-1,s*24+1)]) for s in(-1,1)]
    rib=[Manifold.batch_hull([bx(X-15,X+15,yb+4,yb+5,min(s*15,s*25),max(s*15,s*25)),bx(X-15,X+15,yb+5,yb+20,min(s*14.5,s*15.6),max(s*14.5,s*15.6))]) for s in(-1,1)]
    p=OUT(p,fl,*rib); g=FIT; return CUT(p,tf(bx(-35.2-g,60,-12.4-g,12.4+g,-15.9-g,15.9+g)+HATCH,S1),tf(bx(-30.4,-11,-9.9,9.9,-40,0),S1),tf(cradle_holes(),S1),*[rod((X+a*19.5,yb-1,b*21),(X+a*19.5,yb+9,b*21),2.2)+rod((X+a*19.5,yb+5,b*21),(X+a*19.5,yb+30,b*21),4.2) for a in(-1,1) for b in(-1,1)])
POST=225.
def stand_post():
    X=XS+18.7; yt=Y1-35.2-FIT-8; y0=yt-POST; o=bx(X-24,X+24,y0,yt,-26,26); inn=Manifold.batch_hull([bx(X-19.5,X+60,y0+8,yt-31.5,-21.5,21.5),bx(X-19.5,X+60,yt-31.5,yt-10,-.5,.5)]) # 顶部做成 45° 尖拱，不用支撑
    foot=Manifold.batch_hull([bx(X-60,X+75,y0,y0+5,-70,70),bx(X-57,X+72,y0+5,y0+7,-67,67)]); rib=[Manifold.batch_hull([bx(X-55,X-23,y0+6,y0+7,z-2,z+2),bx(X-25,X-23,y0+6,y0+50,z-2,z+2)]) for z in(-23,23)]+[Manifold.batch_hull([bx(a-2,a+2,y0+6,y0+7,s*24 if s>0 else -66,66 if s>0 else -24),bx(a-2,a+2,y0+6,y0+50,s*24 if s>0 else -26,26 if s>0 else -24)]) for a in(X-21,X+20) for s in(-1,1)]
    h=[rod((X+a*19.5,yt-12,b*21),(X+a*19.5,yt+1,b*21),2.2) for a in(-1,1) for b in(-1,1)]+[rod((X+a,y0-1,b*58),(X+a,y0+9,b*58),2.6)+rod((X+a,y0+5,b*58),(X+a,y0+9,b*58),5) for a in(-48,63) for b in(-1,1)]
    nut=[bx(X+a*19.5-(3.7 if a>0 else 30),X+a*19.5+(30 if a>0 else 3.7),yt-7.2,yt-3.7,b*21-3.65,b*21+3.65)^bx(X-60,X+60,y0,yt,-60,60) for a in(-1,1) for b in(-1,1)]
    return CUT(OUT(o,foot,*rib),inn,*h,*nut,bx(X-30,X-10,y0+60,y0+72,-8,8))
def gauge():
    """试配规：三个舵机口和常用孔，先打它"""
    p=rbox(92,8,42,2,(0,4,0),10); c=[bx(-42,-42+24.8+2*FIT,-1,9,-15.9-FIT,15.9+FIT),bx(-9,-9+12.4,-1,9,-11.7,11.7),bx(10,18.6,-1,9,-10.2,10.2)]
    for i,d in enumerate((3.3,2.7,2.3,1.96)): c.append(rod((29,-1,-13.5+9*i),(29,9,-13.5+9*i),d/2)); c.append(rod((38,-1,-13.5+9*i),(38,9,-13.5+9*i),d/2))
    return CUT(p,*c)
def sword():
    """试刀用的软头短剑：平放打印，底面削平"""
    W=B.weapons()['sword']; u=OUT(*W['steel'],*W['gold'],*W['wood']); return u
PARTS=dict(stand_post=stand_post,stand_head=stand_head,link_a=link_a,link_b=link_b,link_c=link_c,link_d=link_d,link_e=link_e,hand_yoke=hand_yoke,palm=palm,palm_cover=palm_cover,thumb=thumb)
def build():
    P={k:f() for k,f in PARTS.items()}
    for n in FZ: P[n+'_1'],P[n+'_2']=finger(n)
    P['sword']=sword(); return P
def sword_half(s):
    m=sword()^(bx(0,20,-60,60,-300,300) if s>0 else bx(-20,0,-60,60,-300,300)); return CUT(m,*[rod((-2.2,0,z),(2.2,0,z),.95) for z in(-14,14)]) # 1.75 mm 耗材当定位销
# 每个零件跟哪个关节走；关节：父关节、轴心、轴、范围
J=dict(base=(None,(0,0,0),None,0,0),shoulder=('base',(XS,Y1,0),'x',-190,70),armA=('shoulder',(0,Y1,0),'z',-85,-4),armB=('armA',(0,Y3,0),'y',-110,110),forearm=('armB',(0,Y4,0),'x',-105,0),wrist=('forearm',(0,Y5,0),'y',-150,150),hand=('wrist',(0,Y6,0),'x',-18,65),th=('hand',(-.2,Y6,11.8),'y',-10,85))
for n in FZ: J[n+'_1']=('hand',(MX,Y6+MY,FZ[n]),'z',0,95); J[n+'_2']=(n+'_1',(MX,Y6+MY-L1,FZ[n]),'z',0,98)
ON=dict(stand_post='base',stand_head='base',link_a='shoulder',link_b='armA',link_c='armB',link_d='forearm',link_e='wrist',hand_yoke='hand',palm='hand',palm_cover='hand',thumb='th',**{n+k:n+k for n in FZ for k in('_1','_2')})
def servos():
    """舵机实体（含插头）：名字 → (所在关节, 实体)。舵盘跟着下一节转，但它是圆的，位置不变"""
    s=st3215(); return dict(S1=('base',tf(s,S1)),S2=('shoulder',tf(s,S2)),S3=('armA',tf(s,S3)),S4=('armB',tf(s,S4)),S5=('forearm',tf(sts(),S5)),S6=('wrist',tf(sts(),S6)),FA=('hand',tf(fs(),FA).translate((0,Y6,0))),FB=('hand',tf(fs(180),FB).translate((0,Y6,0))),FT=('hand',tf(fs(None),FT).translate((0,Y6,0))),FTa=('th',tf(fs(90,True),FT).translate((0,Y6,0))))
def plugs(): return dict(P1=('base',tf(PLUG,S1)),P2=('shoulder',tf(PLUG,S2)),P3=('armA',tf(PLUG,S3)),P4=('armB',tf(PLUG,S4)))
def fk(q):
    """关节角（度）→ 每个关节的 4×4"""
    G={}
    for n,(p,o,a,lo,hi) in J.items():
        M=np.eye(4); 
        if a: t=np.radians(q.get(n,0)); c,s=np.cos(t),np.sin(t); i='xyz'.index(a); j,k=(i+1)%3,(i+2)%3; R=np.eye(3); R[j,j]=R[k,k]=c; R[j,k]=-s; R[k,j]=s; o=np.array(o,float); M[:3,:3]=R; M[:3,3]=o-R@o
        G[n]=G[p]@M if p else M
    return G
