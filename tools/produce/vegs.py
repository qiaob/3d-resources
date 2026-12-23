from kit import *
from fruits import UP,BR,GS,LF
def fronds(a,y0,n,L,reg=2,seed=1,spread=.35,wd=.5):
    i0=len(a.v); r=np.random.default_rng(seed)
    for i in range(n):
        t=i*TAU/n+r.uniform(-.3,.3); e=spread*(.4+r.uniform(0,.9)); d=V(math.sin(t),0,math.cos(t)); l=L*r.uniform(.8,1.1); b=V(0,y0,0)+d*.25; ax=V(0,math.cos(e),0)+d*math.sin(e); tip=b+ax*l+d*l*.12
        a.tube([b,b+ax*l*.5,tip],[.17,.12,.05],reg=1,seg=6,n=6)
        for k in np.linspace(.4,1,6):
            for q in(-1,1):
                p=b+ax*l*k*.97+d*l*.12*k*k; sd=np.cross(ax,d)*q; w=wd*(1.5-abs(k-.65)*1.3); a.tube([p,p+(sd*.8+ax*.7)*w,p+(sd*1.2+ax*1.5)*w],[.05,.32*wd,.03],[.04,.05,.02],reg=reg,N=d,seg=5,n=5)
    a.soft.update(range(i0,len(a.v)))
def carrot():
    a=Asset(); L=17.8; R=Rev([(0,0),(.12,.15),(.32,1.6),(.75,5),(1.2,9.5),(1.5,13.8),(1.6,16.3),(1.35,17.4),(.7,17.8),(0,17.55)],lambda T,S:.02*np.sin(S*70+3*np.sin(T*2))*st(.05,.2,S)*(1-st(.9,.97,S)))
    def p(P,T,S):
        c=grad(S,[(0,'#d9701c'),(.5,'#ee7f22'),(.93,'#f08a2c'),(1,'#8a7a34')]); k=np.sin(P[...,1]*4.6+1.2*np.sin(T*2+P[...,1]))+.7*noise(np.stack([np.cos(T)*2,P[...,1]*.8,np.sin(T)*2],-1),1.4,3); c=mix(c,'#c65a12',st(1.0,1.35,k)*.65); return gloss(c,P,R,UP+.5,.55,.8,.18,.42)
    a.rev(R,26,34,paint=p,tag='body'); a.swatch(1,GS); a.swatch(2,[(0,'#4a9438'),(1,'#79bd52')]); fronds(a,17.4,7,9,wd=.75); return a,dict(lay=True)
def daikon():
    a=Asset(); L=35; R=Rev([(0,0),(.1,.6),(.35,2.2),(1.5,5),(2.7,9),(3.2,15),(3.25,24),(3.1,31),(2.5,34),(1.4,35),(0,34.8)],lambda T,S:.01*np.sin(S*40+T))
    def p(P,T,S):
        c=grad(S,[(0,'#e9e2cf'),(.3,'#f8f5ea'),(.68,'#f4f5e2'),(.84,'#c3dc8c'),(1,'#8fbf5a')]); k=np.sin(P[...,1]*1.9+np.sin(T*2)*1.3)+.8*noise(np.stack([np.cos(T)*2.5,P[...,1]*.5,np.sin(T)*2.5],-1),1.2,5); c=mix(c,'#cfc6a6',st(1.15,1.45,k)*.6*(1-st(.75,.9,S))); return gloss(c,P,R,UP+.5,.5,.75,.4,.6)
    a.rev(R,28,34,paint=p,tag='body'); a.swatch(1,[(0,'#dfe9b8'),(1,'#8cbf55')]); a.fill(2,LF); r=np.random.default_rng(1)
    for i in range(8):
        t=i*TAU/8; d=V(math.sin(t),0,math.cos(t)); b=V(0,34.5,0)+d*.7; l=11*r.uniform(.8,1.1); e=.45*r.uniform(.5,1.2); ax=V(0,math.cos(e),0)+d*math.sin(e); a.tube([b,b+ax*l*.5,b+ax*l],[.42,.3,.2],reg=1,seg=7,n=6)
        a.tube([b+ax*l*.4,b+ax*l*.75+d*.3,b+ax*l*1.15+d*1.4],[.2,1.5,1.2,.1],[.1,.12,.1,.04],reg=2,N=np.cross(np.cross(ax,d),ax),seg=8,n=9)
    return a,dict(lay=True)
