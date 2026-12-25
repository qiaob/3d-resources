"""整机新零件的装配检查：舵机按装配顺序滑入、连杆套上舵盘、直径 4 mm 的螺丝刀能不能够到每颗螺丝。手臂见 assemble.py"""
import body as H,armp as A,bot as B,parts as Q,numpy as np,sys
from body import rod,OUT,HR
P,_=Q.load(); R={n:B.real(n) for n in B.ST if n[0]!='R'}
def slide(name,m,d,parts,L=60,ok=1.5):
    d=np.array(d,float); bad=[]
    for t in np.arange(0,L+.1,3.):
        x=m.translate(tuple(d*t)); v=sum((x^p).volume() for p in parts)
        if v>ok: bad.append((round(float(t)),round(v,1)))
    print('滑入 %-22s'%name,'顺畅' if not bad else '卡住 %s'%bad[:8],flush=True)
p=lambda *k:[P[x] for x in k]; r=lambda *k:[R[x] for x in k]
def drv(name,F,pts,z,s,parts,L=70,rad=2.0):
    bad=[]
    for x,y in pts:
        t=rod((x,y,z),(x,y,z+s*L),rad,n=16); t=t.transform(F) if F is not None else t; v=sum((t^q).volume() for q in parts)
        if v>2: bad.append(((round(x,1),round(y,1)),round(v)))
    print('螺丝刀 %-22s'%name,'%d/%d 颗够得着'%(len(pts)-len(bad),len(pts)),bad or '',flush=True)
F1=[(-29,q) for q in(-10.25,10.25)]; F2=[(-32.8,q) for q in(-10.25,10.25)]; L=H.SV_L
def fix(n,F,parts,Lr=70): drv(n+' 机身螺丝 前',F,F1,19,1,parts,Lr); drv(n+' 机身螺丝 后',F,F2,-18.5,-1,parts,Lr)
def yk(n,F,parts,Lr=70): drv(n+' 舵盘 前',F,HR,22.5,1,parts,Lr); drv(n+' 舵盘 后',F,HR,-21.5,-1,parts,Lr)
if sys.argv[1]=='legs':
    slide('踝横滚舵机→脚',R['L_ankle_roll'],(-1,0,0),p('L_foot')); slide('脚侧盖',P['L_foot_cap'],(-1,0,0),p('L_foot')+r('L_ankle_roll')); fix('踝横滚',L['foot'],p('L_foot'))
    slide('踝架→脚（从上落下）',P['L_ankle'],(0,1,0),p('L_foot')+r('L_ankle_roll')); yk('踝横滚',L['foot'],p('L_foot','L_ankle')); slide('踝俯仰舵机→小腿',R['L_ankle_pitch'],(0,-1,0),p('L_shin')); fix('踝俯仰',L['ankle'],p('L_shin')); slide('小腿→踝架',P['L_shin'],(0,1,0),p('L_ankle')); yk('踝俯仰',L['ankle'],p('L_ankle','L_shin'))
    slide('膝舵机→大腿',R['L_knee'],(0,-1,0),p('L_thigh')); slide('胯俯仰舵机→大腿',R['L_hip_pitch'],(0,1,0),p('L_thigh')); fix('膝',L['shin'],p('L_thigh')); fix('胯俯仰',L['thigh'],p('L_thigh')); slide('大腿→小腿叉臂',P['L_thigh'],(0,1,0),p('L_shin')); yk('膝',L['shin'],p('L_thigh','L_shin'))
    slide('胯叉→大腿',P['L_hip_b'],(0,1,0),p('L_thigh')+r('L_hip_pitch')); yk('胯俯仰',L['thigh'],p('L_thigh','L_hip_b')); slide('胯横滚舵机→胯壳',R['L_hip_roll'],(0,-1,0),p('L_hip_a')); fix('胯横滚',L['hipB'],p('L_hip_a')); drv('胯偏航舵盘（从壳内）',L['hipA'],HR,21.5,1,p('L_hip_a'),60); slide('胯壳→胯叉',P['L_hip_a'],(0,1,0),p('L_hip_b')); yk('胯横滚',L['hipB'],p('L_hip_a','L_hip_b')); drv('裙甲',None,[(0,0)],500,1,[]); drv('裙甲螺丝',np.array([[0,0,1,H.X+30],[0,1,0,173],[1,0,0,0]],float),[(-9,0),(9,0)],0,1,p('L_skirt'),60)
else:
    slide('胯偏航舵机→骨盆',R['L_hip_yaw'],(0,0,1),p('pelvis')); slide('腰舵机→骨盆',R['waist'],(0,0,1),p('pelvis')+r('L_hip_yaw')); fix('胯偏航',L['hipA'],p('pelvis')); fix('腰',H.WAIST,p('pelvis')); slide('腰封',P['belt_cover'],(0,0,1),p('pelvis')+r('L_hip_yaw','waist')); drv('腰封',None,[(s*20,y) for s in(-1,1) for y in(H.YV-10,H.YV+10)],11.2,1,p('belt_cover','pelvis'))
    drv('腰舵盘（从胸腔内）',H.WAIST,HR,22.5,1,p('chest'),80); slide('肩舵机→胸架（后接线）',H.tf(A.st3215(),H.SHL),(0,1,0),p('chest')); fix('肩',H.SHL,p('chest')); slide('颈舵机→胸架',R['neck_yaw'],(0,1,0),p('chest')+r('L_shoulder_pitch')); drv('颈舵机耳',H.NECK,A.STS_EAR,22.5,1,p('chest')); drv('颈舵盘',H.NECK,A.STS_HORN,37.2,1,p('neck')); drv('点头舵盘',H.HEAD,A.STS_HORN,37,1,p('neck')); slide('点头舵机→头架',R['neck_pitch'],(-1,0,0),p('head_mount')); drv('点头舵机耳',H.HEAD,A.STS_EAR,22.5,1,p('head_mount'))
    I=r('L_shoulder_pitch','neck_yaw')+p('chest'); slide('前胸壳',P['chest_front'],(0,0,1),I); slide('后胸壳',P['chest_back'],(0,0,-1),I); slide('剑匣',P['backpack'],(0,0,-1),p('chest_back')); slide('剑匣盖',P['pack_lid'],(0,0,-1),p('backpack')); drv('前胸壳',None,H.PF,26,1,p('chest_front','collar')); drv('剑匣（盒内）',None,H.PF,-52,-1,p('backpack'),30); drv('剑匣盖',None,H.POSTS,-87,-1,p('pack_lid'))
    slide('脸壳从前',P['face'],(0,0,1),p('head_mount')); drv('脸壳（从下）',np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0]],float),H.WG[:2],H.YW-6,-1,p('head_mount','face')); drv('头发（从下）',np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0]],float),H.WG[2:],H.YW-6,-1,p('head_mount','hair','face')); slide('头发',P['hair'],(0,0,-1),p('face','head_mount')); slide('斗笠',P['hat'],(0,1,0),p('hair')); slide('剑鞘',P['L_scabbard'],(1,0,0),p('backpack'))
