"""The ships of gulf/ours that no test of a turning recorder has used, as stretches of three minutes. The measure is ship_drift.py of T-3175, unchanged.

    python3 new_ships.py OUT.csv     writes the stretches and prints how many there are, nothing of their rates
    python3 new_ships.py planted     each passage gets a turn put in on purpose. How much of it comes back? Prints nothing of the real rates"""
import contextlib
import csv
import gzip
import io
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "newcomer-course"))
import ship_drift as D                                                                     # noqa: E402

GULF = HERE.parent / "whale-minutes" / "gulf"
HEAD = ["recorder", "recording", "ship", "from_s", "left_over", "by_wrong_place"]


def recordings(folder):
    return {(r["recorder"], r["recording"]) for r in csv.DictReader(gzip.open(folder / "ships-heard.csv.gz", "rt"))}


def stretches(turn=lambda recording: 0.0):
    """turn: degrees a minute put into the heard bearing of a recording"""
    used, rows = recordings(GULF / "all"), []
    for name, P in sorted(D.passages(GULF / "ours").items()):
        P = [(*p[:3], p[3] + turn(p[1]) * (p[2] - p[2].mean()) / 60, *p[4:]) for p in P]
        with contextlib.redirect_stdout(io.StringIO()):
            rows += [r for r in D.table(P, name)[3] if r[:2] not in used]
    return rows


def planted():
    before = {r[:4]: r[4] for r in stretches() if r[5] < 0.2}
    for rate in (0.5, 1.0, 1.5):
        x, y, kept = [], [], 0
        for seed in range(3):
            rng = np.random.default_rng(seed)
            sign = {k: rng.choice([-1, 1]) for k in sorted({k[1] for k in before})}
            after = {r[:4]: r[4] for r in stretches(lambda recording: rate * sign.get(recording, 1)) if r[5] < 0.2}
            both = before.keys() & after.keys()
            kept += len(both)
            x += [rate * sign[k[1]] for k in both]
            y += [after[k] - before[k] for k in both]
        x, y = np.array(x), np.array(y)
        print(f"{rate} degrees a minute put in, 3 times: {x @ y / (x @ x):.2f} of it comes back, {kept / 3 / len(before):.0%} of the stretches kept", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "planted":
        sys.exit(planted())
    rows = stretches()
    with open(sys.argv[1], "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([HEAD, *rows])
    good = {(r[0], r[1], r[2], r[3]) for r in rows if r[5] < 0.2}
    for name in [*sorted({k[0] for k in good}), "all six"]:
        some = {k for k in good if name in (k[0], "all six")}
        line = [f"{name:12s} {len(some):3d} stretches in {len({k[:3] for k in some}):2d} passages"]
        for lag in (180, 360):
            two = [k for k in some if (*k[:3], k[3] + lag) in some]
            line.append(f"{lag} s apart {len(two):2d} pairs in {len({k[:3] for k in two}):2d}, days {len({(k[0], k[1][:8]) for k in two}):2d}")
        print(" | ".join(line))
