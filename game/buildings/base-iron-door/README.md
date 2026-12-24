# 铁皮门 Iron Door

铁皮门扇，原点在合页侧底部，可直接旋转开关。

![预览](preview/thumbs/base-iron-door.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 98.0 × 高 208.0 × 深 14.0 cm，按常见大小估计 |
| 三角面 | 720，另有描边 708 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 1 个凸包，22 面，在 `BaseIronDoor_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 建造网格的对齐点：地基、地板和屋顶在 2 m 格子的中心，墙在底边中点，门在合页底部 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `BaseIronDoor_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `BaseIronDoor_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
