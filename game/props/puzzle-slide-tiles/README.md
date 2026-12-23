# 滑块拼图 Sliding Tile Puzzle

九宫滑块，每块独立。

![预览](preview/thumbs/puzzle-slide-tiles.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 110.0 × 高 110.0 × 深 18.8 cm，按常见大小估计 |
| 三角面 | 508，另有描边 508 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 8 个凸包，276 面，在 `PuzzleSlideTiles_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`PuzzleSlideTiles_Tile1`、`PuzzleSlideTiles_Tile2`、`PuzzleSlideTiles_Tile3`、`PuzzleSlideTiles_Tile4`、`PuzzleSlideTiles_Tile5`、`PuzzleSlideTiles_Tile6`、`PuzzleSlideTiles_Tile7`、`PuzzleSlideTiles_Tile8`，原点在转轴上，直接旋转即可 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `PuzzleSlideTiles_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `PuzzleSlideTiles_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
