#!/usr/bin/env python3
"""A blind look at calls: only the first nine clicks are marked, how does the call go on?

    python3 look.py draw calls.csv others.csv LIST.csv S01.csv KEEP    draws calls by lot into KEEP/look_NN.png, three on a sheet; KEEP/look_key.csv says which call is which and stays shut until looks.csv is written
    python3 look.py count calls.csv others.csv KEEP                    puts looks.csv beside the words of the readers

By lot, in each sea: 10 calls whose forecast reads as right and 10 that read as wrong, sure ones; 10 more calls that end at another click once the ground's word is left out; at most 2 of one kind from
one encounter; and 4 made-up calls whose end is known. All shuffled.
looks.csv: number, sure (1 or 0), further (times in ms after click nine at which the eye sees further clicks of the same whale).
"""
import collections, csv, pathlib, pickle, sys
import numpy as np
import listen, made_up, words as W

HERE = pathlib.Path(__file__).resolve().parent
EACH, MOST, MADE, FROM = 10, 2, 4, 5000           # calls of each word and sea, of one encounter at most, made-up calls of each sea, number of the first of these
ROW, ROWS, BEFORE = .9, 3, .15                    # s in a row, rows for a call, s before the first click
NEAR = .015                                       # s: the eye and a reader mean the same click


def ends(r, o):
    """s from click nine to the last click: with the ground's word, by the voice alone, second reader"""
    total = lambda text: sum(float(x) for x in text.split()) / 1e3; nine = float(r["start"]) + sum(float(x) for x in r["gaps_ms"].split()[:8]) / 1e3
    return float(r["start"]) + total(r["gaps_ms"]) - nine, float(o["voice_start"]) + total(o["voice_gaps_ms"]) - nine, float(r["start"]) + total(o["second_gaps_ms"]) - nine


