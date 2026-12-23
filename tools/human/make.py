"""生成人体白模。用法：python make.py [体型 ...] -o 输出目录
自定义：python make.py adult-male --height 180 --weight 0.3 --name Dad"""
import sys,json,struct,math,io,argparse,copy
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from cage import *
from subdiv import subdivide
import bodies
COL=dict(skin='#f3d3c0',suit='#8d939c',white='#f7f8fb',mouth='#8a3540',lip='#e8b3a3',dark='#4a3732')
FIN=['Thumb','Index','Middle','Ring','Little']; SEG=dict(Thumb=('Metacarpal','Proximal','Distal'))
IRIS=(.02,.77,.13,.17); DARK=(.20,.80)
_topo={}
def topo(C):
    if not _topo: _topo['t']=subdivide(len(C.P),C.F,C.M,C.UV)
    return _topo['t']
def refine(B,ex=None):
    C=build(copy.deepcopy(B),ex); S,F,M,UV,E=topo(C); n=len(C.P); Q=C.P.copy()
    for _ in range(2): Q=Q+.8*(C.P-(S@Q)[:n])
    P=S@Q; return C,features(P,B,C)
def features(P,B,C):
    """在细分后的表面上加胸、臀、小腿等起伏"""
    f=B['feat']; J=B['J']; x,y,z=P.T; ax=abs(x); P=P.copy(); T=B['torso']; H=C.hh*7/1.75
    def g(cx,cy,cz,rx,ry,rz): return np.exp(-((ax-cx)/rx)**2-((y-cy)/ry)**2-((z-cz)/rz)**2)
    cy=T[6][0]; w=T[6][3]; zf=T[6][6]+T[6][4]; zb=T[1][6]-T[1][5]; body=ax<w*1.05
    P[:,2]+=body*f['pec']*g(w*.48,cy+.02*H,zf,w*.50,.050*H,.09)
    P[:,2]+=body*f['bust']*g(w*.50,cy-.005*H,zf,w*.42,.050*H,.09); P[:,1]-=body*f['bust']*.12*g(w*.5,cy-.01*H,zf,w*.4,.05*H,.08)
    hy=T[1][1]; P[:,2]-=f['glute']*g(T[1][3]*.50,hy-.01*H,zb,T[1][3]*.42,.070*H,.08)
    P[:,2]+=body*f['clav']*np.exp(-((y-(T[8][0]+.022*H+ax*.10))/.009)**2)*st(.02,.04,ax)*(1-st(w*.7,w*.95,ax))*(z>T[8][6])
    P[:,2]-=body*f['abs']*np.exp(-(x/.012)**2)*st(T[2][0],T[3][0],y)*(1-st(T[5][0],T[6][0],y))*(z>.03)
    P[:,2]-=body*.006*np.exp(-(x/.016)**2)*st(T[2][1],T[3][1],y)*(1-st(T[7][1],T[8][1],y))*(z<-.03)
    ky=J['knee']; P[:,2]+=.0045*np.exp(-((ax-J['hip'][0])/.028)**2-((y-ky-.005)/.03)**2)*(z>.02)*(y<ky+.12)
    return relax(P,C,[(A(0,T[0][2]-.005,0),.075,.30),(A(J['shoulder'][0]-.01,J['shoulder'][1]-.01,0),.075,.16),(A(J['hip'][0]-.01,.012,.6*(J['ankz']+.198*B['foot'])),0,.026)])
def relax(P,C,zones,it=8):
    """在腿根、肩窝附近把表面抹顺"""
    if 'nb' not in _topo:
        from scipy.sparse import coo_matrix,diags; F=_topo['t'][1]; a=[];b=[]
        for f in F:
            for x,y in zip(f,f[1:]+f[:1]): a+=[x,y];b+=[y,x]
        G=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(P),)*2).tocsr(); G.data[:]=1; d=np.asarray(G.sum(1)).ravel(); _topo['nb']=diags(1/np.maximum(d,1))@G; _topo['iso']=d==0
    m=np.zeros(len(P))
    c,ry,_=zones[0]; m=np.maximum(m,np.exp(-((P[:,1]-c[1])/ry)**2)*(abs(P[:,0])<.3)); q=P*A(1,1,1); q=np.c_[abs(P[:,0]),P[:,1],P[:,2]*.6]; 
    for s,_,rs in zones[1:]: m=np.maximum(m,np.exp(-(np.linalg.norm(q-s,axis=1)/rs)**2))
    m[_topo['iso']]=0; m=(.75*m)[:,None]
    for _ in range(it): P=P+m*(_topo['nb']@P-P)*1.; P=P-m*.45*(_topo['nb']@P-P)
    return P
