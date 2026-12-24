"""Exploratory replication: does an all-1+1+3 bout come before a dive?

Plan: experiments/chorus-dive-plan.md (committed before any depth file was read).
Inputs stay outside the tree:
  python3 -I experiments/chorus_dive.py "$D/retagged/codas.csv" "$D/S06" [--details]
Needs NumPy and SciPy. Seeds are fixed, so the output is repeatable.

Two readings of the plan were fixed while writing this file, before the first run:
the count "fewer than 20 all-1+1+3 bouts" refers to the all-bouts sample, and the
prediction time is the latest coda end in the bout.

Section 3 was added after review and is post hoc: it does not enter the reading.
The planned label is any `1+1+3` in the table. The preprint's claim is about the long
`1+1+3` type, which section 3 approximates with a cut on coda duration.

The first launch stopped while reading the coda table, before any depth file was
opened: some dates spell the month in Hebrew. Only the date parsing was changed.
"""
import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.stats import binom, hypergeom

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
# Suspected tag release times in file seconds, from experiments/dive.py. Stop 30 s earlier.
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}
SHALLOW, SEED, RIDGE = 20.0, 113, 1.0
LONG = 1.075  # s, post hoc: the table has no tempo label, so "long 1+1+3" is cut on Duration


MONTHS = {"מרץ": "03", "מאי": "05"}  # the table writes some months in Hebrew (as in ipi_roles.py)


def sha(path):
    with open(path, "rb") as s:
        return hashlib.file_digest(s, "sha256").hexdigest()


def manifest():
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        if line.strip():
            digest, name = line.split()
            out.setdefault(name, digest)
    return out


def load_codas(path):
    if sha(path) != RETAG_SHA:
        raise SystemExit("retagged table: unexpected SHA-256")
    rows = defaultdict(list)
    dates = {}
    with open(path, encoding="utf-8-sig", newline="") as s:
        for r in csv.DictReader(s):
            d, m, y = r["Date"].split("-")
            m = MONTHS.get(m, m)
            dates.setdefault(r["Tag"], f"{y}-{m}-{d}")
            if dates[r["Tag"]] != f"{y}-{m}-{d}":
                raise SystemExit(f"{r['Tag']}: more than one date")
            rows[r["Tag"]].append((float(r["TsTo"]), float(r["Duration"]), r["guy_coda_type"].strip()))
    return rows, dates


def pick_tags(rows, dates):
    dev_dates = {dates[t] for t in DEV}
    later = defaultdict(list)
    for t in rows:
        if dates[t] not in dev_dates:
            later[dates[t]].append(t)
    chosen = list(DEV) + [max(sorted(ts), key=lambda t: len(rows[t])) for _, ts in sorted(later.items())]
    return chosen


def load_depth(root, tag, date, known, notes):
    for rate in ("10", "13"):
        name = f"sw{date[2:4]}_{tag[2:]}prh{rate}.mat"
        path = Path(root) / name
        if path.exists():
            break
    else:
        return None
    digest = sha(path)
    key = "S06/" + name
    if key in known:
        if known[key] != digest:
            raise SystemExit(f"{name}: SHA-256 differs from inputs.sha256")
    else:
        notes.append(f"{name} is not in inputs.sha256, SHA-256 {digest}")
    d = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    fs = float(d["fs"])
    if fs not in (10.0, 12.5):
        raise SystemExit(f"{name}: fs {fs}")
    raw = np.asarray(d["p"], dtype=float)
    if tag in FLAGS:
        raw = raw[: int(fs * (FLAGS[tag] - 30))]
    raw[0] = raw[1]
    depth = np.roll(median_filter(raw, 5, mode="nearest"), 2)  # five samples ending at i
    depth[:4] = np.nan
    return depth, fs


def dive_onsets(depth, fs, deep):
    """Downward crossings of 20 m, each marked True (reaches `deep`), False or None (cut off)."""
    below = depth >= SHALLOW
    down = np.flatnonzero(~below[:-1] & below[1:] & np.isfinite(depth[:-1])) + 1
    up = np.flatnonzero(below[:-1] & ~below[1:]) + 1
    onsets = []
    for i in down:
        j = up[np.searchsorted(up, i, side="right")] if np.searchsorted(up, i, side="right") < len(up) else None
        seg = depth[i:j] if j is not None else depth[i:]
        peak = np.nanmax(seg)
        if peak >= deep:
            onsets.append((i / fs, True))
        elif j is None:
            onsets.append((i / fs, None))
        else:
            onsets.append((i / fs, False))
    return onsets, up / fs


