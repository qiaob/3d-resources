import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
R=np.random.default_rng(21)
def hx(h): return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
def noise(n,octs,seed):
    r=np.random.default_rng(seed); o=np.zeros((n,n)); t=0
    for i,q in enumerate(octs):
        q=(q,q) if isinstance(q,int) else q
        g=np.pad(r.random(q),2,mode='wrap'); sy,sx=n//q[0],n//q[1]
        im=np.array(Image.fromarray((g*255).astype('uint8')).resize(((q[1]+4)*sx,(q[0]+4)*sy),Image.BICUBIC),float)/255
        o+=im[2*sy:2*sy+n,2*sx:2*sx+n]*.6**i; t+=.6**i
    return o/t
def pal(cols,t):
    C=np.array([hx(c) for c in cols]); t=np.clip(t,0,1)*(len(C)-1); i=np.minimum(t.astype(int),len(C)-2); f=(t-i)[...,None]; return C[i]*(1-f)+C[i+1]*f
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def save(a,f): Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8')).save(f)
def blocks(n,rows,cols,colors,mortar,seed,rad=.018,gap=.006):
    r=np.random.default_rng(seed); Y,X=(np.mgrid[0:n,0:n]+.5)/n
    wob=noise(n,(16,32),seed+1)-.5; wob2=noise(n,(16,32),seed+2)-.5
    X2=(X+wob*.010)%1; Y2=(Y+wob2*.008)%1
    out=np.tile(hx(mortar),(n,n,1)); brush=noise(n,((16,64),(32,128),(64,256)),seed+3); big=noise(n,(4,8,16),seed+4)
    h=1/rows
    for i in range(rows):
        w=r.uniform(.65,1.4,cols); w/=w.sum(); x0=r.random()
        for j in range(cols):
            cx=x0+w[:j].sum()+w[j]/2; dx=(X2-cx+.5)%1-.5; dy=(Y2-(i+.5)*h+.5)%1-.5
            hw,hh=w[j]/2-gap,h/2-gap; qx,qy=abs(dx)-hw+rad,abs(dy)-hh+rad
            sd=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-rad
            m=sd<.0025
            if not m.any(): continue
            c=pal(colors,np.clip(r.random()+(brush[m]-.5)*.45,0,1))*(.93+.12*r.random())
            u,v=dx[m]/hw,dy[m]/hh
            c=c*(1.07-.13*(v*.5+.5)+ (brush[m]-.5)*.16)[:,None]
            e=-sd[m]; edge=1-ss(.002,.011,e)
            hi=edge*np.clip(-v*1.3-u*.5,0,1); lo=edge*np.clip(v*1.3+u*.5,0,1)
            c=mix(c,np.minimum(c*1.05+.16,1),hi*.8); c=mix(c,c*hx('8a78b0')*.95,lo*.75)
            if r.random()<.22:   # painted chip / crack
                a=r.uniform(-.6,.6); k=np.abs(u-a-.25*np.sin(v*5+a*9)); q=(k<.035)&(v<r.uniform(-.1,.5))
                c[q]*=.8
            al=1-ss(-.0005,.0025,sd[m]); out[m]=mix(out[m],c,al)
    return out*(.93+.14*big)[...,None]
