import armp as A,numpy as np,time,sys
t=time.time(); P=A.build(); S=A.servos(); L=A.plugs()
for k,m in P.items():
    d=m.decompose(); b=np.array(m.bounding_box()); print('%-12s %6.1f cm3 块数%d %s 尺寸 %s'%(k,m.volume()/1000,len(d),m.status(),(b[3:]-b[:3]).round(1)),[round(x.volume(),1) for x in d][:5] if len(d)>1 else '')
al={**{k:m for k,m in P.items() if k!='sword'},**{k:m for k,(j,m) in S.items()},**{k:m for k,(j,m) in L.items()}}
own={**A.ON,**{k:j for k,(j,m) in {**S,**L}.items()}}; ns=list(al); print('零位重叠 mm3：')
for i,a in enumerate(ns):
    for b in ns[i+1:]:
        v=(al[a]^al[b]).volume()
        if v>1: print('  ',a,'×',b,round(v,1))
print('%.0fs'%(time.time()-t))
