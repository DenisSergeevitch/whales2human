#!/usr/bin/env python3
"""What stands beside the count of next.py, all of it without a vote: every call with the reason why it counts or not, every encounter with its own step, the places, how fast a caller's voice would have to change, and how many next calls sound alike.

    python3 beside.py calls.csv voices.csv alone.csv looks.csv [dswp-2014-2016-retagged-maor-2025.csv] > beside.txt      -> every-call.csv, encounters.csv

Several tables of a kind are given with commas between them. The last one is source S19A of SOURCES.md. With it Dominica is counted once more with calls of 5 to 9 clicks only, as our finder takes them.
"""
import csv, datetime, sys
import numpy as np
import next as nx

PLACES = {"phr_a": "Pearl and Hermes A", "phr_b": "Pearl and Hermes B", "hawaii_k": "Kona", "kauai_a": "Kauai", "saipan_a": "Saipan", "cross_a": "Cross Seamount", "amsam_a": "American Samoa"}
STEPS = (-.4, -.2, 0, .2, .4, .6, .8, 1., 1.4)
place = lambda d: PLACES[d.rsplit("_", 1)[0]]
utc = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
lim = lambda v: "{:+.0f} to {:+.0f}".format(*(100 * x for x in nx.limits(v[1:])))


def reasons(calls, voices, C, w, out):
    """Every call of the table with the reason why it counts or not."""
    S, L, near = C.next & C.near(nx.SHORT), C.next & C.near(nx.LONG), C.next & (C.quiet < nx.SHORT[0]); of = {r["d"] + " " + r["name"]: i for i, r in enumerate(C.R)}; has = {(r["deployment"], r["file"], r["start"]) for r in nx.tables(voices)}; o = []
    s, l, n = (set(C.i[k]) | set(C.j[k]) for k in (S, L, near))
    for r in nx.tables(calls):
        i = of.get(f"{r['deployment']} {r['file']}@{float(r['start']):.4f}")
        if r["deployment"] in out: why = "no: recorder without a vote"
        elif (r["deployment"], r["file"], r["start"]) not in has: why = "no: main pulse changes within the call, no voice"
        elif i is None: why = "no: echo of another call"
        elif i not in s and i not in l: why = "no: less than .6 s from the next call" if i in n else "no: more than 10 s from any other call"
        elif not w[C.at[i]]: why = "no: its encounter has no pair of the other kind"
        else: why = "yes: " + " and ".join([x for x, k in (("short pause", s), ("long pause", l)) if i in k])
        o.append([r["deployment"], r["file"], r["start"], "" if i is None else C.at[i] + 1, why])
    return o


def encounters(C, r):
    """Every encounter: its pairs and, where it has both kinds, its own shares between what calls minutes apart have in all encounters and what one whale keeps."""
    o, k0, k1, ks, kl = [], r["ratio"]["later"][0], None, r["own"]["short"][0], r["own"]["long"][0]
    for e in range(C.n):
        i = np.flatnonzero(C.at == e); q = [C.next & C.near(p) & (C.of == e) for p in (nx.SHORT, nx.LONG)] + [C.near(nx.LATER) & (C.of == e)]; like = [C.like[k].sum() / max(C.top[k].sum(), 1e-9) if k.any() else np.nan for k in q]; both = q[0].any() and q[1].any(); a, b = (like[0] - k0) / (ks - k0), (like[1] - k0) / (kl - k0)
        weak = both and min(C.top[k].mean() for k in q[:2]) < .2
        o.append(dict(encounter=e + 1, place=place(C.where[i[0]]), deployment=C.where[i[0]], begin_utc=utc(C.start[i[0]]), hours=round((C.start[i[-1]] - C.start[i[0]]) / 3600, 1), calls=len(i), short_pairs=int(q[0].sum()), long_pairs=int(q[1].sum()), weight=round(float(r["w"][e]), 2), like_short=like[0] if q[0].any() and C.top[q[0]].mean() >= .2 else np.nan, like_long=like[1] if q[1].any() and C.top[q[1]].mean() >= .2 else np.nan, like_minutes=like[2], same_short=a if both and not weak else np.nan, same_long=b if both and not weak else np.nan, step=b - a if both and not weak else np.nan, why="counts" + (", halves too unlike to read its own step" if weak else "") if both else "no pair of next calls" if not q[0].any() and not q[1].any() else "only short pauses" if q[0].any() else "only long pauses"))
    return o


def copies(C):
    """Next calls within ten seconds that repeat the call before click by click at one lag, all clicks but one: a late echo, sent to and fro between sea floor and surface once more, would do that."""
    from who import lag
    o = []
    for k in np.flatnonzero(C.next & C.near((nx.SHORT[0], nx.LONG[1]))): a, b = C.R[C.i[k]], C.R[C.j[k]]; n, _ = lag(a, b); o.append(n >= max(4, min(len(a["t"]), len(b["t"])) - 1))
    return sum(o), len(o)


