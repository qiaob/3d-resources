# 齿轮墙 Clockwork Wall

咬合齿轮墙，齿轮可转。

![预览](preview/thumbs/gear-wall-clockwork.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 180.0 × 高 180.0 × 深 17.4 cm，按常见大小估计 |
| 三角面 | 2,268，另有描边 2,268 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 6 个凸包，422 面，在 `GearWallClockwork_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`GearWallClockwork_Gear_1`、`GearWallClockwork_Gear_2`、`GearWallClockwork_Gear_3`、`GearWallClockwork_Gear_4`、`GearWallClockwork_Gear_5`，原点在转轴上，直接旋转即可 |
| 原点 | 背面中心，贴墙放；正面朝 +Z |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `GearWallClockwork_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `GearWallClockwork_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
