#!/usr/bin/env python3
"""Is it the sea floor, or the whale itself?

    python3 second_pulse.py steps.csv second_pulse.csv ways*.pkl > second_pulse.txt
    python3 second_pulse.py clean steps.csv second_pulse.csv steps_clean.csv          only the steps that are the sea floor

A sperm whale's click bounces once inside its head, and a second pulse leaves the whale 2 to 5 ms after the first. In our heights that looks like a copy off the bottom at 9 to 22 degrees.
The bottom's copy moves as the whale swims. The second pulse stays at its delay. So for every step of steps.csv we look at the minutes in which the way of the copy is somewhere else, .45 ms away or more:
mixed        in these other minutes the same delay still holds a quarter of the step's energy (half its height), 4 times over the noise, or a peak in half of them, and the way moves by less than .2 ms a minute
cannot tell  fewer than 3 other minutes, and the delay is one at which second pulses lie (the middle 90% of all whales of the region)
sea floor    all others
This rule was made after the heights had been seen (plan.md, 25 December 2026, 11:20 UTC).
"""
import csv, pickle, sys
import numpy as np
import region
from pairs import axis
from way import ZERO, noise, smooth
from first_return import GOOD, STEPS

FAR, NEAR, LINES = .45, .13, np.arange(1.9, 7.01, .05)


def look(w):
    D = axis(w["rate"])[2]; E = np.array([smooth(m["E"][ZERO]) for m in w["M"]]); N = np.array([noise(m) for m in w["M"]]) / np.sqrt(3) * 1.2; P = np.zeros_like(E, bool); P[:, 1:-1] = (E[:, 1:-1] >= E[:, :-2]) & (E[:, 1:-1] >= E[:, 2:]) & (E[:, 1:-1] > 4 * N[:, 1:-1])
    return D, E, N, P, np.asarray(w["D"]), np.asarray(w["each"]) > 0, np.array([m["mid"] for m in w["M"]])


def stays(w):
    """The delay at which this whale has a line that stays: most often and highest. Share of the minutes, height."""
    D, E, N, P, way, on, T = look(w); best = 0, np.nan, np.nan, np.nan
    for d in LINES:
        far = np.abs(way - d) > FAR
        if far.sum() < 4: continue
        k = np.abs(D - d) <= .1; hit = P[far][:, k].any(1); h = np.sqrt(np.median(np.where(P[far][:, k], E[far][:, k], 0).max(1)[hit])) if hit.any() else 0.
        if hit.mean() * h > best[0]: best = hit.mean() * h, d, hit.mean(), h
    return best[1:]


def verdict(r, w, low, high):
    D, E, N, P, way, on, T = look(w); d = float(r["delay_ms"]); far = np.abs(way - d) > FAR; n = int(far.sum()); e = share = np.nan; mixed = False
    a = max([x for x in STEPS if x <= d * 1.0001] or [STEPS[0]]); b = min([x for x in STEPS if x > d] or [STEPS[-1]]); k = np.flatnonzero(on & (way >= a) & (way < b)); moves = np.polyfit(T[k], way[k], 1)[0] if len(k) >= 3 else 0.
    if n >= 3:
        j = np.abs(D - d) < .2; y = np.median(E[far], 0)[j]; g = 1.25 * np.sqrt((N[far] ** 2).sum(0))[j] / n; e = np.sqrt(max(y.max(), 0)); share = P[far][:, np.abs(D - d) < NEAR].any(1).mean()
        mixed = abs(moves) < .2 and (((y / g).max() >= 4 and e >= .5 * float(r["height"])) or share >= .5)
    return dict(other_minutes=n, height_there=e, share_there=share, moves=moves, verdict="mixed" if mixed else "cannot tell" if n < 3 and low <= d <= high else "sea floor")


def clean(steps, verdicts, out):
    V = {(r["recording"], r["whale"], r["delay_ms"]): r["verdict"] for r in csv.DictReader(open(verdicts))}; R = [r for r in csv.DictReader(open(steps)) if V[r["recording"], r["whale"], r["delay_ms"]] == "sea floor"]
    with open(out, "w", newline="") as f: o = csv.DictWriter(f, list(R[0])); o.writeheader(); o.writerows(R)


if __name__ == "__main__":
    if sys.argv[1] == "clean": clean(*sys.argv[2:5]); sys.exit()
    R = list(csv.DictReader(open(sys.argv[1]))); W = {(w["file"], w["whale"]): w for f in sys.argv[3:] for w in pickle.load(open(f, "rb"))}; out = []
    for name, sea in (("Gulf", False), ("Pacific", True)):
        S = [(k, *stays(w)) for k, w in W.items() if w["score"] >= GOOD and w["tries"] < 3 and region.pacific(k[0]) == sea]; ok = [s for s in S if s[2] >= .5]; q = np.quantile([s[1] for s in ok], [.05, .25, .5, .75, .95]); h = np.quantile([s[3] for s in ok], [.25, .5, .75])
        print(f"{name}: {len(ok)} of {len(S)} whales have a line that stays in half of the other minutes or more. Its delay: {q[2]:.2f} ms (half of them {q[1]:.2f} to {q[3]:.2f}, 90% {q[0]:.2f} to {q[4]:.2f}), its height {h[1]:.2f} ({h[0]:.2f} to {h[2]:.2f}) of the click's")
        for r in R:
            if region.pacific(r["recording"]) == sea: out.append({k: r[k] for k in ("place", "recording", "whale", "minute", "delay_ms", "angle", "height", "up")} | verdict(r, W[r["recording"], int(r["whale"])], q[0], q[4]))
    with open(sys.argv[2], "w", newline="") as f: o = csv.DictWriter(f, list(out[0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}) for r in out]
    print("\nsteps by angle and verdict\n" + " " * 24 + "sea floor  mixed  cannot tell")
    for name, sea in (("Gulf", False), ("Pacific", True)):
        for a, b in ((0, 12), (12, 22), (22, 91)): Q = [r["verdict"] for r in out if region.pacific(r["recording"]) == sea and a <= float(r["angle"]) < b]; print(f"{name:8s} {a:2d} to {b:2d} degrees   " + "".join(f"{Q.count(v):9d}" for v in ("sea floor", "mixed", "cannot tell")))
