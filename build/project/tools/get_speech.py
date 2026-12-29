"""Downloads the free speech models for a server and checks them.

    python tools/get_speech.py --to models                       hears and speaks English (233 MB)
    python tools/get_speech.py --to models hear speak arabic     also understands spoken Arabic (208 MB more)
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from english_steps.speech.speech_pack import PARTS, SpeechPack  # noqa: E402


async def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--to", type=Path, required=True)
    a.add_argument("parts", nargs="*", choices=[*PARTS, []], help="hear, speak, arabic")
    args = a.parse_args()
    pack = SpeechPack(args.to)
    for pid in args.parts or ["hear", "speak"]:
        if pack.installed(pid):
            print(pid, "is already there")
            continue
        shown = [-10]

        def progress(done, total, pid=pid, shown=shown):
            pct = 100 * done // max(total, 1)
            if pct >= shown[0] + 10:
                shown[0] = pct
                print(pid, f"{pct}%", flush=True)
        await pack.download(pid, progress)
        print(pid, "ready")


if __name__ == "__main__":
    asyncio.run(main())