def potato():
    a=Asset(); L=12.1; W=lambda P:P*(1+.05*noise(P,.35,3)[...,None])*V(1.03,1,.93); R=Rev(egg(2.92,L,p=.40),warp=lambda P:W(P-V(0,6,0))+V(0,6,0)); eyes=R(*np.array([(.4,.3),(1.6,.62),(3.0,.4),(4.4,.35),(5.2,.68),(5.0,.5),(3.7,.75),(2.3,.2),(0,.8),(5.9,.12)]).T)
    def p(P,T,S):
        c=grad(S,[(0,'#c79a58'),(.5,'#d7ad68'),(1,'#c99c5a')]); c=mix(c,'#b98a48',st(.3,1.6,noise(P,1.1,6))*.55); d,_=dots(P,R(*fib(260,.03).T),.06); c=mix(c,'#94692f',d*.6); q=(P-0); d,_=dots(P*V(1,1.0,1),eyes,.34,.4); c=mix(c,'#9a7038',d*.6); d,_=dots(P+V(0,.12,0),eyes,.17,.4); c=mix(c,'#6e4c22',d*.8); return gloss(c,P,R,UP+.5,.5,.65,.5,.25)
    a.rev(R,32,28,paint=p,tag='body'); return a,dict(lay=True)
def sweetpotato():
    a=Asset(); L=12.7; R=Rev([(0,0),(.15,.1),(.45,.9),(1.5,2.8),(2.4,5.2),(2.5,7.4),(1.9,9.8),(.8,11.8),(.3,12.5),(0,12.7)],lambda T,S:.05*np.cos(3*T+S*4)*np.sin(PI*S),warp=lambda P:P+np.stack([.35*np.sin(P[...,1]*.42),0*P[...,1],.25*np.sin(P[...,1]*.5+1)],-1))
    def p(P,T,S):
        c=grad(S,[(0,'#8f3f4a'),(.3,'#b5505c'),(.7,'#b9525c'),(1,'#8a3a42')]); c=mix(c,'#d6808a',st(.3,1.6,noise(P,.9,4))*.4); sp=R(*fib(70,.05,8).T); d,_=dots(P*V(.42,1,.42),sp*V(.42,1,.42),.055,.4); c=mix(c,'#74303a',d*.65); return gloss(c,P,R,UP+.5,.45,.6,.32,.3)
    a.rev(R,28,30,paint=p,tag='body'); return a,dict(lay=True)
def calyx(a,y,n,L,w,reg=2,up=.3,droop=.6,th=.08,rot=0):
    for i in range(n): t=i*TAU/n+rot; leaf(a,(0,y,0),(math.sin(t),0,math.cos(t)),L*(1+.08*(i%2)),w,reg=reg,up=up,droop=droop,th=th,n=8,seg=6)
def tomato():
    a=Asset(); R=Rev([(0,.12),(.8,.02),(2.1,.4),(3.15,1.7),(3.3,2.9),(2.9,4.3),(1.9,5.15),(1.0,5.2),(.4,4.95),(0,4.75)],lambda T,S:.028*np.cos(6*T+.3)*st(.35,.95,S)*(1-st(.97,1,S)))
    def p(P,T,S): c=grad(S,[(0,'#cf2a1c'),(.5,'#e23524'),(.88,'#ea4a2c'),(1,'#c9a03c')]); c=mix(c,'#f0643a',st(.2,1.6,noise(P,.5,3))*.35); return gloss(gloss(c,P,R,-.7,.60,.70,.42,.7),P,R,.9,.3,.36,.25,.18)
    a.rev(R,40,24,paint=p,tag='body'); a.fill(2,LF); a.swatch(1,GS); calyx(a,4.98,6,2.5,.42,up=.22,droop=.42); a.tube([(0,4.8,0),(.05,5.6,0),(.35,6.3,0)],[.24,.17,.22],reg=1,n=6); return a,{}
def eggplant():
    a=Asset(); L=26; R=Rev([(0,0),(1.1,.15),(2.1,1.5),(2.5,4.5),(2.4,9),(2.15,15),(1.85,20),(1.6,24),(1.3,25.6),(0,26)],warp=bend(L,.45))
    def p(P,T,S): c=grad(S,[(0,'#3d1a55'),(.5,'#4c2268'),(.9,'#5a2c78'),(1,'#a68ab8')]); c=mix(c,'#6b3a8a',st(.4,1.7,noise(P*V(1,.25,1),.8,3))*.35); return gloss(c,P,R,UP+.5,.25,.72,.26,.55)
    a.rev(R,28,32,paint=p,tag='body'); w=bend(L,.45); a.fill(2,leafpaint('#3f6a30','#5d8f42','#8fbb62',3)); a.swatch(1,GS)
    for i in range(6): t=i*TAU/6; d=V(math.sin(t),0,math.cos(t)); a.tube(w(np.array([d*.3+V(0,26.2,0),d*1.55+V(0,25.6,0),d*1.95+V(0,23.6,0),d*2.05+V(0,21.6-(i%2),0)])),[.75,1.0,.7,.05],[.12,.14,.1,.03],reg=2,N=d+V(0,.5,0),seg=6,n=8)
    a.tube(w(np.array([(0,25.8,0),(0,27.2,0),(.2,29,0)])),[.75,.5,.45,.6],reg=1,n=7); return a,dict(lay=True,flip=True)
