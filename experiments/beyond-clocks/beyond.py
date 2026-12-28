"""Two whales near each other: how often do their dives end within five minutes of each other, and how much of that do their own clocks explain?

beyond.py D --count      pairs of dives and lengths; two whales' ends are not compared
beyond.py D --planted Q  made-up ends in which a share Q of the pairs follow: Q = 0 for false alarms, .1 to .3 for power
beyond.py D --score      the planned score
D holds S06/ (depth, Dominica) and clicks/clall.txt (S429C). The dives of the Gulf of California are in this repository. Rules: plan.md
"""
import csv
import sys
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(HERE.parent / "companion-stop"), str(ROOT / "tools")]
import companion_stop as cs  # noqa: E402

APART, NEAR = 25., 5.                       # minutes between the two starts, and between the two ends
HABIT = 6.7                                 # more ends in 100 pairs than by chance, if one pair in ten followed (--planted .1)
HOURS = 3.                                  # "the same hours": dives of the whale begun this near in time
# seconds to add to a tag's clock: clicks heard on both tags (T-1229), cameras for 2014-106, 2014-114 and 2015-100 (T-2023)
CLOCK = {"sw14_106": {"a": 0, "b": 12898}, "sw14_114": {"a": 0, "b": 4286}, "sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84},
         "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84}, "sw15_090": {"a": 0, "b": 1449.72}, "sw15_091": {"a": 0, "b": 2011.47}, "sw15_100": {"a": 0, "b": 2751}}
SKIP, LAST = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}      # a record that skips 11 s, and one whose clock is lost after this
ON = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642, "sw15_091b": 5373, "sw16_133b": 2343}   # not on the whale before (T-1632)
CLICKS = {k: v for g in (cs.SHARED_CLICKS, cs.DEPTH, cs.NOMINAL) for k, v in g.items() if k not in CLOCK}


def gulf():
    """four whales that kept near each other for up to 2.6 days, March 2007"""
    out = defaultdict(list)
    for r in csv.DictReader(open(HERE.parent / "company-below" / "dives.csv")):
        out[r["whale"]].append([datetime.fromisoformat(r[k].replace("Z", "+00:00")).timestamp() / 60 for k in ("start_utc", "end_utc")])
    return {k: np.array(sorted(v)) for k, v in out.items()}


def dominica(folder):
    """whole dives below 200 m from the depth record, while the tag was on the whale: left 10 m, back at 10 m, in minutes of the pair's clock"""
    import s06
    out = {}
    for f in sorted(Path(folder).glob("sw*prh*.mat")):
        tag = f.name[:9]
        m = s06.loadmat(str(f), repair=("faults", "end"), variable_names=["p", "fs"])
        fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
        p = p[:int(LAST.get(tag, 1e9) * fs)]
        e = np.flatnonzero(np.diff(np.r_[False, p >= 10, False].astype(int)))
        at, gap = SKIP.get(tag, (np.inf, 0))
        k = [(a / fs, b / fs) for a, b in zip(e[::2], e[1::2]) if a > 0 and b < len(p) and a / fs >= ON.get(tag, 0) and p[a:b].max() >= 200]
        out[tag] = np.array([[(t + (gap if t > at else 0) + CLOCK.get(tag[:8], {}).get(tag[8], 0)) / 60 for t in d] for d in k]).reshape(-1, 2)
    return out


def clicked(path):
    """hunts by click: whole hunts of whales outside Norway, 10 minutes or longer, without those that begin or end beside clicks listed on both tags"""
    bad = set((HERE / "exposed.txt").read_text().split())
    data = {k: v for k, v in cs.read(path).items() if k not in bad and not k.startswith(cs.NORWAY)}
    count, whale, pairs = defaultdict(int), {}, []
    for t in data:
        count[t[:8]] += 1
    alone = {t: cs.Whale(*data[t]) for t in data if count[t[:8]] == 1}
    alone = {t: np.c_[w.start, w.end][w.whole] / 60 for t, w in alone.items()}
    for date, groups in CLICKS.items():
        for g in groups:
            w = {t: cs.Whale(*data[t]) for t in g}
            for t in g:
                twice = np.concatenate([cs.shared(w[t].t + g[t], w[u].t + g[u]) - g[t] for u in g if u != t and date in cs.SHARED_CLICKS] or [[]])
                ok = w[t].whole & ~cs.beside(w[t].start, twice) & ~cs.beside(w[t].end, twice) & (w[t].start >= cs.QUIET.get(date, 0) - (g[t] if date in cs.QUIET else 0))
                whale[t] = (np.c_[w[t].start, w[t].end][ok] + g[t]) / 60
            pairs += [(date, a, b) for a, b in combinations(g, 2)]
    return whale, alone, pairs


