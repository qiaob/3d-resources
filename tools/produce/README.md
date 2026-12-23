# 蔬果模型生成脚本

`game/fruits/` 和 `game/vegetables/` 里的 40 个模型由这里的脚本生成，单位按真实厘米数建模，导出为米。

![同比例合影](scale.jpg)

| 文件 | 作用 |
|---|---|
| `kit.py` | 建模工具：旋转体、管、叶片、薄片、贴图绘制、GLB 导出 |
| `fruits.py`、`vegs.py` | 每种水果、蔬菜的形状和颜色 |
| `pack.py` | 写出模型、`meta.json` 和 `README.md`，参考尺寸和来源也在这里 |
| `tofbx.py` | GLB 转 FBX，并回读核对尺寸 |

```sh
cd tools/produce
pip install numpy scipy pillow bpy
python pack.py apple carrot        # 不写 id 则生成全部
python tofbx.py ../../game/fruits/apple/model/Apple.glb
cd ../..
python tools/thumbs.py apple
python tools/build_catalog.py
```

改尺寸时，同时更新 `pack.py` 里的本体尺寸和参考范围。