def cucumber():
    a=Asset(); L=21; pts=fib(150,.03,5); R0=Rev(egg(2.0,L,p=.22),warp=bend(L,.28)); c0=R0(*pts[(pts[:,1]>.05)&(pts[:,1]<.95)].T); R=R0
    def p(P,T,S):
        c=grad(S,[(0,'#9cc05a'),(.12,'#4f8f3a'),(.5,'#3a7a32'),(1,'#2c6229')]); k=np.cos(9*T+.5*np.sin(S*9)); c=mix(c,'#8fbf5c',st(.75,1,k)*.6*(1-st(.35,.75,S))); d,_=dots(P,c0,.2,.4); c=mix(c,'#255422',d*.7); d,_=dots(P,c0,.09,.3); c=mix(c,'#c5dd92',d*.9); return gloss(c,P,R,UP+.5,.3,.7,.2,.4)
    a.rev(R,28,30,paint=p,tag='body'); w=bend(L,.28); a.swatch(1,GS); a.tube(w(np.array([(0,20.9,0),(0,21.7,0),(.15,22.6,0)])),[.35,.25,.3],reg=1,n=5)
    n=0
    for q in c0: 
        d=q-w(np.array([[0,np.clip(q[1],1,20),0]]))[0]; d/=np.linalg.norm(d); a.tube([q-d*.05,q+d*.10],[.13,.09,.02],reg=1,N=(.3,.9,.2),seg=5,n=3,vr=(.6,1)); n+=1
    return a,dict(lay=True,flip=True)
def bittermelon():
    a=Asset(); L=30; w=bend(L,.3); B=lambda T,S:S*24+ .5*np.floor(T/TAU*11+.5)
    def disp(T,S): e=st(.03,.14,S)*(1-st(.9,.98,S)); return e*(.075*np.cos(11*T)+.075*np.cos(TAU*(S*17+.35*np.cos(3*T)+.2*np.sin(5*T)))*st(-.6,.7,np.cos(11*T+PI*0)))
    R=Rev([(0,0),(.35,.25),(1.0,1.6),(2.1,4.5),(2.65,9),(2.75,16),(2.4,22),(1.6,26.5),(.8,29.3),(0,30)],disp,warp=w)
    def p(P,T,S): h=disp(T,S)/.15; c=mix('#6fa83e','#a5d265',st(-.6,.8,h)); c=mix(c,'#d3eb9a',st(.55,1.0,h)*.55); c=mix(c,'#5c9438',st(.9,1,S)*.6+(1-st(0,.06,S))*.4); return gloss(c,P,R,UP+.5,.3,.7,.22,.22)
    a.rev(R,66,84,paint=p,tag='body'); a.swatch(1,GS); a.tube(w(np.array([(0,29.6,0),(0,31,0),(.4,32.8,0)])),[.6,.3,.25,.32],reg=1,n=7); return a,dict(lay=True,flip=True)
def bellpepper():
    a=Asset(); R=Rev([(0,.75),(.6,.3),(1.5,.0),(2.45,.6),(2.95,2.4),(3.2,4.6),(3.05,6.1),(2.2,7.0),(1.2,6.75),(.6,6.15),(0,6.0)],lambda T,S:(.10*abs(np.cos(2*T))**.8-.05)*np.sin(PI*np.clip(S,.0,1))**.5,lambda T,S:.35*np.cos(4*T)*np.exp(-((S-.8)/.14)**2)-.25*np.cos(4*T)*np.exp(-((S-.12)/.1)**2))
    def p(P,T,S): c=grad(S,[(0,'#c01f1c'),(.5,'#dc2a22'),(.85,'#e2382a'),(1,'#8f8a30')]); c=mix(c,'#9c1518',(1-st(0,.35,abs(np.cos(2*T))))*.45*st(.05,.2,S)); return gloss(gloss(c,P,R,-.62,.35,.66,.28,.7),P,R,.75,.4,.6,.16,.3)
    a.rev(R,48,28,paint=p,tag='body'); a.swatch(1,[(0,'#4d8a30'),(1,'#7fb54a')]); a.tube([(0,5.9,0),(0,6.5,0),(.1,7.6,0),(.55,8.7,0)],[1.15,.75,.42,.38,.55],reg=1,n=9,seg=10); return a,dict(sc=.925)
