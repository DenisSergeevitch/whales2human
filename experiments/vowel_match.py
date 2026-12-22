"""Vowel matching between two simultaneously tagged whales.

Does caller A's coda vowel (Begus et al. a/i label, A's own tag) predict
recipient B's next coda vowel (B's own tag) beyond B's previous vowel?
See vowel-match-plan.md. Standard library only.

    python3 -I experiments/vowel_match.py "$D" [--auto] [--gap 1] [--min-clicks 4]
        [--mirror-first-any] [--self-test] [--details]
"""
import argparse
import csv
import hashlib
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

TIMES = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
MANUAL = "S58B/codamd.csv"
AUTO = "S58B/codasp.csv"
SHA = {
    TIMES: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    MANUAL: "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    AUTO: "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
}
PAIRS = [("sw106a", "sw106b"), ("sw119a", "sw119b"), ("sw078a", "sw078b"),
         ("sw078a", "sw078c"), ("sw078b", "sw078c"), ("sw090a", "sw090b"),
         ("sw091a", "sw091b"), ("sw100a", "sw100b")]
TOL = 0.002          # gap agreement for the same physical coda on two tags
MIN_CLICKS = 3       # plan: equal nClicks >= 3 for clock matches and disputed credits
HORIZON = 10.0       # a.end -> b.start
HISTORY = 60.0       # p.end -> a.start
DECOY = (120.0, 600.0)
SPENT = {"sw091"}    # 2015-04-01, an F04 date
MIRROR_FIRST_ANY = False   # True reproduces the earlier mirror selection


def opened(root, name):
    f = Path(root) / name
    if hashlib.sha256(f.read_bytes()).hexdigest() != SHA[name]:
        raise SystemExit(f"checksum mismatch: {name}")
    return f.open(newline="", encoding="utf-8")


def hms(t):
    h, m, s = map(int, t.split(":"))
    return 3600 * h + 60 * m + s


def load(root, auto):
    with opened(root, MANUAL) as f:
        hand = {r["codanum"]: (r["handv"], r["codatype"], float(r["Duration"]))
                for r in csv.DictReader(f)}
    with opened(root, AUTO) as f:
        machine = {r["codanum"]: r["autovbycoda"] for r in csv.DictReader(f)}
    calls = defaultdict(list)
    with opened(root, TIMES) as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            if not r["TagOnTime"]:
                continue
            n = int(float(r["nClicks"]))
            gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            start = hms(r["TagOnTime"]) + float(r["TsTo"])
            code = r["codaNUM2018"]
            v, typ, dur = hand.get(code, ("", "", None))
            if dur is not None and abs(dur - float(r["Duration"])) > 0.001:
                v = "join"          # label row does not describe this coda
            if auto and v != "join":
                v = machine.get(code, "")
            calls[r["Tag"]].append(dict(
                row=row, tag=r["Tag"], code=code, focal=r["Focal"] == "1.0", n=n,
                start=start, end=start + sum(gaps), gaps=gaps,
                vowel=v if v in ("a", "i") else None, type=typ, disputed=False,
                joinfail=v == "join"))
    for c in calls.values():
        c.sort(key=lambda x: x["start"])
    return calls


def same(a, b):
    # Plan rule: equal nClicks >= 3. The earlier version required three gaps
    # (four clicks); reproduce it with --min-clicks 4.
    return (a["n"] >= MIN_CLICKS and a["n"] == b["n"] and len(a["gaps"]) == len(b["gaps"])
            and max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) <= TOL)


def offset(cx, cy):
    d = [b["start"] - a["start"] for a in cx for b in cy
         if abs(b["start"] - a["start"]) < 4000 and same(a, b)]
    if not d:
        return None, 0
    mode = Counter(math.floor(x) for x in d).most_common(1)[0][0]
    near = [x for x in d if mode - 1 <= x <= mode + 2]
    return (statistics.median(near), len(near)) if len(near) >= 5 else (None, len(near))


def mark_disputed(cx, cy, off):
    fy = [b for b in cy if b["focal"]]
    for a in cx:
        if not a["focal"]:
            continue
        for b in fy:
            if abs(b["start"] - off - a["start"]) <= 1 and same(a, b):
                a["disputed"] = b["disputed"] = True


