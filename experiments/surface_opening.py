"""Wearer's own fast opening at the surface and how soon it leaves (frozen plan).

Implements experiments/surface-opening-plan.md. Anchors, outcome, baseline,
fit and score are imported unchanged from surface_chorus.py (T-514); only the
cue is new: the anchor coda's own first-to-fifth click span < 0.5 s.

    python3 -I experiments/surface_opening.py "$D" [--shifts 1000]

$D holds S01/retag.csv (S19A, SHA-256 checked) and the S06 files listed in
experiments/lead-runs/motion.tsv. Standard library only.
"""
import argparse
import csv
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # -I implies -P: add this folder for the sibling module
import surface_chorus as sc  # noqa: E402

sc.S19A = ("S01/retag.csv", sc.S19A[1])  # same file and hash, local name
CUT = 0.5
SEED = 20261222


def openings(root):
    """S19A file line -> first-to-fifth click span (s), or None."""
    text = sc.verified(root / sc.S19A[0], sc.S19A[1]).decode("utf-8-sig")
    out = {}
    for n, r in enumerate(csv.DictReader(text.splitlines()), start=2):
        try:
            k = int(float(r["nClicks"]))
            gaps = [float(r[f"ICI{i}"]) for i in range(1, 5)]
        except (ValueError, TypeError):
            out[n] = None
            continue
        ok = k >= 5 and all(math.isfinite(g) and g > 0 for g in gaps)
        out[n] = sum(gaps) if ok else None
    return out


def date_of(tag):
    return sc.DEV.get(tag) or sc.LATER[tag]


def by_date(rows):
    g = {}
    for a in rows:
        g.setdefault(date_of(a["tag"]), []).append(a)
    return g


def later_scores(later, b0, b1, cue):
    res = {}
    for date, test in sorted(by_date(later).items()):
        res[date] = (sc.score(test, b0, None), sc.score(test, b1, cue), b1[-1])
    return res


def mean_gain(res):
    return sum(m0 - m1 for m0, m1, _ in res.values()) / len(res)


