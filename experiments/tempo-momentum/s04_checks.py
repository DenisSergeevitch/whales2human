"""Post hoc, 26 December 2026, after a second review. Not in the plan; the score had been seen.

Usage: python3 -I experiments/tempo-momentum/s04_checks.py D --out FILE   (a few seconds)

P1  Nine sw140a wearer codas, three in clip 15 and six in clip 16, are credited to both
    wearers (experiments/reply-gap-audio-checks.md, T-493). The second views,
    sw140b_Coda_19 and _21, are not among the launch worksheets, so the scorer could not
    see this. Without those sheets the nine rows are unknown: every placement is scored.
P2  Which targets make the S04 loss.
P3  Do the clips that look alike share one time offset, as two views of one event must?
P4  How often would criteria 1 to 3 pass if momentum of a known size were real?
Loader, features, fit and score are those of score.py, unchanged.
"""
import argparse
import itertools
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S  # noqa: E402
import type_mixing as T  # noqa: E402

OUT = []
MO = S.RIV + ["D"]
CLIPS = {"sw140a_Coda_15": 3, "sw140a_Coda_16": 6}
WORLDS, WBOOT = 1000, 400


def say(*a):
    OUT.append(" ".join(str(x) for x in a))


def gains(train, test):
    bR, sR = S.fit(train, S.RIV)
    bM, sM = S.fit(train, MO)
    return S.ll(test, MO, bM, sM) - S.ll(test, S.RIV, bR, sR)


def summary(label, t, g, keep):
    m = np.array(keep)
    sub = [x for x, k in zip(t, keep) if k]
    lo, hi = S.boot(g[m], [x["rec"] for x in sub], np.random.default_rng(S.SEED))
    tags = ", ".join(f"{q} {np.mean([v for v, x in zip(g[m], sub) if x['tag'] == q]):+.5f}"
                     f" ({sum(x['tag'] == q for x in sub)})" for q in sorted({x["tag"] for x in sub}))
    say(f"  {label}: {len(sub)} targets, gain {g[m].mean():+.5f} nats, clip bootstrap 95% "
        f"[{lo:+.5f}, {hi:+.5f}]; {tags}")


def p1(s04, s4, g, trip):
    say("P1 nine sw140a codas credited to both wearers")
    ids = {c: [id(r) for r in s04 if r["rec"] == c] for c in CLIPS}
    use = [i for i, x in enumerate(s4) if x["rec"] in CLIPS]
    say(f"  wearer codas: clip 15 {len(ids['sw140a_Coda_15'])}, clip 16 {len(ids['sw140a_Coda_16'])}; "
        f"targets in the two clips {len(use)} of {len(s4)}, on sw140a {len(use)} of "
        f"{sum(x['tag'] == 'sw140a' for x in s4)}")
    member = {i: frozenset(id(r) for r in trip[i]) for i in use}
    rest, nrest = g.sum() - g[use].sum(), len(s4) - len(use)
    a_rest = [i for i, x in enumerate(s4) if x["tag"] == "sw140a" and i not in use]
    vals, left, tag_a = [], [], []
    for q in itertools.combinations(ids["sw140a_Coda_15"], CLIPS["sw140a_Coda_15"]):
        for w in itertools.combinations(ids["sw140a_Coda_16"], CLIPS["sw140a_Coda_16"]):
            bad = set(q) | set(w)
            k = [i for i in use if not (member[i] & bad)]
            vals.append((rest + g[k].sum()) / (nrest + len(k)))
            left.append(nrest + len(k))
            tag_a.append((g[a_rest].sum() + g[k].sum()) / (len(a_rest) + len(k)))
    say(f"  every placement of the nine rows: {len(vals)} placements, {min(left)} to {max(left)} targets left, "
        f"gain {min(vals):+.5f} to {max(vals):+.5f} nats, above 0 in {sum(v > 0 for v in vals)}; "
        f"sw140a gain {min(tag_a):+.5f} to {max(tag_a):+.5f}")
    summary("without both clips", s4, g, [x["rec"] not in CLIPS for x in s4])


