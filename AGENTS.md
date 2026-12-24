# AI 助手指南

给在本仓库工作的 AI 助手看的操作说明，人也可以照着做。细则以[收录规范](docs/conventions.md)为准。

本仓库是 3D 资源库：一个资源一个文件夹，首页、完整清单和[素材库网页](https://qiaob.github.io/3d-resources/)都由各资源的 `meta.json` 生成。推送到 `main` 后网页会自动更新。

## 上传新模型

### 1. 动手前

- 拉取最新的 `main`，新建分支，如 `add-desk-lamp`。这个仓库常有多个会话同时提交。
- 查 `catalog.json`，确认没有重复的资源，`id` 没有被占用。
- 确认来源。原创资源按 MIT 发布；第三方资源必须有允许再分发的协议。来源不明、仅限个人使用的，以及未经授权的影视、游戏、动漫角色和品牌标志，都不收录，应告诉用户原因。

### 2. 选位置

路径固定为 `<用途>/<类型>/<id>/`，`id` 用小写英文、数字和连字符。

| 用途 | 类型 |
|---|---|
| `game/` 游戏、应用 | `characters` `creatures` `buildings` `scenes` `props` `weapons` `furniture` `facilities` `vehicles` `nature` `fruits` `vegetables` `vfx` `animations` `textures` |
| `print/` 3D 打印 | `figures` `articulated` `functional` `parts` |

- 能单独使用的东西各自建文件夹，不要塞进别的资源里。
- 确实需要新类型时，同时改 `tools/build_catalog.py` 的 `CATS` 和收录规范里的表格。

### 3. 放文件

```
<id>/
├── README.md     从 docs/templates/README-game.md 或 README-print.md 复制
├── meta.json     从 docs/templates/meta.json 复制
├── model/        成品文件
├── preview/      封面、视频；thumbs/ 由脚本生成
├── apps/<应用>/  可选，某个应用的适配版
└── source/       可选，生成脚本或制作源文件
```

| | 游戏模型 | 3D 打印件 |
|---|---|---|
| 必须有 | GLB，贴图内嵌 | 3MF 或 STL；另放一个预览用的 GLB 到 `preview/` |
| 碰撞体 | 道具、武器、家具、设施、水果、蔬菜必须有 `<名称>_Collision.glb`，用低面数凸包，可用 `tools/produce/collision.py` 生成；其他类型按需要 | 不需要 |
| 建议有 | FBX | STEP |
| 单位 | 米，Y 轴朝上，正面朝 +Z | 毫米 |
| 原点 | 底面中心，放上地面就能用 | 不要求 |
| 文件名 | 大驼峰，如 `DeskLamp.glb` | 写明盘号和材料，如 `desk-lamp-plate-1-pla.3mf` |

### 4. 填 `meta.json` 和 `README.md`

- `models` 里每一项是素材库的一行：`id` 全库唯一，`file` 必须是 GLB。
- `styles`、`themes`、`platforms` 尽量用收录规范里已有的词。
- 封面可以直接用缩略图：`"cover": "preview/thumbs/<id>.jpg"`。
- `README.md` 必须有“来源”和“许可”两节，删掉模板里的占位文字。
- **如实填写状态。** 没在引擎里试过写“可用，未在引擎实测”，没打印过写“未实物打印”。不要替用户声称测试过。
- 尺寸、面数从文件里量，不要凭印象写。引用的参考数据附上来源链接，没有来源就写明是估计。

### 5. 生成和检查

```sh
pip install playwright && playwright install chromium
python tools/thumbs.py              # 给缺少缩略图的模型补图；重做某个：python tools/thumbs.py <模型 id>
python tools/build_catalog.py       # 更新 catalog.json、docs/catalog.md 和首页
python tools/check.py               # 必须是 0 个错误

npm install --no-save gltf-validator@2.0.0-dev.3.10
node tools/validate_glb.cjs         # 用 Khronos 校验器检查 GLB
```

**打开生成的缩略图看一眼**：模型是否完整、颜色是否正常、有没有破面或穿插。脚本查不出难看的模型。

### 6. 提交

- 一次提交只做一件事，说明写清收录了什么。
- 推送分支并提交 Pull Request，CI 通过后再合并到 `main`。用户要求直接上传时，也要先在本地跑完第 5 步。
- 合并前再拉一次 `main`。`catalog.json`、`docs/catalog.md`、`docs/catalog/` 或首页有冲突时，不要手工合并，取任意一边后重新运行 `build_catalog.py`。

## CI 检查什么

配置在 `.github/workflows/check.yml`，每个 Pull Request 和每次推送到 `main` 都会运行。

| 检查 | 常见错误的处理 |
|---|---|
| 目录、命名、必填项 | 按提示改 `meta.json` 或文件夹名 |
| 缺少碰撞体 | 运行 `python tools/produce/collision.py <id>`，或自行制作 |
| 缩略图缺失 | 运行 `python tools/thumbs.py <模型 id>` |
| 生成的文件不是最新 | 运行 `python tools/build_catalog.py`，把改动一起提交 |
| GLB 引用外部贴图 | 重新导出，选择内嵌贴图 |
| GLB 格式错误 | 看错误代码，在建模软件里修好后重新导出 |
| 本地链接失效 | 改成正确的相对路径 |
| 单个文件超过 100 MB | 压缩，或用 Git LFS |

不要为了让 CI 通过而放宽检查。规则本身有问题时，先和用户确认。

## 不要做

- 不要手改 `catalog.json`、`docs/catalog.md`、`docs/catalog/`，以及首页 `<!-- badges -->`、`<!-- catalog -->` 标记之间的内容。
- 不要随意移动或改名已收录的文件，外部可能在引用。必须改时，在提交说明里列出新旧路径。
- 不要提交密钥、个人信息和临时文件。
- 不要改动与当前任务无关的资源。

## 目录速查

| 位置 | 内容 |
|---|---|
| `docs/conventions.md` | 收录规范 |
| `docs/templates/` | 说明和标签模板 |
| `tools/check.py` | 提交前检查 |
| `tools/build_catalog.py`、`tools/thumbs.py` | 生成清单、缩略图 |
| `tools/banner.py` | 渲染首页主视觉图 |
| `tools/items/` | 物品（武器、家具、树木、设施等）的生成脚本，加新物品照着写一个函数即可 |
| `tools/human/` | 人体白模、角色和动作的生成脚本 |
| `tools/produce/` | 蔬果模型的生成脚本，加新品种可以接着用 |
| `index.html` | 素材库网页 |
| `_config.yml` | 网页发布范围：只发布 GLB、缩略图和页面，其他格式从「下载」按钮跳到 GitHub |
