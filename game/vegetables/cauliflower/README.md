# 花菜 Cauliflower

外叶半包的白花菜。

![预览](preview/thumbs/cauliflower.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 花球直径约 15.8 cm，含外叶 18.9 cm |
| 整体尺寸 | 宽 18.9 × 高 14.3 × 深 18.6 cm |
| 参考范围 | 花球直径 15–30 cm，见 [Specialty Produce：白花菜](https://www.specialtyproduce.com/produce/cauliflower/large/white_cauliflower_112.php) |
| 三角面 | 20,984（模型和描边各 10,492） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，82 面，在 `Cauliflower_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Cauliflower_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Cauliflower_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
