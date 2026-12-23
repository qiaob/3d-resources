# 恶魔翅膀 Bat Wings

蝙蝠翼，左右可扇动。

![预览](preview/thumbs/demon-wings.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 124.2 × 高 58.8 × 深 3.0 cm，按常见大小估计 |
| 三角面 | 484，另有描边 484 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 2 个凸包，74 面，在 `DemonWings_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`DemonWings_Wing_L`、`DemonWings_Wing_R`，原点在转轴上，直接旋转即可 |
| 原点 | 背面中心，贴墙放；正面朝 +Z |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `DemonWings_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `DemonWings_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