def show_later(label, later, b0, b1, cue):
    res = later_scores(later, b0, b1, cue)
    print(f"\n{label}")
    print("date        anchors  F=1  intervals  M0 MAE    M1 MAE    gain")
    for date, (m0, m1, _) in res.items():
        rows = [a for a in later if date_of(a["tag"]) == date]
        print(f"{date}  {len(rows):7d}  {sum(a['F'] == 1 for a in rows):3d}  "
              f"{len({a['interval'] for a in rows}):9d}  {m0:.6f}  {m1:.6f}  {m0 - m1:+.6f}")
    if res:
        print(f"date mean gain G = {mean_gain(res):+.6f}; M1 better on "
              f"{sum(m0 > m1 for m0, m1, _ in res.values())}/{len(res)} dates")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path)
    ap.add_argument("--shifts", type=int, default=1000)
    args = ap.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(HERE.parent):
        ap.error("keep inputs outside the repository")
    span = openings(root)
    calls = sc.load_calls(root)
    rows = []
    print("tag     date        T-514 anchors  with 5-click opening  F=1  intervals")
    for tag in list(sc.DEV) + list(sc.LATER):
        _, fs, depth, pitch = sc.sensors(root, tag)
        tally = dict.fromkeys(["focal", "no sensor", "deeper than 10 m", "no earlier 30 m dive",
                               "no departure (censored)", "eligible"], 0)
        got = sc.anchors(tag, sc.Track(fs, depth, pitch), calls[tag], tally)
        kept = []
        for a in got:
            s = span.get(a["line"])
            if s is None:
                continue
            a["span"], a["F"], a["lspan"] = s, float(s < CUT), math.log(s)
            kept.append(a)
        rows += kept
        print(f"{tag}  {date_of(tag)}  {len(got):13d}  {len(kept):20d}  "
              f"{sum(a['F'] == 1 for a in kept):3d}  {len({a['interval'] for a in kept}):9d}")
    dev = [a for a in rows if a["tag"] in sc.DEV]
    later = [a for a in rows if a["tag"] in sc.LATER]
    for name, g in (("development", dev), ("later", later)):
        print(f"{name}: {len(g)} anchors, F=1 {sum(a['F'] == 1 for a in g)}, "
              f"{len({a['interval'] for a in g})} surface intervals, "
              f"{len(by_date(g))} dates")

    b0, b1 = sc.fit(dev, None), sc.fit(dev, "F")
    names = sc.NAMES + ["older_other", "F"]
    print("\nDevelopment fit M1:", ", ".join(f"{n}={b:+.4f}" for n, b in zip(names, b1)))
    res = show_later("PRIMARY: fit on development, scored once on later dates", later, b0, b1, "F")
    G = mean_gain(res) if res else float("nan")
    both = [d for d, g in by_date(later).items() if {a["F"] for a in g} == {0.0, 1.0}]
    wins = sum(res[d][0] > res[d][1] for d in both)

    rng = random.Random(SEED)
    tags = {}
    for a in later:
        tags.setdefault(a["tag"], []).append(a)
    for v in tags.values():
        v.sort(key=lambda a: a["t0"])
    saved = [a["F"] for a in later]
    hits = 0
    for _ in range(args.shifts):
        for v in tags.values():
            f = [a["F"] for a in sorted(v, key=lambda a: a["t0"])]
            if len(f) > 1:
                k = rng.randrange(1, len(f))
                f = f[k:] + f[:k]
            for a, x in zip(v, f):
                a["F"] = x
        hits += mean_gain(later_scores(later, b0, b1, "F")) >= G
        for a, x in zip(later, saved):
            a["F"] = x
    p = hits / args.shifts if args.shifts else float("nan")
    print(f"circular shift of F within later tags: {hits}/{args.shifts} draws with gain >= G, p = {p:.3f}")

    print("\nDECISION RULE")
    abstain = {
        ">= 3 later dates with both F values": len(both) >= 3,
        ">= 10 later surface intervals": len({a["interval"] for a in later}) >= 10,
        ">= 5 later anchors with F = 1": sum(a["F"] == 1 for a in later) >= 5,
        ">= 5 development anchors with F = 1": sum(a["F"] == 1 for a in dev) >= 5,
    }
    checks = {
        "G > 0": G > 0,
        f"M1 better on >= 2/3 of later dates with both F ({wins}/{len(both)})":
            bool(both) and wins * 3 >= 2 * len(both),
        "development F coefficient < 0": b1[-1] < 0,
        "shift p <= 0.05": p <= .05,
    }
    for k, v in list(abstain.items()) + list(checks.items()):
        print(f"  [{'x' if v else ' '}] {k}")
    if not all(abstain.values()):
        verdict = "INCONCLUSIVE (abstain)"
    elif all(checks.values()):
        verdict = "SUPPORTED (exploratory sensitivity on reused dates, not held)"
    else:
        verdict = "FAILED"
    print("VERDICT:", verdict)

    print("\nSECONDARY (not used for the verdict)")
    sc.show("Leave one development date out, M1 = M0 + F", sc.lodo(dev, "F"))
    sdev = [a for a in dev if not a["screen"]]
    slat = [a for a in later if not a["screen"]]
    print(f"\nMovement screen keeps {len(sdev)}/{len(dev)} development and {len(slat)}/{len(later)} later anchors "
          f"(F=1: {sum(a['F'] == 1 for a in sdev)} and {sum(a['F'] == 1 for a in slat)})")
    if sdev and slat:
        show_later("Movement screen, development fit scored on later", slat, sc.fit(sdev, None), sc.fit(sdev, "F"), "F")
    c1 = sc.fit(dev, "lspan")
    show_later(f"Continuous log(span) cue (dev coefficient {c1[-1]:+.4f})", later, b0, c1, "lspan")

    print("\nFirst eligible anchor per surface interval: departure within 300 s")
    for name, g in (("development", dev), ("later", later)):
        first = {}
        for a in sorted(g, key=lambda a: a["t0"]):
            first.setdefault(a["interval"], a)
        tab = {(f, s): 0 for f in (1, 0) for s in (True, False)}
        for a in first.values():
            tab[(int(a["F"]), a["y"] <= 300)] += 1
        print(f"  {name}: fast {tab[(1, True)]}/{tab[(1, True)] + tab[(1, False)]} left within 300 s; "
              f"slower {tab[(0, True)]}/{tab[(0, True)] + tab[(0, False)]}")

    print("\nMean span and departure by date and F (all anchors)")
    for date, g in sorted(by_date(rows).items()):
        for f in (1.0, 0.0):
            h = [a for a in g if a["F"] == f]
            if h:
                ys = sorted(a["y"] for a in h)
                print(f"  {date} F={int(f)} n={len(h):3d} intervals={len({a['interval'] for a in h}):2d} "
                      f"median Y={ys[len(ys) // 2]:7.1f} s")

    print("\nEvery F = 1 anchor: tag S19A_line t0 span Y vspeed10 pitch5 screen interval_start")
    for a in rows:
        if a["F"] == 1:
            print(f"  {a['tag']} {a['line']} {a['t0']:.2f} {a['span']:.3f} {a['y']:.1f} "
                  f"{a['x'][3]:+.3f} {a['x'][4]:+.2f} {int(a['screen'])} {a['interval'][1]}")


if __name__ == "__main__":
    main()
