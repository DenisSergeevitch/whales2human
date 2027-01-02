"""Are the speeds of radial.py right for real whales? Made after the score, no vote. Run: python3 check.py [speeds.csv of @lemonleks, for other places] [degrees]

1. Do they scatter as much as whales and errors should?
2. The same whale in a later recording: did its distance change as its speed said?
3. As many whales should come nearer as go away. Do they?
4. Three signs of that which need no speed of radial.py.
5. What would the two first tests have seen with the scatter that real speeds have?"""
import csv
import sys
from collections import defaultdict

import numpy as np

import radial as R
import together as T

PLACES = (("entrance", T.ENTRANCE), ("85 km inside", T.SECOND), ("Jordan Basin", T.JORDAN))


def days(k, y, w=None, n=4000):
    """weighted mean and 95% from days drawn again"""
    k, y = np.unique(k, return_inverse=True)[1], np.array(y, float)
    w = np.ones(len(y)) if w is None else np.asarray(w)
    num, den = np.bincount(k, w * y), np.bincount(k, w)
    i = np.random.default_rng(3).integers(len(num), size=(n, len(num)))
    lo, hi = np.percentile(num[i].sum(1) / den[i].sum(1), [2.5, 97.5])
    return f"{num.sum() / den.sum():+.2f} ({lo:+.2f} to {hi:+.2f})", len(num)


def again(rows, away):
    """pairs of recordings 4 to 35 minutes apart in which a whale is heard where the first bearing and its change put it, within 8 degrees"""
    by = defaultdict(list)
    for r in rows:
        if r["compass"] and r["distance"]:
            by[r["recorder"]].append((T.hour(r["recording"]) * 60 + (float(r["from"]) + float(r["to"])) / 2, float(r["compass"]), float(r["turn_deg_min"]), r))
    for k, v in by.items():
        v.sort(key=lambda q: q[0])
        for i, a in enumerate(v):
            best = None
            for b in v[i + 1:]:
                dt = b[0] - a[0]
                if dt > 35:
                    break
                off = abs((b[1] - a[1] - (a[2] + b[2]) / 2 * dt + 180) % 360 - 180)
                if a[3]["recording"] != b[3]["recording"] and dt >= 4 and off < 8 and (best is None or off < best[0]):
                    best = off, b[3], dt
            if best:
                yield k + a[3]["recording"][:8], a[3], best[1], best[2]


