# 贝贝南瓜 Kabocha

深绿带浅条纹的栗南瓜。

![预览](preview/thumbs/kabocha.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 直径 16.9 cm，不含瓜蒂高 11.5 cm |
| 整体尺寸 | 宽 16.9 × 高 14.2 × 深 16.9 cm |
| 参考范围 | 宽约 18 cm，高约 13 cm，见 [Specialty Produce：栗南瓜](https://www.specialtyproduce.com/produce/Sunshine_Kabocha_Squash_9638.php)。来源是同类的栗南瓜，市售贝贝南瓜通常更小 |
| 三角面 | 6,976（模型和描边各 3,488） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，88 面，在 `Kabocha_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `Kabocha_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `Kabocha_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
