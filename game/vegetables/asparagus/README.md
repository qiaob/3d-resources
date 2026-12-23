# 芦笋 Asparagus

三根一把的绿芦笋，横放。

![预览](preview/thumbs/asparagus.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 单根长 20 cm，直径 1.3 cm |
| 整体尺寸 | 宽 20.9 × 高 2.7 × 深 2.9 cm |
| 参考范围 | 大号长 18.4–21.6 cm（7¼–8½ 英寸），见 [USDA 分量数据（UH 转载）](https://www.uhhospitals.org/health-information/health-and-wellness-library/topic/vegetables-and-vegetable-products) |
| 三角面 | 10,968（模型和描边各 5,484） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，72 面，在 `Asparagus_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Asparagus_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Asparagus_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