def roof(n=1024,rows=8,cols=10):
    r=np.random.default_rng(3); Y,X=np.mgrid[0:n,0:n]+.5; h=n/rows; w=n/cols; out=np.zeros((n,n,3)); done=np.zeros((n,n),bool)
    br=noise(n,((64,16),(128,32),(256,64)),5); big=noise(n,(2,4,8),6)
    T=r.random((rows,cols)); G=r.random((rows,cols))
    # NB: row above overlaps the one below -> evaluate uppermost first
    base=np.floor(Y/h).astype(int)
    for k in(1,0):
        row=base-k; yy=Y-row*h; off=(row%2)*w/2; xx=(X+off)%n; col=(xx//w).astype(int)%cols; dx=(xx%w-w/2)/(w/2)
        edge=h*(1+.62*np.sqrt(np.clip(1-abs(dx)**2.3,0,1))); m=(yy<edge)&~done
        if k==0: m=~done
        d=(edge-yy)[m]; t=T[row%rows,col][m]*.75+big[m]*.35-.08+(br[m]-.5)*.3
        c=pal(['14566f','1b7b88','2b9f9b','4cc0a8','86dcba'],t)
        g=G[row%rows,col][m]; c=np.where((g>.955)[:,None],pal(['c98a2c','f2c65a'],t),c); c=np.where((g<.07)[:,None],pal(['3a5aa0','6f8fd0'],t),c)
        v=np.clip(yy[m]/(1.62*h),0,1); c=c*(.55+.62*v)[:,None]
        c=c*(1+.10*np.cos(dx[m]*2.6)-.06)[:,None]
        rim=np.exp(-((d-9)/4.5)**2); c=mix(c,np.minimum(c*1.25+.17,1),rim*.75*np.clip(1-dx[m]*.7,0,1)*.8)
        c=mix(c,np.tile(hx('0c3350'),(len(c),1)),1-ss(1,5,d)); 
        if k==0: # shadow cast by the tile above
            r2=row-1; e2=h*(1+.62*np.sqrt(np.clip(1-abs((((X+((r2%2)*w/2))%n)%w-w/2)/(w/2))**2.3,0,1)))
            s=(Y-r2*h-e2)[m]; c=c*(1-.45*np.exp(-np.maximum(s,0)/14))[:,None]
        out[m]=c; done|=m
    return out
def voro(n,pts,k=2):
    Y,X=np.mgrid[0:n,0:n]; best=np.full((n,n),9e9);sec=best.copy();idx=np.zeros((n,n),int);DX=np.zeros((n,n));DY=DX.copy()
    for i,(px,py) in enumerate(pts):
        dx=(X-px+n/2)%n-n/2; dy=(Y-py+n/2)%n-n/2; d=np.hypot(dx,dy); m=d<best
        sec=np.where(m,best,np.minimum(sec,d)); idx[m]=i;DX[m]=dx[m];DY[m]=dy[m]; best=np.where(m,d,best)
    return best,sec-best,idx,DX,DY
def cobble(n=512):
    r=np.random.default_rng(8); g=8; P=[((i+.5+(j%2)*.5+r.uniform(-.24,.24))*n/g,(j+.5+r.uniform(-.24,.24))*n/g) for i in range(g) for j in range(g)]
    d,e,i,dx,dy=voro(n,P); br=noise(n,(16,32,64,128),9); t=r.random(len(P))[i]
    c=pal(['a08fb0','c4afc0','dcc6c0','ecd9c4'],t*.8+br*.3-.05); s=n/g
    c=c*(1.05-.2*(dy/s)-.1*(dx/s)+(br-.5)*.2)[...,None]
    c=mix(c,np.minimum(c+.13,1),np.exp(-((e-9)/4)**2)*np.clip(-(dx+dy)/s*2,0,1)); return mix(np.tile(hx('6d5f86'),(n,n,1)),c,ss(2,7,e))
def rock(n=512):
    r=np.random.default_rng(12); P=[(r.random()*n,r.random()*n) for _ in range(46)]
    d,e,i,dx,dy=voro(n,P); br=noise(n,((64,16),(128,32),(256,64)),13); big=noise(n,(4,8,16),14); a=r.uniform(-1,1,(len(P),2))
    sh=(a[i,0]*dx+a[i,1]*dy)/60
    c=pal(['5a5470','7b738c','9f94a5','cbbcb8'],.45+.3*(r.random(len(P))[i]-.5)-sh*.22-dy/n*.5+(br-.5)*.45+(big-.5)*.3)
    c=mix(c,np.minimum(c+.12,1),np.exp(-((e-4)/3)**2)*.6); return mix(c*.72,c,ss(0,3,e))
def grass(n=512):
    r=np.random.default_rng(15); base=pal(['3f8f5a','5fae5c','86c763'],noise(n,(4,8,16),16)); im=Image.fromarray((base*255).astype('uint8')); D=ImageDraw.Draw(im)
    ys=np.sort(r.random(2600)*n); cs=[hx(c) for c in('3b8a58','55a95a','79c162','a3d86c','c3e67c')]
    def wrap(f,x,y):
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                if -30<x+ox<n+30 and -30<y+oy<n+30:f(x+ox,y+oy)
    for y in ys:
        x=r.random()*n; c=tuple((cs[min(4,int(r.random()**1.4*5))]*255).astype(int)); L=r.uniform(9,20); b=r.uniform(-7,7); w=r.uniform(1.8,3.4)
        wrap(lambda X,Y:D.polygon([(X-w,Y),(X+w,Y),(X+b,Y-L)],fill=c),x,y)
    for _ in range(26):
        x,y=r.random(2)*n; c=[(255,246,214),(255,190,205),(255,216,110)][r.integers(3)]
        def fl(X,Y):
            for k in range(5): q=k*1.2566; D.ellipse([X+4*math.cos(q)-3,Y+4*math.sin(q)-3,X+4*math.cos(q)+3,Y+4*math.sin(q)+3],fill=c)
            D.ellipse([X-2,Y-2,X+2,Y+2],fill=(240,160,50))
        wrap(fl,x,y)
    return np.array(im,float)/255
# ---- props atlas 1024 ---- name:(x,y,w,h)
CELL=dict(glass=(0,0,256,640),door=(256,0,384,576),banner=(640,0,192,512),water=(0,640,384,384),flag=(832,0,192,256),leaf=(832,256,192,256),
 trim=(384,576,256,192),gold=(640,512,192,192),wood=(832,512,192,192),iron=(640,704,192,128),lamp=(832,704,192,128),plank=(384,768,256,256))
def atlas():
    S=2;W=1024*S; A=np.zeros((1024,1024,3)); E=np.zeros((1024,1024,3))
    def cell(k): x,y,w,h=CELL[k]; Y,X=np.mgrid[0:h,0:w]; return x,y,w,h,(X+.5)/w,(Y+.5)/h
    def put(k,a): x,y,w,h=CELL[k]; A[y:y+h,x:x+w]=a
    nz=noise(1024,(16,32,64,128),30); st=noise(1024,((16,64),(32,256)),31); vs=noise(1024,((64,16),(256,32)),32)
    def grad(k,cols,n,amt=.25,edge=.10,axis=1):
        x,y,w,h,u,v=cell(k); q=n[y:y+h,x:x+w]; c=pal(cols,v+(q-.5)*amt)
        c=mix(c,np.minimum(c+.16,1),1-ss(0,edge,v)); c=mix(c,c*.72,ss(1-edge,1,v)); put(k,c)
    grad('trim',['fff6e4','f7e8d4','e6d0cc','c3add0'],st); grad('gold',['fff3a6','f8cf58','dc952e','9a5a2c'],st,.35); grad('wood',['a9744c','85553c','5f3b36'],vs,.6); grad('iron',['7a7a98','4b4b66','2c2b42'],nz)
    grad('leaf',['b7e26a','74c05c','3f9a5c','256f5c'],nz,.5,.06); grad('lamp',['fff6c8','ffdd84','ffb04e'],nz,.1,.02); grad('plank',['a9744c','6b4438'],vs)
    x,y,w,h=CELL['lamp']; E[y:y+h,x:x+w]=A[y:y+h,x:x+w]
    def draw(k,f,bg):
        x,y,w,h=CELL[k]; im=Image.fromarray((np.clip(bg,0,1)*255).astype('uint8')).resize((w*S,h*S)); f(ImageDraw.Draw(im),w*S,h*S); return np.array(im.resize((w,h),Image.LANCZOS),float)/255
    # stained glass
    x,y,w,h,u,v=cell('glass'); r=np.random.default_rng(40)
    gx,gy=u*4,v*10; a=np.floor(gx+gy).astype(int); b=np.floor(gx-gy).astype(int)
    key=(a*7919+b*104729)%997/997.; c=pal(['ff9d4a','ffc25c','ffdc7e','fff0b0'],key*.7+.35*(1-abs(v-.55)*1.6))
    c=np.where((key>.90)[...,None],hx('ff7f8e'),c); c=np.where((key<.09)[...,None],hx('5fd0cc'),c); c=np.where(((key>.09)&(key<.15))[...,None],hx('8f8cf0'),c)
    glow=np.exp(-((u-.5)**2*5+(v-.5)**2*3)); c=c*(.72+.36*glow)[...,None]
    ins=np.minimum((gx+gy)%1,1-(gx+gy)%1); in2=np.minimum((gx-gy)%1,1-(gx-gy)%1); c=mix(c,np.minimum(c+.2,1),(ss(.1,.16,ins)*(1-ss(.16,.24,ins)))*.35)
    lead=np.maximum(1-ss(.045,.075,ins),1-ss(.045,.075,in2)); c=mix(c,np.tile(hx('4b3a5e'),(h,w,1)),lead)
    def win(D,W,H):
        ld=(75,58,94)
        D.line([(W/2,H*.27),(W/2,H)],fill=ld,width=int(W*.05)); D.line([(0,H*.62),(W,H*.62)],fill=ld,width=int(W*.045))
        cx,cy,q=W/2,H*.24,W*.24; D.ellipse([cx-q*1.18,cy-q*1.18,cx+q*1.18,cy+q*1.18],fill=ld); D.ellipse([cx-q,cy-q,cx+q,cy+q],fill=(64,120,190))
        D.ellipse([cx-q*.72,cy-q*.72,cx+q*.72,cy+q*.72],fill=(255,238,170)); D.ellipse([cx-q*.35,cy-q*.80,cx+q*.85,cy+q*.42],fill=(64,120,190))
        D.rectangle([0,0,W*.035,H],fill=ld);D.rectangle([W*.965,0,W,H],fill=ld);D.rectangle([0,H*.985,W,H],fill=ld)
    c=draw('glass',win,c); put('glass',c); lum=c.max(2); E[y:y+h,x:x+w]=c*ss(.5,.75,lum)[...,None]
    # door
    x,y,w,h,u,v=cell('door'); p=np.floor(u*8); f=u*8%1; c=pal(['5c3638','84503c','a86d44','c98f58'],.35+.3*np.sin(p*2.4)+(vs[y:y+h,x:x+w]-.5)*1.1-.1*v); c=mix(c,c*.45,1-ss(.03,.1,np.minimum(f,1-f)))
    def dr(D,W,H):
        ir=(58,54,84);hi=(120,118,160);g=(246,200,88);gd=(170,104,44)
        for q in(.42,.80):
            for s in(0,1):
                X=lambda t:W*(t if s==0 else 1-t); D.line([(X(0),H*q),(X(.40),H*q)],fill=ir,width=int(H*.042)); D.line([(X(0),H*(q-.012)),(X(.38),H*(q-.012))],fill=hi,width=4)
                for d in(-1,1): D.line([(X(.26),H*q),(X(.36),H*(q+d*.05))],fill=ir,width=int(H*.018))
                for t in(.06,.16,.26): D.ellipse([X(t)-8,H*q-8,X(t)+8,H*q+8],fill=g)
        D.line([(W/2,0),(W/2,H)],fill=(44,28,42),width=12)
        for s in(-1,1): cx=W*(.5+s*.075);D.ellipse([cx-26,H*.6-26,cx+26,H*.6+26],outline=gd,width=13);D.ellipse([cx-24,H*.6-28,cx+24,H*.6+22],outline=g,width=8)
    put('door',draw('door',dr,c))
    # banner
    x,y,w,h,u,v=cell('banner'); fold=.5+.5*np.sin(u*13+.6); c=pal(['b23a4e','e8663f','ffa04c'],.75-.45*v+.25*(fold-.5)+(nz[y:y+h,x:x+w]-.5)*.3)
    def bn(D,W,H):
        g=(255,216,110); D.line([(W*.09,0),(W*.09,H*.80),(W*.5,H*.955),(W*.91,H*.80),(W*.91,0)],fill=g,width=int(W*.05)); D.rectangle([0,0,W,H*.035],fill=g)
        cx,cy,q=W*.5,H*.40,W*.27; D.ellipse([cx-q,cy-q,cx+q,cy+q],fill=(255,236,170)); D.ellipse([cx-q*.45,cy-q*1.02,cx+q*1.15,cy+q*.58],fill=(224,96,62))
        for a,b,t in((.62,.36,.06),(.5,.17,.05),(.34,.62,.04),(.66,.64,.05)):
            X,Y,z=W*a,H*b,W*t*1.3; D.polygon([(X,Y-z),(X+z*.28,Y-z*.28),(X+z,Y),(X+z*.28,Y+z*.28),(X,Y+z),(X-z*.28,Y+z*.28),(X-z,Y),(X-z*.28,Y-z*.28)],fill=(255,240,190))
    put('banner',draw('banner',bn,c)); grad('flag',['ffb457','f07a44','c8465a'],nz,.4,.12)
    # water
    x,y,w,h,u,v=cell('water'); d=np.hypot(u-.5,v-.5)*2; q=nz[y:y+h,x:x+w]; c=pal(['e6fff4','7fe0dc','49b4d4','2f82b8'],d*.95+(q-.5)*.5); ring=np.exp(-(((d*5+q*1.5)%1-.5)/.07)**2); put('water',mix(c,np.minimum(c+.3,1),ring*.6))
    return A,E
def make(out):
    import os; os.makedirs(out,exist_ok=True)
    save(blocks(1024,8,5,['b5abc4','cdc2d3','e2d7dc','f3e7dc','faedd8'],'8b7f9f',2),out+'tex_stone.png')
    save(blocks(512,6,4,['77718f','8f86a3','a99db4','c4b3bd'],'544c70',4,.024,.008),out+'tex_wall.png')
    save(roof(),out+'tex_roof.png'); save(cobble(),out+'tex_paving.png'); save(rock(),out+'tex_rock.png'); save(grass(),out+'tex_grass.png')
    A,E=atlas(); save(A,out+'tex_props.png'); Image.fromarray((E*255).astype('uint8')).resize((512,512),Image.LANCZOS).save(out+'tex_props_emissive.png')
if __name__=='__main__': make('m/')
