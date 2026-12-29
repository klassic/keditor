"""Run with python3 tests/pty_smoke.py build/ke on Linux, WSL or macOS."""

import fcntl
import os
from pathlib import Path
import pty
import select
import struct
import subprocess
import sys
import tempfile
import termios
import time


CSI = b"\x1b["


def check_restored(master, slave, before):
    after = termios.tcgetattr(slave)
    # XNU sets PENDIN when ICANON is re-enabled. It clears on the next
    # input. Check that transition and then compare the entire termios.
    if sys.platform == "darwin" and after != before:
        pending = before.copy()
        pending[3] |= termios.PENDIN
        assert after == pending, ("unexpected terminal settings", before, after)
        probe = b"ready\n"
        os.write(master, probe)
        assert select.select([slave], [], [], 2)[0], "restored terminal did not deliver a line"
        assert os.read(slave, 128) == probe
        after = termios.tcgetattr(slave)
    assert after == before, ("terminal settings were not restored", before, after)


def exercise(binary, path, save):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 16, 72, 0, 0))
    before = termios.tcgetattr(slave)
    env = {"TERM": "xterm-256color", "HOME": str(path.parent), "LANG": "C.UTF-8"}
    child = subprocess.Popen(
        [binary, path], stdin=slave, stdout=slave, stderr=slave, cwd=path.parent, env=env
    )
    output = bytearray()

    # Wait for an observable result of each operation. Keep draining the PTY
    # during writes and shutdown so a full screen redraw cannot block the child.
    def wait_for(label, ready):
        limit = time.monotonic() + 8
        while not ready():
            if select.select([master], [], [], 0.05)[0]:
                output.extend(os.read(master, 65536))
            elif child.poll() is not None and not ready():
                raise AssertionError(f"ke exited with {child.returncode} before {label}")
            if time.monotonic() > limit:
                raise AssertionError(f"timed out waiting for {label}")

    def keys(data, marker):
        start = len(output)
        os.write(master, data)
        wait_for(repr(marker), lambda: output.find(marker, start) >= 0)

    try:
        wait_for("first frame", lambda: b"NORMAL" in output and CSI + b"?25h" in output)
        assert CSI + b"?1049h" in output and CSI + b"?2004h" in output
        assert CSI + b"16;1H" in output
        raw = termios.tcgetattr(slave)
        assert not raw[0] & (termios.IXON | termios.ICRNL)
        assert not raw[3] & (termios.ICANON | termios.ECHO | termios.ISIG | termios.IEXTEN)
        keys(CSI + b"11~", b"QUICK HELP")  # F1 opens the guide.
        keys(b"q", b"NORMAL")
        keys(b"A se", b"Ctrl-N/P")
        keys(b"\x0e", b"> seed")  # Ctrl-N selects the first word.
        keys(b"\x19", b"seed seed")  # Ctrl-Y accepts the suggestion.
        keys(b"\x1b", b"NORMAL")
        keys(b"u", b"Undone")
        keys(b"0", b"1:1")
        keys(b"i", b"INSERT")
        if save:
            text = "日本😀\n  code".encode()
            keys(CSI + b"200~" + text + CSI + b"201~", b"codeseed")
            keys(CSI + b"C!", b"codes!eed")
            keys(b"\x03", b"NORMAL")  # Ctrl-C must reach ke, not kill it.
            os.write(master, b"\x13")  # Ctrl-S must save, not suspend output.
            expected = "日本😀\n  codes!eed\n".encode()
            wait_for("Ctrl-S save", lambda: path.read_bytes() == expected)
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 20, 48, 0, 0))
            keys(b"\x16", b"V-BLOCK")  # Ctrl-V must not quote the next key.
            wait_for("resized command row", lambda: CSI + b"20;1H" in output)
            keys(b"\x1b", b"NORMAL")
            keys(b"A?", b"eed?")
            keys(b"\x1b", b"NORMAL")
            keys(b":wq\r", CSI + b"?1049l")
            expected = expected[:-1] + b"?\n"
        else:
            keys(b"unsaved", b"unsavedseed")
            # Fast Esc followed by ':' arrives as a single Alt+: event.
            keys(b"\x1b:q!\r", CSI + b"?1049l")
            expected = b"seed\n"
        wait_for("exit", lambda: child.poll() is not None)
        assert child.returncode == 0, child.returncode
        assert CSI + b"?2004l" in output
        check_restored(master, slave, before)
        assert path.read_bytes() == expected, path.read_bytes()
    except Exception:
        print(f"Last output from ke: {output[-640:]!r}", file=sys.stderr)
        raise
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        os.close(slave)
        os.close(master)


if __name__ == "__main__":
    binary = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "notes with spaces.txt"
        for save in (True, False):
            path.write_bytes(b"seed\n")
            exercise(binary, path, save)
    print("PTY save, discard and terminal restoration passed")
