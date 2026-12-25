"""装配检查：舵机沿插入方向滑进去会不会卡；螺丝刀（直径 4 mm）够不够得着；拉绳行程够不够"""
import armp as A,numpy as np
P=A.build(); S=A.servos(); Y=A.Y6
def slide(name,m,d,parts,L=60,ok=1.5):
    d=np.array(d,float); bad=[]
    for t in np.arange(0,L+.1,2.):
        x=m.translate(tuple(d*t)); v=sum((x^P[p]).volume() for p in parts)
        if v>ok: bad.append((round(float(t)),round(v,1)))
    print('插入 %-10s'%name,'顺畅' if not bad else '卡住 %s'%bad[:8])
slide('肩舵机',S['S1'][1],(0,1,0),['stand_head']); slide('横滚舵机',S['S2'][1],(0,-1,0),['link_a']); slide('旋转舵机',S['S3'][1],(0,0,1),['link_b']); slide('肘舵机',S['S4'][1],(0,-1,0),['link_c'])
slide('转腕舵机',S['S5'][1],(0,-1,0),['link_d']); slide('摆腕舵机',S['S6'][1],(-1,0,0),['link_e'])
for n in('FA','FB','FT'): slide('手指'+n,S[n][1],(1,0,0),['palm'])
slide('掌心盖',P['palm_cover'],(1,0,0),['palm'])
v=(P['palm_cover']^A.OUT(*[S[n][1] for n in('FA','FB','FT')])).volume(); print('掌心盖和手指舵机重叠',round(v,1))
slide('叉臂B→横滚',P['link_b'],(0,-1,0),['link_a']); 
for a,b,d in(('link_b','S2',(0,-1,0)),('link_d','S4',(0,-1,0)),('hand_yoke','S6',(0,-1,0))):
    bad=[(int(t),round((P[a].translate(tuple(np.array(d)*t))^S[b][1]).volume(),1)) for t in np.arange(0,40,2.)]; bad=[x for x in bad if x[1]>1]; print('叉臂 %s 套上 %s'%(a,b),'顺畅' if not bad else '卡住 %s'%bad[:6])
def drv(name,F,pts,z,s,parts,L=70,sh=()):
    n=0
    for x,y in pts:
        t=A.rod((x,y,z),(x,y,z+s*L),2.0,n=16).transform(F) if F is not None else None; v=sum((t^P[p]).volume() for p in parts)+sum((t^S[q][1]).volume() for q in sh); n+=v>2
    print('螺丝刀 %-16s'%name,'%d/%d 颗够得着'%(len(pts)-n,len(pts)))
drv('横滚叉臂 前',A.S2,A.HR,22.5,1,['link_a','link_b']); drv('横滚叉臂 后',A.S2,A.HR,-21.5,-1,['link_a','link_b']); drv('肘叉臂 前',A.S4,A.HR,22.5,1,['link_c','link_d']); drv('肘叉臂 后',A.S4,A.HR,-21.5,-1,['link_c','link_d'])
drv('肩舵盘（从壳内）',A.S1,A.HR,22.5,1,['link_a'],60); drv('旋转舵盘（从壳内）',A.S3,A.HR,24,1,['link_c'],60)
F1=[(-29,q) for q in(-10.25,10.25)]; F2=[(-32.8,q) for q in(-10.25,10.25)]
for n,F,p in(('S1',A.S1,['stand_head','link_a']),('S2',A.S2,['link_a','link_b']),('S3',A.S3,['link_b']),('S4',A.S4,['link_c'])): drv(n+' 固定 前',F,F1,19,1,p); drv(n+' 固定 后',F,F2,-18.5,-1,p)
drv('转腕耳',A.S5,A.STS_EAR,22.5,1,['link_d']); drv('摆腕耳',A.S6,A.STS_EAR,22.5,1,['link_e']); drv('摆腕舵盘',A.S6,A.STS_HORN,37,1,['hand_yoke'])
drv('转腕舵盘',A.S5,A.STS_HORN,37.2,1,['link_e'])
# 拉绳
rt=lambda p,a:np.array([p[0]*np.cos(a)-p[1]*np.sin(a),p[0]*np.sin(a)+p[1]*np.cos(a)])
def L(P1,P2,a): return np.linalg.norm(np.array(P1)-rt(P2,np.radians(a)))
m=[L((2.7,4.5),(2.4,-3),0)-L((2.7,4.5),(2.4,-3),a) for a in(30,60,80,94)]; p=[L((2.4,3.0),(2.2,-2.6),0)-L((2.4,3.0),(2.2,-2.6),a) for a in(30,60,80,95)]; print('绳行程：指根',np.round(m,1),'指中',np.round(p,1),'握满需要 %.1f mm，舵臂孔 6.7 mm 转 ±60° 给 %.1f mm，±70° 给 %.1f mm'%(m[-1]+p[-1],2*6.7*np.sin(np.radians(60)),2*6.7*np.sin(np.radians(70))))
