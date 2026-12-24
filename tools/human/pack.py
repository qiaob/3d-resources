"""把生成好的白模和动作库整理进 game/。用法：python pack.py <make.py 的输出目录> <规格 jsonl>"""
import sys,json,shutil
from pathlib import Path
import bodies
ROOT=Path(__file__).resolve().parents[2]; SRC=Path(sys.argv[1]); SP=[json.loads(x) for x in open(sys.argv[2])]
def put(d,names,exts):
    (d/'model').mkdir(parents=True,exist_ok=True); (d/'preview').mkdir(exist_ok=True)
    for n in names:
        for e in exts: shutil.copy(SRC/f'{n}.{e}',d/'model')
def meta(d,**k): (d/'meta.json').write_text(json.dumps(dict(platforms=['手机','电脑','网页','桌面宠物'],license='MIT',status='可用，未在引擎实测',backdrop='#e9e4dc')|k,ensure_ascii=False,indent=2)+'\n','utf8')
for st,zh,en,heads,note in(('anime','动漫','Anime','约 4 到 6.3','剧情、冒险类'),('chibi','Q 版','Chibi','约 2.9 到 4.3','休闲、桌面宠物类')):
    R=[r for r in SP if r['style']==st]; d=ROOT/f'game/characters/human-base-{st}'; put(d,[r['name'] for r in R],('glb','fbx','vrm')); Z=zh.replace(' ','')
    other='chibi' if st=='anime' else 'anime'
    meta(d,name=f'{Z}人体白模 Human Base {en}',summary=f'{zh}比例的可复用人体底子，从幼儿到老年 8 个体型，带骨骼、表情和胖瘦调节',styles=['卡通渲染']+(['Q 版'] if st=='chibi' else []),themes=['人物'],cover='preview/preview.jpg',
        specs={'体型':'8 个','身高':'95 到 176 cm','头身比':heads,'三角面':'每个约 1.4 万，另有描边和头发','骨骼':'54 根，VRM 人形命名','变形':'13 个表情，另有胖、瘦'},
        models=[dict(id=f'human-{st}-{r["id"]}',name=f'{Z}{bodies.NAMES[r["id"]]}',file=f'model/{r["name"]}.glb',note='白模',orbit='-20deg 80deg auto') for r in R])
    rows='\n'.join(f'| {bodies.NAMES[r["id"]]} | `{r["name"]}` | {r["height"]} cm | {r["heads"]} | {r["hips"]:.3f} m | {r["speed"]["Walk"]} m/s | {r["speed"]["Run"]} m/s | 高 {r["height"]/100:.2f}、半径 {max(.11,.135*r["height"]/176+.02):.2f} m |' for r in R)
    (d/'README.md').write_text(f'''# {Z}人体白模 Human Base {en}

{zh}比例的人体底子，做角色时在它上面加头发和衣服，不用重新做身体和骨骼。适合{note}游戏。

![预览](preview/preview.jpg)

另一种比例见[{"Q版" if st=="anime" else "动漫"}人体白模](../human-base-{other})，动作见[人体动作库](../../animations/human-motion)。

## 体型

| 体型 | 文件 | 身高 | 头身比 | 胯高 | 走速 | 跑速 | 建议的胶囊碰撞体 |
|---|---|--:|--:|--:|--:|--:|---|
{rows}

走速、跑速是配套动作不打滑时的移动速度。

## 规格

| 项目 | 数值 |
|---|---|
| 三角面 | 身体 {R[0]["tris"]:,}；描边和头发另算 |
| 布线和贴图展开 | 16 个体型（两种比例）完全相同，衣服、贴图、变形可以互通 |
| 骨骼 | 54 根，按 VRM 人形骨骼命名，手指齐全；静止姿势为 T 字，所有骨骼的静止旋转为 0 |
| 表情 | happy、angry、sad、relaxed、surprised、blink、blinkLeft、blinkRight、aa、ih、ou、ee、oh |
| 体型调节 | `Fat`、`Thin` 两个变形，范围 0 到 1 |
| 贴图 | 1 张 1024 × 1024，已内嵌 |
| 原点 | 两脚之间的地面 |
| 单位和朝向 | 米，Y 轴朝上，面朝 +Z |
| 已测试的引擎 | 无；VRM 用 three-vrm 3 加载过 |

## 导入

- `model/` 里有 GLB、FBX 和 VRM 1.0。文件里只有人，没有动作。
- **卡通效果**：VRM 自带 MToon 着色。GLB 和 FBX 要自己换成卡通着色器，否则会偏写实。
- **头发**是单独的网格 `*_Hair`，只是示范，不需要就删掉或隐藏。描边是 `*_Outline`，要保持背面剔除。
- 身上的灰色背心短裤画在贴图上。身体没有隐私部位细节，请保持这样。

## 自己调身高和胖瘦

```sh
cd tools/human
pip install numpy scipy pillow
python make.py adult-male --style {st} --height 182 --weight 0.3 --vrm --name Dad -o out
```

`--height` 单位厘米，只拉长骨骼，不会等比变胖。`--weight` 从 -1（瘦）到 1（胖）。

## 局限

脚趾没有分开；没有牙齿和舌头；长发没有飘动用的骨骼。

## 来源

原创，由 [`tools/human/`](../../../tools/human) 里的脚本从零生成，没有使用第三方模型。

## 许可

[MIT](../../../LICENSE)。
''','utf8')
d=ROOT/'game/animations/human-motion'; put(d,['HumanMotion','HumanMotion_Chibi'],('glb','fbx'))
meta(d,name='人体动作库 Human Motion',summary='待机、走、跑、坐、挥手，所有人体白模通用',styles=['卡通渲染'],themes=['人物'],cover='preview/preview.jpg',specs={'动作':'5 个，全部循环','适用':'动漫和 Q 版人体白模','骨骼':'54 根，VRM 人形命名'},
 models=[dict(id='human-motion',name='人体动作库',file='model/HumanMotion.glb',note='动漫比例',animation='Walk',orbit='-50deg 80deg auto'),dict(id='human-motion-chibi',name='人体动作库 Q版',file='model/HumanMotion_Chibi.glb',note='Q 版比例',animation='Walk',orbit='-50deg 80deg auto')])
