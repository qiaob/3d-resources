# 菠萝蜜 Jackfruit

带短刺的菠萝蜜，横放。

![预览](preview/thumbs/jackfruit.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 含刺长约 62 cm，直径 32.7 cm |
| 整体尺寸 | 宽 68.6 × 高 32.7 × 深 32.6 cm |
| 参考范围 | 常见约长 91 cm、宽 46 cm，见 [Produce Market Guide：菠萝蜜](https://producemarketguide.com/produce/specialties/jackfruit)。为了方便摆放，做的是偏小的个头 |
| 三角面 | 14,360（模型和描边各 7,180） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，90 面，在 `Jackfruit_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Jackfruit_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Jackfruit_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