def chili():
    a=Asset(); L=13; w=bend(L,.7); R=Rev([(0,0),(.12,.35),(.35,2.2),(.62,5),(.82,8),(.9,10.8),(.85,12.3),(.5,12.95),(0,13)],lambda T,S:.05*np.sin(S*16+2*T)*np.sin(PI*S),warp=w)
    def p(P,T,S): c=grad(S,[(0,'#a8141a'),(.5,'#d3221f'),(1,'#dd3a22')]); c=mix(c,'#9c1016',st(.5,1.5,noise(P*V(1,.4,1),2,3))*.35); return gloss(c,P,R,UP+.5,.3,.8,.1,.7)
    a.rev(R,22,32,paint=p,tag='body'); a.swatch(1,GS); a.tube(w(np.array([(0,12.3,0),(0,12.9,0),(0,13.4,0),(.1,14.6,0),(.6,16.2,0)])),[1.0,.95,.4,.22,.2,.3],reg=1,n=12,seg=9); return a,dict(lay=True,flip=True)
def onion():
    a=Asset(); R=Rev([(0,.15),(.5,.1),(1.6,.5),(2.85,1.7),(3.2,3.0),(2.8,4.4),(1.7,5.5),(.85,6.2),(.5,7.0),(.42,7.7),(.25,8.0),(0,7.9)],lambda T,S:.02*np.cos(9*T)*st(.6,.95,S))
    def p(P,T,S): c=grad(S,[(0,'#b5762e'),(.35,'#d9963e'),(.65,'#dd9c44'),(.85,'#c98a3c'),(1,'#a87a40')]); k=np.cos(17*T+1.5*np.sin(S*3+T))*.6+np.cos(41*T)*.5; c=mix(c,'#a8621f',st(.55,1.05,k)*.55); c=mix(c,'#f0bc6c',st(.5,1.05,-k)*.35); return gloss(c,P,R,-.7,.50,.60,.42,.5)
    a.rev(R,36,30,paint=p,tag='body'); a.swatch(1,[(0,'#d8c49a'),(1,'#a68a5a')]); r=np.random.default_rng(1)
    for i in range(14): t=i*TAU/14; d=V(math.sin(t),0,math.cos(t)); l=r.uniform(.5,.9); a.tube([d*.3+V(0,.25,0),d*(.4+l*.4)+V(0,-.05,0),d*(.5+l)+V(0,-.1+r.uniform(0,.15),0)],[.07,.05,.02],reg=1,N=(0,1,.1),seg=5,n=4)
    return a,{}
def garlic():
    a=Asset(); 
    def disp(T,S): return .13*(abs(np.cos(3.5*T))**.6-.6)*np.sin(PI*np.clip(S/.68,0,1))**.6
    R=Rev([(0,.25),(.5,.12),(1.4,.25),(2.3,1.1),(2.45,2.0),(2.0,3.0),(1.15,3.8),(.6,4.5),(.42,5.4),(.4,6.2),(.3,6.45),(0,6.4)],disp)
    def p(P,T,S): c=grad(S,[(0,'#e6dccb'),(.4,'#f7f2e8'),(.75,'#f2eadd'),(1,'#d9c7a8')]); k=np.cos(28*T+np.sin(S*5)*2); c=mix(c,'#c7a2c0',st(.7,1,k)*.38*np.sin(PI*S)); c=mix(c,'#cdbfae',(1-st(0,.4,abs(np.cos(3.5*T))))*.6*np.sin(PI*np.clip(S/.7,0,1))); return gloss(c,P,R,-.75,.42,.52,.3,.6)
    a.rev(R,56,30,paint=p,tag='body'); a.swatch(1,[(0,'#cdb78c'),(1,'#a58a5c')]); 
    for i in range(12): t=i*TAU/12; d=V(math.sin(t),0,math.cos(t)); a.tube([d*.2+V(0,.3,0),d*.45+V(0,.02,0),d*.8+V(0,0,0)],[.06,.05,.02],reg=1,N=(0,1,.1),seg=5,n=4)
    return a,{}