(d/'README.md').write_text('''# 人体动作库 Human Motion

[动漫](../../characters/human-base-anime)和 [Q 版](../../characters/human-base-chibi)人体白模共用的动作。新动作加在这里，角色文件不用改。

更多动作（带道具）：[生活](../human-daily)、[战斗](../human-combat)、[劳动和道具](../human-work)。

![预览](preview/preview.jpg)

## 动作

| 名称 | 内容 | 时长 | 成年男的移动速度 |
|---|---|--:|---|
| `Idle` | 待机，呼吸 | 4.0 秒 | |
| `Walk` | 走 | 约 1.1 秒 | 动漫 1.07 m/s，Q 版 0.99 m/s |
| `Run` | 跑 | 约 0.7 秒 | 动漫 2.76 m/s，Q 版 2.54 m/s |
| `Sit` | 坐在椅子上，手放腿上 | 4.0 秒 | |
| `Wave` | 站着挥右手 | 2.0 秒 | |

都是原地动作，首尾相接。每个动作都写了除眼睛外的全部骨骼，切换时不会残留上一个姿势。

## 怎么用到别的体型

所有角色的骨骼名称、层级和静止旋转相同，旋转可以直接套用，只有胯部位移要按胯高缩放：

`新胯位置 = 角色胯位置 + (动作胯位置 − 动作库胯位置) × 角色胯高 ÷ 动作库胯高`

- 动作库的胯高：`HumanMotion` 0.976 m，`HumanMotion_Chibi` 0.852 m。各体型的胯高见白模说明。
- 移动速度也乘以同一个比例。
- Unity 把角色和动作都设成 Humanoid，会自动处理。
- Q 版用 `HumanMotion_Chibi`，它按 Q 版的大脚校准过；用错也能动，只是脚底会陷进地面两厘米多。

实测把 `HumanMotion` 套到 16 个体型上，踩地的脚最多滑 5 毫米。

## 规格

| 项目 | 数值 |
|---|---|
| 骨骼 | 54 根，按 VRM 人形骨骼命名 |
| 帧率 | 走和跑 60，其余 30 |
| 附带模型 | 成年男白模，只用来预览 |
| 单位和朝向 | 米，Y 轴朝上，面朝 +Z |
| 已测试的引擎 | 无 |

## 局限

手碰到身体或道具的动作，胖瘦差别大时手的位置要微调。落脚和蹬地时脚底会陷进地面几毫米。

## 来源

原创，由 [`tools/human/anims.py`](../../../tools/human/anims.py) 生成。

## 许可

[MIT](../../../LICENSE)。
''','utf8')
