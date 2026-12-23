from kit import *
from fruits import UP,BR,GS,LF
sn=lambda S:np.sin(PI*np.clip(S,0,1))
def cells(R0,n,amp,w,jit=.006,seed=1):
    """表面颗粒: 返回 (带起伏的 disp, 颗粒中心)"""
    c0=R0(*fib(n,jit,seed).T); tr=cKDTree(c0)
    def disp(T,S): d,_=tr.query(R0(T,S).reshape(-1,3)); return amp*(1-st(0,w,d.reshape(np.shape(T))))
    return disp,c0
def edge(P,c0):
    d,i=cKDTree(c0).query(P.reshape(-1,3),k=2,workers=-1); return (d[:,1]-d[:,0]).reshape(P.shape[:-1]),d[:,0].reshape(P.shape[:-1])
def dip(P,T,t0,w): return np.exp(-((((T-t0+PI)%TAU)-PI)/w)**2)
def citrus(R,stops,pore,n,r,gl=(-.7,.62,.72,.4,.55),green=None):
    def p(P,T,S):
        c=grad(S,stops); d,_=dots(P,R(*fib(n,.008).T),r); c=mix(c,pore,d*.5)
        if green: c=mix(c,green,(1-st(.0,.05,1-S))*.8)
        return gloss(c,P,R,*gl)
    return p
def berry(a,C,r,paint,seg=9,rings=7,sq=1.):
    R=Rev(egg(r,2*r*sq)); 
    for i,c in enumerate(C): a.rev(R,seg,rings,paint=paint(R) if i==0 else None,xf=lambda v:v-V(0,r*sq,0)+c)
def plum():
    a=Asset(); R=Rev([(0,.0),(.7,.05),(1.9,.7),(2.5,2.3),(2.3,3.8),(1.5,4.8),(.6,4.95),(0,4.7)],lambda T,S:-.05*dip(None,T,.4,.17)*sn(S)**.5)
    def p(P,T,S): c=grad(S,[(0,'#6b1f4a'),(.5,'#8a2a5a'),(1,'#7a3a5a')]); c=mix(c,'#b9a3cf',st(-.3,1.6,noise(P,.9,3))*.42); c=mix(c,'#5a1838',dip(P,T,.4,.06)*.6*sn(S)); return gloss(c,P,R,-.75,.6,.7,.34,.5)
    a.rev(R,36,24,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); a.tube([(0,4.6,0),(.05,5.6,0),(.3,6.4,0)],[.13,.09,.12],reg=1,n=6); leaf(a,(.05,5.6,0),(1,0,.3),3.0,.7); return a,{}
def apricot():
    a=Asset(); R=Rev([(0,.0),(.7,.05),(1.75,.75),(2.25,2.1),(2.05,3.4),(1.3,4.2),(.5,4.25),(0,4.0)],lambda T,S:-.07*dip(None,T,.35,.16)*sn(S)**.5)
    def p(P,T,S): c=grad(S,[(0,'#f0962c'),(.5,'#f7a83c'),(1,'#f3b85a')]); c=mix(c,'#e8623a',st(-.1,1.6,noise(P,.8,6)+.9*np.cos(T+.9))*.55); c=mix(c,'#d9782a',dip(P,T,.35,.05)*.6*sn(S)); return gloss(c,P,R,-.8,.6,.7,.32,.35)
    a.rev(R,36,24,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); a.tube([(0,3.9,0),(.05,4.8,0)],[.16,.12,.15],reg=1,n=4); leaf(a,(0,4.6,0),(1,0,.3),3.0,1.0,droop=.6); leaf(a,(0,4.6,0),(-1,0,.1),2.4,.8,droop=.6); return a,{}
def fig():
    a=Asset(); R=Rev([(0,.12),(.5,.0),(1.7,.35),(2.75,1.7),(2.8,2.7),(2.1,4.1),(1.1,5.2),(.6,6.0),(.45,6.6),(0,6.7)],lambda T,S:.018*np.cos(14*T)*sn(S))
    def p(P,T,S): c=grad(S,[(0,'#7a2f55'),(.3,'#5a2850'),(.7,'#5f2f58'),(.88,'#7d6a4a'),(1,'#8a9a4a')]); k=np.cos(14*T+.5*np.sin(S*6)); c=mix(c,'#9a6a92',st(.6,1,k)*.4*sn(S)); c=mix(c,'#3f1c3a',st(.6,1,-k)*.35); return gloss(c,P,R,-.7,.35,.46,.34,.3)
    a.rev(R,42,28,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,6.5,0),(.05,7.0,0),(.25,7.5,0)],[.42,.32,.36],reg=1,n=5); return a,{}
