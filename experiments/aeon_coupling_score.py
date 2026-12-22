"""Usage: python3 -I experiments/aeon_coupling_score.py ROWS.npz PLANTED.npz [--power SIMS [--encounters M]] | --gate MET.npz ... | --test

The beat of T-1171 at AEON's Northeast Channel, from the rows of aeon_coupling.py --moved. Implements aeon-coupling-plan.md.
Without --power, ROWS must hold the pairs at the same moment (--real); they are compared with the turned ones and the
reading is printed. The weights are those of adeon_coupling_score.py (#1545). New: whole encounters are left out and
redrawn, the richest files are left out together, and pairs near in pace are left out with a wider limit.
"""

import argparse
from datetime import date
from pathlib import Path

import numpy as np

FLOOR, CAP = 8.0, 6.0  # ms, and roots of the information: no pair-minute may count for more
ALPHA, LEFT, CLAIM, DRAWS, SEED = 0.05, 0.05, 2.2, 9999, 20261224
SHARP = 1.95  # ms2, the largest SD of the turned data sets that finds CLAIM four times in five (CLAIM ** 2 / 2.49)
TOP, WIDE, JOIN = 5, 0.10, 2  # richest files left out together; wider limit on pace; days that still join an encounter


def sums(rows, files, floor=FLOOR, cap=CAP):
    """Files by turns by (twice the weighted excess, weighted information)."""
    n, k = np.searchsorted(files, rows[:, 0].astype(int)), rows[:, 1].astype(int)
    k -= k.min(initial=0)
    w = np.minimum(1, (rows[:, 6] / floor) ** 4)
    out = np.zeros((len(files), k.max(initial=0) + 1, 2))
    np.add.at(out, (n, k, 0), 2 * w * np.minimum(rows[:, 4], cap * np.sqrt(rows[:, 5])))
    np.add.at(out, (n, k, 1), w * rows[:, 5])
    return out


def draw(table, count, rng):
    """Data sets by files by sums: every file takes one of its turns at random."""
    return table[np.arange(len(table)), rng.integers(0, table.shape[1], (count, len(table)))]


def beat(x):
    """x: ... by files by sums."""
    s = x.sum(-2)
    return s[..., 0] / np.maximum(s[..., 1], 1e-30)


def p_value(seen, base):
    return float((1 + (base >= seen).sum()) / (1 + len(base)))


def encounters(names):
    """Number of the encounter of each date: dates up to JOIN days apart belong together."""
    days = [date.fromisoformat(n).toordinal() for n in names]
    order = np.argsort(days)
    out = np.empty(len(days), int)
    out[order] = np.cumsum(np.append(0, np.diff(np.array(days)[order]) > JOIN))
    return out


def verdict(real, null, push, met, wide=None):
    """real: files by sums; null, push: data sets by files by sums; met: encounter of each file; wide: real and null of
    the pairs with the wider limit on pace."""
    base = beat(null)
    v = {"beat": beat(real), "mean": base.mean(), "sd": base.std(), "left": {}}
    v["p"], v["smaller"] = p_value(v["beat"], base), float((beat(push) <= v["beat"]).mean())
    all_, each = null.sum(1), real[:, 1] / real[:, 1].sum()
    for e in np.unique(met):
        i = met == e
        if each[i].sum() > 0:
            v["left"][int(e)] = p_value(beat(real[~i]), ratio(all_ - null[:, i].sum(1)))
    top = np.argsort(-real[:, 1])[:TOP]
    v["top"] = p_value(beat(np.delete(real, top, 0)), ratio(all_ - null[:, top].sum(1)))
    v["wide"] = p_value(beat(wide[0]), beat(wide[1])) if wide else v["p"]
    v["share"] = float(each.max()), float(max(each[met == e].sum() for e in np.unique(met)))
    return v


def ratio(s):
    return s[..., 0] / np.maximum(s[..., 1], 1e-30)


