# 冬瓜 Winter Melon

带白霜的小冬瓜，横放。

![预览](preview/thumbs/winter-melon.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 长 36 cm，直径 20.2 cm |
| 整体尺寸 | 宽 40.0 × 高 20.2 × 深 20.2 cm |
| 参考范围 | 没有找到权威来源，按常见大小制作 |
| 三角面 | 4,732（模型和描边各 2,366） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，92 面，在 `WinterMelon_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `WinterMelon_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `WinterMelon_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
