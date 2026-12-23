from kit import *
UP=1.5*PI  # 横放后朝上的方位角
BR=[(0,'#5b3a22'),(1,'#8a5c34')]; GS=[(0,'#4d7a2c'),(1,'#7fae46')]; LF=leafpaint('#2f6b2c','#4a9438','#8cc65a')
def apple():
    a=Asset(); R=Rev([(0,.55),(.7,.28),(1.6,0),(2.75,.8),(3.38,2.3),(3.5,3.6),(3.2,4.95),(2.35,5.95),(1.35,6.15),(.55,5.75),(0,5.15)],lambda T,S:.035*np.cos(5*T)*((1-S)**3+.35*S**6))
    def p(P,T,S):
        c=grad(S,[(0,'#e8b04a'),(.10,'#d8432f'),(.5,'#d22b2b'),(.82,'#dd3a2e'),(.93,'#e9a13f'),(1,'#b9a63c')]); k=noise(np.stack([np.cos(T)*5,np.sin(T)*5,S*1.2],-1),2.2,3); c=mix(c,'#f28a3c',st(.2,1.8,k)*.4*st(.1,.4,S)); c=mix(c,'#f0a04a',st(.75,1.05,np.cos(47*T+2*np.sin(9*T)))*.28*st(.45,.95,S)); d,_=dots(P,R(*fib(150,.02).T),.055); c=mix(c,'#f8d58a',d*.75); return gloss(c,P,R,-.75,.66,.76,.42)
    a.rev(R,36,26,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); stem(a,5.1,2.1,.13,lean=.45); leaf(a,(.2,6.5,0),(1,0,.35),2.9,.85); return a,{}
def pear():
    a=Asset(); R=Rev([(0,.35),(.6,.1),(1.5,.05),(2.7,1.1),(3.2,2.9),(2.95,4.5),(2.1,6.1),(1.55,7.4),(1.25,8.4),(.7,8.95),(0,8.8)],lambda T,S:.02*np.cos(3*T+1)*np.sin(PI*S),warp=lambda P:P+np.stack([.012*np.maximum(P[...,1]-3,0)**2,0*P[...,1],0*P[...,1]],-1))
    def p(P,T,S):
        c=grad(S,[(0,'#a9a43a'),(.3,'#cfcf4e'),(.7,'#c3d052'),(1,'#a3b440')]); c=mix(c,'#e79a4a',st(.2,1.5,noise(P,.45,5)+np.sin(T-.5)*.9)*.5); d,_=dots(P,R(*fib(420,.02).T),.05); c=mix(c,'#8d7f33',d*.6); return gloss(c,P,R,-.7,.40,.50,.42,.5)
    a.rev(R,32,28,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); a.tube([(.3,8.7,0),(.45,9.7,0),(.9,10.6,0)],[.2,.13,.12,.17],reg=1); leaf(a,(.5,9.6,0),(-1,0,.4),2.8,.85); return a,{}
def orange():
    a=Asset(); R=Rev(egg(3.35,6.5),lambda T,S:-.03*np.exp(-((S-1)/.05)**2)-.02*np.exp(-(S/.04)**2))
    def p(P,T,S):
        c=grad(S,[(0,'#e97a12'),(.4,'#f79420'),(1,'#f58a1a')]); d,_=dots(P,R(*fib(900,.008).T),.055); c=mix(c,'#d8690c',d*.55); c=mix(c,'#7f8f2c',(1-st(.0,.045,1-S))*.8); return gloss(c,P,R,-.7,.66,.74,.45,.6)
    a.rev(R,36,24,paint=p,tag='body'); a.swatch(1,GS); a.fill(2,LF); 
    for i in range(5): t=i*TAU/5; leaf(a,(0,6.25,0),(math.sin(t),0,math.cos(t)),.55,.2,reg=1,up=.35,droop=.4,th=.09,n=5,seg=6)
    a.tube([(0,6.2,0),(0,6.75,0)],[.2,.16,.18],reg=1,n=4); leaf(a,(.1,6.5,0),(1,0,.5),3.4,.95); return a,{}
