from kit import *
from fruits import UP,BR,GS,LF
from fruits2 import cells,edge,dip,sn
from vegs import fronds
def D(t): return V(math.sin(t),0,math.cos(t))
def cap(a,w,L,r,h,reg=1,n=6,l=1.6,wd=.6):
    """瓜果的蒂"""
    a.tube(w(np.array([(0,L-.2,0),(0,L+h*.5,0),(h*.15,L+h,0)])),[r*1.5,r,r*.9,r*1.15],reg=reg,n=7,seg=8)
def blade(a,b,ax,d,L,wd,reg=2,st_=(.45,.35),th=.1,curl=.25,sreg=1,s0=.45,seg=8,n=10):
    i0=len(a.v)
    """带柄的叶: b 起点, ax 主方向, d 外翻方向"""
    ax=ax/np.linalg.norm(ax); m=b+ax*L*s0+d*L*curl*.12; a.tube([b,b+ax*L*s0*.5+d*L*curl*.02,m],[st_[0],st_[1],st_[1]*.7],reg=sreg,seg=7,n=6)
    a.tube([m-ax*L*.08,b+ax*L*(s0+(1-s0)*.35)+d*L*curl*.3,b+ax*L*(s0+(1-s0)*.72)+d*L*curl*.65,b+ax*L+d*L*curl*1.2],[wd*.1,wd*.85,wd,wd*.7,wd*.05],[th*.6,th,th,th*.7,th*.3],reg=reg,N=np.cross(np.cross(ax,d),ax),seg=seg,n=n); a.soft.update(range(i0,len(a.v)))
def zucchini():
    a=Asset(); L=18; w=bend(L,.12); R=Rev([(0,0),(1.3,.12),(2.05,.9),(2.25,3),(2.15,9),(1.9,14),(1.6,17),(1.35,17.9),(0,18)],lambda T,S:.018*np.cos(6*T)*sn(S),warp=w)
    def p(P,T,S): c=grad(S,[(0,'#3f7a32'),(.5,'#2f6a2c'),(1,'#3c7a34')]); k=np.cos(12*T); c=mix(c,'#5a9a44',st(.55,1,k)*.5); d,_=dots(P*V(1,.6,1),R(*fib(520,.02).T)*V(1,.6,1),.075); c=mix(c,'#8cc06a',d*.6); return gloss(c,P,R,UP+.5,.3,.7,.24,.4)
    a.rev(R,36,28,paint=p,tag='body'); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#7da24a'),(1,'#b9c97a')]),'#5f8438',st(.3,1,np.cos(U*TAU*5))*.5)); a.tube(w(np.array([(0,17.7,0),(0,18.6,0),(.1,20.2,0)])),[1.5,1.0,.85,1.05],reg=1,n=7,seg=10); a.swatch(3,[(0,'#c9a85a'),(1,'#8a6a3a')]); a.tube([(0,.1,0),(0,-.15,0)],[.6,.45],reg=3,n=3); return a,dict(lay=True,flip=True)
def wintermelon():
    a=Asset(); L=36; R=Rev(egg(10,L,p=.28),lambda T,S:.008*np.cos(8*T)*sn(S))
    def p(P,T,S): c=grad(S,[(0,'#5a8a4a'),(.5,'#4f8246'),(1,'#44753c')]); c=mix(c,'#6b9c58',st(.1,1.6,noise(P,.25,3))*.5); d,_=dots(P,R(*fib(420,.03).T),.26); c=mix(c,'#a9c78f',d*.6); c=mix(c,'#d9e6d2',st(-.2,1.5,noise(P,.16,7))*.38); return gloss(c,P,R,UP+.5,.4,.62,1.1,.28)
    a.rev(R,40,30,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,L-.3,0),(0,L+1.6,0),(.8,L+3.4,0)],[1.6,.95,.85,1.1],reg=1,n=7,seg=9); return a,dict(lay=True)
def luffa():
    a=Asset(); L=35; w=bend(L,.25); n=10; x=lambda T:abs((((T/TAU*n)%1)-.5)*2)
    R=Rev([(0,0),(.6,.2),(1.5,1.6),(2.4,5),(2.75,10),(2.6,17),(2.1,25),(1.4,31),(1.0,34.4),(0,35)],lambda T,S:-.24*(1-x(T))**.8*np.sin(PI*np.clip(S,.02,.98))**.4,warp=w)
    def p(P,T,S): c=grad(S,[(0,'#5f9440'),(.5,'#4f8a38'),(1,'#477c34')]); c=mix('#8fbf62',c,st(.05,.6,x(T))); c=mix(c,'#2c5a24',st(.80,.95,x(T))); d,_=dots(P,R(*fib(420,.03).T),.09); return mix(c,'#b9d98a',d*.45)
    a.rev(R,80,36,paint=p,tag='body'); a.swatch(1,GS); cap(a,w,L,.55,2.6); return a,dict(lay=True,flip=True)
def kabocha():
    a=Asset(); n=8; g=lambda T:abs(np.sin(n/2*T))**.7
    R=Rev([(0,1.0),(1.6,.35),(4.0,.1),(7.2,1.6),(8.6,5.0),(8.2,8.0),(6.2,10.6),(3.6,11.6),(1.8,11.2),(0,10.6)],lambda T,S:(.05*g(T)-.04)*sn(S)**.4)
    def p(P,T,S):
        c=grad(S,[(0,'#35592f'),(.5,'#2f5a30'),(1,'#3a6637')]); c=mix(c,'#24452a',(1-st(.1,.5,g(T)))*.6); z=noise(np.stack([np.cos(T)*3,np.sin(T)*3,S*5],-1),1.6,3)*.10; q=abs(((T/TAU*n+z)%1)-.5); c=mix(c,'#9db98a',(1-st(.03,.075,q))*.75*sn(S)**.5); d,_=dots(P,R(*fib(600,.05).T),.14); c=mix(c,'#7ea06c',d*.5); return gloss(c,P,R,-.6,.55,.68,.6,.3)
    a.rev(R,64,28,paint=p,tag='body'); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#c9b27a'),(1,'#b0a068')]),'#8f7f4a',st(.3,1,np.cos(U*TAU*5))*.45)); a.tube([(0,10.3,0),(0,12.0,0),(.3,14.0,0)],[2.0,1.25,1.05,1.3],reg=1,seg=10,n=8); return a,{}
