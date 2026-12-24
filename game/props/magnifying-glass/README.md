# 放大镜 Magnifying Glass

木柄铜圈放大镜，原点在握点，镜片朝上。

![预览](preview/thumbs/magnifying-glass.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 11.1 × 高 25.0 × 深 2.6 cm，按常见大小估计 |
| 三角面 | 888，另有描边 764 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 3 个凸包，216 面，在 `MagnifyingGlass_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 握把中心，方便直接挂到手上；刃尖朝 +Y |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `MagnifyingGlass_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `MagnifyingGlass_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
