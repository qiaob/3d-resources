# K5 with real leg and arm drives: tipping, shoulder, foot loads. Straight, level arms.
import re,math
G=9.81;B={};P0={}
for l in open('k5b-bodies.txt'):
    m=re.match(r'"(.+?)": about x (\S+)\.\.(\S+), y (\S+)\.\.(\S+), z (\S+)\.\.(\S+) mm, .*?, ([\d.]+) (kg|g)$',l.strip())
    if m:
        v=[float(m[i]) for i in range(2,8)];B[m[1]]=float(m[8])*(1 if m[9]=='kg' else .001);P0[m[1]]=((v[0]+v[1])/2,(v[2]+v[3])/2,(v[4]+v[5])/2)
N=list(B);it=N.index('torso')
isleg=lambda n:re.match('(knee|leg|pin|load|swing_leg)_(front|rear)_',n)
isarm=lambda n:N.index(n)>=it and re.search(r'_(r|l)(\[|$)|^(u|f)(r|l)\d',n) and not n.startswith('shoulder_lock')
mast=[f'm{i}' for i in range(9)]
base=[n for n in N[:it] if not isleg(n) and n not in mast]; body=[n for n in N[it:] if not isarm(n)]; arms=[n for n in N if isarm(n)]
hand=sum(B[n] for n in arms if re.search(r'_r(\[\d\])?$',n) and re.match(r'(palm|grip|release|finger|thumb|pad)',n))
print('mass %.2f, one arm %.2f, hand %.3f, legs %.2f, base %.2f, torso+head %.2f'%(sum(B.values()),sum(B[n] for n in arms)/2,hand,sum(B[n] for n in N if isleg(n)),sum(B[n] for n in base),sum(B[n] for n in body)))
def segs(u,f,k=0):
    E=208+2*u;T=E+191;W=T+2*f
    s=[(B['shoulder_r'],8),(B['upper_r'],117),(B['swing_drive_r'],72),(B['upper_drive_r'],97),(B['lock_r']+B['lock_pin_r'],120),(B['ur1'],143+u),(B['ur2'],147+2*u),(B['elbow_r'],E+14),(B['elbow_drive_r'],E+29),(B['fore_r'],E+104),(B['fore_drive_r'],E+94),(B['fr1'],T-60+f),(B['fr2'],T-56+2*f),(B['fork_r']+B['wrist_drive_r']+B['wrist_cover_r'],W+35),(B['wrist_r'],W+70),(hand,W+134)]
    g=W+194.8
    if k: s.append((k,g))
    return s,g
C={'short':(0,0),'half':(46,42),'full':(92,84)}
LEG={'out':((203,215),)*2,'square':((175,225),(203,215)),'in':None}
EDGE={'out':(291,291,296),'square':(207,291,296),'in':(108,108,115)}
ml=sum(B[n] for n in N if isleg(n))/4
def pts(lift,spec,feet):
    P=[(B[n],*P0[n]) for n in base]
    if feet=='in': P+=[(B[n],*P0[n]) for n in N if isleg(n)]
    else:
        for (y,x),s in zip(LEG[feet],(-1,1)):
            for k in(1,-1): P.append((ml,k*x,s*y,30))
    P+=[(B[n],0,0,127+i*lift) for i,n in enumerate(mast)]+[(B[n],P0[n][0],P0[n][1],P0[n][2]+8*lift) for n in body]
    for k,a in zip((1,-1),spec):
        if a is None: P+=[(B[n],P0[n][0],P0[n][1],P0[n][2]+8*lift) for n in arms if P0[n][0]*k>0]
        else: P+=[(m,k*99,-60-s,246+8*lift) for m,s in segs(*C[a[0]],a[1])[0]]
    return P
def fac(P,e): 
    h=sum(p[0]*(p[2]+e) for p in P if p[2]>-e);t=sum(-p[0]*(p[2]+e) for p in P if p[2]<-e);return h/t if t else 99
