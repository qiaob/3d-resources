# 小侠客机器人的程序

[总说明](../../README.md) · [装配步骤](../../ASSEMBLY.md)

两个互不影响的程序：

| 程序 | 做什么 | 断网或卡住时 |
|---|---|---|
| 控制程序 `xiake` | 每 20 毫秒读一次舵机和陀螺仪，保持平衡，走路、做动作，带一个网页控制台 | 不受影响 |
| 对话程序 `xiake.talk` | 唤醒词 → 语音转文字 → 大模型 → 边想边说，需要时让身体做动作 | 身体照常站稳 |

**还没有在真机上运行过。** 控制部分在仿真里测，舵机和陀螺仪的读写用按官方协议写的假硬件测，大模型和语音接口用本地假服务测。

## 先在电脑上试

需要 Python 3.11 以上。

```sh
cd print/articulated/xiake-bot/source/software
python3 -m venv ~/xiake-venv && . ~/xiake-venv/bin/activate
pip install -r requirements.txt mujoco
cp config.example.toml config.toml

python -m xiake --config config.toml --sim      # 打开 http://127.0.0.1:8800
```

控制程序开着，另开一个终端：

```sh
export LLM_API_KEY=…
python -m xiake.talk --config config.toml --text   # 打字聊天，不用麦克风
```

打字时要等它答完才能输入下一句；中途要停，点网页上的“停下”。用麦克风时随时可以喊停。

## 换大模型

只改 `config.toml` 的 `[llm]`，不用改程序。要求是支持**流式输出**和**工具调用**。

| `type` | 适用 |
|---|---|
| `openai` | OpenAI 兼容接口：大多数国内外服务，以及 Ollama、vLLM 这类本地模型 |
| `claude` | Anthropic 自己的接口。登录：`ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart`。Claude Opus 5.6 要求数据保留 30 天 |

换完先查一遍，会真的调用几次，费用很少：

```sh
python -m xiake.talk --config config.toml --check
```

它会检查中文回答、边想边说、多久开口、会不会调用动作，以及两个语音服务。思考时间长的模型开口慢，在 `extra` 里把思考关掉或调低。

以上两种都不合用时，在 `xiake/talk/llm.py` 里写一个有 `stream()` 的类，加进 `KINDS`。

大模型只能用四个工具：做动作、向前走、停下、查看身体状态。它碰不到关节，也不能卸力。动作名和步数由程序再检查一遍。

## 语音

语音转文字和文字转语音走 OpenAI 兼容的 `/audio/transcriptions` 和 `/audio/speech`，在 `[asr]`、`[tts]` 里填地址和模型。唤醒词、停止词和断句在本机识别，要先下载两个模型：

```sh
mkdir -p models && cd models
base=https://github.com/k2-fsa/sherpa-onnx/releases/download
curl -L $base/kws-models/sherpa-onnx-kws-zipformer-wenetspeech-3.3M-2024-01-01.tar.bz2 | tar xj
curl -LO $base/asr-models/silero_vad.onnx
cd ..
python -m xiake.talk --config config.toml
```

- 说“小侠客”唤醒，听到提示音后说话。答完 8 秒内可以直接接着说。
- 说“停下”或“别动”随时停止动作和说话，不经过大模型。
- 它说话时不听别的，只听停止词。
- 唤醒词和停止词在 `[wake]` 里改，写汉字就行。

## 装到机器人上

1. 在树莓派上装系统（64 位），用 `raspi-config` 打开 I2C 和串口，关掉串口控制台。
2. 按上面的方法装好 Python 环境。`mujoco` 不用装。
3. **装配前给舵机编号。** 总线上每次只接一只，写好后它会转到装配要的角度，这时装舵盘：

   ```sh
   python -m xiake.ids            # 列出全部关节和编号
   python -m xiake.ids Lshin      # 把现在接着的这只写成左膝
   ```

4. 装好后把机器人架起来，脚离地，运行 `python -m xiake --config config.toml`，打开网页，按“第一次使用的校准”从上往下做。**转向是按图纸推算的，必须逐个确认**，没校完不能站起来。
5. 校准完，扶正，点“站起来”。先站稳，再抱拳，最后才走路，全程挂保险绳。

网页默认只能在树莓派本机打开。要从电脑上用，建议走 SSH：`ssh -L 8800:127.0.0.1:8800 <树莓派>`。也可以把 `[web] host` 改成 `0.0.0.0`，这时必须先设环境变量 `XIAKE_PASSWORD`。网页不加密，只在自己家的网络里这样用。

### 保护

| 情况 | 反应 |
|---|---|
| 倾斜超过 35° | 卸力 |
| 舵机超过 65 ℃ / 75 ℃ | 不再接新动作 / 卸力 |
| 电压低于 10.2 V / 低于 9.6 V 持续 3 秒 | 不再接新动作 / 卸力 |
| 舵机或陀螺仪连续 0.2 秒读不到，或指令连续 0.2 秒发不出去 | 停在原来的姿势，要人工点“站起来”才恢复。陀螺仪还能用时照样查倾斜和温度；陀螺仪也读不到时查不了，要人去扶 |
| 卸力 | 读回来确认每只舵机都收到了，没有就一直重发 |
| 任何时候 | 关节不超出限位，每秒最多转 300°。肩膀向上最多 175°（图纸是 190°），再多舵机读数会跳 |

3 公斤的机器人卸力就会倒，点“卸力”、退出或重新启动控制程序之前先扶住。

## 测试

```sh
pip install pytest
python -m pytest tests
python tools/simtest.py walk 0,1,2,3        # 不同随机误差下走路，加 push=3 是推一下
python tools/simtest.py act 0,1 BaoQuan     # 站着做动作
```

## 重新生成数据

改了零件、动作或步态以后，`data/` 要重新导出。先按[上一级说明](../README.md)跑完第 1 到 7 步，再在 `source/` 里运行：

```sh
./run.sh sim software/tools/export_data.py /out/clips
```