def main(other=None):
    rows = list(csv.DictReader(open(T.TABLE / "distances.csv")))
    away = {(r["recorder"], r["recording"], r["whale"]): r for r in csv.DictReader(open(T.HERE / "away.csv"))}
    W = T.Whales(T.ENTRANCE + T.INSIDE)
    v = W.rho ** 2 * T.OWN ** 2 + W.rho * W.e ** 2
    for lo, hi in ((0, 0.3), (0.3, 0.6), (0.6, 1), (1, 1.45)):
        g = (W.e >= lo) & (W.e < hi)
        print(f"1. Speed known to {lo}-{hi} m/s, {g.sum()} whales: speeds are {np.sqrt(np.mean(W.r[g] ** 2)):.2f} m/s on the whole, expected {np.sqrt(v[g].mean()):.2f}; faster than 1.5 m/s {np.mean(abs(W.r[g]) > 1.5):.0%}")
    pairs = list(again(rows, away))
    for name, sure in (("distances called sure", True), ("all distances", False)):
        x = []
        for k, a, b, dt in pairs:
            p, q = (away.get((s["recorder"], s["recording"], s["whale"])) for s in (a, b))
            if p and q and (not sure or a["sure"] == b["sure"] == "yes"):
                w = [1 / (float(s["away_error"]) ** 2 + 0.05) for s in (p, q)]
                x.append((min(float(p["away_error"]), float(q["away_error"])), (w[0] * float(p["away"]) + w[1] * float(q["away"])) / sum(w), (float(b["distance"]) - float(a["distance"])) / dt / 60))
        x = np.array(x)
        x = x[(x[:, 0] < 0.6) & (abs(x[:, 2]) < 2.5)]
        i = np.random.default_rng(4).integers(len(x), size=(4000, len(x)))
        s = (x[i, 1] * x[i, 2]).sum(1) / (x[i, 1] ** 2).sum(1)
        print(f"2. The same whale 4 to 35 minutes later, {name}, {len(x)} cases: distance changes by {(x[:, 1] @ x[:, 2]) / (x[:, 1] @ x[:, 1]):.2f} ({np.percentile(s, 2.5):.2f} to {np.percentile(s, 97.5):.2f}) of what the speed"
              f" says, correlation {np.corrcoef(x[:, 1], x[:, 2])[0, 1]:.2f}")
    for name, where in PLACES:
        W = T.Whales(where)
        v, g = W.rho ** 2 * T.OWN ** 2 + W.rho * W.e ** 2, W.e < 0.6
        m, n = days(W.day, W.r / W.rho, W.rho ** 2 / v)
        print(f"3. {name}: mean speed away {m} m/s, {len(W.r)} whales on {n} days. Of {g.sum()} known to 0.6 m/s {np.mean(W.r[g] > 0):.0%} go away")
    if other:
        x = [(r["recorder"] + r["recording"][:8], float(r["along"]), float(r["along_error"])) for r in csv.DictReader(open(other))]
        x = [q for q in x if q[2] < 0.5 and abs(q[1]) < 2.5]
        m, n = days([q[0] for q in x], [q[1] for q in x], [1 / (0.25 + q[2] ** 2) for q in x])
        print(f"   For comparison, other recorders, mostly Blake Escarpment, speeds of @lemonleks from ranges: {m} m/s, {len(x)} whales on {n} days")
    far, x = {(r["recorder"], r["recording"], int(r["whale"])): r["distance"] for r in rows}, []
    for k, a in R.load().items():
        s = [(m, c) for m, q in sorted(a.items()) if (c := R.click(q)) is not None]
        for (m, a), (q, b) in zip(s, s[1:]):
            for t, h in a[a[:, 0] >= 40] if far.get(k) and q - m == 1 else []:
                g = b[(abs(b[:, 1] - h) < 4) & (abs(np.log(np.maximum(b[:, 0], 1) / t)) < 0.12)]
                if len(g) == 1:
                    x.append((k[0] + k[1][:8], -np.log(g[0, 0] / t) * float(far[k]) / 60))
    print(f"4. Echoes draw closer to the click from minute to minute, as if whales went away at {days(*zip(*x))[0]} m/s, {len(x)} cases")
    x = [(k, np.clip((float(b["distance"]) - float(a["distance"])) / dt / 60, -2.5, 2.5)) for k, a, b, dt in pairs if a["sure"] == b["sure"] == "yes"]
    print(f"   The same whale later is farther by {days(*zip(*x))[0]} m/s, {len(x)} cases, distances called sure")
    x = [(k, float(b["loud"]) - float(a["loud"])) for k, a, b, dt in pairs]
    print(f"   and its clicks are louder by {days(*zip(*x))[0]} dB, {len(x)} cases")
    rng, n = np.random.default_rng(1), 300
    for where, name in ((T.ENTRANCE, "A, entrance"), (T.INSIDE, "B, inside")):
        W = T.Whales(where)
        g = W.e < 0.6
        more = np.sqrt(np.mean(W.r[g] ** 2) - np.mean((W.rho ** 2 * T.OWN ** 2 + W.rho * W.e ** 2)[g]))
        noise = lambda: W.rho * rng.normal(0, more, len(W.r))
        if where is T.ENTRANCE:
            w = W.tide()
            x = [T.share(W, w, T.invented(W, rng, w=w, part=0.5)[0] + noise(), n=700, seed=k)[1] > 0 for k in range(n)]
            print(f"5. With {more:.2f} m/s of scatter more, as real speeds have. {name}: half of the tide is found in {np.mean(x):.0%}")
        else:
            for V in (0, 0.43, 0.6):
                x = []
                for _ in range(n):
                    r, t = T.invented(W, rng, V)
                    num = T.real(W, True, r + noise(), t)[0][0]
                    x.append(T.luck(num, n=2000) < 0.025 and T.luck(np.delete(num, abs(num).argmax()), n=2000) < 0.05)
                print(f"   With {more:.2f} m/s of scatter more. {name}: a common way of {V} m/s is found in {np.mean(x):.0%}")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != "degrees"])
