"""Does another whale's call wear away or pull a caller's own coda pattern?

Forecasts the kind of a caller's next coda from its own earlier codas in the
same recording, then lets the calls of other voices weaken that memory or join it.
Plan: experiments/call-memory-plan.md

python3 -I experiments/call_memory.py --dialogues CSV --simulate   # planted worlds, prints no real result
python3 -I experiments/call_memory.py --dialogues CSV              # real score
"""
import argparse
import csv
import hashlib
import itertools
from collections import Counter, defaultdict

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
INF = np.inf
TAU = [INF, 5, 10, 20, 40, 80, 160, 320]      # seconds until an earlier call has 1/e of its weight
KAP = [INF, .5, 1, 2, 4, 8, 16]               # the same in own calls since
MU = [INF, 1, 2, 4, 8, 16, 32]                # the same in other voices' calls since
RHO = [0, .03, .1, .3, 1]                     # weight of another voice's call against an own one
FLOOR = np.array([0, .03, .1, .3])            # part of the weight that never fades
BETA = np.array([.05, .1, .2, .4, .8, 1.6, 3.2])  # weight of the general mix from other dates
MIN_TARGETS, GAIN, ALPHA = 20, .01, .025


LONG = 1.5                                    # longest over shortest gap of a call that is not regular


def kind(gaps):
    """Click count, and which gaps are long if the longest is LONG x the shortest."""
    if LONG is None:
        return str(min(len(gaps) + 1, 11))
    n = len(gaps) + 1
    if n > 10:
        return "11+"
    if len(gaps) < 2 or max(gaps) < LONG * min(gaps):
        return f"{n}R"
    cut = (max(gaps) * min(gaps)) ** .5
    return f"{n}" + "".join("L" if g > cut else "s" for g in gaps)


def load(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "unexpected input file"
    rows = []
    for i, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines())):
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{j}"]) for j in range(1, n)]
        if n < 3 or min(gaps) <= 0:
            continue
        rows.append(dict(line=i + 2, rec=r["REC"], tag=r["REC"][:6], date=r["REC"][:5], who=r["Whale"],
                         t=float(r["TsTo"]), gaps=gaps, kind=kind(gaps), repeat=False))
    # a call seen on two tags of one date is scored once; one call credited to two voices is dropped
    seen, out = defaultdict(list), []
    for r in rows:
        twins = [s for s in seen[r["date"], len(r["gaps"])]
                 if max(abs(a - b) for a, b in zip(r["gaps"], s["gaps"])) < .002]
        if any(s["rec"] == r["rec"] and abs(s["t"] - r["t"]) < .5 for s in twins):
            continue
        r["repeat"] = any(s["tag"] != r["tag"] for s in twins)
        seen[r["date"], len(r["gaps"])].append(r)
        out.append(r)
    out.sort(key=lambda r: (r["rec"], r["t"], r["line"]))
    counts = Counter(r["kind"] for r in out)
    for r in out:
        if counts[r["kind"]] < 10:
            r["kind"] = "other"
    return out


class Layout:
    """Who called when. Kinds are supplied separately, so planted worlds can reuse it."""

    def __init__(self, rows, rng=None):
        """With rng, the calls of other voices are rotated in time within each recording."""
        self.rows = rows
        rec = defaultdict(list)
        for i, r in enumerate(rows):
            rec[r["rec"]].append(i)
        t = np.array([r["t"] for r in rows])
        who = np.array([r["who"] for r in rows])
        tgt, own, oth = [], [], []
        for idx in map(np.array, rec.values()):
            span = t[idx[-1]] - t[idx[0]] + 1
            for w in sorted(set(who[idx])):
                mine, others = idx[who[idx] == w], idx[who[idx] != w]
                to = t[others]
                if rng is not None and len(to):
                    to = t[idx[0]] + (to - t[idx[0]] + rng.uniform(0, span)) % span
                    order = np.argsort(to)
                    others, to = others[order], to[order]
                upto = np.searchsorted(to, t[mine])       # other calls started before each own call
                for p in range(1, len(mine)):
                    i = mine[p]
                    if rows[i]["repeat"]:
                        continue
                    tgt.append(i)
                    own.append((mine[:p], t[i] - t[mine[:p]], np.arange(p - 1, -1, -1), upto[p] - upto[:p]))
                    oth.append((others[:upto[p]], t[i] - to[:upto[p]]))
        self.tgt = np.array(tgt)
        self.flat, self.dt, self.dk, self.dm = (np.concatenate(v) for v in zip(*own))
        self.oflat, self.odt = (np.concatenate(v) for v in zip(*oth))
        self.size = np.array([len(v[0]) for v in own])
        self.owner = np.repeat(np.arange(len(tgt)), self.size)
        self.oowner = np.repeat(np.arange(len(tgt)), [len(v[0]) for v in oth])
        self.tdate = np.array([rows[i]["date"] for i in tgt])
        n = Counter(self.tdate)
        self.dates = sorted(d for d in n if n[d] >= MIN_TARGETS)
        self.avg = np.array([(self.tdate == d) / n[d] for d in self.dates])