def lemon():
    a=Asset(); R=Rev([(0,0),(.38,.12),(.62,.55),(1.35,1.0),(2.4,2.1),(2.7,3.5),(2.4,4.9),(1.4,6.05),(.75,6.55),(.5,6.85),(0,7.0)])
    def p(P,T,S):
        c=grad(S,[(0,'#d9c02a'),(.15,'#f7dc3a'),(.8,'#fbe04a'),(1,'#b8bd3a')]); d,_=dots(P,R(*fib(620,.01).T),.06); c=mix(c,'#dcb81f',d*.6); return gloss(c,P,R,UP+.5,.5,.6,.36,.7)
    a.rev(R,32,28,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,6.85,0),(0,7.2,0)],[.32,.22,.2],reg=1,n=4); return a,dict(lay=True)
def banana():
    a=Asset(); L=19; w=bend(L,1.25)
    R=Rev([(0,0),(.35,.05),(.45,.5),(.8,1.4),(1.5,3.2),(1.75,6),(1.75,10),(1.6,13.2),(1.05,15.4),(.62,16.5),(.55,18.2),(.62,18.9),(0,19)],lambda T,S:.055*np.cos(5*T)*st(.05,.2,S)*(1-st(.75,.9,S)),warp=w)
    def p(P,T,S):
        c=grad(S,[(0,'#4a3320'),(.045,'#5c4526'),(.075,'#b7a83a'),(.16,'#f3cf3a'),(.75,'#f8d944'),(.86,'#c9c94a'),(.95,'#a3b045'),(.985,'#6b5a2c'),(1,'#4f3a22')]); e=(1+np.cos(5*T))/2; c=mix(c,'#d3a326',st(.93,1,e)*.55*st(.1,.2,S)*(1-st(.8,.9,S))); d,_=dots(P,R(*fib(60,.05,3).T),.13); c=mix(c,'#8a6424',d*.55*st(.12,.2,S)*(1-st(.78,.85,S))); return gloss(c,P,R,UP+.55,.35,.62,.24,.5)
    a.rev(R,30,34,paint=p,tag='body'); return a,dict(lay=True,flip=True)
def strawberry():
    a=Asset(); R=Rev([(0,0),(.35,.08),(.85,.65),(1.4,1.7),(1.6,2.65),(1.42,3.35),(.85,3.72),(.3,3.72),(0,3.65)],lambda T,S:.02*np.cos(4*T+.6)*np.sin(PI*S))
    pts=R(*np.array([(t,s) for t,s in fib(120,.0) if .04<s<.9]).T)
    def p(P,T,S):
        c=grad(S,[(0,'#b9141f'),(.4,'#df2230'),(.8,'#ea3a3c'),(.93,'#f29a7a'),(1,'#f8d9b8')]); d,_=dots(P,pts,.125,.3); c=mix(c,'#a80f1c',d*.8); d,_=dots(P+V(0,-.02,0),pts,.068,.25); c=mix(c,'#ffd873',d); return gloss(c,P,R,-.75,.58,.68,.17,.6)
    a.rev(R,32,24,paint=p,tag='body'); a.fill(2,LF); a.swatch(1,GS)
    for i in range(9): t=i*TAU/9+.2; leaf(a,(0,3.66,0),(math.sin(t),0,math.cos(t)),1.35+.2*(i%2),.36,up=.32,droop=.62 if i%2 else .3,th=.05,n=7,seg=6)
    a.tube([(0,3.6,0),(.05,4.1,0),(.25,4.6,0)],[.12,.09,.1],reg=1,n=6); return a,{}
