# 3D 资源库

所有 3D 资源统一放在这里：先按用途分（游戏、3D 打印），再按类型分，风格和题材用标签记录。

## 素材列表

**[打开 3D 素材库](https://qiaob.github.io/3d-resources/)**，可以旋转查看全部模型。

点下面的预览图进入资源目录。本地查看素材库：在仓库目录运行 `python3 -m http.server`，再打开 <http://localhost:8000>。

<!-- catalog:start -->

### 游戏

| 预览 | 模型 | 分类 | 风格 | 三角面 | 格式 | 状态 |
|---|---|---|---|---|---|---|
| <a href="game/characters/lili"><img src="game/characters/lili/preview/thumbs/lili.jpg" width="140"></a> | [栗栗](game/characters/lili) | 角色 | Q 版、卡通渲染 | 63,380 | BLEND / FBX / GLB | 可用 |
| <a href="game/characters/lili"><img src="game/characters/lili/preview/thumbs/lili-table.jpg" width="140"></a> | [桌子](game/characters/lili)<br>属于 栗栗 | 道具 | Q 版、卡通渲染 | 2,352 | BLEND / FBX / GLB | 可用 |
| <a href="game/characters/lili"><img src="game/characters/lili/preview/thumbs/lili-cushion.jpg" width="140"></a> | [坐垫](game/characters/lili)<br>属于 栗栗 | 道具 | Q 版、卡通渲染 | 2,688 | BLEND / FBX / GLB | 可用 |
| <a href="game/characters/lili"><img src="game/characters/lili/preview/thumbs/lili-cup.jpg" width="140"></a> | [水杯](game/characters/lili)<br>属于 栗栗 | 道具 | Q 版、卡通渲染 | 1,440 | BLEND / FBX / GLB | 可用 |
| <a href="game/characters/lili"><img src="game/characters/lili/preview/thumbs/lili-spear.jpg" width="140"></a> | [红缨枪](game/characters/lili)<br>属于 栗栗 | 道具 | Q 版、卡通渲染 | 5,944 | BLEND / FBX / GLB | 可用 |
| <a href="game/characters/lili"><img src="game/characters/lili/preview/thumbs/lili-acorn.jpg" width="140"></a> | [橡果](game/characters/lili)<br>属于 栗栗 | 道具 | Q 版、卡通渲染 | 1,492 | BLEND / FBX / GLB | 可用 |
| <a href="game/scenes/moon-castle"><img src="game/scenes/moon-castle/preview/thumbs/moon-castle.jpg" width="140"></a> | [月塔城堡 近景](game/scenes/moon-castle)<br>属于 月塔城堡 | 场景 | 手绘、低多边形 | 23,944 | FBX / GLB | 可用，未在引擎实测 |
| <a href="game/scenes/moon-castle"><img src="game/scenes/moon-castle/preview/thumbs/moon-castle-lod1.jpg" width="140"></a> | [月塔城堡 远景](game/scenes/moon-castle)<br>属于 月塔城堡 | 场景 | 手绘、低多边形 | 10,046 | FBX / GLB | 可用，未在引擎实测 |
| <a href="game/scenes/moon-castle"><img src="game/scenes/moon-castle/preview/thumbs/moon-castle-collision.jpg" width="140"></a> | [月塔城堡 碰撞体](game/scenes/moon-castle)<br>属于 月塔城堡 | 场景 | 手绘、低多边形 | 1,042 | FBX / GLB | 可用，未在引擎实测 |

### 3D 打印

| 预览 | 模型 | 分类 | 风格 | 三角面 | 格式 | 状态 |
|---|---|---|---|---|---|---|
| <a href="print/articulated/mech-cat"><img src="print/articulated/mech-cat/preview/thumbs/mech-cat.jpg" width="140"></a> | [机械猫](print/articulated/mech-cat) | 可动模型 | 硬表面 | 49,651 | 3MF / STEP / STL | 未实物打印 |

<!-- catalog:end -->

## 目录

| 目录 | 放什么 |
|---|---|
| `game/` | 游戏和应用用的模型：GLB、FBX，看面数、贴图和动作 |
| `print/` | 3D 打印件：3MF、STEP、STL，看尺寸、材料和支撑 |
| `docs/` | [收录规范](docs/conventions.md)和模板 |
| `tools/` | 生成清单和缩略图的脚本 |
| `index.html`、`catalog.json`、`gallery/` | 素材库网页，`catalog.json` 自动生成 |

新增资源的步骤见[收录规范](docs/conventions.md#新增资源)。

## 开源协议

仓库里的模型、贴图、脚本和文档采用 [MIT 协议](LICENSE)：可以免费使用、修改和商用，分发时请保留版权和许可声明。

例外：`gallery/model-viewer.min.js` 是 Google 的 [model-viewer](https://github.com/google/model-viewer)，采用 [Apache 2.0 协议](gallery/model-viewer.LICENSE)。以后收录的第三方资源如用其他协议，以资源文件夹内的 `LICENSE` 为准。
