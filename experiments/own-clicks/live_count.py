#!/usr/bin/env python3
"""The forecast at its moment, counted from the tables that live.py wrote. No sound is needed.

    python3 live_count.py live.csv calls.csv others.csv [made-live.csv ...] [silent.csv] [drawn.csv everywhere.csv]

A forecast made live is in time if the wide gap ends with the click just heard. It is sure if every way to read the row so far (words.readings) speaks at the same gap. It is right if at most two
clicks of the row that was read afterwards come later.
"""
import collections, csv, sys
import numpy as np
import count

SURE = "right", "wrong"
NAMES = dict(cut="our reader, nothing added", look="our reader, with a look into the wide gap", second="second reader, told the nine clicks that our reader has at that moment")
WORDS = "right", "wrong", "open", "late", "silent"
ORDERS = dict(count.ORDERS, on="made to go on slowly after the wide gap")
BESIDE = {f"calls of up to {count.LONGEST} clicks in the end, as the plan has it": (count.LONGEST, None), "calls of any length": (np.inf, None), "calls of any length that had begun a minute before or earlier": (np.inf, 60.)}      # which calls serve as comparison: the most clicks that they have in the end, and how many seconds before the forecast's call they began


def word(r, way):
    """right or wrong: a sure forecast in time. open: in time, but a click may be missing. late: the gap was seen only when more clicks had come. silent: no forecast"""
    if not r[way + "_click"]: return "silent"
    if r[way + "_after"] != "0": return "late"
    if r[way + "_sure"] != "1": return "open"
    return "lost" if r[way + "_left"] == "" else "right" if int(r[way + "_left"]) <= 2 else "wrong"


def nearest(P, most=3):
    """P: distance of a call, does it end within two clicks. The share of the nearest ones that do. If several are equally far when the last places are given away, they share them, so that it plays no part how they end"""
    n = min(most, len(P)); edge = sorted(d for d, _ in P)[n - 1]; sure, tied = [h for d, h in P if d < edge], [h for d, h in P if d == edge]; return (sum(sure) + (n - len(sure)) * sum(tied) / len(tied)) / n


def against(R, way, longest, before=None):
    """count.counting with what was known at the moment: for every forecast in time up to three other calls of the encounter that had not slowed when they had as many clicks, with the time since the first click within 100 ms and the pace within 10 ms: encounter, right or not, share of those that ended within two clicks.
    LONGEST: calls with more clicks in the end do not serve as comparison. The plan asks for that, but nobody can know it at the moment, as @antonakulov saw. BEFORE: only calls that had begun so many seconds earlier serve, so that a listener could know how they had ended"""
    B = collections.defaultdict(list); o = []; at = [count.seconds(r["file"]) + float(r["start"]) if before else 0. for r in R]
    for i, r in enumerate(R):
        if int(r["second_clicks" if way == "second" else "clicks"] or 0) > longest: continue
        S = [[float(x) for x in s.split(":")] for s in r[way + "_states"].split()]
        for k, t, p, left in {s[0]: s for s in S[::-1]}.values(): B[r["encounter"], k].append((i, t, p, left))        # the first moment at which the row had so many clicks
    for i, r in enumerate(R):
        if word(r, way) not in ("right", "wrong", "open") or r[way + "_left"] == "": continue
        t, p = float(r[way + "_run_ms"]), float(r[way + "_pace_ms"]); P = [(round(abs(u - t) + 4 * abs(q - p), 6), left <= 2) for j, u, q, left in B[r["encounter"], float(r[way + "_click"]) - 1] if j != i and abs(u - t) <= 100 and abs(q - p) <= 10 and not (before and at[j] > at[i] - before)]
        if P: o.append((r["encounter"], int(r[way + "_left"]) <= 2, nearest(P)))
    return o


def fate(r, q, way):
    """what became of the wide gap at which a reader spoke, in its row of the call q that was read afterwards"""
    t = np.r_[0., np.cumsum(q["g2" if way == "second" else "g"])]; b = float(r[way + "_end_ms"]) / 1e3; a = b - float(r["second_gap_ms"] if way == "second" else r["cut_gaps_ms"].split()[int(r["cut_click"]) - 2]) / 1e3
    if ((t > a + count.SAME) & (t < b - count.SAME)).any(): return "clicks were found in it"
    if max(np.abs(t - a).min(), np.abs(t - b).min()) >= count.SAME: return "a click beside it was dropped"
    return "it stands, but a click may be missing in it" if q["second" if way == "second" else "place"] == "open" else "it stands"