def grapes():
    a=Asset(); R=Rev(egg(.9,1.85))
    def p(P,T,S): c=grad(S,[(0,'#3d1a55'),(.5,'#5b2a7a'),(1,'#7a4a96')]); c=mix(c,'#b9a0cf',st(.4,1.6,noise(P,2.4,2))*.35); return gloss(gloss(c,P,R,-.7,.66,.74,.15,.85),P,R,.5,.25,.3,.12,.2)
    r=np.random.default_rng(4); C=[]; y=0
    prof=[(17.0,2.6),(15.6,3.5),(14.1,3.7),(12.6,3.5),(11.1,3.15),(9.6,2.75),(8.1,2.3),(6.6,1.85),(5.2,1.35),(3.8,.85),(2.4,0)]
    for k,(h,rad) in enumerate(prof):
        n=max(1,int(TAU*rad/1.72)); 
        for i in range(n): t=i*TAU/n+k*.5; C.append(V(rad*math.sin(t),h+r.uniform(-.2,.2),rad*math.cos(t)))
    C=np.array(C); first=True
    for c in C:
        q=r.normal(size=3); ax=c*V(1,0,1)*.12+V(0,1,0)+q*.12; ax/=np.linalg.norm(ax); z=np.cross(V(1,0,0),ax);z/=np.linalg.norm(z);x=np.cross(ax,z); M=np.stack([x,ax,z],1); t=0
        a.rev(R,12,9,paint=p if first else None,xf=lambda v:(v-V(0,.92,0))@M.T+c); first=False
    a.info['body']=V(1.8,1.85,1.8); a.swatch(1,[(0,'#6f7a34'),(1,'#93a04c')]); a.fill(2,leafpaint('#3b7a32','#5aa044','#a4d06a'))
    a.tube([(0,8,0),(0,17.5,0),(.4,19.6,0),(1.5,20.6,0)],[.25,.3,.22,.28],reg=1,n=12); a.info['bunch']=V(0,20,0)
    for t in(.6,2.9,4.9): 
        for w in(-.65,0,.65): leaf(a,(.3,18.6,0),(math.sin(t+w),0,math.cos(t+w)),3.4 if w==0 else 2.6,1.15,up=.35,droop=.7,th=.07,n=8,seg=8)
    return a,{}
def watermelon():
    a=Asset(); L=38.1; R=Rev(egg(9.5,L,p=.43),lambda T,S:.006*np.cos(10*T))
    def p(P,T,S):
        c=mix(hx('#7fbf4d')+0*S[...,None],'#9bd062',.5+.3*noise(P,.35,2)); w=noise(np.stack([P[...,1]*.55,np.cos(T)*3,np.sin(T)*3],-1),1.5,7)*.16+noise(np.stack([P[...,1]*1.3,np.cos(T)*6,np.sin(T)*6],-1),1.6,9)*.09
        x=abs(((T/TAU*12+w)%1)-.5)*2; c=mix(c,'#1f5a2a',1-st(.42,.56,x)); c=mix(c,'#2f7a35',(1-st(.15,.3,x))*.4); c=mix(c,'#1f5a2a',st(.965,.99,S)+st(.965,.99,1-S)*0); c=mix(c,'#e6d77a',st(.5,.8,np.cos(T-PI/2))*np.exp(-((S-.45)/.16)**2)*.8); return gloss(c,P,R,UP+.5,.42,.62,.9,.38)
    a.rev(R,48,36,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,37.7,0),(0,39.2,.2),(-.9,40.6,.6)],[.7,.42,.36,.45],reg=1); return a,dict(lay=True)
