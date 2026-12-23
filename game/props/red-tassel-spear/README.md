# 红缨枪 Red Tassel Spear

红色枪杆、钢枪头、红缨，枪尖朝 +Y。

![预览](preview/thumbs/red-tassel-spear.jpg)

## 规格

| 项目 | 数值 |
|---|---|
| 三角面 | 5,944（模型 2,972，描边 2,972） |
| 材质数 / 贴图尺寸 | 2 个 / 1024 × 512，已内嵌 |
| 碰撞体 | 4 个凸包，266 面，在 `RedTasselSpear_Collision` 里 |
| 骨骼 / 动作 | 无，静态模型 |
| 尺寸 | 宽 9.1 × 高 101.6 × 深 9.1 cm |
| 原点 | 握把中心（不在枪尾），方便直接挂到手上 |
| 单位和朝向 | 米，Y 轴朝上 |
| 已测试的引擎 | 无 |

## 导入

`model/` 里有 GLB、FBX 和 Blend，内容相同，选一个用即可。

碰撞体是单独的文件 `RedTasselSpear_Collision`，坐标和模型对齐，放在同一位置、不要显示。Unity 里给每个 `COL_` 节点加 MeshCollider 并勾选 Convex。

描边是单独的网格 `RedTasselSpear_Outline`，需要保持背面剔除；不想要描边，隐藏它就行。

## 来源

原创，由[栗栗](../../characters/lili)的 `source/` 脚本生成。栗栗模型里已自带一份绑好动作的，这里是可以单独使用的版本。

## 许可

[MIT](../../../LICENSE)。
