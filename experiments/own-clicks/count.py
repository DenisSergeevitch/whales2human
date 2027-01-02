#!/usr/bin/env python3
"""W01 on the calls that listen.py has read. All rules are those of plan.md.

    python3 count.py collect KEEP LIST.csv calls.csv others.csv      the calls that count: loud, no dolphin, no echo of another call, past the opening of W01; others.csv: gaps as the other readers have them
    python3 count.py try made.csv [...]                   does the correction for misreading find a known share again? Made-up calls only
    python3 count.py calls.csv others.csv made.csv [...]  words, the count put right for misreading, comparison with counting, verdicts
"""
import collections, csv, datetime, pathlib, pickle, sys
import numpy as np
from scipy.optimize import nnls
import holes, words as W

LOUD, COLOUR, APART = 22., -7., 6 * 3600.         # dB over the noise, dB (dolphins lie above), s between two encounters
SHARE, LOW, LEAST, UNITS, TELL = .80, .70, 30, 8, .5      # bars of the plan
ORDERS = dict(lot="in an order drawn by lot, so that the gap foretells nothing", **{"as": "in Dominica's own order"})
LONGEST = 25                                      # clicks of the longest call off Dominica that passes the opening of W01; longer rows do not serve as comparison
SAME = .0016                                      # s: two readings end at the same click
WORDS = "right", "wrong", "no forecast"
WAYS = dict(place="own clicks, with the copies", voice="own clicks, by the voice alone", second="second reader", copies_out="every click but the copies", as_heard="every click that is heard")
COLUMNS = "sea deployment encounter file start utc clicks level colour gaps_ms levels_db hidden holes echo_ms place readings as_read forecast_click left voice voice_clicks second second_as_read second_clicks second_left copies_out as_heard".split()


def twins(C):
    """A call that repeats a louder one of the same stretch at one delay up to .45 s, with five clicks and more and six of ten of those that fall together, is its echo."""
    F = collections.defaultdict(list)
    for c in C: c["echo_of"] = None; F[c["file"]].append(c)
    for R in F.values():
        for a in R:
            for b in R:
                if a is b or not -.3 < b["t"][0] - a["t"][0] < 1.5: continue
                d = (b["t"][:, None] - a["t"][None]).ravel(); d = d[(d > .0025) & (d < .45)]
                if len(d) < 4: continue
                k = np.array([(np.abs(d - x) <= .0015).sum() for x in d]); m = int(k.max()); D = float(np.median(d[np.abs(d - d[k.argmax()]) <= .0015]))
                both = ((b["t"] - D >= a["t"][0] - .002) & (b["t"] - D <= a["t"][-1] + .002)).sum()
                if m >= 5 and m >= .6 * both and np.median(b["db"]) < np.median(a["db"]): b["echo_of"] = (a, D, m); break


def load(keep):
    C = [c for q in sorted(pathlib.Path(keep).glob("*.pkl")) if not q.name.startswith("half_") for c in pickle.load(open(q, "rb"))]; twins(C)
    for c in C: c["level"], c["hue"] = float(np.median(c["db"][:9])), float(np.median(c["colour"][:9]))
    return C


