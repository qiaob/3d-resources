# 香菇 Shiitake

单朵香菇，菌盖底面有菌褶。

![预览](preview/thumbs/shiitake.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 菌盖直径 5.5 cm，总高 4.5 cm |
| 整体尺寸 | 宽 5.5 × 高 4.5 × 深 5.5 cm |
| 参考范围 | 大号菌盖直径 4.4–6.4 cm（1¾–2½ 英寸），见 [Markon 香菇规格](https://resources.markon.com/product-catalog/21090) |
| 三角面 | 5,504（模型和描边各 2,752） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 2 个凸包，134 面，在 `Shiitake_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Shiitake_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Shiitake_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