def dominica(path):
    """Steps off Dominica by tag, with calls of 4 clicks or more and with 5 to 9 only, as the finder takes them."""
    import dominica as d
    text = []; S = d.load(path); n = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if r["Whale"].strip() and r["nClicks"]: n[r["Tag"], r["REC"], float(r["TsTo"]), r["Whale"]] = int(float(r["nClicks"]))
    F = {k: [x for x in v if 5 <= n[(*k, x[0], x[2])] <= 9] for k, v in S.items()}; g = np.random.default_rng(0)
    for name, T in (("four clicks or more", S), ("5 to 9 clicks", F)):
        tag, q, same = d.pairs(T, 1, g); a, b, m, l = d.shares(q, same); u = sorted(set(tag)); W = {t: [(((q >= x) & (q < y) & (tag == t)).sum(), same[(q >= x) & (q < y) & (tag == t)].sum()) for x, y in (d.SHORT, d.LONG)] for t in u}; X = np.array([W[t] for t in u], float); D = X[g.integers(0, len(u), (10000, len(u)))].sum(1); A, B = (np.r_[0, D[:, k, 1] / D[:, k, 0]] for k in (0, 1)); f = lambda v: "{:.0%} to {:.0%}".format(*nx.limits(v[1:]))
        text.append(f"   {name}: the same role next in {a:.0%} after short pauses ({f(A)}; {m} pairs) and in {b:.0%} after long ones ({f(B)}; {l} pairs), step {100 * (b - a):+.0f} points ({lim(B - A)}), {len(u)} tags drawn as wholes")
    return text


