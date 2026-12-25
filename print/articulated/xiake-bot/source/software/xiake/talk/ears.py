"""本机上的听：唤醒词、停止词和判断一句话说完没有。不联网。"""

import tempfile
from pathlib import Path

import numpy as np

from ..config import ConfigError

RATE = 16000


def find(folder, pattern):
    """在模型目录里找文件，优先小而快的 int8 版。"""
    files = sorted(Path(folder).glob(f"**/{pattern}"))
    small = [f for f in files if ".int8." in f.name]
    if not files:
        raise ConfigError(f"{folder} 里没有 {pattern}，先按说明下载语音模型")
    return str((small or files)[0])


class Keywords:
    """听唤醒词和停止词，听到就返回那个词。"""

    def __init__(self, config):
        import sherpa_onnx

        folder = config["models"]
        tokens = find(folder, "tokens.txt")
        words = list(config["words"]) + list(config["stop"])
        if not config["words"] or not config["stop"]:
            raise ConfigError("[wake] 里 words 和 stop 都至少要有一个词")
        spelled = sherpa_onnx.text2token(words, tokens=tokens, tokens_type="ppinyin")
        lines = [" ".join(t) + f" @{w}" for t, w in zip(spelled, words, strict=True)]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
            f.flush()
            self.spotter = sherpa_onnx.KeywordSpotter(
                tokens=tokens,
                encoder=find(folder, "encoder*.onnx"),
                decoder=find(folder, "decoder*.onnx"),
                joiner=find(folder, "joiner*.onnx"),
                keywords_file=f.name,
                keywords_threshold=config["threshold"],
                max_active_paths=8,  # 默认 4 条，听过别的话后会漏掉唤醒词
                num_threads=1,
            )
        self.stream = self.spotter.create_stream()

    def feed(self, samples):
        """samples：16 kHz 单声道 int16。"""
        self.stream.accept_waveform(RATE, samples.astype(np.float32) / 32768)
        found = ""
        while self.spotter.is_ready(self.stream):
            self.spotter.decode_stream(self.stream)
            word = self.spotter.get_result(self.stream)
            if word:
                found = word
                self.spotter.reset_stream(self.stream)
        return found


class Utterance:
    """收一句话。停顿 0.7 秒算说完，最长 15 秒。"""

    def __init__(self, config):
        import sherpa_onnx

        silero = sherpa_onnx.SileroVadModelConfig(
            model=find(config["models"], "silero_vad*.onnx"),
            min_silence_duration=0.7,
            min_speech_duration=0.2,
            max_speech_duration=15,
        )
        setup = sherpa_onnx.VadModelConfig(silero_vad=silero, sample_rate=RATE)
        self.vad = sherpa_onnx.VoiceActivityDetector(setup, buffer_size_in_seconds=30)

    def reset(self):
        self.vad.reset()
        while not self.vad.empty():
            self.vad.pop()

    @property
    def speaking(self):
        return self.vad.is_speech_detected()

    def feed(self, samples):
        """说完一句就返回这一句的 int16 录音，否则返回 None。"""
        self.vad.accept_waveform(samples.astype(np.float32) / 32768)
        if self.vad.empty():
            return None
        speech = np.array(self.vad.front.samples, np.float32)
        self.vad.pop()
        return (np.clip(speech, -1, 1) * 32767).astype(np.int16)
