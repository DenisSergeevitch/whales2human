#!/usr/bin/env python3
"""Looked at after the score, no verdict: what the loud nights did to it, and the recordings made after the lifting.

  beside.py nights OUT       from the tables of summer.py
  beside.py noise PIECES OUT how loud the sea is between the clicks, by thirds of an octave, day and night, at VAC2018-506
  beside.py draw OUT FIGURE  the figure of the page"""
import collections
import csv
import gzip
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import summer
from summer import LIFTED, PIECE, ROW, night_of

NAME, LATE = "VAC2018-506", "VAC2019-510"
BANDS = [315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150]            # Hz, middles of thirds of an octave


def nights(out):
    quiet = summer.limits(out)[0][NAME]; night, day, gate = ([r for r in summer.read(out, w) if r["recorder"] == NAME] for w in ("night", "day", "gate")); middle = lambda x: f"{np.median([r['background'] for r in x]):.1f} dB"; row = lambda x: f"{sum(r['row'] >= ROW for r in x)} of {len(x)}"
    print(f"{NAME}, middle background: gate, by day {middle(gate)}, July by day {middle([r for r in day if r['recording'][4:6] == '07'])}, August by day {middle([r for r in day if r['recording'][4:6] == '08'])}, July by night {middle([r for r in night if night_of(r['recording'])[5:7] == '07'])}, August by night {middle([r for r in night if night_of(r['recording'])[5:7] == '08'])}. Usable up to {quiet:.1f} dB")
    by = collections.defaultdict(list); half = collections.defaultdict(list)
    for r in night: k = night_of(r["recording"]); by[k].append(r); half[k[5:7] + (", 1 to 15" if k[8:] < "16" else ", from 16")].append(r)
    for k, v in sorted(half.items()): print(f"  month {k}: usable {sum(r['background'] <= quiet for r in v)} of {len(v)} pieces by night, a row in {row([r for r in v if r['background'] <= quiet])} usable ones and in {row([r for r in v if r['background'] > quiet])} louder ones")
    print(f"  by day a row in {row([r for r in day if r['background'] <= quiet])} usable pieces and in {row([r for r in day if r['background'] > quiet])} louder ones")
    false = summer.limits(out)[3][NAME]; sounds = {k: sum(r["row"] >= ROW for r in v) >= summer.least(len(v), false) for k, v in by.items()}
    print("with the louder pieces too: the double click sounds in " + ", ".join(f"{sum(s for k, s in sounds.items() if k[5:7] == m)} of {sum(k[5:7] == m for k in sounds)} nights of {n}" for m, n in (("07", "July"), ("08", "August"))) + f", {sum(sounds.values())} of {len(sounds)} in all ({np.mean(list(sounds.values())):.0%})")
    first = min(k for k, s in sounds.items() if not s); print(f"  first night without: {first}. Pieces with a row a night: " + " ".join(f"{k[5:]}:{sum(r['row'] >= ROW for r in v)}/{len(v)}" for k, v in sorted(by.items())))
    table = {r["recording"] for r in csv.DictReader(gzip.open(summer.MINUTES / f"recordings/{NAME}.csv.gz", "rt"))}; both = [r for r in night if r["recording"] in table]; print(f"night pieces of July and August that are also in the click tables of T-2986: {len(both)}, a row in {row(both)}")
    late = [r for w in ("gate", "night", "day", "june") for r in summer.rows_of(out, w) if r["recorder"] == LATE and r["recording"] >= LIFTED[LATE]]; print(f"{LATE} after the lifting: a row in {row(late)} pieces, longest row {max(r['row'] for r in late):.0f}, most double pulses in a piece {max(r['double'] for r in late):.0f}")
    june = summer.read(out, "june"); print(f"{LATE}, June 2020 by night: a row in {row(june)} pieces, on {len({night_of(r['recording']) for r in june if r['row'] >= ROW})} of {len({night_of(r['recording']) for r in june})} nights")


