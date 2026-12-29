"""Builds EnglishStepByStep-Setup.exe from the files that the website gives to installed programs. GitHub runs it: see .github/workflows/installer.yml.

    python build/make.py https://ADDRESS-OF-THE-WEBSITE FOLDER [other address to download from, for tests]

The website's list is signed. A file that is not in the list, or that differs from it, stops the build.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
SITE, WORK = sys.argv[1].rstrip("/"), Path(sys.argv[2]).resolve()
FROM = sys.argv[3].rstrip("/") if len(sys.argv) > 3 else SITE
KEY = "281bd78f37797cf3d88bdba087b2faa240a7c353734fe4369e77dcec311a8314"
FLET = "https://github.com/flet-dev/flet/releases/download/v1.2.0/flet-windows.zip"
FLET_SUM = "813c2c88170a94df3b042caa6ce9f3dd11ab06abdc8354edef3a078a250ef8b4"
PYTHON = "cpython-3.12.13-windows-x86_64-none"
NAME = re.compile(r"(?:english_steps/(?:[\w.+ -]+/)*[\w.+ -]+|main_desktop\.py)")


def get(url: str, most: int = 400_000_000) -> bytes:
    for turn in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"user-agent": "installer build"}), timeout=120) as r:
                return r.read(most)
        except OSError:
            if turn == 3:
                raise
    return b""


def run(*what) -> None:
    print("+", *what, flush=True)
    subprocess.run([str(x) for x in what], check=True, cwd=WORK / "project")


def main() -> None:
    project = WORK / "project"
    project.mkdir(parents=True)
    raw = get(f"{FROM}/updates/update.json")
    signed = json.loads(raw)
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(KEY)).verify(bytes.fromhex(signed["signature"]), signed["release"].encode())
    release = json.loads(signed["release"])
    print("version", release["version"], "build", release["build"], len(release["files"]), "files", flush=True)

    def fetch(f: dict) -> None:
        if not NAME.fullmatch(f["path"]) or ".." in f["path"] or not re.fullmatch(r"[0-9a-f]{64}", f["sha256"]):
            raise SystemExit(f"a strange name in the list: {f['path']}")
        data = get(f"{FROM}/updates/files/{f['sha256']}")
        if len(data) != f["size"] or hashlib.sha256(data).hexdigest() != f["sha256"]:
            raise SystemExit(f"not the file of the list: {f['path']}")
        (project / f["path"]).parent.mkdir(parents=True, exist_ok=True)
        (project / f["path"]).write_bytes(data)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, release["files"]))
    shutil.copytree(HERE / "project", project, dirs_exist_ok=True)
    (project / "release").mkdir(exist_ok=True)
    (project / "release/update.json").write_bytes(raw)

    flet = get(FLET)
    if hashlib.sha256(flet).hexdigest() != FLET_SUM:
        raise SystemExit("flet-windows.zip has changed")
    (WORK / "flet.zip").write_bytes(flet)
    with zipfile.ZipFile(WORK / "flet.zip") as z:
        z.extractall(WORK / "view")
    view = next((WORK / "view").rglob("flet.exe")).parent
    run(sys.executable, "-m", "uv", "python", "install", PYTHON, "--install-dir", WORK / "python", "--no-bin")
    run(sys.executable, "-m", "pip", "download", "-q", "--platform", "win_amd64", "--only-binary=:all:", "--python-version", "3.12", "-d", WORK / "wheels", "-r", project / "requirements-windows.txt", "-c", HERE / "versions.txt")
    run(sys.executable, "tools/get_speech.py", "--to", WORK / "models", "hear", "speak")
    run(sys.executable, "tools/build_windows.py", "--python", WORK / "python" / PYTHON, "--view", view, "--wheels", WORK / "wheels", "--out", WORK / "dist", "--server-url", SITE, "--with-speech", WORK / "models")
    setup = WORK / "dist" / "EnglishStepByStep-Setup.exe"
    (WORK / "dist" / f"EnglishStepByStep-Setup-{release['version']}.exe").rename(setup)
    (WORK / "version.txt").write_text(release["version"], encoding="utf-8")
    print(setup.name, f"{setup.stat().st_size / 1e6:.0f} MB", hashlib.sha256(setup.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
