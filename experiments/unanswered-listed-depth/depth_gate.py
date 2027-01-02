"""T-2637 again on the pairs that the wearer gave at 2 to 200 m, where her table lists the other whales.

Plan: plan.md in this folder. Python 3.11+, NumPy and SciPy. D holds S19A/<table> and S06/*.mat.
    python3 depth_gate.py D --check     # inputs against inputs.sha256, T-2637's counts over all pairs
    python3 depth_gate.py D --census    # pairs by band, no repeats by band
    python3 depth_gate.py D --power     # others moved in time, planted gaps, listed pairs
    python3 depth_gate.py D --score     # the score, once
The pairs, the model, the moves in time and the rule are those of experiments/same-call-again/score.py,
imported unchanged. The bands are the only addition. Depth is read through tools/s06.py.
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "experiments" / "same-call-again"), str(ROOT / "experiments" / "listing-share"), str(ROOT / "tools")]
import listing  # noqa: E402  T-1653
import s06      # noqa: E402  T-2428
import score as S  # noqa: E402  T-2637

TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
TOP, DEEP = 2.0, 200.0      # the band of T-1653 that lists 777 of 840 calls
SKIP = {"sw078c": 16346.0}  # the record skips seconds there and we do not know if the coda times follow
WHALE = {"sw078a": "FORK", "sw085a": "FORK", "sw090b": "FORK", "sw091a": "TBB", "sw097a": "TBB", "sw119b": "TBB",
         "sw100b": "SOPH", "sw114a": "SOPH", "sw100a": "LAIUS", "sw134a": "LAIUS", "sw114b": "JOCASTA", "sw133a": "JOCASTA"}
SEED = 20270101
FLOOR = (300, 100, 5, 5)    # listed pairs, of each kind, dates, pairs of each kind on such a date


def inputs(folder):
    """Paths of the table and of the depth files by tag, after a check against inputs.sha256."""
    folder, depth = Path(folder), {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = folder / ("S19A" if name.endswith(".csv") else "S06") / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            sys.exit(f"{name} is missing or differs from inputs.sha256")
        if name.endswith(".mat"):
            depth["sw" + name[5:9]] = path
    return folder / "S19A" / TABLE, depth


def records(depth):
    """{tag: (depth in metres, rate, first second on the whale)}; the record ends where the tag came off."""
    with open(ROOT / "experiments" / "behaviour-labels" / "deployments.csv", newline="") as f:
        on = {r["tag"]: float(r["on_whale_s"]) for r in csv.DictReader(f)}
    out = {}
    for tag, path in sorted(depth.items()):
        m = s06.loadmat(str(path), variable_names=["p", "fs"])
        out[tag] = np.asarray(m["p"], float).ravel(), float(np.ravel(m["fs"])[0]), on[path.name[:9]]
    return out


def bands(D, rec, top=TOP, start_only=False):
    """For each pair: 'listed', 'surface' or the reason why it is in neither band. Also the share T-1653 expects to be listed."""
    out, share = [], []
    for q in D.pairs:
        a, b = q[2], q[3]
        if a.tag not in rec:
            out.append("no depth file"), share.append(np.nan)
            continue
        p, fs, on = rec[a.tag]
        i, j = int(a.start * fs), int(b.start * fs)
        if a.start < on:
            why = "before the tag was on the whale"
        elif j >= len(p):
            why = "after the end of the record"
        elif a.tag in SKIP and b.start > SKIP[a.tag]:
            why = "clock unsure"
        else:
            z = p[i:i + 1] if start_only else p[i:j + 1]
            share.append(float(np.nanmean(listing.share(z))))
            if np.isnan(z).any():
                why = "depth missing"
            elif z.min() >= top and z.max() <= DEEP:
                why = "listed"
            elif z.max() < TOP:
                why = "surface"
            elif z.max() > DEEP:
                why = "deeper than 200 m"
            else:
                why = "crosses the upper limit"
            out.append(why)
            continue
        out.append(why), share.append(np.nan)
    return np.array(out), np.array(share)


def late(D, oth):
    """As in corrections.py of T-2637: a call is an answer only if it starts after her first coda has ended."""
    X = D.design(oth)
    for col, (one, two) in enumerate((("a", "b"), ("p", "a"), ("b", "c"))):
        A, B = D.at[one], D.at[two]
        for i in np.flatnonzero(A[2] & B[2]):
            t = oth[D.sess[i]][:, 0]
            X[i, col] = not np.any((t > A[1][i]) & (t < B[0][i] - S.JOINT))
    return X


def big(D, keep):
    """The date that holds most of the kept pairs."""
    return Counter(D.day[keep]).most_common(1)[0][0]


def effects(D, X, keep):
    eff = D.weights(X, keep) @ D.y
    return eff[0], eff[0] - eff[1:].mean()


def support(D, X, keep):
    quiet = X[:, 0] == 1
    days = sum(1 for d in D.days if (keep & quiet & (D.day == d)).sum() >= FLOOR[3] and (keep & ~quiet & (D.day == d)).sum() >= FLOOR[3])
    n = (int(keep.sum()), int((keep & quiet).sum()), int((keep & ~quiet).sum()), days)
    return n, n[0] >= FLOOR[0] and min(n[1:3]) >= FLOOR[1] and days >= FLOOR[2]


def check(D):
    X = D.design(D.oth)
    quiet = X[:, 0] == 1
    e, _ = effects(D, X, np.ones(D.n, bool))
    print("pairs %d, repeats: nobody %d/%d, somebody %d/%d, effect over all pairs %+.4f" % (
        D.n, D.y[quiet].sum(), quiet.sum(), D.y[~quiet].sum(), (~quiet).sum(), e))
    ok = (D.n, int(D.y[quiet].sum()), int(quiet.sum()), int(D.y[~quiet].sum()), int((~quiet).sum())) == (1183, 459, 568, 492, 615)
    print("T-2637 gave 1183 pairs, 459/568 and 492/615, effect +0.009:", "the same" if ok and abs(e - .009) < .0006 else "DIFFERENT, stop")


def census(D, rec):
    X = D.design(D.oth)
    quiet = X[:, 0] == 1
    band, share = bands(D, rec)
    print("pairs", D.n)
    for name, n in Counter(band).most_common():
        i = band == name
        print(f"  {name}: {n} pairs, nobody between {int((i & quiet).sum())}, somebody {int((i & ~quiet).sum())}, "
              f"tags {len({q[2].tag for q, k in zip(D.pairs, i) if k})}, dates {len(set(D.day[i]))}")
    for name in ("listed", "surface"):
        i = band == name
        print(f"share of calls that T-1653 expects to be listed, {name} pairs: {np.nanmean(share[i]):.3f}" if i.any() else f"no {name} pairs")
    keep = band == "listed"
    n, ok = support(D, X, keep)
    print("listed pairs %d, nobody %d, somebody %d, dates with %d of each kind: %d" % (*n[:3], FLOOR[3], n[3]))
    print("SUPPORT:", "enough, score" if ok else "evidence gap, do not score")
    print("listed pairs by date and tag, no repeats:")
    for d in D.days:
        i = keep & (D.day == d)
        tags = Counter(q[2].tag for q, k in zip(D.pairs, i) if k)
        print(f"  {d} nobody {int((i & quiet).sum())} somebody {int((i & ~quiet).sum())}  {dict(sorted(tags.items()))}")
    print("the date with most listed pairs:", big(D, keep))
    for top in (5.0,):
        alt, _ = bands(D, rec, top=top)
        print(f"band {top:g} to 200 m: {int((alt == 'listed').sum())} pairs")
    alt, _ = bands(D, rec, start_only=True)
    print("band from the one sample at the start of a:", dict(Counter(alt).most_common()))
    print("listed pairs without 078b:", int((keep & np.array([q[2].tag != 'sw078b' for q in D.pairs])).sum()))


def power(D, rec, k=400, runs=2000):
    band, _ = bands(D, rec)
    keep = band == "listed"
    small = keep & (D.day != big(D, keep))
    rng = np.random.default_rng(S.SEED)
    X = [D.design(D.moved(rng)) for _ in range(k)]
    W, W2 = np.array([D.weights(x, keep) for x in X]), np.array([D.weights(x, small) for x in X])
    print("listed pairs %d; sd of the effect by chance %.4f" % (keep.sum(), (W[:, 0] @ D.y).std()))
    for d in (0, .05, .08, .10, .15, -.05, -.08, -.10, -.15):
        r = []
        for _ in range(runs):
            j = rng.integers(k)
            y = D.y.copy()
            y[keep] = S.plant(D.y[keep], X[j][keep, 0], d, rng)
            r.append(S.judge(W, W2, j, y))
        found = np.mean([v in ("same again", "another form", "not told from shared phases") for v in r])
        print(f"planted {d:+.2f}  {S.rates(r)}  found {found:.3f}")


def one(D, X, keep, null_X, name, verdict=False):
    """Effect on the kept pairs with chance from the moved worlds. Returns the effect and its draws."""
    e, q = effects(D, X, keep)
    null = np.array([effects(D, x, keep) for x in null_X])
    pe, pq = S.pvalue(null[:, 0], e), S.pvalue(null[:, 1], q)
    half = 1.96 * null[:, 0].std()
    quiet = X[:, 0] == 1
    print(f"{name}: pairs {int(keep.sum())}, repeats nobody {int(D.y[keep & quiet].sum())}/{int((keep & quiet).sum())}, "
          f"somebody {int(D.y[keep & ~quiet].sum())}/{int((keep & ~quiet).sum())}")
    print(f"  effect {e:+.4f} (chance median {np.median(null[:, 0]):+.4f}, half width {half:.4f}) p {pe:.4f}; "
          f"beyond neighbours {q:+.4f} p {pq:.4f}")
    if verdict:
        day = big(D, keep)
        e2, _ = effects(D, X, keep & (D.day != day))
        print(f"  without {day}: {e2:+.4f}")
        print("  VERDICT:", S.verdict(e, q, pe, pq, e2, half))
        for label, groups in (("date", D.day), ("whale", np.array([WHALE.get(q[2].tag, q[2].tag) for q in D.pairs]))):
            jack = np.array([effects(D, X, keep & (groups != g))[0] for g in sorted(set(groups[keep]))])
            m = len(jack)
            se = np.sqrt((m - 1) / m * np.sum((jack - jack.mean()) ** 2))
            print(f"  one {label} left out: {m} groups, standard error {se:.4f}, 95% range {e - 1.96 * se:+.4f} to {e + 1.96 * se:+.4f}, "
                  f"lowest {jack.min():+.4f}, highest {jack.max():+.4f}")
    return e, null[:, 0]


def score(D, rec):
    rng = np.random.default_rng(SEED)
    X = D.design(D.oth)
    band, share = bands(D, rec)
    keep = band == "listed"
    n, ok = support(D, X, keep)
    if not ok:
        sys.exit("evidence gap: %d listed pairs, %d and %d, %d dates. No repeat is counted by band." % n)
    worlds = [D.moved(rng) for _ in range(S.SHIFTS)]
    null_X = [D.design(o) for o in worlds]
    e_all, _ = one(D, X, np.ones(D.n, bool), null_X, "all pairs, as T-2637")
    e_l, n_l = one(D, X, keep, null_X, "LISTED, 2 to 200 m (the planned number)", verdict=True)
    surf = band == "surface"
    if surf.sum() >= 20:
        e_s, n_s = one(D, X, surf, null_X, "surface, shallower than 2 m")
        d, nd = e_l - e_s, n_l - n_s
        print(f"listed minus surface {d:+.4f} (chance median {np.median(nd):+.4f}) p {S.pvalue(nd, d):.4f}")
    else:
        print(f"surface: {int(surf.sum())} pairs, too few to fit")
    rest = ~keep & ~surf
    one(D, X, rest, null_X, "every other pair")
    one(D, X, bands(D, rec, top=5.0)[0] == "listed", null_X, "listed, 5 to 200 m")
    one(D, X, bands(D, rec, start_only=True)[0] == "listed", null_X, "listed by the one sample at the start of a")
    one(D, X, keep & np.array([q[2].tag != "sw078b" for q in D.pairs]), null_X, "listed, without 078b")
    one(D, late(D, D.oth), keep, [late(D, o) for o in worlds[:500]], "listed, answers only after a has ended (500 draws)")
    quiet = X[:, 0] == 1
    print("repeats by date, listed pairs: nobody, somebody")
    for d in D.days:
        i = keep & (D.day == d)
        print(f"  {d} {int(D.y[i & quiet].sum())}/{int((i & quiet).sum())} {int(D.y[i & ~quiet].sum())}/{int((i & ~quiet).sum())}")
    print("repeats by band: nobody, somebody")
    for name, _ in Counter(band).most_common():
        i = band == name
        print(f"  {name}: {int(D.y[i & quiet].sum())}/{int((i & quiet).sum())} {int(D.y[i & ~quiet].sum())}/{int((i & ~quiet).sum())}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    for flag in ("check", "census", "power", "score"):
        ap.add_argument("--" + flag, action="store_true")
    a = ap.parse_args()
    table, depth = inputs(a.folder)
    D = S.Data(S.sessions(S.load(str(table))))
    if a.check:
        check(D)
    if a.census or a.power or a.score:
        rec = records(depth)
        if a.census:
            census(D, rec)
        if a.power:
            power(D, rec)
        if a.score:
            score(D, rec)


if __name__ == "__main__":
    main()