def main(calls, voices, alone, looks, table=None):
    words = nx.tables(looks); out = nx.no_vote(words); C = nx.Calls(calls, voices, None, out); A = nx.Alone(alone, nx.voters(words)); r = nx.step(C, A); w, R, own = r["w"], r["ratio"], r["own"]
    # every call
    o = reasons(calls, voices, C, w, out); f = csv.writer(open("every-call.csv", "w", newline=""), lineterminator="\n"); f.writerow(["deployment", "file", "start", "encounter", "counts"]); f.writerows(o); why = [x[4] for x in o]; print(f"Every call, {len(o)} in all:"); [print(f"   {why.count(k):5}  {k}") for k in sorted(set(why), key=lambda k: (k[:3] == "no:", -why.count(k)))]
    # every encounter
    E = encounters(C, r); f = csv.DictWriter(open("encounters.csv", "w", newline=""), E[0], lineterminator="\n"); f.writeheader(); f.writerows({k: ("" if isinstance(v, float) and np.isnan(v) else f"{v:.2f}" if isinstance(v, float) and k not in ("hours", "weight") else v) for k, v in e.items()} for e in E)
    G = [e for e in E if e["why"].startswith("counts")]; own_step = [e for e in G if e["why"] == "counts"]; print(f"\nEncounters: {len(E)}, {len(G)} count. The others: " + ", ".join(f"{sum(e['why'] == k for e in E)} with {k}" for k in ("only short pauses", "only long pauses", "no pair of next calls")))
    print(f"   its own step can be read in {len(own_step)}: below 0 in {sum(e['step'] < 0 for e in own_step)}, above 0 in {sum(e['step'] > 0 for e in own_step)}, above +36 in {sum(e['step'] > .36 for e in own_step)}. Weights of all {len(G)}: {sum(e['weight'] for e in own_step if e['step'] < 0):.0f} below, {sum(e['weight'] for e in own_step if e['step'] > 0):.0f} above, {sum(e['weight'] for e in G if e not in own_step):.0f} cannot be read")
    # places
    print("\nBy place, the same count in each:"); P = np.array([e["place"] for e in E])
    for p in sorted(set(P[w > 0]), key=lambda p: -(w[P == p]).sum()):
        q = nx.step(C, A, 4000, (P == p)[C.of]); n = int((q["w"] > 0).sum()); D = sorted({e["deployment"] for e in G if e["place"] == p}); print(f"   {p}: {n} encounter{'s' * (n > 1)} at {', '.join(D)}, {sum(e['short_pairs'] for e in G if e['place'] == p)} and {sum(e['long_pairs'] for e in G if e['place'] == p)} pairs, " + (f"the same whale next in {q['short'][0]:.0%} and {q['long'][0]:.0%}, step {100 * q['step'][0]:+.0f} ({lim(q['step'])})" if n > 3 else "too few to say anything"))
    # parts of the calls
    gaps = {f"{q['deployment']} {q['file']}@{float(q['start']):.4f}": np.array([float(g) for g in q["gaps"].split()]) for q in nx.tables(calls)}; G2 = [gaps[f"{c['d']} {c['name']}"] for c in C.R]; even = np.array([g.max() <= 2 * g.min() for g in G2]); slow = np.array([g[-1] > 2.5 * g[0] for g in G2]); loud = np.array([c["s"] >= 28 for c in C.R]); clear = C.half >= .5; i, j = C.i, C.j; print("\nThe same count on parts of the calls, chosen after the count: a pair belongs to a part if both of its calls do")
    for name, k in (("even calls, longest gap at most twice the shortest", even), ("calls that slow down, last gap more than 2.5 times the first", slow), ("28 dB or more over the noise", loud), ("less than 28 dB", ~loud), ("a clear voice, halves alike by .5 or more", clear)): q = nx.step(C, A, 4000, k[i] & k[j]); print(f"   {name}: {int((q['w'] > 0).sum())} encounters, {q['pairs'][0]} and {q['pairs'][1]} pairs, the same whale next in {q['short'][0]:.0%} ({nx.limits(q['short'][1:])[0]:.0%} to {nx.limits(q['short'][1:])[1]:.0%}) and {q['long'][0]:.0%}, step {100 * q['step'][0]:+.0f} ({lim(q['step'])})")
    busy = np.array([((np.abs(C.start - t) < 60) & (C.where == d)).sum() - 1 for t, d in zip(C.start, C.where)]); busy = (busy[i] + busy[j]) / 2; print("\nHow many calls there are around: other calls within a minute of the two, in the middle of both")
    for a, b in ((0, 4), (4, 9), (9, 1000)): q = nx.step(C, A, 4000, (busy >= a) & (busy < b)); print(f"   {f'{a} to {b - 1}' if b < 1000 else f'{a} or more'}: {int((q['w'] > 0).sum())} encounters, {q['pairs'][0]} and {q['pairs'][1]} pairs, the same whale next in {q['short'][0]:.0%} and {q['long'][0]:.0%}, step {100 * q['step'][0]:+.0f} ({lim(q['step'])})")
    # how fast would a voice have to change
    print(f"\nHow much of its voice would a caller have to lose? One that clicks alone keeps {own['short'][0]:.2f} over the short pauses and {own['long'][0]:.2f} over the long ones. If a caller kept over a long pause only")
    for k in (own["long"][0], .75, .7, .65, .6, .55, .5): z = (R["long"] - R["later"]) / np.maximum(k * own["long"] / own["long"][0] - R["later"], .05); s = z - r["short"]; print(f"   {k:.2f}: the same whale next in {z[0]:.0%} after long pauses, step {100 * s[0]:+.0f} points ({lim(s)}), {'no step like the one off Dominica' if nx.limits(s[1:])[1] < nx.HALF else 'undecided'}")
    # late echoes
    print("\nIs the next call the call before once more? Next calls .6 to 10 s later that repeat it click by click: {} of {} in the Pacific, {} of {} in the Gulf".format(*copies(C), *copies(nx.Calls("gulf.csv", "gulf-voices-1.csv,gulf-voices-2.csv"))))
    # one whale?
    L = np.array([e["like_minutes"] for e in E]); L = np.where(np.isnan(L), 0, L); one = L > .5; q = [C.near(nx.LATER), C.next & C.near(nx.SHORT), C.next & C.near(nx.LONG)]; f = lambda k: f"{C.like[k & one[C.of]].sum() / max(C.top[k & one[C.of]].sum(), 1e-9):.2f} ({(k & one[C.of]).sum()} pairs)"; print(f"\nCan a caller keep its voice for minutes? In {one.sum()} encounters calls 1 to 5 minutes apart have more than half of the likeness of two halves, perhaps because one whale calls there: {f(q[0])}, next calls after short pauses {f(q[1])}, after long ones {f(q[2])}")
    # how many sound alike
    good = C.top > .3; print(f"\nNext calls by likeness, in parts of what two halves have (only pairs whose halves have .3 or more, in encounters that count)\n   {'':22}   pairs " + " ".join(f"{a:4.1f} to {b:3.1f}" for a, b in zip(STEPS, STEPS[1:])))
    for name, k in (("after .6 to 2.5 s", q[1]), ("after 2.5 to 10 s", q[2]), ("calls 1 to 5 min apart", q[0]), ("two calls at once", C.next & (C.quiet < 0))): k = k & good & ((w > 0)[C.of] | (C.quiet < 0)); h = np.histogram(np.clip(C.like[k] / C.top[k], STEPS[0], STEPS[-1] - .01), STEPS)[0]; print(f"   {name:22} {k.sum():7} " + " ".join(f"{x:11.0%}" for x in h / h.sum()))
    if table: print("\nOff Dominica, by the labels of T-1268:"); [print(t) for t in dominica(table)]


if __name__ == "__main__": main(*sys.argv[1:])
