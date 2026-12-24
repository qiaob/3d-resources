# 向日葵（生长期） Sunflower Young

还没结果的向日葵植株。

![预览](preview/thumbs/grow-sunflower-2-young.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 25.7 × 高 76.1 × 深 28.8 cm，按常见大小估计 |
| 三角面 | 832，另有描边 832 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 2 个凸包，138 面，在 `GrowSunflower2Young_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 格子中心，地表在 y=0 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `GrowSunflower2Young_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `GrowSunflower2Young_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