class Sea:
    """whales of one kind of record: their dives, which pairs were near each other, and whose dives tell the usual length"""

    def __init__(self, name, dives, pairs, strangers):
        self.name, self.dives, self.strangers = name, dives, strangers       # strangers: tag -> dives, of other dates than any pair's own
        self.start = {t: v[:, 0] for t, v in dives.items()}
        self.length = {t: v[:, 1] - v[:, 0] for t, v in dives.items()}
        self.known, self.cases = {}, []                                                      # block, whale, dive, whale, dive
        for date, a, b in pairs:
            gap = np.abs(self.start[a][:, None] - self.start[b][None])
            for i in range(len(gap)):
                if gap.shape[1] and gap[i].min() <= APART and gap[:, gap[i].argmin()].argmin() == i:
                    block = date if len(self.start[a]) < 40 else f"{date} {int((self.start[a][i] - min(v[0] for v in self.start.values())) // 720)}"
                    self.cases.append((block, a, i, b, int(gap[i].argmin())))

    def usual(self, tag):
        """lengths of other dates and their weights, every date alike"""
        v = {t: x[:, 1] - x[:, 0] for t, x in self.strangers.items() if t[:8] != tag[:8] and len(x)}
        dates = defaultdict(int)
        for t, x in v.items():
            dates[t[:8]] += len(x)
        return np.concatenate(list(v.values())), np.concatenate([np.full(len(x), 1 / dates[t[:8]]) for t, x in v.items()])

    def stranger(self, a, i, b, j, near):
        g, (x, u), (y, v) = self.start[a][i] - self.start[b][j], self.usual(a), self.usual(b)
        room = lambda t, d: self.start[t][d + 1] - self.start[t][d] if d + 1 < len(self.start[t]) else np.inf
        u, v = u * (x < room(a, i)), v * (y < room(b, j))                    # a dive must end before the whale's next one begins
        return (u[:, None] * v * (np.abs(g + x[:, None] - y) <= near)).sum() / (u.sum() * v.sum())

    def rivals(self, length=None, near=NEAR):
        """for every pair of dives: ended within five minutes?, and the chance of it from other whales, from the two whales' other dives, and from those of the same hours"""
        L, out = length or self.length, []
        if (near, len(self.cases)) not in self.known:                        # other whales' lengths do not change from one made-up world to the next
            self.known[near, len(self.cases)] = [self.stranger(a, i, b, j, near) for _, a, i, b, j in self.cases]
        room = {t: np.r_[np.diff(s), np.inf] for t, s in self.start.items()}
        for (block, a, i, b, j), other in zip(self.cases, self.known[near, len(self.cases)]):
            g = self.start[a][i] - self.start[b][j]
            row = [abs(g + L[a][i] - L[b][j]) <= near, other]
            for hours in (np.inf, HOURS):
                k = [np.flatnonzero((np.arange(len(L[t])) != d) & (L[t] < room[t][d]) & (np.abs(self.start[t] - self.start[t][d]) <= 60 * hours)) for t, d in ((a, i), (b, j))]
                row.append(np.mean(np.abs(g + L[a][k[0]][:, None] - L[b][k[1]]) <= near) if len(k[0]) and len(k[1]) else np.nan)
            out.append(row)
        return np.array(out, float).reshape(-1, 4)

    def dealt(self, rng):
        """each whale's lengths dealt anew over its own starts, each fitting before the next dive"""
        out = {}
        for t, x in self.length.items():
            room = np.r_[np.diff(self.start[t]), np.inf]
            x = x.copy()
            for _ in range(20 * len(x)):                                     # random swaps that keep every dive fitting
                i, j = rng.integers(len(x), size=2)
                if x[i] < room[j] and x[j] < room[i]:
                    x[i], x[j] = x[j], x[i]
            out[t] = x
        return out


