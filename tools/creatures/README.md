# 动物和怪物生成工具

`game/creatures/` 里的动物、怪物都由这里生成：网格、骨骼、蒙皮、动作全部用代码写成，没有第三方素材。

| 文件 | 作用 |
|---|---|
| `rig.py` | 骨骼、权重、两段 IK、动作采样和 GLB 导出 |
| `quad.py` | 四足模板：外形参数和 8 个动作 |
| `birds.py` | 鸟类模板和各种鸟 |
| `animals.py` | 各种四足动物 |
| `monsters.py` | 史莱姆、幽灵、多足、蛇、昆虫、鱼、两足怪物等 |
| `more.py` | 恐龙、宠物、孔雀等鸟类、海洋动物、类人怪物 |
| `pack.py` | 写入资源目录、出封面和动作图 |
| `look.py` | 看动作帧 |

## 用法

```bash
pip install numpy scipy pillow playwright bpy
export THREE_DIR=<three 包的目录>
cd tools/creatures
python build.py cat-orange                     # 试做，写到 /tmp/creatures
python look.py out.png /tmp/creatures/CatOrange.glb walk,run
python build.py --pack cat-orange              # 写入 game/creatures/
python ../human/tofbx.py ../../game/creatures/cat-orange/model/CatOrange.glb
python ../produce/tofbx.py ../../game/creatures/cat-orange/model/CatOrange_Collision.glb
python pack.py pics cat-orange                 # 封面和动作图
```

## 加一种新动物

四足和鸟类只要写一段参数，例如：

```python
@an('cat-orange','橘猫','Orange Tabby Cat','橘色虎斑猫')
def _(c): quad(c,leg=.145,bl=.25,br=.08,hr=.105,col='#f0a24a',ears='point',tail='long'); quad_clips(c,walk_T=.9,run_T=.42)
```

- 脚用 IK 锁定落地点，走路不会抖，也不会离地。
- 每个动作都给全部骨骼写关键帧，切换动作时不会留下上一个动作的姿势。
- 新增的外形不要模仿已有的影视、游戏角色。