def papaya():
    a=Asset(); L=20; R=Rev(egg(5.25,L,a=.95,b=1.15),lambda T,S:.02*np.cos(5*T)*sn(S))
    def p(P,T,S): c=grad(S,[(0,'#f2a52c'),(.45,'#f5b53a'),(.8,'#c9bd4a'),(1,'#7fa348')]); c=mix(c,'#8fae4c',st(.2,1.6,noise(P,.28,4)+1.4*(S-.5))*.7); d,_=dots(P,R(*fib(90,.04).T),.1); c=mix(c,'#a87a2c',d*.4); return gloss(c,P,R,UP+.5,.42,.6,.5,.42)
    a.rev(R,36,30,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,19.7,0),(0,20.6,0)],[.75,.5,.6],reg=1,n=4); a.swatch(3,BR); a.tube([(0,.15,0),(0,-.15,0)],[.35,.2],reg=3,n=3); return a,dict(lay=True)
def coconut():
    a=Asset(); R=Rev(egg(5.7,12.5),lambda T,S:.02*np.cos(3*T)*sn(S))
    eyes=R(np.array([.0,2.1,4.2]),np.array([.915]*3))
    def p(P,T,S):
        k=noise(np.stack([np.cos(T)*9,np.sin(T)*9,S*3],-1),2.2,3); q=noise(np.stack([np.cos(T)*22,np.sin(T)*22,S*7],-1),1.8,7); c=mix('#6b4526','#93663a',st(-1,1.4,k)); c=mix(c,'#c49a62',st(.6,1.5,q)*.6); c=mix(c,'#4a2f1a',st(.7,1.6,-q)*.5); c=mix(c,'#7d5530',dip(P,T,1.05,.04)*.6+dip(P,T,3.14,.04)*.6+dip(P,T,5.2,.04)*.6); d,_=dots(P,eyes,.62,.2); return mix(c,'#2f1d10',d)
    a.rev(R,40,28,paint=p,tag='body'); a.swatch(1,[(0,'#7d5530'),(1,'#c49a62')]); r=np.random.default_rng(2)
    for i in range(26): t=r.uniform(0,TAU);s=r.uniform(.12,.97); b=R(np.array(t),np.array(s)); n=(b-V(0,6.2,0));n/=np.linalg.norm(n); u=np.cross(n,V(0,1,0)+n*.01);u/=np.linalg.norm(u)+1e-9; w=np.cross(n,u)*r.choice([-1,1])*.8+u*r.uniform(-.5,.5); a.tube([b-n*.05,b+n*.15+w*.5,b+n*r.uniform(.25,.5)+w*1.1],[.07,.05,.02],reg=1,N=n,seg=4,n=4)
    return a,{}
def passionfruit():
    a=Asset(); R=Rev(egg(3.1,6.5))
    def p(P,T,S): c=grad(S,[(0,'#4f2146'),(.5,'#6b2d5c'),(.95,'#7d3a66'),(1,'#8a7a4a')]); c=mix(c,'#8f4a7a',st(.2,1.6,noise(P,.9,5))*.4); d,_=dots(P,R(*fib(240,.03).T),.07); c=mix(c,'#c99ab5',d*.7); return gloss(c,P,R,-.7,.6,.7,.4,.45)
    a.rev(R,32,24,paint=p,tag='body'); a.swatch(1,GS); a.fill(2,LF)
    for i in range(5): t=i*TAU/5; leaf(a,(0,6.4,0),(math.sin(t),0,math.cos(t)),.9,.28,reg=1,up=.3,droop=.4,th=.06,n=5,seg=6)
    a.tube([(0,6.3,0),(.05,7.2,0),(.3,7.9,0)],[.2,.14,.18],reg=1,n=5); return a,{}
def mangosteen():
    a=Asset(); R=Rev(egg(3.1,5.4,p=.45))
    def p(P,T,S): c=grad(S,[(0,'#3f1a30'),(.5,'#552340'),(1,'#63304a')]); c=mix(c,'#7a4058',st(.2,1.6,noise(P,.8,3))*.45); d,_=dots(P,R(*fib(60,.05).T),.12); c=mix(c,'#8f5f55',d*.45); return gloss(c,P,R,-.7,.52,.62,.36,.45)
    a.rev(R,32,22,paint=p,tag='body'); a.fill(2,leafpaint('#5f7a35','#86a04a','#b9c573',3)); a.swatch(1,GS); a.swatch(3,[(0,'#a98a5c'),(1,'#7a5a3a')])
    for i in range(4): t=i*TAU/4+.4; leaf(a,(0,5.3,0),(math.sin(t),0,math.cos(t)),2.0,.95,up=.22,droop=.42,th=.16,n=8,seg=8,wp=(.45,1,1.05,.85,.15))
    a.tube([(0,5.2,0),(0,6.1,0),(.05,6.9,0)],[.42,.33,.38],reg=1,n=5,seg=9)
    for i in range(6): t=i*TAU/6; leaf(a,(0,.03,0),(math.sin(t),0,math.cos(t)),.55,.17,reg=3,up=0.02,droop=.02,th=.05,n=4,seg=5)
    return a,{}
