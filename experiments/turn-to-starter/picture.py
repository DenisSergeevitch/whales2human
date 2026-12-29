"""The picture of the page. Run from the root of the repository

    python3 picture.py CLICKS LIST.json BEFORE AFTER OUT.png     LIST.json, BEFORE and AFTER of the even weeks, from gate.py and other.py

Left: one beginning, chosen by rule. Of those with a faint train, no noise, no click of the tables within 6 degrees in the minute before, a rhythm that goes on and a train that runs from the first 10 s of the minute on, as 78% of them do, the one whose score lies in the middle.
Right: how often a faint train lies before, by the loudness of the beginner, and how often in directions 12 and 16 degrees beside it"""
import json, pathlib, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, other, train
from gate import LIMIT, NAME, SPOT, rows, unit, week
from tracks import angle, recordings

HERE, FS = pathlib.Path(__file__).parent, train.FS
BLUE, GRAY, INK, SOFT = "#2a78d6", "#b9b7b0", "#0b0b0b", "#52514e"
LOUD = ((11.8, 14, "under 14"), (14, 16, "14 to 16"), (16, 18, "16 to 18"), (18, 22, "18 to 22"), (22, 99, "22 or more"))


def example(clicks, list_, before, after):
    early = {(r["recording"], round(float(r["begin"]), 2)) for r in rows(HERE / "results/even/beginnings.csv.gz") if r["turned"] == "0" and r["first"] and float(r["first"]) < 10}
    M = [r for r in rows(HERE / "results/marks.csv") if (r["recording"], round(float(r["begin"]), 2)) in early and r["weeks"] == "even" and r["faint_train_before"] == "yes" and r["after_noise"] == "no" and r["clicks_before"] == "0" and r["rhythm_goes_on"] == "yes"]; M.sort(key=lambda r: float(r["score"])); m = M[len(M) // 2]
    b = next(b for b in json.load(open(list_))["beginnings"] if b["recording"] == m["recording"] and abs(b["begin"] - float(m["begin"])) < .006); g = unit(b["bearing"], b["height"]); v = train.axes(g, b["recording"]); n, t, u = next((n, t, u) for n, t, u, *_ in recordings(pathlib.Path(clicks), NAME) if n == b["recording"])
    own = t[angle(u, g) < 6] - b["begin"]; out = []
    for y, a, z in ((gate.before(pathlib.Path(before), b), 1, 60.95), (train.band(np.load(pathlib.Path(after) / f"a-{n}-{b['begin']:.2f}.npy"))[:, FS:], .99, 51)):
        F, rest = train.ratio(y, v); on = other.chain(y, v, b["pace"], a, z)[1]; out.append((on, 10 * np.log10([F[int(round(x * FS))] for x in on])))
    x = np.r_[out[0][0] - 61, out[1][0] - 1]; return m, x, np.r_[out[0][1], out[1][1]], np.array([np.min(abs(own - q)) < .03 for q in x])


def shares():
    key = lambda r: (r["recording"], round(float(r["begin"]), 2)); hit = lambda r: float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT; R, N = [], []
    for half in ("odd", "even"): R += [r for r in rows(HERE / f"results/{half}/beginnings.csv.gz") if r["turned"] == "0"]; N += [r for r in rows(HERE / f"results/{half}/near.csv.gz") if abs(int(r["degrees"])) in (12, 16)]
    loud = {key(r): float(r["loud"]) for r in R}; g = np.random.default_rng(0); W = sorted({week(r["recording"]) for r in R})
    for lo, hi, name in LOUD:
        f = [(week(r["recording"]), hit(r)) for r in R if lo <= float(r["loud"]) < hi]; b = [hit(r) for r in N if lo <= loud[key(r)] < hi]; by = {w: [h for q, h in f if q == w] for w in W}
        d = [np.mean([h for w in g.choice(W, len(W)) for h in by[w]]) for _ in range(2000)]; yield name, len(f), np.mean([h for _, h in f]), *np.percentile(d, (2.5, 97.5)), np.mean(b), len(b)


if __name__ == "__main__":
    m, x, y, known = example(*sys.argv[1:5]); plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#d5d3cc", "font.family": "DejaVu Sans"})
    print("the example:", m); print("clicks of the train before", int((x < -.02).sum()), "of them in the tables", int((known & (x < -.02)).sum()), "after", int((x >= -.02).sum()), "in the tables", int((known & (x >= -.02)).sum()))
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 4.9), width_ratios=(1.45, 1), dpi=130)
    a.axvline(0, color="#d5d3cc", lw=1); a.scatter(x[~known], y[~known], s=26, color=GRAY, edgecolor="white", linewidth=.6, label="found only by adding up the four hydrophones"); a.scatter(x[known], y[known], s=26, color=BLUE, edgecolor="white", linewidth=.6, label="in the click tables"); a.set_xlim(-61, 51)
    a.set_xlabel("seconds from the first click in the tables"); a.set_ylabel("loudness in that direction, dB over the rest"); a.legend(frameon=False, loc="upper left", fontsize=10); a.set_ylim(0, max(y) * 1.22); a.set_title(f"One beginning: {m['recording'][:4]}-{m['recording'][4:6]}-{m['recording'][6:8]} {m['recording'][9:11]}:{m['recording'][11:13]} UTC", loc="left", fontsize=12, color=INK)
    S = list(shares()); [print(f"{n} dB: {k} beginnings, a faint train before {p:.0%} ({lo:.0%} to {hi:.0%}), beside {q:.0%} of {c}") for n, k, p, lo, hi, q, c in S]; i = np.arange(len(S)); p = np.array([s[2] for s in S])
    b.bar(i, 100 * p, .62, color=BLUE, label="before the beginning"); b.vlines(i, [100 * s[3] for s in S], [100 * s[4] for s in S], color=INK, lw=1.2); b.scatter(i, [100 * s[5] for s in S], s=60, marker="D", color="white", edgecolor=INK, linewidth=1.4, zorder=3, label="12 and 16 degrees beside it")
    b.set_xticks(i, [f"{s[0]}\n({s[1]})" for s in S]); b.set_ylim(0, 100); b.set_yticks((0, 25, 50, 75, 100), [f"{q}%" for q in (0, 25, 50, 75, 100)]); b.set_xlabel("loudness of the beginner in the tables, dB (beginnings)"); b.legend(frameon=False, loc="upper right", fontsize=10); b.set_title("A faint train is found", loc="left", fontsize=12, color=INK)
    for q in (a, b): q.spines[["top", "right"]].set_visible(False); q.grid(axis="y", color="#ecebe6", lw=.8); q.set_axisbelow(True)
    fig.tight_layout(w_pad=3); fig.savefig(sys.argv[5])