def ginger():
    a=Asset(); 
    def pc(P,T,S,k=1): c=grad(S,[(0,'#c99a55'),(.5,'#d9ae68'),(1,'#cfa05a')]); r=abs(((P[...,1]*1.1+.15*np.sin(T*3))%1)-.5); c=mix(c,'#a87636',(1-st(.03,.11,r))*.7); return mix(c,'#b98946',st(.4,1.6,noise(P,1.6,4))*.4)
    L=10; R=Rev(egg(1.65,L,p=.32),lambda T,S:.10*np.sin(S*13+.6)+.03*np.cos(3*T),warp=lambda P:P*V(1,1,.8)+np.stack([.45*np.sin(P[...,1]*.7),0*P[...,1],0*P[...,1]],-1)); a.rev(R,26,30,paint=lambda P,T,S:gloss(pc(P,T,S),P,R,UP+.5,.45,.6,.3,.25),tag='body')
    def lobe(b,d,l,r,sc=.85):
        d=V(*d);d/=np.linalg.norm(d); q=Rev(egg(r,l,p=.36),lambda T,S:.09*np.sin(S*9+1)); z=np.cross(V(0,0,1),d); z/=np.linalg.norm(z)+1e-9; x=np.cross(d,z); M=np.stack([z,d,x*sc],1); a.rev(q,16,14,xf=lambda v:v@M.T+V(*b))
    lobe((-.6,2.2,0),(-1,.25,.1),3.6,1.15); lobe((-2.9,2.9,.2),(-.35,1,.1),2.6,.85); lobe((.6,3.9,.1),(1,-.35,.1),3.0,1.05); lobe((-.4,6.4,0),(-1,.55,-.1),3.4,1.05); lobe((.9,7.6,.1),(1,.5,.1),2.6,.95); lobe((2.6,3.0,.2),(.5,-1,0),1.9,.75)
    return a,dict(lay=True)
def lotus():
    a=Asset(); 
    def pc(P,T,S): c=grad(S,[(0,'#b08a5c'),(.08,'#e3cba0'),(.5,'#eedbb6'),(.92,'#e3cba0'),(1,'#a87f52')]); c=mix(c,'#c9a878',st(.5,1.6,noise(P*V(1,.4,1),.9,3))*.5); d,_=dots(P,R(*fib(150,.04).T),.09); return mix(c,'#a07a4c',d*.6)
    R=Rev([(2.55,0),(2.8,.7),(3.1,2.6),(3.25,6.5),(3.1,10.5),(2.2,13.2),(1.25,14.2),(1.3,14.4),(0,14.5)],smooth=False); a.rev(R,28,26,paint=lambda P,T,S:gloss(pc(P,T,S),P,R,UP+.5,.4,.65,.4,.4),tag='body')
    a.rev(R,28,24,xf=lambda v:(v*V(.88,-.9,.88))+V(0,27.2,0)); 
    def cut(U,Vv):
        x,y=(U-.5)*2,(Vv-.5)*2; r=np.hypot(x,y); c=mix(hx('#f8eed6')+0*x[...,None],'#d9bd8e',st(.86,.97,r)); 
        for i in range(8): t=i*TAU/8; d=np.hypot((x-.54*math.cos(t)),(y-.54*math.sin(t))); c=mix(c,'#8a6440',1-st(.135,.165,d)); c=mix(c,'#5f4228',1-st(.08,.13,d))
        d=np.hypot(x,y); return mix(mix(c,'#8a6440',1-st(.09,.12,d)),'#5f4228',1-st(.05,.08,d))
    a.fill(2,cut)
    for y,s,rr in((.0,-1,2.55),(27.2,1,2.24)):
        th=np.linspace(0,TAU,25); v=[V(0,y+s*.12,0)]+[V(rr*k*math.sin(t),y+s*(.12-.1*(k>.99)),rr*k*math.cos(t)) for k in(.9,1.) for t in th]; uv=[(.5,.5)]+[(.5+.5*k*math.sin(t),.5+.5*k*math.cos(t)) for k in(.9,1.) for t in th]; f=[(0,1+i,2+i) for i in range(24)]+[q for i in range(24) for q in((1+i,26+i,27+i),(1+i,27+i,2+i))]
        v=np.array(v); f=np.array(f); n=np.cross(v[2]-v[1],v[0]-v[1]); 
        back=np.array([[0,y-s*.3,0]]); v=np.r_[v,back]; uv=np.array(uv+[(.02,.02)]); a.add(v,np.r_[f,[(26+i,51,27+i) for i in range(24)]],a.uvmap(2,uv[:,0],uv[:,1]))
    a.swatch(1,[(0,'#7a5432'),(1,'#a07a4c')])
    for i in range(12): t=i*TAU/12; d=V(math.sin(t),0,math.cos(t)); a.tube([d*1.0+V(0,14.25,0),d*1.5+V(0,14.3,0),d*2.1+V(0,14.2+.5*math.sin(i*2),0)],[.12,.08,.03],reg=1,N=(0,1,.1),seg=5,n=4)
    return a,dict(lay=True)
