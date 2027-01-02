"""Which files does a program open? python3 opened.py PROGRAM [arguments]     in the root of a checkout, prints them after the program ends

Used to find the programs that read a list of line numbers, and those that never read the coda tables. Files of Python itself are left out.
It starts the program without a sandbox: see the CAUTION of shared_click.py. A program that starts other programs hides what those open."""
import os
import runpy
import sys
from pathlib import Path

seen = {}


def hook(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes)) and not ("w" in str(args[1]) or "a" in str(args[1])):
        seen[os.path.abspath(os.fsdecode(args[0]))] = 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.argv = sys.argv[1:]
    sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
    sys.addaudithook(hook)
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        for f in seen:
            if not f.startswith((sys.prefix, sys.base_prefix, "/dev/")) and not f.endswith((".py", ".pyc")):
                print("opened", os.path.relpath(f), file=sys.stderr)
