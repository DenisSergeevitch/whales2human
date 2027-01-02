"""Post hoc overlap of fixed-tick positives and conditional return targets."""

from __future__ import annotations
import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay
import stability
import summary
import transfer

ROOT = Path(__file__).resolve().parent


def link_rows(clock, data, all_rows, clips):
    """Match in original sheet order, then assert roles AND recorded times."""
    listed = defaultdict(list)
    for row in all_rows:
        tag, clip = clips[row["line"]]
        listed[f"{tag}_Coda_{clip}"].append(row)
    keys = {}
    starts = defaultdict(dict)
    other = defaultdict(list)
    for sheet in clock.sheets(data):
        name = sheet["stem"]
        if name not in clock.LAST_TICK:
            continue
        for v, r in zip(sheet["rows"], listed[name], strict=True):
            stamps = v["times"]
            assert len(stamps) >= 2 and stamps == sorted(stamps)
            assert r["focal"] == v["focal"]
            base = 10000 * clips[r["line"]][1] * transfer.U
            rounded = [round(Fraction(repr(float(x))), 12) * transfer.U for x in stamps]
            assert [z - base for z in r["clicks"]] == rounded
            key = name, v["line"]
            assert r["line"] not in keys
            keys[r["line"]] = key
            if r["focal"] == 1:
                starts[name][key] = stamps[0]
            elif r["complete"]:
                other[name].extend(stamps)
    assert len(starts) == 17
    return keys, starts, other


def run(bench, data, fit):
    sys.path.insert(0, str(bench / "experiments" / "early-arrival"))
    import clock

    cu, may, oc = transfer.load_forecast(bench, data)
    groups, own, clips = cu.cohorts(may, oc, data)
    old = groups["S19A"][4]
    model = transfer.Estimate(
        tuple(b - a for a, b in zip(r["clicks"], r["clicks"][1:]))
        for c in old.values()
        for r in c["group"]
        if r["focal"] == 0 and r["complete"]
    )
    assert model.count == 2341
    g = groups["S04"]
    mapping, starts, other = link_rows(clock, data, g[0], clips)
    waits = [w for w in g[2] if w["line"] in mapping]
    subset = (*g[:2], waits, *g[3:])
    x, te, _ = transfer.make(subset, own, oc, {None: model}, None)
    scores = stability.compare(x, te, fit["all"]["weights"])
    events = defaultdict(set)
    for w in waits:
        if w["event"]:
            assert clips[w["line"]] == clips[w["target"]]
            events[w["date"]].add(mapping[w["target"]])
    ticks = clock.table(data, "may", labels_only=True)
    fixed = defaultdict(dict)
    counts = defaultdict(int)
    for idx, day, name, y in zip(
        ticks["idx"], ticks["day"], ticks["name"], ticks["y"], strict=True
    ):
        t = Fraction(int(idx), 5)
        inside = [k for k, v in starts[name].items() if t <= v < t + Fraction(1, 5)]
        assert bool(inside) == bool(y)
        counts[str(day)] += int(y)
        for k in inside:
            assert k not in fixed[day]
            fixed[day][k] = t
    out = {}
    for day in transfer.DAYS:
        issued = fixed[day]
        shared = events[day] & issued.keys()
        extra = []
        with_a = 0
        for key in shared:
            name, _ = key
            lo = issued[key] - Fraction(1, 50)
            hi = starts[name][key]
            extra.append(float(1000 * (hi - lo)))
            with_a += any(lo <= x < hi for x in other[name])
        assert scores[day]["n"] == len(events[day])
        out[day] = dict(
            conditional=scores[day],
            positive_ticks=counts[day],
            distinct_marked_starts=len(issued),
            shared=len(shared),
            rank_only=len(events[day] - issued.keys()),
            tick_only=len(issued.keys() - events[day]),
            extra_A_click=with_a,
            extra_history_ms=[min(extra), median(extra), max(extra)],
        )
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inputs", type=Path, required=True)
    ap.add_argument("--fit", type=Path, required=True)
    ap.add_argument("--repo", type=Path, default=ROOT.parents[1])
    args = ap.parse_args()
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        replay.install_inputs(args.inputs.resolve(), work / "data", False)
        replay.versioned_files(args.repo.resolve(), work, False)
        out = run(work / "bench", work / "data", json.loads(args.fit.read_text()))
    summary.compare(out, json.loads((ROOT / "alignment.json").read_text()))
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
