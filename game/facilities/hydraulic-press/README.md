# 液压机 Hydraulic Press

工业压力机，压头可上下移动。

![预览](preview/thumbs/hydraulic-press.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 163.0 × 高 260.0 × 深 100.8 cm，按常见大小估计 |
| 三角面 | 1,172，另有描边 1,172 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 7 个凸包，370 面，在 `HydraulicPress_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`HydraulicPress_Ram`，原点在转轴上，直接旋转即可 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `HydraulicPress_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `HydraulicPress_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
