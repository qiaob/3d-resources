"""示范头发：头壳加一束束发片，贴着头型生成，绑在 head 骨骼上。换体型后重新生成即可贴合。"""
import numpy as np,math
from scipy.interpolate import PchipInterpolator,CubicSpline
from cage import head_fn,A
PI=math.pi
F_=((-46,7.3,.10),(-29,7.7,.115),(-11,7.35,.12),(9,7.75,.12),(27,7.4,.115),(45,7.2,.10)); G_=((-50,6.2,.09),(-34,7.6,.11),(-17,7.75,.115),(0,7.6,.115),(17,7.75,.115),(34,7.6,.11),(50,6.2,.09))
STYLE=dict(short=dict(back=1.9,side=5.0,puff=.050,front=F_,down=0,flare=.045),bob=dict(back=.4,side=1.2,puff=.058,front=G_,down=.10,flare=0),long=dict(back=.4,side=1.0,puff=.060,front=G_,down=.95,flare=0),
 tuft=dict(back=2.6,side=5.6,puff=.050,front=((-30,8.6,.10),(-10,8.3,.11),(10,8.6,.11),(30,8.5,.10)),down=0,flare=.02),receding=dict(back=2.0,side=4.6,puff=.046,front=(),down=0,flare=.02),bun=dict(back=2.2,side=4.0,puff=.050,front=((-52,8.6,.13),(-28,9.3,.14),(28,9.3,.14),(52,8.6,.13)),down=0,flare=-.01))
U_=((-52,8.3,.12),(-34,8.0,.12),(-14,8.6,.12),(6,7.7,.13),(26,7.5,.13),(46,7.0,.12)); K_=((-44,7.6,.09),(-28,8.0,.10),(-12,7.6,.10),(4,8.1,.10),(20,7.5,.10),(34,8.0,.10),(48,7.4,.09)); M_=((-54,7.0,.11),(-38,8.6,.13),(-20,9.4,.14),(20,9.4,.14),(38,8.6,.13),(54,7.0,.11))
STYLE.update(spiky=dict(back=2.1,side=5.2,puff=.052,front=K_,down=0,flare=.075),sidepart=dict(back=1.9,side=5.2,puff=.050,front=U_,down=0,flare=.012),
 ponytail=dict(back=2.6,side=3.6,puff=.055,front=G_,down=0,flare=-.012,locks=1,tails=((180,8.2,.80,.105,.06),)),lowtail=dict(back=2.4,side=3.4,puff=.050,front=M_,down=0,flare=-.012,locks=1,tails=((180,2.6,.72,.105,-.03),)),
 twin=dict(back=2.2,side=3.4,puff=.055,front=G_,down=0,flare=-.012,tails=((106,6.2,.62,.095,.10),(-106,6.2,.62,.095,.10))),puffs=dict(back=2.6,side=4.2,puff=.056,front=((-34,7.9,.10),(-12,7.7,.11),(12,7.7,.11),(34,7.9,.10)),down=0,flare=-.012,buns=((118,10.2,.135),(-118,10.2,.135))),
 oldbun=dict(back=2.0,side=4.0,puff=.050,front=M_,down=0,flare=-.012,buns=((180,8.4,.165),)))
