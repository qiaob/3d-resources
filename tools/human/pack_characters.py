"""把完整角色整理进 game/characters/。用法：python pack_characters.py <characters.py 的输出目录> <规格 jsonl>"""
import sys,json,shutil
from pathlib import Path
import bodies; from characters import CAST; from preview import view
ROOT=Path(__file__).resolve().parents[2]; SRC=Path(sys.argv[1]).resolve(); SP={(r['id'],r['style']):r for r in map(json.loads,open(sys.argv[2]))}
for i,(b,zh,en,who,hs,hc,bd,fn,desc) in CAST.items():
    if (i,'anime') not in SP: continue
    d=ROOT/'game/characters'/i; (d/'model').mkdir(parents=True,exist_ok=True); (d/'preview/thumbs').mkdir(parents=True,exist_ok=True); R=[SP[i,s] for s in('anime','chibi')]
    for r in R:
        for e in('glb','fbx','vrm'): shutil.copy(SRC/f"{r['name']}.{e}",d/'model')
    J=[]
    for r in R:
        h=r['height']/100; hh=h/bodies.STYLES[r['style']][b]['heads']; u=d/'model'/f"{r['name']}.glb"
        J+=[dict(u=u,a=a,t=t,yaw=y,c=(0,h*.53,0),s=h*1.2) for a,t,y in(('Idle',0,.35),('Idle',0,3.5),('Walk',.55,.9))]+[dict(u=u,a='Idle',yaw=.25,c=(0,h-hh*.5,0),s=hh*1.55,m=dict(happy=1))]
        view([dict(u=u,a='Idle',yaw=.35,c=(0,h*.52,0),s=h*1.14)],1,480,360).save(d/f"preview/thumbs/{i}-{r['style']}.jpg",quality=88)
    view(J,8,220,420).save(d/'preview/preview.jpg',quality=90)
    a,c=R; fem=who[-1]=='女'
    (d/'meta.json').write_text(json.dumps(dict(name=f'{zh} {en}',summary=f'{who}角色，{desc}；动漫和 Q 版两种比例',platforms=['手机','电脑','网页','桌面宠物'],styles=['卡通渲染','Q 版'],themes=['人物','农场','求生'] if 'hat' in fn.__code__.co_names else ['人物','现代','日常'],status='可用，未在引擎实测',license='MIT',cover='preview/preview.jpg',backdrop='#e9e4dc',
      specs={'身份':who,'身高':f"{a['height']} cm",'头身比':f"动漫 {bodies.STYLES['anime'][b]['heads']:.1f}，Q 版 {bodies.STYLES['chibi'][b]['heads']:.1f}",'三角面':f"约 {round(a['total']/1e4,1)} 万，含描边",'骨骼':'54 根，VRM 人形命名','表情':'13 个，另有胖、瘦','动作':'见人体动作库'},
      models=[dict(id=f"{i}-{r['style']}",name=f"{zh} {'动漫' if r['style']=='anime' else 'Q版'}",file=f"model/{r['name']}.glb",note='',orbit='20deg 82deg auto') for r in R]),ensure_ascii=False,indent=2)+'\n','utf8')
    row=lambda r:f"| {'动漫' if r['style']=='anime' else 'Q 版'} | `{r['name']}` | {r['height']} cm | {r['hips']:.3f} m | {r['tris']['body']+r['tris']['_Hair']+r['tris']['_Outfit']:,} | {r['total']:,} |"
    (d/'README.md').write_text(f'''# {zh} {en}

{who}，{desc}。原创角色。

![预览](preview/preview.jpg)

左边四张是动漫比例，右边四张是 Q 版。[在线换动作、换表情](https://qiaob.github.io/3d-resources/characters.html#{i})

## 规格

| 比例 | 文件 | 身高（含鞋底） | 胯高 | 三角面 | 含描边 |
|---|---|--:|--:|--:|--:|
{row(a)}
{row(c)}

| 项目 | 数值 |
|---|---|
| 网格 | 身体、头发 `_Hair`、衣服 `_Outfit`，各有一层描边 `_Outline` |
| 骨骼 | 54 根，和[人体白模](../human-base-anime)完全相同 |
| 表情 | happy、angry、sad、relaxed、surprised、blink、blinkLeft、blinkRight、aa、ih、ou、ee、oh |
| 体型调节 | `Fat`、`Thin`，身体和衣服都要设成同样的值 |
| 贴图 | 身体 1024 × 1024，衣服 128 × 128 色板，已内嵌 |
| 原点 | 两脚之间的地面 |
| 单位和朝向 | 米，Y 轴朝上，面朝 +Z |
| 已测试的引擎 | 无；VRM 用 three-vrm 3 加载过 |

## 动作在哪

这个文件夹只有角色，单独打开会看到 T 字姿势。动作统一放在 [`game/animations/`](../../animations)，18 个角色和白模共用同一套骨骼，所以动作只存一份：

- [基础](../../animations/human-motion)（待机、走、跑、坐、挥手）、[生活](../../animations/human-daily)、[战斗](../../animations/human-combat)、[劳动和道具](../../animations/human-work)
- 动漫比例配 `*.glb`，Q 版配 `*_Chibi.glb`。Unity、Unreal、Blender 和 three.js 的用法见[动作目录说明](../../animations)。

## 导入

- `model/` 里有 GLB、FBX 和 VRM 1.0，文件里没有动作，动作用[人体动作库](../../animations/human-motion)，按胯高缩放。
- VRM 自带卡通着色。GLB 和 FBX 要自己换成卡通着色器，否则会偏写实。
- 换衣服颜色，改 `_Outfit` 的色板贴图即可。
- 被衣服完全盖住的身体已经删掉，不能直接脱换衣服；要换装，用[白模](../human-base-anime)重新生成。

## 局限

头发{'和裙子' if 'skirt' in fn.__code__.co_names else ''}没有飘动用的骨骼{'；坐下时裙摆保持筒形，不会垂下来' if 'skirt' in fn.__code__.co_names else ''}。{'帽子、背包和腰包属于衣服网格，不能单独摘下。' if 'hat' in fn.__code__.co_names else ''}没有牙齿和舌头。

## 来源

原创，由 [`tools/human/`](../../../tools/human) 里的脚本从零生成，没有使用第三方模型。

## 许可

[MIT](../../../LICENSE)。
''','utf8'); print(i,flush=True)