def C_J(B,C):
    j=B['J']; hh=C.hh; O=C.O; H=C_P=None; J={}
    J['hips']=(None,A(0,j['hips'],0)); J['spine']=('hips',A(0,j['spine'],-.005)); J['chest']=('spine',A(0,j['chest'],-.012)); J['upperChest']=('chest',A(0,j['upperChest'],-.02)); J['neck']=('upperChest',A(0,j['neck'],j['neckz'])); J['head']=('neck',A(0,O[1]+.16*hh,j['neckz']+.012))
    e=B['head']['eye']; ez=float(C.Z(e[0],e[1]))
    for sd,s in(('left',1),('right',-1)):
        m=A(s,1,1); J[sd+'Eye']=('head',O+hh*A(s*e[0],e[1],ez-.13)); S=A(*j['shoulder']); J[sd+'Shoulder']=('upperChest',A(.028,S[1]-.004,S[2]+.012)*m); J[sd+'UpperArm']=(sd+'Shoulder',S*m); J[sd+'LowerArm']=(sd+'UpperArm',(S+A(j['upperArm'],0,0))*m); J[sd+'Hand']=(sd+'LowerArm',(S+A(j['upperArm']+j['lowerArm'],0,0))*m)
        for f in FIN:
            p=sd+'Hand'
            for k,q in zip(SEG.get(f,('Proximal','Intermediate','Distal')),C.fing[sd][f]): J[sd+f+k]=(p,q); p=sd+f+k
        h=j['hip']; fs=B['foot']; J[sd+'UpperLeg']=('hips',A(h[0],h[1],h[2])*m); J[sd+'LowerLeg']=(sd+'UpperLeg',A(B['leg'][5][1],j['knee'],.002)*m); J[sd+'Foot']=(sd+'LowerLeg',A(B['leg'][-1][1],j['ankle'],-.004)*m); J[sd+'Toes']=(sd+'Foot',A(B['leg'][-1][1]+.004,.022*fs,j['ankz']+.125*fs)*m)
    return J
def iris_png(n=300):
    from PIL import ImageDraw
    im=Image.new('RGB',(n,int(n*1.31)),COL['white']); W,Hh=im.size; y,x=np.mgrid[:Hh,:W]; u=(x-W/2)/(W/2); v=(y-Hh/2)/(Hh/2); r=np.hypot(u,v); hx=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
    a=np.zeros((Hh,W,3))+hx('#33241f'); t=np.clip((v+.55)/1.5,0,1)[...,None]; col=hx('#4b3126')*(1-t)+hx('#c08a55')*t; m=(1-st(.84,.90,r))[...,None]; a=a*(1-m)+col*m; m=(1-st(.36,.44,np.hypot(u,v*1.02)))[...,None]; a=a*(1-m)+hx('#241814')*m
    for cx,cy,rx,ry,k in((-.30,-.42,.24,.20,1.),(.34,.46,.13,.11,.75)): m=(1-st(.8,1.05,np.hypot((u-cx)/rx,(v-cy)/ry)))[...,None]*k; a=a*(1-m)+255*m
    return Image.fromarray(a.astype(np.uint8))
def texture(F,M,UV,body,n=1024):
    """按面填色，再把颜色向图块外扩散，避免接缝露底色"""
    from scipy.ndimage import distance_transform_edt
    k=2; im=Image.new('RGB',(n*k,n*k),COL['skin']); ms=Image.new('L',im.size); d=ImageDraw.Draw(im); e=ImageDraw.Draw(ms)
    for f,m,u in zip(F,M,UV): q=[(a*n*k,b*n*k) for a,b in u]; d.polygon(q,fill=COL[m],outline=COL[m]); e.polygon(q,fill=255,outline=255)
    a=np.array(im); ix=distance_transform_edt(np.array(ms)==0,return_distances=False,return_indices=True); im=Image.fromarray(a[ix[0],ix[1]]).resize((n,n),Image.LANCZOS)
    im=facepaint(im,F,UV,body,n); dr=ImageDraw.Draw(im); x,y,w,h=IRIS; dr.rectangle([(x-.01)*n,(y-.01)*n,(x+w+.01)*n,(y+h+.01)*n],fill=COL['white']); im.paste(iris_png().resize((int(w*n),int(h*n)),Image.LANCZOS),(int(x*n),int(y*n))); dr.rectangle([.18*n,.78*n,.22*n,.82*n],fill=COL['dark']); return im
