"""After the score of plan-yardstick.md, no vote: does the hour fit too, do the whales of the pairs answer like the others, and what does the recorder of 2023 say?

    python3 yardstick_after.py RECORDER=NORTH:SWAPPED [...]"""
import json
import sys

import numpy as np

import inside_north as I
import yardstick as Y

N, M2 = Y.N, Y.HOURS["M2"]
F, tr, name = json.load(open(Y.FRAMES)), Y.tracks(), {v: k for k, v in Y.KEY.items()}
parts = {}
for g, v in (x.split("=") for x in sys.argv[1:]):
    (site, unit), (north, swapped) = name[g], v.split(":")
    h, b, d, e = tr[site, unit]
    f = F[f"{site}/{unit}"]
    parts[g] = (Y.PLACE[site[:5]], h, Y.compass(b, f, float(north), swapped), d * Y.sense(f, swapped), e)
# the recorder of 2023, 85 km inside. Its compass goes through the whales of T-2986: compass = 3.2 - their bearing
from near_water import rate                                                            # noqa: E402
one = {}
W = []
for (rec, day), found in N.T.F.read(I.TRACKS)[0].items():
    unit, s = rec.split(".")
    if unit == I.UNIT and day[:-8] == I.SITE:
        W += [(Y.hours(s) + w[:, 0].mean() / 3600, w[:, 1].mean(), *rate(w)) for w in found if len(w) >= 4]
        if len(found) == 1:
            one[s] = found[0]
sign, off, *_ = I.frame(one)
h, b, d, e = np.array(W).T
parts["2023-705"] = ("second", h, N.turned(3.2 - (sign * b + off)), -sign * d, e)

groups = {"Jordan Basin": ["2022-504", "2023-929"], "85 km inside, 2024": ["2024-507"], "85 km inside, 2023": ["2023-705"], "85 km inside, both": ["2024-507", "2023-705"],
          "inside, all but Wilkinson": ["2022-504", "2023-929", "2024-507", "2023-705"]}


def ask(groups, rng):
    for label, names in groups.items():
        P = [parts[k] for k in names]
        k, se, best, ci, _ = Y.pooled(P, "mean")
        w = 1 / se ** 2 / (1 / se ** 2).sum()
        flow = [lambda x, t=Y.tide(p[0], "mean"): Y.water(t, x) for p in P]
        late = np.arange(-6, 6.3, 1)
        scan = [sum(a * Y.fit(*p[1:], f(p[1] - q))[0] for a, p, f in zip(w, P, flow)) for q in late]
        null = []
        for _ in range(2000):                                                             # every week moved by its own random hours, up to 300 days
            x = 0
            for a, p, f in zip(w, P, flow):
                u, i = np.unique(p[1] // 168, return_inverse=True)
                x += a * Y.fit(*p[1:], f(p[1] + rng.uniform(0, 7200, len(u))[i]))[0]
            null.append(x)
        print(f"{label}: {sum(len(p[1]) for p in P)} whales, {best:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}) per km. As much with the hours of the weeks moved at random in {np.mean(np.array(null) >= best):.1%}")
        print("    water late by -6 to 6 hours:", " ".join(f"{x:+.2f}" for x in scan), flush=True)


ask(groups, np.random.default_rng(11))
# the whales of the pairs, and one heavy stretch left out
from near_water import Measured                                                       # noqa: E402
P = Measured()
days = {int(x) for x in P.day}
for label, keep in (("on days with a pair", True), ("on other days", False)):
    Q = []
    for k in groups["Jordan Basin"]:
        p, h, b, d, e = parts[k]
        day = np.array([(np.datetime64("2020-01-01") + np.timedelta64(int(x), "h")).astype("datetime64[D]").astype(object).toordinal() for x in h])
        m = np.isin(day, list(days)) == keep
        Q.append((p, h[m], b[m], d[m], e[m]))
    k, se, best, ci, _ = Y.pooled(Q, "mean")
    print(f"Jordan Basin, whales {label}: {sum(len(q[1]) for q in Q)}, {best:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}) per km")
Q = []
for k in groups["Jordan Basin"]:
    p, h, b, d, e = parts[k]
    t = np.datetime64("2020-01-01") + (h * 3600).astype("timedelta64[s]")
    m = (t < np.datetime64("2022-04-24")) | (t >= np.datetime64("2022-04-28"))
    Q.append((p, h[m], b[m], d[m], e[m]))
k, se, best, ci, _ = Y.pooled(Q, "mean")
print(f"Jordan Basin without 24 to 27 April 2022: {sum(len(q[1]) for q in Q)} whales, {best:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}) per km")
# how much likeness does the water make at the best value of the yardstick, not at its upper end
E = json.load(open(Y.HERE / "yardstick-expected.json"))
where, W = np.array([Y.PLACE[r[0][:5]] for r in P.rows]), Y.model(Y.CURRENTS)
for by_model, label in ((1, "model right about the tide"), (Y.OFF, "model hides a fifth")):
    scale = {}
    for kind in ("mean", "top"):
        by = {}
        for group, names in (("jordan", ["2022-504", "2023-929"]), ("second", ["2024-507"]), ("all", ["2022-504", "2023-929", "2024-507"])):
            k, se, best, ci, _ = Y.pooled([parts[n] for n in names], kind)
            w = 1 / se ** 2 / (1 / se ** 2).sum()
            by[group] = Y.times_as_far(best / by_model, {f: float(sum(a * E[n][f"{kind} {f}"][0] for a, n in zip(w, names))) for f in Y.FACTORS})
        scale[kind] = np.array([by.get(p, by["all"]) for p in where])
    print(f"best value, {label}: whales of Jordan Basin {scale['mean'][where == 'jordan'][0]:.1f} times as far as measured")
    for n, x, a, b in Y.alone(P, W, scale):
        print(f"    {n:44s} likeness {x.mean():+.3f} of {P.real.sum() / abs(P.real).sum():+.3f}, as much alike in {a:.1%}, without the heaviest run {b:.1%}", flush=True)
if "2022-507" in parts:                                                               # north of this one came after the score
    ask({"85 km inside, 2022": ["2022-507"], "85 km inside, 2022 and 2024": ["2022-507", "2024-507"], "85 km inside, all three years": ["2022-507", "2024-507", "2023-705"],
         "all five of the score": ["2022-504", "2022-507", "2023-696", "2023-929", "2024-507"]}, np.random.default_rng(12))
