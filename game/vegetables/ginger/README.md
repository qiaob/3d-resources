# 生姜 Ginger

多分枝的姜块。

![预览](preview/thumbs/ginger.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 长 10 cm，宽 8.2 cm |
| 整体尺寸 | 宽 10.0 × 高 8.2 × 深 2.9 cm |
| 参考范围 | 姜块长度可达 10 cm，见 [Specialty Produce：嫩姜](https://specialtyproduce.com/produce/asian/root/ginger_young_3426.php)。来源是嫩姜 |
| 三角面 | 7,520（模型和描边各 3,760） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 6 个凸包，498 面，在 `Ginger_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Ginger_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Ginger_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
