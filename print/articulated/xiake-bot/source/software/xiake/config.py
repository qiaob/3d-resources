"""读配置文件。没写的项用默认值；密钥只从环境变量取。"""

import os
import tomllib
from pathlib import Path

DEFAULTS = dict(
    robot=dict(
        port="/dev/serial0",
        i2c=1,
        hands=True,
        calibration="calibration.json",
        allow_unstable=False,
    ),
    web=dict(host="127.0.0.1", port=8800, password_env="XIAKE_PASSWORD"),
    llm=dict(
        type="openai",
        base_url="",
        model="",
        key_env="LLM_API_KEY",
        max_tokens=4096,
        timeout=20.0,
        extra={},
    ),
    asr=dict(base_url="", model="", key_env="ASR_API_KEY", language="zh"),
    tts=dict(
        base_url="", model="", voice="", key_env="TTS_API_KEY", rate=24000, extra={}
    ),
    wake=dict(models="models", words=["小侠客"], stop=["停下", "别动"], threshold=0.2),
    talk=dict(
        robot="http://127.0.0.1:8800",
        mic=None,
        speaker=None,
        follow=8.0,
        history=20,
        persona="",
    ),
)


class ConfigError(Exception):
    pass


def load(path=None):
    data = {}
    if path:
        p = Path(path)
        if not p.exists():
            raise ConfigError(f"找不到配置文件 {p}，先复制 config.example.toml")
        try:
            data = tomllib.loads(p.read_text())
        except tomllib.TOMLDecodeError as e:
            raise ConfigError(f"{p} 格式不对：{e}") from e
    out = {}
    for name, defaults in DEFAULTS.items():
        given = data.pop(name, {})
        unknown = set(given) - set(defaults)
        if unknown:
            raise ConfigError(f"[{name}] 里不认识：{'、'.join(sorted(unknown))}")
        out[name] = {**defaults, **given}
    if data:
        raise ConfigError(f"不认识的配置段：{'、'.join(data)}")
    return out


def secret(section, required=True):
    """按 key_env 从环境变量取密钥。本地模型不需要密钥时可以把 key_env 写成空。"""
    name = section["key_env"]
    if not name:
        return ""
    value = os.environ.get(name, "")
    if required and not value:
        raise ConfigError(f"没有设置环境变量 {name}")
    return value
