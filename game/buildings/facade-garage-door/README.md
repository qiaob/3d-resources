# 车库门外墙 Garage Door Facade

卷帘车库门，门片可上移。

![预览](preview/thumbs/facade-garage-door.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 199.2 × 高 279.6 × 深 25.0 cm，按常见大小估计 |
| 三角面 | 516，另有描边 516 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 4 个凸包，64 面，在 `FacadeGarageDoor_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`FacadeGarageDoor_Shutter`，原点在转轴上，直接旋转即可 |
| 原点 | 模块中心的底部，按 2 m 网格摆放即可对齐 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `FacadeGarageDoor_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `FacadeGarageDoor_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
