# 生成和检查脚本

零件全部由 Python 代码生成（manifold3d），改参数后重新导出即可。所有脚本都在 Docker 里跑，`run.sh` 开头写了用法。输出在 `out/`。

`dl/servo.stl` 需要自己下载：SO-ARM100 项目公开的 ST3215 模型（Apache-2.0），只用来核对干涉，这里不附带。

| 顺序 | 脚本 | 作用 |
|---|---|---|
| 1 | `parts.py 0 1` | 生成全部零件并缓存。后面可以加零件名，只重做那几件 |
| 2 | `check.py zero`、`check.py sweep hip` | 站姿重叠；关节全行程干涉，分组 `hip` `leg` `ankle` `neck` `waist` `sho` |
| | `check_limits.py leg 88 88` | 按给定的膝、抬腿极限重扫 |
| 3 | `assemble_body.py legs`、`assemble_body.py top` | 舵机能不能推入，螺丝刀够不够得着 |
| 4 | `check_electronics.py`、`thin_body.py <零件>` | 电子件空间，壁厚 |
| 5 | `run_motions.py 0 1` | 把素材库的人体动作换算成机器人关节角，并查碰撞 |
| 6 | `recheck.py 0 1` | 用当前零件复查已有动作的碰撞 |
| 7 | `t_body.py 0 1`、`t_stress.py 0 1`、`record.py` | 站立、走路压力测试、录成动画（用 `sim` 镜像） |
| | `gait.py 0 1 0 1 2 3` | 比较几种走法（后面的数字是随机种子），调步态时用 |
| 8 | `export_print.py`、`export_glb.py` | 打印文件，带动作的 GLB |
| | `check_export.py` | 核对成品：封闭、件数、尺寸、贴床、限位表 |
| | [`software/`](software/README.md) | 装在机器人上的控制程序和对话程序 |
| 9 | `steps.py`、`docs.py <目录>` | 装配步骤数据，`BOM.md` 和 `ASSEMBLY.md` |

带 `0 1` 的脚本可以分组并行，例如 `0 2` 和 `1 2` 同时跑。

- `shapes.py` 基本形和造型函数，`armp.py` 手臂和舵机座，`body.py` 其余零件，`bot.py` 关节表和舵机位置。
- `video/` 两段视频的渲染页面：`index.html` 是演示，`software.html` 是控制程序实录。`server.py` 提供网页并接收逐帧图片，最后用 ffmpeg 合成。
- 控制程序实录的动作由 `software/tools/film.py` 录制，用法写在文件开头。`software.html` 要的文件放在 `out/`：`xiake-bot.glb`、`robot.json`（在 `software/data/`）和 `film/` 里的三份录像。
- `arm/` 只做右臂那一版的脚本，`sim-results/` 是各项检查的原始输出。