for _k,_b in(('short',3.0),('tuft',4.0),('receding',2.6)): STYLE[_k+'0']=STYLE[_k]|dict(back=_b)  # 白模用的短一点的版本
def make(C,B,style,color='#54443c',beard=False):
    S=STYLE[style]; H,Z=head_fn(B['head']); V=[];F=[]
    def tube(P,wd,th,out,seg=8,n=14):
        P=np.array(P);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k/=k[-1];t=np.linspace(0,1,n);c=CubicSpline(k,P)(t);T=CubicSpline(k,P)(t,1);T/=np.linalg.norm(T,axis=1,keepdims=True);O=PchipInterpolator(k,np.array(out))(t);b=np.cross(T,O);b/=np.linalg.norm(b,axis=1,keepdims=True);u=np.cross(b,T);w=PchipInterpolator(np.linspace(0,1,len(wd)),wd)(t);h=PchipInterpolator(np.linspace(0,1,len(th)),th)(t);a=np.arange(seg)*2*PI/seg;o=len(V)
        for i in range(n):
            for x in a: V.append(c[i]+b[i]*w[i]*math.cos(x)+u[i]*h[i]*math.sin(x))
        for i in range(n-1):
            for j in range(seg): j2=(j+1)%seg;F.append((o+i*seg+j,o+(i+1)*seg+j,o+(i+1)*seg+j2,o+i*seg+j2))
        F.append(tuple(o+j for j in range(seg)));F.append(tuple(o+(n-1)*seg+j for j in range(seg))[::-1])
    def pt(v,th,o):
        """头表面 (环号 v, 方位角 th) 外移 o"""
        if v<=12: p=H(np.array(float(v)),np.array(th))
        else: q=H(np.array(12.),np.array(th));k=(v-12);p=q*(1-k)+A(0,1.0,-.02)*k
        d=p-A(0,.52,-.04);d/=np.linalg.norm(d);return p+d*o,d
    # 头壳
    nt,nv=36,12;o=len(V);bk=S['back'];sd=S['side']
    for i in range(nv):
        for j in range(nt):
            t=j*2*PI/nt;c=math.cos(t);v0=(8.9 if style[:8]!='receding' else 10.9) if c>.35 else sd+1.6+(((8.9 if style[:8]!="receding" else 10.9))-sd-1.6)*max(0,c)/.35 if c>0 else sd+1.6+(max(2.2,bk)-sd-1.6)*min(1,-c*1.4);v=v0+(12.6-v0)*(i/(nv-1))**.8;V.append(pt(v,t if t<=PI else t-2*PI,.012+(S['puff']*.62)*min(1,i/3))[0])
    for i in range(nv-1):
        for j in range(nt): j2=(j+1)%nt;F.append((o+i*nt+j,o+i*nt+j2,o+(i+1)*nt+j2,o+(i+1)*nt+j))
    F.append(tuple(o+(nv-1)*nt+j for j in range(nt)))
    f=S['puff']
    def lock(th0,th1,v1,w,down=0,flare=.02,o0=1.):
        P=[];O=[];n=7
        for i in range(n):
            t=i/(n-1);v=12.55+(v1-12.55)*t**1.1;th=math.radians(th0+(th1-th0)*t);p,d=pt(max(v,1.6),th,f*o0*(.55+.55*math.sin(PI*min(1,t*1.1)**.8))+flare*t**3);P.append(p+A(0,-down*t**3,0));O.append(d)
        tube(P,[w*.35,w*.95,w*1.05,w*.8,.004],[.018,.030,.030,.022,.003],O)
    r=np.random.default_rng(3)
    # 后面和侧面两层
    for k,(n,ds,oo,ww) in enumerate(((11,0,.80,.135),(10,.5,1.12,.125))):
        for i in range(n):
            a=72+(288-72)*(i+ds)/(n-1 if k==0 else n);c=math.cos(math.radians(a));q=abs(a-180)/108;v=S['back']+(S['side']-S['back'])*q**1.6;lock(a+r.uniform(-6,6),a+r.uniform(-4,4)*(1 if S['down'] else 2.5),max(1.6,v),ww,down=(S['down']+.03*k*(S['down']>0))*(1-.25*q if style=='bob' else 1-.55*q),flare=S['flare']+.01*k,o0=oo)
    # 刘海
    for th,v,w in S['front']: lock(th*.55+4,th,v,w,flare=.012,o0=1.0,down=0)
    if S['down']:
        for s in(-1,1): lock(s*50,s*66,4.6,.085,down=.12 if style=='bob' else .30,flare=.0,o0=1.05)
    if style=='bun':
        import numpy as _n; o=len(V); c=A(0,.93,-.40)
        for i in range(9):
            for j in range(14): a=PI*i/8;b=2*PI*j/14; V.append(c+.155*A(math.sin(a)*math.cos(b),math.cos(a)*.92,math.sin(a)*math.sin(b)))
        for i in range(8):
            for j in range(14): j2=(j+1)%14; F.append((o+i*14+j,o+i*14+j2,o+(i+1)*14+j2,o+(i+1)*14+j))
    if style[:4]=='tuft':
        for a,b in((10,40),(-20,-60),(170,150)): lock(a,b,11.3,.05,flare=.16,o0=1.1)
    if style[:5]=='short':
        for a,b in((20,8),(-35,-50),(150,140),(200,215)): lock(a,b,10.6,.07,flare=.10,o0=1.15)
    if S.get('locks'):
        for s in(-1,1): lock(s*54,s*64,4.4,.055,down=.10,flare=.0,o0=1.05)
    for th,v,L,w,out in S.get('tails',()):
        p,d=pt(v,math.radians(th),f*.9); d=d*A(1,.3,1);d/=np.linalg.norm(d); sd=np.cross(d,A(0,1,0))
        for k,(x,l,ww) in enumerate(((0,1.,1.),(-.6,.88,.72),(.6,.92,.72),(0,.80,.85))):
            o_=d*(.03 if k==3 else 0); c=[p-d*.03,p+d*(.07+max(out,0)*.6)+A(0,.015,0)+sd*x*.02+o_,p+d*(.10+out)+A(0,-L*.32*l,0)+sd*x*.07+o_,p+d*(.07+out*.8)+A(0,-L*.72*l,0)+sd*x*.09+o_,p+d*(.02+out*.6)+A(0,-L*l,0)+sd*x*.05]
            tube(c,[w*.45*ww,w*.8*ww,w*ww,w*.85*ww,.004],[.03,.055,.062,.05,.004],[d]*5)
    for th,v,r_ in S.get('buns',()):
        p,d=pt(v,math.radians(th),f+r_*.45); o=len(V)
        for i in range(9):
            for j in range(14): a=PI*i/8;b=2*PI*j/14; V.append(p+r_*A(math.sin(a)*math.cos(b),math.cos(a)*.95,math.sin(a)*math.sin(b)))
        for i in range(8):
            for j in range(14): j2=(j+1)%14; F.append((o+i*14+j,o+i*14+j2,o+(i+1)*14+j2,o+(i+1)*14+j))
    if beard:
        for th,v0,v1,w in((-24,2.75,1.5,.075),(-8,2.7,1.2,.08),(8,2.7,1.2,.08),(24,2.75,1.5,.075),(-44,3.4,1.9,.075),(44,3.4,1.9,.075)):
            P=[];O=[]
            for i in range(5): t=i/4; p,d=pt(v0+(v1-v0)*t,math.radians(th*(1-.25*t)),.004+.035*math.sin(PI*min(1,t*1.2))+.02*t); P.append(p+A(0,-.05*t**2,0));O.append(d)
            tube(P,[w*.5,w,w*.95,w*.6,.004],[.012,.022,.022,.014,.003],O,n=10)
        zc=float(Z(0,.172))
        for s in(-1,1): tube([A(0,.180,zc+.010),A(s*.04,.180,float(Z(.04,.178))+.018),A(s*.095,.150,float(Z(.095,.15))+.012)],[.010,.020,.004],[.010,.016,.004],[A(0,0,1)]*3,n=8)
    ties=[pt(v,math.radians(th),f*.9+.03)[0] for th,v,*_ in S.get('tails',())]+[pt(v,math.radians(th),f+r_*.2)[0]+A(0,-.02,0) for th,v,r_ in S.get('buns',())]
    make.ties=[C.O+C.hh*np.array(x) for x in ties]
    return C.O+C.hh*np.array(V),F,color