def share(name, hit, unit):
    if not hit: print(f"      {name}: none"); return 0, np.nan, np.nan, 0
    a, b = count.limits(hit, unit) if len(set(unit)) > 1 else (np.nan, np.nan); big, most = collections.Counter(unit).most_common(1)[0]; rest = [h for h, u in zip(hit, unit) if u != big]
    print(f"      {name}: right {sum(hit)} of {len(hit)} = {np.mean(hit):.3f} ({a:.3f} to {b:.3f}) in {len(set(unit))} encounters; without the largest ({most}) {sum(rest)} of {len(rest)}; every encounter alike {np.mean([np.mean([h for h, u in zip(hit, unit) if u == e]) for e in set(unit)]):.3f}"); return np.mean(hit), a, len(hit), len(set(unit))


def gain(name, G, unit):
    if len(set(unit)) < 2: print(f"      {name}: {len(G)} forecasts in {len(set(unit))} encounters have calls to compare with, too few"); return np.nan
    d = [h - x for _, h, x in G]; a, b = count.limits(d, unit); print(f"      {name}: right {sum(h for _, h, _ in G)} of {len(G)}, calls that had not slowed when they had as many clicks let expect {sum(x for *_, x in G):.1f}, more by {np.mean(d):+.3f} ({a:+.3f} to {b:+.3f})"); return a


def crossed(head, rows, T):
    print("      " + head.ljust(20) + "".join(f"{x:>8s}" for x in WORDS) + "   <- live")
    for a in rows: print("      " + a.ljust(20) + "".join(f"{T[a, x]:8d}" for x in WORDS))


