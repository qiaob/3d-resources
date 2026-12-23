# 葡萄 Grapes

一串紫葡萄，带叶子。

![预览](preview/thumbs/grapes.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 果粒 1.8 × 1.8 cm，整串高 19.5 cm |
| 整体尺寸 | 宽 9.1 × 高 19.5 × 深 9.1 cm |
| 参考范围 | 4 克重的果粒约 1.8 × 1.8 cm，见 [加州大学鲜食葡萄果粒研究](https://ccfruitandnuts.ucanr.edu/sites/default/files/2011-03/82015.pdf)。整串长度没有找到来源，按常见大小 |
| 三角面 | 32,592（模型和描边各 16,296） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，90 面，在 `Grapes_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Grapes_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Grapes_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
