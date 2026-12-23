# 茄子 Eggplant

紫色长茄，横放。

![预览](preview/thumbs/eggplant.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 沿弧线长 26 cm，直径 5 cm |
| 整体尺寸 | 宽 29.1 × 高 5.6 × 深 5.0 cm |
| 参考范围 | 长茄类长 25–30 cm，直径 4–5 cm，见 [Specialty Produce：长茄](https://specialtyproduce.com/produce/Thai_Long_Green_Eggplant_22940.php)。来源是泰国长茄，作为长茄类参考 |
| 三角面 | 4,736（模型和描边各 2,368） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 2 个凸包，176 面，在 `Eggplant_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Eggplant_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Eggplant_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