def okra():
    a=Asset(); L=9; w=bend(L,.35); R=Rev([(0,0),(.1,.25),(.32,1.6),(.62,4),(.85,6.6),(.92,8.2),(.75,8.8),(0,9)],lambda T,S:.06*np.cos(5*T)*sn(S)**.5,warp=w)
    def p(P,T,S): c=grad(S,[(0,'#7aa83f'),(.5,'#6a9e3c'),(1,'#7fb04a')]); c=mix(c,'#a9cf6a',st(.6,1,np.cos(5*T))*.6); c=mix(c,'#4f842f',st(.6,1,-np.cos(5*T))*.45); return gloss(c,P,R,UP+.5,.4,.75,.09,.3)
    a.rev(R,40,26,paint=p,tag='body'); a.swatch(1,[(0,'#8fb552'),(1,'#a9c768')]); a.tube(w(np.array([(0,8.6,0),(0,9.0,0),(0,9.4,0),(.05,10.6,0)])),[.92,.98,.5,.3,.36],reg=1,n=9,seg=10); return a,dict(lay=True,flip=True)
def asparagus():
    a=Asset(); L=20; R=Rev([(0,0),(.55,.0),(.64,.1),(.62,6),(.58,12),(.62,15.5),(.68,17.3),(.5,19),(.2,19.9),(0,20)],smooth=False)
    def p(P,T,S): c=grad(S,[(0,'#e3e6c4'),(.08,'#b9d08a'),(.3,'#7fb04c'),(.75,'#6a9e44'),(1,'#6f7a58')]); return gloss(c,P,R,UP+.5,.2,.6,.08,.3)
    a.fill(2,lambda U,Vv:mix(grad(Vv,[(0,'#7fae4c'),(.6,'#6f8f50'),(1,'#7a6a8a')]),'#4a6e34',st(.7,1,abs(U-.5)*2)*.5)); a.swatch(1,GS)
    for k,(dx,dz,sh) in enumerate(((0,0,0),(.1,1.35,.5),(1.15,.68,-.4))):
        xf=lambda v,dx=dx,dz=dz,sh=sh:v+V(dx,sh,dz); a.rev(R,14,18,paint=p if k==0 else None,xf=xf,tag='body' if k==0 else None)
        for y,n,l,r in((4,1,1.0,.6),(7.2,1,1.0,.6),(10.2,1,1.0,.57),(13,2,1.1,.6),(14.8,3,1.2,.62),(16.2,4,1.3,.66),(17.4,4,1.3,.62),(18.4,4,1.2,.45),(19.1,3,.9,.25)):
            for i in range(n): d=D(i*TAU/n+y*1.9); a.tube([xf(d*r*.82+V(0,y,0)),xf(d*(r+.07)+V(0,y+l*.45,0)),xf(d*r*.85+V(0,y+l,0))],[.22,.30,.03],[.05,.06,.02],reg=2,N=d,seg=6,n=5)
    return a,dict(lay=True)
def celery():
    a=Asset(); r=np.random.default_rng(3); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#eef0d2'),(.25,'#cfe0a0'),(1,'#a3c768')]),'#8fb552',st(.35,1,np.cos(U*TAU*8))*.45)); a.fill(2,leafpaint('#3a7a30','#55983e','#8fc25a',5)); 0
    for ring,(n,rad,h,w) in enumerate(((4,1.0,30,1.0),(6,2.3,34,1.45),(8,3.5,33,1.75))):
        for i in range(n):
            t=i*TAU/n+ring*.5; d=D(t); u=np.cross(V(0,1,0),d); hh=h*r.uniform(.92,1.05); op=ring*.9
            def fn(U,Vv): x=(U-.5)*2; ww=w*np.interp(Vv,[0,.1,.3,1],[1.0,1.05,.85,.5]); y=hh*Vv; rr=rad*np.interp(Vv,[0,.12,1],[.75,1.0,1.0])+op*Vv**1.6; return (d*(rr-.45*ww*x**2)[...,None]+u*(ww*x)[...,None]+V(0,1,0)*y[...,None])
            a.sheet(fn,7,10,.45,reg=1); top=d*(rad+op)+V(0,hh-.5,0)
            for q,l in((0,13),(-.9,9.5),(.9,9.5)): ax=V(0,1,0)+d*(.12+.1*ring)+u*q*.55; ax/=np.linalg.norm(ax); blade(a,top,ax,d+u*q*.4,l*r.uniform(.9,1.1),2.5,st_=(.32,.2),s0=.45,curl=.22,th=.08,seg=6,n=6)
    a.tube([(0,-.8,0),(0,.9,0)],[2.4,3.4,3.7],reg=1,seg=14,n=4); return a,{}
def spinach():
    a=Asset(); r=np.random.default_rng(5); a.swatch(1,[(0,'#d98a9a'),(.12,'#b9d08a'),(1,'#7fae4c')]); a.fill(2,leafpaint('#1f5a2a','#2f7a35','#6fae4c',5)); a.swatch(3,[(0,'#e9b9bc'),(1,'#c9788a')])
    for i in range(12):
        t=i*TAU/12*2.4; ring=i//4; e=.16+.22*ring; d=D(t); ax=V(0,math.cos(e),0)+d*math.sin(e); blade(a,d*.35+V(0,.6,0),ax,d,(22-2.2*ring)*r.uniform(.92,1.04),3.8-.3*ring,st_=(.36,.28),s0=.5,curl=.12+.08*ring,th=.1,n=10)
    a.tube([(0,1.0,0),(0,-.6,0),(.1,-2.4,0)],[.75,.6,.12],reg=3,seg=9,n=6); return a,{}
