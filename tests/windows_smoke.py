"""Run with python tests/windows_smoke.py build/ke.exe on Windows 10 or later."""

import ctypes as ct
from ctypes.wintypes import DWORD, HANDLE
import msvcrt
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time


console = ct.WinDLL("kernel32", use_last_error=True)


def check(result):
    if not result:
        raise ct.WinError(ct.get_last_error())


def mode(handle):
    flags = DWORD()
    check(console.GetConsoleMode(handle, ct.byref(flags)))
    return flags.value


def screen(handle):
    # CONSOLE_SCREEN_BUFFER_INFO starts with the buffer's dimensions. Read
    # the visible rows starting at the top of the current window.
    info = ct.create_string_buffer(22)
    check(console.GetConsoleScreenBufferInfo(handle, info))
    width, _, _, _, _, _, top, _, bottom = struct.unpack_from("<9H", info)
    size = width * (bottom - top + 1)
    chars = ct.create_unicode_buffer(size)
    read = DWORD()
    check(console.ReadConsoleOutputCharacterW(handle, chars, size, top << 16, ct.byref(read)))
    return chars[: read.value]


def type_keys(handle, text):
    records = bytearray()
    # KEY_EVENT_RECORD uses UTF-16 code units. Include key-up events, a real
    # right-arrow key and Ctrl combinations alongside text and a surrogate pair.
    for (code,) in struct.iter_unpack("<H", text.encode("utf-16-le")):
        held = 8 if code in (3, 14, 19, 25) else 0
        vk = code + 64 if held else {13: 13, 27: 27, 0: 39}.get(code, 0)
        for down in (1, 0):
            records.extend(struct.pack("<H2xIHHHHI", 1, down, 1, vk, 0, code, held))
    written = DWORD()
    check(console.WriteConsoleInputW(handle, bytes(records), len(records) // 20, ct.byref(written)))
    assert written.value * 20 == len(records)


def exercise(binary, folder):
    # This must be the private console created below, never the user's shell.
    if console.GetConsoleProcessList((DWORD * 2)(), 2) != 1:
        raise RuntimeError("expected an isolated console")
    path = folder / "notes with spaces.txt"
    path.write_bytes(b"seed\r\n")
    env = dict(os.environ, HOME=str(folder), USERPROFILE=str(folder), XDG_CONFIG_HOME=str(folder))
    with open("CONIN$", "rb", buffering=0) as source, open("CONOUT$", "wb", buffering=0) as target:
        stdin = HANDLE(msvcrt.get_osfhandle(source.fileno()))
        stdout = HANDLE(msvcrt.get_osfhandle(target.fileno()))
        before = mode(stdin), mode(stdout)
        child = subprocess.Popen(
            [binary, path.name], stdin=source, stdout=target, stderr=target, cwd=folder, env=env
        )

        def wait_for(label, ready):
            limit = time.monotonic() + 8
            while not ready():
                if child.poll() is not None or time.monotonic() >= limit:
                    raise AssertionError(f"waiting for {label}, exit {child.returncode}, "
                                         f"screen: {screen(stdout).strip()[-300:]!r}")
                time.sleep(0.02)

        try:
            wait_for("first frame", lambda: "NORMAL" in screen(stdout))
            assert not mode(stdin) & 7, "processed, line or echo input still enabled"
            assert mode(stdout) & 4, "VT processing was not enabled"
            type_keys(stdin, "A se")
            wait_for("completion popup", lambda: "Ctrl-N/P" in screen(stdout))
            type_keys(stdin, "\x0e")
            wait_for("Ctrl-N", lambda: "> seed" in screen(stdout))
            type_keys(stdin, "\x19")
            wait_for("Ctrl-Y", lambda: "seed seed" in screen(stdout) and "Ctrl-N/P" not in screen(stdout))
            type_keys(stdin, "\x1bu")
            wait_for("completion undo", lambda: "Undone" in screen(stdout) and "seed seed" not in screen(stdout))
            type_keys(stdin, "0")
            type_keys(stdin, "i日本😀\rabc\0!")
            wait_for("inserted text", lambda: "abcs!eed" in screen(stdout))
            type_keys(stdin, "\x03")
            wait_for("Ctrl-C", lambda: "NORMAL" in screen(stdout))
            type_keys(stdin, "\x13")
            expected = "日本😀\r\nabcs!eed\r\n".encode()
            # Reading while the editor replaces the file can conflict with
            # the Windows sharing mode. Wait for the completed write first.
            wait_for("Ctrl-S save", lambda: "B written" in screen(stdout))
            assert path.read_bytes() == expected
            type_keys(stdin, "A?\x1b:wq\r")
            assert child.wait(timeout=8) == 0
            assert (mode(stdin), mode(stdout)) == before, "console modes were not restored"
            assert path.read_bytes() == expected[:-2] + b"?\r\n", path.read_bytes()
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        with tempfile.TemporaryDirectory() as directory:
            exercise(Path(sys.argv[2]).resolve(strict=True), Path(directory))
    else:
        startup = subprocess.STARTUPINFO()
        startup.dwFlags = subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = subprocess.SW_HIDE
        result = subprocess.run(
            [sys.executable, __file__, "--worker", sys.argv[1]],
            creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=startup,
            stdin=subprocess.DEVNULL, capture_output=True, timeout=35,
        )
        if result.returncode:
            sys.stderr.buffer.write(result.stderr)
            sys.exit(result.returncode)
        print("Windows console input, CRLF save and mode restoration passed")
