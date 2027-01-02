"""T03 faint-tail rival across two tag views of one call.

Link a call logged on two same-day Dominica tags by its click times
(never by click count), then ask where the two views disagree: extra
clicks at the start (head), at the end (tail) or inside. See
experiments/tail-views-plan.md for every rule and constant.

python3 -I experiments/tail_views.py --s01 S01/sperm-whale-dialogues.csv \
    --s19a retag.csv --dates dev|held
"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from itertools import accumulate

SHA = {"s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
DEV = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29",
       "sw078": "2015-03-19", "sw090": "2015-03-31"}
HELD = {"sw091": "2015-04-01", "sw100": "2015-04-10", "sw133": "2016-05-12"}

TOL = 0.005      # s, two marks are one click if within this after the shift
MIN_MATCH = 3    # matched clicks needed for a link
BIN = 0.2        # s, histogram bin for the recording-pair clock offset
MIN_SUPPORT = 5  # row pairs needed in the modal bin (plus its larger neighbour)
RATIO = 3        # modal support must be >= RATIO x the best bin not next to it
WINDOW = 0.5     # s, accepted distance of a row-pair shift from the mode


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(s01, s19a, dates):
    focal = {}
    with open(s19a, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = (r["REC"], round(float(r["TsTo"]), 3))
            focal[key] = r["Focal"]
    rows = []
    with open(s01, newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag[:5] not in dates:
                continue
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{i}"]) for i in range(1, n)]
            t0 = float(r["TsTo"])
            times = [t0 + x for x in accumulate(gaps, initial=0.0)]
            f1 = focal.get((r["REC"], round(t0, 3)), "")
            rows.append(dict(line=line, tag=tag, date=dates[tag[:5]], rec=r["REC"],
                             times=times, n=n, focal=f1))
    return rows


def best_shift(a, b):
    """Shift s (a = b + s) aligning the most clicks; ties -> smallest residual."""
    best = (0, 0.0, None)
    for ta in a:
        for tb in b:
            s = ta - tb
            m, res = 0, 0.0
            j = 0
            for t in a:
                d = min(abs(t - (u + s)) for u in b)
                if d <= TOL:
                    m += 1
                    res += d
            if m > best[0] or (m == best[0] and m and res < best[1]):
                best = (m, res, s)
    return best


def match_sets(a, b, s):
    """Greedy one-to-one click matching in time order."""
    pairs, used = [], set()
    for i, t in enumerate(a):
        cands = [(abs(t - (u + s)), j) for j, u in enumerate(b) if j not in used]
        cands = [c for c in cands if c[0] <= TOL]
        if cands:
            d, j = min(cands)
            used.add(j)
            pairs.append((i, j))
    return pairs


def link(rows):
    by_date = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_date[r["date"]][r["tag"]].append(r)
    links, offsets = [], []
    for date, tags in sorted(by_date.items()):
        names = sorted(tags)
        for x in range(len(names)):
            for y in range(x + 1, len(names)):
                A, B = tags[names[x]], tags[names[y]]
                # candidate shifts for every row pair with a quick ICI prefilter
                cand = []
                for ra in A:
                    ga = [q - p for p, q in zip(ra["times"], ra["times"][1:])]
                    for rb in B:
                        gb = [q - p for p, q in zip(rb["times"], rb["times"][1:])]
                        if not any(abs(u - v) <= 2 * TOL for u in ga for v in gb):
                            continue
                        m, res, s = best_shift(ra["times"], rb["times"])
                        if m >= MIN_MATCH:
                            cand.append((ra, rb, m, res, s))
                # clock offset per recording pair: modal shift bin
                recpair = defaultdict(list)
                for c in cand:
                    # sound-file pair: tag + 3-digit file number, e.g. sw119a001
                    recpair[c[0]["rec"][:9], c[1]["rec"][:9]].append(c)
                for (reca, recb), cs in sorted(recpair.items()):
                    hist = Counter(round(c[4] / BIN) for c in cs)
                    ranked = sorted(hist.items(), key=lambda kv: (-kv[1], kv[0]))
                    mode, support = ranked[0]
                    second = ranked[1][1] if len(ranked) > 1 else 0
                    # neighbouring bin counts with the mode (offset near a bin edge)
                    support += max(hist.get(mode - 1, 0), hist.get(mode + 1, 0))
                    second = max([v for k, v in hist.items() if abs(k - mode) > 1] or [0])
                    good = support >= MIN_SUPPORT and support >= RATIO * second
                    offsets.append((date, reca, recb, round(mode * BIN, 1), support, second, len(cs), good))
                    if not good:
                        continue
                    ok = [c for c in cs if abs(c[4] - mode * BIN) <= WINDOW]
                    # mutual unique best by (matches, -residual)
                    besta, bestb = {}, {}
                    for c in ok:
                        k = (c[2], -c[3])
                        for d, key in ((besta, c[0]["line"]), (bestb, c[1]["line"])):
                            d.setdefault(key, []).append((k, c))
                    for c in ok:
                        ka = sorted(besta[c[0]["line"]], key=lambda z: z[0], reverse=True)
                        kb = sorted(bestb[c[1]["line"]], key=lambda z: z[0], reverse=True)
                        if ka[0][1] is not c or kb[0][1] is not c:
                            continue
                        if len(ka) > 1 and ka[1][0] == ka[0][0]:
                            continue
                        if len(kb) > 1 and kb[1][0] == kb[0][0]:
                            continue
                        links.append(c + (mode * BIN,))
    return links, offsets


def classify(c):
    ra, rb, m, res, s = c[:5]
    pairs = match_sets(ra["times"], rb["times"], s)
    ia = [i for i, _ in pairs]
    ib = [j for _, j in pairs]
    out = {}
    for name, r, idx in (("a", ra, ia), ("b", rb, ib)):
        lo, hi = min(idx), max(idx)
        out[name] = dict(head=lo, tail=r["n"] - 1 - hi,
                         inner=(hi - lo + 1) - len(idx))
    return pairs, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True)
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--dates", choices=["dev", "held"], required=True)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--tol", type=float, default=None,
                    help="sensitivity only; the frozen value is TOL")
    a = ap.parse_args()
    global TOL
    if a.tol is not None:
        TOL = a.tol
        print(f"SENSITIVITY: matching tolerance {TOL * 1000:g} ms (frozen value differs)")
    for k, p in (("s01", a.s01), ("s19a", a.s19a)):
        if sha(p) != SHA[k]:
            raise SystemExit(f"checksum mismatch for {k}")
    dates = DEV if a.dates == "dev" else HELD
    rows = load(a.s01, a.s19a, dates)
    links, offsets = link(rows)
    print(f"rows on {a.dates} dates: {len(rows)}")
    print(f"recording pairs with a candidate: {len(offsets)}; "
          f"accepted clock offsets: {sum(o[7] for o in offsets)}")
    print(f"linked call pairs: {len(links)}")
    if a.details:
        for o in offsets:
            if o[7]:
                print("  offset", o[:7])
    report(links, a.details)
    coverage(rows, links, offsets)


def coverage(rows, links, offsets):
    """Descriptive only (not in the verdict): what happens to every row in an
    accepted sound-file pair. A view cut to fewer than MIN_MATCH clicks cannot link."""
    linked = {c[0]["line"] for c in links} | {c[1]["line"] for c in links}
    byfile = defaultdict(list)
    for r in rows:
        byfile[r["rec"][:9]].append(r)
    k = Counter()
    for o in offsets:
        if not o[7]:
            continue
        fa, fb, off = o[1], o[2], o[3]
        for mine, other, sgn in ((fa, fb, 1), (fb, fa, -1)):
            for r in byfile[mine]:
                focal = "wearer" if r["focal"].startswith("1") else "other"
                if r["line"] in linked:
                    k[focal, "linked"] += 1
                    continue
                lo, hi = r["times"][0] - 0.2, r["times"][-1] + 0.2
                hit = any(lo <= t + sgn * off <= hi for q in byfile[other] for t in q["times"])
                k[focal, "overlapping row, not linked" if hit else "nothing on the other tag"] += 1
    print("coverage in accepted file pairs (rows; a row can sit in several pairs):")
    for key in sorted(k):
        print(f"  {key[0]:>6} {key[1]:<30} {k[key]}")


def summarize(links):
    """One record per linked pair. Signed differences: A minus B."""
    out = []
    for c in links:
        pairs, o = classify(c)
        ra, rb, s = c[0], c[1], c[4]
        diffs = [ra["times"][i] - rb["times"][j] for i, j in pairs]
        mu = sum(diffs) / len(diffs)
        jit = max(abs(d - mu) for d in diffs)
        fa, fb = ra["focal"].startswith("1"), rb["focal"].startswith("1")
        near = "a" if fa and not fb else ("b" if fb and not fa else None)
        out.append(dict(date=ra["date"], cluster=(ra["rec"], rb["rec"]),
                        la=ra["line"], lb=rb["line"], na=ra["n"], nb=rb["n"],
                        shared=len(pairs), o=o, jit=jit, near=near,
                        dH=o["a"]["head"] - o["b"]["head"],
                        dT=o["a"]["tail"] - o["b"]["tail"],
                        dI=o["a"]["inner"] - o["b"]["inner"],
                        resid=round(1000 * (s - c[5]), 1)))
    return out


def tallies(recs):
    k = Counter()
    for r in recs:
        k["pairs"] += 1
        k["same_n"] += r["na"] == r["nb"]
        k["T"] += r["dT"] != 0
        k["H"] += r["dH"] != 0
        k["I"] += r["dI"] != 0
        k["T_only"] += r["dT"] != 0 and r["dH"] == 0
        k["H_only"] += r["dH"] != 0 and r["dT"] == 0
        k["copied"] += r["jit"] < 0.0001
        k["identical"] += r["jit"] < 0.000001
        if r["near"]:
            far = "b" if r["near"] == "a" else "a"
            tn, tf = r["o"][r["near"]]["tail"], r["o"][far]["tail"]
            hn, hf = r["o"][r["near"]]["head"], r["o"][far]["head"]
            k["NF"] += 1
            k["F"] += tf < tn      # far view ends earlier (near has extra tail)
            k["Nr"] += tn < tf     # near view ends earlier
            k["Fh"] += hf < hn     # far view starts later
            k["Nh"] += hn < hf
    return k


def sign_p(x, n):
    """One-sided P(X >= x), X ~ Binomial(n, 1/2)."""
    from math import comb
    return sum(comb(n, i) for i in range(x, n + 1)) / 2 ** n if n else 1.0


def boot_upper(recs, stat, seed=1, reps=10000):
    clusters = defaultdict(list)
    for r in recs:
        clusters[r["cluster"]].append(r)
    keys = sorted(clusters)
    rng = random.Random(seed)
    vals = []
    for _ in range(reps):
        pick = []
        for _ in keys:
            pick.extend(clusters[rng.choice(keys)])
        v = stat(tallies(pick))
        if v is not None:
            vals.append(v)
    vals.sort()
    return vals[int(0.95 * len(vals)) - 1], len(keys)


def report(links, details):
    recs = summarize(links)
    keys = ["pairs", "same_n", "T", "H", "I", "T_only", "H_only", "copied",
            "NF", "F", "Nr", "Fh", "Nh"]
    print("date        " + " ".join(f"{k:>7}" for k in keys))
    for d in sorted({r["date"] for r in recs}):
        k = tallies([r for r in recs if r["date"] == d])
        print(f"{d}  " + " ".join(f"{k[x]:>7}" for x in keys))
    k = tallies(recs)
    print("all         " + " ".join(f"{k[x]:>7}" for x in keys))
    jits = sorted(r["jit"] for r in recs)
    if jits:
        print(f"matched-click jitter (max |dev| per pair): median {1000 * jits[len(jits) // 2]:.2f} ms; "
              f"pairs under 0.1 ms: {k['copied']}; under 1 us (marks identical to the export precision): {k['identical']}")
    if not recs:
        return
    N, T, H, NF, F, Nr = k["pairs"], k["T"], k["H"], k["NF"], k["F"], k["Nr"]
    p1 = sign_p(k["T_only"], k["T_only"] + k["H_only"])
    p2 = sign_p(F, F + Nr)
    u1, nc = boot_upper(recs, lambda t: (t["T"] - t["H"]) / t["pairs"] if t["pairs"] else None)
    u2, _ = boot_upper(recs, lambda t: (t["F"] - t["Nr"]) / t["NF"] if t["NF"] else None)
    print(f"P1 tail-count disagreements {T} vs head-count {H} of {N}: (T-H)/N = {(T - H) / N:+.4f}, "
          f"cluster-bootstrap 95% upper {u1:+.4f} over {nc} excerpt pairs; "
          f"sign test tail-only {k['T_only']} vs head-only {k['H_only']}, one-sided p = {p1:.4f}")
    if NF:
        print(f"P2 far ends earlier {F} vs near ends earlier {Nr} of {NF}: (F-Nr)/NF = {(F - Nr) / NF:+.4f}, "
              f"cluster-bootstrap 95% upper {u2:+.4f}; one-sided sign p = {p2:.4f}")
    dates_used = len({r["date"] for r in recs})
    enough = N >= 100 and NF >= 40 and dates_used >= 2
    if not enough:
        verdict = "NO VERDICT (sample below the frozen minimum)"
    elif p1 < 0.05 or p2 < 0.05:
        verdict = "RIVAL SUPPORTED (endings lose clicks on the fainter view)"
    elif u1 < 0.03 and NF and u2 < 0.05:
        verdict = "PASS (faint-tail rival ruled out at the frozen bounds)"
    else:
        verdict = "INCONCLUSIVE"
    print("verdict:", verdict)
    if details:
        print("date,lineA,lineB,nA,nB,shared,headA,tailA,headB,tailB,innerA,innerB,near,jit_ms,resid_ms")
        for r in sorted(recs, key=lambda r: (r["date"], r["la"])):
            o = r["o"]
            print(",".join(map(str, (r["date"], r["la"], r["lb"], r["na"], r["nb"], r["shared"],
                  o["a"]["head"], o["a"]["tail"], o["b"]["head"], o["b"]["tail"],
                  o["a"]["inner"], o["b"]["inner"], r["near"] or "",
                  round(1000 * r["jit"], 2), r["resid"]))))


if __name__ == "__main__":
    main()