def lettuce():
    a=Asset(); r=np.random.default_rng(4); k=0
    def lp(U,Vv): x=abs(U-.5)*2; c=grad(Vv,[(0,'#e9f0c4'),(.35,'#bcdc7a'),(.75,'#8fc750'),(1,'#7cbb42')]); rib=1-st(.05*(1.2-Vv),.05*(1.2-Vv)+.07,x); c=mix(c,'#eef5d0',rib*.9); vn=abs(((Vv*7-x*2)%1)-.5); c=mix(c,'#d6eca0',(1-st(.03,.09,vn))*.55); return mix(c,'#5f9f34',st(.8,1,np.maximum(x,Vv))*.35)
    a.fill(2,lp)
    for n,L,op,w in((4,12.5,.05,4.6),(5,14.5,.20,5.6),(6,16,.42,6.6),(7,16,.72,7.2)):
        for i in range(n):
            t=i*TAU/n+k*.6; k+=1; d=D(t); u=np.cross(V(0,1,0),d); l=L*r.uniform(.94,1.04); ph=r.uniform(0,6)
            def fn(U,Vv):
                x=(U-.5)*2; ww=w*np.interp(Vv,[0,.15,.5,.8,1],[.40,.62,.92,1.0,.72]); a_=op*Vv**.8; ruf=.65*np.sin(7*x+9*Vv+ph)*np.maximum(abs(x),Vv)**4*(Vv**.6); y=l*Vv*np.cos(a_)*(1-.10*x**2); rr=1.2+l*Vv*np.sin(a_)*.95+(1.6+3.4*op)*np.sin(PI*np.clip(Vv,0,1))**.7; return d*(rr-.10*ww*x**2*1.6+ruf)[...,None]+u*(ww*x)[...,None]+V(0,1,0)*(y+ruf*.5)[...,None]
            a.sheet(fn,13,10,.14,reg=2)
    a.swatch(1,[(0,'#cfd3a0'),(1,'#eef2cf')]); a.tube([(0,-.9,0),(0,1.2,0)],[1.3,1.5,1.4],reg=1,seg=12,n=4); return a,{}
def bokchoy():
    a=Asset(); r=np.random.default_rng(4); k=0
    def lp(U,Vv): x=abs(U-.5)*2; g=grad(Vv,[(0,'#5f9f42'),(.6,'#3f8a36'),(1,'#357a30')]); vn=abs(((Vv*9-x*1.8)%1)-.5); g=mix(g,'#8fc25a',(1-st(.03,.09,vn))*.5); st_=grad(Vv,[(0,'#f0f3d8'),(.45,'#d5e6ac'),(1,'#a9cf7a')]); rib=np.interp(Vv,[0,.42,.52,1],[2,2,.30,.05]); return mix(g,st_,1-st(rib,rib+.08,x))
    a.fill(2,lp)
    for n,rad,L,op in((3,1.5,15.5,.4),(4,2.5,17.5,1.6),(5,3.4,18,3.4)):
        for i in range(n):
            t=i*TAU/n+k*.55; k+=1; d=D(t); u=np.cross(V(0,1,0),d); l=L*r.uniform(.95,1.03); ph=r.uniform(0,6)
            def fn(U,Vv): x=(U-.5)*2; ww=np.interp(Vv,[0,.08,.2,.42,.55,.75,.92,1],[1.3,2.0,2.1,1.0,1.9,3.0,2.3,.5])*(.75+.09*rad); rr=rad*np.interp(Vv,[0,.1,.25,.45,1],[.65,1.05,1.05,.72,.9])+op*st(.4,1.05,Vv)*1.3; cup=np.interp(Vv,[0,.25,.45,.7,1],[.42,.42,.35,.12,.05]); return d*(rr-cup*ww*x**2+.12*np.sin(6*x+7*Vv+ph)*st(.5,.8,Vv))[...,None]+u*(ww*x)[...,None]+V(0,1,0)*(l*Vv)[...,None]
            a.sheet(fn,11,16,.32,reg=2)
    a.swatch(1,[(0,'#d9dcb4'),(1,'#f0f3d8')]); a.tube([(0,-.4,0),(0,1.0,0)],[1.7,2.3,2.5],reg=1,seg=12,n=4); return a,{}
def cauliflower():
    a=Asset(); r=np.random.default_rng(5); R=Rev(egg(1,2),lambda T,S:.07*noise(np.stack([np.sin(T)*sn(S),np.cos(PI*S),np.cos(T)*sn(S)],-1),7,2))
    def p(P,T,S): c=grad(S,[(0,'#d9cfa8'),(.5,'#f3ecd2'),(1,'#fbf6e4')]); d,_=dots(P,R(*fib(420,.01).T),.05,.5); c=mix(c,'#fffdf4',d*.7); return mix(c,'#cfc090',st(.5,1.8,-noise(P,7,2))*.45)
    C=[(0,11.8,0,2.9)]+[(3.3*math.sin(i*TAU/6),11.0,3.3*math.cos(i*TAU/6),2.6) for i in range(6)]+[(5.6*math.sin(i*TAU/11+.3),8.9+.4*(i%2),5.6*math.cos(i*TAU/11+.3),2.3) for i in range(11)]
    for i,(x,y,z,q) in enumerate(C): an=r.uniform(0,TAU);c,s=math.cos(an),math.sin(an); a.rev(R,16,11,paint=p if i==0 else None,xf=lambda v:(v-V(0,1,0))@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T*q*V(1,.85,1)+V(x,y,z))
    a.info['head']=V(16,0,16); a.swatch(1,[(0,'#dfe6b4'),(1,'#eef0cf')]); a.tube([(0,0,0),(0,4,0),(0,9,0)],[2.4,2.6,4.6],reg=1,seg=14,n=7)
    def lp(U,Vv): x=abs(U-.5)*2; c=grad(Vv,[(0,'#cfe0a0'),(.35,'#94bf62'),(1,'#5f9a44')]); rib=1-st(.20*(1.15-Vv),.20*(1.15-Vv)+.07,x); vn=abs(((Vv*7-x*1.6)%1)-.5); c=mix(c,'#d6e8b0',(1-st(.03,.09,vn))*.6); return mix(c,'#eaf2cc',rib*.9)
    a.fill(2,lp)
    for i in range(9):
        t=i*TAU/9+.2; d=D(t); u=np.cross(V(0,1,0),d); l=12.5*r.uniform(.9,1.08); rad=7.7+.45*(i%2); ph=r.uniform(0,6)
        def fn(U,Vv): x=(U-.5)*2; ww=3.9*np.interp(Vv,[0,.2,.6,.9,1],[.45,.75,1,.8,.35]); rr=rad*np.interp(Vv,[0,.2,.5,.8,1],[.36,.72,1.0,1.08,1.18])+.3*x; T=x*ww/rad; rr=rr+.22*np.sin(8*x+6*Vv+ph)*st(.5,1,np.maximum(abs(x),Vv)); return d*(rr*np.cos(T))[...,None]+u*(rr*np.sin(T))[...,None]+V(0,1,0)*(.6+l*Vv*(1-.08*x**2))[...,None]
        a.sheet(fn,11,13,.26,reg=2)
    return a,{}