def lim(f):
    if f(0)<1.5:return None
    k=0
    while k<12 and f(k+.02)>=1.5:k+=.02
    return k
for c,x in C.items():
    s,g=segs(*x);e=sum(m*q for m,q in s)*G/1000;print(f'{c}: reach {g:.0f}, shoulder empty {e:.1f} N·m, limit at 26 N·m and 1.5x: {(26-e)/(1.5*G*g/1000):.2f} kg; at 1 kg {e+G*g/1000:.1f}')
for feet in('out','square','in'):
    for both in(0,1):
        r=[]
        for c in C:
            f=lambda k:fac(pts(60 if feet!='square' else 20,[(c,k),(c,k) if both else None],feet),EDGE[feet][0]);v=lim(f);r.append(f'{c} '+(f'none, empty {f(0):.2f}' if v is None else f'{v:.2f}'))
        print('tip front',feet,'both' if both else 'one',r)
for c in('half','full'):
    for both in(0,1):
        P=pts(60,[(c,1),(c,1) if both else None],'out');M=sum(p[0] for p in P);y=sum(p[0]*p[2] for p in P)/M;print('rear foot',c,'both' if both else 'one','1 kg: %.0f N each'%(M*G*(291+y)/582/2), 'front %.0f'%(M*G*(291-y)/582/2))
P=pts(0,[None,None],'in');M=sum(p[0] for p in P);print('stowed CoM y %.0f z %.0f; side tilt %.0f deg, front %.0f deg'%(sum(p[0]*p[2] for p in P)/M,sum(p[0]*p[3] for p in P)/M,math.degrees(math.atan2(115,sum(p[0]*p[3] for p in P)/M)),math.degrees(math.atan2(108,sum(p[0]*p[3] for p in P)/M))))
for L in(20,60,137):
    P=pts(L,[None,None],'out');M=sum(p[0] for p in P);y=sum(p[0]*p[2] for p in P)/M;print('push that tips, feet out +%d: front/rear %.0f N, side %.0f N; feet in front %.0f side %.0f'%(8*L,M*G*(291-abs(y))/(246+8*L),M*G*296*1/(246+8*L),M*G*(108-abs(y))/(246+8*L),M*G*115/(246+8*L)))
# drives
def screw(F,d2,p,mu=.12):
    lam=math.atan(p/math.pi/d2);r=math.atan(mu/math.cos(math.radians(15)));return F*d2/2000*math.tan(lam+r),math.degrees(lam),math.degrees(r)
for c in('half','full'):
  for k in(0,.5,1):
    u,f=C[c];s,g=segs(u,f,k)
    E=208+2*u;T=E+191
    def fr(x0,ov,mu=.12): # tube mouth at x0, overlap
        W=sum(m for m,q in s if q>x0)*G;M=sum(m*(q-x0) for m,q in s if q>x0)*G/1000;R=M/(ov/1000);return mu*(2*R+W)
    a=fr(208+u,129-u);b=fr(208+2*u,122-u);cc=fr(T+f,119-f);dd=fr(T+2*f,113-f)
    F1=a+2*b;F2=cc+2*dd
    t1=screw(F1,7.25,1.5);t2=screw(F2,5.35,1)
    print(c,k,'kg: tip friction upper %.0f fore %.0f; screw upper %.0f N %.3f N·m, fore %.0f N %.3f N·m; speeds %.0f, %.0f mm/s at the end'%(b,dd,F1,t1[0],F2,t2[0],1000*(1-t1[0]/.4)/60*1.5*2,1000*(1-t2[0]/.4)/60*1*2))
print('screw angles',screw(1,7.25,1.5)[1:],screw(1,5.35,1)[1:])
for N1,arm in((130,.183),(130,.25),(60,.25)):
    F=N1*arm/(.030*math.cos(math.radians(12 if arm<.2 else 24)));print('press %d N arm %.3f: %.1f N·m, screw %.0f N, motor %.2f N·m'%(N1,arm,N1*arm,F,screw(F,7.25,1.5)[0]))
