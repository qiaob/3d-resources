"""衣服和配饰。衣服从人体表面取面、外扩、抹平得到，权重和胖瘦变形直接继承身体，所以换体型不用重做。
所有函数都是 身体顶点 → 衣服顶点，布线固定；数值按成人比例，单位米，最后随体型缩放。"""
import numpy as np,math
from scipy.interpolate import PchipInterpolator,CubicSpline
from scipy.sparse import coo_matrix,diags
from cage import UVR,A,st,PI
LIFT=.016  # 鞋底厚度
def interp(k,v): return lambda x:np.interp(x,k,v)
class Wear:
    def __init__(s,m,make):
        s.m=m; s.make=make; s.F=m['F0']; nb=m['nb']; s.nb=nb; F=s.F; UV=m['UV0']; s.W0=m['W'][:nb]; s.names=m['names']; s.tri=np.array([t for f in F for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))])
        cen=np.array([np.mean(u,0) for u in UV]); s.part=np.full(len(F),'',object); s.u=np.zeros(len(F)); s.v=np.zeros(len(F)); acc=np.zeros((nb,3))
        for k,r in UVR.items():
            x0,y0=r(0,0);x1,y1=r(1,1); q=(cen[:,0]>=x0-1e-6)&(cen[:,0]<=x1+1e-6)&(cen[:,1]>=y0-1e-6)&(cen[:,1]<=y1+1e-6); s.part[q]=k; s.u[q]=(cen[q,0]-x0)/(x1-x0); s.v[q]=(cen[q,1]-y0)/(y1-y0)
            for i in np.nonzero(q)[0]:
                for a,b in zip(F[i],UV[i]): acc[a]+=((b[0]-x0)/(x1-x0),(b[1]-y0)/(y1-y0),1)
        s.vv=acc[:,1]/np.maximum(acc[:,2],1); tq=np.zeros((nb,2))
        for i in np.nonzero(s.part=='torso')[0]:
            for a,b in zip(F[i],UV[i]): tq[a]+=((b[1]-UVR['torso'](0,0)[1])/(UVR['torso'](1,1)[1]-UVR['torso'](0,0)[1]),1)
        k=tq[:,1]>0; s.vv[k]=tq[k,0]/tq[k,1]; s.col=[]; s.items=[]; s.noline=set(); s.cover=np.zeros(len(F),bool)
        s.tor=s.part=='torso'; s.arm=(s.part=='armL')|(s.part=='armR'); s.leg=(s.part=='legL')|(s.part=='legR'); s.fc=abs(s.u-.5)  # 0 正前, .5 正后
        s.B=m['B']; s.C=m['C']
    def c(s,h):
        if h not in s.col: s.col.append(h)
        return s.col.index(h)
    # ---- 从身体取面
    def shell(s,sel,off,color,smooth=3,hem=.010,cover=True,post=None,ease=0.):
        """off: 顶点高低(沿部位 0..1) → 外扩；color: 颜色或 (面号→颜色)"""
        idx=np.nonzero(sel)[0]; f=np.array([s.F[i] for i in idx]); vs,g=np.unique(f,return_inverse=True); g=g.reshape(-1,4); n=len(vs); E={}
        for q in g:
            for a,b in zip(q,np.roll(q,-1)): E[(a,b)]=1
        bd=[(a,b) for a,b in E if (b,a) not in E]; bv=np.unique([x for e in bd for x in e]); isb=np.zeros(n,bool); isb[bv]=True; e=np.array(list(E)); G=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); G.data[:]=1
        # 边界只沿边界抹平
        D=G.tocoo(); keep=~(isb[D.row]&~isb[D.col]); G=coo_matrix((D.data[keep],(D.row[keep],D.col[keep])),shape=(n,n)).tocsr(); G=diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
        o=np.where(off.m[vs],off.f1(s.vv[vs]),off.f0(s.vv[vs])) if isinstance(off,_Mix) else off(s.vv[vs]) if callable(off) else np.full(n,off); bi={v:i for i,v in enumerate(bv)}; nb=len(bv)
        cols=[s.c(color(i) if callable(color) else color) for i in idx]
        def fn(P,N):
            q=P[vs]+N[vs]*o[:,None]
            for _ in range(smooth): d=G@q-q; q=q+.55*d
            if smooth: back=((P[vs]-q)*N[vs]).sum(1)+o*.55; q=q+N[vs]*np.maximum(back,0)[:,None]  # 抹平后不许陷进身体
            if post: q=post(q,P[vs],N[vs],vs)
            return np.r_[q,q[bv]-N[vs][bv]*np.minimum(hem,o[bv]*.9)[:,None]]
        Fq=[tuple(x) for x in g]+[(b,a,n+bi[a],n+bi[b]) for a,b in bd]; cq=cols+[s._near(cols,g,a,b) for a,b in bd]
        s.items.append((fn,Fq,cq,np.r_[s.W0[vs],s.W0[vs][bv]])); 
        if cover: s.cover|=sel
    def _near(s,cols,g,a,b):
        if not hasattr(s,'_c') or s._c[0] is not g: s._c=(g,{(x,y):i for i,q in enumerate(g) for x,y in zip(q,np.roll(q,-1))})
        return cols[s._c[1][a,b]]
    # ---- 独立几何
    def geo(s,fn,F,color,W): s.items.append((fn,F,[s.c(color)]*len(F),W))
    def w(s,n,**k):
        q=np.zeros((n,len(s.names)))
        for b,x in k.items(): q[:,s.names.index(b)]=x
        return q/q.sum(1,keepdims=True)
    def tube(s,path,r,color,seg=8,n=14,flat=1.,closed=False,normal=(0,0,1),**bones):
        """path(P,N) → 控制点；r 半径或沿途半径列表"""
        rr=np.array(r if isinstance(r,(list,tuple)) else [r,r],float); a=np.arange(seg)*2*PI/seg; m=n
        def fn(P,N):
            c=np.array(path(P,N),float)
            if closed: c=np.r_[c,c[:1]]
            k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; k/=k[-1]; t=np.arange(m)/m if closed else np.linspace(0,1,m); cs=CubicSpline(k,c,bc_type='periodic' if closed else 'not-a-knot') if len(c)>2 else (lambda t,d=0:(c[0]+(c[1]-c[0])*t[:,None]) if not d else np.tile(c[1]-c[0],(len(t),1))); p=cs(t);T=cs(t,1);T/=np.linalg.norm(T,axis=1,keepdims=True); O=np.tile(np.array(normal,float),(m,1)) if not callable(normal) else normal(p); b=np.cross(T,O);b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9;u=np.cross(b,T); R=np.interp(t,np.linspace(0,1,len(rr)),rr)
            return (p[:,None]+b[:,None]*(R[:,None]*np.cos(a))[...,None]+u[:,None]*(R[:,None]*np.sin(a)*flat)[...,None]).reshape(-1,3)
        F=[]
        for i in range(m if closed else m-1):
            i2=(i+1)%m
            for j in range(seg): j2=(j+1)%seg; F.append((i*seg+j,i2*seg+j,i2*seg+j2,i*seg+j2))
        if not closed: F+=[tuple(range(seg)),tuple((m-1)*seg+j for j in range(seg))[::-1]]
        s.geo(fn,F,color,s.w(m*seg,**(bones or dict(upperChest=1))))
    def ball(s,center,r,color,sq=(1,1,1),**bones):
        nu,nv=10,6; V=[];F=[]
        for i in range(nv+1):
            for j in range(nu): a=PI*i/nv;b=2*PI*j/nu; V.append((math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b)))
        for i in range(nv):
            for j in range(nu): j2=(j+1)%nu; F.append((i*nu+j,i*nu+j2,(i+1)*nu+j2,(i+1)*nu+j))
        V=np.array(V)*r*np.array(sq); s.geo(lambda P,N:V+np.array(center(P,N)),F,color,s.w(len(V),**(bones or dict(upperChest=1))))
    def front(s,P,y,back=False,x=0.):
        """身体正前(后)中线在高度 y 处的点"""
        q=np.unique([v for i in np.nonzero(s.tor&(s.fc<.09 if not back else s.fc>.41))[0] for v in s.F[i]]); p=P[q]; k=abs(p[:,0]-x)<.03; p=p[k]; o=np.argsort(p[:,1]); return A(x,y,np.interp(y,p[o][:,1],p[o][:,2]))
    def ybody(s,P,v):
        if not hasattr(s,'_yb'): q=np.nonzero(s.tor)[0]; s._yb=(np.array([s.F[f] for f in q]),np.round(s.v[q],2))
        f,k=s._yb; y=P[f][:,:,1].mean(1); u=np.unique(k); return float(np.interp(v,u,[y[k==x].mean() for x in u]))
    # ---- 常用款式
    def top(s,color,v0=.10,v1=.87,sleeve=.42,off=.012,open=0.,cuff=None,cuffw=.09,hemc=None,wide=1.,stripes=None,vneck=0.,cover=True,flare=.012,ease=.010):
        S=s.tor&(s.v>v0)&(s.v<v1)
        if open: S&=(s.fc>open)
        if vneck: S&=~((s.fc<vneck*np.clip((s.v-.62)/(.87-.62),0,1))&(s.v>.62))
        if sleeve: S|=s.arm&(s.v<sleeve)
        arm=np.zeros(s.nb,bool); arm[[v for i in np.nonzero(s.arm)[0] for v in s.F[i]]]=True
        def col(i):
            if s.arm[i]:
                if cuff and s.v[i]>sleeve-cuffw: return cuff
                return stripes[1] if stripes and int(s.v[i]*20)%4<2 and s.v[i]>.0 else color
            if hemc and s.v[i]<v0+.045: return hemc
            return stripes[1] if stripes and int(s.v[i]*22)%4<2 else color
        base=off
        fv=interp([0,.09,.18,.27,.40,.6,.8,1],[base+flare,base+flare*.9,base+flare*.5+ease*.6,base+ease*1.6,base+ease,base,base,base]); fa=interp([0,.15,.5,.6,1],[base*.95,base,base*1.05*wide,base*1.15*wide,base*1.3*wide])
        s.shell(S,_Mix(s,fv,fa,arm),col,smooth=4,cover=cover)
    def pants(s,color,v1=.575,off=(.012,.013,.015),hemc=None,waist=.30,cuff=None):
        S=(s.tor&(s.v<waist))|(s.leg&(s.v<v1)); leg=np.zeros(s.nb,bool); leg[[v for i in np.nonzero(s.leg)[0] for v in s.F[i]]]=True
        s.shell(S,_Mix(s,interp([0,.3],[off[0],off[0]*.8]),interp([0,.32,v1],off),leg),lambda i:(cuff if cuff and s.leg[i] and s.v[i]>v1-.05 else color),smooth=4)
    def socks(s,color,v0=.45,off=.004,band=None): s.shell(s.leg&(s.v>v0)&(s.v<.80),off,lambda i:band if band and s.v[i]<v0+.05 else color,smooth=0,hem=.003)
    def shoes(s,color,sole='#f3efe8',top=.625,off=.011,toe=None,lace=None,chunk=1.):
        def post(q,p,n,vs):
            q=q.copy(); lo=p[:,1]<.0075; q[lo,1]=-LIFT; side=(p[:,1]>=.0075)&(p[:,1]<.030); q[side]+=n[side]*np.array([1,0,1])*.004*chunk; q[side,1]=np.minimum(q[side,1],p[side,1]); return q
        ctr=lambda i:np.mean(s.m['Pn'][list(s.F[i])],0); y=np.array([ctr(i)[1] for i in range(len(s.F))]); z=np.array([ctr(i)[2] for i in range(len(s.F))]); fz=np.percentile(z[s.leg&(s.v>.95)],50)
        ph=np.radians(-38.6+360*s.u); bk=(1-np.cos(ph))/2  # 鞋口后高前低
        s.shell(s.leg&(s.v>top-(.125 if top>.6 else 0)*bk),off,lambda i:sole if y[i]<.019 else (toe if toe and z[i]>fz-.045 else color),smooth=2,post=post,hem=.008)
        if lace:
            for sd,sg in(('left',1),('right',-1)):
                for k,v in enumerate((.68,.725,.77)):
                    q=[i for i in range(s.nb) if abs(s.vv[i]-v)<.02 and s.m['Pn'][i][0]*sg>0 and s.W0[i][s.names.index(sd+'Foot')]>.5]
                    def path(P,N,q=q): p=P[q]; j=q[int(np.argmax(p[:,1]))]; c=P[j]+N[j]*(off+.003); return [c+A(-.017,-.006,0),c+A(0,.001,0),c+A(.017,-.006,0)]
                    s.tube(path,.0032,lace,seg=6,n=6,normal=(0,1,0),**{sd+'Foot':1})
    def skirt(s,color,y1,flare=.05,v0=.29,band=None,pleat=0,color2=None,trim=None,off=.014,wide=0.,rows=12,cols=80,hold=1.):
        """y1: 裙摆高度，占胯高的比例"""
        a=np.arange(cols)*2*PI/cols; H0=s.m['Jn']['hips'][1][1]; vt=np.unique([v for i in np.nonzero(s.tor&(s.v<.34))[0] for v in s.F[i]]); vl=np.unique([v for i in np.nonzero(s.leg&(s.v<.33))[0] for v in s.F[i]])
        def ext(P,y,h):
            p=P[np.r_[vt,vl]]; k=abs(p[:,1]-y)<h; p=p[k]; return max(p[:,0].max(),.05),p[:,2].max(),p[:,2].min()
        def fn(P,N):
            yt=s.ybody(P,v0); yb=H0*y1; V=[]; px,pf,pb=0,-9,9
            for i in range(rows):
                t=i/(rows-1); y=yt+(yb-yt)*t; X,f,b=ext(P,max(y,H0*.52),.065); X+=off;f+=off;b-=off; fl=flare*t**1.1
                if i: X=max(X,px);f=max(f,pf);b=min(b,pb)
                px,pf,pb=X,f,b; X+=fl;f+=fl*.9;b-=fl*.9; cz=(f+b)/2;rz=(f-b)/2
                for j,x in enumerate(a):
                    e=.88; q=1+(pleat*(.012+.05*t)*(1 if (j//2)%2 else -1) if pleat else wide*t*math.sin(x*7)*.03); V.append((X*q*np.sign(math.sin(x))*abs(math.sin(x))**e,y,cz+rz*q*np.sign(math.cos(x))*abs(math.cos(x))**e))
            V=np.array(V); R=V[-cols:]*A(.94,1,.94)+A(0,.012,0); L=V[(rows-2)*cols:(rows-1)*cols]*A(.97,1,.97); L[:,1]=yb+.022; cn=L.mean(0); return np.r_[V,R,L,(L+cn)/2,cn[None]]
        F=[];cq=[]
        for i in range(rows):
            for j in range(cols):
                j2=(j+1)%cols; F.append((i*cols+j2,i*cols+j,(i+1)*cols+j,(i+1)*cols+j2)); cq.append(s.c(band if band and i==0 else trim if trim and i==rows-2 else (color2 if color2 and (j//2)%2==0 else color)))
        # 衬里：封住裙摆内侧，任何角度都看不进去；不描边
        o=(rows+1)*cols; dk='#%02x%02x%02x'%tuple(int(int(color[i:i+2],16)*.55) for i in(1,3,5)); lc=s.c(dk); s.noline.add(lc)
        for j in range(cols):
            j2=(j+1)%cols; q=(o+j,o+j2,o+cols+j2,o+cols+j); t3=(o+cols+j,o+cols+j2,o+2*cols); F+=[q[::-1],t3[::-1]]; cq+=[lc]*2
        W=np.zeros(((rows+1)*cols,len(s.names)))
        ix=s.names.index
        for i in range(rows+1):
            t=min(i,rows-1)/(rows-1); k=hold*st(-.05,.36,t)
            for j,x in enumerate(a): l=st(-.38,.38,math.sin(x)); W[i*cols+j,ix('hips')]=1-k; W[i*cols+j,ix('leftUpperLeg')]=k*l; W[i*cols+j,ix('rightUpperLeg')]=k*(1-l)
        h=W[(rows-1)*cols:rows*cols]; W=np.r_[W,h,h,h.mean(0)[None]]; s.items.append((fn,F,cq,W)); s.cover|=s.tor&(s.v<v0-.03); 
        yb=H0*y1; cy=np.array([np.mean(s.m['Pn'][list(f)],0)[1] for f in s.F]); s.cover|=s.leg&(cy>yb+.035)
    def collar(s,color,v0=.865,v1=.965,gap=.035,off=(.012,.020)): s.shell(s.tor&(s.v>v0)&(s.v<v1)&(s.fc>gap),interp([v0,v1],off),color,smooth=1,cover=False,hem=.007)
    def buttons(s,color,ys,off,r=.0075,x=0.):
        for v in ys: s.ball(lambda P,N,v=v:s.front(P,s.ybody(P,v),x=x)+A(0,0,off),r,color,(1,1,.5),**(dict(chest=1) if v<.55 else dict(upperChest=1)))
    def bib(s,color,off,v0=.24,v1=.62,fw=.135,bw=.12,straps=True,buckle=None):
        S=s.tor&(s.v>v0)&(((s.v<v1)&(s.fc<fw))|((s.v<v1-.12)&(s.fc>.5-bw)))
        if straps: S|=s.tor&(((s.v>=v1)&(s.v<.905)&(s.fc>.075)&(s.fc<.155))|((s.v>=v1-.12)&(s.v<.905)&(s.fc>.345)&(s.fc<.425)))
        s.shell(S,off,color,smooth=2,cover=False,hem=.007)
        if buckle:
            for x in(-1,1): s.ball(lambda P,N,x=x:s.front(P,s.ybody(P,v1-.03),x=x*.062)+A(0,0,off+.004),.011,buckle,(1,1,.4),chest=.5,upperChest=.5)
    def neckring(s,color,r,out,y=.885,n=26,flat=1.,drop=.0,frontr=1.,**b):
        def path(P,N):
            q=[i for i in range(s.nb) if abs(s.vv[i]-y)<.03 and s.W0[i][s.names.index('neck')]>.2 and P[i][1]<s.C.O[1]+.06]; p=P[q]; X=p[:,0].max()+out; f=p[:,2].max()+out;bk=p[:,2].min()-out; yc=p[:,1].mean(); return [(X*math.sin(t),yc-drop*(1+math.cos(t))/2+.018*(1-math.cos(t))/2,(f+bk)/2+(f-bk)/2*math.cos(t)) for t in np.arange(16)*2*PI/16]
        s.tube(path,r,color,seg=9,n=n,flat=flat,closed=True,normal=(0,1,0),**(b or dict(upperChest=.65,neck=.35)))
    def tie(s,color,off,v0=.85,v1=.42,w=.020):
        s.tube(lambda P,N:[s.front(P,s.ybody(P,v))+A(0,0,off) for v in np.linspace(v0,v1,6)],[w*.55,w*.6,w*.85,w,w*1.1,.004],color,seg=8,n=14,flat=.28,normal=(0,0,1),chest=.4,upperChest=.6); s.ball(lambda P,N:s.front(P,s.ybody(P,v0))+A(0,0,off+.002),.015,color,(1,.9,.6))
    def bow(s,color,off,v=.845,w=.05,head=None):
        c=head or (lambda P,N:s.front(P,s.ybody(P,v))+A(0,0,off)); b=dict(head=1) if head else dict(upperChest=1)
        for x in(-1,1):
            s.tube(lambda P,N,x=x:[c(P,N),c(P,N)+A(x*w*.55,w*.16,.006),c(P,N)+A(x*w,w*.05,0)],[w*.10,w*.36,w*.30],color,seg=8,n=8,flat=.45,normal=(0,0,1),**b)
            if not head: s.tube(lambda P,N,x=x:[c(P,N),c(P,N)+A(x*w*.35,-w*.7,.004)],[w*.10,w*.20],color,seg=6,n=5,flat=.3,normal=(0,0,1),**b)
        s.ball(c,w*.20,color,(1,1,.8),**b)
    def glasses(s,color='#4a3a34',r=1.):
        e=s.B['head']['eye']; hh=s.C.hh; O=s.C.O; Z=s.C.Z; R=(e[2]*.62*r,max(e[3]*.62,e[2]*.52)*r); zf=float(Z(e[0]*.6,e[1]))+.035
        for x in(-1,1):
            s.tube(lambda P,N,x=x:[O+hh*A(x*(e[0]+R[0]*math.cos(t)),e[1]-.01+R[1]*math.sin(t),zf-.05*max(0,math.cos(t)*1.)) for t in np.arange(14)*2*PI/14],.0105*hh/.28*.28,color,seg=6,n=24,closed=True,normal=(0,0,1),head=1)
            s.tube(lambda P,N,x=x:[O+hh*A(x*(e[0]+R[0]),e[1],zf-.05),O+hh*A(x*.425,e[1]+.005,.18),O+hh*A(x*.44,e[1]+.01,-.06)],.0085*hh/.28*.28,color,seg=6,n=8,normal=(0,1,0),head=1)
        s.tube(lambda P,N:[O+hh*A(-(e[0]-R[0]),e[1]+.005,zf),O+hh*A(0,e[1]+.018,zf+.006),O+hh*A(e[0]-R[0],e[1]+.005,zf)],.0095*hh/.28*.28,color,seg=6,n=6,normal=(0,1,0),head=1)
    # ---- 帽子、背包、腰包
    def lathe(s,prof,color,center,sc=(1,1,1),n=26,rot=0.,**bones):
        """旋转体。prof: 从上到下 [(半径,高)]，center(P,N) 是原点，rot 绕 X 轴后仰(弧度)"""
        q=np.array(prof,float); a=np.arange(n)*2*PI/n; V=np.stack([np.outer(q[:,0],np.cos(a)),np.repeat(q[:,1:2],n,1),np.outer(q[:,0],np.sin(a))],2).reshape(-1,3)*np.array(sc); c,d=math.cos(rot),math.sin(rot); V=V@np.array([[1,0,0],[0,c,d],[0,-d,c]])
        F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(q)-1) for j in range(n)]; s.geo(lambda P,N:V+np.array(center(P,N)),F,color,s.w(len(V),**(bones or dict(head=1))))
    def block(s,center,size,color,e=.35,**bones):
        """圆角方块：背包、腰包、头灯"""
        nu,nv=20,10; pw=lambda x:np.sign(x)*abs(x)**e; V=np.array([(pw(math.sin(PI*i/nv))*pw(math.cos(2*PI*j/nu)),pw(math.cos(PI*i/nv)),pw(math.sin(PI*i/nv))*pw(math.sin(2*PI*j/nu))) for i in range(nv+1) for j in range(nu)])*np.array(size)/2
        F=[(i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j) for i in range(nv) for j in range(nu)]; s.geo(lambda P,N:V+np.array(center(P,N)),F,color,s.w(len(V),**(bones or dict(upperChest=1))))
    def hat(s,kind,color,band=None,y=.70,rot=.10):
        """kind: straw 草帽, bucket 渔夫帽, hard 安全帽, beanie 毛线帽, cap 鸭舌帽, bandana 头巾。尺寸以头高为 1"""
        h=s.C.hh; O=s.C.O; c=lambda P,N:O+h*A(0,y,-.045); R=.555; z=(1*h,h,1.04*h); L=lambda p,col,**k:s.lathe(p,col,c,z,rot=-rot,**k)
        dome=lambda H,r=R,e=.55,n=8:[(r*math.sin(PI/2*i/n)**e,H*math.cos(PI/2*i/n)) for i in range(n+1)]
        if kind=='straw': L([(0,.40),(.20,.40),(.34,.385),(.43,.33),(.50,.17),(.555,.02),(.74,-.015),(.93,-.065),(.95,-.085),(.92,-.092),(.74,-.045),(.54,-.02),(.50,-.0)],color); L([(.505,.155),(.532,.150),(.578,.03),(.560,.02)],band or '#c8503f')
        elif kind=='bucket': L([(0,.40),(.30,.40),(.40,.385),(.45,.33),(.555,.06),(.60,.02),(.72,-.14),(.735,-.165),(.70,-.160),(.56,.0),(.53,.0)],color); L([(.545,.125),(.568,.12),(.580,.07),(.56,.065)],band or color)
        elif kind=='hard': L(dome(.42)+[(.60,.0),(.605,-.025),(.54,-.03)],color); s.tube(lambda P,N:[c(P,N)+h*A(0,.44*math.sin(t)-rot*.5*math.cos(t)*-1*-1,.585*math.cos(t)) for t in np.linspace(.25,PI-.25,9)],.045*h,color,seg=8,n=20,flat=.6,normal=(1,0,0),head=1); s.block(lambda P,N:c(P,N)+h*A(0,.035,.60),(h*.62,h*.045,h*.30),color,.6,head=1)
        elif kind=='beanie': L(dome(.44,R,.62)+[(R,-.04)],color); L([(.55,.115),(.592,.10),(.600,.03),(.596,-.04),(.56,-.055),(.53,-.05)],band or color); s.ball(lambda P,N:c(P,N)+h*A(0,.47,-.05),.085*h,band or color,head=1)
        elif kind=='cap': L(dome(.41,R,.6)+[(R+.005,-.035),(.53,-.035)],color); s.block(lambda P,N:c(P,N)+h*A(0,.03,.66),(h*.74,h*.05,h*.46),band or color,.75,head=1); s.ball(lambda P,N:c(P,N)+h*A(0,.42,-.03),.035*h,band or color,(1,.6,1),head=1)
        elif kind=='bandana': L(dome(.41,R-.01,.62)+[(R+.012,-.02),(R+.016,-.06),(.53,-.065)],color); s.ball(lambda P,N:c(P,N)+h*A(0,-.02,-.60),.07*h,color,head=1); [s.tube(lambda P,N,x=x:[c(P,N)+h*A(0,-.02,-.60),c(P,N)+h*A(x*.10,-.12,-.66),c(P,N)+h*A(x*.16,-.27,-.66)],[.03*h,.06*h,.015*h],color,seg=7,n=8,flat=.4,head=1) for x in(-1,1)]
        s.hatc=c
    def belt(s,color,off=.026,v=.300,w=.022,buckle='#d8b050',pouch=None):
        s.shell(s.tor&(s.v>v-w)&(s.v<v+w),off,color,smooth=2,cover=False,hem=.006); s.block(lambda P,N:s.front(P,s.ybody(P,v))+A(0,0,off+.004),(.040,.030,.012),buckle,hips=1)
        if pouch:
            for x in(-1,1): s.block(lambda P,N,x=x:s.side(P,s.ybody(P,v)-.045,x)+A(x*(off+.018),0,0),(.045,.095,.085),pouch,hips=1); s.block(lambda P,N,x=x:s.side(P,s.ybody(P,v)-.045,x)+A(x*(off+.021),.030,0),(.050,.036,.092),color,hips=1)
    def side(s,P,y,x):
        q=np.unique([v for i in np.nonzero(s.tor)[0] for v in s.F[i]]); p=P[q]; p=p[abs(p[:,1]-y)<.03]; return A(x*abs(p[:,0]).max(),y,(p[:,2].max()+p[:,2].min())/2)
    def pack(s,color,flap,roll=None,v=.62,size=(.27,.33,.13),off=.02):
        """背包：主体、盖子、前袋、肩带、顶上的铺盖卷"""
        W,H,D=size; c=lambda P,N:s.front(P,s.ybody(P,v),back=True)+A(0,0,-off-D/2); b=dict(upperChest=.6,chest=.4)
        s.block(c,(W,H,D),color,**b); s.block(lambda P,N:c(P,N)+A(0,H*.33,-.008),(W*1.04,H*.38,D*1.08),flap,**b); s.block(lambda P,N:c(P,N)+A(0,-H*.20,-D*.52),(W*.62,H*.36,D*.34),flap,**b); s.block(lambda P,N:c(P,N)+A(0,H*.12,-D*.60),(W*.10,H*.16,.012),'#d8b050',**b)
        if roll: s.tube(lambda P,N:[c(P,N)+A(-W*.62,H*.58,0),c(P,N)+A(W*.62,H*.58,0)],[D*.42,D*.42],roll,seg=12,n=6,normal=(0,1,0),**b); [s.tube(lambda P,N,x=x:[c(P,N)+A(x*W*.32,H*.58,0),c(P,N)+A(x*W*.40,H*.58,0)],[D*.46,D*.46],flap,seg=12,n=4,normal=(0,1,0),**b) for x in(-1,1)]
        s.shell(s.tor&(s.v>.50)&(s.v<.905)&(((s.fc>.075)&(s.fc<.135))|((s.fc>.36)&(s.fc<.425))),off+.006,flap,smooth=2,cover=False,hem=.007)
    def gloves(s,color,off=.0045): s.shell((s.part=='handL')|(s.part=='handR'),off,color,smooth=0,hem=.003)
    # ---- 汇总
    def finish(s):
        m=s.m; nb=s.nb; N=s.make.normals; P0=m['Pn']; res=[]
        def run(P): n=N(P,s.tri,nb); return np.concatenate([it[0](P,n) for it in s.items])
        V=run(P0); D={k:run(P0+m['Dn'][k][:nb])-V for k in('Fat','Thin')}; F=[];c=[];o=0
        for fn,f,cq,w in s.items: F+=[tuple(o+i for i in q) for q in f]; c+=cq; o+=len(w)
        W=np.concatenate([it[3] for it in s.items]); assert len(W)==len(V)
        # 被盖住的身体面不输出：从衣服边缘往里缩两圈
        cov=s.cover.copy(); vf=[[] for _ in range(nb)]
        for i,f in enumerate(s.F):
            for a in f: vf[a].append(i)
        for _ in range(2): bad=np.zeros(nb,bool); bad[[a for i in np.nonzero(~cov)[0] for a in s.F[i]]]=True; cov&=~np.array([any(bad[a] for a in f) for f in s.F])
        return dict(V=V,F=F,c=c,W=W,D=D,pal=s.col,hide=cov,noline=s.noline)
class _Mix:
    """部位不同，外扩曲线不同"""
    def __init__(s,w,f0,f1,mask): s.w,s.f0,s.f1,s.m=w,f0,f1,mask