def broccoli():
    a=Asset(); r=np.random.default_rng(5); 
    def bump(T,S): return .07*noise(np.stack([np.sin(T)*np.sin(PI*S),np.cos(PI*S),np.cos(T)*np.sin(PI*S)],-1)*1.,6.5,2)
    R=Rev(egg(1,2),bump)
    def p(P,T,S): c=grad(S,[(0,'#2f6a34'),(.45,'#3f8a3f'),(1,'#5aa84c')]); d,_=dots(P,R(*fib(900,.0).T),.036,.5); c=mix(c,'#7cc45e',d*.75); return mix(c,'#22532a',st(.5,1.8,-noise(P,6.5,2))*.3)
    C=[(0,13.6,0,3.0)]+[(3.5*math.sin(i*TAU/6),12.6,3.5*math.cos(i*TAU/6),2.5) for i in range(6)]+[(5.2*math.sin(i*TAU/10+.3),10.6+.4*(i%2),5.2*math.cos(i*TAU/10+.3),1.9) for i in range(10)]
    for i,(x,y,z,q) in enumerate(C): ang=r.uniform(0,TAU); c,s=math.cos(ang),math.sin(ang); a.rev(R,18,13,paint=p if i==0 else None,xf=lambda v:(v-V(0,1,0))@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T*q*V(1,.92,1)+V(x,y,z))
    a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#dfe9b4'),(.05,'#a9c878'),(1,'#8fbb62')]),'#cbe09a',st(.6,1,np.cos(U*30))*.35)); a.fill(2,LF)
    a.tube([(0,0,0),(0,3,0),(0,7,0),(0,11,0)],[1.9,1.75,1.8,2.6],reg=1,seg=14,n=10)
    for i in range(10): t=i*TAU/10+.3; d=V(math.sin(t),0,math.cos(t)); a.tube([d*1.0+V(0,5.2+.5*(i%2),0),d*2.8+V(0,8,0),d*4.9+V(0,10.4,0)],[.7,.6,.75],reg=1,seg=8,n=6,vr=(.2,1))
    for t in(.9,3.6): d=V(math.sin(t),0,math.cos(t)); leaf(a,d*1.6+V(0,4.2,0),d+V(0,.6,0),5.0,1.2,up=.7,droop=.5,th=.1)
    a.info['body']=V(14,17,14); return a,{}
def napa():
    a=Asset(); H0=32
    def lp(U,Vv):
        x=abs(U-.5)*2; rib=.62*(1-Vv)**.75+.05; m=1-st(rib-.05,rib+.06,x); g=grad(Vv,[(0,'#dfeaa8'),(.4,'#b9d76a'),(.75,'#8cc04a'),(1,'#6cab3c')]); k=abs(((Vv*7-x*2.0)%1)-.5); g=mix(g,'#dcefa6',(1-st(.03,.09,k))*.7); c=mix(g,grad(Vv,[(0,'#fbfaf0'),(.7,'#f2f5dc'),(1,'#d9eaa6')]),m); return mix(c,'#d3dcb4',(1-st(.0,.03,abs(((U*16)%1)-.5)))*m*.5*(1-Vv))
    a.fill(2,lp); core=Rev(egg(5.4,29.6,p=.40)); a.rev(core,24,18,reg='body',paint=lambda P,T,S:grad(S,[(0,'#f3f3dc'),(.5,'#d5e69a'),(1,'#a9d05e')])); a.info['core']=V(0,0,0)
    r=np.random.default_rng(2); k=0
    for n,rad,hh,w,op in((3,5.9,32,2.5,-.42),(3,7.0,31.8,2.4,-.16),(4,8.1,30.6,2.0,-.02),(4,9.2,27.6,1.8,.07)):
        for i in range(n):
            t0=i*TAU/n+k*.7; k+=1
            def fn(U,Vv,t0=t0,rad=rad,hh=hh*r.uniform(.96,1.0),w=w,op=op,ph=r.uniform(0,6)):
                x=(U-.5)*2; wd=w*(.62+.38*np.sin(np.clip(Vv,0,1)*PI*.62)); T=t0+x*wd/2; top=1-.10*x**2; y=hh*Vv*top; pr=np.interp(Vv,[0,.12,.4,.7,.9,1],[.42,.72,.98,1.0,.84,.62])+op*st(.55,1,Vv); q=(rad*pr+.42*x*np.clip(Vv*5,.25,1))*(1+.018*np.sin(9*x+ph)*Vv**2+.035*np.sin(21*x+ph)*st(.72,1,Vv)); return np.stack([q*np.sin(T),y+.35*np.sin(17*x+ph)*st(.75,1,Vv),q*np.cos(T)],-1)
            a.sheet(fn,17,16,.35,reg=2)
    a.swatch(1,[(0,'#e9e4c8'),(1,'#f6f4e4')]); a.tube([(0,-.5,0),(0,1.2,0)],[2.6,3.4,3.6],reg=1,seg=16,n=4); return a,dict(sc=1.07)
