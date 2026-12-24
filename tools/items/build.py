"""生成物品。用法：python build.py [--pack] [--sheet 图.jpg] [--cat 类型] [id ...]
--pack 写入 game/<类型>/<id>/（GLB、碰撞体、meta.json、README.md）"""
import sys,json,argparse,importlib,time
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'produce'))
from kit import REG,Item
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
for m in('weapons','furniture','plants','street','pickups','household','structures','food','vehicles','themes','scifi','wear','city','arms','materials','biomes','eastern','interiors','fantasy','frontier','food2','rooms','scenes','flora','wheels','leisure','arcade','armory','tilesets','season','houses','scenes2','living','furn2','garden','relics','civic','arms4','modular','fleet','food3','icons','worlds','scenes3','wear2','studio','terrain','worlds2','funfair','stylesets','elemental','grove','scenes4','landmarks','towerdef','shopfit','gadgets','scenes5','rides2','scibase','bandkit','decor','farm2','flags2','medieval','harbor2','eastern2','scenes6','daily','handheld','cropstage','resnode','basekit','tooltier','homestead','homescene','extras'):
    if (Path(__file__).parent/f'{m}.py').exists(): importlib.import_module(m)
camel=lambda i:''.join(w.capitalize() for w in i.split('-'))
ORI=dict(kit='建造网格的对齐点：地基、地板和屋顶在 2 m 格子的中心，墙在底边中点，门在合页底部',ground='格子中心，地表在 y=0',keep='场景中心的地面',base='底面中心，放在地面或桌面上即可',grip='握把中心，方便直接挂到手上；刃尖朝 +Y',center='物体中心',wall='背面中心，贴墙放；正面朝 +Z',hang='顶部挂点，向下悬挂',grid='模块中心的底部，按 2 m 网格摆放即可对齐',floor='模块中心，可走的表面在 y=0，按 2 m 网格摆放',hinge='合页一侧的底部，绕 Y 轴旋转即可开关',pivot='转轴中心，绕 Z 轴摆动',pipe='管道中心线交点，端口在 ±0.5 m 处',corner='墙角（左上角），向右下展开')
def make(i):
    r=REG[i]; k=Item(); r['fn'](k)
    if r['origin']=='wall':
        a=np.concatenate([m.v for m in k.p]); o=np.array([-(a[:,0].min()+a[:,0].max())/2,-(a[:,1].min()+a[:,1].max())/2,-a[:,2].min()]); k.p=[m.at(*o) for m in k.p]; k.h={q:[v+o for v in x] for q,x in k.h.items()}; k.parts={q:v+o for q,v in k.parts.items()}
    if r['origin']=='hang':
        a=np.concatenate([m.v for m in k.p]); o=np.array([0,-a[:,1].max(),0]); k.p=[m.at(*o) for m in k.p]; k.h={q:[v+o for v in x] for q,x in k.h.items()}; k.parts={q:v+o for q,v in k.parts.items()}
    b=k.build(camel(i),'base' if r['origin']=='base' else 'keep',**r['kw']); return k,b
def pack(i):
    from collision import hull,glb
    r=REG[i]; k,b=make(i); n=camel(i); d=ROOT/'game'/r['cat']/i; (d/'model').mkdir(parents=True,exist_ok=True); (d/'model'/f'{n}.glb').write_bytes(b); H=[hull(p) for p in k.hulls]; (d/'model'/f'{n}_Collision.glb').write_bytes(glb(n+'_Collision',H)); w,h,z=k.dims*100; f=lambda x:f'{x/100:.2f}' if max(w,h,z)>=300 else f'{x:.1f}'; u='m' if max(w,h,z)>=300 else 'cm'; size=f'宽 {f(w)} × 高 {f(h)} × 深 {f(z)} {u}'; nh,nt=len(H),sum(len(x[1]) for x in H); mats=1+any(c[0]=='e' for c in k.pal)+any(c[0]=='g' for c in k.pal)*1+(not all(c[0] in'eg' for c in k.pal))
    (d/'meta.json').write_text(json.dumps(dict(name=f"{r['zh']} {r['en']}",summary=r['desc'],platforms=['手机','电脑','网页'],styles=['卡通渲染'],themes=r['themes'],status='可用，未在引擎实测',license='MIT',cover=f'preview/thumbs/{i}.jpg',backdrop='#e9e4dc',specs={'尺寸':size,'碰撞体':f'{nh} 个凸包',**({'可动部件':f'{len(k.parts)} 个'} if k.parts else {})},models=[dict(id=i,name=r['zh'],file=f'model/{n}.glb',note='',orbit=r.get('orbit','-30deg 72deg auto'))]),ensure_ascii=False,indent=2)+'\n','utf8')
    glow='\n带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。\n' if any(c[0] in'eg' for c in k.pal) else ''
    (d/'README.md').write_text(f'''# {r['zh']} {r['en']}

{r['desc']}。

![预览](preview/thumbs/{i}.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | {size}，按常见大小估计 |
| 三角面 | {k.tris:,}，另有描边 {k.outl:,} |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | {nh} 个凸包，{nt} 面，在 `{n}_Collision` 里 |
| 骨骼 / 动作 | {'无骨骼。可动部件是单独的节点：'+'、'.join(f'`{n}_{q}`' for q in k.parts)+'，原点在转轴上，直接旋转即可' if k.parts else '无，静态模型'} |
| 原点 | {ORI[r['origin']]} |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |
{glow}{(chr(10)+r['note']+chr(10)) if r['note'] else ''}
## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `{n}_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `{n}_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
''','utf8'); return f"{i:22s} {size} 面 {k.tris} 凸包 {nh} {len(b)//1024}KB"
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('ids',nargs='*'); ap.add_argument('--pack',action='store_true'); ap.add_argument('--cat'); ap.add_argument('--sheet'); ap.add_argument('--cols',type=int,default=8); a=ap.parse_args(); ids=a.ids or [i for i in REG if not a.cat or REG[i]['cat']==a.cat]; T=[]
    out=Path('/tmp/items'); out.mkdir(exist_ok=True)
    for i in ids:
        if a.pack: print(pack(i),flush=True)
        else: k,b=make(i); (out/f'{camel(i)}.glb').write_bytes(b); T.append((i,k.tris,k.dims))
    if not a.pack: print(len(ids),'个 最大面数',max(T,key=lambda x:x[1])[:2],'平均',int(np.mean([t[1] for t in T])))
