# 播了种的地（1 米） Seeded Soil 1m

四个播种坑，一格能种四株。

![预览](preview/thumbs/soil-planted-1m.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 100.0 × 高 20.6 × 深 100.0 cm，按常见大小估计 |
| 三角面 | 1,708，另有描边 1,708 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 1 个凸包，28 面，在 `SoilPlanted1m_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 格子中心，地表在 y=0 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `SoilPlanted1m_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `SoilPlanted1m_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