def brussels():
    a=Asset(); RR=1.6; c0=V(0,RR*1.05,0)
    def lp(U,Vv): x=(U-.5)*2; c=grad(Vv,[(0,'#dcebb0'),(.35,'#a3cc6c'),(1,'#79b24c')]); m=1-st(.03,.10,abs(x)/(1.2-Vv)); 
    def lp(U,Vv):
        x=(U-.5)*2; c=grad(Vv,[(0,'#dcebb0'),(.35,'#a3cc6c'),(1,'#79b24c')]); m=1-st(.03,.11,abs(x)/(1.2-Vv))
        for q in(.2,.42,.62): m=np.maximum(m,(1-st(.008,.028,abs(Vv-(q+abs(x)*.4))))*(1-st(.75,.95,abs(x)))*.7)
        return mix(mix(c,'#eaf5cc',m*.8),'#5f9a3c',st(.88,1,np.maximum(abs(x),Vv))*.4)
    a.fill(2,lp); a.rev(Rev(egg(RR*.96,RR*2.06)),20,14,paint=lambda P,T,S:grad(S,[(0,'#c9e09a'),(1,'#a3cc6c')]),tag='core'); r=np.random.default_rng(6)
    for t0,rad,span,top in((0,1.0,2.5,1.12),(2.1,1.015,2.5,1.1),(4.2,1.03,2.5,1.07),(1.0,1.05,2.3,.95),(3.1,1.065,2.3,.93),(5.2,1.08,2.3,.92),(.2,1.10,2.0,.66),(2.6,1.11,2.0,.62)):
        def fn(U,Vv): x=(U-.5)*2; p0=PI*.98-Vv*PI*top*.86*(1-.12*x**2); T=t0+x*span/2*np.sin(PI*(.05+.80*Vv))**.7; q=RR*rad*(1+.02*x*0+.05*st(.85,1,Vv)); s=np.sin(p0); return c0+np.stack([q*s*np.sin(T),q*np.cos(p0)*1.06,q*s*np.cos(T)],-1)
        a.sheet(fn,11,11,.05,reg=2)
    a.swatch(1,[(0,'#e3dcb4'),(1,'#d5e3a9')]); a.tube([(0,-.35,0),(0,.35,0)],[.5,.52,.6],reg=1,seg=10,n=4); return a,{}
def artichoke():
    a=Asset(); H=9.4; R=Rev(egg(3.9,H,a=.9,b=1.05)); a.rev(R,24,18,paint=lambda P,T,S:grad(S,[(0,'#6b8a4a'),(1,'#7a9a55')]),tag='core'); a.fill(2,lambda U,Vv:mix(mix(grad(Vv,[(0,'#8aa65c'),(.5,'#7d9f55'),(.85,'#6f8a4c'),(1,'#7a5a6a')]),'#a9c27a',(1-st(.1,.4,abs(U-.5)*2))*.35),'#54703a',st(.72,1,abs(U-.5)*2)*.6)); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#b9c98a'),(1,'#8fa85f')]),'#7a934c',st(.3,1,np.cos(U*TAU*7))*.4)); a.info['body']=V(9,10.5,9)
    for k,(s,n,l,w) in enumerate(((.10,7,2.7,1.15),(.22,8,3.0,1.3),(.35,9,3.2,1.35),(.48,9,3.3,1.3),(.61,8,3.3,1.2),(.74,7,3.1,1.05),(.86,5,2.7,.9),(.95,3,2.1,.7))):
        for i in range(n):
            t=i*TAU/n+k*.41; b=R(np.array(t),np.array(s)); b2=R(np.array(t),np.array(min(s+.03,1.))); d=D(t); up=b2-b; up/=np.linalg.norm(up)+1e-9; up=up*.75+V(0,.45,0); up/=np.linalg.norm(up); o=np.cross(np.cross(up,d),up); o/=np.linalg.norm(o)
            a.tube([b-o*.35-up*.5,b+up*l*.35+o*.30,b+up*l*.7+o*.34,b+up*l+o*.12],[w*.8,w,w*.8,w*.42,.05],[.22,.24,.2,.13,.04],reg=2,N=o,seg=8,n=8)
    a.tube([(0,-3.6,0),(0,-1.5,0),(0,.6,0)],[1.1,1.05,1.6],reg=1,seg=12,n=6); return a,{}
def topleaves(a,y0,n,L,wd,rad,e0=.2,e1=.35,st_=(.3,.22),s0=.5,seed=1,curl=.18,th=.1):
    r=np.random.default_rng(seed)
    for i in range(n): d=D(i*TAU/n+r.uniform(-.2,.2)); e=r.uniform(e0,e0+e1); ax=V(0,math.cos(e),0)+d*math.sin(e); blade(a,V(0,y0,0)+d*rad,ax,d,L*r.uniform(.85,1.05),wd,st_=st_,s0=s0,curl=curl,th=th)
def beetroot():
    a=Asset(); R=Rev([(0,-6.5),(.12,-6),(.22,-3.5),(.6,-1.2),(1.8,.0),(3.2,1.6),(3.5,3.3),(2.9,5.2),(1.6,6.2),(.9,6.6),(0,6.6)])
    def p(P,T,S): c=grad(S,[(0,'#5a1a34'),(.4,'#7a1f40'),(.75,'#8a2448'),(1,'#9a4058')]); k=np.sin(P[...,1]*3.2+np.sin(T*2)*.8); c=mix(c,'#5a1430',st(.75,1.1,k+.3*noise(P,1,3))*.45); c=mix(c,'#b5607a',st(.4,1.6,noise(P,.9,6))*.3); return gloss(c,P,R,-.7,.64,.72,.4,.35)
    a.rev(R,32,30,paint=p,tag='body'); a.swatch(1,[(0,'#9a1f48'),(1,'#c03a62')]); a.fill(2,lambda U,Vv:mix(leafpaint('#2f6230','#3f7d38','#7fb052',6)(U,Vv),'#b03058',(1-st(.05,.14,abs(U-.5)*2))*.9)); topleaves(a,6.2,7,15,2.3,.55,.12,.32,(.38,.3),.5,2); return a,{}
