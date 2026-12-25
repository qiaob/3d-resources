# independent K5 checks: point masses, quasi-static, level floor
import re,math
g=9.81;B={};C={}
for l in open('k5-bodies.txt'):
    m=re.match(r'"(.+?)": about x (\S+)\.\.(\S+), y (\S+)\.\.(\S+), z (\S+)\.\.(\S+) mm, .*?([\d.]+) (kg|g)\s*$',l)
    if m:
        v=[float(m[i]) for i in range(2,8)];B[m[1]]=float(m[8])*(1 if m[9]=='kg' else .001);C[m[1]]=[(v[0]+v[1])/2,(v[2]+v[3])/2,(v[4]+v[5])/2]
print('bodies',len(B),'mass %.2f'%sum(B.values()))
N=list(B);it=N.index('torso')
leg=[n for n in N if re.match('(leg|pin|load|swing_leg)_(front|rear)_',n)]
mast=['m%d'%i for i in range(9)]
arm=[n for n in N[it:] if (re.search(r'_[rl](\[\d\])?$',n) or re.match(r'[uf][rl]\d',n)) and not n.startswith('shoulder_lock')]
base=[n for n in N[:it] if n not in leg and n not in mast]; body=[n for n in N[it:] if n not in arm]
R=[n for n in arm if re.search(r'_r(\[\d\])?$',n) or re.match(r'[uf]r\d',n)]
print('one arm %.2f, above mast %.2f, moving(all stages) %.2f'%(sum(B[n] for n in R),sum(B[n] for n in N[it:]),sum(B[n] for n in N[it:])+sum(B[n] for n in mast[1:])))
def w(p): return sum(B[n] for n in R if re.match(p,n))
hand=w(r'(palm|grip|release|finger|thumb|pad)')
# straight arm, distances from shoulder pitch axis, from part frames: hinge 42, upper tip 42+166, elbow +29, fore tip +162, wrist fork 63.8, grip +131
def arms(u,f,k):
    E=208+2*u;T=E+29+162;W=T+2*f;G=W+63.8+131
    s=[(B['shoulder_r'],8),(B['upper_r'],117),(B['swing_drive_r'],72),(B['upper_drive_r'],97),(.05,120),(B['ur1'],143+u),(B['ur2'],147+2*u),(B['elbow_r'],E+14),(B['elbow_drive_r'],E+29),(B['fore_r'],E+104),(B['fore_drive_r'],E+94),(B['fr1'],T-60+f),(B['fr2'],T-56+2*f),(w('(fork|wrist_drive|wrist_cover)'),W+35),(B['wrist_r'],W+70),(hand,W+134)]
    if k:s.append((k,G))
    return s,G
X=dict(short=(0,0),half=(46,42),full=(92,84))
def foot(sx,sy,a): # a: 135 corner, 110
    t=math.radians(a);return (sx*(133.5+230*math.sin(t)),sy*(128-230*math.cos(t)))
def stance(st):
    f={'corner':(135,135),'c120':(120,120),'side110':(110,135),'both110':(110,110),'c120f':(120,135)}
    if st=='in': return [(115*a,108*b) for a in(1,-1) for b in(1,-1)]
    ff,rr=f[st];return [foot(1,-1,ff),foot(-1,-1,ff),foot(1,1,rr),foot(-1,1,rr)]
ml=sum(B[n] for n in leg)/4
def pts(L,spec,st,basket=0,ang=0,pitch=0):
    P=[(B[n],*C[n]) for n in base]
    if basket:P.append((basket,0,125,255))
    if st=='in':P+=[(B[n],*C[n]) for n in leg]
    else:
        for (x,y) in stance(st):
            hx=math.copysign(133.5,x);hy=math.copysign(128,y);P.append((ml,(x+hx)/2,(y+hy)/2,30))
    P+=[(B[n],0,0,127+i*L) for i,n in enumerate(mast)]+[(B[n],C[n][0],C[n][1],C[n][2]+8*L) for n in body]
    ca,sa=math.cos(ang),math.sin(ang)
    for s,a in zip((1,-1),spec):
        if a is None:P+=[(B[n],C[n][0],C[n][1],C[n][2]+8*L) for n in arm if C[n][0]*s>0]
        else:
            sg,G=arms(*X[a[0]],a[1])
            for m,q in sg:
                q2=q*math.cos(pitch);P.append((m,s*99+sa*q2*(1 if ang else 0),-60-ca*q2,245+8*L+q*math.sin(pitch)))
    return P
