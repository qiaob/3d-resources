"""生成动作包。python actions.py -o 输出目录 [--pack daily] [动作名 ...]"""
import sys,json,math,argparse,importlib
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as R
import make,bodies,anims,pose,clash
ROOT=Path(__file__).resolve().parents[2]
PACKS=dict(daily=('HumanDaily','acts_daily'),combat=('HumanCombat','acts_combat'),work=('HumanWork','acts_work'))
def files(): return {m['id']:m['file'] for m in json.loads((ROOT/'catalog.json').read_text('utf8'))}
def props(b,c,t,atr,F):
    out=[]; r=lambda v,n=4:[round(float(x),n) for x in v]
    for p in c.props:
        o=dict(id=p.id,file=F[p.id]); 
        if p.scale!=1: o['scale']=p.scale
        if p.show: o['show']=[p.show[0],min(p.show[1],99)]
        if p.hand in 'RL':
            s=1 if p.hand=='L' else -1; v,a=p.grip(); H=pose.HAND[s]; o|=dict(bone='leftHand' if s>0 else 'rightHand',position=r(b.g[s]/b.k+H.apply(v)),rotation=r((H*a).as_quat()))
        elif p.hand=='O':
            q0=None; vs=[]
            for x in atr:
                q=x['O'][1].as_quat(); q=q if q0 is None or q@q0>=0 else -q; q0=q; vs.append(r([*(x['O'][0]+x['O'][1].apply(np.array(p.pos,float))),*q]))
            o|=dict(position=vs[0][:3],path=dict(t=r(t,3),v=vs) if any(v!=vs[0] for v in vs) or c.gait else dict(t=[0,1],v=[vs[0]]*2))
        else:
            o|=dict(position=r(p.pos),yaw=p.yaw)
            if p.track: tt=np.linspace(0,t[-1],int(t[-1]*12)+1); o['track']=dict(axis='x' if p.node in('Lid','Lever') else 'y',t=r(tt,3),v=r([p.track(x) for x in tt],2))
            if p.node: o['node']=p.node
        out.append(o)
    return out
def build(style,pack,only=None,quiet=False):
    B=bodies.get('adult-male',None,0,style); m=make.assemble(B); b=pose.Body(m,B); sk=clash.Skin(m,b); M=importlib.import_module(PACKS[pack][1]); A={}; J=[]; F=files(); bad=0
    for c in M.C:
        if only and c.name not in only: continue
        (t,q,h),rep,atr,hit=clash.clean(b,sk,c); A[c.name]=(t,q,h); w=[f"{k} {rep[k]*100:.0f}cm" for k in('miss','leg') if rep[k]>.025]+([f"手腕扭 {rep['twist']:.0f}°"] if rep['twist']>150 else [])+[f'{k} 穿 {v[0]}cm' for k,v in hit.items()]
        if w and not quiet: print(f'  {style} {c.name} {c.zh}：'+'，'.join(w)); bad+=1
        e=dict(name=c.name,zh=c.zh,duration=round(float(t[-1]),3),loop=c.loop)
        if c.events: e['events']=c.events
        if c.note: e['note']=c.note
        if c.move: e['move']=c.move
        e['props']=props(b,c,t,atr,F); e['cam']=c.cam or (30,1); J.append(e)
    return m,A,J
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('names',nargs='*'); ap.add_argument('-o',default='out'); ap.add_argument('--pack',default=None); ap.add_argument('--style',default=None); a=ap.parse_args(); O=Path(a.o); O.mkdir(parents=True,exist_ok=True)
    for pk in([a.pack] if a.pack else PACKS):
        for st in([a.style] if a.style else ('anime','chibi')):
            m,A,J=build(st,pk,a.names); n=PACKS[pk][0]+('_Chibi' if st=='chibi' else ''); b,_,_=make.write(m,n,A); (O/f'{n}.glb').write_bytes(b); (O/f'{n}.json').write_text(json.dumps(J,ensure_ascii=False),'utf8'); print(n,len(A),'个动作',round(len(b)/1e6,1),'MB',flush=True)
