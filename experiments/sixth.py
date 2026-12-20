"""T-38. Forecast a sixth marked click from two prefixes and the earlier sixth.

Use local inputs only. Integer nanoseconds are for window boundaries, not a
claim about accuracy. Source row numbers include the header.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise
from math import log
from pathlib import Path
from random import Random
from statistics import median

import numpy as np
from scipy.special import expit

MS = 1_000_000
TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
MAY = ("sw140b", "sw143a")
MANIFEST = Path(__file__).with_name("inputs.sha256")
FILES = {f: h for h, f in map(str.split, MANIFEST.read_text().splitlines())}


def ns(value):
    return round(Decimal(str(value)) * 10**9)


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise ValueError(f"Wrong version of {name}")
    return path


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    role: int
    t: tuple

    @property
    def start(self):
        return self.t[0]

    @property
    def gaps(self):
        return tuple(v-u for u, v in pairwise(self.t[:5]))

    @property
    def six(self):
        return int(len(self.t) >= 6 and self.t[5] <= self.t[4] + 400*MS)

    def shape(self):
        g = self.gaps
        sharp = (min(g[:2]) >= 220*MS and 15*MS <= g[2] < 160*MS
                 and 6*g[2] < g[0]+g[1])
        return [*map(log, g), log(sum(g)), log(g[3]/median(g[:3])), int(sharp)]


def dialogues(root, birth):
    import xlrd

    path = checked(root, "S05/Haifa_annotations.csv" if birth else "S01/sperm-whale-dialogues.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            if birth:
                rec, role, start = r["Recording"], r["SegmentWhale"], r["TfS"]
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, 40)]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                if 0 in gaps:
                    print("onset only, internal zero", i)
                    gaps = []
            else:
                rec, role, start = r["REC"], r["Whale"], r["TsTo"]
                if not any(rec[:5] == t[:5] for t in TAGS):
                    continue
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            yield Call(rec, i, int(role), tuple(accumulate(gaps, initial=ns(start))))
    if birth:
        return

    omitted = Counter()
    for name in FILES:
        if not name.startswith("S04/"):
            continue
        path = checked(root, name)
        rec = path.stem
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if "" in sheet.col_values(1)[1:]:
            omitted["no_role"] += sheet.nrows - 1
        elif rec in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            omitted[rec] += sheet.nrows - 1
        else:
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                times = tuple(ns(t) for t in row[4:] if t != "")
                yield Call(rec, i+1, int(row[1]), times)
    print("omitted May rows", dict(omitted))


def disputed(calls):
    ones = [c for c in calls if c.role == 1 and len(c.t) >= 5]
    return {
        c for c in ones
        if any(c.rec[:6] != other.rec[:6] and
               max(abs(u-v) for u, v in zip(c.gaps, other.gaps)) <= 2*MS for other in ones)
    }


@dataclass(frozen=True)
class Pair:
    day: str
    a: Call
    b: Call
    features: list
    interior: bool
    clear: bool

    @property
    def early(self):
        return self.a.t[4] + 500*MS <= self.b.start


def pairs(day, calls, bad, counts):
    calls.sort(key=lambda c: (c.start, c.row))
    starts = Counter(c.start for c in calls)
    for i, b in enumerate(calls):
        if day != "birth" and b.role != 1:
            continue
        counts["potential_B"] += 1
        a = calls[i-1] if i else None
        if len(b.t) < 5:
            counts["short_B"] += 1
        elif b in bad:
            counts["disputed_B"] += 1
        elif not a or starts[a.start] != 1 or starts[b.start] != 1:
            counts["no_unique_prior_pair"] += 1
        elif a.role == b.role:
            counts["same_role"] += 1
        elif not 50*MS <= b.start - a.start <= 6000*MS:
            counts["lag"] += 1
        elif len(a.t) < 5:
            counts["short_A"] += 1
        elif a.t[4] + 500*MS > b.t[4]:
            counts["late_A"] += 1
        else:
            counts["issued"] += 1
            recent = [c for c in calls if 0 < a.start-c.start <= 20_000*MS]
            history = [c for c in calls if c.role == b.role and c not in bad and
                       0 < a.start-c.start <= 60_000*MS and len(c.t) >= 5 and
                       c.t[4] + 400*MS <= a.start]
            fraction = (1 + sum(c.six for c in history)) / (len(history) + 2)
            x = a.shape() + b.shape() + [
                log(b.start-a.start), len(recent), sum(c.role == b.role for c in recent),
                len(history), fraction,
            ]

            # Retrospective diagnostics only. Neither affects inclusion or fit.
            interior = any(c != b and c.t[-1] >= b.t[4]+400*MS for c in calls)
            clear = not any(abs(t-u) <= 8*MS for c in (a, b) for other in calls
                            if c.role != other.role for t in c.t[:5+c.six] for u in other.t)
            yield Pair(day, a, b, x, interior, clear)


def sample(root, birth=False):
    views = defaultdict(list)
    for c in dialogues(root, birth):
        if not c.t or any(t >= u for t, u in pairwise(c.t)):
            raise ValueError(f"Check times at {c.rec} row {c.row}")
        views["birth" if birth else c.rec[:5]].append(c)
    rows = []
    for day in (("birth",) if birth else TAGS + MAY):
        calls = views[day[:5]]
        bad = set() if birth else disputed(calls)
        files = defaultdict(list)
        for c in calls:
            if birth or c.rec[:6] == day:
                files[c.rec].append(c)
        counts = Counter()
        for rec in sorted(files):
            rows.extend(pairs(day, files[rec], bad, counts))
        print(day, "all views", len(calls), "selected", sum(map(len, files.values())),
              "files", len(files), dict(counts))
    return rows


def fit(x, y, test):
    """Newton updates for summed logistic loss + 5 ||slopes||^2."""
    center, sd = x.mean(axis=0), x.std(axis=0)
    varies = np.ptp(x, axis=0) > 0

    def design(values):
        z = (values[:, varies]-center[varies]) / sd[varies]
        return np.column_stack((np.ones(len(values)), z))

    train = design(x)
    w = np.zeros(train.shape[1])
    ridge = np.diag([0.] + [10.] * (len(w)-1))
    for _ in range(50):
        p = expit(train @ w)
        gradient = train.T @ (p-y) + ridge @ w
        if np.max(np.abs(gradient)) < 1e-8:
            break
        hessian = (train.T * (p*(1-p))) @ train + ridge
        w -= np.linalg.solve(hessian, gradient)
    else:
        raise ArithmeticError("Fit did not converge")
    return expit(design(test) @ w), w[-1] if varies[-1] else 0.


def arrays(rows):
    x = np.array([r.features for r in rows], dtype=float)
    y = np.array([r.b.six for r in rows])
    cue = np.array([r.a.six for r in rows])
    days = np.array([r.day for r in rows])
    return x, y, cue, days


def heldout(x, y, days):
    predictions = np.empty(len(y))
    for day in np.unique(days):
        test = days == day
        predictions[test], _ = fit(x[~test], y[~test], x[test])
    return predictions


def average(values, days):
    return np.mean([values[days == d].mean() for d in np.unique(days)])


def compare(x, y, cue, days):
    base = heldout(x, y, days)
    plus = heldout(np.column_stack((x, cue)), y, days)
    return base, plus


def report(label, y, cue, days, base, plus):
    if not len(y):
        print(label, "no scores")
        return
    losses = [(p-y)**2 for p in (base, plus)]
    a, b = [average(loss, days) for loss in losses]
    print(label, len(y), len(np.unique(days)), f"{y[cue==1].sum()}/{cue.sum()}",
          f"{y[cue==0].sum()}/{len(y)-cue.sum()}", f"{a:.8f} {b:.8f} {a-b:+.8f}",
          "pooled", *(f"{loss.mean():.8f}" for loss in losses))


def diagnostics(rows, blocks, x, y, cue, days, base):
    """Post hoc tagged checks. Never used to fit the transfer models."""
    for k in (1, 0):
        print("A6", k, "expected B6 from baseline", f"{base[cue==k].sum():.4f}")

    # Exact distribution of the number of pairs where both reach six.
    # Each cyclic offset is equally weighted, including identical patterns.
    ways = {0: 1}
    varying = []
    for ix in blocks:
        counts = Counter(int(y[ix] @ np.roll(cue[ix], k)) for k in range(len(ix)))
        if len(counts) > 1:
            varying.extend(ix)
        updated = Counter()
        for n, weight in ways.items():
            for added, freq in counts.items():
                updated[n+added] += weight*freq
        ways = updated
    observed = int(y @ cue)
    expected = sum(n*w for n, w in ways.items()) / ways.total()
    tail = sum(w for n, w in ways.items() if n >= observed) / ways.total()
    print("both sixths", observed, f"rotated {expected:.5f} range {min(ways)} {max(ways)}",
          f"upper tail {tail:.5f}")
    print("in groups with variable joint count", len(varying), "both", y[varying] @ cue[varying])

    # Mask only B's shape. Membership still requires B to reach click five.
    masked = np.delete(x, np.s_[7:14], axis=1)
    for name, ix in (("masked", slice(None)), ("masked_early", [r.early for r in rows])):
        pq = compare(masked[ix], y[ix], cue[ix], days[ix])
        report(name, y[ix], cue[ix], days[ix], *pq)


def rotations(rows, x, y, cue, days, base, plus):
    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[r.a.rec, r.a.role, sum(r.a.gaps) < 600*MS].append(i)
    mixed = [ix for ix in blocks.values() if len(set(cue[ix])) > 1]
    observed = average((base-y)**2 - (plus-y)**2, days)
    rng = Random(20261220)
    gains = []
    for _ in range(999):
        decoy = cue.copy()
        for ix in mixed:
            decoy[ix] = np.roll(cue[ix], rng.randrange(len(ix)))
        p = heldout(np.column_stack((x, decoy)), y, days)
        gains.append(average((base-y)**2 - (p-y)**2, days))
    hits = sum(g >= observed-1e-12 for g in gains)
    print("mixed blocks", len(mixed), "movable", sum(map(len, mixed)),
          f"mean gain {np.mean(gains):+.8f} hits {hits}/999 tail {(hits+1)/1000:.3f}")
    diagnostics(rows, blocks.values(), x, y, cue, days, base)


def movement(root, rows):
    """Prior downward speed using W02's trailing medians and release stops."""
    from scipy.io import loadmat

    flags = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260,
             "sw106a": 30655, "sw114b": 23390, "sw119a": 33470}
    covered, speeds = [], []
    for tag in TAGS:
        year = 14 if tag in TAGS[:3] else 15
        path = checked(root, f"S06/sw{year}_{tag[2:]}prh10.mat")
        data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        p = np.asarray(data["p"], dtype=float)
        if tag in flags:
            p = p[:10 * (flags[tag] - 30)]
        if data["fs"] != 10 or p.ndim != 1 or not np.isfinite(p).all():
            raise ValueError(f"{tag}: expected finite 10 Hz pressure")
        p[0] = p[1]
        for r in rows:
            if r.day != tag:
                continue
            i = round(r.a.start / (100*MS)) - 10
            if 54 <= i < len(p):
                covered.append(r)
                speeds.append((median(p[i-4:i+1]) - median(p[i-54:i-49])) / 5)
            else:
                print("outside pressure coverage", r.a.rec, r.a.row, r.b.row,
                      "A onset seconds", r.a.start / 1e9)
    x, y, cue, days = arrays(covered)
    for label, features in [("S01", x), ("S01_speed", np.column_stack((x, speeds)))]:
        report(label, y, cue, days, *compare(features, y, cue, days))
    # Post hoc attribution audit. Keep May in both fits, with no speed feature.
    x, y, cue, days = arrays(covered + [r for r in rows if r.day in MAY])
    report("covered_S01_plus_May", y, cue, days, *compare(x, y, cue, days))


