"""Recount the decision from the small outputs alone. No audio required."""
from collections import Counter
import csv
from datetime import date
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paths

BASE = ("q", "half", "linear", "mirror")
KEYS = BASE + ("early", "late", "reverse")


def load(folder, name):
    with (folder / (name+".csv")).open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def totals(rows, fields):
    return [sum(int(r[k]) for r in rows) for k in fields]


def key(r):
    return r["date"], r["target"], int(r["a"]), int(r["b"])


def gains(v):
    return (v[..., 1] - v[..., 2:5].max(axis=-1))*100 / v[..., 0]


def interval(rows, days):
    v = np.array([[len(a), *totals(a, BASE)] for d in days
                  for a in [[r for r in rows if r["date"] == d]]])
    delta = np.diff([date.fromisoformat(d).toordinal() for d in days])
    blocks = np.stack([part.sum(0) for part in np.split(v, np.where(delta > 1)[0]+1)])
    for a in (v, blocks):
        ids = np.random.default_rng(4624).integers(len(a), size=(20000, len(a)))
        sims = a[ids].sum(axis=1)
        keep = sims[:, 0] > 0
        limits = np.quantile(gains(sims[keep]), [.025, .975]) if keep.any() else []
        print(len(a), "groups", np.round(limits, 3), "empty draws", (~keep).sum())


def separate(r):
    return abs(int(r["at_q"]) - int(r["at_half"])) > 128


def show(name, rows, measures=BASE):
    v = np.array([len(rows), *totals(rows, measures)])
    diff = gains(v) if len(rows) else float("nan")
    print(name, *v, round(diff, 3))
    return diff


def compare(rows, days, measures):
    print("group n", *measures, "gain_pp")
    for day in days:
        show(day, [r for r in rows if r["date"] == day], measures)
    gain = show("pooled", rows, measures)
    for alt in BASE[1:]:
        diffs = Counter(int(r["q"])-int(r[alt]) for r in rows)
        print(alt, "wins ties losses", diffs[1], diffs[0], diffs[-1])
    disjoint = [r for r in rows if separate(r)]
    distant = show("disjoint", disjoint, measures)
    deleted = [show("omit "+day, [r for r in rows if r["date"] != day]) for day in days]
    interval(rows, days)
    return gain, len(disjoint), distant > 0 and all(g > 0 for g in deleted)


def verdict(enough, passes):
    return "inconclusive" if not enough else ("supported" if passes else "failed")


def pairs(counts, views, days):
    for k in ("anchors", "trains", "trials", "unique", "minus5", "plus5", "kept_minus5",
              "kept_plus5", "duplicate", "crowded", "visible", "gaps"):
        print(k, totals(counts, [k])[0])
    seen = totals(counts, ["seen_"+k for k in KEYS])
    visible = totals(counts, ["visible"])[0]
    print("visible hits", seen, "timing", totals(counts, ["time_"+k for k in KEYS[:-1]]))
    gaps = [r for r in views if int(r["keep"])]
    assert len(set(map(key, gaps))) == len(gaps) == totals(counts, ["gaps"])[0]
    gain, n, robust = compare(gaps, days, KEYS)
    targets = [[r for r in gaps if r["target"] == d] for d in "ABC"]
    by_target = [show(t, a, KEYS) for t, a in zip("ABC", targets)]
    show("all views", views, KEYS)
    show("clear", [r for r in gaps if int(r["clear"])], KEYS)
    show("below", [r for r in gaps if int(r["below"])], KEYS)
    print("shifted short veto", *totals(gaps, ("shifted", "short", "veto")))
    show("survive", [r for r in gaps if int(r["short"])+int(r["shifted"]) == 0], KEYS)
    order = sorted(gaps, key=lambda r: (r["date"], r["target"], int(r["at_q"])))
    overlap = set()
    for a, b in zip(order, order[1:]):
        if key(a)[:2] == key(b)[:2] and int(b["at_q"])-int(a["at_q"]) <= 128:
            overlap.update((key(a), key(b)))
    show("isolated", [r for r in gaps if key(r) not in overlap], KEYS)
    files = len({(r["date"], r["witness"], r["target"]) for r in gaps})
    active = len({r["date"] for r in gaps})
    print("file directions", files, "active dates", active)
    enough = (len(gaps) >= 40 and files >= 10 and active >= 5 and n >= 10 and
              min(map(len, targets)) >= 10 and visible >= 40 and seen[0]*10 >= visible*7)
    hits = totals(gaps, KEYS)
    passes = (gain >= 5 and robust and min(by_target) > 0 and
              (hits[0]-max(hits[-3:]))*10 >= len(gaps))
    print("transfer", verdict(enough, passes))
    return gaps

def third(counts, matches, gaps, days, geometry):
    fields = "gaps trials unique minus5 plus5 missing ambiguous zero single crowded".split()
    print("D", *fields)
    print("all", *totals(counts, fields))
    for d in days:
        print(d, *totals([r for r in counts if r["date"] == d], fields))
    by_key = {key(m): m for m in matches}
    assert len(matches) == len(gaps) == len(by_key)
    all_times, passed = [], []
    phys = {}
    tracks = paths.positions() if geometry else None
    for g in gaps:
        m = by_key[key(g)]
        if geometry:
            phys[key(g)] = paths.excess(tracks, g, m)
        if m["state"] != "single":
            continue
        t = int(m["r"])
        agree = {k: int(abs(int(g["at_"+k])-t) <= 64) for k in BASE}
        peak = abs(int(g["at_q"])+int(g["offset"])-t) <= 64
        row = dict(g, **agree, m=m["m"], peak=int(peak), both=int(peak and agree["q"]))
        all_times.append(row)
        if int(g["q"]):
            passed.append(row)
    measures = BASE + ("peak", "both")
    show("all D singles", all_times, measures)
    gain, n, robust = compare(passed, days, measures)
    once = {}
    for r in sorted(passed, key=key):
        once.setdefault((r["date"], r["m"]), r)
    show("one use of D", list(once.values()), measures)
    print("D states among q hits", Counter(by_key[key(g)]["state"] for g in gaps if int(g["q"])))
    links, minus, plus = totals(counts, ("unique", "minus5", "plus5"))
    enough = (len(passed) >= 20 and len({r["date"] for r in passed}) >= 4 and
              n >= 5 and links > 2*max(minus, plus))
    passes = gain >= 10 and robust and 2*min(totals(passed, ("q", "both"))) > len(passed)
    print("third buoy", verdict(enough, passes))
    if geometry:
        for k in ("pair", "triple", "peak", "three_peaks"):
            v = np.array([p[k] for p in phys.values() if k in p])
            print(k, len(v), "above 0,20 m", (v > 0).sum(), (v > 20).sum())
        show("feasible flanks", [g for g in gaps if phys[key(g)]["pair"] <= 20], KEYS)
        show("feasible triples", [r for r in passed if max(phys[key(r)].values()) <= 20],
             measures)


def main(folder, mode):
    counts = load(folder, "pairs")
    days = sorted({r["date"] for r in counts})
    assert len(counts) == 6*len(days)
    gaps = pairs(counts, load(folder, "gaps"), days)
    if mode != "pairs":
        third(load(folder, "third"), load(folder, "matches"), gaps, days, mode != "supplement")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE,
         sys.argv[2] if len(sys.argv) > 2 else "main")
