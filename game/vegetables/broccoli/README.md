# 西兰花 Broccoli

一整棵西兰花。

![预览](preview/thumbs/broccoli.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 花球直径 14 cm，高 16.4 cm |
| 整体尺寸 | 宽 14.1 × 高 16.4 × 深 13.7 cm |
| 参考范围 | 常见品种花球直径 10–20 cm，见 [Dimensions Guide：西兰花](https://www.dimensionsguide.com/?p=3698)。来源不是权威机构，仅供参考 |
| 三角面 | 16,520（模型和描边各 8,260） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 2 个凸包，132 面，在 `Broccoli_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Broccoli_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Broccoli_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