def usable(c):
    return c["focal"] and c["vowel"] and not c["disputed"]


def mirror_vowel(A, b, first_any=False):
    """Plan: A's first labelled, undisputed focal coda starting after b.end
    within 10 s. The earlier version took A's first focal coda of any kind and
    dropped the unit when that coda was unusable (`--mirror-first-any`)."""
    win = [c for c in A if c["t0"] > b["t1"] and c["t0"] - b["t1"] <= HORIZON]
    if not first_any:
        win = [c for c in win if usable(c)]
    nxt = min(win, key=lambda c: c["t0"]) if win else None
    return nxt["vowel"] if nxt and usable(nxt) else None


def self_test():
    """Synthetic timelines for the mirror selection."""
    def c(t0, vowel, disputed=False):
        return dict(t0=t0, t1=t0 + 1.0, focal=True, vowel=vowel, disputed=disputed)
    b = c(0.0, "a")
    for first in (c(2.0, None), c(2.0, "i", disputed=True)):
        A = [first, c(5.0, "i"), c(8.0, "a")]
        assert mirror_vowel(A, b) == "i", "plan: first usable coda"
        assert mirror_vowel(A, b, first_any=True) is None, "earlier version"
    assert mirror_vowel([c(12.0, "i")], b) is None           # starts > 10 s after b.end
    assert mirror_vowel([c(0.5, "i")], b) is None            # starts before b.end
    assert mirror_vowel([c(3.0, "a"), c(4.0, "i")], b) == "a"
    print("self-test passed")


def units(calls, gap_min=0.0):
    out, excluded, candidates = [], Counter(), 0
    clocks = []
    for x, y in PAIRS:
        off, n = offset(calls[x], calls[y])
        clocks.append((x, y, off, n))
        if off is None:
            k = sum(c["focal"] and c["vowel"] is not None for c in calls[x] + calls[y])
            excluded["no clock (labelled focal codas on pair)"] += k
            candidates += k
            continue
        mark_disputed(calls[x], calls[y], off)
        # common clock = tag x clock
        fx = [dict(c, t0=c["start"], t1=c["end"]) for c in calls[x] if c["focal"]]
        fy = [dict(c, t0=c["start"] - off, t1=c["end"] - off) for c in calls[y] if c["focal"]]
        for A, B, d in ((fx, fy, f"{x}>{y}"), (fy, fx, f"{y}>{x}")):
            for b in B:
                if b["vowel"] is None:
                    continue          # unlabelled b is not a candidate outcome
                candidates += 1
                why = None
                prior = [a for a in A if a["t1"] < b["t0"]]
                a = max(prior, key=lambda c: c["t1"]) if prior else None
                if a is None or b["t0"] - a["t1"] > HORIZON:
                    why = "no A coda within 10 s"
                elif b["t0"] - a["t1"] < gap_min:
                    why = f"gap < {gap_min} s"
                elif any(a["t0"] <= c["t0"] < b["t0"] or c["t0"] < a["t0"] < c["t1"]
                         for c in B if c is not b):
                    why = "B active during A"
                else:
                    hist = [c for c in B if c["t1"] <= a["t0"]]
                    p = max(hist, key=lambda c: c["t1"]) if hist else None
                    if p is None or a["t0"] - p["t1"] > HISTORY:
                        why = "no recent B history"
                    elif b["disputed"] or a["disputed"] or p["disputed"]:
                        why = "disputed credit"
                    elif a["vowel"] is None or p["vowel"] is None:
                        why = "A or B-previous unlabelled"
                if why:
                    excluded[why] += 1
                    continue
                mirror = mirror_vowel(A, b, first_any=MIRROR_FIRST_ANY)
                decoys = [c["vowel"] for c in A if usable(c)
                          and DECOY[0] <= abs(c["t0"] - a["t0"]) <= DECOY[1]]
                # post hoc (T-168 review): A codas already under way at b's onset
                busy = [c for c in A if a["t1"] < c["t0"] < b["t0"]]
                out.append(dict(date=x[:5], dir=d, p=p, a=a, b=b,
                                mirror=mirror, decoys=decoys, busy=busy))
    return out, excluded, candidates, clocks


