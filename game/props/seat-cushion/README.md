# 坐垫 Seat Cushion

方形坐垫，四角带金色小扣。

![预览](preview/thumbs/seat-cushion.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 三角面 | 2,688（模型 1,344，描边 1,344） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 512，已内嵌 |
| 碰撞体 | 1 个凸包，92 面，在 `SeatCushion_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 尺寸 | 宽 31.6 × 高 4.0 × 深 31.6 cm |
| 原点 | 底面中心 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB、FBX 和 Blend，内容相同，选一个用即可。

碰撞体是单独的文件 `SeatCushion_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `SeatCushion_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由[栗栗](../../characters/lili)的 `source/` 脚本生成。栗栗模型里已自带一份绑好动作的，这里是可以单独使用的版本。

## 许可

[MIT](../../../LICENSE)。