def real(sea, Q, R, silent):
    """Q: the calls read afterwards. R: the rows that had nine clicks at some moment live. silent: why a forecast was not made"""
    key = lambda r: (r["file"], r["start"]); at, then = {key(r): r for r in R if r["kind"] == "counted"}, {key(r): r for r in Q}; kinds = collections.Counter(r["kind"] for r in R); known = [r for r in R if r["kind"] != "lost"]; w = collections.Counter(r["whole"] for r in known)
    print(f"\n{sea.upper()}: {len(Q)} calls read afterwards, {kinds['counted']} of them had nine clicks and the opening of W01 at some moment live. {kinds['other']} more rows had, that do not count afterwards, and {kinds['lost']} that cannot be found again")
    keep = {}; print(f"   with the 3.2 s of sound that come after the call the same program gives the row that was read afterwards, click by click, in {w['1']} of {len(known)}, with all the sound that follows in {w['1'] + w['2']}")
    for way, name in NAMES.items():
        print(f"   {name.upper()}"); old = "second" if way == "second" else "place"; T = collections.Counter((r[old], word(at[key(r)], way) if key(r) in at else "silent") for r in Q); T.update(("not counted", word(r, way)) for r in known if r["kind"] == "other")
        crossed("read afterwards", (*count.WORDS, "open", "not counted"), T); lost = [word(r, way) for r in R if r["kind"] == "lost" and r[way + "_click"]]; print(f"      forecasts of rows that cannot be found again: {len(lost)}, sure and in time {lost.count('lost')}")
        sure = [r for r in Q if r[old] in SURE]; n = collections.Counter()
        for r in sure:
            q = at.get(key(r)); x = word(q, way) if q else "silent"; n["same word" if x == r[old] else "other word" if x in SURE else x] += 1
            if x == r[old] and way != "second": n["same click"] += abs(float(q[way + "_end_ms"]) - 1e3 * r["g"][:int(r["forecast_click"]) - 1].sum()) < 1.6
        print(f"      of the {len(sure)} sure forecasts read afterwards {n['same word']} have the same word live" + (f" ({n['same click']} at the same click)" if way != "second" else "") + f", {n['other word']} the other one, {n['open']} are open, {n['late']} come too late, {n['silent']} are not made")
        if way == "cut" and silent: c = collections.Counter(silent[key(r)] for r in sure if key(r) in silent); [print(f"         not made, {x}: {m}") for x, m in c.most_common()]
        f = [r for r in known if word(r, way) in SURE]; new = sum(r["kind"] == "other" or then[key(r)][old] not in SURE for r in f); keep[way] = [share("sure and in time", [word(r, way) == "right" for r in f], [r["encounter"] for r in f])]; print(f"         {new} of these {len(f)} were no sure forecasts afterwards")
        long = [int(r["second_clicks" if way == "second" else "clicks"]) > count.LONGEST for r in f]; print("         " + ", ".join(f"in rows that have {name} {count.LONGEST} clicks in the end right {sum(word(r, way) == 'right' for r, on in zip(f, long) if on == more)} of {long.count(more)}" for more, name in ((False, "up to"), (True, "more than"))))
        if way != "look":
            for x in SURE: T = collections.Counter(fate(r, then[key(r)], way) for r in f if r["kind"] == "counted" and word(r, way) == x); print(f"         what became of the wide gap afterwards, {sum(T.values())} {x} ones that count: " + ", ".join(f"{k} {v}" for k, v in T.most_common()))
        if way == "second": o = [int((np.cumsum(then[key(r)]["g"]) > float(r["second_end_ms"]) / 1e3 + count.SAME).sum()) <= 2 for r in f if r["kind"] == "counted"]; print(f"         held against the row of our reader and not its own, right {sum(o)} of {len(o)} that count")
        if way == "cut": share("the same, with those of rows that cannot be found again as wrong ones", [word(r, way) == "right" for r in R if word(r, way) in (*SURE, "lost")], [r["encounter"] for r in R if word(r, way) in (*SURE, "lost")])
        f = [r for r in known if word(r, way) in (*SURE, "open")]; share("all in time, also the open ones", [int(r[way + "_left"]) <= 2 for r in f], [r["encounter"] for r in f])
        if way != "look":
            print("      against counting, all in time"); keep[way].append({})
            for name, pool in BESIDE.items(): G = against(known, way, *pool); keep[way][1][name] = [G, gain("   beside " + name, G, [u for u, *_ in G])]
    return keep