def reading(v):
    if v["sd"] > SHARP:
        return "undetermined, too few cases"
    if v["p"] <= ALPHA:
        return "found" if max(*v["left"].values(), v["top"], v["wide"]) <= LEFT else "undetermined"
    return "not found" if v["smaller"] <= 0.05 else "undetermined"


def load(path):
    z = np.load(path)
    return z["rows"], [str(d) for d in z["days"]], bool(z["real"])


class Data:
    def __init__(self, rows, planted, names):
        both = np.concatenate([rows, planted])
        self.files, at = np.unique(both[:, 0].astype(int), return_index=True)
        self.names = names
        self.met = encounters(names)[both[at, 3].astype(int)]
        turned = rows[rows[:, 1] >= 0]
        self.null, self.wide = (sums(turned[far(turned, d)], self.files) for d in (0, WIDE))
        self.push = {s: planted[planted[:, 2] == s] for s in np.unique(planted[:, 2])}


def far(rows, limit):
    return np.abs(rows[:, 9] - 1) >= limit


def power(rows, planted, names, sims, many=0):
    """Encounters are drawn with replacement, so that a run of poor or rich ones shows; many of them, or as many as there are."""
    rng, d = np.random.default_rng(SEED), Data(rows, planted, names)
    state = rng.bit_generator.state
    base = draw(d.null, 999, rng)
    rng.bit_generator.state = state  # the same turns for the wider limit
    base_w = draw(d.wide, 999, rng)
    near = draw(sums(d.push[CLAIM], d.files), 999, rng)
    met = np.unique(d.met)
    where = [np.flatnonzero(d.met == e) for e in met]
    print(f"{len(met)} encounters, {len(d.files)} files; turned beat {beat(base).mean():+.2f} ({beat(base).std():.2f}) ms2")
    for size in (None, *d.push):
        t = [d.null, d.wide] if size is None else [sums(d.push[size][far(d.push[size], x)], d.files) for x in (0, WIDE)]
        readings, p, sd, share = [], [], [], []
        for _ in range(sims):
            e = rng.integers(0, len(met), many or len(met))
            i = np.concatenate([where[k] for k in e])
            who = np.concatenate([np.full(len(where[k]), n) for n, k in enumerate(e)])
            turn = rng.integers(0, t[0].shape[1], len(d.files))
            x, y = (q[np.arange(len(q)), np.minimum(turn, q.shape[1] - 1)][i] for q in t)
            v = verdict(x, base[:, i], near[:, i], who, (y, base_w[:, i]))
            readings.append(reading(v))
            p.append(v["p"])
            sd.append(v["sd"])
            share.append(v["share"])
        parts = ", ".join(f"{r} {readings.count(r) / sims:.3f}" for r in sorted(set(readings)))
        name = "no push, all turns" if size is None else f"push {size} ms"
        print(f"  {name}: p <= {ALPHA} in {np.mean(np.array(p) <= ALPHA):.3f}; {parts}; SD {np.median(sd):.2f}", flush=True)


def score(rows, planted, names):
    rng, d = np.random.default_rng(SEED), Data(rows, planted, names)
    now = rows[rows[:, 1] < 0]
    base, base_w = (draw(t, DRAWS, np.random.default_rng(SEED)) for t in (d.null, d.wide))
    near = draw(sums(d.push[CLAIM], d.files), 999, rng)
    v = verdict(sums(now, d.files)[:, 0], base, near, d.met, (sums(now[far(now, WIDE)], d.files)[:, 0], base_w))
    print(f"{len(now)} pair-minutes, {len(np.unique(now[:, 0]))} files, {len(np.unique(d.met))} encounters")
    print(f"BEAT {v['beat']:+.3f} ms2; turned {v['mean']:+.3f} ({v['sd']:.3f}); p {v['p']:.4f}; {100 * v['smaller']:.1f}% of planted sets give no more")
    print(f"  largest file {100 * v['share'][0]:.0f}% of the information, largest encounter {100 * v['share'][1]:.0f}%")
    print(f"  without the {TOP} richest files p {v['top']:.4f}; paces at least {100 * WIDE:.0f}% apart p {v['wide']:.4f}")
    for e, p in v["left"].items():
        days = sorted(n for n, k in zip(d.names, encounters(d.names), strict=True) if k == e)
        print(f"  without {days[0]} to {days[-1]}: p {p:.4f}")
    print(f"READING: {reading(v)}")


