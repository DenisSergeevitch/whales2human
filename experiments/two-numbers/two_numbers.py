#!/usr/bin/env python3
"""The two numbers of the ground, for every whale.

    python3 two_numbers.py whales.csv courses.csv SETS/*.pkl        one row a whale; the course of its echo
    python3 two_numbers.py leftover leftover.csv WAYS.pkl [...]     what usually stays with a whale, from the recordings of T-2959
    python3 two_numbers.py copy copy.csv SETS/*.pkl                 how a perfect copy of the clicks would look, for the picture
    python3 two_numbers.py minutes minutes.csv SETS/*.pkl           every minute of these whales

Taken are whales whose echo of the ground can be followed (score 2 or more, ../seabed-copy/way.py) in 3 minutes or more at 22 degrees or steeper. The minutes are laid over each other at the first return, each weighted by its noise.
Two delays are in use. followed_ms is the delay of the way that is followed, the strongest return of the minute; the cut at 22 degrees (5 ms) asks this one, minute by minute, and followed_angle belongs to it.
delay_ms is that of the first return, up to a third earlier, by one factor for all minutes of a whale. Its angle is the column angle. The window of the numbers begins there, and rules.py takes this angle out. So angle can be below 22.
all_db       number 1, what comes back: energy from .2 ms before the first return to 2.2 ms after it, in dB of the click's own. After that the copy of the click's second pulse would come
stretch      number 2: the share of it that comes later than .15 ms after the first return
copy_stretch the same share for a perfect copy of this whale's clicks
first_db     the first return alone (to .15 ms); late_db: from .35 ms on
full         share of its clicks that reach the end of the recorder's scale
noise_db     noise of number 1, read 14.5 to 19 ms after the click, where nothing can come back. nowhere_db: what "comes back" there
"""
import csv, pickle, sys, warnings
import numpy as np
import gulf
import region
from first_return import course, first
from pairs import VS, axis
from way import ZERO, noise, smooth

warnings.simplefilter("ignore")                                                    # a middle of nothing is nothing
X = np.arange(-1.5, 6.01, .05); STEEP, FEW, GOOD = 22., 3, 2.                      # ms; degrees; minutes; least score
BEFORE, SPLIT, LATE, END = -.2, .15, .35, 2.2; LOW = 1.6e-4                        # ms after the first return; the least energy that is told apart, -38 dB
GRID = np.arange(.6, 19.4, .05)
db = lambda x: 10 * np.log10(np.maximum(x, LOW))
part = lambda y, a, b: y[..., (X >= a - 1e-9) & (X <= b + 1e-9)].sum(-1) * .05


def ways(files): return [w for f in files for w in pickle.load(open(f, "rb")) if w["score"] >= GOOD and w["tries"] < 3]


def stays(w):
    """Energy at zero drift, at every delay the middle of the minutes in which the ground's echo is elsewhere (three or more)."""
    D = axis(w["rate"])[2]; E = np.array([smooth(m["E"][ZERO]) for m in w["M"]]); d = np.asarray(w["D"])[:, None]; far = ((D[None] < d - .5) | (D[None] > d + 2.6)) & (np.asarray(w["each"]) > 0)[:, None]; y = np.where(far, E, np.nan); y[:, far.sum(0) < 3] = np.nan
    return np.interp(GRID, D, np.maximum(np.nanmedian(y, 0), 0))


def leftover(out, files):
    y = np.array([stays(w) for w in ways(files)]); m = np.nan_to_num(np.nanmedian(y, 0))
    with open(out, "w", newline="") as f: o = csv.writer(f); o.writerow(["delay_ms", "energy_per_ms", "whales"]); [o.writerow([f"{a:.2f}", f"{b:.3g}", c]) for a, b, c in zip(GRID, m, np.isfinite(y).sum(0))]


def copies(out, files):
    """The middle whale's click multiplied with itself, in the 2.2 ms after its peak; energy for each ms, 1 in all from .3 ms before to .3 ms after."""
    y = np.array([np.mean([m["own"] for m in w["M"]], 0) for w in ways(files)]); t = (np.arange(y.shape[1]) + .5) * 2.2 / y.shape[1]; y = y / (2 * y[:, t < .3].sum(1, keepdims=True) * (t[1] - t[0])); q = np.quantile(y, [.5, .25, .75], 0)
    with open(out, "w", newline="") as f: o = csv.writer(f); o.writerow(["ms", "middle", "quarter", "three_quarters", "whales"]); [o.writerow([f"{a:.3f}", *(f"{v:.4g}" for v in b), len(y)]) for a, b in zip(t, q.T)]


