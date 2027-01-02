"""Check #1498 dump locators, rebuild the prior-issue join and refit by least squares."""

import argparse
import csv
import hashlib
import math
from decimal import Decimal
from pathlib import Path
import runpy

import numpy as np


def primary(issued, source):
    # Keep the original eligibility, section assignments and other history fields.
    # Reconstruct both openings and decision times from the source lines.
    for r in issued:
        a, prev = source[r["cue"]], source[r["history"][0]]
        assert prev["Tag"] == a["Tag"] and prev["REC"] == a["REC"]
        assert Decimal(prev["Focal"]) == 0 and Decimal(prev["Whale"]) == r["key"][3]
        gaps = [Decimal(row[k]) for row in (a, prev) for k in ("ICI1", "ICI2")]
        r["logs"] = list(map(math.log, gaps))
        np.testing.assert_allclose(r["logs"], r["x"][:4], rtol=0, atol=1e-12)
        assert Decimal(prev["TsTo"]) + sum(gaps[2:]) < Decimal(a["TsTo"])
        r["time"] = Decimal(a["TsTo"]) + sum(gaps[:2]) + Decimal(".100")
        if r["target"] is not None:
            target = source[r["next"]]
            assert (target["Tag"], target["REC"]) == (a["Tag"], a["REC"])
            assert (Decimal(target["Whale"]) == 1) == bool(r["target"])

    assert len({r["cue"] for r in issued}) == len(issued) == 486
    assert sum(r["target"] is not None for r in issued) == 349
    for r in issued:
        if r["target"] is None:
            continue
        # Search all issued rows independently, including unresolved outcomes.
        candidates = [q for q in issued if q["key"] == r["key"] and q["time"] < r["time"]]
        if candidates:
            q = max(candidates, key=lambda p: p["time"])
            elapsed = float(r["time"] - q["time"])
            x = r["logs"] + r["x"][4:] + q["logs"] + [math.log1p(elapsed)]
            varies = any(k["repeat"] != r["repeat"] for k in issued if k["key"] == r["key"])
            yield r["day"], r["target"], varies, x + [r["repeat"], q["repeat"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("dump", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    path = Path(__file__).resolve().parents[1] / "bout_opening_repeat_check.py"
    digest = "134d7abcd3533e937d2e29b075419dff03d3c112d7757ef7ae778d220a228da2"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    check = runpy.run_path(str(path))
    issued, _ = check["verify"](args.retag, args.dump)
    with args.retag.open(encoding="utf-8-sig", newline="") as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    days, y, varies, x = map(np.asarray, zip(*primary(issued, source)))
    models = [x[:, :-2], x[:, :-1], np.delete(x, -2, axis=1), x]
    losses, misses, support = [], np.zeros(4, dtype=int), 0
    refits = []
    print("date rows B | Brier: history current earlier both")
    for day in sorted(set(days)):
        test = days == day
        assert len(set(y[~test])) == 2
        support += len(set(x[test, -1])) == len(set(y[test])) == 2
        pred = np.column_stack([check["irls"](m[~test], y[~test], days[~test], m[test])
                                for m in models])
        misses += ((pred >= .5) != y[test, None]).sum(axis=0)
        losses.append(np.mean((pred - y[test, None]) ** 2, axis=0))
        print(day, sum(test), sum(y[test]), *(f"{v:.9f}" for v in losses[-1]))
        # Same 156 evaluation rows, different training samples (steps 2 and 3).
        if any(test & varies):
            held = test & varies
            rivals = [np.column_stack((x[:, :17], z)) for z in (x[:, -2], x[:, -1])]
            contrasts = []
            for train in (~test & varies, ~test):
                errors = [np.mean((check["irls"](m[train], y[train], days[train], m[held])
                                   - y[held]) ** 2) for m in rivals]
                contrasts.append(errors[0] - errors[1])
            refits.append(contrasts)
    print("total", len(y), sum(y), *(f"{v:.9f}" for v in np.mean(losses, axis=0)))
    print("dates with both earlier indicators and both outcomes", support)
    print("misses", *misses)
    print("refitting on same test rows", sum(varies), *(f"{v:+.9f}" for v in np.mean(refits, 0)))


if __name__ == "__main__":
    main()
