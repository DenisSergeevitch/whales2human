"""Are two whales of different size, heard one after the other, alike in click pace? See plan.md.

    python3 sizes.py count | power | score [pace|depth|sideways] [TABLE.csv]      whales.csv for the pace, ranged.csv for depth and sideways speed
    python3 sizes.py single ranged.csv                                             is one whale ever read as two?

Different: the spacing of the pulses inside their clicks differs by more than 0.3 ms. The rule knows nothing of time, place or bearing, so it works for any wait."""
import csv
import sys
from datetime import datetime, timezone

import numpy as np

APART, SAME = 0.30, 0.10                                                     # ms
SPANS = ((1, 45), (45, 90))                                                  # min from the end of the one to the start of the other
REPS, TURNS = 4000, 20000
ROOM = dict(pace=0.0, depth=0.07, sideways=0.07)                             # what one whale taken for two could add at most, see plan.md. The first plan, for the pace, had none


class Whales:
    def __init__(self, what="pace", table="whales.csv"):
        r = [q for q in csv.DictReader(open(table)) if q[what] and q.get("clear", "1") == "1"]
        self.rec = np.array([q["recorder"] for q in r])
        t = np.array([datetime.strptime(q["file"], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp() for q in r])
        self.start, self.end = (t + np.array([float(q[k]) for q in r]) for k in ("start", "end"))
        self.date, self.size = np.array([q["date"] for q in r]), np.array([float(q["spacing"]) for q in r])
        self.a = np.radians([float(q["bearing"]) for q in r])
        self.raw = np.array([float(q[what]) for q in r])
        self.what = what
        self.r = np.array([float(q["range"] or "nan") for q in r]) / 1e3
        if what == "pace":
            self.raw = np.log(self.raw)

    def plain(self, size=True):
        """less what is usual for the recorder, the bearing and the size of the whale, in its own spread. Sideways speed keeps its zero"""
        out = np.full(len(self.raw), np.nan)
        for s in dict.fromkeys(self.rec):
            m = self.rec == s
            if m.sum() < 20:
                continue
            if self.what == "sideways":
                out[m] = self.raw[m] / np.sqrt(np.mean(self.raw[m] ** 2))
                continue
            x = np.log(self.size[m]) - np.log(self.size[m]).mean()
            X = np.column_stack([np.ones(m.sum()), np.cos(self.a[m]), np.sin(self.a[m])] + ([x, x ** 2] if size else []) + ([self.r[m], self.r[m] ** 2] if self.what == "depth" else []))
            e = self.raw[m] - X @ np.linalg.lstsq(X, self.raw[m], rcond=None)[0]
            out[m] = e / e.std()
        return out

    def pairs(self, lo, hi, kind="other"):
        i, j = np.meshgrid(np.arange(len(self.rec)), np.arange(len(self.rec)), indexing="ij")
        wait = (self.start[j] - self.end[i]) / 60
        gap = abs(self.size[i] - self.size[j])
        big = np.array([(self.rec == s).sum() for s in self.rec]) >= 20
        m = (self.rec[i] == self.rec[j]) & (wait >= lo) & (wait < hi) & big[j] & {"other": gap > APART, "same": gap < SAME, "all": gap >= 0}[kind]
        return i[m], j[m]


def likeness(W, z, i, j, rng, drop=()):
    c = np.cos(W.a[i] - W.a[j]) if W.what == "sideways" else np.ones(len(i))
    w = 1 / np.maximum(np.bincount(j, minlength=len(z)), 1)[j]
    names, day = np.unique(W.date[j], return_inverse=True)
    a, b, n = np.bincount(day, w * c * z[i] * z[j]), np.bincount(day, w * c * c * (z[i] ** 2 + z[j] ** 2) / 2), np.bincount(day, w)
    keep = ~np.isin(names, list(drop))
    a, b, n, left = a[keep], b[keep], n[keep], keep[day]                    # counts after a date is left out: only the pairs that stay
    q = rng.integers(len(a), size=(REPS, len(a)))
    lo, hi = np.percentile(a[q].sum(1) / b[q].sum(1), [2.5, 97.5])
    t = np.mean(rng.choice([-1.0, 1.0], (TURNS if REPS == 4000 else 1000, len(a))) @ a >= a.sum() - 1e-9)
    return a.sum() / b.sum(), lo, hi, t, int(left.sum()), len(set(j[left])), len(a), n.sum() ** 2 / (n ** 2).sum(), names[np.argmax(np.bincount(day, w))]


def runs(W, z, i, j, rng):
    """share of draws as high as the real sum when whole runs of dates are turned round. A run: dates without an empty day between them, any recorder"""
    c = np.cos(W.a[i] - W.a[j]) if W.what == "sideways" else np.ones(len(i))
    w = 1 / np.maximum(np.bincount(j, minlength=len(z)), 1)[j]
    day = (W.start[j] // 86400).astype(int)
    u = np.unique(day)
    run = np.cumsum(np.r_[0, np.diff(u) > 1])[np.searchsorted(u, day)]
    s, n = np.bincount(run, w * c * z[i] * z[j]), np.bincount(run, w)
    t = lambda v: np.mean(rng.choice([-1.0, 1.0], (TURNS if REPS == 4000 else 1000, len(v))) @ v >= v.sum() - 1e-9)
    return t(s), t(np.delete(s, n.argmax())), len(s), n.sum() ** 2 / (n ** 2).sum()


def passes(W, z, i, j, rng):
    r = likeness(W, z, i, j, rng)
    q = likeness(W, z, i, j, rng, (r[8],))
    good = r[1] > ROOM[W.what] and q[1] > ROOM[W.what] and r[3] <= .025
    e = runs(W, z, i, j, rng)
    if W.what != "pace":                                                     # added with the second plan
        good = good and max(e[:2]) <= .025
    return good, r, q, e


def text(r):
    return f"{r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), days turned as high {r[3]:.4f}, {r[4]} pairs, {r[5]} later whales, {r[6]} days worth {r[7]:.1f}"


def count(what="pace", table="whales.csv"):
    W = Whales(what, table)
    print(f"{what}: {len(W.rec)} whales with a clear spacing")
    for lo, hi in SPANS:
        n = {k: len(W.pairs(lo, hi, k)[0]) for k in ("all", "other", "same")}
        i, j = W.pairs(3 * 1440, 90 * 1440, "all")
        gap = abs(W.size[i] - W.size[j])
        far, near = np.mean(gap > APART), np.mean(gap < SAME)               # whales of other days: how often by chance
        back = max((n["same"] / n["all"] - near) / (.9 - near), 0)          # share of returning whales, if 90% of these read the same within 0.1 ms
        d = np.unique(W.date[W.pairs(lo, hi)[1]])
        print(f"  {lo} to {hi} min: {n['all']} pairs, {n['other']} of different size, {n['same']} of one size. Other days: {far:.0%} and {near:.0%}. "
              f"So about {back:.0%} of all pairs are one whale come back. If one in ten of these were read more than 0.3 ms off, {0.1 * back * n['all']:.0f} of the {n['other']} would be one whale. {len(d)} days")


def single(table="ranged.csv"):
    r = [q for q in csv.DictReader(open(table)) if q["clear"] == "1"]
    print(f"{len(r)} whales with a clear spacing")
    h = np.array([(float(q["early"]), float(q["late"])) for q in r if q["early_clear"] == q["late_clear"] == "1"])
    d = abs(h[:, 0] - h[:, 1])
    print(f"  first against second half of one track, {len(d)} with both clear: within 0.1 ms {np.mean(d < SAME):.1%}, more than 0.3 ms apart {np.mean(d > APART):.1%}")
    t = np.array([datetime.strptime(q["file"], "%Y%m%dT%H%M%S").timestamp() for q in r])
    a, b, s, g = (np.array([float(q[k]) for q in r]) for k in ("start", "end", "spacing", "bearing"))
    rec = np.array([q["recorder"] for q in r])
    p = np.array([float(q["pace"] or "nan") for q in r])
    out = []
    for i in range(len(r)):
        w = (t + a - t[i] - b[i]) / 60
        for j in np.flatnonzero((rec == rec[i]) & (w > 0) & (w < 5) & (abs((g - g[i] + 180) % 360 - 180) < 5) & (abs(p / p[i] - 1) < .05)):
            out.append(abs(s[i] - s[j]))
    out = np.array(out)
    print(f"  two tracks within 5 min, 5 degrees and 5% of the pace, mostly one whale, {len(out)}: within 0.1 ms {np.mean(out < SAME):.1%}, more than 0.3 ms apart {np.mean(out > APART):.1%}")
    k = np.random.default_rng(3).permutation(len(s))
    print(f"  two whales at random: within 0.1 ms {np.mean(abs(s - s[k]) < SAME):.1%}, more than 0.3 ms apart {np.mean(abs(s - s[k]) > APART):.1%}")


def power(what="pace", table="whales.csv", n=300):
    global REPS
    REPS, W, rng = 1000, Whales(what, table), np.random.default_rng(1)
    i, j = W.pairs(*SPANS[0])
    block = np.unique(np.char.add(W.rec, W.date), return_inverse=True)[1]
    for level in (.35, .2, .1, 0.0):
        hit = 0
        for _ in range(n):
            z = rng.normal(size=len(W.rec))
            for b in range(block.max() + 1):
                m = np.flatnonzero(block == b)
                t = W.start[m] / 60
                C = np.exp(-abs(t[:, None] - t) / 70) + 1e-9 * np.eye(len(m))
                L = np.linalg.cholesky(C)
                v = L @ rng.normal(size=len(m))
                if what == "sideways":                                        # a common velocity, of which only the part across the line of sight is heard
                    v = v * np.cos(W.a[m]) + (L @ rng.normal(size=len(m))) * np.sin(W.a[m])
                z[m] = np.sqrt(level) * v + np.sqrt(1 - level) * z[m]
            hit += passes(W, z, i, j, rng)[0]
        print(f"  {what}, shared part {level:.2f} at one moment, fading over 70 min: passes in {hit / n:.0%} of {n} draws")


def score(what="pace", table="whales.csv"):
    W, rng = Whales(what, table), np.random.default_rng(2)
    z = W.plain()
    i, j = W.pairs(*SPANS[0])
    good, r, q, e = passes(W, z, i, j, rng)
    print(f"{what}, different size, 1 to 45 min: {text(r)}\n  without {r[8]}: {text(q)}\n  {'PASSES' if good else 'DOES NOT PASS'}")
    print(f"  whole runs of dates turned as high: {e[0]:.4f}, without the heaviest run {e[1]:.4f}. {e[2]} runs worth {e[3]:.1f}")
    print("without a vote")
    for lo, hi in ((1, 12), (12, 25), (25, 45), SPANS[1]):
        print(f"  different size, {lo} to {hi} min: {text(likeness(W, z, *W.pairs(lo, hi), rng))}")
    print(f"  one size, 1 to 45 min, so partly one whale: {text(likeness(W, z, *W.pairs(*SPANS[0], 'same'), rng))}")
    if what == "pace":
        print(f"  size not taken out: {text(likeness(W, W.plain(False), i, j, rng))}")
    print(f"  different size, 3 to 15 days apart: {text(likeness(W, z, *W.pairs(3 * 1440, 15 * 1440), rng))}")
    apart = abs(np.degrees(np.angle(np.exp(1j * (W.a[i] - W.a[j])))))
    for lo, hi in ((0, 15), (15, 60), (60, 181)):
        m = (apart >= lo) & (apart < hi)
        print(f"  different size, {lo} to {min(hi, 180)} degrees apart: {text(likeness(W, z, i[m], j[m], rng))}")
    for s in dict.fromkeys(W.rec):
        m = W.rec[i] == s
        if m.sum() >= 40:
            print(f"  {s}: {text(likeness(W, z, i[m], j[m], rng))}")


if __name__ == "__main__":
    {"count": count, "power": power, "score": score, "single": single}[sys.argv[1]](*sys.argv[2:])