def radish():
    a=Asset(); R=Rev([(0,-2.6),(.04,-2.3),(.08,-1.2),(.25,-.35),(.75,.2),(1.1,1.0),(1.08,1.5),(.75,2.05),(.35,2.25),(0,2.25)])
    def p(P,T,S): c=grad(S,[(0,'#f3e9e2'),(.38,'#fbf0ec'),(.52,'#e2537a'),(.62,'#d42a56'),(.92,'#d83058'),(1,'#b9a45a')]); return gloss(c,P,R,-.7,.72,.79,.14,.7)
    a.rev(R,28,28,paint=p,tag='body'); a.swatch(1,[(0,'#c9d98c'),(1,'#7fb04a')]); a.fill(2,LF); topleaves(a,2.15,6,7.5,1.05,.18,.12,.4,(.13,.1),.42,3,th=.05); return a,{}
def taro():
    a=Asset(); W=lambda P:P*(1+.04*noise(P,.5,3)[...,None]); R=Rev([(0,.1),(.9,.0),(2.2,.7),(3.0,2.6),(2.8,4.8),(1.9,6.8),(1.1,7.7),(.7,8.1),(0,8.1)],warp=lambda P:W(P-V(0,4,0))+V(0,4,0))
    def p(P,T,S): c=grad(S,[(0,'#6b4a30'),(.6,'#7d5738'),(.92,'#8a6444'),(1,'#d9a9a0')]); y=P[...,1]*1.7+.25*noise(P,.9,4); c=mix(c,'#4a3020',(1-st(.05,.16,abs((y%1)-.5)))*.75); k=noise(np.stack([np.cos(T)*14,np.sin(T)*14,P[...,1]*.9],-1),1.7,8); return mix(c,'#a9835a',st(.5,1.5,k)*.55)
    a.rev(R,32,26,paint=p,tag='body'); a.swatch(1,[(0,'#5a3c26'),(1,'#8a6444')]); a.swatch(3,[(0,'#d9a9a0'),(1,'#c9c08a')]); r=np.random.default_rng(2); a.tube([(0,8.0,0),(0,8.7,0),(0,9.2,0)],[.6,.5,.12],reg=3,n=5)
    for i in range(34): t=r.uniform(0,TAU);s=r.uniform(.08,.9); b=R(np.array(t),np.array(s)); n=b-V(0,4,0);n/=np.linalg.norm(n); a.tube([b-n*.05,b+n*.22-V(0,.12,0),b+n*.3-V(0,.45,0)],[.04,.03,.012],reg=1,N=np.cross(n,V(.1,1,0)),seg=4,n=3)
    return a,dict(lay=True)
def yam():
    a=Asset(); L=60; w=lambda P:P+np.stack([.8*np.sin(P[...,1]*.11),0*P[...,1],.6*np.sin(P[...,1]*.09+1)],-1); R=Rev([(0,0),(1.3,.3),(2.2,2),(2.5,8),(2.45,20),(2.35,36),(2.0,50),(1.2,57),(.7,59.6),(0,60)],lambda T,S:.02*np.sin(S*60+2*np.sin(T)),warp=w); pts=R(*fib(420,.03).T)
    def p(P,T,S): c=grad(S,[(0,'#c4a272'),(.5,'#cdae80'),(1,'#a8855a')]); c=mix(c,'#b08c5c',st(.2,1.6,noise(P*V(1,.4,1),.8,4))*.5); d,_=dots(P,pts,.13); return mix(c,'#7d5c38',d*.75)
    a.rev(R,24,44,paint=p,tag='body'); a.swatch(1,[(0,'#8a6844'),(1,'#a98a60')]); r=np.random.default_rng(1)
    for q in pts[r.choice(len(pts),120,False)]:
        ax=w(np.array([[0,np.clip(q[1],1,59),0]]))[0]; n=q-ax; n/=np.linalg.norm(n)+1e-9; a.tube([q-n*.08,q+n*.5+V(0,r.uniform(-.3,.3),0),q+n*r.uniform(.8,1.3)+V(0,r.uniform(-.6,.6),0)],[.06,.045,.015],reg=1,N=V(.1,1,.2),seg=4,n=3)
    a.swatch(3,[(0,'#f6f1e2'),(1,'#d9cdb0')]); return a,dict(lay=True)
def bambooshoot():
    a=Asset(); H=22; prof=lambda y:np.interp(y,[0,.05,.25,.6,.85,1],[3.6,3.95,3.7,2.4,1.1,.12])
    R=Rev([(0,0),(3.3,.0),(3.75,.8),(3.6,5),(2.7,12),(1.4,18),(.3,21.5),(0,22)],smooth=False); a.rev(R,24,22,paint=lambda P,T,S:grad(S,[(0,'#f0e6c4'),(.18,'#e6d6a4'),(.3,'#a98a50'),(1,'#7a6a34')]),tag='body')
    def lp(U,Vv): x=abs(U-.5)*2; c=grad(Vv,[(0,'#e0cf98'),(.25,'#b3934f'),(.7,'#8a6a34'),(1,'#5f6a2c')]); c=mix(c,'#5f4522',st(.55,1,np.cos((U-.5)*TAU*9))*.5); return mix(c,'#d9c488',st(.86,1,x)*.6)
    a.fill(2,lp); a.swatch(1,GS); k=0
    for y0,l in((.6,9),(1.6,10.5),(3.2,10.5),(5.2,10.5),(7.4,10),(9.6,9.5),(11.8,8.6),(13.8,7.6),(15.6,6.2)):
        t0=k*2.45; k+=1
        def fn(U,Vv): x=(U-.5)*2; y=y0+l*Vv*(1-.28*abs(x)**1.6); q=prof(y/H)+.12+.12*x+.32*st(.75,1.05,Vv)*(1-abs(x)); T=t0+x*2.2*np.interp(Vv,[0,.5,.85,1],[1,.82,.45,.04]); return np.stack([q*np.sin(T),y,q*np.cos(T)],-1)
        a.sheet(fn,15,10,.12,reg=2)
        tip=V(math.sin(t0),0,math.cos(t0))*(prof((y0+l)/H)+.4)+V(0,y0+l-.1,0); a.tube([tip-V(0,.5,0)-D(t0)*.1,tip+D(t0)*.12+V(0,.3,0),tip+D(t0)*.35+V(0,.9,0)],[.2,.17,.02],[.05,.05,.02],reg=1,N=D(t0)-V(0,.8,0),seg=6,n=4)
    return a,{}
