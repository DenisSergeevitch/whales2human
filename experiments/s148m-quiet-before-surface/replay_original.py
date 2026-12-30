"""Replay the original units error from the frozen pre-correction Git revision."""

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ORIGINAL = "b885ffe3086021fbfbf9842bf41c31600f7d5c0d"
EXPERIMENT = "experiments/s148m-quiet-before-surface"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("scratch", type=Path, help="existing private scratch directory")
    args = parser.parse_args()
    with TemporaryDirectory(dir=args.scratch) as folder:
        for name in ("score.py", "check.py"):
            target = Path(folder) / name
            blob = subprocess.check_output(["git", "show", f"{ORIGINAL}:{EXPERIMENT}/{name}"])
            target.write_bytes(blob)
        for name in ("score.py", "check.py"):
            subprocess.run([sys.executable, "-I", str(Path(folder) / name), str(args.input)], check=True)


if __name__ == "__main__":
    main()
