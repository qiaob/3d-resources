# 山楂 Hawthorn

三颗一串的山楂，表面有浅色斑点。

![预览](preview/thumbs/hawthorn.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 单颗直径 2.5 cm，高 2.1 cm |
| 整体尺寸 | 宽 5.4 × 高 5.1 × 深 4.8 cm |
| 参考范围 | 大果品种直径约 3.8 cm，见 [Wikipedia：山里红](https://en.wikipedia.org/wiki/Crataegus_pinnatifida)。做的是中等个头 |
| 三角面 | 7,248（模型和描边各 3,624） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 3 个凸包，276 面，在 `Hawthorn_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Hawthorn_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Hawthorn_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
