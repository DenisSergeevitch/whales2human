"""Replay all three tests on external inputs, comparing stdout with the reports."""
import difflib
from pathlib import Path
import subprocess
import sys


def main(cian, dominica, azores):
    for directory, tasks in [(cian, ["audio", "check_audio", "brackets"]),
                             (dominica, ["tags", "check_tags", "before", "check_before",
                                         "support", "check_support"]),
                             (azores, ["azores", "check_azores"]), (None, ["weight"])]:
        for name in tasks:
            path = Path(__file__).with_name(name+".py")
            args = [sys.executable, "-I", "-B", "-X", "utf8", str(path)]
            if directory is not None:
                args.append(directory)
            actual = subprocess.check_output(args, encoding="utf-8").splitlines()
            expected = path.with_suffix(".txt").read_text(encoding="utf-8").splitlines()
            if actual != expected:
                print(*difflib.unified_diff(expected, actual, lineterm=""), sep="\n")
                raise SystemExit(f"{name} differs")
            print(f"{name} matches", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Supply CIAN_DIR DOMINICA_DIR AZORES_DIR")
    main(*sys.argv[1:])
