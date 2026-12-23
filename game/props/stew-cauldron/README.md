# 大铁锅 Cauldron

架在火上的巫师大锅，冒着绿泡。

![预览](preview/thumbs/stew-cauldron.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 77.0 × 高 86.2 × 深 64.0 cm，按常见大小估计 |
| 三角面 | 1,568，另有描边 1,568 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 1 个凸包，86 面，在 `StewCauldron_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `StewCauldron_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `StewCauldron_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
