# 摩天轮 Ferris Wheel

十二舱摩天轮，转轮可转。

![预览](preview/thumbs/ferris-wheel.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 11.04 × 高 11.34 × 深 3.20 m，按常见大小估计 |
| 三角面 | 10,320，另有描边 9,792 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 6 个凸包，170 面，在 `FerrisWheel_Collision` 里 |
| 骨骼 / 动作 | 无骨骼。可动部件是单独的节点：`FerrisWheel_Wheel`、`FerrisWheel_Cabin_01`、`FerrisWheel_Cabin_02`、`FerrisWheel_Cabin_03`、`FerrisWheel_Cabin_04`、`FerrisWheel_Cabin_05`、`FerrisWheel_Cabin_06`、`FerrisWheel_Cabin_07`、`FerrisWheel_Cabin_08`、`FerrisWheel_Cabin_09`、`FerrisWheel_Cabin_10`、`FerrisWheel_Cabin_11`、`FerrisWheel_Cabin_12`，原点在转轴上，直接旋转即可 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `FerrisWheel_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `FerrisWheel_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
