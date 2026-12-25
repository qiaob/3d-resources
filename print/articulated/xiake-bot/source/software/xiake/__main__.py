"""控制程序：python -m xiake --config config.toml，没有真机时加 --sim。"""

import argparse
import os
import signal
import sys

from .body import BodyError
from .config import ConfigError, load
from .controller import Controller
from .server import serve


def body_for(config, sim):
    if sim:
        from .simulate import SimBody

        return SimBody(), None
    from .real import Calibration, RealBody

    calibration = Calibration(config["robot"]["calibration"])
    return RealBody.open(config["robot"], calibration), calibration


def main():
    p = argparse.ArgumentParser(prog="xiake", description="小侠客的控制程序")
    p.add_argument("--config")
    p.add_argument("--sim", action="store_true", help="用仿真代替真机")
    a = p.parse_args()
    body = None
    try:
        config = load(a.config)
        web = config["web"]
        body, calibration = body_for(config, a.sim)
        controller = Controller(body, allow_unstable=config["robot"]["allow_unstable"])
        setup = None
        if calibration:
            from .setup import Setup

            setup = Setup(controller)
            controller.missing = calibration.missing
        if a.sim:
            body.place(*controller.rest(), 327)
            controller.assume_standing()
        else:
            controller.release()  # 上次异常退出时舵机可能还通着电
        password = os.environ.get(web["password_env"], "")
        serve(controller, web["host"], web["port"], password, setup)
    except (ConfigError, BodyError, ValueError, OSError) as e:
        if body:
            body.close()
        print(e, file=sys.stderr)
        return 1

    def quit(*_):
        controller.running = False

    for name in ("SIGTERM", "SIGINT", "SIGHUP"):  # SIGHUP：远程登录断开
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), quit)
    sys.setswitchinterval(0.001)  # 别让网页请求占住控制循环
    print(f"控制程序在 http://{web['host']}:{web['port']}", flush=True)
    try:
        controller.run()
    finally:
        body.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
