"""T-551. Two possible clocks for a slower turn. See turn-timing-plan.md."""
import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import product
from math import comb, lcm, prod
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bend import Call, read_calls
from recipient_turn import PRIMARY, RELEASE, checked, ridge, select

TOL = Decimal(".002")


def gaps(c):
    return [v - u for u, v in zip(c.clicks, c.clicks[1:])]


def agrees(c, retag):
    matches = retag[c.rec, c.clicks[0]]
    if len(matches) != 1 or matches[0].focal != c.focal:
        return False
    ref = matches[0]  # read_calls also checks Focal against Whale and IDN
    if c.focal and len(c.clicks) != len(ref.clicks):
        return False
    n = len(c.clicks) - 1 if c.focal else 4
    return len(ref.clicks) > n and all(abs(u-v) <= TOL for u, v in
                                       zip(gaps(c)[:n], gaps(ref)[:n]))


def wearer_screen(c, marks, other_tags, retag):
    if len(c.clicks) < 3:
        return "short"
    if any(bisect_right(marks, t+TOL) - bisect_left(marks, t-TOL) > 1 for t in c.clicks):
        return "competing"
    if not agrees(c, retag):
        return "credit"
    # Compare both published versions of this wearer against either table.
    for view in (c, retag[c.rec, c.clicks[0]][0]):
        for other in other_tags[len(c.clicks)]:
            if all(abs(u-v) < TOL for u, v in zip(gaps(view), other)):
                return "disputed"
    return "ok"


def relation(calls, i, cutoff=None):
    b = calls[i]
    if not i or not calls[i-1].focal:
        return "no_wearer"
    a = calls[i-1]
    if a.rec != b.rec:
        return "different_rec"
    if any(b.clicks[0] < t and (cutoff is None or t <= cutoff)
           for c in calls[:i] for t in c.clicks):
        return "crossed"
    delay = b.clicks[0] - a.clicks[-1]
    return "early" if delay < 2 else "late" if delay > 8 else "candidate"


def prefix(b, marks):
    if b.focal or len(b.clicks) < 5 or min(gaps(b)[:4]) < Decimal(".015"):
        return False
    lo = bisect_left(marks, b.clicks[0] - Decimal(".1"))
    return bisect_right(marks, b.clicks[4]) - lo == 5


def sensors(root, tag, day):
    f = checked(root, f"S06/sw{day[2:4]}_{tag}prh10.mat")
    data = loadmat(f, variable_names=["fs", "p", "head", "pitch", "roll"], squeeze_me=True)
    if data["fs"] != 10:
        raise ValueError(f"Wrong sampling rate on {tag}")
    stop = 10 * (RELEASE[tag] - 30) if tag in RELEASE else None
    return np.column_stack([data[k][:stop] for k in ("p", "head", "pitch", "roll")])


def rate(x, start, compass=True):
    """Net degrees per second over 20 ticks, including roll."""
    angles = x[[start, start+20], 1:].copy()
    angles[:, 1] *= -1
    if not compass:
        angles[:, 0] = 0
    a, b = Rotation.from_euler("ZYX", angles)
    return np.degrees((a.inv() * b).magnitude()) / 2


@dataclass
class Exchange:
    a: Call
    b: Call
    x: np.ndarray

    @property
    def gap(self):
        return self.b.clicks[0] - self.a.clicks[-1]

    def after(self, delay, compass=True):
        return rate(self.x, int(10*(self.a.clicks[-1] + delay)) + 20, compass)


@dataclass
class Decision:
    day: str
    a: int
    lag: int
    b: int  # 0 if the timing bit is off
    history: list
    y: float


def grid(day, x, i, calls, marks, retag, audit):
    a = calls[i]
    b = calls[i+1] if i+1 < len(calls) else None
    for lag in range(4, 11):
        t = a.clicks[-1] + lag
        j = int(10*t)
        if j < 200 or j+20 >= len(x) or not np.isfinite(x[j-200:j+21]).all():
            audit["grid_coverage"] += 1
            continue
        flag = False
        if (b is not None and 1.5 <= t-b.clicks[0] < 2.5 and len(b.clicks) >= 5 and
                b.clicks[4] <= t and prefix(b, marks) and agrees(b, retag)):
            flag = relation(calls, i+1, t) == "candidate"
            audit["changed_flags"] += flag != (relation(calls, i+1) == "candidate")
        starts = Counter(c.focal for c in calls if t-20 <= c.clicks[0] <= t)
        history = [lag, x[j, 0], x[j, 2], (x[j, 0]-x[j-50, 0])/5,
                   rate(x, j-20), rate(x, j-40), starts[True], starts[False]]
        yield Decision(day, a.row, lag, b.row if flag else 0, history, rate(x, j))


