"""把三组动作整理进 game/animations/。用法：python pack_actions.py <actions.py 的输出目录>（先用 tofbx.py 转好 FBX）"""
import sys,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import actshot
from actions import PACKS
ROOT=Path(__file__).resolve().parents[2]; SRC=Path(sys.argv[1]).resolve(); CAT={m['id']:m for m in json.loads((ROOT/'catalog.json').read_text('utf8'))}
FT=next(p for p in('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if Path(p).exists())
INFO=dict(daily=('生活动作','Human Daily Actions','开关门、钥匙、吃喝、端盘子、拿放东西和社交动作','human-daily',('OpenDoorPush','CarryTrayWalk','EatChopsticks'),'CarryTrayWalk'),
 combat=('战斗动作','Human Combat Actions','刀剑、盾、大剑、枪棍、弓弩、枪械、法术、拳脚和受击倒地','human-combat',('SwordSlash2','BowAim','SpearThrust'),'SwordIdle'),
 work=('劳动和道具动作','Human Work Actions','劈柴、挖矿、种地、打扫、做饭、钓鱼、乐器、开车和球类','human-work',('PlayGuitar','ChopWood','DriveCar'),'PlayGuitar'))
def key(j):
    ev=sorted(j.get('events',{}).values()); return ev[len(ev)//2] if ev else j['duration']*.4
for pk,(zh,en,desc,slug,_,first) in INFO.items():
    n=PACKS[pk][0]; d=ROOT/'game/animations'/slug; (d/'model').mkdir(parents=True,exist_ok=True); (d/'preview/thumbs').mkdir(parents=True,exist_ok=True); J=json.loads((SRC/f'{n}.json').read_text('utf8'))
    for x in(n,n+'_Chibi'):
        for e in('glb','fbx'): shutil.copy(SRC/f'{x}.{e}',d/'model')
        shutil.copy(SRC/f'{x}.json',d/f'model/{x}.props.json')
    w,h,C=150,190,10; im=Image.new('RGB',(C*w,-(-len(J)//C)*(h+22)),'#e9e4dc'); D=ImageDraw.Draw(im); f=ImageFont.truetype(FT,13); ch=ROOT/'game/characters'
    with actshot.Stage() as S:
        S.init(SRC/f'{n}.glb',ch/'chenyu/model/AnimeChenYu.glb')
        for i,j in enumerate(J): S.clip(j); im.paste(S.shot(key(j),w,h,j['cam'][0],*j['cam'][1:]),(i%C*w,i//C*(h+22))); t=j['zh']; D.text((i%C*w+w/2,i//C*(h+22)+h+9),t,fill='#4a3a2c',font=f,anchor='mm')
        im.save(d/'preview/preview.jpg',quality=88); q=next(j for j in J if j['name']==first)
        for x,c,i in((n,'chenyu/model/AnimeChenYu.glb',slug),(n+'_Chibi','chenyu/model/ChibiChenYu.glb',slug+'-chibi')):
            Jc=json.loads((SRC/f'{x}.json').read_text('utf8')); S.init(SRC/f'{x}.glb',ch/c); q=next(j for j in Jc if j['name']==first); S.clip(q); S.shot(key(q),480,360,q['cam'][0],1.02).save(d/f'preview/thumbs/{i}.jpg',quality=88)
    lp=sum(j['loop'] for j in J)
    (d/'meta.json').write_text(json.dumps(dict(name=f'{zh} {en}',summary=f'{len(J)} 个动作：{desc}，附道具握点',platforms=['手机','电脑','网页','桌面宠物'],styles=['卡通渲染'],themes=['人物'],status='可用，未在引擎实测',license='MIT',cover='preview/preview.jpg',backdrop='#e9e4dc',specs={'动作':f'{len(J)} 个，{lp} 个循环','适用':'动漫和 Q 版人体白模、全部完整角色','骨骼':'54 根，VRM 人形命名','道具':'握点和出手时刻见 .props.json'},
        models=[dict(id=slug,name=zh,file=f'model/{n}.glb',note='动漫比例，道具请在角色页看',animation=first,orbit='30deg 80deg auto'),dict(id=slug+'-chibi',name=zh+' Q版',file=f'model/{n}_Chibi.glb',note='Q 版比例，道具请在角色页看',animation=first,orbit='30deg 80deg auto')]),ensure_ascii=False,indent=2)+'\n','utf8')
    row=[]
    for j in J:
        P=[]; 
        for p in j['props']:
            m=CAT[p['id']]; a=f"[{m['name']}](../../../{m['dir']})"
            if a not in P: P.append(a)
        row.append(f"| `{j['name']}` | {j['zh']} | {'循环' if j['loop'] else '一次'} | {j['duration']:.1f} 秒 | {'，'.join(f'{k} {v:g} 秒' for k,v in j.get('events',{}).items())} | {'、'.join(P)} |")
    nt=[f"- `{j['name']}`：{j['note']}。" for j in J if j.get('note')]; mv=[j['name'] for j in J if j.get('move')]
    (d/'README.md').write_text(f'''# {zh} {en}

{desc}，共 {len(J)} 个。动漫和 Q 版的所有角色通用，和[人体动作库](../human-motion)是同一套骨骼。

![预览](preview/preview.jpg)

图中是陈屿拿着素材库里的道具。[在线播放，可换角色](https://qiaob.github.io/3d-resources/characters.html#chenyu/{pk}/{first})

## 动作

| 名称 | 内容 | 播放 | 时长 | 关键时刻 | 道具 |
|---|---|---|--:|---|---|
'''+'\n'.join(row)+'''

都是原地动作。'''+(f"带走跑的（{'、'.join(f'`{x}`' for x in mv)}）移动速度和人体动作库的 `Walk`、`Run` 相同。" if mv else '')+f'''
{chr(10)+chr(10).join(nt)+chr(10) if nt else ''}
## 道具怎么挂

动作文件里只有骨骼动画，没有道具。每个动作用哪件道具、挂在哪里，写在 `model/{n}.props.json`（Q 版是 `{n}_Chibi.props.json`）：

| 字段 | 含义 |
|---|---|
| `file` | 道具在仓库里的路径 |
| `bone`、`position`、`rotation` | 挂到哪根手骨、相对手骨的位置（米）和旋转（四元数 xyzw） |
| `position`、`yaw` | 没有 `bone` 时，道具摆在角色脚下坐标系里的位置和朝向（度） |
| `path` | 双手抱着的道具，按时间给出位置和旋转，每项是 x y z 加四元数 |
| `track`、`node` | 门、盖子、拉杆等会转的部分，按时间给出角度；`node` 是转动的子部件 |
| `show` | 只在这段时间里显示，用于拿起、放下、扔出 |
| `events` | 命中、出手、开火等时刻（秒），用来触发特效和判定 |

位置按胯高 0.976 米记录。换到别的体型时，位置和道具大小都乘以 `角色胯高 ÷ 0.976`。网页的实现在 [`gallery/props.js`](../../../gallery/props.js)，可以照着写。

## 规格

| 项目 | 数值 |
|---|---|
| 骨骼 | 54 根，按 VRM 人形骨骼命名 |
| 帧率 | 走和跑 60，其余 30 |
| 附带模型 | 成年男白模，只用来预览 |
| 单位和朝向 | 米，Y 轴朝上，面朝 +Z |
| 已测试的引擎 | 无 |

## 局限

- 手的位置按成年男校准。小孩、老人或很胖的角色，双手握的道具会偏一点，需要时在引擎里加手部 IK。
- 弓弦、鱼线、水流不会跟着动。

## 来源

原创，由 [`tools/human/actions.py`](../../../tools/human/actions.py) 生成。

## 许可

[MIT](../../../LICENSE)。
''','utf8'); print(slug,len(J))