def by_minute(w, usual):
    """Every minute of one whale in which the ground's echo was seen, also those below 22 degrees. used: 1 if the minute went into the two numbers. energy, late: numbers 1 and 2 of this minute alone, as shares of the click's energy, not in dB, so that noise can make them less than nothing. The mean of the minutes used, each weighted by 1 / noise squared, gives all_db and stretch."""
    D = axis(w["rate"])[2]; w["still"] = np.interp(D, *usual); steep = np.asarray(w["D"]) / (2e3 * region.mic(w["place"]) / 1500) >= np.sin(np.radians(STEEP)); seen = np.asarray(w["each"]) > 0; k = np.nonzero(seen & steep)[0]
    if len(k) < FEW: return
    s = np.exp(first(*course(w, k, D))); near = (X > -.5) & (X < END)
    for i in np.nonzero(seen)[0]: a = w["D"][i] * s + X; m = w["M"][i]; e = np.interp(a, D, m["E"][w["v"][i]] - w["still"], left=0, right=0); yield dict(recording=w["file"], whale=w["whale"], minute=f"{m['mid']:.2f}", surface_ms=f"{m['ms']:.1f}", followed_ms=f"{w['D'][i]:.3f}", first_ms=f"{w['D'][i] * s:.3f}", drift_ms_a_minute=f"{VS[w['v'][i]]:.2f}", used=int(steep[i]), energy=f"{part(e, BEFORE, END):.4g}", late=f"{part(e, SPLIT, END):.4g}", noise=f"{np.median(np.interp(a[near], D, noise(m))):.4g}")


def numbers(w, usual, steep=STEEP):
    """One whale: its row and the course of its echo from 1.5 ms before the first return to 6 ms after it."""
    D = axis(w["rate"])[2]; w["still"] = np.interp(D, *usual); reach = 2e3 * region.mic(w["place"]) / 1500; k = [i for i in np.nonzero(w["each"] > 0)[0] if w["D"][i] / reach >= np.sin(np.radians(steep))]
    if len(k) < FEW: return None
    s = first(*course(w, k, D)); near = (X > -.5) & (X < END); away = (D >= 14.5) & (D <= 19); E, N, Z, B = [], [], [], []
    for i in k: a = w["D"][i] * np.exp(s) + X; e = w["M"][i]["E"][w["v"][i]] - w["still"]; n = noise(w["M"][i]); E.append(np.interp(a, D, e, left=0, right=0)); N.append(np.median(np.interp(a[near], D, n))); Z.append(np.sqrt((n[away] ** 2).mean() * 48) * .05); B.append(e[away].mean() * (END - BEFORE))
    q = 1 / np.array(N) ** 2; y = (np.array(E) * q[:, None]).sum(0) / q.sum(); d = float(np.median(w["D"][k]) * np.exp(s)); total = part(y, BEFORE, END); own = [w["M"][i]["own"] for i in k if "own" in w["M"][i]]; c = np.nan
    if own: o = np.mean(own, 0); t = (np.arange(len(o)) + .5) * 2.2 / len(o); inner, outer = o[t < SPLIT].sum(), o[t >= SPLIT].sum(); c = outer / (2 * inner + outer)
    return dict(place=w["place"], deployment=region.deployment(w["file"] + ".npz"), recording=w["file"], whale=w["whale"], minute=float(np.mean([w["M"][i]["mid"] for i in k])), minutes=len(k), angle=float(np.degrees(np.arcsin(min(1, d / reach)))), delay_ms=d, noise_db=float(10 * np.log10(np.median(Z) / np.sqrt(len(k)))), all_db=float(db(total)), stretch=float(np.clip(part(y, SPLIT, END) / max(total, 2 * LOW), 0, 1)), late_db=float(db(part(y, LATE, END))), first_db=float(db(part(y, BEFORE, SPLIT))),
                copy_stretch=float(c), nowhere_db=float(db(np.median(B))), loud=float(np.median([w["M"][i]["loud"] for i in k])), full=float(np.mean([w["M"][i].get("full", np.nan) for i in k])), score=float(w["score"]), earlier=float(1 - np.exp(s)), followed_ms=(f := float(np.median(w["D"][k]))), followed_angle=float(np.degrees(np.arcsin(min(1, f / reach))))), y


if __name__ == "__main__":
    if sys.argv[1] in ("leftover", "copy"): (leftover if sys.argv[1] == "leftover" else copies)(sys.argv[2], sys.argv[3:]); sys.exit()
    U = np.array([[float(r["delay_ms"]), float(r["energy_per_ms"])] for r in csv.DictReader(open(gulf.HERE / "leftover.csv"))]).T
    if sys.argv[1] == "minutes":
        R = [r for w in ways(sys.argv[3:]) for r in by_minute(w, U)]
        with open(sys.argv[2], "w", newline="") as f: o = csv.DictWriter(f, list(R[0])); o.writeheader(); o.writerows(R)
        print(len(R), "minutes"); sys.exit()
    R = [r for r in (numbers(w, U) for w in ways(sys.argv[3:])) if r]; show = (X > -.76) & (X < 4.01)
    with open(sys.argv[1], "w", newline="") as f: o = csv.DictWriter(f, list(R[0][0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()}) for r, _ in R]
    with open(sys.argv[2], "w", newline="") as f: o = csv.writer(f); o.writerow(["recording", "whale"] + [f"{x:.2f}" for x in X[show]]); [o.writerow([r["recording"], r["whale"]] + [f"{v:.3g}" for v in y[show]]) for r, y in R]
    print(len(R), "whales in", len({r["recording"] for r, _ in R}), "recordings")