def rambutan():
    a=Asset(); R=Rev(egg(2.0,4.5)); 
    def p(P,T,S): c=grad(S,[(0,'#b81f2c'),(.5,'#cf2c34'),(1,'#c4452f')]); return mix(c,'#8f1622',st(0,1.4,noise(P,1.6,3))*.5)
    a.rev(R,26,18,paint=p,tag='body'); a.fill(2,lambda U,Vv:grad(Vv,[(0,'#c92a34'),(.5,'#dc4a3a'),(1,'#c9b84a')])); a.swatch(1,BR); r=np.random.default_rng(5)
    for t,s in fib(190,.01):
        s=np.arccos(np.clip(1-2*s,-1,1))/PI
        if s>.96: continue
        b=R(np.array(t),np.array(s)); n=b-V(0,2.25,0); n/=np.linalg.norm(n); u=np.cross(n,V(.2,1,.1)); u/=np.linalg.norm(u); w=u*r.uniform(-1,1)+np.cross(n,u)*r.uniform(-.3,1); l=r.uniform(.75,1.05); a.tube([b-n*.08,b+n*l*.6+w*.12,b+n*l*.95+w*.5],[.085,.06,.02],reg=2,N=u,seg=5,n=5)
    a.tube([(0,4.35,0),(.05,5.1,0),(.25,5.8,0)],[.22,.15,.2],reg=1,n=5); return a,{}
def longan():
    a=Asset(); R=Rev(egg(1.3,2.55)); 
    def p(P,T,S): c=grad(S,[(0,'#a87c42'),(.5,'#bd9150'),(1,'#a67a42')]); e,_=edge(P,R(*fib(170,.02).T)); c=mix(c,'#946a36',(1-st(0,.07,e))*.55); return gloss(c,P,R,-.7,.6,.7,.17,.3)
    a.swatch(1,BR); a.fill(2,LF); first=True
    for x,y,z in((0,0,0),(2.75,.25,.2),(1.35,.1,2.0)): a.rev(R,24,18,paint=p if first else None,xf=lambda v:v+V(x,y,z),tag='body' if first else None); first=False
    top=V(1.3,4.9,.7)
    for b in(V(0,2.5,0),V(2.75,2.75,.2),V(1.35,2.6,2.0)): a.tube([b-V(0,.1,0),b*.5+top*.5+V(0,.2,0),top],[.09,.07,.1],reg=1,n=8,seg=6)
    a.tube([top,top+V(.2,1.1,-.1)],[.12,.13],reg=1,n=3,seg=6); leaf(a,top+V(.1,.4,0),(-1,0,.2),3.6,.8,droop=.6); return a,{}
def loquat():
    a=Asset(); R=Rev(egg(1.75,4.5,a=.9,b=1.2))
    def p(P,T,S): c=grad(S,[(0,'#e8982a'),(.5,'#f5ab36'),(1,'#f0b04a')]); c=mix(c,'#f9cb74',st(.2,1.6,noise(P,1.,4))*.4); d,_=dots(P,R(*fib(60,.05).T),.05); c=mix(c,'#a8692a',d*.6); c=mix(c,'#7a5230',1-st(.02,.05,S)); return gloss(c,P,R,-.7,.5,.62,.23,.45)
    a.swatch(1,[(0,'#8a6a42'),(1,'#a98a5c')]); a.fill(2,LF); a.swatch(3,[(0,'#5a3a20'),(1,'#7a5230')]); f=True
    for x,z,q in((0,0,0),(3.6,.3,.35),(1.7,2.7,.15)):
        a.rev(R,26,20,paint=p if f else None,xf=lambda v:v+V(x,q,z),tag='body' if f else None); f=False
        for i in range(5): t=i*TAU/5; d=V(math.sin(t),0,math.cos(t)); a.tube([V(x,q+.12,z)+d*.1,V(x,q-.03,z)+d*.32],[.09,.03],reg=3,N=(0,1,.1),seg=4,n=3)
    top=V(1.8,6.6,1.0)
    for b in(V(0,4.4,0),V(3.6,4.75,.3),V(1.7,4.55,2.7)): a.tube([b,b*.55+top*.45+V(0,.2,0),top],[.16,.13,.17],reg=1,n=7,seg=6)
    a.tube([top,top+V(.1,1.2,0)],[.2,.22],reg=1,n=3,seg=7); leaf(a,top+V(0,.6,0),(1,0,.5),6.5,1.35,droop=.7,th=.08); leaf(a,top+V(0,.6,0),(-1,0,-.1),5.6,1.2,droop=.6,th=.08); return a,{}
