# 城墙台阶 Castle Stairs

上城墙的石阶。

![预览](preview/thumbs/castle-stairs.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 1.00 × 高 3.00 × 深 3.00 m，按常见大小估计 |
| 三角面 | 528，另有描边 528 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 12 个凸包，386 面，在 `CastleStairs_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 模块中心的底部，按 2 m 网格摆放即可对齐 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `CastleStairs_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `CastleStairs_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