def everywhere(D, A, R):
    """D: stretches drawn by lot, A: what our reader said there when it was asked at every arrival, R: the rows of live.csv, for which it was asked only around the rows that were read afterwards"""
    tell = lambda T: collections.Counter(word(r, "cut") for r in T if word(r, "cut") in (*SURE, "lost")); mine = lambda r: (r["file"], int(float(r["start"]) // 240)) in {(q["file"], int(q["stretch"])) for q in D}
    a, b = tell(A), tell(filter(mine, R)); have = {(r["file"], r["cut_end_ms"], r["start"]) for r in R}; new = [r for r in A if word(r, "cut") in (*SURE, "lost") and (r["file"], r["cut_end_ms"], r["start"]) not in have]
    print(f"   ASKED AT EVERY ARRIVAL, in {len(D)} stretches of four minutes drawn by lot: {sum(a.values())} sure forecasts in time, {a['right']} right, {a['wrong']} wrong, {a['lost']} of rows that cannot be found again. Asked only around the rows that were read afterwards: {sum(b.values())}, {b['right']} right, {b['wrong']} wrong, {b['lost']} of rows that cannot be found again. Not among them: {len(new)}")


def made(M, Q, R, keep):
    """the made-up calls, whose end is known. A click of theirs counts if it is an arrival at all"""
    tell = lambda r, way: {"silent": "no forecast"}.get(word(r, way), word(r, way)); at = {(r["file"], r["start"]): r for r in R if r["kind"] == "counted"}; more = lambda G: [h - x for _, h, x in G]
    print(f"   MADE-UP CALLS HEARD LIVE: {len(M)}, {sum(map(count.good, M))} of them found and of {count.LOUD:g} dB and more. In truth: what W01 says about the clicks that were laid into the sound")
    for way, name in NAMES.items():
        print(f"   {name.upper()}"); crossed("in truth", (*count.WORDS, "not eligible"), collections.Counter((r["truth"], word(r, way)) for r in M)); f = [r for r in M if count.good(r) and word(r, way) in SURE]
        for order in ("as", "on", "lot"):
            o = [r for r in f if r["order"] == order]; a, b = [word(r, way) == "right" for r in o], [int(r[way + "_true"]) <= 2 for r in o]
            print(f"      {ORDERS[order]}: {len(o)} sure and in time, right by the row read afterwards {sum(a)}, by the clicks that were laid in {sum(b)}, the two agree in {sum(x == y for x, y in zip(a, b))}")
        if way == "look": continue
        print("      gaps in an order drawn by lot, against counting")
        for name, (longest, before) in BESIDE.items():                                            # a made-up call has no others before it, there all of them serve
            N = against([dict(r, encounter="") for r in M if count.good(r) and r["order"] == "lot"], way, longest); G = keep[way][1][name][0]
            if not before: gain("   beside " + name, N, range(len(N)))
            c, d = np.percentile(count.again(more(G), [u for u, *_ in G]) - count.again(more(N), range(len(N)), seed=2), (2.5, 97.5)); print(f"            the real calls{' beside ' + name if before else ''} lie {np.mean(more(G)) - np.mean(more(N)):+.3f} higher ({c:+.3f} to {d:+.3f})"); keep[way][1][name].append(c)
        X = count.natural([dict(r, x=tell(r, way)) for r in M]); Y = [dict(r, x=tell(at.get((r["file"], r["start"]), collections.defaultdict(str)), way)) for r in Q] + [dict(r, x=tell(r, way)) for r in R if r["kind"] == "other"]
        A = count.misread(X, "x"); ok, no = (A[0, j] / max(A[:2, j].sum(), 1e-9) for j in (0, 1)); p, low, high = count.shares(Y, X, "x"); keep[way] += [ok - no, p, low]
        print(f"      of the made-up forecasts {100 * ok:.0f} of 100 right ones and {100 * no:.0f} of 100 wrong ones are read as right live; the real calls, put right for that: {p:.3f} ({low:.3f} to {high:.3f})")


def verdict(sea, keep):
    """what the dated note of the plan asks for. Only the first line is the verdict, the others show what is missing beside other calls"""
    for name in BESIDE:
        (share, low, n, units), *_ = keep["cut"]; no = []
        if n < count.LEAST or units < count.UNITS: no.append(f"only {n} forecasts in {units} encounters")
        if not (share >= count.SHARE and low >= count.LOW): no.append("our reader as read")
        for way in ("cut", "second"):
            _, beside, tells, p, low = keep[way]; _, counting, lot = beside[name]; reader = NAMES[way].split(",")[0]
            for good, what in ((tells >= count.TELL, "cannot tell"), (p >= count.SHARE and low >= count.LOW, "with its misreading taken out"), (counting > 0, "against counting"), (lot > 0, "against an order drawn by lot")):
                if not good: no.append(f"{reader} {what}")
        print(f"      beside {name} not reached: " + ("; ".join(no) or "nothing") if BESIDE[name] != (count.LONGEST, None) else f"   AT ITS MOMENT, {sea}: " + ("stays open. Not reached: " + "; ".join(no) if no else "all bars reached"))


def main(live, calls, others, *more):
    L = list(csv.DictReader(open(live))); C = count.table(calls, others); T = [r for m in more for r in csv.DictReader(open(m))]; M = [r for r in T if "truth" in r]; A = [r for r in T if "whole" in r]; D = [r for r in T if "stretch" in r]; silent = {(r["file"], r["start"]): r["reason"] for r in T if "reason" in r}
    for sea in dict.fromkeys(r["sea"] for r in C):
        Q, R, S = ([r for r in x if r["sea"] == sea] for x in (C, L, M)); keep = real(sea, Q, R, silent)
        if D: everywhere([r for r in D if (r["deployment"][:3] == "dep") == (sea == "gulf")], [r for r in A if r["sea"] == sea], R)
        if S: made(S, Q, R, keep); verdict(sea, keep)


if __name__ == "__main__": main(*sys.argv[1:])
