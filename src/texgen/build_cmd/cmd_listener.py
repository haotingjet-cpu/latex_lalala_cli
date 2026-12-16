# This file is made by Gemini
import os
import signal
import subprocess
import sys
import threading
import time
from contextlib import contextmanager

if sys.platform == "win32":
    import msvcrt
else:
    import select
    import termios
    import tty


class KeyListener:
    @staticmethod
    def help_word():
        return "按 [q] 停止編譯、監聽"

    def __enter__(self):
        if sys.platform != "win32":
            self.fd = sys.stdin.fileno()
            self.old_settings = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if sys.platform != "win32":
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)

    def get_key(self) -> str | None:
        if sys.platform == "win32":
            assert sys.platform == "win32"
            if msvcrt.kbhit():
                return msvcrt.getch().decode("utf-8", errors="ignore")
        else:
            dr, _, _ = select.select([sys.stdin], [], [], 0)
            if dr:
                return sys.stdin.read(1)
        return None


class AbortContext:
    def __init__(self) -> None:
        self.aborted: bool = False
        self.process: subprocess.Popen | None = None

    def register(self, process: subprocess.Popen) -> None:
        self.process = process

    def cancel(self) -> None:
        self.aborted = True
        if self.process and self.process.poll() is None:
            print("已強制停止程序")
            if sys.platform == "win32":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(self.process.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=True,
                )
            else:
                try:
                    os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
                except ProcessLookupError:
                    pass


@contextmanager
def abort_on_key(target_key: str = "q"):
    ctx = AbortContext()
    stop_listening = threading.Event()

    def _listen_loop():
        with KeyListener() as listener:
            while not stop_listening.is_set():
                key = listener.get_key()
                if key and key.lower() == target_key.lower():
                    ctx.cancel()
                    break
                time.sleep(0.05)

    listener_thread = threading.Thread(target=_listen_loop, daemon=True)
    listener_thread.start()

    try:
        yield ctx
    finally:
        stop_listening.set()
        listener_thread.join(timeout=1)