def facepaint(im,F,UV,m,n):
    """腮红；老人再加几条皱纹。先求脸上坐标到贴图坐标的对应"""
    from scipy.interpolate import LinearNDInterpolator
    B=m['B']; bl=B.get('blush',0)
    if not bl: return im
    C=m['C']; Q={}
    for f,u in zip(F,UV):
        for a,b in zip(f,u):
            if b[0]>.6 and b[0]<.9 and .02<b[1]<.40: Q[a]=b
    ids=np.array(list(Q)); p=(m['Pn'][ids]-C.O)/C.hh; k=(p[:,2]>.05); L=LinearNDInterpolator(p[k][:,:2],np.array([Q[i] for i in ids])[k]); a=np.array(im).astype(float); e=B['head']['eye']; yy,xx=np.mgrid[:n,:n]
    for s in(-1,1):
        u=L(s*(e[0]+.035),e[1]-e[3]*.5-.075); u=np.ravel(u)
        if np.isnan(u).any(): continue
        g=np.exp(-((xx-u[0]*n)/(.020*n))**2-((yy-u[1]*n)/(.015*n))**2)[...,None]*bl; a=a*(1-g)+np.array([238,140,128.])*g
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    if B.get('old'):
        k2=4; o=Image.new('L',(n*k2,n*k2),0); d=ImageDraw.Draw(o); my=B['head']['mouth'][0]; ex,ey,ew,eh=e
        for s in(-1,1):
            for pts in([(.075,.235),(.098,.195),(.105,.150),(.100,.115)],[(ex-.07,ey-eh*.5-.045),(ex,ey-eh*.5-.062),(ex+.06,ey-eh*.5-.050)],[(ex+ew*.5+.025,ey+.005),(ex+ew*.5+.055,ey+.018)],[(ex+ew*.5+.025,ey-.012),(ex+ew*.5+.056,ey-.018)]):
                t=np.linspace(0,1,24); q=np.array(pts); tt=np.linspace(0,1,len(q)); x=np.interp(t,tt,q[:,0]); y=PchipInterpolator(tt,q[:,1])(t); uv=L(s*x,y); uv=uv[~np.isnan(uv).any(1)]
                if len(uv)>2: d.line([tuple(z*n*k2) for z in uv],fill=150,width=int(1.7*k2))
        im=Image.composite(Image.new('RGB',im.size,'#c98d78'),im,o.resize((n,n),Image.LANCZOS))
    return im
def extras(C,P,B,E,ex):
    """虹膜、睫毛、眉毛：跟着眼眶边缘和脸部曲面走，所以表情变形自动正确"""
    ex=dict(brow=0,browin=0)|(ex or {}); n=len(C.P); hh=C.hh; O=C.O; Z=C.Z; h=B['head']; V=[];UVs=[];F=[];W=[]
    def add(v,u,f,b,flip=False): o=len(V); V.extend(v);UVs.extend(u);W.extend([{b:1}]*len(v)); F.extend([tuple(o+i for i in(q[::-1] if flip else q)) for q in f])
    px,py,ew,eh=h['eye']; rx=B['iris'][0]; ry=B['iris'][1]
    for sd,s in(('left',1),('right',-1)):
        v=[];u=[];K=20; cz=float(Z(px,py)); cxi=px-.012; cyi=py+.004
        for r in(0,.55,1.):
            for i in range(K if r else 1): a=2*PI*i/K; x=cxi+rx*r*math.cos(a); y=cyi+ry*r*math.sin(a); z=min(float(Z(x,y)),cz+.004)-.022+.004*(1-r*r); v.append(O+hh*A(s*x,y,z)); uu=math.cos(a)*r*s; u.append((IRIS[0]+IRIS[2]*(.5+.485*uu),IRIS[1]+IRIS[3]*(.5-.485*math.sin(a)*r)))
        f=[(0,1+i,1+(i+1)%K) for i in range(K)]+[(1+i,1+K+i,1+K+(i+1)%K,1+(i+1)%K) for i in range(K)]; add(v,u,f,sd+'Eye',s<0)
        # 上睫毛：沿眼眶上沿 (EYE8 顺序 3=外角 4..6 上 7=内角)
        l=C.mark['eye'+sd]; seq=[]
        for a,b in((3,4),(4,5),(5,6),(6,7)): seq+=[l[a],n+E[min(l[a],l[b]),max(l[a],l[b])]]
        seq+=[l[7]]; e=P[seq]; t=np.linspace(0,1,len(e)); out=(e-(O+hh*A(s*px,py,cz-.45))); out/=np.linalg.norm(out,axis=1,keepdims=True); tk=np.interp(t,[0,.12,.45,.85,1],[.020,.026,.021,.012,.004])*hh*B['lash']
        up=np.zeros_like(e); up[:,1]=1; up[0]=A(s*.9,.35,0); up[1]=A(s*.45,.9,0); lo=e+out*.005*hh-up*.003*hh; hi=e+out*.012*hh+up*tk[:,None]; md=(lo+hi)/2+out*.008*hh; bk=(lo+hi)/2-out*.004*hh; v=np.r_[lo,md,hi,bk]; m=len(e); f=[]
        for r in range(4):
            r2=(r+1)%4
            for i in range(m-1): f.append((r*m+i,r2*m+i,r2*m+i+1,r*m+i+1))
        f+=[(0,3*m,2*m,m),(m-1,2*m-1,3*m-1,4*m-1)]; add(v,[DARK]*len(v),f,'head',s>0)
        # 眉毛
        t=np.linspace(0,1,9); x=px-.085+t*.19*B['brow'][0]; y=B['brow'][1]+.030*np.sin(np.clip(t*1.25,0,1)*PI*.5)-.034*t**2.6+ex['brow']*.05+ex['browin']*.05*(1-t)**1.5; th=B['brow'][2]*np.interp(t,[0,.1,.5,1],[.55,1,.85,.08]); bz=lambda q,o:np.stack([s*x,q,Z(x,q)+o],1)*hh+O
        v=np.r_[bz(y-th,.006),bz(y,.017),bz(y+th,.006),bz(y,-.004)]; m=9; f=[(r*m+i,(r+1)%4*m+i,(r+1)%4*m+i+1,r*m+i+1) for r in range(4) for i in range(m-1)]+[(0,3*m,2*m,m),(m-1,2*m-1,3*m-1,4*m-1)]; add(v,[DARK]*len(v),f,'head',s>0)
    return np.array(V),UVs,F,W
