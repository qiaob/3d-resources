# 基地滑门 Base Sliding Door

双扇自动门，左右滑开。

![预览](preview/thumbs/base-door-sliding.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 200.0 × 高 282.0 × 深 39.0 cm，按常见大小估计 |
| 三角面 | 468，另有描边 380 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 5 个凸包，156 面，在 `BaseDoorSliding_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`BaseDoorSliding_DoorL`、`BaseDoorSliding_DoorR`，原点在转轴上，直接旋转即可 |
| 原点 | 模块中心的底部，按 2 m 网格摆放即可对齐 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `BaseDoorSliding_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `BaseDoorSliding_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
