"""Check published results without writing into either checkout or observations."""

from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import math
import os
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ORDER = [
    ("run", "initial"),
    ("movement", "movement"),
    ("kinematic", "kinematic"),
    ("stress", "stress"),
    ("parameters", "parameters"),
    ("leverage", "leverage"),
    ("certificate", "certificate"),
    ("dense", "dense"),
    ("deletions", "deletions"),
    ("enumerate_bad", "enumeration"),
    ("transfer", "transfer"),
    ("forecast", "forecast"),
    ("rivals", "rivals"),
    ("budget", "budget"),
    ("order", "order"),
    ("public", "public"),
    ("deadlines", "deadlines"),
    ("verify_sweep", "verify-sweep"),
    ("oracle_check", "oracle-check"),
    ("compare", "comparison"),
]


def verify(actual, expected, context):
    if type(actual) is not type(expected):
        raise ValueError(context + " type")
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError(context + " fields")
        for k in expected:
            verify(actual[k], expected[k], context + "/" + k)
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(context + " length")
        for k, (v, e) in enumerate(zip(actual, expected, strict=True)):
            verify(v, e, context + "/" + str(k))
    elif isinstance(expected, float):
        if not math.isfinite(actual) or abs(actual - expected) > 2e-9:
            raise ValueError(context + " numeric mismatch")
    elif actual != expected:
        raise ValueError(context + " value")


def replay(root, binaries=None):
    if not __debug__:
        raise ValueError("use ordinary Python without -O")
    if root.is_relative_to(HERE.parents[1]):
        raise ValueError("original data must be outside the checkout")
    for line in (HERE.parent / "pressure-time.sha256").read_text().splitlines():
        sha, name = line.split()
        with (root / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                raise ValueError("version mismatch " + name)
    print("S429C and S160W fingerprints match.", flush=True)
    with TemporaryDirectory(prefix="Clock replay ") as tmp:
        env = {
            "HOME": tmp,
            "TMPDIR": tmp,
            "PATH": os.defpath,
            "LC_ALL": os.environ.get("LC_ALL", "C"),
            "OMP_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "VECLIB_MAXIMUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
        }

        def checked(file, *args):
            t = time.monotonic()
            result = subprocess.run(
                [sys.executable, "-IB", str(HERE / (file + ".py")), *map(str, args)],
                cwd=tmp,
                capture_output=True,
                text=True,
                env=env,
                timeout=1200,
            )
            if result.returncode != 0:
                raise RuntimeError(file + " failed\n" + result.stderr[-1800:])
            if "RuntimeWarning" in result.stderr:
                raise ValueError(file + " emitted a numerical warning")
            print(file, "ran", round(time.monotonic() - t, 2), "s", flush=True)
            return result.stdout

        print(checked("offline").strip(), flush=True)
        print(checked("lean_data").strip(), flush=True)
        if binaries:
            print(checked("lean_check", binaries).strip(), flush=True)
        expected = HERE / "expected"
        files = {f.stem for f in expected.glob("*.json")}
        if files != {k for _, k in ORDER if k not in ("public", "comparison")} | {"independent"}:
            raise ValueError("result manifest")
        for cmd, target in ORDER:
            obj = json.loads(checked(cmd, root))
            if target == "comparison":
                if (
                    obj["eligibility_features_and_outcomes"] != 2503
                    or obj["paired_decisions_by_lag"] != [88, 88]
                    or not obj["match"]
                    or not 0 <= obj["max_abs_error"] < 1e-7
                ):
                    raise ValueError("independent check failed")
                print(
                    "independent.json matched by compare.py",
                    json.dumps(obj, sort_keys=True),
                    flush=True,
                )
                continue
            ref = (
                HERE / "order-certificate.json"
                if target == "public"
                else expected / (target + ".json")
            )
            verify(obj, json.loads(ref.read_text()), target)
            print(ref.name, "matched", flush=True)
        print(
            "Complete. All", len(files), "summaries and anonymous certificate verified.", flush=True
        )


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("replay.py EXTERNAL_INPUTS [LEAN_BIN]")
    replay(*(Path(p).resolve() for p in sys.argv[1:]))
