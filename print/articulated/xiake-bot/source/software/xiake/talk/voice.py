"""云端的语音转文字和文字转语音，走 OpenAI 兼容的 /audio 接口。

换别的语音服务，写一个有 transcribe() 或 stream() 的类替换即可。
"""

import io
import wave

import numpy as np

from .ears import RATE


class VoiceError(Exception):
    """语音服务出错，内容是给人看的原因。"""


def _client(config, key):
    import openai

    if not config["model"]:
        raise VoiceError("配置里没写语音服务的 model")
    return openai.OpenAI(
        api_key=key or "none",
        base_url=config["base_url"] or None,
        timeout=15,
        max_retries=1,
    )


def wav(samples, rate=RATE):
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.asarray(samples, "<i2").tobytes())
    return out.getvalue()


class SpeechToText:
    def __init__(self, config, key):
        self.config = config
        self.client = _client(config, key)

    def transcribe(self, samples):
        extra = {}
        if self.config["language"]:
            extra["language"] = self.config["language"]
        try:
            out = self.client.audio.transcriptions.create(
                model=self.config["model"],
                file=("speech.wav", wav(samples), "audio/wav"),
                **extra,
            )
            return (out.text or "").strip()
        except Exception as e:  # SDK 有些错误没有包装
            raise VoiceError(f"语音转文字失败：{type(e).__name__} {e}") from e


class TextToSpeech:
    def __init__(self, config, key):
        self.config, self.rate = config, config["rate"]
        self.client = _client(config, key)

    def stream(self, text):
        """边合成边给出 int16 单声道声音。"""
        rest = b""
        try:
            with self.client.audio.speech.with_streaming_response.create(
                model=self.config["model"],
                voice=self.config["voice"],
                input=text,
                response_format="pcm",
                extra_body=self.config["extra"] or None,
            ) as response:
                for chunk in response.iter_bytes(4096):
                    data = rest + chunk
                    even = len(data) // 2 * 2
                    rest = data[even:]
                    if even:
                        yield np.frombuffer(data[:even], "<i2")
        except Exception as e:  # SDK 有些错误没有包装
            raise VoiceError(f"文字转语音失败：{type(e).__name__} {e}") from e