EXPR=dict(blink=dict(blinkL=1,blinkR=1),blinkLeft=dict(blinkL=1),blinkRight=dict(blinkR=1),aa=dict(mouth=(.42,1.0,0,.0)),ih=dict(mouth=(.12,1.25,.2,0)),ou=dict(mouth=(.16,.55,0,0)),ee=dict(mouth=(.22,1.15,.1,0)),oh=dict(mouth=(.34,.68,0,0)),
 happy=dict(mouth=(.16,1.35,1.0,0),lowL=.9,lowR=.9,blinkL=.12,blinkR=.12,brow=.35),angry=dict(mouth=(0.,.9,-.75,0),blinkL=.18,blinkR=.18,brow=-.35,browin=-.75),sad=dict(mouth=(0.,.85,-.8,0),blinkL=.22,blinkR=.22,brow=-.1,browin=.75),relaxed=dict(mouth=(0.,1.2,.9,0),blinkL=.35,blinkR=.35,lowL=.4,lowR=.4),surprised=dict(mouth=(.30,.75,0,0),blinkL=-.12,blinkR=-.12,brow=.9))
def assemble(B,morphs=True):
    C,P=refine(B); S,F,M,UV,E=topo(C); C.fing=C.fing if hasattr(C,'fing') else None; XP,XU,XF,XW=extras(C,P,B,E,None)
    full=lambda B2,ex:(lambda c,p:np.r_[p,extras(c,p,B2,E,ex)[0]])(*refine(B2,ex)); P0=np.r_[P,XP]; n=len(P)
    # 权重
    names=[]; J=C_J(B,C); names=list(J); ix={k:i for i,k in enumerate(names)}; Wc=np.zeros((len(C.P),len(names)))
    for i,w in enumerate(C.W):
        for k,x in w.items(): Wc[i,ix[k]]=x
    W=np.r_[S@Wc,np.zeros((len(XP),len(names)))]
    for i,w in enumerate(XW):
        for k,x in w.items(): W[n+i,ix[k]]=x
    D={}
    if morphs:
        for k,e in EXPR.items(): D[k]=full(B,e)-P0
        D['Fat']=full(bodies.weight(B,1),None)-P0; D['Thin']=full(bodies.weight(B,-1),None)-P0
    Fa=list(F)+[tuple(n+i for i in f) for f in XF]; fu=[list(map(tuple,u)) for u in UV]+[[XU[i] for i in f] for f in XF]
    sc=B.get('sc',1.)
    return dict(P=P0*sc,F=Fa,UV=fu,W=W,J={k:(p,x*sc) for k,(p,x) in J.items()},names=names,D={k:d*sc for k,d in D.items()},M=M,F0=F,UV0=UV,nb=n,O=C.O*sc,hh=C.hh*sc,C=C,sc=sc,B=B,Pn=P,Dn=D,Jn=J)
