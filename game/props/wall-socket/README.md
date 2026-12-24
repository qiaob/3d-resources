# 五孔插座 Wall Socket

白色墙面五孔插座，带开关。

![预览](preview/thumbs/wall-socket.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 8.6 × 高 8.6 × 深 1.8 cm，按常见大小估计 |
| 三角面 | 240，另有描边 240 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 2 个凸包，54 面，在 `WallSocket_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 背面中心，贴墙放；正面朝 +Z |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `WallSocket_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `WallSocket_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
