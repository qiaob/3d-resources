# 殖民地主基地 Colony Hub

六边形殖民主基地。

![预览](preview/thumbs/space-colony-hub.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 8.96 × 高 4.60 × 深 8.24 m，按常见大小估计 |
| 三角面 | 1,586，另有描边 1,298 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 11 个凸包，538 面，在 `SpaceColonyHub_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `SpaceColonyHub_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `SpaceColonyHub_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
