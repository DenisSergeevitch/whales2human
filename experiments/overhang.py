"""T-533. Does an overlapping caller reset the tag wearer's return clock?"""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np

S = 1_000_000_000
TOL = S // 500
DEV = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
LATER = ("103a", "140a", "140b", "143a")
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}
RELEASE = dict(zip(DEV, (30655, 23390, 33470, 26830, 35600, 34260)))
HERE = Path(__file__).resolve().parent
HASH = {name: sha for f in ("inputs", "sensor-shape")
        for line in (HERE / (f + ".sha256")).read_text().splitlines()
        for sha, name in [line.split()]}


def checked(root, name):
    f = root / name
    with f.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASH.get(name, HASH.get(f.name)):
            raise ValueError(f"Unexpected bytes in {name}")
    return f


def ns(value):
    return round(Decimal(str(value)) * S)


@dataclass(frozen=True)
class Call:
    rec: str
    line: int
    wearer: bool
    t: tuple
    complete: bool = True

    @property
    def start(self):
        return self.t[0]

    @property
    def tag(self):
        return self.rec[2:6]


def read_calls(root, later):
    days = {tag[:3] for tag in DEV + (LATER if later else ())}
    with checked(root, "retag.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row["Tag"][2:5] not in days:
                continue
            b = float(row["Focal"]) == 1
            if (row["REC"][:6] != row["Tag"] or b != (int(row["Whale"]) == 1)
                    or float(row["Focal"]) not in (0, 1)):
                raise ValueError(f"Check labels at CSV line {i}")
            n = int(row["nClicks"])
            times = [ns(row["TsTo"])]
            for k in range(1, min(n, 41)):
                gap = ns(row[f"ICI{k}"])
                if gap <= 0:
                    break
                times.append(times[-1] + gap)
            yield Call(row["REC"], i, b, tuple(times), len(times) == n)
    if not later:
        return

    import xlrd
    # The second manifest adds the three 140b duplicate views for screening.
    sheets = {Path(k).name for k in HASH if k.endswith(".xls") and "Coda_" in k}
    if len(sheets) != 30:
        raise ValueError("Check S04 inventory against the 27 launch sheets and three duplicate views")
    for name in sorted(sheets):
        sheet = xlrd.open_workbook(str(checked(root, "S04/" + name))).sheet_by_index(0)
        if not set(sheet.col_values(1)[1:]) <= {0, 1}:
            print("no labels", name, sheet.nrows - 1)
            continue
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = tuple(ns(x) for x in r[4:] if x != "")
            if not t or any(a >= b for a, b in pairwise(t)):
                raise ValueError((name, i + 1))
            yield Call(Path(name).stem, i + 1, bool(r[1]), t)


def disputed(calls):
    groups = defaultdict(list)
    for c in calls:
        if c.wearer and c.complete:
            groups[c.tag[:3], len(c.t)].append(c)
    bad = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and all(abs((v-u) - (y-x)) <= TOL
                                      for (u, v), (x, y) in zip(pairwise(a.t), pairwise(b.t))):
                bad.update((a, b))
    return bad


@dataclass(frozen=True)
class Trial:
    b: Call
    a: Call
    target: Call
    h: tuple
    y: float
    x: float

    @property
    def date(self):
        return self.b.tag[:3]  # unique within this inventory, both 140 tags together


def opportunity(own, j, others, bad):
    b = own[j]
    start, end = b.start, b.t[-1]
    when = end + S
    if not b.complete or len(b.t) < 3 or any(v-u > S for u, v in pairwise(b.t)):
        return "invalid"
    if b in bad:
        return "credit"
    if (j and own[j-1].t[-1] >= start) or (j+1 < len(own) and own[j+1].start <= when):
        return "busy"

    # Only the prefix on the tag by issue, even when A continues beyond it.
    overlaps = []
    for a in others:
        if a.start >= end:
            continue
        prefix = a.t[:bisect_right(a.t, when)]
        if not a.complete and start - S <= a.t[-1] <= when:
            return "broken_other"
        if len(prefix) >= 2 and any(start < t < end for t in prefix):
            overlaps.append((a, prefix))
    if len(overlaps) != 1:
        return "multiple" if overlaps else "none"
    a, p = overlaps[0]
    if any(abs(t-u) <= TOL for t in b.t for u in p):
        return "shared"

    gaps = [(own[k].start - own[k-1].start) / S for k in (j, j-1) if k > 0]
    pre = p[:bisect_right(p, end)]
    h = ((end-start)/S, len(b.t), (b.t[1]-start)/S, (end-b.t[-2])/S,
         *(min(10, g) for g in (gaps + [10, 10])[:2]), j == 0, j < 2,
         sum(start - 10*S <= r.start < start for r in own[:j]),
         sum(start - 10*S <= r.start < start for r in others),
         (a.start-start)/S, len(pre), (end-pre[-1])/S,
         (pre[1]-pre[0])/S if len(pre) > 1 else 0,
         sum(end < r.start <= when for r in others))
    x = max(0, p[-1] - end) / S

    # Availability/credit at the target is for scoring, never a predictor.
    if j+1 == len(own):
        return "no_return"
    nxt = own[j+1]
    if nxt.start > end + 10*S:
        return "late"
    if nxt in bad:
        return "target_credit"
    return Trial(b, a, nxt, h, (nxt.start-end)/S, x)


def build(calls):
    bad = disputed(calls)
    by_rec = defaultdict(list)
    screen = Counter()
    for c in calls:
        if c.tag not in DEV + LATER or ("_Coda_" in c.rec and "S04/" + c.rec + ".xls" not in HASH):
            screen[c.tag] += 1
        else:
            by_rec[c.rec].append(c)
    print("screen only", dict(screen), "disputed rows", len(bad))
    counts = defaultdict(Counter)
    trials = []
    for rec, rows in sorted(by_rec.items()):
        tally = counts[rec[2:6]]
        own = sorted((c for c in rows if c.wearer), key=lambda c: (c.start, c.line))
        others = [c for c in rows if not c.wearer]
        tally.update(excerpts=1, rows=len(rows), clicks=sum(len(c.t) for c in rows),
                     incomplete=sum(not c.complete for c in rows), anchors=len(own))
        for j in range(len(own)):
            z = opportunity(own, j, others, bad)
            if isinstance(z, Trial):
                trials.append(z)
                tally["scored"] += 1
            else:
                tally[z] += 1
    for tag, tally in counts.items():
        print("flow", tag, dict(tally))
    return trials


def with_motion(root, dev):
    from scipy.io import loadmat

    for tag in DEV:
        year = 14 if tag in DEV[:3] else 15
        f = checked(root, f"S06/sw{year}_{tag}prh10.mat")
        m = loadmat(f, variable_names=["fs", "p", "pitch"], squeeze_me=True)
        if m["fs"] != 10:
            raise ValueError(tag)
        trace = np.column_stack((m["p"], m["pitch"])).astype(float)
        stop = min(len(trace)-600, 10*(RELEASE.get(tag, 10**6)-30))
        for z in dev:
            if z.b.tag != tag:
                continue
            i = (10*z.b.start - 1) // S
            if i < 50 or i >= stop or not np.isfinite(trace[[i-50, i]]).all():
                continue
            extra = (*trace[i], *(trace[i]-trace[i-50]))
            yield replace(z, h=z.h + extra)


def ridge(train, test, width):
    h = np.array([z.h[:width] for z in train + test], float)
    y = np.array([(z.y, z.x) for z in train])
    base = h[:len(train)]
    sd = base.std(axis=0)
    h = ((h - base.mean(axis=0)) / np.where(sd > 1e-12, sd, 1)) * (sd > 1e-12)
    a = h[:len(train)]
    weights = np.linalg.solve(a.T @ a + 10*np.eye(width), a.T @ (y-y.mean(axis=0)))
    return y.mean(axis=0) + h[len(train):] @ weights


def predict(dev, cases):
    # B-only, full context, then the unexpected part of A's extension.
    out = np.empty((len(cases), 3))
    dates = np.array([z.date for z in cases])
    for day in sorted(set(dates)):
        train = [z for z in dev if z.date != day]
        test = [z for z in cases if z.date == day]
        mean, expected = ridge(train, test, len(test[0].h)).T
        residual = np.array([z.x for z in test]) - expected
        out[dates == day] = np.column_stack((ridge(train, test, 9)[:, 0], mean, residual))
    return out.T


def scores(dev, cases, label, details=False, shifts=False):
    own, base, r = predict(dev, cases)
    dates = np.array([z.date for z in cases])
    y = np.array([z.y for z in cases])
    x = np.array([z.x for z in cases])
    e = y - base
    days = sorted(set(dates))
    w = np.zeros(len(y))
    for day in days:
        use = dates == day
        w[use] = 1 / (len(days) * use.sum())
        print(label, day, use.sum(), "positive", (x[use] > 0).sum(),
              "wins", (abs(e[use]-r[use]) < abs(e[use])).sum(),
              "mse", *(f"{np.mean(a[use]**2):.8f}" for a in (y-own, e, e-r)))
    mse = [w @ (a*a) for a in (y-own, e, e-r)]
    cross, scale = w @ (e*r), w @ (r*r)
    k = np.clip(cross/scale, 0, 1) if scale else 0.
    gain = mse[1]-mse[2]
    print(label, "total", len(y), "positive", (x > 0).sum(), "wins", (abs(e-r) < abs(e)).sum(),
          "mse", *(f"{a:.8f}" for a in mse), f"gain {gain:.8f} cross {cross:.8f}",
          f"scale {scale:.8f} best {k:.8f} saves {k*(2*cross-k*scale):.8f}")
    if shifts:
        groups = defaultdict(list)
        for i, z in enumerate(cases):
            groups[z.b.rec].append(i)
        rng = np.random.default_rng(937)
        draws = np.zeros(999)
        for idx in groups.values():
            n = len(idx)
            shifted = r[idx][(np.arange(n) - rng.integers(n, size=(999, 1))) % n]
            draws += (2*e[idx]*shifted - shifted**2) @ w[idx]
        print(label, "shifts >= actual", (draws >= gain - 1e-12).sum(),
              "of 999, excerpts", len(groups), "singletons", sum(len(i)==1 for i in groups.values()))
    if details:
        for z, before, p, d in zip(cases, own, base, r):
            print("case", label, z.b.rec, z.b.line, z.a.line, z.target.line,
                  *(f"{v:.9f}" for v in (z.x, z.y, before, p, p+d, (z.y-p)**2-(z.y-p-d)**2)))


def omissions(dev, cases, label):
    for day in sorted({z.date for z in dev + cases}):
        train = [z for z in dev if z.date != day]
        keep = [z for z in cases if z.date != day]
        _, mean, r = predict(train, keep)
        diff = 2*(np.array([z.y for z in keep])-mean)*r-r*r
        dates = np.array([z.date for z in keep])
        gain = np.mean([np.mean(diff[dates == d]) for d in sorted(set(dates))])
        print(label, "omit", day, len(keep), f"{gain:.8f}")


def selftest():
    def call(i, b, *t):
        return Call("sw061b_test", i, b, tuple(map(ns, t)))

    own = [call(1, True, 1, 1.5, 2), call(3, True, 5, 5.4, 6)]
    cue = call(2, False, 1.1, 1.7, 2.4)
    test = opportunity(own, 0, [cue], set())
    assert (test.x, test.y) == (0.4, 3)
    future = call(2, False, 1.1, 1.7, 2.4, 3.01)
    assert opportunity(own, 0, [future], set()).h == test.h
    assert opportunity(own, 0, [future], set()).x == test.x
    assert opportunity(own, 0, [cue], {own[1]}) == "target_credit"
    assert opportunity(own, 0, [call(2, False, 1.501, 1.8)], set()) == "shared"
    assert opportunity(own, 0, [cue, future], set()) == "multiple"
    assert opportunity(own[:1], 0, [cue], set()) == "no_return"
    assert opportunity([own[0], call(3, True, 3, 4, 5)], 0, [cue], set()) == "busy"
    # Two balanced schedules. A reset must help only the coupled one.
    for reset in (0, 1):
        trials = [Trial(Call("sw"+d+"a", 1, True, (0,)), cue, own[1], test.h,
                        3+reset*x, x) for d in ("061", "090") for x in (0, .5)]
        _, p, r = predict(trials, trials)
        np.testing.assert_allclose(p + reset*r, [z.y for z in trials])
        assert np.mean((p + (1-reset)*r - [z.y for z in trials])**2) == .0625
    print("selftest passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?")
    parser.add_argument("--cases", action="store_true")
    parser.add_argument("--later", action="store_true")
    args = parser.parse_args()
    selftest()
    if args.root:
        all_trials = build(list(read_calls(args.root, args.later)))
        dev = [z for z in all_trials if z.b.tag in DEV]
        scores(dev, dev, "dev", args.cases, True)
        omissions(dev, dev, "dev")
        motion = list(with_motion(args.root, dev))
        scores(motion, motion, "motion", args.cases)
        if args.later:
            later = [z for z in all_trials if z.b.tag in LATER]
            scores(dev, later, "later", args.cases, True)
            omissions(dev, later, "later")
            scores(dev, [z for z in later if z.b.rec not in DISPUTED], "screened")