def background(rows, kinds):
    """Mix of kinds on all other dates, dates weighted equally."""
    names = sorted(set(kinds))
    pos = {k: i for i, k in enumerate(names)}
    per = defaultdict(lambda: np.full(len(names), .5))
    for r, k in zip(rows, kinds):
        per[r["date"]][pos[k]] += 1
    share = {d: v / v.sum() for d, v in per.items()}
    return pos, {d: np.mean([v for e, v in share.items() if e != d], axis=0) for d in share}


def losses(lay, kinds, models=("last", "none", "T", "K", "TM", "TC")):
    """Mean bits per target by model: [date, setting...]."""
    rows, kinds = lay.rows, list(kinds)
    pos, back = background(rows, kinds)
    code = np.array([pos[k] for k in kinds])
    b = np.array([back[rows[i]["date"]][code[i]] for i in lay.tgt])
    n = len(lay.tgt)
    same = code[lay.flat] == code[lay.tgt][lay.owner]
    osame = code[lay.oflat] == code[lay.tgt][lay.oowner]

    def total(w, other=False):
        own, eq = (lay.oowner, osame) if other else (lay.owner, same)
        return np.array([np.bincount(own, w * eq, n), np.bincount(own, w, n)])

    def score(faded, flat):
        """Bits for every floor and beta. faded, flat: matching and total weight per target."""
        h, s = FLOOR[:, None, None] * flat + (1 - FLOOR[:, None, None]) * faded, None
        h, s = h[:, 0], h[:, 1]
        be = BETA[:, None, None]
        return np.moveaxis(-np.log2((be * b + h) / (be + s)) @ lay.avg.T, -1, 0)

    one = total(np.ones(len(lay.dt)))
    fade = {t: np.exp(-lay.dt / t) for t in TAU}
    out = {}
    if "last" in models:
        last = total((lay.dk == 0) * 1.)
        out["last"] = [score(last, last)]
    if "none" in models:
        out["none"] = [score(one, one)]
    base = {t: total(w) for t, w in fade.items()}
    if "T" in models:
        out["T"] = [score(base[t], one) for t in TAU]
    if "K" in models:
        out["K"] = [score(total(np.exp(-lay.dk / k)), one) for k in KAP]
    if "TM" in models:
        out["TM"] = [score(total(fade[t] * np.exp(-lay.dm / m)), one) for t in TAU for m in MU]
    if "TC" in models:
        oone = total(np.ones(len(lay.odt)), True)
        obase = {t: total(np.exp(-lay.odt / t), True) for t in TAU}
        out["TC"] = [score(base[t] + r * obase[t], one + r * oone) for t in TAU for r in RHO]
    return {m: np.stack(v, 1) for m, v in out.items()}


SETTINGS = {"last": [()], "none": [()], "T": TAU, "K": KAP, "TM": list(itertools.product(TAU, MU)),
            "TC": list(itertools.product(TAU, RHO))}


