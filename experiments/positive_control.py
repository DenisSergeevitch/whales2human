"""Positive control for listener-response tests. Implements positive-control-plan.md. Standard library only.

    python3 -I experiments/positive_control.py "$D/S23/spermwhale_sonar_state_series.csv"
"""
import csv
import hashlib
import random
import sys
from collections import defaultdict
from pathlib import Path

SHA = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
EXPOSURES = ["SON 05", "MFAS", "LFAS", "LFAS-DS", "Killer whale sound PB"]
CONTROLS = ["Control approach", "Noise control PB"]


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected checksum")
    tags = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = int(round(float(r["sfromtot"]) / 60))
            tags[r["tagid"]][m] = {"buzz": r["buzz"] == "1", "state": r["state"], "exp": r["experiment"]}
    return tags


def tail(ps, k):
    dist = [1.0] + [0.0] * len(ps)
    for p in ps:
        for j in range(len(dist) - 1, 0, -1):
            dist[j] = dist[j] * (1 - p) + dist[j - 1] * p
        dist[0] *= 1 - p
    return sum(dist[k:])


def outcome(series, m, kind):
    """None if not eligible, else whether the outcome happened."""
    prev = [series.get(m - j) for j in range(1, 6)]
    nxt = [series.get(m + j) for j in range(10)]
    if any(x is None for x in prev + nxt) or not any(x["buzz"] for x in prev):
        return None  # the same foraging eligibility for both outcomes
    if kind == "stop":
        return not any(x["buzz"] for x in nxt)
    return any(x["state"] != nxt[0]["state"] for x in nxt[1:])


def analyse(tags, kind):
    cues = []
    for tag, s in tags.items():
        for m in sorted(s):
            lab = s[m]["exp"]
            if lab in EXPOSURES + CONTROLS and m - 1 in s and s[m - 1]["exp"] != lab:
                cues.append((tag, m, lab))
    cue_minutes = defaultdict(list)
    for tag, m, _ in cues:
        cue_minutes[tag].append(m)
    recs, abst = [], defaultdict(lambda: defaultdict(int))
    for tag, m, lab in cues:
        s = tags[tag]
        y = outcome(s, m, kind)
        if y is None:
            abst[lab]["not eligible"] += 1
            continue
        base = []
        for j in range(m - 120, m + 121):
            if j not in s or s[j]["exp"] != "Baseline" or any(abs(j - c) <= 10 for c in cue_minutes[tag]):
                continue
            b = outcome(s, j, kind)
            if b is not None:
                base.append(b)
        if len(base) < 10:
            abst[lab]["base<10"] += 1
            continue
        recs.append({"tag": tag, "m": m, "type": lab, "y": y, "p": sum(base) / len(base), "nb": len(base)})
    return cues, recs, abst


def score(recs):
    O = sum(r["y"] for r in recs)
    E = sum(r["p"] for r in recs)
    return O, E, (O / E if E else float("nan")), (tail([r["p"] for r in recs], O) if recs else float("nan"))


def passes(recs):
    O, E, ratio, p = score(recs)
    return bool(recs) and E > 0 and ratio >= 1.5 and p < 0.05


