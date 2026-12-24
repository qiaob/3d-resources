# 枫树倒木 Maple Felled Log

砍倒的一段枫树树干，2.4 米长。

![预览](preview/thumbs/tree-maple-4-log.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 244.4 × 高 45.5 × 深 50.0 cm，按常见大小估计 |
| 三角面 | 1,684，另有描边 1,684 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 1 个凸包，62 面，在 `TreeMaple4Log_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `TreeMaple4Log_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `TreeMaple4Log_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
