# 蔬果模型生成脚本

`game/fruits/` 和 `game/vegetables/` 里的 100 个模型由这里的脚本生成，单位按真实厘米数建模，导出为米。

![水果同比例合影](scale-fruits.jpg)

![蔬菜同比例合影](scale-vegetables.jpg)

| 文件 | 作用 |
|---|---|
| `kit.py` | 建模工具：旋转体、管、叶片、薄片、贴图绘制、GLB 导出 |
| `fruits.py`、`fruits2.py`、`vegs.py`、`vegs2.py` | 每种水果、蔬菜的形状和颜色 |
| `collision.py` | 生成碰撞体，也处理 `game/props/` 里的道具；哪些叶子、须根不算在文件开头设定 |
| `pack.py` | 写出模型、`meta.json` 和 `README.md`，参考尺寸和来源也在这里 |
| `tofbx.py` | GLB 转 FBX，并回读核对尺寸 |

```sh
cd tools/produce
pip install numpy scipy pillow bpy coacd
python collision.py apple carrot   # 先生成碰撞体，pack.py 要读它的面数
python pack.py apple carrot        # 不写 id 则生成全部
python tofbx.py ../../game/fruits/apple/model/Apple*.glb
cd ../..
python tools/thumbs.py apple
python tools/build_catalog.py
```

改尺寸时，同时更新 `pack.py` 里的本体尺寸和参考范围。