def starfruit():
    a=Asset(); L=9.2
    tri=lambda T:abs((((T/TAU*5)%1)-.5)*2)  # 0 在谷, 1 在棱
    R=Rev(egg(2.95,L,p=.42),lambda T,S:-(.56*(1-tri(T))**.85)*(.35+.65*sn(S)**.5))
    def p(P,T,S): x=tri(T); c=grad(S,[(0,'#c9b52c'),(.5,'#edcf3a'),(1,'#c4bd3a')]); c=mix('#cf9f22',c,st(0,.5,x)); c=mix(c,'#a9b840',st(.88,1,x)*.75); return mix(c,'#fbf0a0',np.exp(-((x-.62)/.10)**2)*.55*sn(S))
    a.rev(R,60,26,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,8.8,0),(0,9.7,0)],[.32,.18,.22],reg=1,n=4); return a,dict(lay=True)
def guava():
    a=Asset(); R=Rev([(0,.35),(.5,.15),(1.6,.1),(3.0,1.3),(3.35,3.4),(3.0,5.3),(2.1,6.9),(1.1,7.8),(.4,7.9),(0,7.7)],lambda T,S:.02*np.cos(7*T)*sn(S)+.012*np.sin(9*T+S*13))
    def p(P,T,S): c=grad(S,[(0,'#a9c258'),(.5,'#b9d06a'),(1,'#9cbb52')]); c=mix(c,'#d6dc82',st(.1,1.6,noise(P,.7,4))*.5); d,_=dots(P,R(*fib(200,.03).T),.055); c=mix(c,'#7d9a42',d*.6); return gloss(c,P,R,-.7,.5,.6,.42,.4)
    a.rev(R,42,26,paint=p,tag='body'); a.swatch(1,BR); a.fill(2,LF); a.swatch(3,[(0,'#5a4326'),(1,'#7d6238')]); a.tube([(0,7.6,0),(.05,8.7,0)],[.24,.16,.2],reg=1,n=4); leaf(a,(0,8.4,0),(1,0,.3),4.2,1.1,droop=.6)
    for i in range(5): t=i*TAU/5; d=V(math.sin(t),0,math.cos(t)); a.tube([d*.35+V(0,.25,0),d*.7+V(0,-.05,0)],[.2,.05],reg=3,N=(0,1,.1),seg=5,n=3)
    return a,{}
def jackfruit():
    a=Asset(); L=60; R=Rev(egg(15.2,L,p=.40),lambda T,S:.05*np.sin(S*9+T)+.03*np.cos(3*T+2))
    a.rev(R,40,34,paint=lambda P,T,S:mix(grad(S,[(0,'#8a8a34'),(1,'#7d8a34')]),'#6b6a28',st(0,1.5,noise(P,.2,3))*.5),tag='core'); a.fill(2,lambda U,Vv:grad(Vv,[(0,'#83833a'),(.5,'#a9a848'),(1,'#d0c868')])); a.swatch(1,BR); r=np.random.default_rng(3)
    for t,s in fib(900,.0):
        s=np.arccos(1-2*s)/PI; b=R(np.array(t),np.array(s)); e=1e-3
        if not .03<s<.97: continue
        n=np.cross(R(np.array(t+e),np.array(s))-b,R(np.array(t),np.array(s+e))-b); n/=np.linalg.norm(n); n=-n if n@(b-V(0,L/2,0))<0 else n; x=np.cross(n,V(.3,1,.2));x/=np.linalg.norm(x);y=np.cross(n,x); q=[b-n*.3+(x*math.cos(k*TAU/5)+y*math.sin(k*TAU/5))*1.35 for k in range(5)]
        a.add(np.array(q+[q[0],b+n*r.uniform(.8,1.1)]),np.array([(k,k+1,6) for k in range(5)]),a.uvmap(2,np.array([0,.2,.4,.6,.8,1,.5]),np.array([0,0,0,0,0,0,1.])))
    a.tube([(0,L-2,0),(0,L+2,0),(2,L+7,0)],[2.4,1.5,1.4,1.7],reg=1,n=7,seg=10); return a,dict(lay=True)