def bouts_of(codas, gap):
    codas = sorted(codas)
    out, cur = [], [codas[0]]
    for c in codas[1:]:
        if c[0] - cur[-1][0] <= gap:
            cur.append(c)
        else:
            out.append(cur)
            cur = [c]
    out.append(cur)
    return [b for b in out if len(b) >= 3]


def build(rows, dates, tags, root, gap=60.0, horizon=900.0, deep=300.0, notes=None, counts=None, closure=False,
          seen=None):
    known = manifest()
    notes = [] if notes is None else notes
    counts = Counter() if counts is None else counts
    cases = []
    for tag in tags:
        got = load_depth(root, tag, dates[tag], known, notes)
        if got is None:
            notes.append(f"{tag}: no depth file, tag dropped")
            continue
        depth, fs = got
        end = len(depth) / fs
        reach = bool(np.nanmax(depth) >= deep)
        under = np.flatnonzero(depth >= SHALLOW)
        last_under = under[-1] / fs if len(under) else 0.0  # after this the tag may be floating free
        if seen is not None:
            seen[tag] = float(np.nanmax(depth))
        onsets, ups = dive_onsets(depth, fs, deep)
        for b in bouts_of(rows[tag], gap):
            counts["bouts"] += 1
            # closure: the moment the bout is known to be over, one gap after its last start
            te = max(t for t, _, _ in b) + gap if closure else max(t + d for t, d, _ in b)
            k = math.floor(fs * te + 1e-9)
            if k >= len(depth) or k < 4 or not np.isfinite(depth[k]):
                counts["outside record"] += 1
                continue
            window = [(t, q) for t, q in onsets if te < t <= te + horizon]
            if any(q is True for _, q in window):
                y = 1
                counts["dive seen, record shorter than the horizon"] += te + horizon > end
            elif te + horizon > end or any(q is None for _, q in window):
                counts["no follow-up"] += 1
                continue
            else:
                y = 0
            types = [c[2] for c in b]
            counts["bouts with an empty type"] += any(not x for x in types)
            share = sum(x == "1+1+3" for x in types) / len(types)
            k60 = max(4, math.floor(fs * (te - 60.0) + 1e-9))
            speed = (depth[k] - depth[k60]) / max((k - k60) / fs, 1e-9)
            before = ups[ups <= te]
            since = min(60.0, (te - (before[-1] if len(before) else 0.0)) / 60.0)
            if depth[k] >= SHALLOW:
                since = 0.0
            shortest = min(d for _, d, _ in b)
            cases.append(dict(tag=tag, date=dates[tag], te=te, n=len(b), y=y, all113=int(share == 1.0),
                              long113=int(share == 1.0 and shortest >= LONG), shortest=shortest,
                              share=share, depth=float(depth[k]), speed=float(speed), since=since, reach=reach,
                              adrift=bool(y == 0 and te + horizon > last_under)))
    return cases


def diff(cases, key="all113"):
    a = [c["y"] for c in cases if c[key]]
    b = [c["y"] for c in cases if not c[key]]
    if not a or not b:
        return float("nan"), len(a), sum(a), len(b), sum(b)
    return sum(a) / len(a) - sum(b) / len(b), len(a), sum(a), len(b), sum(b)


def shuffled(cases, rng, key="all113"):
    by = defaultdict(list)
    for i, c in enumerate(cases):
        by[c["tag"]].append(i)
    lab = np.array([c[key] for c in cases])
    out = lab.copy()
    for idx in by.values():
        out[idx] = rng.permutation(lab[idx])
    return out


def replication(cases, draws=9999, key="all113"):
    obs = diff(cases, key)
    rng = np.random.default_rng(SEED)
    y = np.array([c["y"] for c in cases])
    hits = 0
    for _ in range(draws):
        lab = shuffled(cases, rng, key).astype(bool)
        if lab.all() or not lab.any():
            continue
        hits += y[lab].mean() - y[~lab].mean() >= obs[0] - 1e-12
    return obs, (1 + hits) / (1 + draws)


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    pen = np.eye(Z.shape[1]) * RIDGE
    pen[0, 0] = 0.0
    for _ in range(50):
        p = 1 / (1 + np.exp(-Z @ w))
        g = Z.T @ (p - y) + pen @ w
        H = (Z * (p * (1 - p))[:, None]).T @ Z + pen + 1e-9 * np.eye(Z.shape[1])
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return lambda Q: 1 / (1 + np.exp(-(np.column_stack([np.ones(len(Q)), (Q - mu) / sd]) @ w)))


