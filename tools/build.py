"""Build keditor (ke) and its example plugins. Python is only needed for this helper."""
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
KLASSIC = os.getenv("KLASSIC", "klassic")
BUILD = ROOT / "build"
PACKAGES = sorted(p for p in (ROOT / "plugins").glob("*/*.kplugin") if p.stem == p.parent.name)
SUPPORT = sorted((ROOT / "src").glob("format_*.kl"))


def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def host():
    os_name = {"win32": "windows", "darwin": "macos", "linux": "linux"}[sys.platform]
    return os_name + ("-aarch64" if platform.machine().lower() in ("arm64", "aarch64") else "-x86_64")


def package(target, programs):
    files = [(ROOT / f, f) for f in (
        "README.md", "NOTICE", "examples/ke.conf", "examples/timetable.kl",
        "plugins/hygiene.kplugin", "plugins/transform.kplugin", "plugins/README.md",
        "plugins/hygiene.kl", "plugins/transform.kl", "src/plugin_api.kl",
        "docs/visual.png", "docs/plugin.png", "docs/split.png", "docs/help.png",
        "docs/completion.png", "docs/symbols.png", "docs/formats.png", "plugins/FORMATS.md",
    )] + programs
    for manifest in PACKAGES:
        ext = "md" if manifest.stem == "markdown" else manifest.stem
        for item in (manifest, manifest.with_name("main.kl"), manifest.with_name(f"example.{ext}")):
            if item.is_file():
                files.append((item, item.relative_to(ROOT).as_posix()))
    files.extend((item, item.relative_to(ROOT).as_posix()) for item in SUPPORT)
    if target.startswith("windows"):
        output = BUILD / f"ke-{target}.zip"
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as bundle:
            for file, name in files:
                bundle.write(file, "ke/" + name)
    else:
        output = BUILD / f"ke-{target}.tar.gz"
        with tarfile.open(output, "w:gz") as bundle:
            for file, name in files:
                info = bundle.gettarinfo(str(file), "ke/" + name)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mode = 0o755 if (file, name) in programs else 0o644
                with file.open("rb") as data:
                    bundle.addfile(info, data)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="run native unit, plugin, CLI and terminal tests")
    parser.add_argument("--package", action="store_true", help="write a portable archive in build/")
    parser.add_argument("--target", choices=["windows-x86_64", "linux-x86_64", "linux-aarch64", "macos-aarch64"])
    args = parser.parse_args()
    target = args.target or host()
    if args.test and target != host():
        parser.error("--test runs on the host only")
    ext = ".exe" if target.startswith("windows") else ""
    compiler = [KLASSIC, "--deny-warnings", "--target", target]
    dest = ROOT if target == host() else BUILD / target
    (dest / "build").mkdir(parents=True, exist_ok=True)
    (dest / "plugins").mkdir(exist_ok=True)
    binary = dest / "build" / ("ke" + ext)
    run(*compiler, "build", "src/main.kl", "-o", binary)
    programs = [(binary, binary.name)]
    for name in ("transform", "hygiene"):
        plugin = dest / "plugins" / (name + ext)
        run(*compiler, "build", f"plugins/{name}.kl", "-o", plugin)
        programs.append((plugin, "plugins/" + plugin.name))
    for manifest in PACKAGES:
        folder = manifest.parent.relative_to(ROOT)
        program = json.loads(manifest.read_text(encoding="utf-8"))["program"]
        if not program:
            continue
        if program != "run":
            raise ValueError(f"Expected a local run binary in {manifest}")
        plugin = dest / folder / (program + ext)
        plugin.parent.mkdir(parents=True, exist_ok=True)
        run(*compiler, "build", folder / "main.kl", "-o", plugin)
        programs.append((plugin, plugin.relative_to(dest).as_posix()))
    if args.test:
        run(KLASSIC, "fmt", "--check", "src", "plugins", "examples", "tests")
        run(KLASSIC, "--deny-warnings", "test", "src")
        suite = BUILD / ("plugin_test" + ext)
        run(*compiler, "build", "tests/plugin_test.kl", "-o", suite)
        run(suite, "--run")
        run(sys.executable, "tests/editor_cli.py", binary)
        run(sys.executable, "tests/formats_cli.py", binary)
        run(sys.executable, "tests/windows_smoke.py" if os.name == "nt" else "tests/pty_smoke.py", binary)
    if args.package:
        package(target, programs)


if __name__ == "__main__":
    main()