def p2(s4, g, gC, trip, rowno, big):
    say("P2 targets that make the S04 loss")
    order = np.argsort(g)
    say(f"  summed gain {g.sum():+.3f} nats over {len(g)} targets; {int((g > 0).sum())} targets gain, "
        f"{int((g < 0).sum())} lose; median {np.median(g):+.5f}")
    for i in order[:4]:
        n, a, b = trip[i]
        say(f"  {n['rec']} sheet row {rowno[id(n)]}: {g[i]:+.3f} nats; durations "
            + " > ".join(f"{sum(r['icis']):.3f}" for r in (b, a, n)) + " s")
    two = set(order[:2].tolist())
    say(f"  the first two hold {100 * g[order[:2]].sum() / g.sum():.0f}% of the summed loss")
    n, a, _ = trip[order[0]]
    last = [r["icis"][-1] for r in SHEET if r["rec"] == a["rec"] and r["n"] == a["n"] and r is not a]
    say(f"  the coda before the first ends with a gap of {a['icis'][-1]:.3f} s after gaps of "
        f"{min(a['icis'][:-1]):.2f} to {max(a['icis'][:-1]):.2f} s; the other {len(last)} wearer codas of "
        f"{a['n']} clicks in that clip end with a median gap of {np.median(last):.3f} s")
    n, a, _ = trip[order[1]]
    say(f"  second: change to the scored coda {n['y'] - a['y']:+.2f} in log duration; the largest change "
        f"between neighbours of one named type in the S19A triples is {big:.2f}")
    keep = [i not in two for i in range(len(g))]
    summary("without those two, fit as scored", s4, g, keep)
    summary("all, fit on one-type development triples (type_mixing.py C)", s4, gC, [True] * len(g))
    summary("without those two, one-type fit", s4, gC, keep)


def p3(s04):
    say("P3 same-date S04 clips: most wearer codas that match (same count, every gap within 10 ms) "
        "at one common time offset (within 50 ms)")
    recs = sorted({r["rec"] for r in s04})
    res = []
    for a, b in itertools.combinations(recs, 2):
        if a[:5] != b[:5]:
            continue
        A, B = [r for r in s04 if r["rec"] == a], [r for r in s04 if r["rec"] == b]
        off = [(q["start"] - p["start"], i, j) for i, p in enumerate(A) for j, q in enumerate(B)
               if p["n"] == q["n"] >= 3 and max(abs(x - y) for x, y in zip(p["icis"], q["icis"])) < 0.010]
        best = whole = 0
        for o, _, _ in off:
            near = [(i, j) for v, i, j in off if abs(v - o) <= 0.050]
            ia, jb = {i for i, _ in near}, {j for _, j in near}
            best = max(best, min(len(ia), len(jb)))
            # wearer codas of each clip that fall inside the other clip at this offset
            inA = sum(B[0]["start"] - o - 0.05 <= p["start"] <= B[-1]["start"] - o + 0.05 for p in A)
            inB = sum(A[0]["start"] + o - 0.05 <= q["start"] <= A[-1]["start"] + o + 0.05 for q in B)
            whole += len(ia) == inA and len(jb) == inB
        if off:
            res.append((a, b, len(A), len(B), len(off), best, whole))
    named = [("sw140b_Coda_12", "sw140b_Coda_14"), ("sw143a_Coda_3", "sw143a_Coda_5"),
             ("sw143a_Coda_3", "sw143a_Coda_6"), ("sw143a_Coda_5", "sw143a_Coda_6")]
    for a, b, na, nb, m, best, _ in res:
        if (a, b) in named:
            say(f"  {a} ({na} codas) and {b} ({nb}): {m} matching pairs, at most {best} at one offset")
    say(f"  all {len(res)} clip pairs with any match: at most {max(r[5] for r in res)} codas at one offset; "
        f"offsets at which every wearer coda in the shared stretch matches: {sum(r[6] for r in res)}")


