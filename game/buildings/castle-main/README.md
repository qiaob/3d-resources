# 城堡主楼 Castle Keep

四角塔楼的童话城堡。

![预览](preview/thumbs/castle-main.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 13.94 × 高 25.90 × 深 12.60 m，按常见大小估计 |
| 三角面 | 3,888，另有描边 3,888 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 10 个凸包，524 面，在 `CastleMain_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `CastleMain_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `CastleMain_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
