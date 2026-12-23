# 礼物图标 Gift Icon

礼物盒图标，盖可开。

![预览](preview/thumbs/icon-gift.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 32.4 × 高 38.4 × 深 32.4 cm，按常见大小估计 |
| 三角面 | 760，另有描边 760 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 2 个凸包，94 面，在 `IconGift_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`IconGift_Lid`，原点在转轴上，直接旋转即可 |
| 原点 | 物体中心 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `IconGift_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `IconGift_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
