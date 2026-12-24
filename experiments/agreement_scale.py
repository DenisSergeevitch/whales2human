"""On what time scale do two whales sound alike: seconds, one episode or one day?

For the same coda, how often does another coda have the same kind if it is
another caller's coda from the last seconds, from elsewhere in the episode,
any coda from another episode of the day, or a coda from another day?
Plan: experiments/agreement-scale-plan.md

python3 -I experiments/agreement_scale.py --dialogues CSV --count      # opportunities only
python3 -I experiments/agreement_scale.py --dialogues CSV --simulate   # planted worlds
python3 -I experiments/agreement_scale.py --dialogues CSV              # real score
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
NEAR, FAR, APART, MIN_CALLS = 5., 15., 300., 15     # s, s, s, calls per date


def kind(gaps, rule="plan"):
    """Click count and which gaps are long; regular if longest < limit x shortest."""
    n = len(gaps) + 1
    if rule == "count" or n > 10:
        return str(min(n, 11))
    if max(gaps) < {"plan": 1.5, "fine": 1.3}[rule] * min(gaps):
        return f"{n}R"
    cut = (max(gaps) * min(gaps)) ** .5
    return f"{n}" + "".join("L" if g > cut else "s" for g in gaps)


def load(path, rule="plan"):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "unexpected input file"
    seen, out = defaultdict(list), []
    for i, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines())):
        n = int(r["nClicks"])
        g = [float(r[f"ICI{j}"]) for j in range(1, n)]
        if n < 3 or min(g) <= 0:
            continue
        c = dict(line=i + 2, rec=r["REC"], file=r["REC"].split("_")[0], tag=r["REC"][:6], date=r["REC"][:5],
                 who=r["Whale"], t=float(r["TsTo"]), gaps=g, kind=kind(g, rule))
        # one view of a call that is on two tags or credited twice
        if any(max(abs(a - b) for a, b in zip(g, s["gaps"])) < .002 and (s["tag"] != c["tag"] or (s["rec"] == c["rec"] and abs(s["t"] - c["t"]) < .5))
               for s in seen[c["date"], n]):
            continue
        seen[c["date"], n].append(c)
        out.append(c)
    return out


class Layout:
    """For every scored call, the weight of all other calls in each of four comparisons."""

    def __init__(self, rows, near=NEAR, far=FAR, one_file=False):
        self.rows, n = rows, len(rows)
        t = np.array([r["t"] for r in rows])
        get = lambda k: np.unique([r[k] for r in rows], return_inverse=True)[1]
        rec, who, date, file = map(get, ("rec", "who", "date", "file"))
        self.date, self.names = date, sorted({r["date"] for r in rows})
        self.W = {k: [] for k in ("moment", "episode", "day", "elsewhere")}
        self.idx = []
        lag = lambda i: t[i] - t
        size = Counter(date)
        recsize = Counter(rec)
        elsewhere = np.array([1 / size[d] for d in date])
        perrec = np.array([1 / recsize[r] for r in rec])
        for i in range(n):
            other = (rec == rec[i]) & (who != who[i])
            m = other & (lag(i) > 0) & (lag(i) <= near)
            e = other & (np.abs(lag(i)) > far)
            d = (date == date[i]) & (rec != rec[i]) & (((file != file[i]) & (not one_file)) | ((file == file[i]) & (np.abs(lag(i)) > APART)))
            if not (m.any() and e.any() and d.any()):
                continue
            self.idx.append(i)
            for k, w in (("moment", m * 1.), ("episode", e * 1.), ("day", d * perrec), ("elsewhere", (date != date[i]) * elsewhere)):
                self.W[k].append((w / w.sum()).astype(np.float32))
        self.idx = np.array(self.idx)
        self.switch = []                              # call, own last, last heard, other voices' far calls
        for i in self.idx:
            same = np.flatnonzero((rec == rec[i]) & (lag(i) > 0))
            mine = same[who[same] == who[i]]
            heard = same[(who[same] != who[i]) & (lag(i)[same] <= near)]
            if len(mine):
                self.switch.append((i, mine[np.argmax(t[mine])], heard[np.argmax(t[heard])],
                                    np.flatnonzero((rec == rec[i]) & (who != who[i]) & (np.abs(lag(i)) > far))))
        self.W = {k: np.array(v) for k, v in self.W.items()}
        c = Counter(date[self.idx])
        self.dates = [d for d in range(len(self.names)) if c[d] >= MIN_CALLS]

    def score(self, kinds):
        """Share of agreement by date: [date, comparison]."""
        code = np.unique(kinds, return_inverse=True)[1]
        out = []
        hit = (code[self.idx][:, None] == code[None])
        per = {k: (w * hit).sum(1) for k, w in self.W.items()}
        for d in self.dates:
            date_mask = self.date[self.idx] == d
            out.append([per[k][date_mask].mean() for k in ("moment", "episode", "day", "elsewhere")])
        return np.array(out)


    def switches(self, kinds):
        """The caller's last kind was X and it heard Y. Does it go to Y more often than to
        what the other voices say elsewhere in the episode? By date: [heard, elsewhere, calls]."""
        code = np.unique(kinds, return_inverse=True)[1]
        per = defaultdict(list)
        for i, mine, heard, far in self.switch:
            x, y, z = code[mine], code[heard], code[far]
            z = z[z != x]
            if y != x and len(z):
                per[self.date[i]].append((code[i] == y, (z == code[i]).mean()))
        return np.array([(*np.mean(v, 0), len(v)) for v in per.values() if len(v) >= 5]).reshape(-1, 3)


def flip_p(g):
    """Exact two-sided sign-flip test over dates."""
    if len(g) < 5:
        return 1.
    signs = np.array(np.meshgrid(*[(1, -1)] * len(g))).reshape(len(g), -1).T
    return float(np.mean(np.abs(signs @ g) >= abs(g.sum()) - 1e-12))


def summary(v, runs=4000, seed=1):
    """Means, steps and the share of the excess that belongs to the moment."""
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(v), (runs, len(v)))
    b = v[pick].mean(1)
    ci = lambda x: tuple(np.quantile(x, (.025, .975)))
    m = v.mean(0)
    steps = {"moment over episode": (0, 1), "episode over day": (1, 2), "day over other days": (2, 3), "moment over other days": (0, 3)}
    out = {k: (m[a] - m[c], *ci(b[:, a] - b[:, c]), int((v[:, a] > v[:, c]).sum())) for k, (a, c) in steps.items()}
    part = (b[:, 0] - b[:, 1]) / np.where(b[:, 0] - b[:, 3] > 0, b[:, 0] - b[:, 3], np.nan)
    out["share"] = ((m[0] - m[1]) / (m[0] - m[3]), *np.nanquantile(part, (.025, .975)))
    return m, out


def verdict(o):
    lo, hi = o["share"][1:]
    if o["moment over other days"][1] <= 0:
        return "NO AGREEMENT"
    return "MOSTLY SETTING" if hi < .5 else "MOSTLY MOMENT" if lo > .5 else "OPEN"


def plant(rows, rng, day=0., episode=0., pull=0., own=.55, mood=0):
    """Each call repeats the caller's last kind, or copies another voice's last call within 5 s,
    or draws from a mix that is shifted by the day and by the episode."""
    names, n = zip(*Counter(r["kind"] for r in rows).items())
    base = np.array(n) / sum(n)
    dm, rm, last, until, out = {}, {}, {}, {}, [None] * len(rows)
    draw = lambda p, w: (1 - w) * p + w * rng.dirichlet(base * 2 + 1e-3)
    for i in sorted(range(len(rows)), key=lambda i: (rows[i]["rec"], rows[i]["t"])):
        r = rows[i]
        if mood and r["t"] > until.get(r["rec"], -1):           # an episode mix that changes for all at once
            until[r["rec"]] = r["t"] + rng.exponential(mood)
            rm.pop(r["rec"], None)
        d = dm.setdefault(r["date"], draw(base, day))
        q = rm.setdefault(r["rec"], draw(d, episode))
        mine, heard = last.get((r["rec"], r["who"])), last.get(r["rec"])
        x = rng.random()
        if x < pull and heard and heard[2] != r["who"] and r["t"] - heard[1] <= NEAR:
            k = heard[0]
        elif x < pull + own and mine:
            k = mine[0]
        else:
            k = names[rng.choice(len(names), p=q)]
        out[i] = k
        last[r["rec"], r["who"]] = last[r["rec"]] = (k, r["t"], r["who"])
    return out


WORLDS = {
    "nothing shared": {}, "day mix": dict(day=.7), "day and episode mix": dict(day=.5, episode=.6),
    "mix changing every 30 s": dict(day=.3, episode=.6, mood=30), "mix changing every 120 s": dict(day=.3, episode=.6, mood=120),
    "copying 10%": dict(pull=.1), "copying 30%": dict(pull=.3),
    "day mix, copying 20%": dict(day=.5, pull=.2), "episode mix, copying 20%": dict(day=.3, episode=.5, pull=.2),
}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dialogues", required=True)
    a.add_argument("--count", action="store_true")
    a.add_argument("--simulate", type=int, nargs="?", const=100, default=0)
    a.add_argument("--one-file", action="store_true", help="post hoc: day comparison only inside one file, which has one clock")
    a.add_argument("--part", type=int, choices=(0, 1, 2))
    a.add_argument("--kinds", choices=("plan", "count", "fine"), default="plan")
    a.add_argument("--near", type=float, default=NEAR)
    a.add_argument("--far", type=float, default=FAR)
    a = a.parse_args()
    rows = load(a.dialogues, a.kinds)
    lay = Layout(rows, a.near, a.far, a.one_file)
    c = Counter(lay.names[d] for d in lay.date[lay.idx])
    print(f"{len(rows)} calls; {len(lay.idx)} have all four comparisons, in {len({rows[i]['rec'] for i in lay.idx})} episodes; by date {dict(c)}; "
          f"{len(lay.dates)} dates with at least {MIN_CALLS}")
    if a.count:
        return
    if a.simulate:
        for x, (name, par) in enumerate(WORLDS.items()):
            if a.part is not None and x % 3 != a.part:
                continue
            res, m, extra = Counter(), [], []
            for s in range(a.simulate):
                kinds = plant(rows, np.random.default_rng(s), **par)
                v = lay.score(kinds)
                mean, o = summary(v, 500)
                w = lay.switches(kinds)
                g = w[:, 0] - w[:, 1]
                res["switch to heard"] += flip_p(g) < .05 and g.mean() > 0
                extra.append((g.mean(), w[:, 2].sum()))
                res[verdict(o)] += 1
                for k in ("moment over episode", "episode over day", "day over other days"):
                    res[k] += o[k][1] > 0
                m.append([*mean, o["share"][0]])
            m = np.median(m, 0)
            x = np.median(extra, 0)
            print(f"{name:26s} switch gain {x[0]:+.3f} on {x[1]:.0f} calls; moment {m[0]:.2f} episode {m[1]:.2f} day {m[2]:.2f} other {m[3]:.2f} share {m[4]:.2f} | of {a.simulate}: "
                  f"{({k: int(x) for k, x in res.items()})}", flush=True)
        return
    v = lay.score([r["kind"] for r in rows])
    m, o = summary(v)
    print("agreement, mean of dates: moment {:.3f}, episode {:.3f}, day {:.3f}, other days {:.3f}".format(*m))
    for k in ("moment over episode", "episode over day", "day over other days", "moment over other days"):
        print(f"  {k}: {o[k][0]:+.3f} [{o[k][1]:+.3f}, {o[k][2]:+.3f}], {o[k][3]}/{len(v)} dates")
    print("  share of the excess that belongs to the moment: {:.2f} [{:.2f}, {:.2f}]".format(*o["share"]))
    print("VERDICT", verdict(o))
    w = lay.switches([r["kind"] for r in rows])
    g = w[:, 0] - w[:, 1]
    b = np.random.default_rng(2).choice(g, (4000, len(g))).mean(1)
    print(f"SWITCH: to the kind just heard {w[:, 0].mean():.3f}, to a kind from elsewhere in the episode {w[:, 1].mean():.3f}, "
          f"difference {g.mean():+.3f} [{np.quantile(b, .025):+.3f}, {np.quantile(b, .975):+.3f}], {(g > 0).sum()}/{len(g)} dates, "
          f"p {flip_p(g):.4f}, {w[:, 2].sum():.0f} calls")
    for d, x in zip(lay.dates, v):
        print(f"  {lay.names[d]} {c[lay.names[d]]:4d} calls  " + " ".join(f"{y:.3f}" for y in x))


if __name__ == "__main__":
    main()
