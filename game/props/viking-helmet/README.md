# 维京头盔 Viking Helmet

带牛角的铁头盔。

![预览](preview/thumbs/viking-helmet.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 45.4 × 高 19.1 × 深 25.2 cm，按常见大小估计 |
| 三角面 | 3,276，另有描边 3,276 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 3 个凸包，196 面，在 `VikingHelmet_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

帽子按头围约 58 cm 制作，Q 版角色需要整体放大。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `VikingHelmet_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `VikingHelmet_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
