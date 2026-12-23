# 栗栗 Lili

原创 Q 版松鼠少女，给 3D 桌面宠物用的模型：57 根骨骼，17 段动作，带桌子、坐垫、水杯、红缨枪和橡果。

![动作预览](preview/preview.jpg)

动态预览见 [preview.mp4](preview/preview.mp4)。

## 目录

| 位置 | 内容 |
|---|---|
| `apps/baobox/lili/` | [Baobox](https://github.com/qiaob/baobox_mac) 适配版：`pet.json` + `model.glb` |
| `model/` | 通用版：GLB、FBX、Blender 源文件，另有动作与表情说明 |
| `source/` | 生成模型和动作的 Python 脚本 |

## 在 Baobox 里使用

把 `apps/baobox/lili` 整个文件夹放到 `~/Library/Application Support/Baobox/Pets/`，重启 Baobox，在桌面宠物的形象里选「栗栗」。

不要直接用 `model/Lili.glb`：隐藏的道具会被算进包围盒，角色会变小并悬空。

## 动作

- 循环：`Idle` `LookAround` `Walk` `Run` `Dance` `Sit` `Sleep` `EatAcorn` `Dragged` `Table_Drink` `Table_Nap` `Spear_Idle`
- 播放一次：`Jump` `Wave` `Poked` `Spear_Thrust` `Spear_Spin`

走和跑是原地动作，位移由程序控制。

## 道具

主模型里已自带全部道具，播放对应动作会自动出现。需要单独使用时，各有独立资源：

- [桌子](../../props/low-table)
- [坐垫](../../props/seat-cushion)
- [水杯](../../props/mug)
- [红缨枪](../../props/red-tassel-spear)
- [橡果](../../props/acorn)

## 重新生成

```sh
cd source
pip install numpy scipy pillow cairocffi bpy
python tex.py              # 贴图
python export.py           # 通用版 -> out/，道具 -> out/props/
python export.py baobox    # Baobox 版 -> baobox/lili/model.glb
python conv.py             # out/Lili.glb -> FBX / Blend
```

## 来源

原创，由 `source/` 里的脚本生成。

## 许可

[MIT](../../../LICENSE)。