def mh(rows, key):
    """Mantel-Haenszel OR of b=i vs cue=i, strata (date, dir, p vowel); RGB CI."""
    strata = defaultdict(list)
    for u in rows:
        cue = key(u)
        if cue is not None:
            strata[u["date"], u["dir"], u["p"]["vowel"]].append((cue == "i", u["b"]["vowel"] == "i"))
    R = S = PR = PS_QR = QS = 0.0
    for s in strata.values():
        n = len(s)
        A = sum(c and o for c, o in s); B = sum(c and not o for c, o in s)
        C = sum(not c and o for c, o in s); D = sum(not c and not o for c, o in s)
        if n < 2:
            continue
        r, q = A * D / n, B * C / n
        P, Q = (A + D) / n, (B + C) / n
        R += r; S += q; PR += P * r; PS_QR += P * q + Q * r; QS += Q * q
    if R == 0 and S == 0:
        return None, None   # no stratum varies in both cue and outcome
    if R == 0 or S == 0:
        return (float("inf") if R else 0.0), None
    orr = R / S
    var = PR / (2 * R * R) + PS_QR / (2 * R * S) + QS / (2 * S * S)
    se = math.sqrt(var)
    return orr, (orr * math.exp(-1.96 * se), orr * math.exp(1.96 * se))


def fit(X, y, l2=0.1, it=50):
    k = len(X[0]); w = [0.0] * k
    for _ in range(it):
        g = [0.0] * k; H = [[0.0] * k for _ in range(k)]
        for x, t in zip(X, y):
            z = sum(a * b for a, b in zip(w, x)); p = 1 / (1 + math.exp(-z))
            for i in range(k):
                g[i] += (p - t) * x[i]
                for j in range(k):
                    H[i][j] += p * (1 - p) * x[i] * x[j]
        for i in range(1, k):
            g[i] += l2 * w[i]; H[i][i] += l2
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
    return w


def solve(H, g):
    n = len(g); M = [row[:] + [g[i]] for i, row in enumerate(H)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[c][c]:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] if M[i][i] else 0.0 for i in range(n)]


def feats(u, full):
    x = [1.0, float(u["p"]["vowel"] == "i")]
    return x + [float(u["a"]["vowel"] == "i")] if full else x


def lodo(rows, dates):
    res = {}
    for d in dates:
        tr = [u for u in rows if u["date"] != d]; te = [u for u in rows if u["date"] == d]
        if not te or not tr:
            continue
        y = [float(u["b"]["vowel"] == "i") for u in tr]
        sc = []
        for full in (False, True):
            w = fit([feats(u, full) for u in tr], y)
            sc.append(statistics.mean(
                (1 / (1 + math.exp(-sum(a * b for a, b in zip(w, feats(u, full))))) - (u["b"]["vowel"] == "i")) ** 2
                for u in te))
        res[d] = (len(te), sc[0], sc[1], sc[0] - sc[1])
    return res


def match_rates(rows):
    fwd = [u["a"]["vowel"] == u["b"]["vowel"] for u in rows]
    mir = [u["mirror"] == u["b"]["vowel"] for u in rows if u["mirror"]]
    dec = [statistics.mean(v == u["b"]["vowel"] for v in u["decoys"]) for u in rows if u["decoys"]]
    return fwd, mir, dec


