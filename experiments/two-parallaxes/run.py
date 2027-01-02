"""Replay from included measurements, plus optional author summaries, FLAC or Lean."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
E = ROOT / "evidence"


def verify_manifest():
    pairs = [row.split("  ", 1) for row in (ROOT / "SHA256SUMS").read_text().splitlines()]
    if not pairs or len({row[1] for row in pairs}) != len(pairs):
        raise ValueError("Empty or duplicate digest list")
    for expected, name in pairs:
        path = (ROOT / name).resolve()
        if (
            not path.is_relative_to(ROOT)
            or hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected
        ):
            raise ValueError("Digest mismatch " + name)
    print("Verified", len(pairs), "files", flush=True)


def run(args):
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify_manifest()
    checkout = ROOT.parents[1] if ROOT.parent.name == "experiments" else ROOT
    if Path(tempfile.gettempdir()).resolve().is_relative_to(checkout):
        raise ValueError("Set TMPDIR outside the checkout")
    with tempfile.TemporaryDirectory(prefix="Blake audit ") as directory:
        work = Path(directory)

        def call(script, *params, evidence=None, packages=False):
            task = subprocess.run(
                [
                    sys.executable,
                    "-IB" if packages else "-ISB",
                    str(ROOT / script),
                    *map(str, params),
                ],
                capture_output=True,
                cwd=work,
                text=True,
                timeout=300,
            )
            if task.returncode or (task.stderr and script != "test_blake.py"):
                raise ValueError(script + "\n" + task.stdout + task.stderr)
            if evidence and task.stdout != (E / evidence).read_text():
                raise ValueError("Output changed: " + evidence + "\n" + task.stdout)
            if script == "test_blake.py":
                if "Ran 21 tests" not in task.stderr or not task.stderr.strip().endswith("OK"):
                    raise ValueError(task.stderr)
            print(script, "OK", flush=True)
            return task.stdout

        call("geometry.py", evidence="geo.txt")
        call(
            "certificate.py", ROOT / "lags.csv", work / "directions.csv", evidence="certificate.log"
        )
        assert (work / "directions.csv").read_text() == (E / "directions.csv").read_text()
        call("witness.py", evidence="witness.log")
        print(call("parallax.py", evidence="parallax.log").strip())
        print(call("delays.py", evidence="delays.txt").strip())
        call("test_blake.py")
        if args.experiments:
            parent = args.experiments / "two-clocks"
            call("summary.py", parent, evidence="summary.txt")
        if args.audio:
            folder = work / "fresh measurement"
            folder.mkdir()
            opts = [args.replay] if args.replay else []
            out = call("audio_check.py", args.experiments, args.audio, folder, *opts, packages=True)
            print(out.strip())
            assert (folder / "lags.csv").read_text() == (ROOT / "lags.csv").read_text()
            rows = json.loads((folder / "measured.json").read_text())
            with (E / "inputs.csv").open(newline="") as f:
                inventory = list(csv.DictReader(f))
            assert len(inventory) == len(rows) == 8
            for a, b in zip(
                inventory,
                sorted(rows, key=lambda z: (z["case"], z["station"], z["role"])),
                strict=True,
            ):
                assert b["case"] == int(a["case"]) and b["station"] == int(a["station"])
                assert a["peak"] == b["role"] and int(a["repick_shift"]) == b["shift"]
                assert b["tick"] - 3200 == int(a["start_inclusive"])
                assert b["tick"] + 3200 == int(a["stop_exclusive"])
                assert a["file_sha256"] == b["digest"]
            if args.replay:
                call(
                    "sensitivity.py", parent, args.replay, packages=True, evidence="sensitivity.log"
                )
        if args.three:
            print(call("three.py", args.three, evidence="three.log").strip())
        if args.lean:
            print(call("check_lean.py", args.lean).strip())
        print(
            "PASS. Full clock calculation and 21 tests.",
            "Original audio" if args.audio else "Bundled measurements",
            "and Lean." if args.lean else "(Lean not rerun).",
        )


def loc(x):
    return Path(x).expanduser().resolve(strict=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiments", type=loc, help="experiments/ from pinned T-4535")
    parser.add_argument("--audio", type=loc, help="directory containing the four original FLACs")
    parser.add_argument(
        "--replay", type=loc, help="full T-4535 run directory for calibration tests"
    )
    parser.add_argument("--three", type=loc, help="T-4935 result.txt at c37c354")
    parser.add_argument("--lean", type=loc, help="Lean 4.33.1 SDK bin directory")
    args = parser.parse_args()
    if (args.replay and not args.audio) or (args.audio and not args.experiments):
        parser.error("--replay needs --audio, which needs --experiments")
    run(args)
