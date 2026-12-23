# 芹菜 Celery

整棵西芹，带叶，竖放。

![预览](preview/thumbs/celery.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 高 48.5 cm，茎部直径约 9 cm |
| 整体尺寸 | 宽 25.6 × 高 48.5 × 深 24.7 cm |
| 参考范围 | 长 46–61 cm，见 [Specialty Produce：芹菜](https://www.specialtyproduce.com/produce/Celery_952.php) |
| 三角面 | 27,008（模型和描边各 13,504） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 3 个凸包，190 面，在 `Celery_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Celery_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Celery_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
