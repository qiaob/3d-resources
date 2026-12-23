# 苦瓜 Bitter Melon

浅绿长形苦瓜，横放。

![预览](preview/thumbs/bitter-melon.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 本体尺寸 | 沿弧线长 30 cm，直径约 6 cm |
| 整体尺寸 | 宽 32.7 × 高 6.3 × 深 6.2 cm |
| 参考范围 | 长果型长 30–60 cm，见 [普渡大学亚洲蔬菜综述](https://webarchive.library.unt.edu/eot2008/20090115165455/http://www.hort.purdue.edu/newcrop/proceedings1996/V3-488.html)。取长果型的下限 |
| 三角面 | 21,872（模型和描边各 10,936） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 1024，已内嵌 |
| 碰撞体 | 1 个凸包，90 面，在 `BitterMelon_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 原点 | 底面中心，放在地面或桌面上即可 |
| 单位和朝向 | 米，Y 轴朝上，长轴沿 X |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB 和 FBX，内容相同，选一个用即可。

碰撞体是单独的文件 `BitterMelon_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `BitterMelon_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由 [`tools/produce/`](../../../tools/produce) 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
