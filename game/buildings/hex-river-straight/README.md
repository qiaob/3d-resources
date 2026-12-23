# 六角直河 Hex River Straight

直河道地块。

![预览](preview/thumbs/hex-river-straight.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 170.6 × 高 38.1 × 深 197.0 cm，按常见大小估计 |
| 三角面 | 258，另有描边 258 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 1 个凸包，20 面，在 `HexRiverStraight_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 模块中心，可走的表面在 y=0，按 2 m 网格摆放 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

六角地块：平边朝左右，外接圆半径 1 m，相邻中心距 1.732 m；地表在 y=0

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `HexRiverStraight_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `HexRiverStraight_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
