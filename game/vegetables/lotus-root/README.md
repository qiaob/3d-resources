# 莲藕 Lotus Root

两节莲藕，两端切面能看到藕孔，横放。

![预览](preview/thumbs/lotus-root.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 每节长约 14 cm，直径 6.5 cm |
| 整体尺寸 | 宽 27.4 × 高 6.5 × 深 6.5 cm |
| 参考范围 | 每节长 10–20 cm，直径 5–10 cm，见 [Specialty Produce：莲藕](https://specialtyproduce.com/produce/Lotus_Root_910.php) |
| 三角面 | 6,608（模型和描边各 3,304） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，92 面，在 `LotusRoot_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `LotusRoot_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `LotusRoot_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
