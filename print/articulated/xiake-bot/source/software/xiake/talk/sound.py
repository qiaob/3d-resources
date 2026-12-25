"""麦克风和喇叭。"""

import queue
import threading

import numpy as np

from .ears import RATE

BLOCK = 512  # 每次 32 毫秒


class Mic:
    def __init__(self, device=None):
        import sounddevice

        self.queue = queue.Queue(maxsize=300)
        self.stream = sounddevice.InputStream(
            samplerate=RATE,
            channels=1,
            dtype="int16",
            blocksize=BLOCK,
            device=device,
            callback=self._arrived,
        )
        self.stream.start()

    def _arrived(self, data, *_):
        try:
            self.queue.put_nowait(data[:, 0].copy())
        except queue.Full:
            pass  # 处理不过来时丢掉新的，不能卡住声卡

    def read(self):
        """等下一段声音；一秒没有就返回 None。"""
        try:
            return self.queue.get(timeout=1)
        except queue.Empty:
            return None

    def close(self):
        self.stream.close()


class Speaker:
    """按顺序播放，随时可以掐断。"""

    def __init__(self, rate, device=None):
        import sounddevice

        self.rate = rate
        self.lock = threading.Condition()
        self.waiting = []
        self.stream = sounddevice.OutputStream(
            samplerate=rate,
            channels=1,
            dtype="int16",
            device=device,
            callback=self._wanted,
        )
        self.stream.start()

    def _wanted(self, out, frames, *_):
        out[:] = 0
        filled = 0
        with self.lock:
            while self.waiting and filled < frames:
                head = self.waiting[0]
                n = min(len(head), frames - filled)
                out[filled : filled + n, 0] = head[:n]
                filled += n
                if n == len(head):
                    self.waiting.pop(0)
                else:
                    self.waiting[0] = head[n:]
            if not self.waiting:
                self.lock.notify_all()

    def play(self, samples):
        with self.lock:
            self.waiting.append(np.asarray(samples, np.int16))

    def flush(self):
        with self.lock:
            self.waiting.clear()
            self.lock.notify_all()

    def wait(self):
        """等放完。"""
        with self.lock:
            left = sum(len(x) for x in self.waiting) / self.rate
            self.lock.wait_for(lambda: not self.waiting, timeout=left + 5)

    def close(self):
        self.stream.close()


def chime(rate, *notes):
    """提示音：每个音 90 毫秒。"""
    t = np.arange(int(rate * 0.09)) / rate
    fade = np.minimum(1, np.minimum(t, t[::-1]) / 0.01)
    parts = [np.sin(2 * np.pi * f * t) * fade * 6000 for f in notes]
    return np.concatenate(parts).astype(np.int16)


HEARD, FAILED = (880, 1320), (440, 330)
