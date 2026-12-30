"""Run both arms from the unchanged ordinary marks. Work through one target at a time."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import match
import prepare
from match import VIEWS

METHODS = ("q", "half", "linear", "mirror", "early", "late")
TIMES = tuple("time_"+k for k in METHODS)
FLOW = ("t wday directions trains trials unique duplicate crowded visible gaps".split()
        + list(TIMES) + ["time_drift", "time_flat"])
GAPS = ("t w keep wP wA wM wB wN p a b n at_q offset drift flat".split()
        + list(METHODS) + "reverse clear below power side fourth clip".split())
TWINS = ("t a b donors w wP wA wM wB wN at_nearest at_median "
         "nearest median off_nearest off_median").split()
TABLES = {"flow": FLOW, "gaps": GAPS, "twins": TWINS}


def write(path, fields, rows):
    with path.open("w", encoding="ascii", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def budget(w, offers, total):
    group = offers.get(w, [])
    kept = match.unique(group)
    return kept, Counter(directions=1, trains=total, trials=len(group), unique=len(kept))


def worth_inspecting(probe, pred, v, marks):
    hits = {k: probe.score(c, v) for k, c in pred.items()}
    none = all(not np.any(abs(marks-pred[k]) <= 64) for k in METHODS[:4])
    _, offset, power, side, fourth, clip = hits["q"]
    return dict(**{k: val[0] for k, val in hits.items()}, at_q=pred["q"], offset=offset,
                reverse=probe.score(pred["q"], -v)[0], clear=int(none),
                below=probe.below(pred["q"]), power=power, side=side, fourth=fourth, clip=clip)


def analyze(out, t, lookup, audio, caches):
    from probe import Probe
    times, unit, vec, _ = match.marks(out, t)
    offers, pool = match.candidates(t, times, unit, lookup)
    used, probe = set(), None
    flow, gaps, twins = defaultdict(Counter), [], []
    for w, nt in lookup[-1].items():
        if not match.eligible(t, w):
            continue
        day = VIEWS[w]["date"]
        same = day == VIEWS[t]["date"]
        members, counts = budget(w, offers, nt)
        for seq, f, m in members:
            p, a, b, n = f
            key = same, a, b
            first = key not in used
            used.add(key)
            label = "crowded" if m < 0 else "visible" if m else "gaps"
            counts[label if first else "duplicate"] += 1
            if m < 0 or (m > 0 and not first):
                continue
            drift, flat = match.screen(seq, f)
            pred = match.predict(seq, f)
            if m:
                for k in METHODS:
                    counts["time_"+k] += int(abs(pred[k]-m) <= 64)
                if abs(pred["q"]-m) <= 64:
                    counts["time_drift"] += drift
                    counts["time_flat"] += flat
                continue
            if probe is None:
                r = VIEWS[t]
                probe = Probe(prepare.read(r, caches, audio), int(r["origin"]))
            i, j = times.searchsorted([a, b])
            v = (vec[i]+vec[j])/2
            row = dict(zip(GAPS[:12], (t, w, int(first), *seq, *f), strict=True))
            gaps.append(dict(row, drift=drift, flat=flat,
                             **worth_inspecting(probe, pred, v, times)))
            donors = pool[f, VIEWS[w]["device"]]
            if first and same and donors:
                other, train, near, vote = match.alternatives(f, donors)
                x, y = probe.score(near, v), probe.score(vote, v)
                twins.append(dict(zip(TWINS, (t, a, b, len(donors), other, *train, near, vote,
                                              x[0], y[0], x[1], y[1]), strict=True)))
        flow[day].update(counts)
    totals = [dict(t=t, wday=d, **{k:c[k] for k in FLOW[2:]}) for d, c in sorted(flow.items())]
    return dict(flow=totals, gaps=gaps, twins=twins)


def parent_data(base):
    main = base / "across-the-gap"
    by_window, gaps = defaultdict(Counter), {}
    for r in prepare.rows(main / "counts.csv"):
        t = "B%03d" % int(r["pair"]) + r["target"]
        by_window[t].update({k:int(r[k]) for k in FLOW[3:-2] if k in r})
    for r in prepare.rows(main / "gaps.csv"):
        t = "B%03d" % int(r["pair"]) + r["target"]
        gaps[t, int(r["a"]), int(r["b"])] = r
    for group in ("", "supplement"):
        p = base / "third-buoy" / group
        ids = {r["date"]:r["window"] for r in VIEWS.values()
               if r["source"] == "S09" and bool(group) == (r["prior"] == "4664+1469")}
        for r in prepare.rows(p / "pairs.csv"):
            t = ids[r["date"]] + r["target"]
            by_window[t].update({k:int(r[k]) for k in FLOW[3:-2] if k in r})
        for r in prepare.rows(p / "gaps.csv"):
            if r["keep"] == "1":
                t = ids[r["date"]] + r["target"]
                gaps[t, int(r["a"]), int(r["b"])] = r
    assert len(gaps) == 1439 + 41 + 12
    return by_window, gaps


def verify_parents(base, results):
    counts, gaps = parent_data(base)
    for r in results["flow"]:
        if VIEWS[r["t"]]["date"] == r["wday"]:
            exp = counts.pop(r["t"])
            for key in FLOW[3:-2]:
                assert int(r[key]) == exp[key], (r["t"], key, r[key], exp[key])
    for g in results["gaps"]:
        if int(g["keep"]) and VIEWS[g["t"]]["date"] == VIEWS[g["w"]]["date"]:
            ref = gaps.pop((g["t"], int(g["a"]), int(g["b"])))
            for key in tuple(GAPS[3:14]) + METHODS + ("below", "reverse"):
                assert int(g[key]) == int(ref[key]), (g["t"], key, g[key], ref[key])
    assert not counts and not gaps
    print("All 313 simultaneous flow and timing checks and 1492 gap records agree.")


def run(out, caches):
    base = prepare.stage(out)
    audio, _ = prepare.parents(base)
    results = {k: [] for k in TABLES}
    for site in "BN":
        lookup = match.index(out, site)
        for j, t in enumerate(lookup[-1], 1):
            results_t = analyze(out, t, lookup, audio, caches)
            for name in TABLES:
                results[name].extend(results_t[name])
            if j%16 == 0:
                print(site, j, "targets complete", flush=True)
    verify_parents(base, results)
    for name, fields in TABLES.items():
        write(out / (name+".csv"), fields, results[name])


if __name__ == "__main__":
    run(*prepare.options(sys.argv))