def pineapple():
    a=Asset(); H0=18; nT,nS=13,11
    def cell(T,S):
        u=T/TAU*nT; v=S*nS; x=u+v; y=u-v; fx,fy=(x%1)-.5,(y%1)-.5; return fx,fy
    def disp(T,S): fx,fy=cell(T,S); m=1-np.maximum(abs(fx),abs(fy))*2; return .055*st(0,.55,m)*np.sin(PI*np.clip(S,.03,.97))**.4
    R=Rev(egg(5.6,H0,p=.30),disp)
    def p(P,T,S):
        fx,fy=cell(T,S); m=1-np.maximum(abs(fx),abs(fy))*2; c=grad(S,[(0,'#d88a1e'),(.4,'#e8a52c'),(.8,'#d9a53a'),(1,'#a99a3a')]); c=mix('#8a5a1c',c,st(.04,.26,m)); c=mix(c,'#f6c95a',st(.35,.7,m)*.5); c=mix(c,'#7a4a1c',1-st(.05,.13,np.hypot(fx,fy*1.0))); c=mix(c,'#6f8a34',(1-st(.10,.2,abs((fx-fy)-.32)+abs(fx+fy)*.6))*.55); return c
    a.rev(R,52,45,paint=p,tag='body'); a.fill(2,lambda U,Vv:mix(mix(grad(Vv,[(0,'#9dbb5a'),(.3,'#3f8a44'),(1,'#2f7040')]),'#7fb86a',(1-st(.1,.35,abs(U-.5)*2))*.5),'#23562f',st(.8,1,abs(U-.5)*2)*.5))
    r=np.random.default_rng(2)
    for k,(n,L,e) in enumerate([(9,6.5,1.35),(9,8.5,.95),(8,10.5,.6),(6,12,.32),(3,12.5,.12)]):
        for i in range(n):
            t=i*TAU/n+k*.45+r.uniform(-.1,.1); d=V(math.sin(t),0,math.cos(t)); b=V(0,17.3,0)+d*(1.6-.3*k); z=V(0,1,0); P=[b,b+z*L*.4*math.cos(e*.4)+d*L*.4*math.sin(e*.4),b+z*L*.75*math.cos(e*.75)+d*L*.75*math.sin(e*.75),b+z*L*math.cos(e*1.15)+d*L*math.sin(e*1.15)]
            a.tube(P,[.75,.95,.8,.45,.04],[.16,.14,.1,.07,.02],reg=2,N=d*math.cos(e*.6)-z*.3+d*.01,seg=6,n=8)
    return a,{}
def peach():
    a=Asset(); R=Rev([(0,-.1),(.5,.0),(1.6,.35),(2.8,1.6),(3.2,3.1),(2.95,4.5),(2.1,5.55),(1.1,5.8),(.45,5.45),(0,5.0)],lambda T,S:-.085*np.exp(-((((T+PI)%TAU)-PI-.35)/.16)**2)*np.sin(PI*np.clip(S,0,1))**.5)
    def p(P,T,S):
        c=grad(S,[(0,'#f7c98a'),(.5,'#f9b98a'),(1,'#f3cf82')]); c=mix(c,'#e8485a',st(-.6,1.5,noise(P,.55,4)+1.1*np.cos(T+.9)+.4*S)*.85); d=((T+PI)%TAU)-PI-.35; c=mix(c,'#c93a50',np.exp(-(d/.055)**2)*.6*st(.02,.15,S)); return gloss(c,P,R,-.8,.62,.72,.5,.38)
    a.rev(R,40,26,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); a.tube([(0,4.9,0),(.1,6.0,0)],[.22,.16,.18],reg=1,n=4)
    leaf(a,(0,5.7,0),(1,0,.3),4.6,.85,droop=.7); leaf(a,(0,5.7,0),(-1,0,-.2),3.8,.75,droop=.6); return a,{}
def cherry():
    a=Asset(); R=Rev([(0,.12),(.35,.02),(.85,.35),(1.15,1.1),(1.05,1.7),(.6,2.05),(.25,1.95),(0,1.75)],lambda T,S:-.03*np.exp(-((((T+PI)%TAU)-PI-1.6)/.2)**2)*np.sin(PI*S))
    def p(P,T,S): c=grad(S,[(0,'#7d0f22'),(.5,'#b3162c'),(1,'#8f1226')]); c=mix(c,'#d8304a',st(.2,1.6,noise(P,1.2,3))*.4); return gloss(gloss(c,P,R,-.7,.60,.70,.17,.85),P,R,.9,.3,.36,.1,.25)
    a.rev(R,28,20,paint=p,tag='body'); a.rev(R,28,20,xf=lambda v:v*V(-1,1,1)*.97+V(2.75,0,.5)) ; a.swatch(1,GS); a.fill(2,LF)
    top=V(1.2,6.1,.1); a.tube([(0,1.75,0),(.1,3.6,0),(.6,5.2,.05),top],[.09,.065,.065,.09],reg=1,n=12,seg=6); a.tube([(2.75,1.7,.5),(2.75,3.5,.45),(2.1,5.2,.25),top],[.09,.065,.065,.09],reg=1,n=12,seg=6); a.tube([top-V(.05,.1,0),top+V(.15,.4,0)],[.13,.2,.16],reg=1,n=4,seg=6); leaf(a,top,(-1,0,.4),3.4,.85,droop=.6); return a,{}
