import numpy as np, math, io, json, struct, os
from math import sin,cos,pi
from PIL import Image
LOD=0
rng=np.random.default_rng(7)
TILE=dict(stone=4,stone_dark=4,trim=4,roof=3,rock=9,grass=6,paving=4)
parts={}; cols=[]
def unit(v):
    v=np.array(v,float); l=np.linalg.norm(v); return v/l if l else v
class Part:
    def __init__(s,name): s.name=name; s.d={}; parts[name]=s
    def raw(s,P,N,U,mat):  # convex polygon, fan
        P=np.array(P,float); N=np.array(N,float)
        g=np.zeros(3)
        for i in range(1,len(P)-1): g+=np.cross(P[i]-P[0],P[i+1]-P[0])
        if np.linalg.norm(g)<1e-9: return
        if g@N.mean(0)<0: P=P[::-1];N=N[::-1];U=U[::-1]
        d=s.d.setdefault(mat,[[],[],[],[],0]); b=d[4]
        d[0]+=list(P);d[1]+=list(N);d[2]+=list(U)
        for i in range(1,len(P)-1):
            if np.linalg.norm(np.cross(P[i]-P[0],P[i+1]-P[0]))>1e-9: d[3].append((b,b+i,b+i+1))
        d[4]+=len(P)
    def poly(s,P,hint,mat):
        P=[np.array(p,float) for p in P]; g=np.zeros(3)
        for i in range(1,len(P)-1): g+=np.cross(P[i]-P[0],P[i+1]-P[0])
        if np.linalg.norm(g)<1e-9: return
        n=unit(g); n=n if n@np.array(hint,float)>=0 else -n
        t=np.array([1.,0,0]) if abs(n[2])>.97 else unit(np.cross([0,0,1],n))
        b=np.cross(n,t); k=TILE.get(mat,4)
        s.raw(P,[n]*len(P),[(p@t/k,p@b/k) for p in P],mat)
    def lathe(s,c,prof,n,mat,smooth=True,phase=0,curve=False):
        if LOD and n>8: n=max(8,n//2)
        k=TILE.get(mat,4); rm=max(r for r,_ in prof); reps=max(1,round(2*pi*rm/k)); L=0
        sn=[]
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]): sn.append(unit((z1-z0,-(r1-r0))))
        for i,((r0,z0),(r1,z1)) in enumerate(zip(prof,prof[1:])):
            dl=math.hypot(r1-r0,z1-z0); na=nb=sn[i]
            if curve:
                if i: na=unit(sn[i]+sn[i-1])
                if i<len(sn)-1: nb=unit(sn[i]+sn[i+1])
            for j in range(n):
                a0=phase+2*pi*j/n;a1=phase+2*pi*(j+1)/n;m=(a0+a1)/2
                f=lambda a,r,z:(c[0]+r*cos(a),c[1]+r*sin(a),z)
                g=lambda a,q:(q[0]*cos(a),q[0]*sin(a),q[1])
                A0,A1=(a0,a1) if smooth else (m,m)
                P=[f(a0,r0,z0),f(a1,r0,z0),f(a1,r1,z1),f(a0,r1,z1)]
                N=[g(A0,na),g(A1,na),g(A1,nb),g(A0,nb)]
                U=[(j/n*reps,L/k),((j+1)/n*reps,L/k),((j+1)/n*reps,(L+dl)/k),(j/n*reps,(L+dl)/k)]
                if r1<1e-6: P=P[:3];N=N[:3];U=U[:3]
                if r0<1e-6: P=[P[0],P[2],P[3]];N=[N[0],N[2],N[3]];U=[U[0],U[2],U[3]]
                s.raw(P,N,U,mat)
            L+=dl
    def disk(s,c,r,z,n,mat,phase=0,up=1):
        if LOD and n>8:n=max(8,n//2)
        s.poly([(c[0]+r*cos(phase+2*pi*j/n),c[1]+r*sin(phase+2*pi*j/n),z) for j in range(n)],(0,0,up),mat)
    def box(s,c,z,sx,sy,sz,mat,rot=0,bottom=False):
        ca,sa=cos(rot),sin(rot)
        f=lambda x,y,h:(c[0]+x*ca-y*sa,c[1]+x*sa+y*ca,z+h)
        x,y=sx/2,sy/2; q=[(-x,-y),(x,-y),(x,y),(-x,y)]
        for i in range(4):
            a,b=q[i],q[(i+1)%4]; mx,my=(a[0]+b[0]),(a[1]+b[1])
            s.poly([f(*a,0),f(*b,0),f(*b,sz),f(*a,sz)],(mx*ca-my*sa,mx*sa+my*ca,0),mat)
        s.poly([f(*p,sz) for p in q],(0,0,1),mat)
        if bottom: s.poly([f(*p,0) for p in q],(0,0,-1),mat)
def archpts(w,h,n=8):  # pointed arch outline, base-left -> apex -> base-right
    if LOD:n=4
    r=w*.8; o=r-w/2; ang=math.acos(o/r); spring=h-r*sin(ang)
    right=[(-o+r*cos(ang*i/(n//2)),spring+r*sin(ang*i/(n//2))) for i in range(n//2+1)]
    R=[(w/2,0)]+right; Lf=[(-x,z) for x,z in R]
    return Lf+R[::-1][1:]
def frame(pos,a):
    o=np.array([cos(a),sin(a),0]); t=np.array([-sin(a),cos(a),0]); p=np.array(pos,float)
    return o,lambda x,z,d=0:p+t*x+np.array([0,0,z])+o*d
def window(P,pos,a,w,h,fr=.22,mat='glass'):
    o,f=frame(pos,a)
    if LOD: P.poly([f(x,z,.06) for x,z in archpts(w,h)],o,mat);return
    I=archpts(w,h); O=archpts(w+2*fr,h+fr*1.5); d=.22
    P.poly([f(x,z,.05) for x,z in I],o,mat)
    for i in range(len(I)-1):
        a0,a1,b0,b1=I[i],I[i+1],O[i],O[i+1]
        P.poly([f(*a0,d),f(*a1,d),f(*b1,d),f(*b0,d)],o,'trim')
        mx,mz=(b0[0]+b1[0])/2,(b0[1]+b1[1])/2-h*.4
        out=f(mx,mz)-f(0,0)
        P.poly([f(*b0,0),f(*b1,0),f(*b1,d),f(*b0,d)],out,'trim')
        P.poly([f(*a0,.05),f(*a1,.05),f(*a1,d),f(*a0,d)],-out,'trim')
    P.box(f(0,-.25,.14)[:2],pos[2]-.28,.42,w+2*fr+.3,.28,'trim',a,True)
    P.box(f(0,0,.08)[:2],pos[2],.1,.09,h*.96,'trim',a)
def archwall(P,c,a,W,H,T,ow,oh,mat,z=0,top=True):
    """wall whose thickness runs along direction a, with a real opening"""
    o,f=frame((c[0],c[1],z),a); A=archpts(ow,oh); t=f(1,0)-f(0,0)
    for s in(1,-1):
        d=s*T/2
        for q in(1,-1): P.poly([f(q*ow/2,0,d),f(q*W/2,0,d),f(q*W/2,H,d),f(q*ow/2,H,d)],o*s,mat)
        for p,q in zip(A,A[1:]):
            if abs(p[0]-q[0])>1e-6: P.poly([f(*p,d),f(*q,d),f(q[0],H,d),f(p[0],H,d)],o*s,mat)
    for p,q in zip(A,A[1:]):
        m=np.array([(p[0]+q[0])/2,(p[1]+q[1])/2-oh*.4]); P.poly([f(*p,T/2),f(*q,T/2),f(*q,-T/2),f(*p,-T/2)],-(t*m[0]+np.array([0,0,m[1]])),mat)
    for q in(1,-1): P.poly([f(q*W/2,0,T/2),f(q*W/2,0,-T/2),f(q*W/2,H,-T/2),f(q*W/2,H,T/2)],t*q,mat)
    if top:P.poly([f(-W/2,H,T/2),f(W/2,H,T/2),f(W/2,H,-T/2),f(-W/2,H,-T/2)],(0,0,1),mat)
def gable(P,c,z,L,W,h,rot=0,over=.7,wall='stone'):
    ca,sa=cos(rot),sin(rot); f=lambda x,y,q:(c[0]+x*ca-y*sa,c[1]+x*sa+y*ca,z+q)
    k=h/(W/2); oy=W/2+over; ze=-over*k; X=L/2+over*.5; th=.3
    for s in(1,-1):
        n=(-s*sa*k,s*ca*k,1)
        P.poly([f(-X,s*oy,ze+th),f(X,s*oy,ze+th),f(X,0,h+th),f(-X,0,h+th)],n,'roof')
        P.poly([f(-X,s*oy,ze),f(X,s*oy,ze),f(X,0,h),f(-X,0,h)],-np.array(n),'trim')
        P.poly([f(-X,s*oy,ze),f(X,s*oy,ze),f(X,s*oy,ze+th),f(-X,s*oy,ze+th)],(-s*sa,s*ca,0),'trim')
        for e in(1,-1):
            P.poly([f(e*X,s*oy,ze),f(e*X,s*oy,ze+th),f(e*X,0,h+th),f(e*X,0,h)],(e*ca,e*sa,0),'trim')
    for e in(1,-1): P.poly([f(e*L/2,-W/2,0),f(e*L/2,W/2,0),f(e*L/2,0,h)],(e*ca,e*sa,0),wall)
    P.box(c,z+h+.1,2*X,.4,.4,'gold',rot,True)
def merlon_line(P,p,q,z,mat='stone',w=1.1,h=1.1,t=.55):
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); n=max(2,int(L/(w*1.9))); a=math.atan2(*(q-p)[::-1])
    for i in range(n): P.box(p+(q-p)*(i+.5)/n,z,w,t,h,mat,a)
def merlon_ring(P,c,r,z,n,mat='stone',h=1.,phase=0):
    w=2*pi*r/n*.55
    for i in range(n):
        a=phase+2*pi*i/n; P.box((c[0]+r*cos(a),c[1]+r*sin(a)),z,.45,w,h,mat,a)
def finial(P,c,z,s=1.,moon=False):
    P.lathe(c,[(.16*s,z-.4*s),(.12*s,z+.5*s),(.38*s,z+.8*s),(.38*s,z+1.05*s),(.1*s,z+1.35*s),(.06*s,z+2.2*s),(0,z+2.5*s)],8,'gold')
    if moon:
        cz=z+3.5*s;R=1.25*s;n=10 if LOD else 18;pts=[]
        for i in range(n+1):
            a=math.radians(130+280*i/n); u=i/n; w=.42*s*sin(pi*u)
            pts.append((np.array([cos(a),sin(a)]),w))
        for i in range(n):
            (e0,w0),(e1,w1)=pts[i],pts[i+1]
            g=lambda e,r,y:(c[0]+e[0]*r,c[1]+y,cz+e[1]*r); d=.16*s
            for y in(d,-d): P.poly([g(e0,R,y),g(e1,R,y),g(e1,R-w1,y),g(e0,R-w0,y)],(0,y,0),'gold')
            m=e0+e1
            P.poly([g(e0,R,d),g(e1,R,d),g(e1,R,-d),g(e0,R,-d)],(m[0],0,m[1]),'gold')
            P.poly([g(e0,R-w0,d),g(e1,R-w1,d),g(e1,R-w1,-d),g(e0,R-w0,-d)],(-m[0],0,-m[1]),'gold')
def ogee(P,c,r,z,h,n=20,smooth=True,phase=0,fs=1.,moon=False):
    pr=[(1.0,0),(.97,.07),(.86,.17),(.68,.28),(.48,.39),(.31,.51),(.19,.65),(.1,.81),(.035,1)]
    if LOD:pr=pr[::2]
    P.lathe(c,[(r*.86,z-.35),(r,z)],n,'trim',smooth,phase)
    P.lathe(c,[(r*a,z+h*b) for a,b in pr],n,'roof',smooth,phase,True)
    finial(P,c,z+h,fs,moon)
def flag(P,c,z,s=1.):
    P.box(c,z,.12*s,.12*s,4*s,'wood')
    x,y=c
    A=[(x,y,z+3.9*s),(x+1.2*s,y+.25*s,z+3.75*s),(x+2.6*s,y-.15*s,z+3.15*s),(x+1.2*s,y+.25*s,z+2.7*s),(x,y,z+2.5*s)]
    for tri in((0,1,3,4),(1,2,3)): 
        P.poly([A[i] for i in tri],(0,-1,0),'flag')
def tower(P,c,r,h,z0=0,n=20,mat='stone',smooth=True,phase=0,crown=True,bands=()):
    P.lathe(c,[(r*1.18,z0-1),(r*1.15,z0+.8),(r,z0+2),(r,h)],n,mat,smooth,phase)
    for b in bands: P.lathe(c,[(r,b),(r+.22,b+.12),(r+.22,b+.42),(r,b+.55)],n,'trim',smooth,phase)
    if crown:
        R=r+.75
        P.lathe(c,[(r,h-1.3),(R,h),(R,h+.5)],n,'trim',smooth,phase); P.disk(c,R,h+.5,n,'stone',phase)
        merlon_ring(P,c,R-.25,h+.5,max(8,int(R*3)),phase=phase)
    cols.append(('cyl',P.name,c,r,z0-1,h+(1.5 if crown else 0)))
def cbox(name,c,z,sx,sy,sz,rot=0): cols.append(('box',name,c,z,sx,sy,sz,rot))
def tree(P,c,h,s):
    P.lathe(c,[(.3*s,0),(.18*s,h*.5)],6,'wood')
    if s>1.05: pr=[(.25,.2),(1.25,.35),(1.5,.55),(1.1,.8),(0,1.02)]
    else: pr=[(.2,.12),(.95,.2),(.75,.5),(.4,.8),(0,1.1)]
    P.lathe(c,[(r*s,z*h) for r,z in pr],8,'leaf',False,rng.random()*3)

def rockring(P,c,radii,zs,n,amp,top='grass',seed=1,sq=1.):
    r=np.random.default_rng(seed); N=n; V=[]
    base=1+amp*.6*np.array([sin(3*2*pi*j/N+seed)+.6*sin(5*2*pi*j/N+2*seed) for j in range(N)])/1.6
    for i,(R,z) in enumerate(zip(radii,zs)):
        row=[]
        for j in range(N):
            a=2*pi*(j+(.5 if i%2 else 0))/N; q=R*base[j]*(1+(amp*(r.random()-.5) if i else 0))
            row.append(np.array([c[0]+q*cos(a),c[1]+q*sq*sin(a),z+(r.random()-.5)*(1.6 if 0<i<len(zs)-1 else 0)]))
        V.append(row)
    C=np.array([c[0],c[1],0.])
    for i in range(len(V)-1):
        for j in range(N):
            k=(j+1)%N
            T=[(V[i][j],V[i][k],V[i+1][j]),(V[i][k],V[i+1][k],V[i+1][j])] if i%2==0 else [(V[i][j],V[i+1][k],V[i+1][j]),(V[i][j],V[i][k],V[i+1][k])]
            for t in T:
                m=sum(t)/3-C; P.poly(t,(m[0],m[1],abs(m[0])*.3),'rock')
    P.poly(V[0],(0,0,1),top)
    cols.append(('hull',P.name,np.array(V[0]+V[-1])))

def build():
    parts.clear(); cols.clear(); S=pi/8
    P=Part('Terrain_Island'); rockring(P,(0,0),[34,35.5,37,42,46],[-.05,-2,-7,-12,-18],18 if LOD else 36,.13,seed=4)
    P=Part('Terrain_Landing'); rockring(P,(0,-62),[9,10,11,14,16],[-.05,-2,-7,-12,-18],10 if LOD else 18,.16,seed=9)
    # curtain walls
    V=[(-5,-24),(-20,-19),(-27,0),(-19,19),(1,25),(20,18),(27,-1),(19,-19),(5,-24)]
    P=Part('Courtyard'); P.poly([(x*.97,y*.97,.02) for x,y in V],(0,0,1),'paving')
    P.lathe((-3,-11),[(3.2,0),(3.2,.9),(2.8,.9),(2.8,.4)],16,'trim'); P.disk((-3,-11),2.85,.6,16,'water')
    P.lathe((-3,-11),[(.7,.4),(.4,1.2),(.4,2.4),(1.3,2.9),(1.4,3.1)],10,'trim');P.disk((-3,-11),1.4,3.05,10,'water'); finial(P,(-3,-11),3.2,.7,True)
    cols.append(('cyl','Fountain',(-3,-11),3.2,0,3))
    P=Part('Curtain_Wall'); Hw=7.5
    for p,q in zip(V,V[1:]):
        p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); a=math.atan2(d[1],d[0]); m=(p+q)/2
        n=np.array([d[1],-d[0]])/L; n=n if n@m>0 else -n
        P.box(m,-1,L,1.8,Hw+1,'stone_dark',a); P.box(m+n*.1,Hw-.7,L,2.2,.5,'trim',a,True); cbox('Curtain',m,-1,L,1.8,Hw+1,a)
        merlon_line(P,p+n*.75,q+n*.75,Hw)
        if not LOD:
            k=int(L/5)
            for i in range(1,k):
                b=p+d*i/k+n*1.1; P.box(b,-1,.9,1.2,Hw-1,'stone_dark',a)
    P=Part('Wall_Turrets')
    for i,v in enumerate(V[1:-1]):
        h=[12,10.5,11.5,10,12.5,10.5,11][i]
        tower(P,v,2.3,h,n=16,crown=i%2==1,bands=(7.6,)); an=math.atan2(v[1],v[0])
        if i%2==0: ogee(P,v,3,h,6.5,16,fs=.7)
        else: flag(P,v,h+.5,1.1)
        for da in(-.7,.0,.7): window(P,(v[0]+2.22*cos(an+da),v[1]+2.22*sin(an+da),h-3.2),an+da,.55,1.6,.14)
    # gatehouse
    P=Part('Gatehouse'); g=(0,-24); archwall(P,g,-pi/2,10,13,7,4.6,6.6,'stone')
    for s in(1,-1): cbox('Gate',(s*3.65,-24),0,2.7,7,7)
    cbox('Gate',g,6.7,10,7,6.3)
    P.box(g,12.2,10.8,7.8,.8,'trim',0,True)
    for a,b in(((-5.2,-27.6),(5.2,-27.6)),((5.2,-20.4),(-5.2,-20.4))): merlon_line(P,a,b,13)
    for s in(1,-1):
        c=(s*5.3,-27); tower(P,c,2.1,16.5,n=8,smooth=False,phase=S,crown=False,bands=(7.5,12.6)); ogee(P,c,2.8,16.5,7,8,False,S,.75)
        for z in(4,9.2,13.6): window(P,(c[0],c[1]-1.95,z),-pi/2,.6,1.8,.15)
    P.box((0,-24.6),-.4,4.7,6.2,.45,'paving')
    o,f=frame((0,-27.5,0),-pi/2)
    if not LOD:
        A=archpts(4.6,6.6);B=archpts(5.7,7.4)
        for i in range(len(A)-1): P.poly([f(*A[i],.2),f(*A[i+1],.2),f(*B[i+1],.2),f(*B[i],.2)],o,'trim'); P.poly([f(*B[i],0),f(*B[i+1],0),f(*B[i+1],.2),f(*B[i],.2)],f((B[i][0]+B[i+1][0])/2,B[i][1]-3)-f(0,0),'trim')
        for i in range(-4,5): P.box((i*.5,-26),4.6,.1,.1,2.0-abs(i)*.32,'iron',0,True)
        for z in(4.9,5.4): P.box((0,-26),z,4.2,.12,.1,'iron',0,True)
    window(P,(0,-27.5,8.6),-pi/2,1.5,2.7)
    for s in(1,-1):  # banners
        x=s*2.3; P.poly([(x-.55,-27.75,11.6),(x+.55,-27.75,11.6),(x+.55,-27.75,8.4),(x,-27.75,7.7),(x-.55,-27.75,8.4)],(0,-1,0),'flag'); P.box((x,-27.75),11.55,1.4,.15,.15,'gold',0,True)
    # bridge
    P=Part('Bridge')
    for i in range(3):
        y=-27.5-9*(i+.5); 
        archwall(P,(0,y),0,9,14,6,7,11.8,'stone_dark',-14.05,False)
    P.box((0,-41),-.35,6.6,27,.4,'paving',0,True); cbox('Bridge',(0,-41),-1.5,6.6,27,1.55)
    P.box((0,-55.5),-.4,6.6,4,.45,'paving')
    for s in(1,-1):
        P.box((s*3.1,-41.5),.05,.5,28,1.0,'trim'); cbox('Bridge',(s*3.1,-41.5),0,.5,28,1.2)
        for i in range(4):
            c=(s*3.1,-28.5-9*i); P.box(c,.05,.9,.9,1.9,'stone'); P.box(c,1.95,.5,.5,.7,'glass');P.lathe(c,[(.6,2.65),(0,3.3)],4,'roof',False,pi/4)
    # great hall
    P=Part('Great_Hall'); c=(-6,7); P.box(c,-.5,20,13,15.5,'stone'); P.box(c,-.5,20.8,13.8,1.5,'stone_dark'); cbox('Hall',c,0,20,13,15); gable(P,c,15,20,13,10.5); cbox('Hall',c,15,20,7,7)
    for z in(6.6,14.3): P.box(c,z,20.5,13.5,.45,'trim',0,True)
    for x in(-13.2,-9.6,-2.4,1.2):
        window(P,(x,.5,2),-pi/2,1.3,3.4); window(P,(x,.5,8),-pi/2,1.7,5.2)
    for x in(-14,-10,-6,-2,2): window(P,(x,13.5,2),pi/2,1.2,3.2); window(P,(x,13.5,8),pi/2,1.6,5)
    for x in(-15,-11.4,-7.8,-4.2,-.6,3): P.box((x,.1),-.5,.9,1.2,12.5,'stone_dark'); P.box((x,.2),12,.75,.8,1.6,'trim')
    for y in(3.5,10.5): window(P,(-16,y,8),pi,1.7,5.2); window(P,(-16,y,2),pi,1.2,3.2)
    window(P,(-16,7,16.4),pi,1.7,4.4)
    # porch
    P.box((-6,-1),0,5.4,3.2,6,'stone'); cbox('Hall',(-6,-1),0,5.4,3.2,9); gable(P,(-6,-1),6,3.2,5.4,4,pi/2,.4); window(P,(-6,-2.6,.6),-pi/2,2.6,4.6,.4,'wood')
    for i in range(3): P.box((-6,-3.1-i*.4),0,4.8+i*.9,1.0+i*.8-.4*0,.6-i*.2,'trim')
    window(P,(-6,.5,9.7),-pi/2,2,3.6)
    for x in(-12,-6,0):  # dormers
        P.box((x,3.0),16.3,2.2,3.4,3.2,'stone'); gable(P,(x,3.0),19.5,3.4,2.2,2.4,pi/2,.35); window(P,(x,1.3,16.9),-pi/2,1,2.3,.16)
    # round tower
    P=Part('Round_Tower'); c=(-17,1); tower(P,c,3.3,25,n=24,bands=(6.6,14.3)); P.lathe(c,[(2.7,25.5),(2.7,28.5)],20,'stone'); ogee(P,c,3.5,28.5,9.5,24)
    for i in range(9):
        a=-pi*1.15+i*.42; window(P,(c[0]+3.24*cos(a),c[1]+3.24*sin(a),4+i*2.05),a,.8,2.0,.16)
    for i in range(8): a=i*pi/4; window(P,(c[0]+2.62*cos(a),c[1]+2.62*sin(a),26.2),a,.7,1.7,.14)
    # great octagonal tower
    P=Part('Moon_Tower'); c=(9.5,11); r=5.2; ap=r*cos(S)
    tower(P,c,r,34,n=8,smooth=False,phase=S,crown=True,bands=(7,15,24))
    P.lathe(c,[(4.3,34.5),(4.3,35.6)],8,'trim',False,S); P.disk(c,4.3,35.6,8,'paving',S)
    for i in range(8):
        a=S+i*pi/4; P.lathe((c[0]+3.8*cos(a),c[1]+3.8*sin(a)),[(.5,35.6),(.38,36.2),(.38,40),(.55,40.6)],8,'trim')
        a=i*pi/4
        archwall(P,(c[0]+3.6*cos(a),c[1]+3.6*sin(a)),a,3.1,5.2,.5,2.1,4.3,'stone',35.6)
    P.lathe(c,[(4.0,40.6),(4.4,41.2)],8,'trim',False,S); P.disk(c,4.3,40.7,8,'wood',S,-1)
    P.lathe(c,[(1.2,37.4),(1.05,37.8),(.75,38.6),(.55,39.2),(0,39.4)],12,'gold',True,0,True); P.disk(c,1.2,37.4,12,'iron',0,-1); P.box(c,39.3,.15,.15,1.4,'wood')
    ogee(P,c,5,41.2,15,8,False,S,1.35,True); cols.append(('cyl','Moon_Tower',c,4.3,35.5,50))
    for i in range(8):
        a=i*pi/4
        for z,w,h in((17.5,1.3,4.4),(26,1.5,5)): window(P,(c[0]+ap*cos(a),c[1]+ap*sin(a),z),a,w,h)
        if i in(0,1,2,7): window(P,(c[0]+ap*cos(a),c[1]+ap*sin(a),9.5),a,1.1,3)
    a=-pi/4*1.5; b=(c[0]+5.1*cos(a),c[1]+5.1*sin(a))  # hanging turret
    P.lathe(b,[(0,15.5),(.5,16.2),(1.5,18.5),(1.75,18.8),(1.75,19.2),(1.5,19.4),(1.5,29)],14,'stone'); ogee(P,b,2.1,29,7,14,fs=.7)
    for z in(20.5,24.8):
        for q in(-1,.2): window(P,(b[0]+1.44*cos(a+q),b[1]+1.44*sin(a+q),z),a+q,.55,1.8,.13)
    # rotunda + link wing
    P=Part('Link_Wing'); c=(13.5,3); P.box(c,-.5,7,9,9.5,'stone',.0); cbox('Wing',c,0,7,9,9); gable(P,c,9,9,7,5,pi/2,.5); P.box(c,8.4,7.4,9.3,.4,'trim',0,True)
    for y in(.2,3.2,6): window(P,(17,y,2.2),0,1.1,4.2); window(P,(10,y,2.2),pi,1.1,4.2)
    P=Part('Rotunda'); c=(14,-6); r=6
    P.lathe(c,[(6.9,-.5),(6.9,.7),(6.2,.7),(6.2,.7),(r,1.1),(r,8)],32,'stone'); P.lathe(c,[(r,7.6),(6.7,8.1),(6.7,8.7),(5.9,9.0)],32,'trim'); cols.append(('cyl','Rotunda',c,6.3,0,9))
    D=[(5.9*cos(t),9+6.3*sin(t)) for t in np.linspace(0,1.36,4 if LOD else 9)]
    P.lathe(c,D,32,'roof',True,0,True); zt=D[-1][1]
    P.lathe(c,[(1.5,zt-.3),(1.5,zt+.2)],12,'trim');P.lathe(c,[(1.0,zt+.2),(1.0,zt+2)],10,'glass');P.disk(c,1.5,zt+.2,12,'trim'); ogee(P,c,1.6,zt+2,2.8,12,fs=.6)
    cols.append(('cyl','Rotunda',c,4,9,15))
    for i in range(12):
        a=i*pi/6
        window(P,(c[0]+5.9*cos(a),c[1]+5.9*sin(a),2),a,1.5,4.6)
        a+=pi/12; P.lathe((c[0]+6.2*cos(a),c[1]+6.2*sin(a)),[(.45,.7),(.3,1.2),(.27,7),(.45,7.7)],8,'trim')
        if not LOD:
            for (r0,z0),(r1,z1) in zip(D,D[1:]):
                t=np.array([-sin(a),cos(a)])*.13; u=np.array([cos(a),sin(a)])
                q=lambda s,r,z,k:(c[0]+u[0]*(r+k)+s*t[0],c[1]+u[1]*(r+k)+s*t[1],z+k)
                P.poly([q(-1,r0,z0,.1),q(1,r0,z0,.1),q(1,r1,z1,.1),q(-1,r1,z1,.1)],(u[0]*z1,u[1]*z1,3),'gold')
                for s in(1,-1): P.poly([q(s,r0,z0,-.1),q(s,r1,z1,-.1),q(s,r1,z1,.1),q(s,r0,z0,.1)],(s*t[0],s*t[1],0),'gold')
    P=Part('Foliage'); global rng; rng=np.random.default_rng(3)
    for x,y,h,s in[(-21,-10,6,1.4),(-17,-13,4.5,1.0),(-11,-15,5.5,.95),(-22,8,6,1.3),(-12,17,5,1.2),(6,-15,4.5,.9),(-5,18.5,6,.95),(21,8,6.5,1.4),(17,13.5,5,1.),(-30.5,-6,5,1.2),(-12,-26,5,1.3),(11,-26.5,4.5,1.2),(15,-25.5,6,.95),(27,-13,5,1.2),(-24,-18,6,1.),(-5.5,-62,5.5,1.3),(5.5,-64,6.5,1.),(3,-68,4.5,1.3)]: tree(P,(x,y),h,s)

# ---- textures ----
def nmap(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return ((n*.5+.5)*255).astype('uint8')
def noise(r,n=512,octs=(8,16,32,64,128)):
    o=np.zeros((n,n))
    for i,q in enumerate(octs):
        g=r.random((q,q)); g=np.pad(g,2,mode='wrap'); s=n//q
        im=np.array(Image.fromarray((g*255).astype('uint8')).resize(((q+4)*s,)*2,Image.BICUBIC),float)/255
        o+=im[2*s:2*s+n,2*s:2*s+n]*.6**i
    return (o-o.min())/(o.max()-o.min())
def textures():
    r=np.random.default_rng(5); n=512; Y,X=np.mgrid[0:n,0:n]; N=noise(r); T={}
    def blocks(rows,cols,gap,var):
        h=n//rows; w=n//cols; row=Y//h; off=(row%2)*(w//2); xx=(X+off)%n; col=xx//w
        e=np.minimum.reduce([xx%w,w-1-xx%w,Y%h,h-1-Y%h]).astype(float); H=np.clip(e/gap,0,1)
        return H,r.random((rows,cols))[row,col]
    H,v=blocks(8,4,5,.2); c=(.70+.30*H)*(.86+.14*v)*(.9+.1*N)
    T['stone']=(np.dstack([c,c*(.985+.015*v),c]),nmap(H*.7+N*.5,2.2))
    H,v=blocks(4,4,6,.2); c=(.68+.32*H)*(.82+.18*v)*(.88+.12*N); T['paving']=(np.dstack([c]*3),nmap(H*.6+N*.6,2))
    # fish-scale tiles
    R=8;C=8;h=n//R;w=n//C; best=np.zeros((n,n));Hh=np.zeros((n,n))
    done=np.zeros((n,n),bool); vv=r.random((R,C))
    for k in(0,1,2):          # each tile hangs from row, rounded lower edge; upper row overlaps lower
        row=(Y//h-1+0+k-1+1); yy=Y-row*h   # distance below tile top
        off=(row%2)*(w//2); xx=(X+off)%n; col=xx//w; dx=(xx%w-w/2+.5)/(w/2)
        edge=h+h*.9*np.sqrt(np.clip(1-dx**2,0,1)); m=(yy<edge)&(yy>=0)&~done
        d=np.clip((edge-yy)/7,0,1); val=(.62+.38*d)*(.78+.22*vv[row%R,col%C])
        best[m]=val[m]; Hh[m]=(yy/(2*h))[m]*.8+.4*d[m]; done|=m
    best[~done]=.6; c=best*(.92+.08*N); T['roof']=(np.dstack([c]*3),nmap(Hh,3))
    c=.72+.28*N; T['ground']=(np.dstack([c]*3),nmap(N,5))
    out={}
    for k,(a,b) in T.items():
        for s,q in(('color',(np.clip(a,0,1)*255).astype('uint8')),('normal',b)):
            Image.fromarray(q).save(f'out/tex_{k}_{s}.png'); out[k+'_'+s]=open(f'out/tex_{k}_{s}.png','rb').read()
    return out
def lin(h): 
    v=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [round(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4,4) for x in v]
MAT=dict(stone=('d5d0de',.85,0,'stone'),stone_dark=('a49db4',.9,0,'stone'),trim=('f0e6d8',.8,0,None),roof=('2f8f8a',.55,.15,'roof'),gold=('e8b548',.3,.9,None),glass=('ffcf78',.2,0,None),wood=('6b452f',.8,0,None),iron=('35343f',.5,.7,None),flag=('e07a3a',.8,0,None),rock=('8a8494',.95,0,'ground'),grass=('7fae58',.95,0,'ground'),leaf=('4f8f55',.9,0,None),paving=('c4b8b4',.9,0,'paving'),water=('5fb8d8',.08,0,None))
def glb(path,nodes,tex=None):
    """nodes: list of (name,{mat:(P,N,U,I)})"""
    B=bytearray(); J=dict(asset=dict(version='2.0',generator='castle build.py'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=path.split('/')[-1][:-4],children=[])],meshes=[],accessors=[],bufferViews=[],buffers=[])
    def view(b,t=None):
        while len(B)%4:B.append(0)
        d=dict(buffer=0,byteOffset=len(B),byteLength=len(b)); 
        if t:d['target']=t
        B.extend(b); J['bufferViews'].append(d); return len(J['bufferViews'])-1
    def acc(a,ct,ty,t,mm=False):
        d=dict(bufferView=view(a.tobytes(),t),componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        J['accessors'].append(d); return len(J['accessors'])-1
    mi={}
    if tex:
        J['images']=[];J['textures']=[];J['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)];ti={}
        for k,b in tex.items():
            J['images'].append(dict(name=k,mimeType='image/png',bufferView=view(b)));J['textures'].append(dict(source=len(J['images'])-1,sampler=0));ti[k]=len(J['textures'])-1
        J['materials']=[]
        for k,(h,ro,me,t) in MAT.items():
            m=dict(name='M_'+k,pbrMetallicRoughness=dict(baseColorFactor=lin(h)+[1],roughnessFactor=ro,metallicFactor=me))
            if t: m['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,1]; m['pbrMetallicRoughness']['baseColorTexture']=dict(index=ti[k+'_color']); m['normalTexture']=dict(index=ti[t+'_normal'])
            if k=='glass': m['emissiveFactor']=[.55,.32,.1]
            if k=='flag': m['doubleSided']=True
            mi[k]=len(J['materials']);J['materials'].append(m)
    tris=0;verts=0
    for name,d in nodes:
        pr=[]
        for mat,(P,N,U,I) in d.items():
            P=np.array(P)[:,[0,2,1]]*[1,1,-1]; N=np.array(N)[:,[0,2,1]]*[1,1,-1]; N=N/np.linalg.norm(N,axis=1,keepdims=True)
            U=np.array(U)*[1,-1]; I=np.array(I)
            K=np.round(np.hstack([P,N,U]),4); K,inv=np.unique(K,axis=0,return_inverse=True); I=inv.reshape(-1)[I]
            n=K[:,3:6]/np.linalg.norm(K[:,3:6],axis=1,keepdims=True)
            at=dict(POSITION=acc(K[:,:3].astype('<f4'),5126,'VEC3',34962,True),NORMAL=acc(n.astype('<f4'),5126,'VEC3',34962),TEXCOORD_0=acc(K[:,6:].astype('<f4'),5126,'VEC2',34962))
            p=dict(attributes=at,indices=acc(I.astype('<u4').ravel(),5125,'SCALAR',34963))
            if tex:p['material']=mi[mat]
            pr.append(p);tris+=len(I);verts+=len(K)
        J['meshes'].append(dict(name=name,primitives=pr));J['nodes'].append(dict(name=name,mesh=len(J['meshes'])-1));J['nodes'][0]['children'].append(len(J['nodes'])-1)
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)
    print(path,'tris',tris,'verts',verts,'nodes',len(nodes))
def bake(tex):
    out={k:v for k,v in tex.items() if k.endswith('_normal')}
    for m,(h,_,_,t) in MAT.items():
        if not t: continue
        a=np.array(Image.open(io.BytesIO(tex[t+'_color'])),float)/255
        l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)*lin(h)
        a=np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055); b=io.BytesIO()
        Image.fromarray((a*255).round().astype('uint8')).save(b,'PNG'); out[m+'_color']=b.getvalue()
    import glob,os
    for f in glob.glob('out/tex_*'): os.remove(f)
    for k,b in out.items(): open(f'out/tex_{k}.png','wb').write(b)
    return out
def main():
    os.makedirs('out',exist_ok=True)
    global LOD
    tex=bake(textures())
    for LOD in(0,1):
        build(); glb(f'out/moon_castle_LOD{LOD}.glb',[(p.name,{m:d[:4] for m,d in p.d.items()}) for p in parts.values()],tex)
        if LOD==0: C=list(cols)
    import trimesh; nodes=[]
    for i,c in enumerate(C):
        if c[0]=='box': 
            q=Part('t'); q.box(c[2],c[3],c[4],c[5],c[6],'x',c[7],True); v=np.array(q.d['x'][0])
        elif c[0]=='cyl': v=np.array([(c[2][0]+c[3]*cos(2*pi*j/12),c[2][1]+c[3]*sin(2*pi*j/12),z) for j in range(12) for z in(c[4],c[5])])
        else: v=c[2]
        h=trimesh.convex.convex_hull(v); P=h.triangles.reshape(-1,3); N=np.repeat(h.face_normals,3,0)
        nodes.append((f'COL_{i:02d}_{c[1]}',{'x':(P,N,np.zeros((len(P),2)),np.arange(len(P)).reshape(-1,3))}))
    glb('out/moon_castle_collision.glb',nodes)
if __name__=='__main__': main()
