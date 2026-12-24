# 松树（砍了一半） Pine Tree Notched

树干上有斧头砍口的松树。

![预览](preview/thumbs/tree-pine-2-notched.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 2.18 × 高 4.45 × 深 2.24 m，按常见大小估计 |
| 三角面 | 2,526，另有描边 2,526 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 6 个凸包，278 面，在 `TreePine2Notched_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `TreePine2Notched_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `TreePine2Notched_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
