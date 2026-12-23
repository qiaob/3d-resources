"""把动物写进 game/creatures/：GLB、碰撞体、meta.json、README、封面和动作图（FBX 用 ../human/tofbx.py 转）"""
import json,sys
from pathlib import Path
from rig import *
import build
sys.path.append(str(Path(__file__).resolve().parents[1]/'produce'))
from collision import hull,glb
ZH=dict(toss_ball='顶球',clap='拍手',display='开屏',fan_open='打开尾屏',puff='鼓气',hide='缩壳',idle='待机',walk='走',run='跑',eat='吃',attack='攻击',jump='跳',sleep='睡觉',death='倒地',fly='飞',glide='滑翔',fly_forward='向前飞',move='移动',hit='受击',roar='吼叫',hop='蹦跳前进',swim='游',swim_fast='快速游',crawl='爬行',slither='蛇行',walk_side='横走',rest='停歇',disguise='伪装',wake='现形')
def pack(i):
    r=CR[i]; c,b=build.make(i); n=build.camel(i); d=build.ROOT/'game/creatures'/i; (d/'model').mkdir(parents=True,exist_ok=True); (d/'preview/thumbs').mkdir(parents=True,exist_ok=True); (d/'model'/f'{n}.glb').write_bytes(b); H=[hull(p) for p in c.hulls]; (d/'model'/f'{n}_Collision.glb').write_bytes(glb(n+'_Collision',H)); w,h,z=c.dims*100; big=max(w,h,z)>=300; f=lambda x:f'{x/100:.2f}' if big else f'{x:.1f}'; u='m' if big else 'cm'; size=f'宽 {f(w)} × 高 {f(h)} × 长 {f(z)} {u}'; dflt=next(k for k in('idle','fly') if k in c.clips); kinds=sorted({x[0] for x in c.pal if x[0] in'eg'})
    (d/'meta.json').write_text(json.dumps(dict(name=f"{r['zh']} {r['en']}",summary=f"{r['desc']}，{len(c.clips)} 个动作",platforms=['手机','电脑','网页','桌面宠物'],styles=['卡通渲染','Q 版'],themes=r['themes'],status='可用，未在引擎实测',license='MIT',cover='preview/actions.jpg',backdrop='#e9e4dc',specs={'尺寸':size,'骨骼':f'{len(c.bones)} 根','动作':'、'.join(ZH[k] for k in c.clips),'碰撞体':f'{len(H)} 个凸包'},models=[dict(id=i,name=r['zh'],file=f'model/{n}.glb',note='',animation=dflt,orbit='-40deg 80deg auto')]),ensure_ascii=False,indent=2)+'\n','utf8')
    rows='\n'.join(f"| `{k}` | {ZH[k]} | {du:g} 秒 | {'是' if lp else '否，停在最后一帧' if k in('death','wake') else '否，回到开头姿势'} | {nt} |" for k,(du,_,lp,nt) in c.clips.items())
    (d/'README.md').write_text(f'''# {r['zh']} {r['en']}

{r['desc']}，带骨骼和 {len(c.clips)} 个动作。

![动作](preview/actions.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | {size}，卡通比例，不等于真实体型 |
| 三角面 | {c.tris:,}，另有描边 {c.outl:,} |
| 骨骼 | {len(c.bones)} 根，每个顶点最多受 4 根影响 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | {len(H)} 个凸包，静止姿势，在 `{n}_Collision` 里 |
| 原点 | {'脚底中心的地面' if min(x[0] for x in c.lift.values())>-.05*max(c.dims) else '身体中心'} |
| 单位和朝向 | 米，Y 轴朝上，脸朝 +Z |
| 已测试的引擎 | 无 |

## 动作

| 名称 | 含义 | 时长 | 循环 | 说明 |
|---|---|--:|---|---|
{rows}

动作都在原地播放，前进由引擎控制。每个动作都给全部骨骼写了关键帧，切换时用 0.15 秒左右的过渡即可。
{'带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。' if kinds else ''}

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。描边是单独的网格 `{n}_Outline`，和身体共用骨骼，需要保持背面剔除；不想要描边，隐藏它就行。

`{n}_Collision` 是静止姿势的凸包。角色移动通常用引擎自带的胶囊体，按上面的尺寸设置即可。

## 来源

原创，由 [`tools/creatures/`](../../../tools/creatures) 里的脚本生成，没有使用第三方模型或动作。

## 许可

[MIT](../../../LICENSE)。
'''.replace('\n\n\n','\n\n'),'utf8'); return f"{i:18s} {size} 面 {c.tris} 骨 {len(c.bones)} 动作 {len(c.clips)} {len(b)//1024}KB"
def pictures(ids):
    from look import Stage,Image
    with Stage() as S:
        for i in ids:
            n=build.camel(i); d=build.ROOT/'game/creatures'/i; cl=[k for k,_ in S.load(d/'model'/f'{n}.glb')]; base=next(k for k in('idle','fly') if k in cl); S.shot(base,0,480,360,yaw=-.7,pit=.16,k=.98,grid=False).save(d/'preview/thumbs'/f'{i}.jpg',quality=88)
            pick=[k for k in('walk','run','fly','swim','attack','jump','slither','hop','walk_side','move','swim_fast','fly_forward','roar','eat','rest','crawl','sleep','idle') if k in cl and k!=base][:5]; T=dict(walk=.2,run=.55,fly=.25,swim=.3,attack=.42,jump=.5,slither=.4,hop=.45,walk_side=.3,move=.3,swim_fast=.3,fly_forward=.25,roar=.5,eat=.5,rest=.3,crawl=.3,sleep=.3,idle=.3); F=[(base,0)]+[(k,T[k]) for k in pick]; cols=2 if len(F) in(2,4) else 3; im=Image.new('RGB',(cols*400,-(-len(F)//cols)*300),'#e9e4dc'); [im.paste(S.shot(k,t,400,300,yaw=-.9,pit=.16,k=.98,grid=False),(j%cols*400,j//cols*300)) for j,(k,t) in enumerate(F)]; im.save(d/'preview/actions.jpg',quality=86)
if __name__=='__main__':
    if sys.argv[1]=='pics': pictures(sys.argv[2:])
