# 3D 资源库

所有 3D 资源统一放在这里，按类型分目录，一个资源一个文件夹。

## 资源清单

| 预览 | 名称 | 位置 | 格式 | 说明 |
|---|---|---|---|---|
| <img src="characters/lili/preview/preview.jpg" width="160"> | 栗栗 Lili | [characters/lili](characters/lili) | GLB / FBX / Blend | 松鼠少女桌面宠物，57 根骨骼，17 段动作，含 Baobox 适配版 |
| <img src="characters/mech-cat/preview/preview.png" width="160"> | 机械猫 Mech Cat | [characters/mech-cat](characters/mech-cat) | 3MF / STEP / STL | 可 3D 打印的机械猫摆件，约 16 厘米长，关节可摆姿势，带机械翅膀 |
| <img src="scenes/moon-castle/preview/preview.jpg" width="160"> | 月塔城堡 Moon Castle | [scenes/moon-castle](scenes/moon-castle) | GLB / FBX | 手绘风童话城堡，手机游戏用，含两级 LOD 和碰撞体 |

## 目录

| 目录 | 放什么 |
|---|---|
| [`characters/`](characters) | 角色、宠物（带骨骼和动作） |
| [`props/`](props) | 共用或独立的道具 |
| [`scenes/`](scenes) | 场景、环境 |
| [`animations/`](animations) | 可跨角色使用的动作、动捕 |
| [`textures/`](textures) | 共用贴图、材质、HDR |

## 单个资源的结构

```
characters/<id>/
├── README.md     名称、来源与许可、动作列表、用法
├── model/        通用成品：GLB、FBX、Blend 等
├── apps/<应用>/  针对某个应用的适配版（如 baobox）
├── preview/      预览图、视频
└── source/       生成脚本或制作源文件
```

除 `README.md` 和 `model/` 外，其余没有就不建。

## 新增资源

1. 按类型选目录，新建 `<id>` 文件夹。`<id>` 用小写英文、数字和连字符，如 `desk-lamp`。
2. 放入文件，写好 `README.md`。外部下载的资源要写明来源和许可。
3. 在上面的「资源清单」加一行。

单个文件不要超过 100 MB（GitHub 上限），超过的用 Git LFS。