def normals(P,T,n):
    x=P[T]; g=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]); N_=np.zeros((n,3))
    for i in range(3): np.add.at(N_,T[:,i],g)
    return N_/(np.linalg.norm(N_,axis=1,keepdims=True)+1e-15)
VRM_EXPR=('happy','angry','sad','relaxed','surprised','aa','ih','ou','ee','oh','blink','blinkLeft','blinkRight')
def add_vrm(G,m,name,mn,names):
    """VRM 1.0：人形骨骼、表情、视线、MToon 卡通着色"""
    lin=lambda h:[round((int(h[i:i+2],16)/255)**2.2,4) for i in(1,3,5)]; ms=[i for i,n in enumerate(G['nodes']) if 'mesh' in n and G['meshes'][n['mesh']]['primitives'][0].get('targets')]
    tn=lambda i:G['meshes'][G['nodes'][i]['mesh']]['extras']['targetNames']; bind=lambda k:[dict(node=i,index=tn(i).index(k),weight=1.) for i in ms if k in tn(i)]; ov=dict(blink=dict(happy='block',relaxed='block')); ex={k:dict(morphTargetBinds=bind(k),isBinary=False,overrideBlink='block' if k in('happy','relaxed') else 'none',overrideLookAt='none',overrideMouth='block' if k in('happy','surprised') else 'none') for k in VRM_EXPR}
    head=np.array(m['J']['head'][1]); eye=(m['J']['leftEye'][1]+m['J']['rightEye'][1])/2; rng=lambda o:dict(inputMaxValue=90.,outputScale=o)
    G['extensionsUsed']+=['VRMC_vrm','VRMC_materials_mtoon']; G.setdefault('extensions',{})['VRMC_vrm']=dict(specVersion='1.0',meta=dict(name=name,version='1.0',authors=['3d-resources'],copyrightInformation='MIT License',licenseUrl='https://vrm.dev/licenses/1.0/',avatarPermission='everyone',commercialUsage='corporation',creditNotation='required',allowRedistribution=True,modification='allowModificationRedistribution',otherLicenseUrl='https://github.com/qiaob/3d-resources/blob/main/LICENSE'),
        humanoid=dict(humanBones={n:dict(node=i) for i,n in enumerate(names)}),expressions=dict(preset=ex,custom={k:dict(morphTargetBinds=bind(k),isBinary=False,overrideBlink='none',overrideLookAt='none',overrideMouth='none') for k in('Fat','Thin')}),
        lookAt=dict(offsetFromHeadBone=[float(x) for x in eye-head],type='bone',rangeMapHorizontalInner=rng(8.),rangeMapHorizontalOuter=rng(8.),rangeMapVerticalDown=rng(7.),rangeMapVerticalUp=rng(7.)),firstPerson=dict(meshAnnotations=[]))
    for i,t in enumerate(G['materials']):
        if i==1: continue
        c=t['pbrMetallicRoughness'].get('baseColorFactor'); e=dict(specVersion='1.0',shadingShiftFactor=-.05,shadingToonyFactor=.95,giEqualizationFactor=.9,shadeColorFactor=[.76,.60,.56] if i==0 else [x*.68 for x in (c or [1,1,1])[:3]])
        if c is None and i: e.update(shadeColorFactor=[.60,.55,.62],shadeMultiplyTexture=dict(index=1))
        if i==0: e['shadeMultiplyTexture']=dict(index=0)
        t['extensions']=dict(VRMC_materials_mtoon=e)
