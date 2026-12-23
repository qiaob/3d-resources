# 口蘑 Button Mushroom

单朵白口蘑。

![预览](preview/thumbs/button-mushroom.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 菌盖直径 4.0 cm，总高 3.8 cm |
| 整体尺寸 | 宽 4.0 × 高 3.8 × 深 4.0 cm |
| 参考范围 | 没有找到权威来源，按常见大小制作 |
| 三角面 | 3,408（模型和描边各 1,704） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 2 个凸包，136 面，在 `ButtonMushroom_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `ButtonMushroom_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `ButtonMushroom_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
