# 樱桃 Cherry

一对樱桃，带长梗和叶子。

![预览](preview/thumbs/cherry.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 单颗直径 2.3 cm |
| 整体尺寸 | 宽 5.9 × 高 6.7 × 深 2.8 cm |
| 参考范围 | 中等大小横径 2.0–2.3 cm，见 [MDPI Horticulturae 樱桃样本](https://www.mdpi.com/2311-7524/11/11/1341/xml) |
| 三角面 | 4,992（模型和描边各 2,496） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 2 个凸包，184 面，在 `Cherry_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Cherry_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Cherry_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