def p4(dev, s4):
    say(f"P4 worlds in which the next coda = last coda + e x last change + noise; {WORLDS} worlds per row, "
        f"seed {S.SEED}")
    say("  noise = the real changes from last to next coda, shuffled, random sign. Features, change and clips stay "
        "as observed.")
    X0, X1, Z0, Z1 = S.design(dev, S.RIV), S.design(dev, MO), S.design(s4, S.RIV), S.design(s4, MO)
    P0, P1 = np.linalg.pinv(X0), np.linalg.pinv(X1)
    Ld, Dd = np.array([x["L"] for x in dev]), np.array([x["D"] for x in dev])
    L4, D4 = np.array([x["L"] for x in s4]), np.array([x["D"] for x in s4])
    rd = np.array([x["y"] for x in dev]) - Ld
    r4 = np.array([x["y"] for x in s4]) - L4
    clips = sorted({x["rec"] for x in s4})
    ci = np.array([clips.index(x["rec"]) for x in s4])
    tag = np.array([x["tag"] for x in s4])
    size = np.bincount(ci)
    say(f"  root mean square change last to next: development {math.sqrt(np.mean(rd ** 2)):.3f}, "
        f"S04 {math.sqrt(np.mean(r4 ** 2)):.3f}")

    def passed(g, rng):
        s = np.bincount(ci, g)
        pick = rng.integers(0, len(clips), (WBOOT, len(clips)))
        lo = np.percentile(s[pick].sum(1) / size[pick].sum(1), 2.5)
        return lo > 0 and sum(g[tag == q].mean() > 0 for q in sorted(set(tag))) >= 2

    for name, src in (("S04 noise in the S04 worlds", r4), ("development noise in the S04 worlds", rd)):
        for e in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5):
            rng = np.random.default_rng(S.SEED)
            full = err = 0
            for _ in range(WORLDS):
                yd = Ld + e * Dd + rng.permutation(rd) * rng.choice([-1, 1], len(rd))
                y4 = L4 + e * D4 + rng.choice(src, len(r4), replace=False) * rng.choice([-1, 1], len(r4))
                b0, b1 = P0 @ yd, P1 @ yd
                s0 = math.sqrt(np.sum((yd - X0 @ b0) ** 2) / (len(yd) - X0.shape[1]))
                s1 = math.sqrt(np.sum((yd - X1 @ b1) ** 2) / (len(yd) - X1.shape[1]))
                q0, q1 = (y4 - Z0 @ b0) ** 2, (y4 - Z1 @ b1) ** 2
                pos = b1[-1] > 0
                full += pos and passed(math.log(s0 / s1) + 0.5 * q0 / s0 ** 2 - 0.5 * q1 / s1 ** 2, rng)
                err += pos and passed(q0 - q1, rng)
            say(f"  {name}, e = {e:.2f}: criteria 1 to 3 pass in {100 * full / WORLDS:.1f}%; "
                f"with squared error in place of likelihood {100 * err / WORLDS:.1f}%")


def main():
    global SHEET
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(a.data, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    if S.sha(path) != S.S19A_SHA:
        sys.exit("S19A checksum mismatch")
    s19 = S.load_s19a(path)
    T.add_types(s19, path)
    S.mark_disputed(s19)
    rows = [r for r in s19 if r["date"] in S.DEV]
    later = [r for r in s19 if r["date"] in S.LATER]
    dev0, _ = S.targets(rows)
    by = {}
    for x in dev0:
        by.setdefault(x["n"], []).append(x["y"])
    cm, am = {k: float(np.mean(v)) for k, v in by.items()}, float(np.mean([x["y"] for x in dev0]))
    dev, _ = S.targets(rows, cm, am)
    lat, _ = S.targets(later, cm, am)
    T.attach(dev, rows)
    T.attach(lat, later)
    one = [x for x in dev + lat if len(set(x["types"])) == 1]
    big = max(max(abs(x["D"]), abs(x["y"] - x["L"])) for x in one)
    s04, _ = S.load_s04(os.path.join(a.data, "S04"), S.pinned(repo))
    SHEET = s04
    S.mark_disputed(s04)
    s4, _ = S.targets(s04, cm, am)
    trip = T.triples(s04)
    assert [t[0]["y"] for t in trip] == [x["y"] for x in s4]
    rowno = sheet_rows(a.data, s04)
    g = gains(dev, s4)
    gC = gains([x for x in dev if len(set(x["types"])) == 1], s4)
    say("# Post hoc checks of the S04 score (s04_checks.py, not in the plan)")
    p1(s04, s4, g, trip)
    p2(s4, g, gC, trip, rowno, big)
    p3(s04)
    p4(dev, s4)
    with open(a.out, "w") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))


def sheet_rows(data, s04):
    """Row of each wearer coda in its worksheet, counting the header as row 1."""
    out, per = {}, {}
    for r in s04:
        per.setdefault(r["rec"], []).append(r)
    for rec, rs in per.items():
        sh = S.xlrd.open_workbook(os.path.join(data, "S04", rec + ".xls")).sheet_by_index(0)
        idx = [i for i in range(1, sh.nrows) if sh.row_values(i)[1] == 1.0]
        assert len(idx) == len(rs)
        for i, r in zip(idx, rs):
            assert float(sh.row_values(i)[4]) == r["start"]
            out[id(r)] = i + 1
    return out


if __name__ == "__main__":
    main()