def mango():
    a=Asset(); L=12; R=Rev(egg(3.5,L,a=1.15,b=.9),warp=lambda P:np.stack([P[...,0]*.88+.35*np.sin((P[...,1]/L-.1)*PI*1.1),P[...,1],P[...,2]],-1))
    def p(P,T,S):
        c=grad(S,[(0,'#f2b32c'),(.45,'#f7bf38'),(.8,'#f4a83a'),(1,'#c9b343')]); c=mix(c,'#ea6a3a',st(-.2,1.5,noise(P,.4,6)+1.6*(S-.45)+.6*np.cos(T-UP))*.75); d,_=dots(P,R(*fib(260,.03).T),.055); c=mix(c,'#fbe39a',d*.6); return gloss(c,P,R,UP+.5,.48,.62,.42,.5)
    a.rev(R,32,28,paint=p,tag='body'); a.swatch(1,BR); a.tube([(.2,11.8,0),(.2,12.5,0)],[.3,.18,.22],reg=1,n=4); return a,dict(lay=True)
def kiwi():
    a=Asset(); L=6.6; R=Rev(egg(2.55,L,p=.42))
    def p(P,T,S):
        c=grad(S,[(0,'#5d4526'),(.12,'#8a6a3a'),(.85,'#8f6e3c'),(1,'#5a4324')]); c=mix(c,'#a07d48',st(-.4,1.6,noise(P,1.1,3))*.4); d,i=dots(P*V(1,.45,1),R(*fib(2600,.01).T)*V(1,.45,1),.032,.5); c=mix(c,'#c4a26a',d*.6); d,_=dots(P*V(1,.45,1),R(*fib(2100,.01,7).T)*V(1,.45,1),.03,.5); c=mix(c,'#5f4526',d*.55); return gloss(c,P,R,UP+.5,.5,.6,.35,.22,'#e8d2a0')
    a.rev(R,28,22,paint=p,tag='body'); a.swatch(1,[(0,'#3d2c18'),(1,'#5a4324')])
    for i in range(6): t=i*TAU/6; leaf(a,(0,.12,0),(math.sin(t),0,math.cos(t)),.5,.12,reg=1,up=-.25,droop=0,th=.05,n=4,seg=5)
    a.tube([(0,6.45,0),(0,6.75,0)],[.28,.24,.2],reg=1,n=3); return a,dict(lay=True)
def blueberry():
    a=Asset(); R=Rev([(0,.02),(.3,.02),(.66,.35),(.8,.75),(.7,1.12),(.45,1.32),(.33,1.34),(.27,1.26),(.0,1.2)],lambda T,S:.0*T)
    def p(P,T,S): c=grad(S,[(0,'#2b3566'),(.5,'#4a5c9c'),(.8,'#6b7fbf'),(.86,'#3a4478'),(1,'#20264a')]); c=mix(c,'#a9b8e2',st(-.2,1.6,noise(P,2.6,4))*.45*(1-st(.8,.85,S))); return gloss(c,P,R,-.7,.52,.60,.11,.4)
    a.rev(R,28,24,paint=p,tag='body'); a.swatch(1,[(0,'#2c3560'),(1,'#7486c2')])
    for i in range(5): t=i*TAU/5+.3; leaf(a,(.28*math.sin(t),1.27,.28*math.cos(t)),(math.sin(t),0,math.cos(t)),.27,.15,reg=1,up=.95,droop=.4,th=.045,n=5,seg=6)
    return a,{}
