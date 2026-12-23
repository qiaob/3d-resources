# 牛油果 Avocado

哈斯牛油果，横放。

![预览](preview/thumbs/avocado.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 长 9 cm，直径 6.2 cm |
| 整体尺寸 | 宽 9.4 × 高 6.2 × 深 6.2 cm |
| 参考范围 | 哈斯品种长 6.5–9 cm，见 [OCL 期刊：四种牛油果](https://www.ocl-journal.org/articles/ocl/full_html/2021/01/ocl200126/T1.html) |
| 三角面 | 3,456（模型和描边各 1,728） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，92 面，在 `Avocado_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Avocado_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Avocado_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
