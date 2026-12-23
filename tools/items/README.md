# 物品生成脚本

武器、家具、树木、设施、道具等硬表面物品由这里生成。加一件物品，就是在对应文件里照着写一个函数。

| 文件 | 作用 |
|---|---|
| `kit.py` | 建模工具：倒角方块、旋转体、拉伸体、管、刀刃、石块、树冠；GLB 导出、色板贴图、描边 |
| `weapons.py`、`furniture.py` 等 | 每件物品的形状 |
| `build.py` | 生成并写入 `game/`，带碰撞体、`meta.json`、说明 |
| `shots.py` | 缩略图和合图 |

```sh
cd tools/items
pip install numpy scipy pillow bpy coacd playwright
python build.py --pack longsword oak-chair     # 不写 id 则全部
python ../produce/tofbx.py ../../game/weapons/longsword/model/*.glb
npm install three && THREE_DIR=node_modules/three python shots.py thumbs
cd ../.. && python tools/build_catalog.py && python tools/check.py
```

碰撞体：每次 `k.add(...)` 生成一个凸包；第二个参数写同一个名字的合成一个，写 `False` 的不参与碰撞。
