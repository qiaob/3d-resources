# 小火车 Kiddie Train

小火车头带一节车厢，轮子可转。

![预览](preview/thumbs/fair-kiddie-train.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 0.85 × 高 1.43 × 深 3.00 m，按常见大小估计 |
| 三角面 | 3,362，另有描边 3,362 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 13 个凸包，870 面，在 `FairKiddieTrain_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`FairKiddieTrain_Wheel0L`、`FairKiddieTrain_Wheel0R`、`FairKiddieTrain_Wheel1L`、`FairKiddieTrain_Wheel1R`、`FairKiddieTrain_Wheel2L`、`FairKiddieTrain_Wheel2R`、`FairKiddieTrain_Wheel3L`、`FairKiddieTrain_Wheel3R`，原点在转轴上，直接旋转即可 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `FairKiddieTrain_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `FairKiddieTrain_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
