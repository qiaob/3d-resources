# 人体白模生成脚本

[动漫](../../game/characters/human-base-anime)、[Q 版](../../game/characters/human-base-chibi)人体白模和[动作库](../../game/animations/human-motion)由这里生成。

| 文件 | 作用 |
|---|---|
| `bodies.py` | 体型和风格的数值，加新体型改这里 |
| `cage.py` | 固定布线的人体控制网格 |
| `subdiv.py` | 细分 |
| `hair.py` | 示范发型 |
| `anims.py` | 动作 |
| `make.py` | 生成 GLB、VRM |
| `tofbx.py` | 转 FBX 并回读核对 |
| `pack.py` | 整理进 `game/`，写说明 |

```sh
cd tools/human
pip install numpy scipy pillow bpy
python make.py --style anime --vrm -o out >  spec.jsonl
python make.py --style chibi --vrm -o out >> spec.jsonl
python make.py adult-male --style anime --motion --name HumanMotion -o out
python make.py adult-male --style chibi --motion --name HumanMotion_Chibi -o out
python tofbx.py out/*.glb
python pack.py out spec.jsonl
```

布线、骨骼名称和层级是所有角色的共同标准。改了它们，已有的衣服、发型和动作都要重做。
