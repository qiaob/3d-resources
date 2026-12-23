import sys,os,time
from fruits import F
from vegs import G
from fruits2 import F2
F={**F,**F2}
try:
    from vegs2 import G2; G={**G,**G2}
except ImportError: pass
from kit import *
import kit
def camel(i): return ''.join(w.capitalize() for w in i.split('-'))
def make(i):
    a,o=(F.get(i) or G.get(i))(); fl=o.pop('flip',False)
    if fl: # 弯的横放时拱起朝上
        for k in range(len(a.v)): a.v[k]=a.v[k]*V(1,1,1)
    b=a.done(name=camel(i),**o); return a,b
if __name__=='__main__':
    ids=sys.argv[1:] or list(F)+list(G); os.makedirs('glb',exist_ok=True)
    for i in ids:
        t=time.time(); a,b=make(i); open(f'glb/{i}.glb','wb').write(b); print(f'{i:14s} {a.tris*2:6d}面 {len(b)//1024:5d}KB 整体 {a.dims.round(1)} 主体 {[(k,x.round(1).tolist()) for k,x in a.info.items()]} {time.time()-t:.1f}s',flush=True)
