# 木剑 Training Sword

练习用木剑。

![预览](preview/thumbs/sword-wood-training.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 15.0 × 高 77.0 × 深 3.4 cm，按常见大小估计 |
| 三角面 | 508，另有描边 508 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 3 个凸包，98 面，在 `SwordWoodTraining_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 握把中心，方便直接挂到手上；刃尖朝 +Y |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `SwordWoodTraining_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `SwordWoodTraining_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
