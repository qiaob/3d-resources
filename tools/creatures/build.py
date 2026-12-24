"""生成动物和怪物。用法：python build.py [--pack] [id ...]"""
import sys,argparse,importlib,json
from pathlib import Path
from rig import *
ROOT=Path(__file__).resolve().parents[2]
for m in('animals','birds','monsters','more','more2','more3','more4','more5','more6','more7','more8'):
    if (Path(__file__).parent/f'{m}.py').exists(): importlib.import_module(m)
camel=lambda i:''.join(w.capitalize() for w in i.split('-'))
def make(i):
    c=Cr(); CR[i]['fn'](c); b=export(c,camel(i))
    if getattr(c,'fix',None): # 倒地动作：逐帧把最低点放到地面
        for n in c.fix:
            d,f,l,nt=c.clips[n]; rt=list(c.bones)[0]
            def g(t,f=f,n=n):
                p=f(t); y=c.skin(p,c.P[::2],c.J[::2],c.W[::2])[:,1].min(); return p.mov(rt,y=-y) if y<0 or not getattr(c,'soft',0) and (n=='sleep' or t>.3) else p
            c.clips[n]=(d,g,l,nt)
        b=export(c,camel(i))
    return c,b
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('ids',nargs='*'); ap.add_argument('--pack',action='store_true'); a=ap.parse_args(); out=Path('/tmp/creatures'); out.mkdir(exist_ok=True)
    for i in a.ids or CR:
        if a.pack:
            from pack import pack; print(pack(i),flush=True)
        else:
            c,b=make(i); (out/f'{camel(i)}.glb').write_bytes(b); print(i,'面',c.tris,'骨',len(c.bones),f'{len(b)//1024}KB','尺寸',np.round(c.dims,2),' '.join(f'{n}:{x:.3f}/{y:.3f}' for n,(x,y) in c.lift.items()),flush=True)