def report(tags, kind, title, calibrate):
    cues, recs, abst = analyse(tags, kind)
    print(f"\n{title}")
    for lab in EXPOSURES + CONTROLS:
        n = sum(1 for c in cues if c[2] == lab)
        sub = [r for r in recs if r["type"] == lab]
        O, E, ratio, p = score(sub)
        print(f"  {lab:22s} cues {n:2d}, eligible {len(sub):2d}, abstained {dict(abst[lab])}; O {O}, E {E:.2f}, O/E {ratio:.2f}, p {p:.4f}")
    exp = [r for r in recs if r["type"] in EXPOSURES]
    ctl = [r for r in recs if r["type"] in CONTROLS]
    for name, sub in (("Pooled exposures", exp), ("Pooled controls", ctl)):
        O, E, ratio, p = score(sub)
        print(f"  {name}: {len(sub)} cues on {len({r['tag'] for r in sub})} whales, O {O}, E {E:.2f}, O/E {ratio:.2f}, p {p:.4f}")
    verdict = "FAILS" if not passes(exp) else ("CONFOUNDED (controls also pass)" if passes(ctl) else "PASSES")
    print(f"  Verdict: {verdict}")
    print("  Cues: " + "; ".join(f"{r['tag']} min {r['m']} {r['type']} {'stop' if r['y'] else '-'} p {r['p']:.2f}" for r in recs))
    if calibrate and verdict == "PASSES":
        rng = random.Random(0)
        print("  Calibration (share of 2,000 resamples passing the same rule)")
        for n in (5, 10, 15, 20, 30):
            hits = sum(passes([rng.choice(exp) for _ in range(n)]) for _ in range(2000))
            print(f"    n = {n:2d}: {hits / 2000:.3f}")
    return verdict


def explore(tags):
    """Exploratory, added after the planned result: is the documented response present at all?"""
    print("\nEXPLORATORY (added after the planned result)")
    print("  Share of minutes with a buzz, per whale: Baseline vs exposure periods vs control periods")
    rows = []
    for tag, s in sorted(tags.items()):
        def share(labels):
            v = [x["buzz"] for x in s.values() if x["exp"] in labels]
            return (sum(v) / len(v), len(v)) if v else (None, 0)
        b, nb = share(["Baseline"])
        e, ne = share(EXPOSURES)
        c, nc = share(CONTROLS)
        rows.append((tag, b, e, c))
        fmt = lambda x, n: f"{x:.3f} ({n} min)" if x is not None else "-"
        print(f"  {tag}: baseline {fmt(b, nb)}, exposure {fmt(e, ne)}, control {fmt(c, nc)}")
    both = [(b, e) for _, b, e, _ in rows if b is not None and e is not None]
    lower = sum(e < b for b, e in both)
    print(f"  Whales with a lower buzz share during exposure than at baseline: {lower}/{len(both)}; "
          f"sign test one-sided p {sum(__import__('math').comb(len(both), k) for k in range(lower, len(both) + 1)) / 2 ** len(both):.4f}")


def relaxed(tags):
    """Exploratory: buzz in the previous 10 min; base rate from every Baseline minute of the same tag."""
    def out(s, m):
        prev = [s.get(m - j) for j in range(1, 11)]
        nxt = [s.get(m + j) for j in range(10)]
        if any(x is None for x in prev + nxt) or not any(x["buzz"] for x in prev):
            return None
        return not any(x["buzz"] for x in nxt)
    recs = []
    for tag, s in tags.items():
        base = [b for j in s if s[j]["exp"] == "Baseline" for b in [out(s, j)] if b is not None]
        for m in sorted(s):
            lab = s[m]["exp"]
            if lab in EXPOSURES + CONTROLS and m - 1 in s and s[m - 1]["exp"] != lab:
                y = out(s, m)
                if y is not None and len(base) >= 10:
                    recs.append({"type": lab, "y": y, "p": sum(base) / len(base)})
    for name, labels in (("exposures", EXPOSURES), ("controls", CONTROLS)):
        sub = [r for r in recs if r["type"] in labels]
        O, E, ratio, p = score(sub)
        print(f"  Relaxed, {name}: {len(sub)} cues, O {O}, E {E:.2f}, O/E {ratio:.2f}, p {p:.4f}")


def main(path):
    tags = load(path)
    print(f"{len(tags)} tags, {sum(len(s) for s in tags.values())} minutes")
    report(tags, "stop", "Primary: foraging stops (no buzz in the cue minute and the next 9)", True)
    report(tags, "state", "Secondary: behavioural state changes within 10 minutes", False)
    if "--explore" in sys.argv:
        explore(tags)
        relaxed(tags)


if __name__ == "__main__":
    main(sys.argv[1])