def lime():
    a=Asset(); R=Rev([(0,0),(.25,.08),(.5,.4),(1.4,.9),(2.35,2.0),(2.5,3.0),(2.1,4.4),(1.1,5.3),(.4,5.6),(0,5.6)])
    a.rev(R,32,26,paint=citrus(R,[(0,'#7da32c'),(.5,'#6fa830'),(1,'#5a9430')],'#4f8426',520,.055,(UP+.5,.5,.6,.3,.55)),tag='body'); a.swatch(1,GS); a.tube([(0,5.5,0),(0,5.85,0)],[.28,.2,.18],reg=1,n=4); return a,dict(lay=True)
def grapefruit():
    a=Asset(); R=Rev([(0,.2),(.9,.05),(3.0,.6),(5.1,2.7),(5.5,5.0),(4.9,7.5),(3.0,9.3),(1.0,9.8),(0,9.6)])
    base=citrus(R,[(0,'#f0a53a'),(.5,'#f7bd4a'),(1,'#f3c04e')],'#dd9a30',1300,.075,(-.7,.62,.72,.7,.5)); a.rev(R,38,26,paint=lambda P,T,S:mix(base(P,T,S),'#ee7a4a',st(.1,1.7,noise(P,.32,5)+.8*np.cos(T-.9))*.45),tag='body'); a.swatch(1,GS); a.fill(2,LF); a.tube([(0,9.5,0),(0,10.1,0)],[.4,.3,.32],reg=1,n=4); leaf(a,(.1,9.9,0),(1,0,.4),5.4,1.5,droop=.6,th=.08); return a,{}
def pomelo():
    a=Asset(); R=Rev([(0,.5),(2,.1),(5.4,1.4),(7.9,4.9),(8.0,8.0),(6.2,12.2),(3.6,15.2),(1.5,16.4),(0,16.6)])
    a.rev(R,40,30,paint=citrus(R,[(0,'#c9cf52'),(.5,'#d9d95e'),(1,'#a9c04a')],'#aebb3e',1500,.11,(-.7,.45,.58,1.0,.42)),tag='body'); a.swatch(1,GS); a.fill(2,LF); a.tube([(0,16.4,0),(.1,17.8,0)],[.5,.35,.42],reg=1,n=4); leaf(a,(0,17.2,0),(1,0,.3),8.0,2.4,droop=.65,th=.1); leaf(a,(0,17.2,0),(-1,0,.2),6.4,2.0,droop=.6,th=.1); return a,{}
def mandarin():
    a=Asset(); R=Rev([(0,.45),(.8,.15),(2.0,.3),(2.95,1.5),(3.0,2.6),(2.3,3.9),(1.3,4.55),(.7,4.9),(0,4.85)],lambda T,S:.018*np.cos(10*T)*sn(S))
    a.rev(R,40,26,paint=citrus(R,[(0,'#ea6f12'),(.5,'#f5841c'),(1,'#f0801c')],'#cf5d0c',560,.055,(-.7,.55,.66,.38,.55),'#7f8f2c'),tag='body'); a.swatch(1,GS); a.fill(2,LF); a.tube([(0,4.8,0),(0,5.5,0)],[.2,.14,.18],reg=1,n=4); leaf(a,(0,5.2,0),(1,0,.4),3.8,1.0,droop=.6); leaf(a,(0,5.2,0),(-1,0,.2),3.2,.9,droop=.6); return a,{}
def kumquat():
    a=Asset(); R=Rev(egg(1.25,3.8,p=.46)); a.swatch(1,GS); a.fill(2,LF); p=citrus(R,[(0,'#ee7c14'),(.5,'#f8942a'),(1,'#f08a22')],'#d86a10',220,.045,(-.7,.55,.68,.17,.6),'#7f8f2c')
    a.rev(R,24,20,paint=p,tag='body'); a.rev(R,24,20,xf=lambda v:v*V(-1,1,1)+V(2.8,.35,.5)); top=V(1.4,5.6,.2); a.tube([(0,3.7,0),(.4,4.8,.05),top],[.13,.08,.1],reg=1,n=7,seg=6); a.tube([(2.8,4.05,.5),(2.3,4.9,.4),top],[.13,.08,.1],reg=1,n=7,seg=6); leaf(a,top,(-1,0,.3),3.4,.8,droop=.6); leaf(a,top,(1,0,.1),3.0,.7,droop=.55); return a,{}
def cantaloupe():
    a=Asset(); RR=8.6; R0=Rev(egg(RR,17.6)); n=10; g=lambda T:abs(np.sin(n/2*T))
    R=Rev(egg(RR,17.6),lambda T,S:-.035*(1-st(0,.35,g(T)))*sn(S)**.4); c0=R0(*fib(330,.035,6).T); c1=R0(*fib(900,.02,9).T)
    def p(P,T,S): e,_=edge(P,c0); e2,_=edge(P,c1); c=grad(S,[(0,'#c9ad62'),(.5,'#c4b468'),(1,'#aeb065')]); c=mix(c,'#efe2b8',(1-st(.10,.24,e))*.95); c=mix(c,'#efe2b8',(1-st(.03,.12,e2))*.5); return mix(c,'#7d9a52',(1-st(.04,.2,g(T)))*.85*sn(S)**.3)
    a.rev(R,60,30,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,17.3,0),(.1,18.6,0),(.8,19.8,0)],[1.0,.5,.48,.6],reg=1,n=7); return a,{}