def scallion():
    a=Asset(); H=26; R=Rev([(0,-.1),(1.0,.0),(1.35,.5),(1.3,1.6),(1.15,4),(1.15,16),(1.25,24),(1.3,26)],smooth=False)
    def p(P,T,S): c=grad(S,[(0,'#efe9d2'),(.2,'#fbfaf0'),(.6,'#f6f8e6'),(.85,'#d5e6ae'),(1,'#a3cb74')]); k=np.cos(22*T); c=mix(c,'#d3d9b4',st(.6,1,k)*.45); return gloss(c,P,R,UP+.5,.3,.75,.14,.5)
    a.rev(R,18,22,paint=p,tag='body'); a.fill(2,lambda U,Vv:mix(grad(Vv,[(0,'#a9cf7a'),(.2,'#6fae50'),(1,'#3f8a3c')]),'#2f7433',st(.5,1,np.cos(U*TAU*6))*.35)); a.swatch(1,[(0,'#efe6c8'),(1,'#cdb98a')]); r=np.random.default_rng(3)
    for i,(q,l) in enumerate(((-.75,30),(-.35,34),(.05,36),(.45,33),(.85,28))): e=q*.42; d=V(math.sin(e),math.cos(e),.05*(-1)**i); b=V(q*.55,24.5,.25*(-1)**i); a.tube([b,b+d*l*.35,b+d*l*.75+V(q*1.2,0,0),b+d*l+V(q*3.2,-1.0,0)],[.75,.95,.85,.55,.06],[.6,.6,.45,.3,.04],reg=2,N=(0,.05,1),seg=8,n=12)
    for i in range(22): t=i*TAU/22; d=D(t); a.tube([d*.4+V(0,.1,0),d*(.8+r.uniform(0,.4))-V(0,1.0,0),d*(1.0+r.uniform(0,1.1))-V(0,2.2+r.uniform(0,1.2),0)],[.06,.05,.02],reg=1,N=d+V(0,.3,0),seg=4,n=5)
    return a,dict(lay=True)
def shallot():
    a=Asset(); R=Rev([(0,.12),(.35,.05),(1.0,.45),(1.65,1.5),(1.7,2.3),(1.2,3.5),(.6,4.3),(.3,5.0),(.22,5.4),(0,5.4)],lambda T,S:.02*np.cos(7*T)*sn(S))
    def p(P,T,S): c=grad(S,[(0,'#a8506a'),(.35,'#b0587a'),(.7,'#b8655f'),(.9,'#b98048'),(1,'#a8793f')]); k=np.cos(15*T+1.2*np.sin(S*3+T)); c=mix(c,'#84304f',st(.55,1.05,k)*.5); c=mix(c,'#dba0b0',st(.5,1.05,-k)*.4); return gloss(c,P,R,-.7,.45,.56,.2,.5)
    a.rev(R,32,26,paint=p,tag='body'); a.rev(R,32,26,xf=lambda v:v@np.array([[.96,-.28,0],[.28,.96,0],[0,0,1]]).T*.86+V(2.9,-.05,.5)); a.swatch(1,[(0,'#d8c49a'),(1,'#a68a5a')])
    for i in range(10): t=i*TAU/10; d=D(t); a.tube([d*.12+V(0,.15,0),d*.4+V(0,-.05,0)],[.04,.015],reg=1,N=(0,1,.1),seg=4,n=3)
    return a,{}
def pod(a,L,r,ang,paint,disp=None,xf=None,flat=1.,seg=18,rings=26,tag=None,ends=.35):
    w=bend(L,ang); R=Rev([(0,0),(r*.25,L*.02),(r*.85,L*.09),(r,L*.25),(r,L*.7),(r*.85,L*.9),(r*.35,L*.985),(0,L)],disp,warp=lambda P:w(P*V(1,1,flat))); a.rev(R,seg,rings,paint=paint(R) if paint else None,xf=xf,tag=tag)
    for y0,y1,q in((0,-L*.06,.12),(L,L*1.05,.2)): 
        P=w(np.array([(0,y0+(.03*L if y0==0 else -.03*L),0),(0,(y0+y1)/2,0),(0,y1,0)])); P=xf(P) if xf else P; a.tube(P,[r*.45,r*q*1.4,r*q],reg=1,n=4,seg=6)
def greenbean():
    a=Asset(); a.swatch(1,GS); L=13.5
    def pt(R):
        def p(P,T,S): c=grad(S,[(0,'#6fa83c'),(.5,'#5f9f38'),(1,'#7ab048')]); c=mix(c,'#86bf52',st(.2,1.5,np.cos(S*TAU*7+PI))*.4); c=mix(c,'#4a842c',dip(P,T,0,.12)*.5); return gloss(c,P,R,UP+.5,.3,.7,.07,.4)
        return p
    di=lambda T,S:.07*np.cos(S*TAU*7+PI)*st(.08,.2,S)*(1-st(.82,.94,S))
    for i,(dx,dz,sh,an) in enumerate(((0,0,0,.5),(0,1.1,.7,.35),(.55,.5,-.6,.42))): pod(a,L,.44,an,pt if i==0 else None,di,(lambda v,dx=dx,dz=dz,sh=sh:v+V(-dx,sh,dz)),flat=.85,tag='body' if i==0 else None)
    return a,dict(lay=True,flip=True)
