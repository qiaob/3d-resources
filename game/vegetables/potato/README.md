# 土豆 Potato

黄皮土豆，横放。

![预览](preview/thumbs/potato.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 长 12.1 cm，粗 5.8 cm |
| 整体尺寸 | 宽 12.1 × 高 5.8 × 深 5.3 cm |
| 参考范围 | 长 12.1 cm、粗 5.9 cm（4¾ × 2⅓ 英寸），见 [USDA《Nutritive Value of Foods》](https://www.canr.msu.edu/uploads/236/66640/hg72_2002.pdf)。来源是带皮烤土豆的规格 |
| 三角面 | 3,328（模型和描边各 1,664） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，92 面，在 `Potato_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Potato_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Potato_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