def report(rows, label):
    dates = sorted({u["date"] for u in rows})
    orr, ci = mh(rows, lambda u: u["a"]["vowel"])
    mo, mci = mh(rows, lambda u: u["mirror"])
    fwd, mir, dec = match_rates(rows)
    print(f"\n== {label}: {len(rows)} units on {len(dates)} dates")
    print(f"forward MH OR {orf(orr)} CI {fmt(ci)} | mirror MH OR {orf(mo)} CI {fmt(mci)}")
    ex = exchanges(rows)
    dis = [u for u in rows if u["a"]["vowel"] != u["p"]["vowel"]]
    print("exchanges (caller codas chained within 60 s): " + str(len(ex)) + "; date:units:disagreements:span_s "
          + ", ".join(f"{e[0]['date']}:{len(e)}:{sum(u['a']['vowel'] != u['p']['vowel'] for u in e)}:"
                      f"{e[-1]['b']['t1'] - e[0]['p']['t0']:.0f}" for e in ex))
    print(f"A differs from B's previous vowel: {len(dis)} units in "
          f"{len(exchanges(dis))} exchanges; B kept its own vowel {sum(u['b']['vowel'] == u['p']['vowel'] for u in dis)}"
          f", took A's {sum(u['b']['vowel'] == u['a']['vowel'] for u in dis)}")
    print(f"match rate forward {sum(fwd)}/{len(fwd)} = {rate(fwd)} | mirror {sum(mir)}/{len(mir)} = {rate(mir)}"
          f" | decoy mean {rate(dec)} over {len(dec)} units")
    print("date   n  b=i|a=i  b=i|a=a  p=b(own repeat)  a=b  OR_date")
    for d in dates:
        s = [u for u in rows if u["date"] == d]
        ai = [u for u in s if u["a"]["vowel"] == "i"]; aa = [u for u in s if u["a"]["vowel"] == "a"]
        o, _ = mh(s, lambda u: u["a"]["vowel"])
        print(f"{d} {len(s):3d}  {cnt(ai)}  {cnt(aa)}  "
              f"{sum(u['p']['vowel'] == u['b']['vowel'] for u in s)}/{len(s)}  "
              f"{sum(u['a']['vowel'] == u['b']['vowel'] for u in s)}/{len(s)}  {orf(o)}")
    res = lodo(rows, dates)
    print("LODO Brier (held-out date): n baseline update saving")
    for d, (n, b0, b1, sv) in res.items():
        print(f"  {d} {n:3d} {b0:.6f} {b1:.6f} {sv:+.6f}")
    if res:
        print(f"  date mean saving {statistics.mean(v[3] for v in res.values()):+.6f}; "
              f"positive on {sum(v[3] > 0 for v in res.values())}/{len(res)}")
    for d in dates:   # drop a date from training AND test, refit LODO on the rest
        rest = [u for u in rows if u["date"] != d]
        r2 = lodo(rest, sorted({u['date'] for u in rest}))
        o2, c2 = mh(rest, lambda u: u["a"]["vowel"])
        m2 = statistics.mean(v[3] for v in r2.values()) if r2 else float("nan")
        print(f"  without {d}: n {len(rest)} MH OR {orf(o2)} CI {fmt(c2)} LODO mean saving {m2:+.6f}")
    return orr, ci, res


def cnt(s):
    return f"{sum(u['b']['vowel'] == 'i' for u in s):2d}/{len(s):<3d}"


def rate(x):
    return f"{statistics.mean(x):.3f}" if x else "n/a"


def orf(o):
    return "undefined" if o is None else f"{o:.3f}"


def exchanges(rows, link=60.0):
    """Chain units on one date whose caller codas lie within `link` s."""
    out = []
    for u in sorted(rows, key=lambda u: (u["date"], u["a"]["t1"])):
        if out and out[-1][-1]["date"] == u["date"] and u["a"]["t1"] - out[-1][-1]["a"]["t1"] <= link:
            out[-1].append(u)
        else:
            out.append([u])
    return out