def seconds(stem): return datetime.datetime.strptime(stem, "%Y%m%d_%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()


def encounters(table):
    """stretches of one recorder less than six hours apart: (deployment, file, stretch) -> number"""
    L = sorted((r["deployment"], seconds(r["file"]) + 240 * int(r["stretch"]), r["file"], int(r["stretch"])) for r in csv.DictReader(open(table))); n, last, E = 0, None, {}
    for d, t, f, k in L: n += last is None or last[0] != d or t - last[1] >= APART; E[d, f, k] = n; last = d, t
    return E


def key(c): s = c["file"].split("_"); return "_".join(s[:-3]), "_".join(s[-3:-1]), int(s[-1])


def collect(keep, table, out, others):
    E = encounters(table); C = [c for c in load(keep) if key(c) in E]; R = []; gulf = lambda c: c["file"][:3] == "dep"
    loud = [c for c in C if c["level"] >= LOUD]; dark = [c for c in loud if c["hue"] <= COLOUR]; own = [c for c in dark if c["echo_of"] is None]; Q = [c for c in own if W.opening(np.diff(c["t"])) is not None]
    for c in Q:
        d, f, k = key(c); first = c["t"][0]; word, every, read, at, left = W.judge(c["t"], c["hidden"]); voice = W.judge(c["voice"], c["voice_hidden"])[0]; two = W.judge(c["second"]); p = lambda x: "" if x is None else x
        utc = datetime.datetime.fromtimestamp(seconds(f) + first, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"); A = c["around"]
        R.append(("gulf" if gulf(c) else "pacific", d, E[d, f, k], f, f"{first:.4f}", utc, len(c["t"]), f"{c['level']:.1f}", f"{c['hue']:.1f}", " ".join(f"{1e3 * g:.1f}" for g in np.diff(c["t"])), " ".join(f"{x:.0f}" for x in c["db"]),
                  " ".join(f"{i}:{1e3 * (h[0] - first):.1f}" for i, h in enumerate(c["hidden"]) if h), " ".join(f"{k}:{n}:{a:.2f}:{b:.2f}" for k, n, a, b in c["holes"]), f"{1e3 * c['echo']:.1f}" if c["echo"] else "", word, "|".join(every), read, p(at if at is None else at + 1), p(left),
                  voice, len(c["voice"]), two[0], two[2], len(c["second"]), p(two[4]), W.forecast(W.heard(W.clean(A, c["echo"]), first))[0], W.forecast(W.heard(A, first))[0]))
    ms = lambda t: " ".join(f"{1e3 * g:.1f}" for g in np.diff(t)); order = sorted(range(len(R)), key=lambda i: (R[i][0], R[i][2], R[i][3], float(R[i][4])))
    with open(out, "w", newline="") as g: w = csv.writer(g, lineterminator="\n"); w.writerow(COLUMNS); w.writerows(R[i] for i in order)
    with open(others, "w", newline="") as g: w = csv.writer(g, lineterminator="\n"); w.writerow("file start voice_start voice_gaps_ms second_gaps_ms".split()); w.writerows((R[i][3], R[i][4], f"{Q[i]['voice'][0]:.4f}", ms(Q[i]["voice"]), ms(Q[i]["second"])) for i in order)
    for sea in ("gulf", "pacific"):
        H = [h for c in Q if gulf(c) == (sea == "gulf") for h in c["holes"]]
        if H: print(f"{sea}: {len(H)} holes in the calls that count, clicks put into {sum(a - b >= holes.MORE for *_, a, b in H)}. The places that the pace asks for are more like the caller than those halfway between in {sum(a > b for *_, a, b in H)}")
        n = [sum(gulf(c) == (sea == "gulf") for c in x) for x in (C, loud, dark, own, Q)]
        if n[0]: print(f"{sea}: {n[0]} calls read in {len({c['file'] for c in C if gulf(c) == (sea == 'gulf')})} stretches, {n[1]} of {LOUD:g} dB and more, {n[2]} of them no dolphins, {n[3]} of them no echo of another call, {n[4]} of them past the opening of W01")


def table(calls, others):
    gaps = lambda x: np.array([float(v) for v in x.split()]) / 1e3; R = list(csv.DictReader(open(calls))); O = {(o["file"], o["start"]): o for o in csv.DictReader(open(others))}
    for r in R:
        o = O[r["file"], r["start"]]; r["g"], r["g2"] = gaps(r["gaps_ms"]), gaps(o["second_gaps_ms"]); r["pace"] = W.opening(r["g"])
        end, two, three = float(r["start"]) + r["g"].sum(), float(o["voice_start"]) + gaps(o["voice_gaps_ms"]).sum(), float(r["start"]) + r["g2"].sum(); r["apart"], r["sides"] = abs(end - two) > SAME, (abs(three - end) <= SAME, abs(three - two) <= SAME)
    return R


# misreading, from the made-up calls
def natural(M): return [r for r in M if r["truth"] in WORDS and r["order"] != "lot"]      # in Dominica's order, or going on slowly after the wide gap


def tally(M, way):
    """for every number of the made-up calls: how many of each true word (columns) get each sure word (rows), and how many there are of each true word"""
    T = {n: (np.zeros((3, 3)), np.zeros(3)) for n in dict.fromkeys(r["number"] for r in M)}
    for r in M:
        j = WORDS.index(r["truth"]); T[r["number"]][1][j] += 1
        if good(r) and r[way] in WORDS: T[r["number"]][0][WORDS.index(r[way]), j] += 1
    return np.array([a for a, _ in T.values()]), np.array([n for _, n in T.values()])


def misread(M, way): a, n = tally(M, way); return a.sum(0) / np.maximum(n.sum(0), 1)


def good(r): return r["found"] == "1" and float(r["level"]) >= LOUD


def put_right(n, A):
    """share of right ones among the forecasts, once the misreading A is taken out of the numbers n of calls read as right, wrong and without a forecast"""
    x, _ = nnls(A, np.asarray(n, float)); return x[0] / (x[0] + x[1]) if x[0] + x[1] > 0 else np.nan


def numbers(Q, way): return [sum(r[way] == w for r in Q) for w in WORDS]


def shares(Q, M, way, tries=2000, seed=1):
    """share put right, its 95% limits: whole encounters are drawn again, and the numbers of the made-up calls"""
    g = np.random.default_rng(seed); E = collections.defaultdict(lambda: np.zeros(3))
    for r in Q:
        if r[way] in WORDS: E[r["encounter"]][WORDS.index(r[way])] += 1
    N = np.array(list(E.values())); a, n = tally(M, way); o = []
    for _ in range(tries): i = g.integers(0, len(n), len(n)); o.append(put_right(N[g.integers(0, len(N), len(N))].sum(0), a[i].sum(0) / np.maximum(n[i].sum(0), 1)))
    return put_right(N.sum(0), misread(M, way)), *np.nanpercentile(o, (2.5, 97.5))


def attempt(*made, tries=400, silent=150, forecasts=100):
    """half of the made-up calls gives the table of misreadings, mixtures with a known share are drawn from the other half"""
    M = [r for m in made for r in csv.DictReader(open(m))]
    for sea in dict.fromkeys(r["sea"] for r in M):
        g = np.random.default_rng(3); S = natural([r for r in M if r["sea"] == sea]); print(f"{sea}: share of right forecasts in truth, as read, put right for misreading (middle and 95 of 100 draws)")
        for p in (.3, .5, .7, .8, .9, .95):
            o = []
            for _ in range(tries):
                i = g.permutation(len(S)); a, b = [S[k] for k in i[::2]], [S[k] for k in i[1::2]]; B = {w: [r for r in b if r["truth"] == w] for w in WORDS}; k = round(p * forecasts)
                Q = [B[w][j] for w, n in zip(WORDS, (k, forecasts - k, silent)) for j in g.integers(0, len(B[w]), n)]; Q = [r if good(r) else dict(r, place="") for r in Q]; n = numbers(Q, "place"); o.append((n[0] / max(1, n[0] + n[1]), put_right(n, misread(a, "place"))))
            o = np.array(o); print(f"   {p:.2f}   {np.median(o[:, 0]):.2f}   {np.median(o[:, 1]):.2f} ({np.percentile(o[:, 1], 2.5):.2f} to {np.percentile(o[:, 1], 97.5):.2f})")


# counting
def counting(Q, longest=LONGEST):
    """Q: unit, gaps and pace of every call. For every forecast up to three calls of the same unit that had not slowed at that click (closing.py: time since the first click within 100 ms, pace within 10 ms) and have no more than so many clicks: unit, right or not, share of those that end within two clicks"""
    B = collections.defaultdict(list); o = []
    for u, g, p in Q: B[u].append((g, p))
    for u, G in B.items():
        for g, p in G:
            k = W.forecast(np.r_[0, np.cumsum(g)])[1]
            if k is None: continue
            t = g[:k].sum(); P = [(abs(q[:k].sum() - t) + 4 * abs(r - p), len(q) - k <= 2) for q, r in G if k <= len(q) < longest and q[7:k].max() < W.LONG and abs(q[:k].sum() - t) <= .1 and abs(r - p) <= .01]
            if P: P.sort(key=lambda x: x[0]); o.append((u, len(g) - k <= 2, float(np.mean([h for _, h in P[:3]]))))
    return o


def made_gain(M, way, order):
    """the same comparison on made-up calls of one order: gains as read, gains in truth"""
    L = [r for r in M if r["order"] == order]; row = lambda text: np.array([float(v) for v in text.split()]) / 1e3; o = []
    for q in ([row(r["gaps_ms" if way == "place" else "second_gaps_ms"]) for r in L if good(r)], [row(r["gaps_true_ms"]) for r in L]): o.append(np.array([h - x for _, h, x in counting([("", g, W.opening(g)) for g in q if W.opening(g) is not None])]))
    return o


def again(x, unit, tries=10000, seed=1):
    """means of x when whole units are drawn again"""
    x = np.asarray(x, float); u, i = np.unique(np.array(unit), return_inverse=True); s, n = np.bincount(i, x), np.bincount(i); k = np.random.default_rng(seed).integers(0, len(u), (tries, len(u))); return s[k].sum(1) / n[k].sum(1)


def limits(x, unit): return np.percentile(again(x, unit), (2.5, 97.5))


def verdict(sea, Q, M):
    M = [r for r in M if r["sea"] == sea]; print(f"\n{sea.upper()}: {len(Q)} calls past the opening of W01, {len({r['encounter'] for r in Q})} encounters, {len({r['utc'][:10] for r in Q})} days, {len({r['deployment'] for r in Q})} recorders")
    for w, name in WAYS.items(): c = collections.Counter(r[w] for r in Q); print(f"   {name:32s}" + ", ".join(f"{k} {c[k]}" for k in (*WORDS, "open", "not eligible")))
    f = [r for r in Q if r["place"] in WORDS[:2]]; unit = [r["encounter"] for r in f]; hit = [r["place"] == "right" for r in f]
    few = "too few forecasts, " if len(f) < LEAST or len(set(unit)) < UNITS else ""
    a, b = limits(hit, unit); print(f"   sure forecasts: right {sum(hit)} of {len(f)} = {np.mean(hit):.3f} ({a:.3f} to {b:.3f}) in {len(set(unit))} encounters; clicks left " + ", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(int(r["left"]) for r in f).items())))
    o = [set(r["readings"].split("|")) for r in Q if r["place"] == "open"]; print(f"   with the open ones: right between {sum(hit) + sum('right' in x and 'wrong' not in x for x in o)} and {sum(hit) + sum('right' in x for x in o)} of {len(f) + sum(bool(x & {'right', 'wrong'}) for x in o)}")
    big, most = collections.Counter(unit).most_common(1)[0]; rest = [h for h, u in zip(hit, unit) if u != big]; print(f"   the encounter with most forecasts has {most} of them; without it right {sum(rest)} of {len(rest)}; every encounter counted alike {np.mean([np.mean([h for h, u in zip(hit, unit) if u == e]) for e in set(unit)]):.3f}")
    print("   by recorder: " + ", ".join(f"{d} {sum(r['place'] == 'right' for r in f if r['deployment'] == d)} of {sum(r['deployment'] == d for r in f)}" for d in sorted({r["deployment"] for r in f})))
    low = []; print("   1. does the gap tell more than counting? Every call as read, also the open ones")
    for way, g in (("place", "g"), ("second", "g2")):
        T = counting([(r["encounter"], r[g], r["pace"]) for r in Q]); gain = [h - x for _, h, x in T]; unit = [u for u, *_ in T]
        if len(set(unit)) < 2: print(f"      {WAYS[way]}: {len(T)} forecasts in {len(set(unit))} encounters have calls to compare with, too few"); low.append(np.nan); continue
        c, d = limits(gain, unit); print(f"      {WAYS[way]}: right {sum(h for _, h, _ in T)} of {len(T)}, calls that had not slowed at that click let expect {sum(x for *_, x in T):.1f}, more by {np.mean(gain):+.3f} ({c:+.3f} to {d:+.3f}), {len(set(unit))} encounters")
        U = counting([(r["encounter"], r[g], r["pace"]) for r in Q], 10 ** 6); print(f"         with rows of more than {LONGEST} clicks among those compared: right {sum(h for _, h, _ in U)} of {len(U)}, expected {sum(x for *_, x in U):.1f}, more by {np.mean([h - x for _, h, x in U]):+.3f}")
        for order in ORDERS:
            seen, true = made_gain(M, way, order); e, h = limits(seen, range(len(seen))); print(f"         made-up calls, {ORDERS[order]}: {seen.mean():+.3f} as read ({e:+.3f} to {h:+.3f}, {len(seen)} forecasts), {true.mean():+.3f} in truth ({len(true)})")
            if order == "lot": more = np.percentile(again(gain, unit) - again(seen, range(len(seen)), seed=2), (2.5, 97.5)); low.append(min(c, more[0])); print(f"            the real calls lie {np.mean(gain) - seen.mean():+.3f} higher ({more[0]:+.3f} to {more[1]:+.3f})")
    print(f"      VERDICT 1, {sea}: {few}" + ("too few comparisons" if np.isnan(low).any() else "held" if min(low) > 0 else "undecided, the readers differ" if max(low) > 0 else "not held")); S, tells = [], []; N = natural(M); print("   2. as good as published? Sure words, misreading taken out")
    for way in ("place", "second"):
        A = misread(N, way); ok, no = (A[0, j] / max(A[:2, j].sum(), 1e-9) for j in (0, 1)); tells.append(ok - no); p, c, d = shares(Q, N, way); S.append((p, c, d)); n = numbers(Q, way)
        print(f"      {WAYS[way]}: of the made-up forecasts {100 * ok:.0f} of 100 right ones and {100 * no:.0f} of 100 wrong ones are read as right; real calls {n[0]} right, {n[1]} wrong, {n[2]} without a forecast; put right {p:.3f} ({c:.3f} to {d:.3f})")
    print(f"      VERDICT 2, {sea}: {few}" + ("a reader cannot tell" if min(tells) < TELL else "held" if all(p >= SHARE and c >= LOW for p, c, _ in S) else "fails" if all(d < SHARE for *_, d in S) else "undecided"))
    A = [r["sides"] for r in Q if r["apart"]]; print(f"   3. {len(A)} calls end at another click once the ground's word is left out. The second reader ends with the ground's word in {sum(a and not b for a, b in A)}, with the voice alone in {sum(b and not a for a, b in A)}, elsewhere in {sum(not a and not b for a, b in A)}")


def main(calls, others, *made):
    R, M = table(calls, others), [r for m in made for r in csv.DictReader(open(m))]
    for sea in dict.fromkeys(r["sea"] for r in R): verdict(sea, [r for r in R if r["sea"] == sea], M)


if __name__ == "__main__": collect(*sys.argv[2:6]) if sys.argv[1] == "collect" else attempt(*sys.argv[2:]) if sys.argv[1] == "try" else main(*sys.argv[1:])
