# 铁皮工坊 Iron Workshop

铁皮套件拼的工坊，边上是熔炼炉和切石台。

![预览](preview/thumbs/scene-base-iron-workshop.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 尺寸 | 宽 8.40 × 高 4.60 × 深 7.20 m，按常见大小估计 |
| 三角面 | 24,104，另有描边 24,056 |
| 贴图 | 1 张 256 × 256 色板，已内嵌 |
| 碰撞体 | 16 个凸包，318 面，在 `SceneBaseIronWorkshop_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 场景中心的地面 |
| 单位和朝向 | 米，Y 轴朝上，正面朝 +Z |
| 已测试的引擎 | 无 |

带发光或半透明部分，分别是材质 `_Glow`、`_Glass`。

布景用到的每件物品在库里都有单独的模型，可以自己重新摆

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `SceneBaseIronWorkshop_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `SceneBaseIronWorkshop_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/items/`](../../../tools/items) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