def gains(cases, label):
    """Held-out log-loss drop from adding the label, one date left out at a time."""
    base = np.array([[c["depth"], c["speed"], c["since"], c["n"]] for c in cases], float)
    full = np.column_stack([base, label])
    y = np.array([c["y"] for c in cases], float)
    date = np.array([c["date"] for c in cases])
    loss = np.full((len(cases), 2), np.nan)
    for d in sorted(set(date)):
        te, tr = date == d, date != d
        for j, X in enumerate((base, full)):
            p = np.clip(fit(X[tr], y[tr])(X[te]), 1e-6, 1 - 1e-6)
            loss[te, j] = -(y[te] * np.log(p) + (1 - y[te]) * np.log(1 - p))
    g = loss[:, 0] - loss[:, 1]
    return float(g.mean()), {d: float(g[date == d].mean()) for d in sorted(set(date))}, float(loss[:, 0].mean())


def beyond(cases, draws=999):
    lab = np.array([c["all113"] for c in cases], float)
    pooled, by_date, base_loss = gains(cases, lab)
    rng = np.random.default_rng(SEED)
    null = np.array([gains(cases, shuffled(cases, rng).astype(float))[0] for _ in range(draws)])
    both = [d for d in by_date if len({c["all113"] for c in cases if c["date"] == d}) == 2]
    loo = []
    for d in sorted(by_date):
        rest = [c for c in cases if c["date"] != d]
        if len({c["all113"] for c in rest}) == 2 and len({c["y"] for c in rest}) == 2:
            loo.append(gains(rest, np.array([c["all113"] for c in rest], float))[0])
    return dict(pooled=pooled, by_date=by_date, base_loss=base_loss, p95=float(np.quantile(null, 0.95)),
                tail=float((1 + (null >= pooled).sum()) / (1 + draws)), both=both, loo=loo)


def date_bootstrap(cases, draws=9999):
    """95% interval of the difference when whole dates are resampled."""
    rng = np.random.default_rng(SEED + 1)
    by = defaultdict(list)
    for c in cases:
        by[c["date"]].append(c)
    dates = sorted(by)
    out = []
    for _ in range(draws):
        d = diff([c for k in rng.integers(len(dates), size=len(dates)) for c in by[dates[k]]])[0]
        if d == d:
            out.append(d)
    return np.quantile(out, [0.025, 0.975]), len(out)


def fisher_power(n1, n0, p0, rates, alpha=0.05):
    """Chance that a one-sided Fisher test at alpha finds n1 bouts at each rate above n0 bouts at rate p0."""
    a, b = np.arange(n1 + 1)[:, None], np.arange(n0 + 1)[None, :]
    reject = hypergeom.sf(a - 1, n1 + n0, a + b, n1) <= alpha
    return [float((binom.pmf(a, n1, r) * binom.pmf(b, n0, p0) * reject).sum()) for r in rates]


def selections(cases, tags, dates):
    """Difference for every choice of one tag per date among the tags that have a depth file."""
    per_date = defaultdict(list)
    for t in sorted(tags):
        per_date[dates[t]].append(t)
    by_tag = defaultdict(list)
    for c in cases:
        by_tag[c["tag"]].append(c)
    out = []
    for combo in itertools.product(*per_date.values()):
        d = diff([c for t in combo for c in by_tag[t]])[0]
        if d == d:
            out.append(d)
    return out, math.prod(len(v) for v in per_date.values())