def honeydew():
    a=Asset(); R=Rev(egg(8.4,18.0,b=1.05))
    def p(P,T,S): c=grad(S,[(0,'#dde0a4'),(.5,'#e6ecb8'),(1,'#d3e09a')]); c=mix(c,'#c9dc94',st(.0,1.6,noise(P,.3,4))*.6); c=mix(c,'#f6f6dc',st(.4,1.6,noise(P,.55,8))*.5); return gloss(c,P,R,-.7,.58,.70,1.0,.6)
    a.rev(R,40,28,paint=p,tag='body'); a.swatch(1,GS); a.tube([(0,17.8,0),(.1,19,0),(1.0,20.2,0)],[.8,.42,.4,.5],reg=1,n=7); return a,{}
def drupe(a,layers,r,paint,sq=1.):
    C=[]
    for k,(y,R,n) in enumerate(layers):
        for i in range(n): t=i*TAU/n+k*PI/max(n,1); C.append(V(R*math.sin(t),y,R*math.cos(t)))
    berry(a,C,r,paint,sq=sq); return C
def bpaint(a,b,c,k=.8):
    return lambda R:(lambda P,T,S:gloss(grad(S,[(0,a),(.5,b),(1,c)]),P,R,-.7,.62,.7,R.y(1.)*.10,k))
def raspberry():
    a=Asset(); drupe(a,[(.22,.22,3),(.45,.52,8),(.75,.75,11),(1.08,.86,13),(1.42,.86,13),(1.74,.76,12)],.235,bpaint('#b01c3c','#d6335a','#e65f7c')); a.rev(Rev(egg(.82,1.7)),14,10,reg=3,paint=lambda P,T,S:grad(S,[(0,'#b01c3c'),(1,'#a81a38')]),xf=lambda v:v+V(0,.15,0)); a.info['body']=V(2.2,2.2,2.2)
    a.fill(2,LF); a.swatch(1,GS)
    for i in range(5): t=i*TAU/5; leaf(a,(0,1.9,0),(math.sin(t),0,math.cos(t)),1.15,.26,up=.35,droop=.35,th=.04,n=6,seg=6)
    a.tube([(0,1.8,0),(.05,2.4,0),(.2,2.9,0)],[.09,.06,.08],reg=1,n=5,seg=6); return a,dict(sc=1.0)
def blackberry():
    a=Asset(); drupe(a,[(.28,.28,4),(.58,.62,8),(.98,.82,10),(1.40,.86,11),(1.82,.80,10),(2.2,.6,8)],.30,bpaint('#1f1428','#35203f','#54385f',.9)); a.rev(Rev(egg(.8,2.1)),14,10,reg=3,paint=lambda P,T,S:grad(S,[(0,'#1f1428'),(1,'#2a1a34')]),xf=lambda v:v+V(0,.2,0)); a.info['body']=V(2.3,2.5,2.3); a.fill(2,LF); a.swatch(1,GS)
    for i in range(5): t=i*TAU/5; leaf(a,(0,2.42,0),(math.sin(t),0,math.cos(t)),1.1,.32,up=.3,droop=.4,th=.04,n=6,seg=6)
    a.tube([(0,2.3,0),(.05,2.9,0),(.2,3.5,0)],[.1,.07,.09],reg=1,n=5,seg=6); return a,{}
def mulberry():
    a=Asset(); drupe(a,[(.18,.12,3),(.42,.32,7),(.74,.44,8),(1.08,.50,9),(1.42,.52,9),(1.76,.50,9),(2.1,.44,8),(2.42,.32,6),(2.64,.12,3)],.185,bpaint('#2a1026','#4f1b3f','#7a3560',.85)); a.rev(Rev(egg(.46,2.5)),10,10,reg=3,paint=lambda P,T,S:grad(S,[(0,'#2a1026'),(1,'#3a1630')]),xf=lambda v:v+V(0,.15,0)); a.info['body']=V(1.4,2.8,1.4); a.swatch(1,GS); a.fill(2,LF); a.tube([(0,2.6,0),(.05,3.2,0),(.25,3.8,0)],[.08,.055,.07],reg=1,n=5,seg=6); leaf(a,(.2,3.7,0),(1,0,.3),2.6,1.0,droop=.7,wp=(.4,1,.95,.55,.05)); return a,{}