def fmt(ci):
    return f"({ci[0]:.3f}, {ci[1]:.3f})" if ci else "undefined"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--auto", action="store_true", help="automatic labels (sensitivity)")
    ap.add_argument("--gap", type=float, default=0.0, help="minimum a.end -> b.start (s)")
    ap.add_argument("--min-clicks", type=int, default=3,
                    help="clicks needed for a clock match or disputed credit (plan: 3; earlier version: 4)")
    ap.add_argument("--mirror-first-any", action="store_true",
                    help="earlier version: mirror = A's first focal coda, dropped if unusable")
    ap.add_argument("--self-test", action="store_true", help="run synthetic mirror checks and exit")
    ap.add_argument("--details", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    if not a.root:
        ap.error("root is required")
    global MIN_CLICKS, MIRROR_FIRST_ANY
    MIN_CLICKS = a.min_clicks
    MIRROR_FIRST_ANY = a.mirror_first_any
    calls = load(a.root, a.auto)
    rows, excluded, cand, clocks = units(calls, a.gap)
    print("labels:", "automatic" if a.auto else "manual", "| min gap", a.gap, "| min clicks", a.min_clicks,
          "| mirror", "first focal (earlier version)" if a.mirror_first_any else "first usable (plan)")
    for x, y, off, n in clocks:
        print(f"clock {x}/{y}: offset {'none' if off is None else f'{off:+.3f} s'} from {n} matches")
    seen = set()
    bad = sum(c["joinfail"] for t in calls.values() for c in t)
    print(f"S19A rows whose S58B duration differs by > 1 ms (label dropped): {bad}")
    for x, y in PAIRS:
        for t in (x, y):
            if t in seen:
                continue
            seen.add(t)
            w = [c for c in calls[t] if c["focal"]]
            print(f"  {t}: wearer codas {len(w)}, labelled {sum(c['vowel'] is not None for c in w)}, "
                  f"disputed {sum(c['disputed'] for c in w)}")
    print(f"candidates {cand} = retained {len(rows)} + excluded {sum(excluded.values())}")
    for k, v in excluded.most_common():
        print(f"  excluded {v:4d}  {k}")
    assert cand == len(rows) + sum(excluded.values())
    dates = sorted({u["date"] for u in rows})
    per = Counter(u["date"] for u in rows)
    floor = len(rows) >= 30 and sum(per[d] >= 5 for d in dates) >= 3
    print(f"support floor (>=30 units, >=5 on >=3 dates): {'met' if floor else 'NOT met'}"
          f" ({len(rows)} units; per date {dict(per)})")
    report(rows, "all aligned dates")
    report([u for u in rows if u["date"] not in SPENT], "without 2015-04-01 (sw091)")
    same_t = [u for u in rows if u["a"]["type"] == u["b"]["type"]]
    diff_t = [u for u in rows if u["a"]["type"] != u["b"]["type"]]
    for lab, s in (("same coda type", same_t), ("different coda type", diff_t)):
        o, c = mh(s, lambda u: u["a"]["vowel"])
        print(f"{lab}: n {len(s)} MH OR {orf(o)} CI {fmt(c)}")
    # post hoc sensitivity, not in the frozen plan: a later A coda started
    # after a ended but before b began, so a was not A's only (or latest) cue.
    busy = [u for u in rows if u["busy"]]
    print(f"post hoc: A coda already under way at b's onset in {len(busy)} units")
    for u in busy:
        c = u["busy"][0]
        print(f"  {u['dir']} a_row {u['a']['row']} ({u['a']['vowel']}) b_row {u['b']['row']} ({u['b']['vowel']}):"
              f" A row {c['row']} ({c['vowel'] or '-'}) began {u['b']['t0'] - c['t0']:.3f} s before b")
    clean = [u for u in rows if not u["busy"]]
    cdis = [u for u in clean if u["a"]["vowel"] != u["p"]["vowel"]]
    print(f"post hoc without them: {len(clean)} units; own repeat "
          f"{sum(u['b']['vowel'] == u['p']['vowel'] for u in clean)}/{len(clean)}; took A's "
          f"{sum(u['b']['vowel'] == u['a']['vowel'] for u in cdis)}/{len(cdis)} in {len(exchanges(cdis))} exchanges")
    if a.details:
        print("\nexchange t_s dir p_row a_row b_row p a b mirror lag_s a_type b_type")
        for k, e in enumerate(exchanges(rows), 1):
            for u in e:
                print(k, f"{u['a']['t1'] - e[0]['a']['t1']:.1f}", u["dir"], u["p"]["row"], u["a"]["row"], u["b"]["row"], u["p"]["vowel"],
                  u["a"]["vowel"], u["b"]["vowel"], u["mirror"] or "-",
                      f"{u['b']['t0'] - u['a']['t1']:.3f}", u["a"]["type"], u["b"]["type"])


if __name__ == "__main__":
    main()
