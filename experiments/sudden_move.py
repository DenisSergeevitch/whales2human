"""Is a listener's sudden movement locked to the end of another whale's coda?

Implements experiments/sudden-move-plan.md. Run with NumPy and SciPy:

    python -I experiments/sudden_move.py "$D" [--details] [--test]

D holds S01/, S19A/ and S06/ as listed in experiments/inputs.sha256.
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = ("106a", "106b", "119a", "119b", "078a", "078b", "078c", "090a", "090b")
TRANSFER = ("091a", "091b", "100a", "100b")
ABSENT = ("061b", "085a", "114b")  # development tags without a local sensor file
# Suspected release, file seconds, as in dive.py. Stop 30 s before each flag.
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470,
         "119b": 31620}
FS = 10
WIN = 20            # 2 s outcome window
PRE = Decimal("2.1")
PAD = Decimal(600)  # analysed span margin
HIST = Decimal(30)
TOL = Decimal("0.002")
SEED = 20261220
REASONS = ("sensor file absent", "no unique date", "cross-view duplicate",
           "outside analysed span", "non-finite sensor", "spacing")


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {p: s for s, p in (l.split() for l in manifest.read_text().splitlines())}
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def k(t):
    """Index of the last sample at or before time t (seconds). Floor, never round."""
    return int((Decimal(t) * FS).to_integral_value(rounding=ROUND_FLOOR))


def parse_date(s):
    s = s.strip().replace("/", "-")
    d, m, y = s.split("-")
    return date(int(y), int(m), int(d))


def tag_dates(root):
    dc = {}
    with checked(root, "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dc[r["codaNUM2018"]] = r["Date"]
    seen = defaultdict(set)
    name = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    with checked(root, name).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["codaNUM2018"] in dc:
                seen[r["Tag"][2:]].add(parse_date(dc[r["codaNUM2018"]]))
    return {t: next(iter(v)) for t, v in seen.items() if len(v) == 1}


def dialogues(root):
    rows = []
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = [Decimal(r[f"ICI{j}"]) for j in range(1, n)]
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Check row {i}")
            times = [Decimal(r["TsTo"])]
            for g in gaps:
                times.append(times[-1] + g)
            rows.append(dict(row=i, tag=r["REC"][2:6], rec=r["REC"], role=int(r["Whale"]),
                             n=n, gaps=gaps, times=times))
    return rows


def flag_duplicates(rows, dates):
    """Role-1 codas matching a role-1 coda on another same-date tag, both sides."""
    wearer = [r for r in rows if r["role"] == 1 and r["tag"] in dates]
    by_key = defaultdict(list)
    for r in wearer:
        by_key[(dates[r["tag"]], r["n"])].append(r)
    flagged = set()
    for group in by_key.values():
        for a in range(len(group)):
            for b in range(a + 1, len(group)):
                x, y = group[a], group[b]
                if x["tag"] != y["tag"] and all(abs(g - h) <= TOL for g, h in zip(x["gaps"], y["gaps"])):
                    flagged.add(x["row"])
                    flagged.add(y["row"])
    return flagged


class Tag:
    def __init__(self, root, tag, calls, year):
        data = loadmat(checked(root, f"S06/sw{year}_{tag}prh10.mat"), squeeze_me=True,
                       variable_names=["A", "p", "pitch", "fs"])
        if float(data["fs"]) != FS:
            raise ValueError(tag)
        a = np.asarray(data["A"], float)
        self.p = np.asarray(data["p"], float)
        self.pitch = np.degrees(np.asarray(data["pitch"], float))
        jerk = np.full(len(a), np.nan)
        jerk[1:] = FS * np.linalg.norm(np.diff(a, axis=0), axis=1)
        self.jerk = jerk
        first = min(c["times"][0] for c in calls)
        last = max(c["times"][-1] for c in calls)
        lo = max(0, k(first - PAD))
        hi = min(len(a) - 1, k(last + PAD))
        if tag in FLAGS:
            hi = min(hi, k(Decimal(FLAGS[tag] - 30)))
        self.lo, self.hi = lo, hi
        span = jerk[max(lo, 1):hi + 1]
        self.theta = {95: float(np.percentile(span[np.isfinite(span)], 95)),
                      99: float(np.percentile(span[np.isfinite(span)], 99))}

    def inside(self, i0, i1):
        return self.lo <= i0 and i1 <= self.hi

    def features(self, km, ends, m):
        """Only samples <= km and codas finished by m."""
        if not self.inside(km - 99, km):
            return None
        j10 = self.jerk[km - 99:km + 1]
        j2 = self.jerk[km - 19:km + 1]
        dep = self.p[km - 4:km + 1]
        pit = self.pitch[km - 9:km + 1]
        if not all(np.isfinite(v).all() for v in (j10, j2, dep, pit)):
            return None
        count = sum(1 for e in ends if m - HIST <= e <= m)
        return [math.log(j10.mean()), math.log(j2.max()), dep.mean(),
                np.abs(pit).mean(), count]

    def outcome(self, km, level=95):
        if not self.inside(km + 1, km + WIN):
            return None
        w = self.jerk[km + 1:km + WIN + 1]
        if not np.isfinite(w).all():
            return None
        return int(w.max() > self.theta[level])


def moment(tag, cue, others, t, level=95):
    km = k(t)
    ends = [o["times"][-1] for o in others if o is not cue]
    f = tag.features(km, ends, t)
    y = tag.outcome(km, level)
    return None if f is None or y is None else (f, y)


def build(root, rows, dates, flagged, tags, role_filter, level=95, log=None):
    """Return retained cues and an exclusion table."""
    out, table = [], {}
    for name in tags:
        calls = [r for r in rows if r["tag"] == name]
        cands = [r for r in calls if role_filter(r["role"])]
        counts = Counter()
        if name in ABSENT:
            counts[REASONS[0]] = len(cands)
            table[name] = (len(cands), 0, counts)
            continue
        if name not in dates:
            counts[REASONS[1]] = len(cands)
            table[name] = (len(cands), 0, counts)
            continue
        tag = Tag(root, name, calls, f"{dates[name].year % 100:02d}")
        flag_clicks = sorted(t for r in calls if r["row"] in flagged for t in r["times"])
        survivors = []
        for c in sorted(cands, key=lambda r: (r["times"][0], r["row"])):
            ts, te = c["times"][0], c["times"][-1]
            m0 = ts - PRE
            if c["row"] in flagged or any(m0 - HIST <= t <= te + 2 for t in flag_clicks):
                counts[REASONS[2]] += 1
                continue
            if not (tag.inside(k(m0 - 2) - 99, k(m0 - 2)) and tag.inside(k(te + 4), k(te + 4) + WIN)):
                counts[REASONS[3]] += 1
                continue
            mom = {name_: moment(tag, c, calls, t, level) for name_, t in
                   (("pre", m0), ("post", te), ("early", ts - Decimal("4.1")), ("late", te + 4))}
            if any(v is None for v in mom.values()):
                counts[REASONS[4]] += 1
                continue
            survivors.append((c, mom))
        last = None
        for c, mom in survivors:
            ts, te = c["times"][0], c["times"][-1]
            if last is not None and ts - PRE < last + 2:
                counts[REASONS[5]] += 1
                continue
            last = te
            wearer = [r for r in calls if r["role"] == 1 and r is not c]
            # Plan's "wearer quiet" control. S01 is a partial annotation, so this
            # only means no *annotated* wearer click in [m0, t_e + 2 s]; the
            # sensor span checks do not establish vocal annotation coverage and
            # unannotated wearer clicks remain possible.
            quiet = not any(ts - PRE <= t <= te + 2 for r in wearer for t in r["times"])
            out.append(dict(tag=name, date=dates[name], rec=c["rec"], row=c["row"],
                            ts=ts, te=te, quiet=quiet, **mom))
        table[name] = (len(cands), sum(1 for o in out if o["tag"] == name), counts)
    return out, table


def print_table(title, table):
    print(f"\n{title}")
    print("tag   cand  kept  " + "  ".join(r.split()[0][:8] for r in REASONS))
    tot = Counter()
    for name, (n, kept, counts) in table.items():
        assert n == kept + sum(counts.values()), name
        tot["cand"] += n
        tot["kept"] += kept
        for r in REASONS:
            tot[r] += counts[r]
        print(f"{name}  {n:5d} {kept:5d}  " + "  ".join(f"{counts[r]:8d}" for r in REASONS))
    print(f"total {tot['cand']:5d} {tot['kept']:5d}  " + "  ".join(f"{tot[r]:8d}" for r in REASONS))
    print(f"reconciled: {tot['cand']} = {tot['kept']} + {sum(tot[r] for r in REASONS)}")


def fit(x, y, lam=1.0):
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = np.column_stack([np.ones(len(x)), (x - mu) / sd])
    w = np.zeros(z.shape[1])
    pen = np.full(z.shape[1], lam)
    pen[0] = 0
    for _ in range(100):
        q = 1 / (1 + np.exp(-z @ w))
        g = z.T @ (q - y) + pen * w
        h = (z * (q * (1 - q))[:, None]).T @ z + np.diag(pen)
        step = np.linalg.solve(h, g)
        w -= step
        if np.abs(step).max() < 1e-12:
            break
    return lambda xn: 1 / (1 + np.exp(-np.column_stack([np.ones(len(xn)), (xn - mu) / sd]) @ w))


def design(cues, level_key="post"):
    x, y = [], []
    for c in cues:
        for name, ind in (("pre", 0), (level_key, 1)):
            f, out = c[name]
            x.append(f + [ind])
            y.append(out)
    return np.array(x, float), np.array(y, float)


def lodo(cues, train_dates=None, test_dates=None):
    dates = sorted({c["date"] for c in cues})
    test_dates = test_dates or dates
    gains = {}
    for d in test_dates:
        tr = [c for c in cues if c["date"] != d and (train_dates is None or c["date"] in train_dates)]
        te = [c for c in cues if c["date"] == d]
        if not tr or not te:
            continue
        xtr, ytr = design(tr)
        xte, yte = design(te)
        base = fit(xtr[:, :5], ytr)(xte[:, :5])
        cue = fit(xtr, ytr)(xte)
        gains[d] = float(np.mean((base - yte) ** 2) - np.mean((cue - yte) ** 2))
    return gains


def transfer(train, test):
    xtr, ytr = design(train)
    xte, yte = design(test)
    base = fit(xtr[:, :5], ytr)(xte[:, :5])
    cue = fit(xtr, ytr)(xte)
    return float(np.mean((base - yte) ** 2) - np.mean((cue - yte) ** 2))


def contrast(cues, a="post", b="pre"):
    return np.array([c[a][1] - c[b][1] for c in cues], float)


def boot(cues, a="post", b="pre", draws=2000):
    rng = np.random.default_rng(SEED)
    groups = defaultdict(list)
    for c in cues:
        groups[c["rec"]].append(c[a][1] - c[b][1])
    keys = sorted(groups)
    sums = np.array([sum(groups[g]) for g in keys])
    ns = np.array([len(groups[g]) for g in keys])
    stats = []
    for _ in range(draws):
        pick = rng.integers(0, len(keys), len(keys))
        stats.append(sums[pick].sum() / ns[pick].sum())
    return np.percentile(stats, [2.5, 97.5])


def summary(label, cues, a="post", b="pre"):
    d = contrast(cues, a, b)
    lo, hi = boot(cues, a, b) if len(cues) else (float("nan"),) * 2
    by = defaultdict(list)
    for c, v in zip(cues, d):
        by[c["date"]].append(v)
    rate = defaultdict(lambda: [0, 0])
    for c in cues:
        rate[c["date"]][0] += c[b][1]
        rate[c["date"]][1] += c[a][1]
    dates = "  ".join(f"{k}: {np.mean(v):+.3f} (n={len(v)}, {b} {rate[k][0] / len(v):.3f}, "
                      f"{a} {rate[k][1] / len(v):.3f})" for k, v in sorted(by.items()))
    up, down = int((d > 0).sum()), int((d < 0).sum())
    print(f"{label}: n={len(cues)}  {a} {np.mean([c[a][1] for c in cues]):.3f}  "
          f"{b} {np.mean([c[b][1] for c in cues]):.3f}  D {d.mean():+.4f}  "
          f"95% [{lo:+.4f}, {hi:+.4f}]  discordant: {a} only {up}, {b} only {down}\n    {dates}")
    return d.mean()


def rotation(root, rows, dates, tags_used, cues, draws=999):
    rng = np.random.default_rng(SEED)
    sensors = {}
    for name in tags_used:
        calls = [r for r in rows if r["tag"] == name]
        sensors[name] = Tag(root, name, calls, f"{dates[name].year % 100:02d}")
    by_tag = defaultdict(list)
    for c in cues:
        by_tag[c["tag"]].append(c)
    null = []
    for _ in range(draws):
        total, n = 0, 0
        for name, cs in by_tag.items():
            tag = sensors[name]
            span = tag.hi - tag.lo + 1
            off = int(rng.integers(600, 6001)) * int(rng.choice((-1, 1)))
            for c in cs:
                k0 = k(c["ts"] - PRE)
                k1 = k(c["te"])
                s0 = tag.lo + (k0 - tag.lo + off) % span
                s1 = s0 + (k1 - k0)
                ys = []
                for kk in (s0, s1):
                    if not tag.inside(kk - 99, kk + WIN):
                        break
                    w = tag.jerk[kk + 1:kk + WIN + 1]
                    if not np.isfinite(w).all():
                        break
                    ys.append(int(w.max() > tag.theta[95]))
                if len(ys) == 2:
                    total += ys[1] - ys[0]
                    n += 1
        null.append(total / n)
    return np.array(null)


def self_test():
    """A sample after the moment must not change any feature."""
    class Fake(Tag):
        def __init__(self):
            rng = np.random.default_rng(1)
            n = 1000
            self.jerk = rng.random(n) + 0.1
            self.p = rng.random(n)
            self.pitch = rng.random(n)
            self.lo, self.hi = 0, n - 1
            self.theta = {95: 0.9, 99: 1.0}
    tag = Fake()
    for t in (Decimal("50.0"), Decimal("50.09"), Decimal("50.099999"), Decimal("61.37")):
        km = k(t)
        before = tag.features(km, [Decimal("40"), t], t)
        for arr in (tag.jerk, tag.p, tag.pitch):
            arr[km + 1:] = 1e6
        after = tag.features(km, [Decimal("40"), t, t + Decimal("0.01")], t)
        assert before == after, (t, before, after)
        tag.__init__()
    assert k(Decimal("12.39")) == 123 and k(Decimal("12.3")) == 123 and k(Decimal("12.2999")) == 122
    print("self-test passed: samples after t0 cannot enter features; k() floors")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--no-rotation", action="store_true")
    a = ap.parse_args()
    self_test()
    if a.test:
        return
    root = a.root
    rows = dialogues(root)
    dates = tag_dates(root)
    print("Dates from DominicaCodas.csv via S19A codaNUM2018:")
    for t in DEV + TRANSFER + ABSENT:
        print(f"  {t} {dates.get(t, 'none')}")
    flagged = flag_duplicates(rows, dates)
    print(f"\nCross-view duplicates: {len(flagged)} role-1 rows flagged (both sides)")
    fc = Counter(r["tag"] for r in rows if r["row"] in flagged)
    print("  by tag: " + ", ".join(f"{t} {n}" for t, n in sorted(fc.items())))

    other = lambda role: role >= 2
    own = lambda role: role == 1
    dev, table = build(root, rows, dates, flagged, DEV + ABSENT, other)
    print_table("Other-whale cues, development tags", table)
    tr, ttable = build(root, rows, dates, flagged, TRANSFER, other)
    print_table("Other-whale cues, spent-date transfer tags", ttable)
    # Effect of the duplicate block alone: rerun without flags.
    nodup, _ = build(root, rows, dates, set(), DEV + ABSENT, other)
    print(f"Duplicate block: {len(nodup)} development cues without it vs {len(dev)} with it")
    print(f"Retained development cues: {len(dev)} on {len({c['tag'] for c in dev})} tags, "
          f"{len({c['date'] for c in dev})} dates, {len({c['rec'] for c in dev})} REC clusters")

    print("\nThresholds theta_T (jerk, tag units per s):")
    for name in DEV + TRANSFER:
        calls = [r for r in rows if r["tag"] == name]
        t = Tag(root, name, calls, f"{dates[name].year % 100:02d}")
        print(f"  {name} p95 {t.theta[95]:.4f}  p99 {t.theta[99]:.4f}  span {t.lo/FS:.1f}-{t.hi/FS:.1f} s")

    print("\n== Primary forecast, leave one development date out (Brier gain = base - cue) ==")
    g = lodo(dev)
    for d, v in sorted(g.items()):
        n = sum(c["date"] == d for c in dev)
        print(f"  {d}  cues {n:4d}  gain {v:+.6f}")
    mean_gain = float(np.mean(list(g.values())))
    print(f"  date mean {mean_gain:+.6f}; positive on {sum(v > 0 for v in g.values())}/{len(g)}")

    print("\n== Paired contrast D = Y_post - Y_pre ==")
    md = summary("other-whale, development", dev)
    quiet = [c for c in dev if c["quiet"]]
    summary("other-whale, development, no annotated wearer click (wearer may still have clicked)", quiet)
    gq = lodo(quiet)
    print("  no-annotated-wearer-click LODO gains: " + "  ".join(f"{d} {v:+.6f}" for d, v in sorted(gq.items()))
          + f"  mean {np.mean(list(gq.values())):+.6f}  positive {sum(v > 0 for v in gq.values())}/{len(gq)}")
    summary("already underway (pre vs early)", dev, "pre", "early")
    summary("lingering (late vs pre)", dev, "late", "pre")
    print("  window rates: " + "  ".join(
        f"{w} {np.mean([c[w][1] for c in dev]):.3f}" for w in ("early", "pre", "post", "late")))

    owncues, otable = build(root, rows, dates, flagged, DEV + ABSENT, own)
    print_table("Own-coda (wearer) cues, development tags", otable)
    mo = summary("own-coda placebo, development", owncues)
    go = lodo(owncues)
    print("  own-coda LODO gains: " + "  ".join(f"{d} {v:+.6f}" for d, v in sorted(go.items())))

    print("\n== Dominant date dropped from training and testing, refit ==")
    dom = Counter(c["date"] for c in dev).most_common(1)[0][0]
    rest = [c for c in dev if c["date"] != dom]
    gd = lodo(rest)
    print(f"  dropped {dom}: " + "  ".join(f"{d} {v:+.6f}" for d, v in sorted(gd.items()))
          + f"  mean {np.mean(list(gd.values())):+.6f}  positive {sum(v > 0 for v in gd.values())}/{len(gd)}")
    summary(f"D without {dom}", rest)

    print("\n== 99th percentile sensitivity ==")
    dev99, _ = build(root, rows, dates, flagged, DEV + ABSENT, other, level=99)
    g99 = lodo(dev99)
    print("  gains: " + "  ".join(f"{d} {v:+.6f}" for d, v in sorted(g99.items()))
          + f"  mean {np.mean(list(g99.values())):+.6f}")
    summary("D at p99", dev99)

    print("\n== Spent-date transfer (train all development dates, score once) ==")
    for d in sorted({c["date"] for c in tr}):
        sub = [c for c in tr if c["date"] == d]
        print(f"  {d}  cues {len(sub)}  gain {transfer(dev, sub):+.6f}")
    summary("transfer D", tr)

    p = float("nan")
    if not a.no_rotation:
        print("\n== Within-tag rotation null for pooled D (999) ==")
        null = rotation(root, rows, dates, sorted({c["tag"] for c in dev}), dev)
        p = (1 + int((null >= md).sum())) / 1000
        print(f"  observed {md:+.4f}  null mean {null.mean():+.4f}  sd {null.std():.4f}  p = {p:.3f}")

    lo, hi = boot(dev)
    pos = sum(v > 0 for v in g.values())
    supported = (mean_gain > 0 and pos >= 3 and md > 0 and lo > 0 and p <= 0.05
                 and sum(v > 0 for v in gd.values()) >= 2 and mo < md)
    failed = (mean_gain <= 0 and md <= 0) or hi < 0
    verdict = "SUPPORTED (exploratory)" if supported else ("FAILED" if failed else "INCONCLUSIVE")
    if len(dev) < 30:
        verdict = "INCONCLUSIVE (fewer than 30 cues)"
    print(f"\nVERDICT: {verdict}")

    if a.details:
        print("\nrow tag date REC t_s t_e no_annotated_wearer_click Y_early Y_pre Y_post Y_late")
        for c in sorted(dev, key=lambda c: (c["date"], c["tag"], c["ts"])):
            print(c["row"], c["tag"], c["date"], c["rec"], c["ts"], c["te"], int(c["quiet"]),
                  c["early"][1], c["pre"][1], c["post"][1], c["late"][1])


if __name__ == "__main__":
    main()
