import check as C,bot as B,numpy as np
G={k:v for k,v in C.SOLID.items() if v[0] in('torso','head')}
for i,(l,mt,m) in enumerate(B.ELEC):
    print(i,mt,np.array(m.bounding_box()).round(0).tolist(),{k:round(v,1) for k,(kl,s) in G.items() if kl==l and (v:=(s^m).volume())>.5},{j:round(v) for j,(l2,_,m2) in enumerate(B.ELEC) if j>i and (v:=(m^m2).volume())>.5})