def cranberry():
    a=Asset(); R=Rev(egg(.8,1.75)); a.swatch(1,GS); a.fill(2,LF)
    def p(P,T,S): c=grad(S,[(0,'#8a1428'),(.5,'#b81c34'),(1,'#c4304a')]); c=mix(c,'#d9566a',st(.2,1.6,noise(P,2.2,3))*.35); c=mix(c,'#5a1020',1-st(.02,.06,S)); return gloss(c,P,R,-.7,.6,.7,.11,.75)
    f=True
    for x,y,z in((0,0,0),(1.75,.05,.15),(.9,0,1.45)): a.rev(R,22,16,paint=p if f else None,xf=lambda v:v+V(x,y,z),tag='body' if f else None); f=False
    top=V(.9,3.0,.5)
    for b in(V(0,1.7,0),V(1.75,1.75,.15),V(.9,1.7,1.45)): a.tube([b,b*.5+top*.5+V(0,.15,0),top],[.04,.035,.05],reg=1,n=7,seg=5)
    a.tube([top,top+V(.1,.7,0)],[.055,.06],reg=1,n=3,seg=5)
    for q in(-1,.2,1.2): leaf(a,top+V(0,.3,0),(q,0,.6-abs(q)*.3),1.1,.28,droop=.45,th=.035,n=6,seg=6)
    return a,{}
def goldenberry():
    a=Asset(); R=Rev(egg(.95,1.9))
    def p(P,T,S): c=grad(S,[(0,'#e88a1a'),(.5,'#f6a328'),(1,'#f3b040')]); c=mix(c,'#fbc95e',st(.2,1.6,noise(P,1.8,3))*.35); return gloss(c,P,R,-.7,.55,.66,.14,.7)
    a.rev(R,26,18,paint=p,tag='body')
    def husk(U,Vv): x=abs(U-.5)*2; c=grad(Vv,[(0,'#b99a5a'),(.5,'#e0cb90'),(1,'#d1b26e')]); vn=abs(((Vv*7-x*1.6)%1)-.5); c=mix(c,'#a5834a',(1-st(.03,.09,vn))*.6); return mix(c,'#a5834a',(1-st(.03,.09,x))*.7)
    a.fill(2,husk); a.swatch(1,GS)
    for i in range(5):
        t=i*TAU/5+.3; d=V(math.sin(t),0,math.cos(t)); a.tube([d*.12+V(0,1.95,0),d*.9+V(0,2.3,0),d*1.6+V(0,3.0,0),d*1.85+V(0,3.9,0)],[.25,.85,.8,.35,.03],[.05,.045,.04,.03,.02],reg=2,N=d*.5-V(0,1,0)+d*.01,seg=8,n=9)
    a.tube([(0,1.85,0),(0,2.6,0),(.1,3.6,0)],[.1,.07,.09],reg=1,n=5,seg=6); return a,{}
def jujube():
    a=Asset(); R=Rev(egg(1.5,3.6,p=.44))
    def p(P,T,S): c=grad(S,[(0,'#a9b848'),(.35,'#c4b850'),(1,'#b9c25a')]); c=mix(c,'#8f3a22',st(-.35,.35,.35*noise(P,1.3,8)+(.60-S)*2.2)*.92); d,_=dots(P,R(*fib(80,.04).T),.035); c=mix(c,'#e3cf8a',d*.6); return gloss(c,P,R,-.7,.55,.68,.2,.6)
    a.rev(R,28,20,paint=p,tag='body'); a.rev(R,28,20,xf=lambda v:v*V(-1,1,1)+V(3.3,.05,.5)); a.swatch(1,GS); a.fill(2,LF); top=V(1.6,5.0,.2); a.tube([(0,3.5,0),(.3,4.3,0),top],[.1,.07,.1],reg=1,n=6,seg=6); a.tube([(3.3,3.55,.5),(2.9,4.3,.4),top],[.1,.07,.1],reg=1,n=6,seg=6); leaf(a,top,(-1,0,.4),2.8,.8,droop=.55); leaf(a,top,(1,0,.1),2.4,.7,droop=.55); return a,{}