def hull_edges(st):
    F=stance(st);cx=0
    F=sorted(F,key=lambda p:math.atan2(p[1],p[0]));return [(F[i],F[(i+1)%4]) for i in range(4)]
def worst(P,st,h):
    M=sum(p[0] for p in P);x,y,z=[sum(p[0]*p[i] for p in P)/M for i in(1,2,3)]
    out=[]
    for a,b in hull_edges(st):
        ex,ey=b[0]-a[0],b[1]-a[1];l=math.hypot(ex,ey);nx,ny=ey/l,-ex/l # outward (ccw)
        d=(a[0]-x)*nx+(a[1]-y)*ny
        hold=sum(p[0]*((a[0]-p[1])*nx+(a[1]-p[2])*ny) for p in P if (a[0]-p[1])*nx+(a[1]-p[2])*ny>0)
        tip=-sum(p[0]*((a[0]-p[1])*nx+(a[1]-p[2])*ny) for p in P if (a[0]-p[1])*nx+(a[1]-p[2])*ny<0)
        out.append((d,hold/tip if tip>1e-9 else 99,M*g*d/h,('front' if ny<-.8 else 'rear' if ny>.8 else 'side')))
    return M,(x,y,z),out
def show(name,L,spec,st,**k):
    P=pts(L,spec,st,**k);h=245+8*L;M,c,o=worst(P,st,h);d=min(o,key=lambda q:q[0]);f=min(q[1] for q in o)
    print(f'{name:52s} {st:8s} CoM y{c[1]:5.0f} z{c[2]:4.0f} margin {d[0]:4.0f} {d[3]:5s} factor {f:5.2f} push {d[2]:4.0f} N tilt {math.degrees(math.atan2(d[0],c[2])):.0f} deg')
    return P,o
for L in(0,20):
  for sp,n in(([('short',0)]*2,'both 0'),([('short',.5)]*2,'both .5'),([('short',.7)]*2,'both .7'),([('short',1)]*2,'both 1'),([('short',1),None],'one 1'),([('short',1.5),None],'one 1.5')):
    P=pts(L,sp,'in');M,c,o=worst(P,'in',1);d=108+c[1];print('feet in, +%d, %s: margin %.0f mm, z %.0f, forward brake that tips %.2f g'%(8*L,n,d,c[2],d/c[2]))
# moments on power cut: margin N·m against the most the slipping rings can add (26 each)
for st,L,sp in(('corner',137,[('full',1)]*2),('c120',137,[('full',1)]*2),('side110',20,[('full',1),('short',1)]),('in',20,[('short',.5)]*2),('in',20,[('short',.7)]*2),('in',20,[('short',1)]*2)):
    P=pts(L,sp,st);M,c,o=worst(P,st,1);d=[q for q in o if q[3]=='front'][0][0];T=sum(sum(m*q for m,q in arms(*X[a],k)[0])*g/1000 for a,k in sp);print('power cut',st,8*L,sp,'reserve %.1f N·m, jolt adds at most %.1f'%(M*g*d/1000,52-T))
# one foot pressing on a paw: force that starts to lift the robot (tracks on floor)
W=24.5*g;print('one foot pressing down lifts the robot at: side %.0f N, front %.0f N'%(W*115/(296+115),W*(108-7)/(291+108)))
# foot contact lost: one front corner foot gives way, both full 1 kg -> edge between rear corner foot & other front, incl track contact points
import itertools
def hullm(pt,F):
    F=[p for p in F];hu=[]
    F=sorted(set(F))
    def half(F):
        h=[]
        for p in F:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0:h.pop()
            h.append(p)
        return h[:-1]
    H=half(F)+half(F[::-1]);return min(((b[0]-a[0])*(pt[1]-a[1])-(b[1]-a[1])*(pt[0]-a[0]))/math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(H,H[1:]+H[:1]))
for L,sp in((60,[('full',1)]*2),(137,[('full',1)]*2),(137,[('full',1),None]),(137,[('full',.5)]*2)):
    P=pts(L,sp,'corner');M,c,o=worst(P,'corner',1)
    f=stance('corner');tr=[(115*a,108*b) for a in(1,-1) for b in(1,-1)]
    print('front right foot gives way,',8*L,sp,'margin with tracks as support %.0f mm; both front feet %.0f mm; tip push at shoulder %.0f N'%(hullm(c[:2],f[1:]+tr),hullm(c[:2],f[2:]+tr),M*g*hullm(c[:2],f[1:]+tr)/(245+8*L)))