def held_out(loss):
    """Settings chosen on the other dates, scored on the one left out."""
    score, picks = {}, {}
    for m, v in loss.items():
        flat = v.reshape(len(v), -1)
        best = [int(np.argmin(flat.sum(0) - flat[d])) for d in range(len(flat))]
        score[m] = flat[np.arange(len(flat)), best]
        where = [np.unravel_index(x, v.shape[1:]) for x in best]
        picks[m] = Counter((SETTINGS[m][x], float(BETA[y]), float(FLOOR[f])) for x, y, f in where)
    return score, picks


def flip_p(v):
    """Exact two-sided sign-flip test over dates."""
    signs = np.array(list(itertools.product((1, -1), repeat=len(v))))
    return float(np.mean(np.abs(signs @ v) >= abs(v.sum()) - 1e-12))


def fit_gain(loss, plain, m):
    """Bits saved over T with the best settings for all dates together."""
    return plain - loss[m].mean(0).min()


def rotations(rows, kinds, runs, plain, first=0):
    """The same fit after rotating the other voices' calls within each recording."""
    out = []
    for seed in range(first, first + runs):
        v = losses(Layout(rows, np.random.default_rng(1000 + seed)), kinds, ("TM", "TC"))
        out.append([fit_gain(v, plain, "TM"), fit_gain(v, plain, "TC")])
    return np.array(out)


def share(rot, x):
    return (1 + (rot >= x - 1e-12).sum()) / (1 + len(rot))


def plant(lay, base, rng, tau=INF, kap=INF, mu=INF, rho=0., beta=.2, bouts=False, mood=0):
    """Kinds drawn from a known memory on the real timetable."""
    rows, (names, probs) = lay.rows, base
    kinds, rec = [None] * len(rows), defaultdict(list)
    for i, r in enumerate(rows):
        rec[r["rec"]].append(i)
    for idx in rec.values():
        mix = rng.dirichlet(probs * 2 + 1e-3) if bouts else probs
        until = -INF
        for p, i in enumerate(idx):
            if mood and rows[i]["t"] > until:             # a shared mix that changes for everyone at once
                mix, until = rng.dirichlet(probs * 2 + 1e-3), rows[i]["t"] + rng.exponential(mood)
            past = idx[:p]
            mine = np.array([rows[j]["who"] == rows[i]["who"] for j in past], bool)
            if p and (rho or mine.any()):
                age = rows[i]["t"] - np.array([rows[j]["t"] for j in past])
                own = mine.sum() - np.cumsum(mine)
                oth = (~mine).sum() - np.cumsum(~mine)
                w = np.exp(-(age / tau + own / kap + oth / mu)) * np.where(mine, 1, rho)
                if rng.random() < w.sum() / (w.sum() + beta):
                    kinds[i] = kinds[past[rng.choice(p, p=w / w.sum())]]
                    continue
            kinds[i] = names[rng.choice(len(names), p=mix)]
    return kinds


WORLDS = {
    "fades in 20 s": dict(tau=20), "fades in 80 s": dict(tau=80), "fades in 2 own calls": dict(kap=2),
    "20 s, bouts with own mix": dict(tau=20, beta=.5, bouts=True),
    "2 own calls, bouts": dict(kap=2, beta=.5, bouts=True),
    "shared mood for 30 s": dict(tau=20, beta=.5, mood=30), "shared mood for 120 s": dict(tau=20, beta=.5, mood=120),
    "40 s, worn by 4 others": dict(tau=40, mu=4), "40 s, worn by 2 others": dict(tau=40, mu=2),
    "40 s, others weigh .1": dict(tau=40, rho=.1), "40 s, others weigh .3": dict(tau=40, rho=.3),
}