def dragonfruit():
    a=Asset(); L=12; R=Rev(egg(4.0,L,p=.42))
    def p(P,T,S): c=grad(S,[(0,'#c71f63'),(.5,'#e0307a'),(1,'#d83b7c')]); c=mix(c,'#f2699f',st(.2,1.5,noise(P,.8,5))*.45); return gloss(c,P,R,-.7,.6,.68,.4,.35)
    a.rev(R,32,24,paint=p,tag='body'); a.fill(2,lambda U,Vv:mix(grad(Vv,[(0,'#dd2f78'),(.35,'#e4538a'),(.6,'#c9b75a'),(1,'#6fae46')]),'#f59abf',(1-st(.1,.4,abs(U-.5)*2))*.25*(1-Vv)))
    for k,(s,n,l) in enumerate([(.13,5,2.0),(.29,6,2.5),(.46,6,2.8),(.63,6,3.0),(.79,5,3.1),(.93,5,3.3)]):
        for i in range(n):
            t=i*TAU/n+k*.55; b=R(np.array(t),np.array(s)); b2=R(np.array(t),np.array(s+.02)); d=V(math.sin(t),0,math.cos(t)); up=(b2-b)/np.linalg.norm(b2-b); o=np.cross(np.cross(up,d),up); o=d if np.dot(o,d)<0 else o/np.linalg.norm(o)
            a.tube([b-o*.25-up*.3,b+up*l*.4+o*.18,b+up*l*.75+o*.65,b+up*l*.95+o*1.35],[1.0,1.05,.7,.4,.04],[.2,.2,.13,.08,.03],reg=2,N=o,seg=8,n=9)
    return a,{}
def lychee():
    a=Asset(); L=3.5; pts=fib(330,.006); 
    R0=Rev(egg(1.65,L,p=.46)); c0=R0(*pts.T)
    def disp(T,S): d,_=cKDTree(c0).query(R0(T,S).reshape(-1,3)); return .05*(1-st(0,.17,d.reshape(np.shape(T))))
    R=Rev(egg(1.6,L,p=.46),disp)
    def p(P,T,S):
        d,i=cKDTree(c0).query(R0(T,S).reshape(-1,3),k=2,workers=-1); e=(d[:,1]-d[:,0]).reshape(S.shape); q=d[:,0].reshape(S.shape); c=grad(S,[(0,'#b8283a'),(.6,'#cf3a45'),(1,'#c9604a')]); c=mix('#a3243a',c,st(.0,.05,e)); c=mix(c,'#ee7a70',(1-st(.01,.075,q))*.7); return gloss(c,P,R0,-.7,.62,.7,.2,.3)
    a.rev(R,56,42,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); a.tube([(0,3.4,0),(.05,4.1,0),(.3,4.9,0)],[.16,.1,.13],reg=1,n=6); leaf(a,(.1,4.3,0),(1,0,.3),3.0,.62,droop=.6); return a,{}
def pomegranate():
    a=Asset(); R=Rev([(0,.1),(1,.05),(2.7,.75),(4.5,2.7),(5.0,4.9),(4.4,7.0),(2.9,8.4),(1.6,8.95),(1.25,9.5),(1.2,10.1),(.95,10.1),(.8,9.4),(0,9.2)],lambda T,S:.022*np.cos(6*T)*np.sin(PI*np.clip(S/.75,0,1)))
    def p(P,T,S): c=grad(S,[(0,'#c4523a'),(.35,'#cf2f38'),(.68,'#c9323a'),(.78,'#d8604a'),(1,'#8a3a2a')]); c=mix(c,'#eba05a',st(.5,1.8,noise(P,.5,8))*.5); d,_=dots(P,R(*fib(170,.03).T),.09); c=mix(c,'#8f2028',d*.4); return gloss(c,P,R,-.7,.45,.54,.6,.5)
    a.rev(R,40,32,paint=p,tag='body'); a.swatch(1,[(0,'#c94a3c'),(1,'#e08a52')])
    for i in range(6): t=i*TAU/6; d=V(math.sin(t),0,math.cos(t)); b=d*1.05+V(0,9.8,0); a.tube([b,b+V(0,.8,0)+d*.25,b+V(0,1.45,0)+d*.85],[.6,.5,.05],[.16,.13,.04],reg=1,N=d,seg=8,n=6)
    return a,{}