def gate(paths):
    """Whales that never met (aeon_coupling.py --never-met): how often does a data set without any push have a small p?"""
    p, z = [], []
    for path in paths:
        rows, names, _ = load(path)
        d = Data(rows, rows[:0], names)
        base = beat(draw(d.null, DRAWS, np.random.default_rng(SEED)))
        seen = beat(sums(rows[rows[:, 1] < 0], d.files)[:, 0])
        p.append(p_value(seen, base))
        z.append((seen - base.mean()) / base.std())
        print(f"  {path.stem}: {len(d.files)} files, beat {seen:+.2f}, turned {base.mean():+.2f} ({base.std():.2f}), p {p[-1]:.3f}")
    small = int((np.array(p) <= ALPHA).sum())
    print(f"{small} of {len(p)} data sets have p <= {ALPHA}; standardised beat {np.mean(z):+.2f} (SD {np.std(z):.2f}); gate {'passed' if len(p) >= 20 and small <= 0.08 * len(p) else 'NOT passed'}")


def self_test():
    rng = np.random.default_rng(0)
    names = [f"2022-0{m}-0{k}" for m in (1, 3, 5, 7) for k in (1, 3)] + ["2022-09-09"]
    assert encounters(names).tolist() == [0, 0, 1, 1, 2, 2, 3, 3, 4]

    def fake(push, only=None):
        return np.array(
            [
                (f, k, 2.2, f // 5, rng.normal() * 0.03 + 0.5e-3 * push * (k < 0 and only in (None, f // 10)), 1e-3, 20.0, 0, 0, 1.3)
                for f in range(45)
                for k in range(-1, 12)
                for _ in range(30)
            ]
        )  # fmt: skip

    def judge(rows, wide=0.0):
        d = Data(rows, rows[rows[:, 1] >= 0], names)
        base, now = draw(d.null, 999, rng), rows[rows[:, 1] < 0]
        return verdict(sums(now, d.files)[:, 0], base, base, d.met)

    assert judge(fake(0))["p"] > 0.01 and reading(judge(fake(12))) == "found"
    one = judge(fake(25, only=1))  # a push in one encounter only is not "found"
    assert one["p"] <= 0.05 and max(one["left"].values()) > LEFT and reading(one) == "undetermined"
    ok = {"sd": 1, "p": 0.04, "left": {0: 0.05}, "top": 0.05, "wide": 0.05, "smaller": 0.5}
    assert reading(ok) == "found" and reading({**ok, "wide": 0.2}) == reading({**ok, "top": 0.2}) == "undetermined"
    assert reading({**ok, "p": 0.3, "smaller": 0.01}) == "not found" and reading({**ok, "sd": 2}).endswith("cases")
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rows", type=Path, nargs="?")
    ap.add_argument("planted", type=Path, nargs="?")
    ap.add_argument("--gate", type=Path, nargs="+", metavar="MET.npz")
    ap.add_argument("--power", type=int, metavar="SIMS")
    ap.add_argument("--encounters", type=int, default=0, metavar="M", help="with --power: draw M encounters, not as many as in ROWS")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.gate:
        return gate(a.gate)
    rows, names, real = load(a.rows)
    planted, same, _ = load(a.planted)
    if names != same:
        raise SystemExit("the two tables hold different days")
    if a.power:
        return power(rows, planted, names, a.power, a.encounters)
    if not real:
        raise SystemExit("no pairs at the same moment in these rows")
    score(rows, planted, names)


if __name__ == "__main__":
    main()