def evaluate(rows, details, transfer=None):
    x, y, cue, days = arrays(rows)
    full = np.column_stack((x, cue))
    test = rows if transfer is None else transfer
    tx, ty, tc, td = arrays(test)
    _, beta = fit(full, y, full)
    print(f"all tagged, standardized A6 coefficient {beta:+.8f}")
    if transfer is None:
        base, plus = compare(x, y, cue, days)
    else:
        base, _ = fit(x, y, tx)
        plus, _ = fit(full, y, np.column_stack((tx, tc)))
    print("sample N dates B6|A6 B6|noA6 baseline augmented gain, then pooled errors")

    def subset(label, mask):
        report(label, ty[mask], tc[mask], td[mask], base[mask], plus[mask])

    for day in dict.fromkeys(td):
        subset(day, td == day)
    if transfer is None:
        subset("S01_tagged_fit", np.isin(td, TAGS))
        subset("S04_tagged_fit", np.isin(td, MAY))
    report("total", ty, tc, td, base, plus)
    for attr in ("early", "interior", "clear"):
        subset(attr, np.array([getattr(r, attr) for r in test]))
    print("scored files", len({r.b.rec for r in test}), "improved/tied/worse",
          *(sum(np.sign((base-ty)**2 - (plus-ty)**2) == k) for k in (1, 0, -1)))
    print("distinct calls", len({c for r in test for c in (r.a, r.b)}),
          "B started before A deadline", sum(r.b.start < r.a.t[4]+400*MS for r in test))
    if transfer is None:
        for day in dict.fromkeys(days):
            kept = [v[days != day] for v in (x, y, cue, days)]
            report("omit_" + day, *kept[1:], *compare(*kept))
        rotations(rows, x, y, cue, days, base, plus)
    if details:
        print("file A_row B_row A6 B6 base plus gain early interior clear")
        for r, p, q in zip(test, base, plus):
            gain = (p-r.b.six)**2 - (q-r.b.six)**2
            print(r.b.rec, r.a.row, r.b.row, r.a.six, r.b.six,
                  f"{p:.10f} {q:.10f} {gain:+.10f}", int(r.early), int(r.interior), int(r.clear))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true", help="print each held-out prediction")
    parser.add_argument("--movement", action="store_true", help="refit S01 with pre-A speed")
    parser.add_argument("--birth", action="store_true", help="transfer tagged models to S05")
    args = parser.parse_args()
    tagged = sample(args.root)
    evaluate(tagged, args.details)
    if args.movement:
        movement(args.root, tagged)
    if args.birth:
        evaluate(tagged, args.details, sample(args.root, birth=True))
