"""把 STL 画成多视角图（简单深度渲染，不依赖显卡）"""
import numpy as np,trimesh,sys
from PIL import Image
def render(ms,view,size=520,span=None,ctr=None):
    """ms: [(V,F,颜色)]；view: (方位角, 俯仰角)"""
    a,e=np.radians(view); f=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); r=np.array([np.cos(a),0,-np.sin(a)]); u=np.cross(f,r); R=np.stack([r,u,f]); al=np.concatenate([v for v,_,_ in ms]); c=(al.min(0)+al.max(0))/2 if ctr is None else np.array(ctr); span=span or np.linalg.norm(np.ptp(al,axis=0))*1.02; k=size/span
    Z=np.full((size,size),-1e9); I=np.full((size,size,3),236,np.uint8); L=np.array([-.35,.6,.72]); L/=np.linalg.norm(L)
    for V,F,col in ms:
        P=(V-c)@R.T; X=P[:,0]*k+size/2; Y=size/2-P[:,1]*k; T=P[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ln=np.linalg.norm(n,axis=1)+1e-12; n/=ln[:,None]; sh=.35+.65*np.clip(n@L,0,1)
        for i in np.flatnonzero(n[:,2]>1e-6):
            x,y,z=X[F[i]],Y[F[i]],P[F[i],2]; x0,x1=max(int(x.min()),0),min(int(np.ceil(x.max())),size-1); y0,y1=max(int(y.min()),0),min(int(np.ceil(y.max())),size-1)
            if x1<x0 or y1<y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); d=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(d)<1e-9: continue
            w0=((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; w1=((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; w2=1-w0-w1; ok=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6); zz=w0*z[0]+w1*z[1]+w2*z[2]; s=Z[y0:y1+1,x0:x1+1]; m=ok&(zz>s); s[m]=zz[m]; I[y0:y1+1,x0:x1+1][m]=np.clip(np.array(col)*sh[i],0,255)
    return I
def sheet(L,cols,out): 
    h,w=L[0].shape[:2]; r=-(-len(L)//cols); S=np.full((h*r,w*cols,3),236,np.uint8)
    for i,x in enumerate(L): S[i//cols*h:(i//cols+1)*h,i%cols*w:(i%cols+1)*w]=x
    Image.fromarray(S).save(out,quality=90)
if __name__=='__main__':
    m=trimesh.load(sys.argv[1]); m.apply_scale(1000 if m.extents.max()<1 else 1); q=[(m.vertices,m.faces,(190,195,205))]; sheet([render(q,v) for v in((30,25),(180+30,25),(0,0),(180,0),(90,0),(0,89))],3,sys.argv[2])