def hawthorn():
    a=Asset(); R=Rev([(0,.3),(.35,.12),(.8,.1),(1.2,.7),(1.25,1.3),(.95,1.95),(.4,2.15),(0,2.0)],lambda T,S:.025*np.cos(5*T)*sn(S)); a.swatch(1,GS); a.fill(2,LF); a.swatch(3,[(0,'#5a3a24'),(1,'#7a4a30')])
    pts=R(*fib(110,.03).T)
    def p(P,T,S): c=grad(S,[(0,'#9c1a22'),(.5,'#c4242a'),(1,'#b8282c')]); d,_=dots(P,pts,.045); c=mix(c,'#f0c08a',d*.85); return gloss(c,P,R,-.7,.52,.62,.16,.55)
    f=True; B=((0,0,0),(2.7,.1,.2),(1.3,0,2.3))
    for x,y,z in B:
        a.rev(R,28,18,paint=p if f else None,xf=lambda v:v+V(x,y,z),tag='body' if f else None); f=False
        for i in range(5): t=i*TAU/5; d=V(math.sin(t),0,math.cos(t)); a.tube([V(x,y+.25,z)+d*.12,V(x,y+.02,z)+d*.42],[.1,.03],reg=3,N=(0,1,.1),seg=4,n=3)
    top=V(1.3,4.3,.7)
    for b in B: b=V(*b)+V(0,2.0,0); a.tube([b,b*.5+top*.5+V(0,.15,0),top],[.075,.06,.08],reg=1,n=7,seg=6)
    a.tube([top,top+V(.1,.8,0)],[.09,.1],reg=1,n=3,seg=6); leaf(a,top+V(0,.3,0),(-1,0,.3),2.8,.95,droop=.5); leaf(a,top+V(0,.3,0),(1,0,.1),2.3,.8,droop=.5); return a,{}
def sugarapple():
    a=Asset(); pr=egg(3.85,8.0,a=1.05,b=.85); R0=Rev(pr); disp,c0=cells(R0,78,.16,.75,.012); R=Rev(pr,disp)
    def p(P,T,S): e,q=edge(R0(T,S),c0); c=grad(S,[(0,'#8aa84e'),(1,'#9cba5c')]); c=mix('#6b7d3a',c,st(.0,.22,e)); c=mix(c,'#efe8bc',(1-st(.0,.12,e))*.65); return mix(c,'#c4d690',(1-st(.05,.5,q))*.7)
    a.rev(R,72,48,paint=p,tag='body'); a.swatch(1,BR); a.tube([(0,8.0,0),(.05,9.0,0),(.4,10.0,0)],[.45,.28,.34],reg=1,n=6); return a,{}
def bayberry():
    a=Asset(); pr=egg(1.24,2.5); R0=Rev(pr); disp,c0=cells(R0,300,.09,.12,.004); R=Rev(pr,disp)
    def p(P,T,S): e,q=edge(R0(T,S),c0); c=grad(S,[(0,'#7a1430'),(.5,'#9c1c38'),(1,'#a82840')]); c=mix('#4a0c20',c,st(0,.05,e)); return mix(c,'#e0607a',(1-st(.0,.05,q))*.75)
    a.rev(R,60,44,paint=p,tag='body'); a.swatch(1,GS); a.fill(2,LF); a.tube([(0,2.45,0),(.03,3.0,0),(.2,3.6,0)],[.09,.06,.08],reg=1,n=5,seg=6); leaf(a,(.05,3.1,0),(1,0,.3),3.0,.55,droop=.55); leaf(a,(.05,3.1,0),(-1,0,.2),2.4,.48,droop=.5); return a,{}
def date():
    a=Asset(); L=5; R=Rev(egg(1.25,L,p=.42),lambda T,S:.04*np.cos(9*T+2*np.sin(S*7))*sn(S))
    def p(P,T,S): c=grad(S,[(0,'#5a2f18'),(.5,'#7a4322'),(1,'#8a5228')]); k=np.cos(9*T+2*np.sin(S*7)); c=mix(c,'#4a2412',st(.3,1,-k)*.6); c=mix(c,'#a8693a',st(.5,1,k)*.45); return gloss(c,P,R,UP+.5,.4,.62,.16,.5,'#ffe0b0')
    a.rev(R,36,24,paint=p,tag='body'); a.swatch(1,[(0,'#c49a5a'),(1,'#e0bd7a')]); a.tube([(0,4.85,0),(0,5.2,0)],[.42,.38,.25],reg=1,n=4,seg=9); return a,dict(lay=True)
F2=dict(plum=plum,apricot=apricot,fig=fig,papaya=papaya,coconut=coconut,mangosteen=mangosteen,rambutan=rambutan,longan=longan,loquat=loquat,starfruit=starfruit,guava=guava,jackfruit=jackfruit,lime=lime,grapefruit=grapefruit,pomelo=pomelo,mandarin=mandarin,kumquat=kumquat,cantaloupe=cantaloupe,honeydew=honeydew,raspberry=raspberry,blackberry=blackberry,mulberry=mulberry,cranberry=cranberry,goldenberry=goldenberry,jujube=jujube,hawthorn=hawthorn,bayberry=bayberry,date=date)
F2.update({'passion-fruit':passionfruit,'sugar-apple':sugarapple})