def show(name, cases):
    d, na, ya, nb, yb = diff(cases)
    print(f"{name}: bouts {len(cases)}, all-1+1+3 {ya}/{na}, other {yb}/{nb}, difference {d:+.4f}")
    return d, na, nb


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    details = "--details" in sys.argv
    if len(args) != 2:
        raise SystemExit(__doc__)
    rows, dates = load_codas(args[0])
    tags = pick_tags(rows, dates)
    notes, counts = [], Counter()
    cases = build(rows, dates, tags, args[1], notes=notes, counts=counts)
    print("tags, one per date:", " ".join(tags))
    for n in notes:
        print("note:", n)
    print("bout accounting:", dict(counts))
    shallow = [c for c in cases if c["depth"] < SHALLOW]

    print("\n== 1. Replication")
    (d_all, na, ya, nb, yb), tail_all = replication(cases)
    print(f"all bouts: {len(cases)} on {len({c['date'] for c in cases})} dates; dive within 900 s after "
          f"all-1+1+3 {ya}/{na} = {ya / max(na, 1):.4f}, other {yb}/{nb} = {yb / max(nb, 1):.4f}, "
          f"difference {d_all:+.4f}, within-tag shuffle tail {tail_all:.4f}")
    (d_sh, sa, ysa, sb, ysb), tail_sh = replication(shallow)
    print(f"shallow bouts: {len(shallow)}; all-1+1+3 {ysa}/{sa} = {ysa / max(sa, 1):.4f}, other {ysb}/{sb} = "
          f"{ysb / max(sb, 1):.4f}, difference {d_sh:+.4f}, tail {tail_sh:.4f}")
    print("date tag | all bouts: all113 dives/n, other dives/n | shallow: all113 dives/n, other dives/n")
    for t in tags:
        a = [c for c in cases if c["tag"] == t]
        s = [c for c in a if c["depth"] < SHALLOW]
        f = lambda g, k: f"{sum(c['y'] for c in g if c['all113'] == k)}/{sum(c['all113'] == k for c in g)}"
        print(f"{dates[t]} {t} | {f(a, 1)} {f(a, 0)} | {f(s, 1)} {f(s, 0)}")
    loo = [diff([c for c in cases if c["date"] != d])[0] for d in sorted({c["date"] for c in cases})]
    print(f"leave one date out, all bouts: difference {min(loo):+.4f} to {max(loo):+.4f}")

    print("\n== 2. Beyond the whale's own state (shallow bouts, one date held out)")
    both_dates = [d for d in sorted({c["date"] for c in shallow})
                  if len({c["all113"] for c in shallow if c["date"] == d}) == 2]
    res = None
    if len({c["y"] for c in shallow}) == 2 and len({c["all113"] for c in shallow}) == 2:
        res = beyond(shallow)
        pos = sum(res["by_date"][d] > 0 for d in res["both"])
        print(f"baseline log loss {res['base_loss']:.4f}; pooled gain from the chorus label {res['pooled']:+.5f}; "
              f"shuffle 95th percentile {res['p95']:+.5f}; tail {res['tail']:.4f}")
        print(f"dates with both kinds of shallow bout: {len(res['both'])}; gain positive on {pos}")
        if res["loo"]:
            print(f"leave one date out: pooled gain {min(res['loo']):+.5f} to {max(res['loo']):+.5f}")
        if details:
            for d, g in res["by_date"].items():
                print(f"  {d} gain {g:+.5f}")
    else:
        print("not computable: one class is missing")

    if na < 20 or len(both_dates) < 5:
        verdict = "inconclusive"
    elif not (tail_all <= 0.05 and d_all > 0):
        verdict = "not replicated"
    elif res and res["pooled"] > res["p95"] and res["pooled"] > 0 and \
            sum(res["by_date"][d] > 0 for d in res["both"]) >= 0.7 * len(res["both"]) and \
            res["loo"] and min(res["loo"]) > 0:
        verdict = "replicated beyond own state"
    else:
        verdict = "replicated, explained by own state"
    print(f"\nVERDICT (plan reading): {verdict}")
    print(f"counts used by the reading: all-1+1+3 bouts {na}, dates with both kinds of shallow bout {len(both_dates)}")

    print("\n== Sensitivity (not used for the reading)")
    for name, kw, tg in (("dive reaches 600 m", dict(deep=600.0), tags), ("horizon 300 s", dict(horizon=300.0), tags),
                         ("horizon 1800 s", dict(horizon=1800.0), tags), ("bout gap 30 s", dict(gap=30.0), tags),
                         ("bout gap 120 s", dict(gap=120.0), tags), ("all tags", {}, sorted(rows))):
        alt = build(rows, dates, tg, args[1], **kw)
        show(name + ", all bouts", alt)
        show(name + ", shallow", [c for c in alt if c["depth"] < SHALLOW])
    y1 = [c["share"] for c in cases if c["y"]]
    y0 = [c["share"] for c in cases if not c["y"]]
    print(f"mean share of 1+1+3 codas: bouts followed by a dive {np.mean(y1) if y1 else float('nan'):.4f} (n {len(y1)}), "
          f"others {np.mean(y0) if y0 else float('nan'):.4f} (n {len(y0)})")
    print("\n== 3. Post hoc after review (not used for the reading)")
    late = build(rows, dates, tags, args[1], closure=True)
    (d, a, ya2, b, yb2), tail = replication(late)
    print(f"prediction when the bout is known to be over (last start + 60 s): {len(late)} bouts, "
          f"all-1+1+3 {ya2}/{a}, other {yb2}/{b}, difference {d:+.4f}, within-tag shuffle tail {tail:.4f}")
    late_sh = [c for c in late if c["depth"] < SHALLOW]
    (d, a, ya2, b, yb2), tail = replication(late_sh)
    print(f"  shallow at that moment: {len(late_sh)} bouts, all-1+1+3 {ya2}/{a}, other {yb2}/{b}, "
          f"difference {d:+.4f}, tail {tail:.4f}")
    (lo, hi), valid = date_bootstrap(cases)
    print(f"date bootstrap of the all-bouts difference: 95% {lo:+.4f} to {hi:+.4f} ({valid} valid draws)")
    seen, more = {}, []
    every = build(rows, dates, sorted(rows), args[1], seen=seen, notes=more)
    for n in more:
        print("note:", n)
    flat = sorted(t for t in tags if seen.get(t, 300.0) < 300.0)
    print("chosen tags whose record never reaches 300 m, so that no bout on them can score a dive:",
          ", ".join(f"{t} (max {seen[t]:.0f} m)" for t in flat) or "none")
    show("without those tags, all bouts", [c for c in cases if c["reach"]])
    print("bouts scored as no dive whose 900 s run past the last time the tag was below 20 m:",
          ", ".join(f"{c['tag']} at {c['te']:.0f} s ({'all-1+1+3' if c['all113'] else 'other'})"
                    for c in cases if c["adrift"]) or "none")
    show("those bouts treated as no follow-up, all bouts", [c for c in cases if not c["adrift"]])
    show("both changes together, all bouts", [c for c in cases if c["reach"] and not c["adrift"]])
    rates = (0.40, 0.60, 0.6735)
    grid = np.arange(0.30, 1.0, 0.01)
    assert fisher_power(na, nb, yb / nb, [yb / nb])[0] <= 0.05, "the test fires above its level at equal rates"
    enough = [r for r, w in zip(grid, fisher_power(na, nb, yb / nb, grid)) if w >= 0.80]
    print("chance that a one-sided Fisher test at 0.05 finds such a difference with these counts, "
          "other rate as observed: "
          + ", ".join(f"{w:.2f} at a true rate of {r:.4g}" for r, w in zip(rates, fisher_power(na, nb, yb / nb, rates)))
          + (f"; 0.80 needs a true rate of about {enough[0]:.2f}" if enough else ""))
    spread, total = selections(every, seen, dates)
    print(f"every choice of one tag per date among {len(seen)} tags with a depth file: {total} choices, "
          f"{len(spread)} with both kinds of bout, difference {min(spread):+.4f} to {max(spread):+.4f}, "
          f"median {np.median(spread):+.4f}, share of choices at or below the planned one "
          f"{np.mean(np.array(spread) <= d_all + 1e-12):.2f}")
    short = [c for c in cases if c["all113"] and not c["long113"]]
    assert all(c["all113"] for c in cases if c["long113"])
    (d, a, ya2, b, yb2), tail = replication(cases, key="long113")
    print(f"the preprint's label, long 1+1+3 only (every coda at least {LONG} s): all-long-1+1+3 {ya2}/{a}, "
          f"other {yb2}/{b}, difference {d:+.4f}, within-tag shuffle tail {tail:.4f}")
    print("  all-1+1+3 bouts moved to other: "
          + (", ".join(f"{c['tag']} at {c['te']:.0f} s (shortest coda {c['shortest']:.2f} s, "
                       f"{'dive' if c['y'] else 'no dive'})" for c in short) or "none")
          + f"; the same bouts for any cut above {max((c['shortest'] for c in short), default=float('nan')):.2f} s "
          f"and up to {min(c['shortest'] for c in cases if c['long113']):.2f} s")
    sh = [c for c in cases if c["depth"] < SHALLOW]
    (d, a, ya2, b, yb2), tail = replication(sh, key="long113")
    print(f"  shallow: all-long-1+1+3 {ya2}/{a}, other {yb2}/{b}, difference {d:+.4f}, tail {tail:.4f}")
    if details:
        print("\ntag te_s codas dive all113 share depth_m speed_m_s minutes_since_surfacing")
        for c in cases:
            print(c["tag"], f"{c['te']:.1f}", c["n"], c["y"], c["all113"], f"{c['share']:.2f}",
                  f"{c['depth']:.1f}", f"{c['speed']:+.3f}", f"{c['since']:.1f}")


if __name__ == "__main__":
    main()
