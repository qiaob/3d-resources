# Q版人体白模 Human Base Chibi

Q 版比例的人体底子，做角色时在它上面加头发和衣服，不用重新做身体和骨骼。适合休闲、桌面宠物类游戏。

![预览](preview/preview.jpg)

另一种比例见[动漫人体白模](../human-base-anime)，动作见[人体动作库](../../animations/human-motion)。

## 体型

| 体型 | 文件 | 身高 | 头身比 | 胯高 | 走速 | 跑速 | 建议的胶囊碰撞体 |
|---|---|--:|--:|--:|--:|--:|---|
| 幼儿 | `ChibiToddler` | 95 cm | 2.9 | 0.372 m | 0.64 m/s | 1.67 m/s | 高 0.95、半径 0.11 m |
| 儿童 | `ChibiChild` | 122 cm | 3.4 | 0.527 m | 0.77 m/s | 1.94 m/s | 高 1.22、半径 0.11 m |
| 少年男 | `ChibiTeenMale` | 164 cm | 4.0 | 0.775 m | 0.93 m/s | 2.43 m/s | 高 1.64、半径 0.15 m |
| 少年女 | `ChibiTeenFemale` | 157 cm | 4.0 | 0.743 m | 0.93 m/s | 2.33 m/s | 高 1.57、半径 0.14 m |
| 成年男 | `ChibiAdultMale` | 176 cm | 4.3 | 0.852 m | 0.99 m/s | 2.54 m/s | 高 1.76、半径 0.15 m |
| 成年女 | `ChibiAdultFemale` | 164 cm | 4.3 | 0.799 m | 0.95 m/s | 2.46 m/s | 高 1.64、半径 0.15 m |
| 老年男 | `ChibiElderMale` | 169 cm | 4.2 | 0.804 m | 0.95 m/s | 2.45 m/s | 高 1.69、半径 0.15 m |
| 老年女 | `ChibiElderFemale` | 155 cm | 4.1 | 0.731 m | 0.91 m/s | 2.36 m/s | 高 1.55、半径 0.14 m |

走速、跑速是配套动作不打滑时的移动速度。

## 规格

| 项目 | 数值 |
|---|---|
| 三角面 | 身体 14,088；描边和头发另算 |
| 布线和贴图展开 | 16 个体型（两种比例）完全相同，衣服、贴图、变形可以互通 |
| 骨骼 | 54 根，按 VRM 人形骨骼命名，手指齐全；静止姿势为 T 字，所有骨骼的静止旋转为 0 |
| 表情 | happy、angry、sad、relaxed、surprised、blink、blinkLeft、blinkRight、aa、ih、ou、ee、oh |
| 体型调节 | `Fat`、`Thin` 两个变形，范围 0 到 1 |
| 贴图 | 1 张 1024 × 1024，已内嵌 |
| 原点 | 两脚之间的地面 |
| 单位和朝向 | 米，Y 轴朝上，面朝 +Z |
| 已测试的引擎 | 无；VRM 用 three-vrm 3 加载过 |

## 动作在哪

这个文件夹只有角色，单独打开会看到 T 字姿势。动作统一放在 [`game/animations/`](../../animations)，18 个角色和白模共用同一套骨骼，所以动作只存一份：

- [基础](../../animations/human-motion)（待机、走、跑、坐、挥手）、[生活](../../animations/human-daily)、[战斗](../../animations/human-combat)、[劳动和道具](../../animations/human-work)
- 动漫比例配 `*.glb`，Q 版配 `*_Chibi.glb`。Unity、Unreal、Blender 和 three.js 的用法见[动作目录说明](../../animations)。

## 导入

- `model/` 里有 GLB、FBX 和 VRM 1.0。文件里只有人，没有动作。
- **卡通效果**：VRM 自带 MToon 着色。GLB 和 FBX 要自己换成卡通着色器，否则会偏写实。
- **头发**是单独的网格 `*_Hair`，只是示范，不需要就删掉或隐藏。描边是 `*_Outline`，要保持背面剔除。
- 身上的灰色背心短裤画在贴图上。身体没有隐私部位细节，请保持这样。

## 自己调身高和胖瘦

```sh
cd tools/human
pip install numpy scipy pillow
python make.py adult-male --style chibi --height 182 --weight 0.3 --vrm --name Dad -o out
```

`--height` 单位厘米，只拉长骨骼，不会等比变胖。`--weight` 从 -1（瘦）到 1（胖）。

## 局限

脚趾没有分开；没有牙齿和舌头；长发没有飘动用的骨骼。

## 来源

原创，由 [`tools/human/`](../../../tools/human) 里的脚本从零生成，没有使用第三方模型。

## 许可

[MIT](../../../LICENSE)。