def load(folder):
    g, d = gulf(), dominica(Path(folder) / "S06")
    w, alone, pairs = clicked(str(Path(folder) / "clicks" / "clall.txt"))
    others = {f"{t[:4]}{t[4:]}": v for t, v in d.items()}
    return [Sea("Dominica, depth", {t: v for t, v in d.items() if t[8] in CLOCK.get(t[:8], {})},
                [(k, k + a, k + b) for k, c in CLOCK.items() for a, b in combinations(c, 2) if k + a in d and k + b in d], others),
            Sea("Gulf of California, depth", g, [("Gulf of California", a, b) for a, b in combinations(sorted(g), 2)], far(folder)),
            Sea("other seas, clicks", w, pairs, alone)]


def far(folder):
    """six whales of the Gulf of California tagged at other times, so that the usual length is not the pair's own"""
    sys.path.insert(0, str(HERE.parent / "far-depth"))
    from tags import dives as cut, load as read
    return {k: cut(*v)[:, :2] / 60 for k, v in read(str(Path(folder) / "GOC")).items() if k not in ("4405841", "4405843", "4400837", "4405963")}


def count(seas):
    for s in seas:
        blocks = defaultdict(int)
        for c in s.cases:
            blocks[c[0]] += 1
        print(f"{s.name}: {len(s.dives)} whales, {sum(map(len, s.length.values()))} dives, {len(s.cases)} pairs of dives begun within {APART:.0f} min in {len(blocks)} blocks: " + ", ".join(f"{k} {v}" for k, v in blocks.items()))
        gap = np.array([abs(s.start[a][i] - s.start[b][j]) for _, a, i, b, j in s.cases])
        x = np.concatenate(list(s.length.values()))
        y, w = s.usual("")
        print(f"   begun within 2 min {np.sum(gap <= 2)}, 2 to 15 {np.sum((gap > 2) & (gap <= 15))}, later {np.sum(gap > 15)}; length of their dives {np.median(x):.0f} min ({np.quantile(x, .25):.0f} to {np.quantile(x, .75):.0f}), "
              f"of {len(s.strangers)} other whales {np.median(y):.0f} ({np.quantile(y, .25):.0f} to {np.quantile(y, .75):.0f})")
        few = [t for t, v in s.length.items() if len(v) < 3]
        print("   whales with fewer than 3 dives:", few)


def tell(x, block):
    """observed less expected in 100 pairs, with a 95% range from leaving out one block at a time and Student's t"""
    ok = ~np.isnan(x)
    x, block = x[ok], np.asarray(block)[ok]
    names = np.unique(block)
    left = np.array([x[block != b].mean() for b in names])
    n = len(names)
    size = np.array([(block == b).sum() for b in names])
    h = len(x) / size                                                       # jackknife for blocks of unequal size (Busing and others 1999)
    pseudo = h * x.mean() - (h - 1) * left
    centre = n * x.mean() - ((1 - size / len(x)) * left).sum()
    se = np.sqrt((((pseudo - centre) ** 2) / (h - 1)).sum() / n)
    return 100 * x.mean(), 100 * (x.mean() - student.ppf(.975, n - 1) * se), 100 * (x.mean() + student.ppf(.975, n - 1) * se), len(x), n


def follow(s, share, rng):
    """this share of the pairs: the whale that would stay down longer comes up within three minutes of the other"""
    L = s.dealt(rng)
    for _, a, i, b, j in s.cases:
        if rng.random() < share:
            u, v = s.start[a][i] + L[a][i], s.start[b][j] + L[b][j]
            t, d, end = (a, i, v) if u > v else (b, j, u)
            new = end + rng.uniform(0, 3) - s.start[t][d]
            if 5 < new < L[t][d]:
                L[t][d] = new
    return L


SETS = {"all": (0, 1, 2), "Dominica and other seas": (0, 2), "Gulf of California": (1,)}


