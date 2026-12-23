# 音符石阶 Musical Stones

踩上去会响的五块彩石。

![预览](preview/thumbs/puzzle-music-stones.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 241.8 × 高 14.0 × 深 64.0 cm，按常见大小估计 |
| 三角面 | 1,140，另有描边 1,140 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 5 个凸包，330 面，在 `PuzzleMusicStones_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`PuzzleMusicStones_Stone1`、`PuzzleMusicStones_Stone2`、`PuzzleMusicStones_Stone3`、`PuzzleMusicStones_Stone4`、`PuzzleMusicStones_Stone5`，原点在转轴上，直接旋转即可 |
| 原点 | 模块中心的底部，按 2 m 网格摆放即可对齐 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `PuzzleMusicStones_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `PuzzleMusicStones_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
