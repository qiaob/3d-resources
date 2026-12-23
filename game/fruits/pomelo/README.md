# 柚子 Pomelo

梨形柚子，带两片叶子。

![预览](preview/thumbs/pomelo.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 直径 16.2 cm，高 16.5 cm |
| 整体尺寸 | 宽 16.2 × 高 18.5 × 深 16.2 cm |
| 参考范围 | 直径 12.7–25.4 cm（5–10 英寸），见 [The Packer：柚子](https://www.thepacker.com/node/27126) |
| 三角面 | 5,184（模型和描边各 2,592） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，92 面，在 `Pomelo_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Pomelo_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Pomelo_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
