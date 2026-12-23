"""物品建模工具：倒角方块、旋转体、拉伸体、管、刀刃、石块、树冠。单位米，Y 朝上，正面朝 +Z。
颜色写 '#rrggbb'；'e#rrggbb' 自发光；'g#rrggbb' 半透明。倒角面自动提亮，形成描亮边的卡通效果。"""
import numpy as np,math,json,struct,io,colorsys
from PIL import Image
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import ConvexHull,cKDTree
PI=math.pi;TAU=2*PI
def V(*x): return np.array(x,float)
def st(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def tone(c,k):
    """k>0 提亮，k<0 压暗（同时略偏冷）"""
    p,h=(c[0],c[1:]) if c[0] in'eg' else ('',c); r,g,b=(int(h[i:i+2],16)/255 for i in(1,3,5)); H,L,S=colorsys.rgb_to_hls(r,g,b); L=L+(1-L)*k if k>0 else L*(1+k); r,g,b=colorsys.hls_to_rgb(H,min(max(L,0),1),S); return p+'#%02x%02x%02x'%tuple(int(round(x*255)) for x in(r,g,b))
class M:
    """网格：顶点、面、每面颜色"""
    def __init__(s,v,f,c): s.v=np.asarray(v,float).reshape(-1,3); s.f=[tuple(x) for x in f]; s.c=[c]*len(s.f) if isinstance(c,str) else list(c)
    def _(s,v): return M(v,s.f,s.c)
    def at(s,x=0,y=0,z=0): return s._(s.v+V(x,y,z))
    def rot(s,ax,d):
        a=math.radians(d);c,q=math.cos(a),math.sin(a); R={'x':[[1,0,0],[0,c,-q],[0,q,c]],'y':[[c,0,q],[0,1,0],[-q,0,c]],'z':[[c,-q,0],[q,c,0],[0,0,1]]}[ax]; return s._(s.v@np.array(R).T)
    def sc(s,x,y=None,z=None): y=x if y is None else y;z=x if z is None else z; m=s._(s.v*V(x,y,z)); return m.flip() if x*y*z<0 else m
    def flip(s): return M(s.v,[f[::-1] for f in s.f],s.c)
    def mir(s,ax='x'): return s.sc(*(-1 if a==ax else 1 for a in'xyz'))
    def __add__(s,o):
        n=len(s.v); return M(np.r_[s.v,o.v],s.f+[tuple(i+n for i in f) for f in o.f],s.c+o.c)
    def warp(s,fn): return s._(fn(s.v.copy()))
    def col(s,c): return M(s.v,s.f,c)
def join(ms):
    ms=list(ms); r=ms[0]
    for m in ms[1:]: r=r+m
    return r
def ring(m,n,r=0,a0=0): return join(m.at(0,0,r).rot('y',a0+360*i/n) for i in range(n))
def box(w,h,d,c,b=None,base=True):
    """倒角方块，底面在 y=0（base=False 时居中）"""
    b=min(w,h,d)*.12 if b is None else b; b=min(b,min(w,h,d)*.49); x,y,z=w/2,h/2,d/2
    if b<=1e-6:
        v=[V(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; m=M(v,f,c)
    else:
        v=[];ix={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for k in range(3): ix[sx,sy,sz,k]=len(v); v.append([sx*(x-(k!=0)*b),sy*(y-(k!=1)*b),sz*(z-(k!=2)*b)])
        f=[];cc=[];hi=tone(c,.22)
        for k in range(3):
            i,j=[q for q in range(3) if q!=k]
            for s in(-1,1):
                def I(a,e): t=[0,0,0];t[k]=s;t[i]=a;t[j]=e; return ix[(*t,k)]
                f.append((I(-1,-1),I(1,-1),I(1,1),I(-1,1)));cc.append(c)
        for k in range(3): # 沿 k 轴的棱
            i,j=[q for q in range(3) if q!=k]
            for a in(-1,1):
                for e in(-1,1):
                    def I(s,q): t=[0,0,0];t[k]=s;t[i]=a;t[j]=e; return ix[(*t,q)]
                    f.append((I(-1,i),I(1,i),I(1,j),I(-1,j)));cc.append(hi)
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1): f.append(tuple(ix[sx,sy,sz,k] for k in range(3)));cc.append(hi)
        m=outward(M(v,f,cc))
    if b<=1e-6: m=outward(m)
    return m.at(0,y,0) if base else m
def outward(m,ctr=None):
    """凸形状：把所有面翻成朝外"""
    o=m.v.mean(0) if ctr is None else ctr; f=[]
    for q in m.f:
        p=m.v[list(q)]; n=np.cross(p[1]-p[0],p[2]-p[0]); f.append(q if n@(p.mean(0)-o)>=0 else q[::-1])
    return M(m.v,f,m.c)
def lathe(prof,c,n=20,cols=None,sq=1.):
    """旋转体。prof: [(半径, 高)] 从下到上；cols: 每段颜色"""
    prof=[(max(r,0),y) for r,y in prof]; v=[];rows=[]
    for r,y in prof:
        if r<1e-6: rows.append([len(v)]*n); v.append((0,y,0))
        else: rows.append(list(range(len(v),len(v)+n))); v+=[(r*math.sin(TAU*j/n),y,r*math.cos(TAU*j/n)*sq) for j in range(n)]
    f=[];cc=[]
    for i in range(len(prof)-1):
        q=cols[i] if cols else c
        for j in range(n):
            k=(j+1)%n; t=[rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j]]; t=[x for a,x in enumerate(t) if x!=t[a-1]]
            if len(set(t))>2: f.append(tuple(t));cc.append(q)
    shut=abs(prof[0][0]-prof[-1][0])+abs(prof[0][1]-prof[-1][1])<1e-9  # 截面首尾相接时是空心的，不封口
    if prof[0][0]>1e-6 and not shut: f.append(tuple(rows[0][::-1]));cc.append(cols[0] if cols else c)
    if prof[-1][0]>1e-6 and not shut: f.append(tuple(rows[-1]));cc.append(cols[-1] if cols else c)
    return M(v,f,cc)
def cyl(r,h,c,r2=None,n=20,b=None,base=True):
    r2=r if r2 is None else r2; b=min(r,r2,h)*.14 if b is None else b; hi=tone(c,.22)
    m=lathe([(r-b,0),(r,b),(r2,h-b),(r2-b,h)] if b>0 else [(r,0),(r2,h)],c,n,[hi,c,hi] if b>0 else [c]); return m if base else m.at(0,-h/2,0)
def sph(r,c,nu=18,nv=11,sq=(1,1,1)): return lathe([(math.sin(PI*i/nv)*r,-math.cos(PI*i/nv)*r) for i in range(nv+1)],c,nu).sc(*sq)
def tube(path,r,c,n=10,seg=None,closed=False,flat=1.,normal=(0,0,1),cap=True,cols=None):
    """沿路径的管。r 可以是沿途半径列表；cols: 按段循环的颜色"""
    P=np.array(path,float); P=np.r_[P,P[:1]] if closed else P; k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k/=k[-1]; m=seg or max(2,(len(P)-1)*4 if len(P)>2 else 2)
    t=np.arange(m)/m if closed else np.linspace(0,1,m)
    if len(P)>2: cs=CubicSpline(k,P,bc_type='periodic' if closed else 'not-a-knot' if len(P)>3 else 'natural'); C=cs(t);D=cs(t,1)
    else: C=P[0]+(P[1]-P[0])*t[:,None];D=np.tile(P[1]-P[0],(m,1))
    D/=np.linalg.norm(D,axis=1,keepdims=True); N=np.tile(V(*normal),(m,1)); 
    if abs(D@V(*normal)).max()>.98: N=np.tile(V(1,0,0) if abs(D[:,0]).max()<.98 else V(0,1,0),(m,1))
    B=np.cross(D,N);B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-12;U=np.cross(B,D); rr=np.interp(t,np.linspace(0,1,len(r)),r) if np.ndim(r) else np.full(m,r); a=np.arange(n)*TAU/n
    v=(C[:,None]+B[:,None]*(rr[:,None]*np.cos(a))[...,None]+U[:,None]*(rr[:,None]*np.sin(a)*flat)[...,None]).reshape(-1,3); f=[];cc=[]
    for i in range(m if closed else m-1):
        for j in range(n): f.append((i*n+j,((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n,i*n+(j+1)%n));cc.append(cols[i%len(cols)] if cols else c)
    if not closed and cap: f+=[tuple(range(n)),tuple((m-1)*n+j for j in range(n))[::-1]];cc+=[c if not cols else cols[0],c if not cols else cols[-1]]
    return M(v,f,cc)
def torus(R,r,c,n=28,k=10,flat=1.): return tube([(R*math.sin(TAU*i/12),0,R*math.cos(TAU*i/12)) for i in range(12)],r,c,k,n,True,flat,(0,1,0))
def earcut(p):
    """简单多边形三角化"""
    I=list(range(len(p))); ar=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in I); I=I if ar>0 else I[::-1]; T=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); g=0
    while len(I)>3 and g<4000:
        g+=1; ok=False
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if cr(p[a],p[b],p[c])<=1e-14: continue
            if any(cr(p[a],p[b],p[q])>=-1e-14 and cr(p[b],p[c],p[q])>=-1e-14 and cr(p[c],p[a],p[q])>=-1e-14 for q in I if q not in(a,b,c)): continue
            T.append((a,b,c));I.pop(k);ok=True;break
        if not ok: I.pop(int(np.argmin([abs(cr(p[I[k-1]],p[I[k]],p[I[(k+1)%len(I)]])) for k in range(len(I))])))
    return T+[tuple(I)] if len(I)==3 else T
def ext(poly,d,c,b=None,side=None):
    """xy 平面多边形沿 z 拉伸，居中，带倒角"""
    p=np.array(poly,float); n=len(p); ar=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); p=p if ar>0 else p[::-1]; b=d*.18 if b is None else b; hi=tone(c,.22)
    e=np.roll(p,-1,0)-p; e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12; nn=np.c_[-e[:,1],e[:,0]]; q=np.roll(nn,1,0)+nn; q/=np.maximum((q*nn).sum(1,keepdims=True),.35); s=p+q*b
    L=[(s,d/2),(p,d/2-b),(p,-d/2+b),(s,-d/2)] if b>0 else [(p,d/2),(p,-d/2)]; v=np.concatenate([np.c_[x,np.full(n,z)] for x,z in L]); f=[];cc=[]
    for k in range(len(L)-1):
        for i in range(n): j=(i+1)%n; f.append((k*n+i,(k+1)*n+i,(k+1)*n+j,k*n+j));cc.append((side or c) if b<=0 or k==1 else hi)
    T=earcut(L[0][0]); o=(len(L)-1)*n
    for a,b_,c_ in T: f+=[(a,b_,c_),(o+c_,o+b_,o+a)];cc+=[c,c]
    return M(v,f,cc)
def blade(rows,c,edge=None,k=.45):
    """刀刃。rows: (y, 左缘x, 右缘x, 厚度[, 前后z])，k: 中间平面占宽度的比例；刃口用更亮的颜色"""
    edge=edge or tone(c,.45); v=[];f=[];cc=[]
    for r in rows:
        y,l,q,t=r[:4];z=r[4] if len(r)>4 else 0; m=(l+q)/2;w=(q-l)/2; v+=[(l,y,z),(m-w*k,y,z+t/2),(m+w*k,y,z+t/2),(q,y,z),(m+w*k,y,z-t/2),(m-w*k,y,z-t/2)]
    for i in range(len(rows)-1):
        for j in range(6): a,b=i*6+j,i*6+(j+1)%6; f.append((a,b,b+6,a+6));cc.append(c if j in(1,4) else edge)
    f+=[tuple(range(6))[::-1],tuple((len(rows)-1)*6+j for j in range(6))];cc+=[c,edge]; return M(v,f,cc)
def noise(P,f,seed=0):
    r=np.random.default_rng(seed); s=0
    for i in range(5): d=r.normal(size=3);d/=np.linalg.norm(d); s=s+np.sin(P@d*f*r.uniform(.6,1.5)+r.uniform(0,TAU))
    return s/2.2
def ico(n=2):
    t=(1+5**.5)/2; v=[V(*x)/np.linalg.norm(x) for x in[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        e={};g=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in e: q=v[a]+v[b]; e[k]=len(v); v.append(q/np.linalg.norm(q))
            return e[k]
        for a,b,c in f: x,y,z=mid(a,b),mid(b,c),mid(c,a); g+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        f=g
    return np.array(v),f
def rock(r,c,seed=0,sq=(1,.7,1),n=26,flatb=True):
    """棱角石块：随机点的凸包，朝上的面更亮"""
    g=np.random.default_rng(seed); p=g.normal(size=(n,3));p/=np.linalg.norm(p,axis=1,keepdims=True); p*=g.uniform(.82,1.08,(n,1)); p=p*V(*sq)*r
    if flatb: p[:,1]=np.maximum(p[:,1],-.45*r*sq[1])
    h=ConvexHull(p); u=np.unique(h.simplices);ix={a:i for i,a in enumerate(u)}; m=outward(M(p[u],[tuple(ix[a] for a in s) for s in h.simplices],c)); cc=[]
    for f in m.f: a=m.v[list(f)];nn=np.cross(a[1]-a[0],a[2]-a[0]);y=nn[1]/(np.linalg.norm(nn)+1e-12); cc.append(tone(c,.16) if y>.55 else c if y>-.1 else tone(c,-.16))
    m=M(m.v,m.f,cc); return m.at(0,.45*r*sq[1],0) if flatb else m
def blob(r,c,seed=0,sq=(1,1,1),amp=.10,f=3.2,sub=2,shade=True):
    """起伏的团块（树冠、灌木、云）"""
    v,fc=ico(sub); q=v*(1+amp*noise(v,f,seed)[:,None]); m=M(q*V(*sq)*r,fc,c)
    if shade:
        cc=[]
        for a in fc: y=v[list(a)].mean(0)[1]+.18*noise(v[list(a)].mean(0)[None],6,seed+1)[0]; cc.append(tone(c,.20) if y>.52 else c if y>-.28 else tone(c,-.20))
        m=M(m.v,m.f,cc)
    return m
def leaf(L,w,c,bend=.3,fold=.15,n=6,base=.0):
    """单片叶子，从原点沿 +Z 伸出，叶尖下垂；双面"""
    v=[];f=[];cc=[]
    for i in range(n+1): t=i/n; ww=w*(base+(1-base)*math.sin(PI*min(1,t*.94+.04))**.8)*(1 if t<.98 else .05); y=-bend*L*t*t; v+=[(-ww/2,y+fold*ww,L*t),(0,y,L*t),(ww/2,y+fold*ww,L*t)]
    k=len(v); v+=[(a,b-w*.02,d) for a,b,d in v]; lo=tone(c,-.12)
    for i in range(n):
        for j in(0,1): a=i*3+j; q=(a,a+3,a+4,a+1); f+=[q,tuple(x+k for x in q[::-1])];cc+=[c if j else tone(c,.12),lo]
    e=[(i*3,(i+1)*3) for i in range(n)]+[((i+1)*3+2,i*3+2) for i in range(n)]+[(n*3,n*3+1),(n*3+1,n*3+2),(1,0),(2,1)]
    f+=[(b,a,a+k,b+k) for a,b in e];cc+=[lo]*len(e); return M(v,f,cc)
class Item:
    def __init__(s): s.p=[];s.h={};s.parts={};s.of={}
    def add(s,m,hull=None):
        """hull: 碰撞分组名；None 自成一组；False 不参与碰撞"""
        s.p.append(m)
        if hull is not False: s.h.setdefault(hull if hull is not None else f'_{len(s.p)}',[]).append(m.v)
        return m
    def part(s,name,pivot,m,hull=False):
        """可动部件：导出成单独的节点，原点在 pivot。m 仍按整体坐标摆放"""
        s.parts[name]=V(*pivot); s.of[len(s.p)]=name; return s.add(m,hull)
    def build(s,name,origin='base',maxh=10,q=.0022):
        A=join(s.p); lo,hi=A.v.min(0),A.v.max(0); off=V(-(lo[0]+hi[0])/2,-lo[1],-(lo[2]+hi[2])/2) if origin=='base' else V(0,0,0); s.dims=hi-lo; o=float(np.clip(np.linalg.norm(s.dims)*q,.0007,.014))
        pal=[];cid={}
        def ci(c):
            if c not in cid: cid[c]=len(pal);pal.append(c)
            return cid[c]
        P=[];Nn=[];ON=[];UV=[];new=lambda:dict(o=[],e=[],g=[],out=[],vs=[]);G={'':new(),**{q:new() for q in s.parts}};n0=0; ys,yr=lo[1],max(hi[1]-lo[1],1e-6)
        for mi,m in enumerate(s.p):
            T=G[s.of.get(mi,'')]; v=m.v; _,w=np.unique(np.round(v,6),axis=0,return_inverse=True); w=w.ravel(); tri=[];fi=[]
            for i,f in enumerate(m.f):
                for k in range(1,len(f)-1): tri.append((f[0],f[k],f[k+1]));fi.append(i)
            tri=np.array(tri);fi=np.array(fi); a,b,c=(v[tri[:,i]] for i in range(3)); fn=np.cross(b-a,c-a); ok=np.linalg.norm(fn,axis=1)>1e-13; tri,fi,fn=tri[ok],fi[ok],fn[ok]; un=fn/np.linalg.norm(fn,axis=1,keepdims=True)
            on=np.zeros((w.max()+1,3)); 
            for i in range(3): np.add.at(on,w[tri[:,i]],un)
            on/=np.linalg.norm(on,axis=1,keepdims=True)+1e-12
            inc=[[] for _ in range(w.max()+1)]
            for t,q3 in enumerate(w[tri]):
                for x in q3: inc[x].append(t)
            K={};out=[]
            for t,(q3,fx) in enumerate(zip(tri,fi)):
                r=[]
                for x in q3:
                    I=inc[w[x]]; g=[j for j in I if un[j]@un[t]>.64]; nn=fn[g].sum(0); L=np.linalg.norm(nn); nn=nn/L if L>1e-14 else un[t]; cc=ci(m.c[fx]); key=(w[x],cc,*np.round(nn,2))
                    if key not in K: K[key]=n0+len(K); P.append(v[x]);Nn.append(nn);ON.append(on[w[x]]);UV.append((cc,1-(v[x][1]-ys)/yr))
                    r.append(K[key])
                kind=m.c[fx][0] if m.c[fx][0] in'eg' else 'o'; T[kind].append(r)
                if kind!='g': T['out'].append(r[::-1])
            T['vs']+=range(n0,n0+len(K)); n0+=len(K)
        P=np.array(P)+off;Nn=np.array(Nn);ON=np.array(ON); Gd=8 if len(pal)<=64 else 16; Cs=256//Gd; assert len(pal)<=Gd*Gd,len(pal)
        im=Image.new('RGB',(256,256)); 
        for i,c in enumerate(pal):
            h=c[-7:]; top,bot=tone(h,.10),tone(h,-.12); a=np.array([[int(x[j:j+2],16) for j in(1,3,5)] for x in(top,bot)],float); t=np.clip((np.arange(Cs)-3)/(Cs-7),0,1)[:,None]; cell=np.repeat((a[0]*(1-t)+a[1]*t)[:,None],Cs,1).round().astype(np.uint8); im.paste(Image.fromarray(cell),(i%Gd*Cs,i//Gd*Cs))
        uv=np.array([((c%Gd*Cs+Cs/2)/256,(c//Gd*Cs+3+(Cs-7)*min(max(t,0),1)+.5)/256) for c,t in UV]); s.tris=sum(len(T[q]) for T in G.values() for q in'oeg'); s.outl=sum(len(T['out']) for T in G.values()); s.off=off; s.pal=pal
        H=[np.concatenate(x)+off for x in s.h.values()]; vol=lambda p:_vol(p)
        if len(H)>maxh: # 合并体积最小的
            H=sorted(H,key=lambda p:-vol(p)); H=H[:maxh-1]+[np.concatenate(H[maxh-1:])]
        s.hulls=H; return write(name,P,Nn,uv,G,P+ON*o,{q:v+off for q,v in s.parts.items()},im)
def _vol(p):
    try: return ConvexHull(p).volume
    except Exception: return 0.
def write(name,P,N,uv,G,PO,piv,im):
    B=bytearray(); J=dict(asset=dict(version='2.0',generator='3d-resources items'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0,1])],nodes=[dict(name=name,mesh=0),dict(name=name+'_Outline',mesh=1)],accessors=[],bufferViews=[],samplers=[dict(magFilter=9729,minFilter=9729,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0)],materials=[],meshes=[])
    def raw(b,**k):
        while len(B)%4:B.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),**k));B.extend(b);return len(J['bufferViews'])-1
    def acc(a,ty,mm=0,t=34962):
        ct=5126 if a.dtype=='<f4' else 5123 if a.dtype=='<u2' else 5125; d=dict(bufferView=raw(a.tobytes(),target=t),componentType=ct,count=len(a),type=ty)
        if mm:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        J['accessors'].append(d);return len(J['accessors'])-1
    f4=lambda a:np.ascontiguousarray(a,'<f4'); mats={}
    def mat(k):
        if k in mats: return mats[k]
        if k=='out': m=dict(name=name+'_Outline',pbrMetallicRoughness=dict(baseColorFactor=[.045,.014,.010,1],metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))
        else:
            m=dict(name=name+dict(o='',e='_Glow',g='_Glass')[k],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75 if k!='g' else .2))
            if k=='e': m.update(emissiveTexture=dict(index=0),emissiveFactor=[.9,.9,.9])
            if k=='g': m['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,.42]; m.update(alphaMode='BLEND')
        J['materials'].append(m); mats[k]=len(J['materials'])-1; return mats[k]
    J['nodes']=[];J['scenes'][0]['nodes']=[]
    for q,T in G.items():
        if not T['vs']: continue  # 全部网格都属于可动部件
        vs=np.array(T['vs']); mp=np.zeros(len(P),int); mp[vs]=np.arange(len(vs)); o=piv.get(q,np.zeros(3)); it='<u2' if len(vs)<65535 else '<u4'; ix=lambda t:acc(mp[np.array(t)].astype(it).reshape(-1),'SCALAR',t=34963); nm=name+(f'_{q}' if q else '')
        at=dict(POSITION=acc(f4(P[vs]-o),'VEC3',1),NORMAL=acc(f4(N[vs]),'VEC3'),TEXCOORD_0=acc(f4(uv[vs]),'VEC2')); pr=[dict(attributes=at,indices=ix(T[k]),material=mat(k)) for k in'oeg' if T[k]]
        J['meshes'].append(dict(name=nm,primitives=pr)); a=len(J['nodes']); J['nodes'].append(dict(name=nm,mesh=len(J['meshes'])-1)); J['scenes'][0]['nodes'].append(a)
        if q: J['nodes'][a]['translation']=[float(x) for x in o]
        if T['out']:
            J['meshes'].append(dict(name=nm+'_Outline',primitives=[dict(attributes=dict(POSITION=acc(f4(PO[vs]-o),'VEC3',1)),indices=ix(T['out']),material=mat('out'))])); J['nodes'].append(dict(name=nm+'_Outline',mesh=len(J['meshes'])-1))
            if q: J['nodes'][a]['children']=[a+1]
            else: J['scenes'][0]['nodes'].append(a+1)
    b=io.BytesIO();im.save(b,'PNG');J['images']=[dict(bufferView=raw(b.getvalue()),mimeType='image/png',name=name)]
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4); return struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x4E4942)+bytes(B)
REG={}
def item(id,zh,en,cat,desc,themes=('现代',),origin='base',note='',**kw):
    def d(fn): assert id not in REG,id; REG[id]=dict(id=id,zh=zh,en=en,cat=cat,desc=desc,themes=list(themes),origin=origin,note=note,fn=fn,kw=kw); return fn
    return d
# 常用色
WD,WL,WR,WK='#8a5a3a','#b5824f','#7a4030','#5a3d2c'  # 木: 中 浅 红 深
ST,SD,SL='#a9b4bf','#6f7a86','#cfd8df'               # 钢
GD,GO='#d9a441','#b57a2a'; LE,LD='#7a4a2e','#553222'  # 金, 皮革
