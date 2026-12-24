# 西瓜种子袋 Watermelon Seed Bag

印着西瓜图案的种子袋。

![预览](preview/thumbs/seed-bag-watermelon.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 12.9 × 高 18.0 × 深 6.3 cm，按常见大小估计 |
| 三角面 | 2,544，另有描边 2,544 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 1 个凸包，32 面，在 `SeedBagWatermelon_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `SeedBagWatermelon_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `SeedBagWatermelon_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
