# 月塔城堡 Moon Castle

原创手绘风童话城堡，给手机游戏用：青绿鱼鳞瓦尖顶、八角钟楼、金肋圆顶厅、庭院喷泉和石桥，建在一座岩石岛上。

![预览](preview/preview.jpg)

## 目录

| 位置 | 内容 |
|---|---|
| `model/` | GLB、FBX（贴图已内嵌），`textures/` 是单独的贴图 |
| `source/` | 生成模型和贴图的 Python 脚本 |

## 规格

| 文件 | 三角面 | 说明 |
|---|---|---|
| `MoonCastle_LOD0` | 23,944 | 近景 |
| `MoonCastle_LOD1` | 10,046 | 远景 |
| `MoonCastle_Collision` | 1,042 | 碰撞体，35 个独立凸包，不要显示 |

- 单位为米，连同岛屿和石桥占地约 95 × 127。GLB 为 Y 轴朝上，城门朝 +Z。所有文件放在同一原点即可对齐。
- 每个 LOD 有 2 个网格、7 个材质，基础约 7 次绘制调用（不含阴影等额外通道）。
- 贴图最大 1024，没有法线贴图。`tex_props_emissive` 控制窗户和灯笼发光，夜景时调高强度。
- 城门、庭院和石桥可通行；建筑大门关闭，没有室内。

## 导入

- 贴图：开启 Mipmap，Wrap Mode 用 Repeat，建议 ASTC 6x6 压缩。
- 顶点色：存有烘焙的明暗，需要材质把顶点色乘到基础颜色上才显示，不启用也能正常使用。Unity URP 自带的 Lit 不读取顶点色，可用 Shader Graph 实现；Godot 在材质里打开 Vertex Color > Use as Albedo。
- 碰撞（Unity）：每个节点加 MeshCollider 并勾选 Convex，关闭 MeshRenderer。

尚未在游戏引擎或真机上测试。

## 重新生成

```sh
cd source
pip install numpy pillow trimesh scipy bpy
python build.py        # 碰撞体 -> out/（同时生成未贴手绘皮肤的早期版本）
python skin.py         # 手绘贴图 -> m/
python mobile.py       # LOD0 / LOD1 -> out/mobile_LOD*.glb
python export_fbx.py   # GLB -> FBX
```

## 来源

原创，由脚本生成，未使用外部素材。

## 许可

[MIT](../../../LICENSE)。
