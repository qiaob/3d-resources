# 动作

人形角色共用的动作都在这里，角色文件夹里只有模型。

| 文件夹 | 内容 | 数量 |
|---|---|--:|
| [human-motion](human-motion) | 待机、走、跑、坐、挥手 | 5 |
| [human-daily](human-daily) | 开关门、吃喝、拿放东西、社交 | 52 |
| [human-combat](human-combat) | 刀剑、枪棍、弓弩、枪械、法术、拳脚 | 65 |
| [human-work](human-work) | 砍树、挖矿、种地、打扫、乐器、球类 | 38 |

## 为什么不放进角色里

`game/characters/` 下的 18 个角色和两个人体白模用同一套 54 根骨骼，名字、层级和静止姿势都一样，所以动作只存一份就够：

- 加一个动作，所有角色马上能用，不用重新导出角色。
- 每个角色少带约 10 MB。

例外是[栗栗](../characters/lili)。她是单独做的桌面宠物，有自己的 57 根骨骼（刘海、尾巴、道具），17 个动作只适合她，所以直接放在她的模型里，和这里的动作不能互换。动物和怪物也是各带各的动作。

## 用哪个文件

- 动漫比例的角色（`Anime*`）用不带后缀的，例如 `HumanCombat.glb`。
- Q 版角色（`Chibi*`）用带 `_Chibi` 的。
- 道具挂在哪、什么时候命中，看同一文件夹里的 `*.props.json`。

## 怎么配上角色

| 工具 | 做法 |
|---|---|
| Unity | 角色和动作的 FBX 都在 Rig 里选 Humanoid，再把动作拖进 Animator |
| Unreal | 导入角色 FBX 得到骨架，导入动作 FBX 时选同一个骨架；身高不同的角色用 IK Retargeter |
| Blender | 导入动作 FBX，把里面的 Action 指给角色的骨架 |
| three.js | `new AnimationMixer(角色).clipAction(动作文件.animations[i])`，骨骼按名字自动对上 |

身高和成年男不同时，胯部位移要按胯高缩放，公式见[人体动作库](human-motion)。Unity 的 Humanoid 会自动处理。上面的步骤是按各工具的通用流程写的，还没有在引擎里逐个实测。
