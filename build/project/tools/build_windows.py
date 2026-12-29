"""Builds the Windows package on Linux, macOS or Windows. Nothing has to be installed on the learner's computer.

    python tools/build_windows.py --python DIR --view DIR --wheels DIR --out dist [--server-url https://...] [--with-speech MODELS]

--python   an unpacked python-build-standalone release: cpython-3.12.x-x86_64-pc-windows-msvc-install_only
--view     the unpacked flet-windows.zip of the same Flet version (contains flet.exe)
--wheels   made with: python -m pip download --platform win_amd64 --only-binary=:all: --python-version 3.12 -d DIR -r requirements-windows.txt
makensis (NSIS 3) makes the two .exe files. See docs/OPERATOR_GUIDE_AR.md.
"""
from __future__ import annotations

import argparse
import compileall
import json
import py_compile
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from english_steps import __version__  # noqa: E402
from english_steps import update as up  # noqa: E402
from english_steps.config import APP_NAME_EN  # noqa: E402

START = '''import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("ESS_DATA_DIR") or Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "EnglishStepByStep") / "updates"


def newest() -> Path:
    """The update that is ready, unless it is older than this copy or has failed to start twice."""
    try:
        now = json.loads((DATA / "current.json").read_text("utf-8"))
        own = json.loads((HERE / "english_steps" / "build.json").read_text("utf-8"))
        folder, tries = DATA / str(int(now["build"])), int(now.get("tries", 0))
        if now["build"] <= own["build"] or now["base"] != own["base"] or now.get("bad") or not (folder / "main_desktop.py").exists():
            return HERE
        bad = tries >= 2
        (DATA / "current.json").write_text(json.dumps({**now, "tries": tries + 1, **({"bad": True} if bad else {})}), "utf-8")
        return HERE if bad else folder
    except (OSError, ValueError, KeyError, TypeError):
        return HERE


os.environ["ESS_HOME"] = str(HERE)
sys.path.insert(0, str(newest()))
sys.path.append(str(HERE.parent / "runtime" / "Lib" / "site-packages"))
import main_desktop  # noqa: E402

main_desktop.main()
'''
DROP = ("tcl", "include", "libs", "Scripts", "BUILD", "python", "Lib/test", "Lib/idlelib", "Lib/tkinter", "Lib/turtledemo", "Lib/ensurepip", "Lib/lib2to3", "Lib/pydoc_data",
        "Lib/site-packages/pip", "DLLs/tcl86t.dll", "DLLs/tk86t.dll", "DLLs/_tkinter.pyd", "DLLs/_testcapi.pyd")


def remove(p: Path) -> None:
    shutil.rmtree(p) if p.is_dir() else p.unlink(missing_ok=True)


def main() -> None:
    a = argparse.ArgumentParser()
    for n in ("python", "view", "wheels"):
        a.add_argument(f"--{n}", type=Path, required=True)
    a.add_argument("--out", type=Path, default=ROOT / "dist")
    a.add_argument("--server-url", default="", help="the operator's website: sign-in, sync, online AI and updates")
    a.add_argument("--update-url", default="", help="only if updates come from another place than the website")
    a.add_argument("--with-speech", type=Path)
    args = a.parse_args()
    if any(u and not u.startswith("https://") for u in (args.server_url, args.update_url)):
        sys.exit("the addresses must start with https://")
    try:
        rel = up.read_release((ROOT / "release/update.json").read_bytes(), bytes.fromhex(up.KEY_FILE.read_text(encoding="utf-8")))
    except (OSError, up.UpdateError):
        sys.exit("run tools/release.py first")
    if rel["files"] != up.listing(ROOT):
        sys.exit("something has changed since the last release: run tools/release.py again")
    if not (args.view / "flet.exe").exists() or not (args.python / "pythonw.exe").exists():
        sys.exit("--view needs flet.exe and --python needs pythonw.exe")
    if not list((ROOT / "english_steps/content/audio").glob("*.zip")):
        sys.exit("the recorded lines are missing: run tools/build_audio.py first")

    top = args.out / "EnglishStepByStep"
    remove(top) if top.exists() else None
    app, rt = top / "app", top / "runtime"
    shutil.copytree(args.python, rt, ignore_dangling_symlinks=True)
    for d in DROP:
        remove(rt / d) if (rt / d).exists() else None
    site = rt / "Lib" / "site-packages"
    site.mkdir(exist_ok=True)
    for w in sorted(args.wheels.glob("*.whl")):
        with zipfile.ZipFile(w) as z:
            for n in z.namelist():
                name = n.split("/", 2)
                if n.endswith("/"):
                    continue
                if name[0].endswith(".data"):
                    if name[1] not in ("purelib", "platlib"):
                        continue
                    target = site / name[2]
                else:
                    target = site / n
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(n))
    shutil.copy2(args.view / "msvcp140.dll", rt / "msvcp140.dll")      # so a clean Windows needs no Visual C++ installer
    shutil.copytree(ROOT / "english_steps", app / "english_steps", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "api.py"))
    shutil.copy2(ROOT / "main_desktop.py", app / "main_desktop.py")
    (app / "start.py").write_text(START, encoding="utf-8")
    shutil.copytree(args.view, app / "view")
    shutil.copy2(ROOT / "packaging/app.ico", app / "app.ico")
    if args.server_url or args.update_url:
        (app / "operator.json").write_text(json.dumps({"server_url": args.server_url, "update_url": args.update_url}), encoding="utf-8")
    if args.with_speech:
        for d in args.with_speech.iterdir():
            if d.is_dir() and ("parakeet" in d.name or "supertonic" in d.name):          # English in, English out; Arabic recognition is an extra download
                shutil.copytree(d, app / "speech" / d.name, ignore=shutil.ignore_patterns("test_wavs"))
    shutil.copytree(ROOT / "licences", top / "licences")
    shutil.copy2(ROOT / "docs/LEARNER_GUIDE_AR.txt", top / "Read me first - اقرأني أولا.txt")
    for d in (app, site, rt / "Lib"):
        compileall.compile_dir(d, quiet=2, workers=0, invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH, stripdir=str(top))

    ico, common = ROOT / "packaging/app.ico", [f"-DAPPNAME={APP_NAME_EN}", f"-DVERSION={__version__}", "-V2", "-INPUTCHARSET", "UTF8"]
    subprocess.run(["makensis", *common, f"-DICO={ico}", f"-DOUT={(top / 'EnglishStepByStep.exe').resolve()}", str(ROOT / "packaging/launcher.nsi")], check=True)
    setup, portable = args.out / f"EnglishStepByStep-Setup-{__version__}.exe", args.out / f"EnglishStepByStep-Portable-{__version__}.zip"
    subprocess.run(["makensis", *common, f"-DICO={ico}", f"-DSRC={top.resolve()}", f"-DOUT={setup.resolve()}", str(ROOT / "packaging/installer.nsi")], check=True)
    portable.unlink(missing_ok=True)
    with zipfile.ZipFile(portable, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(top.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(args.out), compress_type=zipfile.ZIP_STORED if f.suffix in (".zip", ".mp3", ".png", ".webp") else None)
    for f in (setup, portable):
        print(f.name, f"{f.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
