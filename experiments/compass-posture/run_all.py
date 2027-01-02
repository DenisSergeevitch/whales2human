"""Run the three heading-dependent studies of plan.md under six repair modes.

Usage, from the repository root:

    python -I experiments/compass-posture/run_all.py "$D" [--only NAME]

$D is a local directory outside the checkout holding, as the programs expect:

    S01/retag.csv          the S19A retagged table (T-1938)
    retagged/codas.csv     the same file under the name intervening.py pins
    retag.csv              the same file (T-103 placebo)
    S06/sw*prh10.mat       the 13 sensor files of the three studies

Each run goes through tools/s06.py, which repairs the S06 records in memory
according to S06_REPAIR and S06_COMPASS; no program file and no input file is
changed. Outputs, with stderr, are written to experiments/compass-posture/
outputs/ as NAME-MODE.txt. Exit codes are recorded in the same files.
Nothing here writes an absolute path: $D comes from the command line.
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "outputs"

# name -> (program, arguments with {D} for the inputs directory)
COMMANDS = {
    "caller-own-turn-dev": (
        "experiments/caller_own_turn.py",
        ["--retag", "{D}/S01/retag.csv", "--tags", "{D}/S06", "--dev"],
    ),
    "intervening-early": (
        "experiments/intervening.py",
        ["{D}", "--panel", "early", "--details"],
    ),
    "intervening-later": (
        "experiments/intervening.py",
        ["{D}", "--panel", "later", "--details"],
    ),
    "turn-reversal-placebo": (
        "experiments/turn-reversal-placebo/score.py",
        ["{D}/retag.csv", "{D}/S06"],
    ),
}

# mode -> (S06_REPAIR, S06_COMPASS or None)
MODES = {
    "published": ("none", None),
    "compass-acc": ("compass", "acc"),
    "compass-mag": ("compass", "mag"),
    "posture": ("posture", None),
    "both-acc": ("compass,posture", "acc"),
    "both-mag": ("compass,posture", "mag"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--only", action="append", choices=sorted(COMMANDS),
                    help="run only this command (repeatable)")
    ap.add_argument("--timeout", type=int, default=3600,
                    help="seconds per run (default 3600)")
    args = ap.parse_args()
    data = args.inputs.resolve()
    names = args.only or sorted(COMMANDS)
    OUT.mkdir(exist_ok=True)
    for name in names:
        program, arg_list = COMMANDS[name]
        prog_args = [a.replace("{D}", data.as_posix()) for a in arg_list]
        for mode, (repair, blame) in MODES.items():
            env = dict(os.environ, S06_REPAIR=repair)
            if blame:
                env["S06_COMPASS"] = blame
            else:
                env.pop("S06_COMPASS", None)
            dest = OUT / f"{name}-{mode}.txt"
            t0 = time.time()
            print(f"== {name} [{mode}] -> {dest.name}", flush=True)
            try:
                proc = subprocess.run(
                    [sys.executable, "-I", "tools/s06.py", "run", program, *prog_args],
                    cwd=ROOT, env=env, capture_output=True, text=True,
                    timeout=args.timeout, encoding="utf-8", errors="replace",
                )
                code, out, err = proc.returncode, proc.stdout, proc.stderr
            except subprocess.TimeoutExpired:
                code, out, err = "timeout", "", f"killed after {args.timeout} s"
            secs = time.time() - t0
            dest.write_text(
                f"# {name} [{mode}] S06_REPAIR={repair}"
                + (f" S06_COMPASS={blame}" if blame else "")
                + f"\n# exit {code}, {secs:.1f} s\n\n## stdout\n{out}"
                + f"\n## stderr\n{err}\n",
                encoding="utf-8",
            )
            print(f"   exit {code} in {secs:.1f} s", flush=True)


if __name__ == "__main__":
    main()