"""壁厚：从表面向内打射线，列出小于 0.8 mm 的面积"""
import armp as A,numpy as np,trimesh,sys
def ray(o,d,T):
    a,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0]; R=np.full(len(o),99.)
    for i in range(len(o)):
        h=np.cross(d[i],e2); det=(e1*h).sum(1); ok=abs(det)>1e-12; f=np.where(ok,1/np.where(ok,det,1),0); s=o[i]-a; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@d[i]); t=f*(e2*q).sum(1); k=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-4)
        if k.any(): R[i]=t[k].min()
    return R
P=A.build(); ks=[k for k in P if k not in('sword','stand_post') and k[:-2] not in('middle','ring','little')]
for k in ks:
    g=P[k].to_mesh(); m=trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts)); p,f=trimesh.sample.sample_surface(m,1500,seed=1); n=m.face_normals[f]; d=ray(p-n*.01,-n,m.triangles); q=d<.8
    c=np.round(p[q]/6)*6; u,cnt=np.unique(c,axis=0,return_counts=True); i=np.argsort(-cnt)[:3]; print('%-11s 薄于0.8 %.1f%%'%(k,100*q.mean()),[(u[j].tolist(),int(cnt[j]),round(float(d[q][(c==u[j]).all(1)].min()),2)) for j in i])