def write(m,name,anims,outline=.0011,vrm=False):
    outline*=m.get('sc',1)**.5
    """展开 UV 接缝并写成 GLB"""
    tri=[];tuv=[]
    for f,u in zip(m['F'],m['UV']):
        for a,b,c in([(0,1,2)] if len(f)==3 else [(0,1,2),(0,2,3)]): tri.append((f[a],f[b],f[c])); tuv+=[u[a],u[b],u[c]]
    T=np.array(tri); fit=m.get('fit'); hid=np.zeros(len(m['F']),bool)
    if fit: hid[:len(fit['hide'])]=fit['hide']
    hid=np.repeat(hid,[1 if len(f)==3 else 2 for f in m['F']]); kp=np.repeat(~hid,3); key=np.c_[T.reshape(-1),np.round(np.array(tuv)*4096).astype(int)]; uq,inv=np.unique(key[kp],axis=0,return_inverse=True); vi=uq[:,0]; uv=uq[:,1:]/4096; I=np.zeros(len(T)*3,int); I[kp]=inv.ravel(); I=I.reshape(-1,3)
    P=m['P']; Nn=normals(P,T,len(P)); W=m['W'][vi]; top=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,top,1); w[w<.004]=0; w/=w.sum(1,keepdims=True); top[w==0]=0
    B=bytearray(); names=m['names']; nj=len(names); G=dict(asset=dict(version='2.0',generator='3d-resources human'),extensionsUsed=['KHR_materials_unlit'],scene=0,accessors=[],bufferViews=[],meshes=[],nodes=[],animations=[])
    def raw(b,**k):
        while len(B)%4:B.append(0)
        G['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),**k));B.extend(b);return len(G['bufferViews'])-1
    CT={'f':5126,'H':5123,'B':5121}
    def acc(a,ty,mm=False,**k):
        a=np.ascontiguousarray(a); d=dict(bufferView=raw(a.tobytes(),**k),componentType=CT[a.dtype.char],count=len(a),type=ty)
        if mm: d.update(min=np.atleast_1d(a.min(0)).astype(float).tolist(),max=np.atleast_1d(a.max(0)).astype(float).tolist())
        G['accessors'].append(d);return len(G['accessors'])-1
    def sparse(a,eps):
        """变形目标只存动了的点"""
        a=np.asarray(a,'<f4').copy(); a[abs(a).max(1)<eps]=0; ix=np.nonzero(a.any(1))[0]
        if len(ix)>.6*len(a) or not len(ix): return acc(a,'VEC3',True)
        i=raw(ix.astype('<u2').tobytes()); v=raw(np.ascontiguousarray(a[ix]).tobytes()); G['accessors'].append(dict(componentType=5126,count=len(a),type='VEC3',min=a.min(0).astype(float).tolist(),max=a.max(0).astype(float).tolist(),sparse=dict(count=len(ix),indices=dict(bufferView=i,componentType=5123),values=dict(bufferView=v)))); return len(G['accessors'])-1
    VB=dict(target=34962); f4=lambda a:np.asarray(a,'<f4')
    pos=np.array([m['J'][k][1] for k in names]); par=[names.index(m['J'][k][0]) if m['J'][k][0] else -1 for k in names]
    for i,k in enumerate(names):
        nd=dict(name=k,translation=[float(x) for x in pos[i]-(pos[par[i]] if par[i]>=0 else 0)]); ch=[q for q in range(nj) if par[q]==i]
        if ch: nd['children']=ch
        G['nodes'].append(nd)
    ibm=np.tile(np.eye(4),(nj,1,1)); ibm[:,3,:3]=-pos; G['skins']=[dict(joints=list(range(nj)),skeleton=0,inverseBindMatrices=acc(f4(ibm.reshape(nj,16)),'MAT4'))]
    jt=acc(top.astype('<u2'),'VEC4',**VB); wt=acc(f4(w),'VEC4',**VB); uvA=acc(f4(uv),'VEC2',**VB); nA=acc(f4(Nn[vi]),'VEC3',**VB)
    body=vi[I[:,0]]<m['nb']; O=P+Nn*outline
    tg=[];to=[]; mn=list(m['D'])
    for k in mn:
        d=m['D'][k]; n2=normals(P+d,T,len(P)); dn=n2-Nn; dn[np.linalg.norm(d,axis=1)<1e-7]*=(abs(dn[np.linalg.norm(d,axis=1)<1e-7]).max(1,keepdims=True)>1e-4); q=sparse(dn[vi],2e-3); tg.append(dict(POSITION=sparse(d[vi],2e-6),NORMAL=q)); to.append(dict(POSITION=sparse((d+dn*outline)[vi],4e-6)))
    def mesh(nm,p,idx,mat,t,norm=True):
        a=dict(POSITION=acc(f4(p[vi]),'VEC3',True,**VB),JOINTS_0=jt,WEIGHTS_0=wt); a|=dict(NORMAL=nA,TEXCOORD_0=uvA) if norm else {}
        pr=dict(attributes=a,indices=acc(idx.reshape(-1).astype('<u2'),'SCALAR',target=34963),material=mat); e={}
        if t: pr['targets']=t; e=dict(weights=[0]*len(t),extras=dict(targetNames=mn))
        G['meshes'].append(dict(name=nm,primitives=[pr],**e)); G['nodes'].append(dict(name=nm,mesh=len(G['meshes'])-1,skin=0))
    # 描边不包眼睛和嘴内部
    im=texture(m['F0'],m['M'],m['UV0'],m); b=io.BytesIO(); im.save(b,'PNG'); cen=np.array([P[list(f)].mean(0) for f in m['F0']]); hc=(cen-m['O'])/m['hh']; mf=np.array([x in('white','mouth','lip') for x in m['M']])|((abs(hc[:,0])<.31)&(hc[:,1]>.07)&(hc[:,1]<.60)&(hc[:,2]>.18)); fi=np.repeat(np.r_[mf,np.zeros(len(m['F'])-len(mf),bool)],[1 if len(f)==3 else 2 for f in m['F']]) 
    mesh(name,P,I[~hid],0,tg); mesh(name+'_Outline',O,I[body&~fi&~hid][:,::-1],1,to,False)
    G['images']=[dict(bufferView=raw(b.getvalue()),mimeType='image/png',name=name)]; G['samplers']=[dict(magFilter=9729,minFilter=9987)]; G['textures']=[dict(source=0,sampler=0)]
    G['materials']=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.8)),dict(name=name+'_Outline',pbrMetallicRoughness=dict(baseColorFactor=[.10,.045,.035,1],metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))]
    if m.get('hair'):
        HP,HF,hc=m['hair']; q=[]
        for f in HF: q+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
        q=np.array(q); hn=normals(HP,q,len(HP)); hj=np.zeros((len(HP),4),'<u2'); hj[:,0]=names.index('head'); hw=np.zeros((len(HP),4)); hw[:,0]=1; J0=acc(hj,'VEC4',**VB); W0=acc(f4(hw),'VEC4',**VB); N0=acc(f4(hn),'VEC3',**VB); lin=[(int(hc[i:i+2],16)/255)**2.2 for i in(1,3,5)]
        G['materials'].append(dict(name=name+'_Hair',pbrMetallicRoughness=dict(baseColorFactor=[*lin,1],metallicFactor=0,roughnessFactor=.8)))
        for nm,p,ii,mt in((name+'_Hair',HP,q,2),(name+'_Hair_Outline',HP+hn*outline,q[:,::-1],1)):
            at=dict(POSITION=acc(f4(p),'VEC3',True,**VB),JOINTS_0=J0,WEIGHTS_0=W0)|(dict(NORMAL=N0) if mt==2 else {}); G['meshes'].append(dict(name=nm,primitives=[dict(attributes=at,indices=acc(ii.reshape(-1).astype('<u2'),'SCALAR',target=34963),material=mt)])); G['nodes'].append(dict(name=nm,mesh=len(G['meshes'])-1,skin=0))
    if fit:
        FP,sc=fit['V']*m['sc'],m['sc']; q=np.array([t for f in fit['F'] for t in[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]]); qc=np.array([c for f,c in zip(fit['F'],fit['c']) for _ in range(len(f)-2)]); key=np.c_[q.reshape(-1),np.repeat(qc,3)]; uq,inv=np.unique(key,axis=0,return_inverse=True); qi=inv.reshape(-1,3); fv=uq[:,0]; npal=len(fit['pal'])
        fn=normals(FP,q,len(FP)); cx=(uq[:,1]%8+.5)/8; cy=(uq[:,1]//8+.5)/8; W2=fit['W'][fv]; tp=np.argsort(-W2,1)[:,:4]; w2=np.take_along_axis(W2,tp,1); w2/=w2.sum(1,keepdims=True); tp[w2==0]=0
        pi=Image.new('RGB',(128,128),'#ffffff'); pd=ImageDraw.Draw(pi)
        for i,h in enumerate(fit['pal']): pd.rectangle([i%8*16,i//8*16,i%8*16+15,i//8*16+15],fill=h)
        pb=io.BytesIO(); pi.save(pb,'PNG'); G['images'].append(dict(bufferView=raw(pb.getvalue()),mimeType='image/png',name=name+'_Outfit')); G['samplers'].append(dict(magFilter=9728,minFilter=9728)); G['textures'].append(dict(source=1,sampler=1)); G['materials'].append(dict(name=name+'_Outfit',pbrMetallicRoughness=dict(baseColorTexture=dict(index=1),metallicFactor=0,roughnessFactor=.85))); mi=len(G['materials'])-1
        J1=acc(tp.astype('<u2'),'VEC4',**VB); W1=acc(f4(w2),'VEC4',**VB); N1=acc(f4(fn[fv]),'VEC3',**VB); U1=acc(f4(np.c_[cx,cy]),'VEC2',**VB); big='<u2' if len(fv)<65535 else '<u4'
        for nm,off,ii,mt in((name+'_Outfit',0,qi,mi),(name+'_Outfit_Outline',outline,qi[~np.isin(qc,list(fit['noline']))][:,::-1],1)):
            ta=[]
            for k in('Fat','Thin'): d=fit['D'][k]*sc; n2=normals(FP+d,q,len(FP)); ta.append(dict(POSITION=acc(f4((d+(n2-fn)*off)[fv]),'VEC3',True,**VB))|(dict(NORMAL=acc(f4((n2-fn)[fv]),'VEC3',**VB)) if not off else {}))
            at=dict(POSITION=acc(f4((FP+fn*off)[fv]),'VEC3',True,**VB),JOINTS_0=J1,WEIGHTS_0=W1)|(dict(NORMAL=N1,TEXCOORD_0=U1) if not off else {}); G['meshes'].append(dict(name=nm,primitives=[dict(attributes=at,indices=acc(ii.reshape(-1).astype(big),'SCALAR',target=34963),material=mt,targets=ta)],weights=[0,0],extras=dict(targetNames=['Fat','Thin']))); G['nodes'].append(dict(name=nm,mesh=len(G['meshes'])-1,skin=0))
    G['nodes'].append(dict(name='Armature',children=[0]+list(range(nj,len(G['nodes']))))); G['scenes']=[dict(nodes=[len(G['nodes'])-1])]
    for an,(t,rot,hy) in (anims or {}).items():
        s=[];c=[]; ti=acc(f4(t),'SCALAR',True)
        t2=acc(f4([t[0],t[-1]]),'SCALAR',True)
        for k,q in rot.items():
            if len(q)==1: q=np.repeat(q,2,0)
            s.append(dict(input=ti if len(q)==len(t) else t2,output=acc(f4(q),'VEC4'),interpolation='LINEAR'));c.append(dict(sampler=len(s)-1,target=dict(node=names.index(k),path='rotation')))
        s.append(dict(input=ti,output=acc(f4(hy),'VEC3'),interpolation='LINEAR'));c.append(dict(sampler=len(s)-1,target=dict(node=0,path='translation'))); G['animations'].append(dict(name=an,samplers=s,channels=c))
    if not G['animations']: del G['animations']
    if vrm: add_vrm(G,m,name,mn,names)
    while len(B)%4:B.append(0)
    G['buffers']=[dict(byteLength=len(B))]; j=json.dumps(G,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    return struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x4E4942)+bytes(B),len(I),len(vi)
if __name__=='__main__':
    from pathlib import Path; import anims
    ap=argparse.ArgumentParser(); ap.add_argument('ids',nargs='*'); ap.add_argument('-o',default='out'); ap.add_argument('--height',type=float); ap.add_argument('--weight',type=float,default=0); ap.add_argument('--name'); ap.add_argument('--hair'); ap.add_argument('--bald',action='store_true'); ap.add_argument('--vrm',action='store_true',help='同时输出 VRM 1.0'); ap.add_argument('--anims',action='store_true',help='把动作也写进角色文件'); ap.add_argument('--motion',action='store_true',help='输出动作库：光头白模加全部动作'); ap.add_argument('--style',choices=['anime','chibi']); a=ap.parse_args(); Path(a.o).mkdir(exist_ok=True,parents=True)
    ids=a.ids or (bodies.PRESETS if a.style else ['adult-male','adult-female'])
    for i in ids:
        B=bodies.get(i,a.height and a.height/100,a.weight,a.style); m=assemble(B)
        if a.style and not a.bald and not a.motion: import hair; h=hair.make(m['C'],B,a.hair or bodies.HAIR[i][0],bodies.HAIR[i][1]); m['hair']=(h[0]*m['sc'],h[1],h[2])
        n=a.name or ''.join(x.title() for x in (a.style or '').split()+i.split('-')); o=Path(a.o); clips=anims.clips(m,B)
        b,t,v=write(m,n,clips if a.motion or a.anims else None); (o/f'{n}.glb').write_bytes(b)
        if a.vrm: (o/f'{n}.vrm').write_bytes(write(m,n,None,vrm=True)[0])
        Q=m['P']; hips=m['J']['hips'][1][1]; j=json.dumps(dict(id=i,style=a.style,name=n,height=round(float(Q[:,1].max())*100),heads=round(float(Q[:,1].max()/m['hh']),1),tris=t,verts=v,hips=round(float(hips),4),speed={k:round(float(x),2) for k,x in m['speed'].items()},mb=round(len(b)/1e6,1),width=round(float(np.ptp(Q[abs(Q[:,1]-m['J']['chest'][1][1])<.02*m['sc']][:,2]))*100,1))); print(j,flush=True)