def persimmon():
    a=Asset(); R=Rev([(0,.35),(.6,.12),(1.7,.02),(3.0,.8),(3.5,2.3),(3.25,3.7),(2.2,4.6),(1.1,4.7),(0,4.45)],lambda T,S:.035*np.cos(4*T)*np.sin(PI*S))
    def p(P,T,S): c=grad(S,[(0,'#e2601a'),(.5,'#f07a1e'),(1,'#f0902e')]); c=mix(c,'#f8a84a',st(.2,1.6,noise(P,.5,3))*.4); return gloss(c,P,R,-.7,.62,.72,.42,.6)
    a.rev(R,40,24,paint=p,tag='body'); a.fill(2,leafpaint('#5c7a35','#7d9a48','#b3bd6c',4)); a.swatch(1,BR)
    for i in range(4): t=i*TAU/4+PI/4; leaf(a,(0,4.72,0),(math.sin(t),0,math.cos(t)),2.5,1.05,up=.22,droop=.30,th=.09,n=8,seg=8,wp=(.35,1,.95,.6,.08))
    a.tube([(0,4.5,0),(0,5.4,0)],[.38,.26,.3],reg=1,n=4); return a,dict(sc=.95)
def durian():
    a=Asset(); L=22; R=Rev(egg(6.0,L-2.4,p=.42),lambda T,S:.05*np.cos(5*T+.4)*np.sin(PI*S))
    def p(P,T,S): return mix(grad(S,[(0,'#7c7a30'),(1,'#8d8a38')]),'#6a6428',st(0,1.5,noise(P,.6,3))*.5)
    a.rev(R,40,30,paint=p,tag='core'); a.fill(2,lambda U,Vv:grad(Vv,[(0,'#7d7c30'),(.45,'#a9a744'),(.85,'#cbbf5e'),(1,'#7a5a2a')])); a.swatch(1,BR); r=np.random.default_rng(3)
    for t,s in fib(430,.0):
        s=np.arccos(1-2*s)/PI; b=R(np.array(t),np.array(s)); e=1e-3; n=np.cross(R(np.array(t+e),np.array(s))-b,R(np.array(t),np.array(min(s+e,1)))-b) if .02<s<.98 else V(0,s-.5,0); n/=np.linalg.norm(n)+1e-12
        if n@(b-V(0,L/2-1,0))<0:n=-n
        h=1.5*r.uniform(.85,1.1); x=np.cross(n,V(0.3,1,.2));x/=np.linalg.norm(x);y=np.cross(n,x); q=[b-n*.25+(x*math.cos(k*TAU/5)+y*math.sin(k*TAU/5))*.82 for k in range(5)]
        a.add(np.array(q+[q[0],b+n*h]),np.array([(k,k+1,6) for k in range(5)]),a.uvmap(2,np.array([0,.2,.4,.6,.8,1,.5]),np.array([0,0,0,0,0,0,1.])))
    a.tube([(0,L-3,0),(0,L-.5,0),(.5,L+2.2,0)],[1.0,.75,.7,.95],reg=1,n=7); return a,{}
def avocado():
    a=Asset(); L=9; R=Rev([(0,0),(.8,.08),(2.2,.95),(3.0,2.6),(3.05,3.9),(2.6,5.6),(1.95,7.1),(1.45,8.2),(.8,8.85),(0,9)],lambda T,S:0*T)
    def p(P,T,S): c=grad(S,[(0,'#2f4a26'),(.4,'#3d5c2c'),(1,'#4b6e33')]); d,_=dots(P,R(*fib(700,.012).T),.12); c=mix(c,'#5f8540',d*.6); c=mix(c,'#33302a',st(.4,1.8,noise(P,.5,2))*.45); return gloss(c,P,R,UP+.5,.42,.55,.36,.35)
    a.rev(R,32,28,paint=p,tag='body'); a.swatch(1,BR); a.tube([(0,8.85,0),(0,9.35,0)],[.4,.3,.3],reg=1,n=4); return a,dict(lay=True)
F=dict(apple=apple,pear=pear,orange=orange,lemon=lemon,banana=banana,strawberry=strawberry,grapes=grapes,watermelon=watermelon,pineapple=pineapple,peach=peach,cherry=cherry,mango=mango,kiwi=kiwi,blueberry=blueberry)
F.update({'dragon-fruit':dragonfruit,'lychee':lychee,'pomegranate':pomegranate,'persimmon':persimmon,'durian':durian,'avocado':avocado})