def noise_one(path):
    """Median over the seconds of the piece of the power in each band, dB: steps between the clicks count, clicks hardly do"""
    x, rate, _ = summer.first_piece(path); x = x[:len(x) // rate * rate].reshape(-1, rate) * np.hanning(rate); p = abs(np.fft.rfft(x, axis=1)) ** 2; f = np.fft.rfftfreq(rate, 1 / rate)
    return [10 * np.log10(np.median(p[:, (f >= b * 2 ** (-1 / 6)) & (f < b * 2 ** (1 / 6))].mean(1))) for b in BANDS]


def noise(pieces, out):
    want = collections.defaultdict(list)
    for r in csv.DictReader(gzip.open(summer.HERE / "recordings.csv.gz", "rt")):
        if r["recorder"] == NAME and r["set"] in ("night", "day"): want["July" if r["recording"][4:6] == "07" else "August", r["set"]].append(pathlib.Path(pieces) / f"{NAME}.{r['recording']}.flac")
    print("middle loudness by night less that by day, dB, thirds of an octave around " + " ".join(map(str, BANDS)) + " Hz")
    with ProcessPoolExecutor(4) as pool: got = {k: np.median(list(pool.map(noise_one, v[::3] if k[1] == "night" else v, chunksize=8)), 0) for k, v in want.items()}
    more = {m: [round(float(v), 1) for v in got[m, "night"] - got[m, "day"]] for m in ("July", "August")}; (pathlib.Path(out) / "noise.json").write_text(json.dumps(more))
    for m, v in more.items(): print(f"  {m}: " + " ".join(f"{x:+.1f}" for x in v))


def draw(out, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    BLUE, PALE, ORANGE, INK, SOFT = "#257de0", "#a8cbf4", "#f47230", "#191919", "#666666"; quiet = summer.limits(out)[0][NAME]; by = collections.defaultdict(list)
    for r in summer.read(out, "night"): by[night_of(r["recording"])].append(r)
    k = sorted(by); usable = {n: [r for r in by[n] if r["background"] <= quiet] for n in k}; use = np.array([len(usable[n]) >= summer.USABLE for n in k])
    share = np.array([np.mean([r["row"] >= ROW for r in (usable if u else by)[n]]) for n, u in zip(k, use)]) * 100; print(f"{sum(share[use] >= 100 / 6)} of the {use.sum()} dark nights reach a sixth")
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 11})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4), width_ratios=(2.3, 1)); x = np.arange(len(k))
    a.bar(x[use], share[use], 0.8, color=BLUE, label=f"{use.sum()} nights that the plan counts, by their usable recordings"); a.bar(x[~use], share[~use], 0.8, color=PALE, label=f"{(~use).sum()} nights too loud for the plan, by all recordings"); a.axhline(100 / 6, color=INK, lw=1, ls=(0, (4, 3)), label="a sixth: the double click sounds that night")
    at = [i for i, n in enumerate(k) if n[8:] in ("01", "08", "15", "22")]; a.set(title="Recordings of each night with a steady row of double clicks, summer of 2018", ylabel="% of the recordings", xticks=at, xticklabels=[f"{int(k[i][8:])} {'July' if k[i][5:7] == '07' else 'Aug'}" for i in at], yticks=range(0, 101, 20), ylim=(0, 122), xlim=(-0.8, len(k) - 0.2)); a.legend(frameon=False, loc="upper right")
    more = json.loads((pathlib.Path(out) / "noise.json").read_text())
    for m, c in (("July", BLUE), ("August", ORANGE)): b.plot(np.array(BANDS) / 1000, more[m], color=c, lw=2, marker="o", ms=5, label=m)
    b.axhline(0, color="#cccccc", lw=1); b.set(title="How much louder the sea is by night", xlabel="kHz", ylabel="dB", xscale="log"); b.set_xticks([0.4, 0.8, 1.6, 3.15], ["0.4", "0.8", "1.6", "3.2"]); b.minorticks_off(); b.legend(frameon=False, loc="upper left")
    plt.tight_layout(); plt.savefig(target, dpi=110)


if __name__ == "__main__":
    steps = {"nights": nights, "noise": noise, "draw": draw}
    if len(sys.argv) < 3 or sys.argv[1] not in steps: sys.exit(__doc__)
    steps[sys.argv[1]](*sys.argv[2:])