def collect(root, details, tag_join):
    original = read_calls(checked(root, "S01/sperm-whale-dialogues.csv"), PRIMARY, 40)
    revised = read_calls(checked(root, "retag.csv"), PRIMARY, 40)
    retag = defaultdict(list)
    for c in revised:
        retag[c.rec, c.clicks[0]].append(c)
    if tag_join:
        # Change only the cross-release lookup. Keep S01 REC for adjacency.
        by_tag = defaultdict(list)
        for c in revised:
            by_tag[c.tag, c.clicks[0]].append(c)
        for c in original:
            retag[c.rec, c.clicks[0]] = by_tag[c.tag, c.clicks[0]]
    pairs, decisions = defaultdict(list), []
    audit, screened, t13 = Counter(), Counter(), Counter()
    for tag, day in PRIMARY.items():
        calls = sorted((c for c in original if c.tag == tag), key=lambda c: (c.clicks[0], c.row))
        marks = sorted(t for c in calls for t in c.clicks)
        selected, counts = select(root, tag, day, [(c.row, c.role, c.clicks) for c in calls])
        t13.update(counts)
        ids = {e.row for e in selected}
        others = defaultdict(list)
        for c in original + revised:
            if c.tag != tag and c.tag[:3] == tag[:3] and c.focal:
                others[len(c.clicks)].append(gaps(c))
        status = {a.row: wearer_screen(a, marks, others, retag) for a in calls if a.focal}
        screened.update(status.values())
        x = sensors(root, tag, day)
        for i, b in enumerate(calls):
            if b.row not in ids:
                continue
            reason = relation(calls, i)
            audit[reason] += 1
            if reason != "candidate":
                continue
            a = calls[i-1]
            j = int(10*a.clicks[-1])
            reason = status[a.row]
            if reason == "ok" and not agrees(b, retag):
                reason = "incoming_credit"
            if reason == "ok" and (j < 20 or j+120 >= len(x) or
                                    not np.isfinite(x[j-20:j+121]).all()):
                reason = "coverage"
            audit["pair_" + reason] += 1
            if reason == "ok":
                pairs[day].append(Exchange(a, b, x))
            elif details:
                print("exclude", day, a.row, b.row, reason)
        for i, a in enumerate(calls):
            if status.get(a.row) != "ok":
                continue
            decisions.extend(grid(day, x, i, calls, marks, retag, audit))
    print("T13", dict(t13))
    print("screen", dict(audit))
    print("wearer", dict(screened))
    return pairs, decisions


def win(a, b):
    return 1.0 if b < a else 0.5 if b == a else 0.0


def tail(options):
    observed = sum(v[0] for v in options)
    total = hits = 0
    for values in product(*options):
        total += 1
        hits += sum(values) >= observed - 1e-12
    print(f"{hits}/{total} = {hits/total:.6f}")


def offsets(group):
    """Assign each observed gap to a different A, wrapping within one date."""
    n = len(group)
    return [np.mean([win(p.after(0), p.after(group[(i+k) % n].gap))
                     for i, p in enumerate(group)]) for k in range(n)]


def rotation_test(label, shifts):
    # The descriptive control changes the delay on every date. The exact
    # reference also lets each date keep its own delays (offset zero).
    real = np.mean([v[0] for v in shifts])
    shifted = np.mean([np.mean(v[1:]) for v in shifts])
    full = np.mean([np.mean(v) for v in shifts])
    n = prod(map(len, shifts))
    print(label, "real / all dates shifted / any shifted / full %.6f %.6f %.6f %.6f" %
          (real, shifted, (n*full-real)/(n-1), full))
    print(label, "rotation tail", end=" ")
    tail(shifts)


