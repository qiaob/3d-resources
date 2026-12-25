import armp as A,numpy as np
P=A.build(); P['gauge']=A.gauge()
R={'+y':(0,0,0),'-y':(180,0,0),'+x':(0,0,90),'-x':(0,0,-90),'+z':(-90,0,0),'-z':(90,0,0)} # 哪个方向朝上
for k,m in P.items():
    if k[:-2] in('middle','ring','little'): continue
    o=[]
    for n,r in R.items():
        g=m.rotate(r).to_mesh(); v=np.asarray(g.vert_properties,float)[:,:3]; t=v[np.asarray(g.tri_verts)]; c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(c,axis=1)/2; nz=c[:,1]/(2*a+1e-12); h=t[:,:,1].mean(1)-v[:,1].min(); bed=(nz<-.99)&(h<.05); ov=(nz<-.72)&~bed; o.append('%s 贴床%5.0f 悬空%5.0f 高%4.0f'%(n,a[bed].sum(),a[ov].sum(),np.ptp(v[:,1])))
    print('%-11s'%k,' | '.join(o))