def cabbage():
    a=Asset(); RR=7.0
    def lp(U,Vv):
        x=(U-.5)*2; c=grad(Vv,[(0,'#d9eab4'),(.4,'#a9d07c'),(1,'#83b95c')]); m=1-st(.03,.07+.05,abs(x)/(1.15-Vv)); 
        for q in(.12,.30,.48,.66,.82): y=q+abs(x)*.42; m=np.maximum(m,(1-st(.006,.022,abs(Vv-y)))*(1-st(.75,.95,abs(x)))*.85)
        c=mix(c,'#eef6d2',m*.85); return mix(c,'#6fa84c',st(.88,1,np.maximum(abs(x),Vv))*.4)
    a.fill(2,lp); S0=Rev(egg(RR*.97,RR*1.86)); a.rev(S0,32,20,paint=lambda P,T,S:grad(S,[(0,'#cfe3a0'),(1,'#a9d07c')]),tag='core'); r=np.random.default_rng(6); c=V(0,RR*.95,0)
    for i,(t0,rad,span,top,op) in enumerate([(0,1.0,2.3,1.12,0),(2.1,1.012,2.3,1.1,0),(4.2,1.024,2.3,1.08,0),(1.0,1.04,2.1,.95,.02),(3.1,1.05,2.1,.93,.02),(5.2,1.06,2.1,.92,.02),(.3,1.09,1.9,.72,.12),(2.5,1.10,1.9,.70,.16),(4.6,1.10,1.9,.72,.13)]):
        def fn(U,Vv,ph=r.uniform(0,6)):
            x=(U-.5)*2; ph0=PI*(1-.02)-Vv*PI*top*.86*(1-.10*x**2); T=t0+x*span/2*np.sin(np.clip(Vv*1.15+.12,0,1)*PI*.5); q=RR*rad*(1+op*st(.55,1,Vv)*1.2+.012*np.sin(8*x+ph)*Vv+.03*np.sin(13*x+5*Vv+ph)*st(.8,1,np.maximum(abs(x),Vv))); s=np.sin(ph0); return c+np.stack([q*s*np.sin(T),q*np.cos(ph0)*.95,q*s*np.cos(T)],-1)
        a.sheet(fn,17,17,.16,reg=2)
    a.swatch(1,[(0,'#e9e6cc'),(1,'#cfdca0')]); a.tube([(0,-.6,0),(0,.8,0)],[1.5,1.6,1.9],reg=1,seg=14,n=4); return a,dict(sc=.9)
def corn():
    a=Asset(); L=20; nr=16; nk=38
    def cell(T,S): v=S*nk; u=T/TAU*nr; return ((u)%1)-.5,((v+.5*(np.floor(u)%2))%1)-.5
    R=Rev([(0,0),(.7,.1),(1.35,1.0),(1.95,3.5),(2.3,8),(2.4,14),(2.25,18.5),(1.5,19.8),(0,20)][::1],lambda T,S:.05*abs(np.cos(nr/2*T))**.5-.02)
    def p(P,T,S): x,y=cell(T,S); m=np.minimum(.5-abs(x),(.5-abs(y))*1.0); c=grad(S,[(0,'#f6d862'),(.5,'#f9cf3c'),(1,'#f3bd2c')]); k=noise(np.stack([np.floor(T/TAU*nr)*1.7,np.floor(S*nk+.5*(np.floor(T/TAU*nr)%2))*1.3,0*S],-1),1.7,3); c=mix(c,'#fbe38a',st(0,1.6,k)*.5); c=mix('#c98a18',c,st(.03,.14,m)); return mix(c,'#fff3bd',(1-st(.05,.13,np.hypot(x+.12,(y-.14))))*.7)
    a.rev(R,64,40,paint=lambda P,T,S:p(P,T,S),tag='body'); 
    a.fill(2,lambda U,Vv:mix(grad(Vv,[(0,'#dce8a4'),(.4,'#9cc65a'),(1,'#6fa53e')]),'#5a9034',st(.6,1,np.cos(U*TAU*9))*.45)); a.swatch(1,[(0,'#c9d98c'),(1,'#a5c465')]); a.swatch(3,[(0,'#e2c98a'),(1,'#a8682e')])
    a.info['ear']=V(20,0,0)
    # 果柄端在 +Y(20), 剥开的苞叶
    for i,(t0,op,l) in enumerate([(0.0,1.0,15),(1.25,1.3,14),(2.5,.55,16),(3.8,.35,17),(5.05,.8,15.5)]):
        def fn(U,Vv,ph=i):
            x=(U-.5)*2; w=np.interp(Vv,[0,.15,.5,.85,1],[1.1,1.9,1.9,1.1,.08]); y=20.3-l*Vv*math.cos(op*.35)+0*x; rr=np.interp(Vv,[0,.12,.3],[1.2,2.35,2.6])+op*2.6*Vv**1.6*1.6; T=t0+x*w/2*2.4/np.maximum(rr,1.2)*1.25; return np.stack([rr*np.sin(T),y+.0*x,rr*np.cos(T)],-1)
        a.sheet(fn,9,14,.14,reg=2)
    a.tube([(0,19.6,0),(0,21,0),(0,23,0)],[1.2,.95,.95],reg=1,seg=12,n=5); r=np.random.default_rng(3)
    for i in range(12): t=i*TAU/12; d=V(math.sin(t),0,math.cos(t)); a.tube([d*.3+V(0,.3,0),d*.6+V(0,-1.0,0),d*(1.0+r.uniform(0,.8))+V(0,-2.2-r.uniform(0,.8),0)],[.07,.06,.03],reg=3,N=d,seg=5,n=6)
    return a,dict(lay=True)