def review_checks(scores, sizes, ratios):
    """Post hoc descriptions only. No changes to the decision rule."""
    samples = [sum(v)/len(v) for v in product(scores, repeat=len(scores))]
    lo, hi = np.percentile(samples, [2.5, 97.5])
    print(f"date bootstrap {len(samples)} draws, 95% range {lo:.6f} {hi:.6f}")
    print("pooled rate ratios geometric mean / median %.6f %.6f" %
          (np.exp(np.mean(np.log(ratios))), np.median(ratios)))
    # Illustrate just the <= 50% cutoff with independent Bernoulli pairs.
    # Integer weights keep scores exactly on the boundary on the failing side.
    scale = lcm(*sizes)
    ways = Counter()
    for wins in product(*(range(n+1) for n in sizes)):
        units = sum(w*(scale//n) for w, n in zip(wins, sizes))
        if 2*units <= len(sizes)*scale:
            ways[sum(wins)] += prod(comb(n, w) for w, n in zip(wins, sizes))
    for p in (.60, .65):
        prob = sum(k*p**w*(1-p)**(sum(sizes)-w) for w, k in ways.items())
        print(f"independent pairs p={p:.2f} chance of score <= 50% {prob:.6f}")


def timing(pairs, details):
    counts, flips, shifts = Counter(), [], []
    summaries, long_shifts = {}, []
    ratios = []
    print("timing date n wins ties fraction vs_lead no_heading long_n long_wins shifted")
    for day, group in pairs.items():
        scores, leads, tilt, long = [], [], [], []
        for pair in group:
            a, b = pair.after(0), pair.after(pair.gap)
            ratios.append(b/a)
            lead = rate(pair.x, int(10*pair.b.clicks[0])-40)
            score = win(a, b)
            scores.append(score)
            leads.append(win(lead, b))
            tilt.append(win(pair.after(0, False), pair.after(pair.gap, False)))
            if pair.gap >= 4:
                long.append(score)
            counts[score] += 1
            if details:
                print("pair", day, pair.a.row, pair.b.row,
                      f"{pair.gap:.7f} {a:.6f} {b:.6f} {lead:.6f} {score:g}")
        n = len(group)
        real = np.mean(scores)
        flips.append([real, 1-real])
        shifted = "-"
        if n > 1:
            shifts.append(offsets(group))
            shifted = f"{np.mean(shifts[-1][1:]):.6f}"
        if len(long) > 1:
            long_shifts.append(offsets([p for p in group if p.gap >= 4]))
        print("timing", day, n, scores.count(1), scores.count(.5),
              f"{real:.6f} {np.mean(leads):.6f} {np.mean(tilt):.6f}",
              len(long), sum(long), shifted)
        summaries[day] = real, np.mean(leads), np.mean(tilt), np.mean(long) if long else np.nan
    print("wins/losses/ties", counts[1], counts[0], counts[.5])
    print("date flip tail", end=" ")
    tail(flips)
    rotation_test("multi-pair", shifts)
    rotation_test("post-hoc long", long_shifts)
    review_checks([s[0] for s in summaries.values()], [len(g) for g in pairs.values()], ratios)
    return summaries


def forecast(rows, details, wearers=None):
    dates = np.array([r.day for r in rows])
    groups = dates if wearers is None else np.array([wearers[d] for d in dates])
    y = np.array([r.y for r in rows])
    flag = np.array([bool(r.b) for r in rows])
    history = np.array([r.history for r in rows])
    augmented = np.column_stack((history, flag))
    preds = np.zeros((len(y), 2))
    mae, flagged = [], []
    print("fold date n all_base all_bit flagged base bit saving coefficient")
    for day in np.unique(dates):
        test = dates == day
        train = groups != groups[test][0]
        for k, x in enumerate((history, augmented)):
            pred, coef = ridge(x[train], y[train], x[test])
            preds[test, k] = np.minimum(90, pred)
        errs = np.abs(y[test, None] - preds[test])
        mae.append(errs.mean(axis=0))
        active = errs[flag[test]]
        print("fold", day, len(errs), "%.6f %.6f" % tuple(mae[-1]), len(active), end=" ")
        if len(active):
            a, b = active.mean(axis=0)
            flagged.append((a, b))
            print(f"{a:.6f} {b:.6f} {a-b:+.6f} {coef:+.6f}")
        else:
            print(f"- - - {coef:+.6f}")
    for name, errors in (("all", mae), ("flagged", flagged)):
        a, b = np.mean(errors, axis=0)
        print(f"{name} {len(errors)} dates {a:.6f} {b:.6f} saving {a-b:+.6f}")
    err = np.abs(y[:, None] - preds)
    gain = err[flag, 0] - err[flag, 1]
    print("grid", len(rows), "flagged", sum(flag), "better/worse/tied",
          sum(gain > 0), sum(gain < 0), sum(gain == 0))
    if details:
        print("trial date A lag B_or_0 rate base bit err_base err_bit")
        for r, pred, errors in zip(rows, preds, err):
            print("trial", r.day, r.a, r.lag, r.b,
                  " ".join(f"{v:.6f}" for v in (r.y, *pred, *errors)))


def wearer_check(root, scores, rows):
    ids = defaultdict(set)
    with checked(root, "retag.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["Tag"].removeprefix("sw")
            if tag in PRIMARY and float(r["Focal"]):
                ids[PRIMARY[tag]].add(r["IDN"])
    wearers = {}
    for day in PRIMARY.values():
        wearers[day], = ids[day]
    counts = Counter(wearers.values())
    repeated = [d for d in wearers if counts[wearers[d]] > 1]
    print("paired without", *repeated, "%.6f" %
          np.mean([s[0] for d, s in scores.items() if d not in repeated]))
    print("hold out each wearer, still score by date")
    forecast(rows, False, wearers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--tag-join", action="store_true", help="sensitivity to shortened REC")
    args = parser.parse_args()
    print("S19A join:", "tag and onset (post hoc)" if args.tag_join else "REC and onset")
    pairs, rows = collect(args.root, args.details, args.tag_join)
    if args.details:
        print("pair date A B gap own incoming lead win")
    scores = timing(pairs, args.details)
    print("date means main lead no_heading long: %.6f %.6f %.6f %.6f" %
          tuple(np.nanmean(list(scores.values()), axis=0)))
    for omit in scores:
        print("without", omit, "%.6f" % np.mean([s[0] for d, s in scores.items() if d != omit]))
    forecast(rows, args.details)
    largest = Counter(r.day for r in rows if r.b).most_common(1)[0][0]
    print("refit without", largest)
    forecast([r for r in rows if r.day != largest], False)
    if not args.tag_join:
        wearer_check(args.root, scores, rows)


if __name__ == "__main__":
    main()