def planted(seas, share, worlds=400):
    rng = np.random.default_rng(3)
    for share in (share,):
        got = defaultdict(list)
        for _ in range(worlds):
            r = [s.rivals(follow(s, share, rng)) for s in seas]
            for name, k in SETS.items():
                x, block = np.concatenate([r[q] for q in k]), [c[0] for q in k for c in seas[q].cases]
                got[name].append([tell(x[:, 0] - x[:, c], block)[:3] for c in (1, 2, 3)])
        for name, g in got.items():
            g = np.array(g)
            print(f"  {share:.0%} follow, {name}: " + "; ".join(f"beyond {w} {g[:, c, 0].mean():+.1f} (spread {g[:, c, 0].std():.1f}), range above 0 in {np.mean(g[:, c, 1] > 0):.0%}, below {HABIT} in {np.mean(g[:, c, 2] < HABIT):.0%}"
                  for c, w in ((1, "own other dives"), (2, "own dives of the hours"))), flush=True)


def score(seas, length=None):
    r = {}
    for near in (NEAR, 2., 10.):
        r[near] = [s.rivals(length and length[k], near) for k, s in enumerate(seas)]
    C = [c for s in seas for c in s.cases]
    x, sea = {n: np.concatenate(v) for n, v in r.items()}, np.concatenate([np.full(len(s.cases), k) for k, s in enumerate(seas)])
    block = np.array([c[0] for c in C])
    gap = np.concatenate([[abs(s.start[a][i] - s.start[b][j]) for _, a, i, b, j in s.cases] for s in seas])
    end = np.concatenate([[(length[k] if length else s.length)[t][d] + s.start[t][d] for _, a, i, b, j in s.cases for t, d in ((a, i), (b, j))] for k, s in enumerate(seas)]).reshape(-1, 2)

    def line(name, k, near=NEAR):
        k = k & ~np.isnan(x[near]).any(1)                                    # the same pairs for every comparison
        y = x[near][k]
        t = [tell(y[:, 0] - y[:, c], block[k]) for c in (1, 2, 3)]
        print(f"   {name}: {t[2][3]} pairs, {t[2][4]} blocks, together {100 * y[:, 0].mean():.0f} in 100; whales of other days {100 * y[:, 1].mean():.0f}, own other dives {100 * y[:, 2].mean():.0f}, own dives of the hours {100 * y[:, 3].mean():.0f}"
              f" | beyond other days {t[0][0]:+.1f} ({t[0][1]:+.1f} to {t[0][2]:+.1f}), beyond own dives {t[1][0]:+.1f} ({t[1][1]:+.1f} to {t[1][2]:+.1f}), beyond the hours {t[2][0]:+.1f} ({t[2][1]:+.1f} to {t[2][2]:+.1f})", flush=True)
        return t[2]

    every = np.ones(len(sea), bool)
    print("PLANNED. Pairs of dives begun within 25 minutes of each other. How many end within 5 minutes of each other, in 100 pairs?")
    v = line("1. all", every)
    print("   VERDICT 1: " + ("more than their clocks" if v[1] > 0 else f"a habit of one in ten excluded" if v[2] < HABIT else "undecided"))
    v = line("2. outside the Gulf of California", sea != 1)
    print("   VERDICT 2: " + ("seen elsewhere too" if v[1] > 0 else "not shown elsewhere"))
    print("\nBESIDE, no vote")
    for k, s in enumerate(seas):
        line(s.name, sea == k)
    for name, k in (("begun within 2 minutes", gap <= 2), ("begun 2 to 15 minutes apart", (gap > 2) & (gap <= 15)), ("begun 15 to 25 minutes apart", gap > 15)):
        line(name, k)
    for near in (2., 10.):
        line(f"ends within {near:.0f} minutes", every, near)
    first = np.argsort(end, 1)[:, 0]
    begun = np.array([[s.start[a][i], s.start[b][j]] for s in seas for _, a, i, b, j in s.cases])
    lead = np.argsort(begun, 1)[:, 0]
    late = gap > 2
    print(f"   of the {late.sum()} pairs begun over 2 minutes apart, the whale that left first also came back first in {np.mean((first == lead)[late]):.0%}")


def main():
    seas = load(sys.argv[1])
    if "--count" in sys.argv:
        count(seas)
    if "--planted" in sys.argv:
        planted(seas, float(sys.argv[sys.argv.index("--planted") + 1]))
    if "--score" in sys.argv:
        score(seas)


if __name__ == "__main__":
    main()