def draw(calls, others, table, source, keep):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    g = np.random.default_rng(26); R = list(csv.DictReader(open(calls))); keep = pathlib.Path(keep); L = []; O = {(o["file"], o["start"]): o for o in csv.DictReader(open(others))}
    for r in R: a, b, _ = ends(r, O[r["file"], r["start"]]); r["apart"] = abs(a - b) > .0015
    for sea in ("gulf", "pacific"):
        for word in ("right", "wrong", "apart"):
            drawn = {id(l[2]) for l in L}; n = collections.Counter(); Q = [r for r in R if r["sea"] == sea and id(r) not in drawn and (r["apart"] if word == "apart" else r["place"] == word)]; got = 0
            for i in g.permutation(len(Q)):
                if n[Q[i]["encounter"]] < MOST and got < EACH: n[Q[i]["encounter"]] += 1; got += 1; L.append((word, sea, Q[i]))
        L += [("made", sea, (FROM + i, made_up.ORDERS[i % 3])) for i in range(MADE)]
    made_up.DONORS = pickle.load(open(keep / "donors.pkl", "rb")); made_up.GAPS = made_up.times(source); made_up.CONTOURS = made_up.contours(); key = []; P = []
    for i in g.permutation(len(L)):
        kind, sea, r = L[i]
        if kind != "made":
            w = listen.sea(r["deployment"]); name, size = listen.files(r["deployment"])[r["file"]]; T = float(r["start"]) + np.r_[0, np.cumsum([float(x) for x in r["gaps_ms"].split()])] / 1e3
            x, t0 = w.sound(name, size, max(0, T[0] - 1), T[8] + 4); y = listen.flat(x, w); key.append((len(key) + 1, kind, sea, r["file"], r["start"], ""))
        else:
            made_up.HOSTS = [(q["deployment"], q["file"], float(c)) for q in csv.DictReader(open(table)) if (q["deployment"][:3] == "dep") == (sea == "gulf") for c in q["calls"].split()]
            w, x, T, _, o = made_up.make(sea, *r); y = listen.flat(x, w); t0 = 0.; key.append((len(key) + 1, kind, sea, o["host"], f"{T[0]:.4f}", W.judge(T)[2] + "|" + " ".join(f"{1e3 * (t - T[8]):.0f}" for t in T[9:])))
        noise = np.median(np.median(np.abs(y[:len(y) // 2000 * 2000].reshape(-1, 2000)), 1) / .6745) ** 2; e = 10 * np.log10(np.maximum(np.convolve(y.astype(float) ** 2, np.ones(10) / 10, "same") / noise, 1e-3)); P.append((e, w.F4, t0, T[:9]))
    for s in range(0, len(P), 3):
        fig, ax = plt.subplots(3 * ROWS, 1, figsize=(17, 11.5)); fig.subplots_adjust(.03, .025, .995, .985, hspace=.42)
        for j in range(3 * ROWS):
            a = ax[j]
            if s + j // ROWS >= len(P): a.axis("off"); continue
            e, fs, t0, T = P[s + j // ROWS]; u0 = T[0] - BEFORE + ROW * (j % ROWS); i0 = max(0, int((u0 - t0) * fs)); z = e[i0:int((u0 + ROW - t0) * fs)]; z = z[:len(z) // 10 * 10].reshape(-1, 10).max(1); x = 1e3 * (t0 + (i0 + 10 * np.arange(len(z))) / fs - T[8])
            a.fill_between(x, 5, np.maximum(z, 5), color="#444", lw=0); a.set_xlim(1e3 * (u0 - T[8]), 1e3 * (u0 + ROW - T[8])); a.set_ylim(5, 55); a.set_xticks(np.arange(np.ceil(1e3 * (u0 - T[8]) / 50) * 50, 1e3 * (u0 + ROW - T[8]), 50)); a.grid(axis="x", color="#ddd", lw=.6); a.tick_params(labelsize=7, pad=1); a.set_yticks([20, 40])
            m = 1e3 * (T - T[8]); m = m[(m >= a.get_xlim()[0]) & (m < a.get_xlim()[1])]; a.plot(m, np.full(len(m), 52), "v", color="#1f5fbf", ms=6)
            if j % ROWS == 0: a.set_title(f"call {s + j // ROWS + 1}", loc="left", fontsize=10, pad=2, fontweight="bold")
        fig.savefig(keep / f"look_{s // 3 + 1:02d}.png", dpi=95); plt.close(fig)
    with open(keep / "look_key.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("number kind sea file start truth".split()); w.writerows(key)
    print(len(P), "calls on", (len(P) + 2) // 3, "sheets")


def count(calls, others, keep):
    R = {(r["file"], r["start"]): r for r in csv.DictReader(open(calls))}; O = {(o["file"], o["start"]): o for o in csv.DictReader(open(others))}; K = {k["number"]: k for k in csv.DictReader(open(pathlib.Path(keep) / "look_key.csv"))}
    o = collections.defaultdict(collections.Counter); side = collections.defaultdict(collections.Counter); other = collections.defaultdict(collections.Counter); out = []
    for l in csv.DictReader(open(HERE / "looks.csv")):
        k = K[l["number"]]; more = [float(x) / 1e3 for x in l["further"].split()]; r = R.get((k["file"], k["start"])); nine = np.r_[0, np.cumsum([float(x) for x in r["gaps_ms"].split()][:8])] / 1e3 if r else np.arange(9) * .045; eye = W.judge(np.r_[nine, nine[8] + np.array(more)])[2]
        known = r["place"] if r else k["truth"].split("|")[0]; second = r["second"] if r else ""; other[k["sea"]][known != eye] += k["kind"] in ("right", "wrong") and l["sure"] == "1"; o[k["kind"], k["sea"]][known, eye if l["sure"] == "1" else "not sure"] += 1; end = ""
        if r:
            a, b, _ = (abs(x - max(more, default=0)) <= NEAR for x in ends(r, O[k["file"], k["start"]])); end = "both" if a and b else "with the ground" if a else "by the voice" if b else "neither"; side[k["kind"], k["sea"]][end if l["sure"] == "1" else "not sure"] += 1
        out.append((l["number"], k["kind"], k["sea"], k["file"], k["start"], known, second, eye, end, l["sure"], l["further"]))
    names = dict(right="calls whose forecast reads as right", wrong="calls whose forecast reads as wrong", apart="calls that end elsewhere without the ground's word", made="made-up calls, truth")
    for (kind, sea), c in sorted(o.items()): print(f"{sea}, {names[kind]}"); [print(f"   {a:12s} by eye {b:12s} {n}") for (a, b), n in sorted(c.items())]; [print(f"      the eye ends where the reading ends {a:16s} {n}") for a, n in side[kind, sea].most_common()]
    for sea, c in other.items(): print(f"{sea}: the eye is sure of {c[0] + c[1]} calls read as right or wrong and gives another word in {c[1]}, " + ("more than" if c[1] > (c[0] + c[1]) / 4 else "not more than") + " one of four")
    with open(HERE / "looked.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("number kind sea file start known second eye eye_ends_as sure further".split()); w.writerows(out)


if __name__ == "__main__": draw(*sys.argv[2:7]) if sys.argv[1] == "draw" else count(*sys.argv[2:5])