def simulate(lay, runs, turns, part):
    c = Counter(r["kind"] for r in lay.rows)
    base = list(c), np.array(list(c.values())) / sum(c.values())
    for w, (name, par) in enumerate(WORLDS.items()):
        if part is not None and w != part:
            continue
        res, gains = Counter(), []
        for seed in range(runs):
            kinds = plant(lay, base, np.random.default_rng(seed), **par)
            loss = losses(lay, kinds)
            s, _ = held_out(loss)
            tk, plain = s["K"] - s["T"], loss["T"].mean(0).min()
            if flip_p(tk) < .05:
                res["time" if tk.mean() > 0 else "own calls"] += 1
            rot = rotations(lay.rows, kinds, turns, plain)
            real = [fit_gain(loss, plain, m) for m in ("TM", "TC")]
            gains.append(real + [tk.mean()])
            for x, name2 in enumerate(("WEAR", "PULL")):
                res[name2] += bool(real[x] >= GAIN and share(rot[:, x], real[x]) < ALPHA)
        g = np.mean(gains, 0)
        print(f"{name:26s} of {runs}: {({k: int(v) for k, v in res.items()})}; mean gains wear {g[0]:+.3f} pull {g[1]:+.3f} time over own calls {g[2]:+.3f}", flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dialogues", required=True)
    a.add_argument("--simulate", type=int, nargs="?", const=20, default=0)
    a.add_argument("--part", type=int, help="run one planted world by number, 0 to 10")
    a.add_argument("--turns", type=int, default=200)
    a.add_argument("--kinds", choices=("plan", "count", "fine"), default="plan", help="post hoc: click count only, or a 1.3 limit")
    a = a.parse_args()
    global LONG
    LONG = {"plan": 1.5, "count": None, "fine": 1.3}[a.kinds]
    rows = load(a.dialogues)
    lay = Layout(rows)
    last = lay.dk == 0
    print(f"{len(rows)} calls, {len(lay.tgt)} targets on {len(lay.dates)} dates with at least {MIN_TARGETS}, "
          f"{len(set(r['kind'] for r in rows))} kinds")
    print(f"previous own call: median {np.median(lay.dt[last]):.1f} s earlier, another voice between in {(lay.dm[last] > 0).mean():.0%}; "
          f"rank order of time and own calls r = {np.corrcoef(np.log(lay.dt), np.log1p(lay.dk))[0, 1]:.2f}")
    if a.simulate:
        return simulate(lay, a.simulate, min(a.turns, 40), a.part)
    kinds = [r["kind"] for r in rows]
    loss = losses(lay, kinds)
    s, picks = held_out(loss)
    print("held-out bits per call, mean of dates; most chosen (setting, beta, floor)")
    for m in s:
        print(f"  {m:5s}{s[m].mean():.3f}  {picks[m].most_common(1)[0]}")
    plain = loss["T"].mean(0).min()
    rot = rotations(rows, kinds, a.turns, plain)
    rng = np.random.default_rng(1)
    for name, g in (("P1 fading memory over never fading", s["none"] - s["T"]),
                    ("P2 whole memory over last call only", s["last"] - s["T"]),
                    ("P3 WEAR other calls weaken memory", s["T"] - s["TM"]),
                    ("P4 PULL other calls join memory", s["T"] - s["TC"]),
                    ("-- time over own calls, not separable", s["K"] - s["T"])):
        boot = np.sort(rng.choice(g, (10000, len(g))).mean(1))
        print(f"{name}: held-out {g.mean():+.4f} [{boot[250]:+.4f}, {boot[9749]:+.4f}], {(g > 0).sum()}/{len(g)} dates, "
              f"p {flip_p(g):.4f}, without best date {np.sort(g)[:-1].mean():+.4f}")
    for x, m in enumerate(("TM", "TC")):
        f, r = fit_gain(loss, plain, m), rot[:, x]
        p = share(r, f)
        print(f"{('WEAR', 'PULL')[x]}: fitted gain {f:+.4f}; rotated mean {r.mean():+.4f}, 95th {np.quantile(r, .95):+.4f}, "
              f"p {p:.4f} of {len(r)}; {'SUPPORTED' if f >= GAIN and p < ALPHA else 'NOT SHOWN'}")
    print("by date: targets, bits with T, gains P1 P2 P3 P4")
    for i, d in enumerate(lay.dates):
        print(f"  {d} {(lay.tdate == d).sum():4d} {s['T'][i]:.3f} " + " ".join(
            f"{x[i]:+.3f}" for x in (s["none"] - s["T"], s["last"] - s["T"], s["T"] - s["TM"], s["T"] - s["TC"])))


if __name__ == "__main__":
    main()
