# 麦穗 MaiSui

农妇，草帽、黄衬衫配绿色背带裙。原创角色。

![预览](preview/preview.jpg)

左边四张是动漫比例，右边四张是 Q 版。[在线换动作、换表情](https://qiaob.github.io/3d-resources/characters.html#maisui)

## 规格

| 比例 | 文件 | 身高（含鞋底） | 胯高 | 三角面 | 含描边 |
|---|---|--:|--:|--:|--:|
| 动漫 | `AnimeMaiSui` | 165 cm | 0.932 m | 27,406 | 53,120 |
| Q 版 | `ChibiMaiSui` | 165 cm | 0.815 m | 27,518 | 53,348 |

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

头发和裙子没有飘动用的骨骼；坐下时裙摆保持筒形，不会垂下来。帽子、背包和腰包属于衣服网格，不能单独摘下。没有牙齿和舌头。

## 来源

原创，由 [`tools/human/`](../../../tools/human) 里的脚本从零生成，没有使用第三方模型。

## 许可

[MIT](../../../LICENSE)。
