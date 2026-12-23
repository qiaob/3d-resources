# 老虎窗 Dormer Window

斜屋顶上的老虎窗。

![预览](preview/thumbs/roof-dormer.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 137.3 × 高 167.3 × 深 175.0 cm，按常见大小估计 |
| 三角面 | 840，另有描边 840 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 4 个凸包，56 面，在 `RoofDormer_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 模块中心的底部，按 2 m 网格摆放即可对齐 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `RoofDormer_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `RoofDormer_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