def pea():
    a=Asset(); L=8.5; a.swatch(1,GS); a.fill(2,lambda U,Vv:mix(grad(Vv,[(0,'#6fae42'),(.5,'#86c052'),(1,'#6fae42')]),'#b9dd86',(1-st(0,.75,abs(U-.5)*2))*.6))
    wd=lambda Vv:np.sin(PI*np.clip(Vv,.0,1))**.45
    for sg in(-1,1):
        def fn(U,Vv): w_=wd(Vv); th=(U*1.55)*1.0; y=L*Vv; x=.78*w_*np.sin(th)*sg*1.0; z=-.62*w_*np.cos(th)*1.0+.0; op=.18*w_*U**2*sg; return np.stack([-z+.45*(Vv-.5)**2*2,y,x+op],-1)
        a.sheet(fn,8,22,.09,reg=2)
    R=Rev(egg(.42,.84)); f=True
    def p(P,T,S): return gloss(grad(S,[(0,'#6fa83a'),(.5,'#8cc64e'),(1,'#a3d466')]),P,R,UP+.4,.5,.6,.07,.7)
    for i in range(8): y=1.1+i*.90; k=1-.30*abs(i-3.5)/3.5; a.rev(R,14,10,paint=p if f else None,xf=lambda v:(v-V(0,.42,0))*k+V(.02+.45*((y/L)-.5)**2*2,y,0),tag='pea' if f else None); f=False
    a.tube([(-.05,L-.15,0),(0,L+.35,0),(.1,L+1.0,0)],[.2,.1,.12],reg=1,n=5,seg=6); a.info['body']=V(1.6,8.5,1.5)
    for i in range(4): t=i*TAU/4; leaf(a,(-.02,L+.05,0),(math.sin(t),-.2,math.cos(t)),.7,.16,reg=1,up=.1,droop=.3,th=.04,n=4,seg=5)
    return a,dict(lay=True,tilt=0)
def edamame():
    a=Asset(); a.swatch(1,GS); L=6; bp=lambda S:np.maximum.reduce([np.exp(-((S-q)/.085)**2) for q in(.26,.5,.74)])
    def pt(R):
        def p(P,T,S): c=grad(S,[(0,'#7fae48'),(.5,'#8cba50'),(1,'#7fae48')]); c=mix(c,'#a9d070',bp(S)*.55); d,_=dots(P*V(1,1,1),R(*fib(420,.03).T),.028); c=mix(c,'#d9e8a9',d*.75); return mix(c,'#5f8f34',(dip(P,T,PI/2,.09)+dip(P,T,-PI/2,.09))*.5)
        return p
    di=lambda T,S:.42*bp(S)-.12
    for i,(dx,dz,sh,an) in enumerate(((0,0,0,.5),(0,1.75,.8,.3))): pod(a,L,.72,an,pt if i==0 else None,di,(lambda v,dx=dx,dz=dz,sh=sh:v+V(-dx,sh,dz)),flat=.8,seg=22,rings=34,tag='body' if i==0 else None)
    return a,dict(lay=True,flip=True)
def jalapeno():
    a=Asset(); L=7.5; w=bend(L,.25); R=Rev([(0,0),(.4,.12),(.9,.9),(1.3,2.8),(1.42,5),(1.35,6.6),(.95,7.4),(0,7.4)],lambda T,S:.03*np.cos(3*T)*sn(S),warp=w)
    def p(P,T,S): c=grad(S,[(0,'#3f7a2c'),(.5,'#357030'),(1,'#4a8a38')]); c=mix(c,'#5a9a40',st(.3,1.6,noise(P,.9,3))*.4); return gloss(c,P,R,UP+.5,.3,.7,.17,.6)
    a.rev(R,28,24,paint=p,tag='body'); a.swatch(1,GS); a.tube(w(np.array([(0,7.25,0),(0,7.6,0),(0,7.95,0),(.15,9.4,0)])),[1.0,.9,.4,.26,.34],reg=1,n=10,seg=10); return a,dict(lay=True,flip=True)
def chayote():
    a=Asset(); L=13; R=Rev([(0,.35),(1.0,.05),(2.6,.5),(4.0,2.4),(4.25,4.6),(3.5,7.4),(2.5,10),(1.8,12),(1.0,12.9),(0,12.9)],lambda T,S:-.09*(1-st(0,.45,abs(np.sin(2.5*T))))*sn(S)**.6)
    def p(P,T,S): c=grad(S,[(0,'#9cc45c'),(.5,'#aad06a'),(1,'#94bd56')]); c=mix(c,'#7da544',(1-st(0,.35,abs(np.sin(2.5*T))))*.6*sn(S)); d,_=dots(P,R(*fib(130,.04).T),.08); c=mix(c,'#d3e8a0',d*.6); return gloss(c,P,R,UP+.5,.4,.55,.42,.4)
    a.rev(R,50,28,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,12.7,0),(0,13.6,0)],[.42,.28,.33],reg=1,n=4); return a,dict(lay=True)
def kohlrabi():
    a=Asset(); R=Rev([(0,-.2),(.9,-.1),(1.4,.4),(2.8,1.2),(4.0,3.2),(3.9,4.9),(2.7,6.6),(1.4,7.2),(0,7.3)])
    def p(P,T,S): c=grad(S,[(0,'#d3dca0'),(.4,'#b9d68a'),(1,'#a3c872')]); k=np.cos(9*T+np.sin(S*4)); c=mix(c,'#d9ebb4',st(.5,1,k)*.45); return gloss(c,P,R,-.7,.5,.6,.45,.45)
    a.rev(R,34,24,paint=p,tag='body'); a.swatch(1,[(0,'#c9e09a'),(1,'#94bd5c')]); a.fill(2,leafpaint('#2f6b3a','#458a48','#94c47a',5)); r=np.random.default_rng(2)
    for i in range(9):
        s=(.52,.66,.8)[i%3]; t=i*TAU/9*4; b=R(np.array(t),np.array(s)); d=D(t); e=.75-.25*(i%3); ax=V(0,math.cos(e),0)+d*math.sin(e); a.tube([b-d*.2,b+d*.12+V(0,.1,0)],[.8,.5],[.35,.25],reg=1,N=V(0,1,0)+d*.2,seg=8,n=3); blade(a,b,ax,d,13*r.uniform(.85,1.05),1.7,st_=(.34,.24),s0=.55,curl=.16)
    topleaves(a,7.1,3,8,1.2,.3,.05,.2,(.26,.18),.45,4); return a,{}
