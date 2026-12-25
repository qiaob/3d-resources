"""对话程序：python -m xiake.talk --config config.toml [--text | --check]"""

import argparse
import sys

from ..config import ConfigError, load, secret
from .brain import Brain, Robot
from .llm import ModelError, connect
from .voice import SpeechToText, TextToSpeech, VoiceError


def main():
    p = argparse.ArgumentParser(prog="xiake.talk", description="小侠客的对话程序")
    p.add_argument("--config", required=True)
    p.add_argument("--text", action="store_true", help="打字聊天，不用麦克风")
    p.add_argument("--check", action="store_true", help="检查模型和语音服务能不能用")
    a = p.parse_args()
    try:
        return run(load(a.config), a)
    except (ConfigError, ModelError, VoiceError) as e:
        print(e, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0


def run(config, a):
    talk, llm = config["talk"], config["llm"]
    # Claude 的 SDK 可以用本机已有的登录，所以没有密钥时交给它自己判断
    model = connect(llm, secret(llm, required=llm["type"] != "claude"))
    if not a.text:
        asr = SpeechToText(config["asr"], secret(config["asr"]))
        tts = TextToSpeech(config["tts"], secret(config["tts"]))
    if a.check:
        from .check import check_model, check_voice

        results = list(check_model(model))
        if not a.text:
            results += check_voice(asr, tts)
        for name, ok, note in results:
            print("通过" if ok else "不行", name, note, sep="  ")
        return 0 if all(ok for _, ok, _ in results) else 1
    robot = Robot(talk["robot"])
    brain = Brain(model, robot, talk["persona"], talk["history"])
    if a.text:
        from .session import typed

        typed(brain, robot, set(config["wake"]["stop"]))
        return 0
    from .ears import Keywords, Utterance
    from .session import Session
    from .sound import Mic, Speaker

    parts = dict(
        keywords=Keywords(config["wake"]),
        utterance=Utterance(config["wake"]),
        speaker=Speaker(tts.rate, talk["speaker"]),
        mic=Mic(talk["mic"]),
        asr=asr,
        tts=tts,
    )
    print(f"好了，叫“{config['wake']['words'][0]}”试试", flush=True)
    Session(brain, robot, config, parts).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