def pumpkin():
    a=Asset(); n=10; g=lambda T:abs(np.sin(n/2*T))**.65
    R=Rev([(0,1.2),(1.2,.5),(3.4,.05),(6.6,1.6),(8.5,5.2),(8.35,8.2),(6.6,11.2),(4.0,12.3),(2.0,11.6),(0,10.6)],lambda T,S:(.13*g(T)-.10)*np.sin(PI*np.clip(S,0,1))**.4)
    def p(P,T,S): c=grad(S,[(0,'#d9701a'),(.5,'#ef8a22'),(.9,'#ee8c26'),(1,'#a5792c')]); c=mix('#b9540f',c,st(.12,.6,g(T))); c=mix(c,'#f9a944',st(.75,1,g(T))*.4+st(.4,1.7,noise(P,.4,3))*.25); return gloss(c,P,R,-.63,.55,.70,.7,.42)
    a.rev(R,70,28,paint=p,tag='body'); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#6f8a3a'),(1,'#9a9a55')]),'#54702c',st(.3,1,np.cos(U*22))*.5)); a.fill(2,LF); a.tube([(0,10.4,0),(0,12.2,0),(.5,14.2,0),(1.7,15.6,0)],[2.1,1.15,.85,1.05],reg=1,seg=10,n=9); return a,{}
def shiitake():
    a=Asset(); w=lambda P:P
    R=Rev([(0,2.55),(.7,2.6),(1.7,2.35),(2.35,2.05),(2.68,2.1),(2.75,2.45),(2.35,3.35),(1.4,4.1),(0,4.4)])
    seed=np.array([(t,s) for t,s in fib(120,.05,4)]); 
    def p(P,T,S):
        q=P-V(0,2.2,0); top=st(.48,.54,S); c=grad(S,[(0,'#f3e6c6'),(.40,'#e8d3a6'),(.50,'#8a5a34'),(.7,'#9a663a'),(1,'#7a4a2a')]); c=mix(c,'#c9a878',(1-top)*st(.2,1,np.cos(60*T))*.75*st(.03,.12,S)); 
        sp=R(*np.array([(t,s) for t,s in fib(210,.012,4) if .53<s<.93]).T); d,i=dots(P,sp,.085,.35); c=mix(c,'#f0dcb0',d*.8*(.35+.65*((i*7)%5)/4)*(1-st(.72,.97,S)*.6)); return gloss(c,P,R,-.7,.72,.8,.24,.3)
    a.rev(R,40,34,paint=p,tag='body'); a.fill(1,lambda U,Vv:mix(grad(Vv,[(0,'#c9a878'),(.3,'#efe0c0'),(1,'#e3cda0')]),'#cdb084',st(.5,1,np.cos(U*26))*.4)); a.tube([(.15,0,0),(0,1.2,0),(0,2.8,0)],[.62,.55,.6,.75],reg=1,seg=12,n=8); return a,{}
G=dict(carrot=carrot,daikon=daikon,potato=potato,tomato=tomato,eggplant=eggplant,cucumber=cucumber,onion=onion,garlic=garlic,ginger=ginger,broccoli=broccoli,cabbage=cabbage,corn=corn,pumpkin=pumpkin,shiitake=shiitake)
G.update({'sweet-potato':sweetpotato,'bitter-melon':bittermelon,'bell-pepper':bellpepper,'chili-pepper':chili,'lotus-root':lotus,'napa-cabbage':napa})