def buttonmushroom():
    a=Asset(); R=Rev([(0,1.75),(.6,1.75),(1.25,1.6),(1.75,1.55),(2.0,1.95),(1.9,2.7),(1.3,3.45),(0,3.8)])
    def p(P,T,S): c=grad(S,[(0,'#cdb79a'),(.30,'#d9c7ac'),(.42,'#f3ece0'),(1,'#fbf7ef')]); c=mix(c,'#b39a7a',(1-st(.30,.38,S))*st(.2,1,np.cos(46*T))*.55); c=mix(c,'#e3d5bf',st(.4,1.6,noise(P,1.2,3))*.45*st(.42,.55,S)); return gloss(c,P,R,-.7,.68,.78,.22,.6)
    a.rev(R,32,26,paint=p,tag='body'); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#d9c7a8'),(.3,'#f6f0e4'),(1,'#efe6d6')]),'#d6c7ae',st(.5,1,np.cos(U*26))*.3)); a.tube([(0,0,0),(0,.9,0),(0,1.95,0)],[.95,.85,.95],reg=1,seg=12,n=7); return a,{}
def kingoyster():
    a=Asset(); L=15; w=bend(L,.12); R=Rev([(0,0),(1.0,.05),(1.75,.8),(2.05,3.2),(1.95,7),(1.6,11),(1.7,13),(2.3,14.0)],smooth=False,warp=w)
    def p(P,T,S): c=grad(S,[(0,'#d9cdb4'),(.12,'#f3ecdc'),(1,'#f8f3e8')]); k=noise(np.stack([np.cos(T)*6,np.sin(T)*6,S*2],-1),1.6,3); c=mix(c,'#ddd0b8',st(.3,1.5,k)*.55); return gloss(c,P,R,UP+.5,.3,.6,.22,.5)
    a.rev(R,26,22,paint=p,tag='stem'); C=Rev([(0,13.9),(1.6,14.0),(2.4,13.95),(2.75,14.2),(2.6,14.75),(1.7,15.2),(0,15.3)],warp=w); a.info['body']=V(4.1,15,4.1)
    a.rev(C,28,18,reg=2,paint=lambda P,T,S:mix(grad(S,[(0,'#e9dcc4'),(.42,'#e0cfae'),(.55,'#a98a66'),(1,'#8f7050')]),'#c9ab84',st(.3,1.5,noise(P,1.4,4))*.5*st(.5,.6,S))); return a,dict(lay=True,flip=True)
def enoki():
    a=Asset(); r=np.random.default_rng(7); H=13; R=Rev(egg(.42,.55,p=.42)); f=True; a.swatch(1,[(0,'#d9c08a'),(.2,'#f3ead0'),(1,'#fbf7ea')]); 
    def p(P,T,S): return gloss(grad(S,[(0,'#e3d3ac'),(.5,'#f8f1dc'),(1,'#fffbee')]),P,R,-.7,.6,.7,.07,.6)
    for i in range(46):
        q=math.sqrt((i+.5)/46); t=i*2.39996; d=D(t); b=d*q*1.6; h=H*(1-.22*q**2)*r.uniform(.86,1.0); top=d*q*(2.4+.7*r.uniform(0,1))+V(0,h,0); a.tube([b+V(0,.4,0),b*1.02+V(0,h*.45,0),top],[.15,.12,.12],reg=1,seg=5,n=5,N=(.3,.1,1)); s=r.uniform(.75,1.2); a.rev(R,9,6,paint=p if f else None,xf=lambda v:v*s+top-V(0,.12,0)); f=False
    a.swatch(3,[(0,'#b9975c'),(1,'#e6d3a4')]); a.tube([(0,0,0),(0,1.0,0),(0,2.2,0)],[1.7,1.95,1.75],reg=3,seg=14,n=5); a.info['body']=V(0,13,0); return a,{}
def waterchestnut():
    a=Asset(); R=Rev([(0,.12),(.6,.0),(1.5,.35),(2.0,1.15),(1.75,1.95),(.9,2.4),(0,2.45)])
    def p(P,T,S): c=grad(S,[(0,'#3f241a'),(.5,'#5a3224'),(1,'#6b4030')]); 
    def p(P,T,S):
        c=grad(S,[(0,'#3f241a'),(.5,'#5a3224'),(1,'#6b4030')])
        for q in(.42,.62,.80): c=mix(c,'#2c1810',np.exp(-((S-q-.008*np.sin(9*T))/.012)**2)*.85); c=mix(c,'#a8764a',np.exp(-((S-q-.028)/.012)**2)*.4)
        return gloss(c,P,R,-.7,.52,.60,.2,.45,'#ffe6d0')
    a.rev(R,32,24,paint=p,tag='body'); a.fill(2,lambda U,Vv:mix(grad(Vv,[(0,'#8a5a3a'),(.6,'#c49a62'),(1,'#9a7a3a')]),'#6b4228',st(.7,1,abs(U-.5)*2)*.4)); 
    for i,(t,h) in enumerate(((0,1.5),(2.2,1.25),(4.3,1.1))): d=D(t); a.tube([d*.12+V(0,2.3,0),d*.22+V(0,2.3+h*.5,0),d*.12+V(0,2.35+h,0)],[.38,.3,.04],[.16,.14,.03],reg=2,N=d,seg=7,n=5)
    return a,{}
G2=dict(zucchini=zucchini,luffa=luffa,kabocha=kabocha,okra=okra,asparagus=asparagus,celery=celery,spinach=spinach,lettuce=lettuce,cauliflower=cauliflower,artichoke=artichoke,beetroot=beetroot,radish=radish,taro=taro,yam=yam,scallion=scallion,shallot=shallot,pea=pea,edamame=edamame,jalapeno=jalapeno,chayote=chayote,kohlrabi=kohlrabi,enoki=enoki)
G2.update({'winter-melon':wintermelon,'bok-choy':bokchoy,'brussels-sprout':brussels,'bamboo-shoot':bambooshoot,'green-bean':greenbean,'button-mushroom':buttonmushroom,'king-oyster-mushroom':kingoyster,'water-chestnut':waterchestnut})
