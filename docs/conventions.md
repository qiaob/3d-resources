# 收录规范

## 目录

第一层按用途，第二层按类型，第三层是资源：`<用途>/<类型>/<id>/`。用到哪个类型再建哪个文件夹。

| `game/` 游戏、应用 | 放什么 | `print/` 3D 打印 | 放什么 |
|---|---|---|---|
| `characters` | 角色、宠物 | `figures` | 摆件、手办 |
| `creatures` | 怪物、动物 | `articulated` | 可动模型 |
| `buildings` | 单体建筑 | `functional` | 支架、收纳等实用件 |
| `scenes` | 成套场景 | `parts` | 螺丝、关节等通用件 |
| `props` | 道具、武器、家具 | | |
| `vehicles` | 载具 | | |
| `nature` | 树、石头、地形 | | |
| `vfx` | 特效 | | |
| `animations` | 通用动作、动捕 | | |
| `textures` | 通用贴图、材质、HDR | | |

- 只属于某个资源的道具、动作和贴图，跟着那个资源放。
- 同一设计既做游戏又做打印时，两边各放一份，在说明里互相链接。
- 素材库按 GLB 预览，没有 GLB 的动作和贴图暂时不会出现在清单里。

## 单个资源

```
<id>/
├── README.md     说明，从 docs/templates 复制
├── meta.json     标签和模型列表，清单由它生成
├── model/        成品文件
├── apps/<应用>/  针对某个应用的适配版
├── preview/      封面、视频，thumbs/ 是自动生成的缩略图
└── source/       脚本或制作源文件
```

`<id>` 用小写英文、数字和连字符。除 `README.md`、`meta.json`、`model/`、`preview/` 外，没有就不建。

## 标签

尽量用已有的词，不够再加。

| 字段 | 常用值 |
|---|---|
| `styles` 风格 | Q 版、手绘、低多边形、写实、卡通渲染、像素、硬表面 |
| `themes` 题材 | 童话、科幻、机械、古风、现代、自然、动物、建筑 |
| `platforms` 平台 | 手机、电脑、网页、桌面宠物、VR、FDM 打印、光固化打印 |
| `status` 状态 | 草稿、可用、已实测（没测过的要写明） |
| `license` 许可 | 原创、可商用、需署名、仅限个人 |

`models` 里每一项是素材库的一行，`file` 必须是 GLB，`id` 全库唯一。可选：`category` 单独指定分类、`animation` 默认动作、`orbit` 视角、`exposure` 曝光。打印件没有 GLB 时，另存一个到 `preview/`。

## 新增资源

1. 建好文件夹，放入文件，复制模板填写 `README.md` 和 `meta.json`。外部下载的要写明来源和许可。
2. `python tools/thumbs.py` 生成缩略图。
3. `python tools/build_catalog.py` 更新 `catalog.json` 和首页清单，并检查缺漏。

单个文件不要超过 100 MB（GitHub 上限），超过的用 Git LFS。
