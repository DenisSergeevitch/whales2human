"""Run from a clean checkout. All recordings, row tables and checks stay local."""

import argparse
import csv
import json
import subprocess
import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import ceiling
import forecast
import may
import omissions
import pilot
import roster

STUDY = roster.STUDY


def pins(root, manifest):
    for row in (STUDY / manifest).read_text().splitlines():
        expected, name = row.split()
        if sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError("unexpected input " + name)


def private_tables(c, p, out):
    with (out / "states.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", "population", "arrive", "cover", "drop7", *roster.KEYS])
        for i in range(len(c.x)):
            w.writerow(
                [
                    c.date[i],
                    c.panels[i],
                    c.first[i],
                    c.last[i],
                    int(c.clip[i] == "sw143a_Coda_7"),
                    *c.x[i],
                ]
            )
    with (out / "calendar.csv").open("w", newline="") as f:
        csv.writer(f).writerows(zip(c.points, c.lengths))
    for j, name in enumerate(forecast.NAMES):
        np.ascontiguousarray(p[j], dtype="<i4").tofile(out / (name + ".bin"))


def compact_scores(values):
    """Group-level quantities, retaining all dates and all prespecified controls."""
    return {
        day: {
            "n": row["n"],
            "W": row["events"],
            "activity_gain": row["brier"][0] - row["brier"][1],
            "shape_gain": row["brier"][3] - row["brier"][4],
        }
        for day, row in values.items()
    }


def decimals(value):
    if isinstance(value, dict):
        return {k: decimals(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [decimals(v) for v in value]
    if isinstance(value, float):
        return round(value, 9)
    return value


def replay(data, out, reuse):
    pins(roster.ROOT, "readers.sha256")
    pins(data, "inputs.sha256")
    out.mkdir(mode=0o700)
    private = out / "private"
    private.mkdir(mode=0o700)
    (private / "retagged.csv").symlink_to(data / roster.CSV)
    raw = roster.inputs(data)
    cal, counts, w = forecast.calendar(raw)
    print("Rebuilding decisions and checking the second reader", flush=True)
    roster_check = audit.check(private, data, cal, w)
    if reuse:
        (private / "candidates-private.csv").symlink_to(reuse)
    else:
        subprocess.run(
            [
                sys.executable,
                "-IB",
                roster.ROOT / "experiments/early-arrival/pool.py",
                data,
                private,
            ],
            check=True,
        )
    print("Fitting each earlier-date training state", flush=True)
    p, repeat = forecast.predict(cal)
    private_tables(cal, p, private)
    weights = json.loads((STUDY / "witnesses.json").read_text())
    result = dict(
        roster=counts,
        crosscheck=roster_check,
        pilot=pilot.check(private, weights["pilot"]),
        calendar=len(cal.points),
        models=[*forecast.NAMES, "previous_C"],
        two_seconds=forecast.fixed(cal, 2),
        three_seconds=forecast.fixed(cal, 3),
        timing_pass=ceiling.joint_interval(cal, p),
    )
    two = result["two_seconds"]
    result["two_pass"] = {
        d: bool(
            v["brier"][3] - v["brier"][4] >= 0.005
            and v["log"][4] < v["log"][3]
            and v["brier"][4] < min(v["brier"][2], v["brier"][5])
        )
        for d, v in two.items()
        if d in forecast.POP
    }
    result["omit_train_and_test"] = {
        d: compact_scores(forecast.fixed(cal, 3, d)) for d in roster.TEST
    }
    result["attribution"] = {
        k: dict(
            removed=x["removed"], two=compact_scores(x["two"]), three=compact_scores(x["three"])
        )
        for k, x in audit.ambiguity(private, data, raw).items()
    }
    print("Certifying the horizon and blend bounds", flush=True)
    result["shape"] = {
        s: ceiling.shape_pair(cal, p, weights[s], s == "optimistic")
        for s in ("covered", "optimistic")
    }
    result["base"] = ceiling.ensemble(cal, p, weights["base"])
    original = cal.panels
    other = p.copy()
    other[:, cal.date == forecast.SAME] = repeat
    filtered = replace(cal, panels=np.where(np.array(cal.clip) == forecast.CLIP, -1, original))
    result["clean"] = ceiling.ensemble(filtered, other, weights["clean"])
    print("Checking the 75 evaluation-only deletions", flush=True)
    rules = json.loads((STUDY / "omission-witnesses.json").read_text())
    result["omissions"] = omissions.audit(cal, p, rules, private, weights["base"][0])
    print("Rebuilding the May streams after insertions and role changes", flush=True)
    result["audio"] = audit.sound(raw, data)
    result["may"] = may.audit(raw, cal, p, private)
    pins(roster.ROOT, "readers.sha256")
    pins(data, "inputs.sha256")
    return decimals(result)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument(
        "--pool", type=Path, help="Reuse a previous hash-checked candidates-private.csv"
    )
    args = cli.parse_args()
    if not __debug__:
        cli.error("do not use -O")
    data, out = args.data.resolve(), args.out.resolve()
    for root in (roster.ROOT, data):
        if out == root or root in out.parents:
            cli.error("choose a fresh output directory outside the checkout and inputs")
    if out.exists():
        cli.error("output must be new")
    result = replay(data, out, args.pool.resolve() if args.pool else None)
    fname = out / "results.json"
    fname.write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print("Wrote", fname.name)
    expected = STUDY / "expected.json"
    if expected.exists():
        if result != json.loads(expected.read_text()):
            raise ValueError("replay differs, compare results.json to expected.json")
        print("All published results match")


if __name__ == "__main__":
    main()
