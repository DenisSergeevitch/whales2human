"""T-1262 cross-tag audit from S19A. Optionally compare the scorer's saved stdout."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, groupby, pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np


class Mark(NamedTuple):
    row: int
    start: D
    end: D
    role: int
    gaps: tuple


class Case(NamedTuple):
    day: str
    tag: str
    rec: str
    p: Mark
    q: Mark
    a: Mark
    x: Mark
    b: Mark | None


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def segments(path):
    ext = Path(__file__).resolve().parent / "galapagos-ocean/extensions/dominica"
    data = read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    tags = read(ext / "deployments.csv",
                "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    context = read(ext / "retag_context.csv",
                   "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    dates = {r["tag"]: r["date"] for r in tags}
    screen = {int(r["row"]): r for r in context}
    if len(dates) != len(tags) or len(screen) != len(context) or len(data) != len(screen):
        raise ValueError("Nonunique or incomplete input keys")
    marks = sorted((r["Tag"], r["REC"], D(r["TsTo"]), i, r) for i, r in enumerate(data, 2))
    starts = Counter(m[:3] for m in marks)
    for (tag, rec), group in groupby(marks, key=lambda m: m[:2]):
        run = []
        for _, _, t, i, r in group:
            c = screen[i]
            if tag != c["tag"] or tag not in dates or (r["Whale"] == "1") != (r["Focal"] == "1.0"):
                raise ValueError(f"Join or focal role mismatch at row {i}")
            n = int(r["nClicks"])
            gaps = tuple(D(r[f"ICI{k}"] or 0) for k in range(1, n)) if 2 <= n <= 41 else ()
            ok = (starts[tag, rec, t] == 1 and r["Focal"] in {"0.0", "1.0"}
                  and c["motion"] == "ok" and c["dual_credit"] == "0" and min(gaps, default=0) > 0
                  and abs(sum(gaps) - D(r["Duration"])) <= D(".0001"))
            if run and (not ok or t - run[-1].start > 10):
                yield dates[tag], tag, rec, run
                run = []
            if ok:
                run.append(Mark(i, t, t + sum(gaps), int(r["Whale"]), gaps))
        if run:
            yield dates[tag], tag, rec, run


def rebuild(path):
    for date, tag, rec, run in segments(path):
        for j in range(len(run) - 3):
            four = run[j:j+4]
            if any(u.end > v.start for u, v in pairwise(four)):
                continue
            p, q, a, x = four
            b = next((z for z in reversed(run[:j+2]) if z.role != a.role), None)
            yield Case(date, tag, rec, p, q, a, x, b if b and b.end <= a.start else None)


def retain(cases, descending):
    """Build a symmetric graph, then let each retained tag block its neighbors."""
    candidates, by_tag, neighbors = defaultdict(list), defaultdict(list), defaultdict(set)
    for w in cases:
        candidates[w.day, len(w.x.gaps)].append(w)
        by_tag[w.tag].append(w.x.row)
    for group in candidates.values():
        for u, v in combinations(group, 2):
            if u.tag != v.tag and max(abs(a - b) for a, b in zip(u.x.gaps, v.x.gaps)) < D(".002"):
                neighbors[u.x.row].add(v.x.row)
                neighbors[v.x.row].add(u.x.row)
    blocked = set()
    for tag in sorted(by_tag, reverse=descending):
        for row in by_tag[tag]:
            if row not in blocked:
                blocked.update(neighbors[row])
    return [w for w in cases if w.x.row not in blocked]


def design(w, advance):
    p, q, a, x, b = w.p, w.q, w.a, w.x, w.b
    at = a.end + D(".25") if advance else x.start
    y = x.role == b.role if advance else x.role != a.role
    repeat = q.role == a.role
    timing = [math.log(a.gaps[-1]), math.log1p(a.start - q.end)]
    main = [repeat, p.role == q.role == a.role, len({p.role, q.role, a.role}),
            a.role == 1, len(a.gaps) + 1, math.log(a.end - a.start)]
    if not advance:
        timing.append(math.log1p(at - a.end))
        main.append(math.exp(a.end - at))
    main += [1, b.role == 1, math.log1p(at - b.end), math.exp(b.end - at)] if b else [0] * 4
    return y, main + timing, timing


def errors(x, y, day):
    """Fit ridge as least squares on weighted observations and penalty rows."""
    dates, counts = np.unique(day, return_counts=True)
    penalty = np.eye(x.shape[1] + 1)[1:] * math.sqrt(.05)
    loss = np.empty(len(y))
    for held in dates:
        train = day != held
        weight = 1 / (counts[day[train]] * (len(dates) - 1))
        centered = x - np.average(x[train], axis=0, weights=weight)
        sd = np.sqrt(np.average(centered[train] ** 2, axis=0, weights=weight))
        sd[sd <= 1e-10] = 1
        z = np.column_stack((np.ones(len(y)), centered / sd))
        matrix = np.vstack((z[train] * np.sqrt(weight[:, None]), penalty))
        target = np.r_[y[train] * np.sqrt(weight), np.zeros(len(penalty))]
        beta = np.linalg.lstsq(matrix, target, rcond=None)[0]
        loss[~train] = (np.clip(z[~train] @ beta, 0, 1) - y[~train]) ** 2
    return loss


def calculate(name, cases, advance):
    y, main, timing = (np.asarray(column, float) for column in zip(*(design(w, advance) for w in cases)))
    dates, day, n = np.unique([w.day for w in cases], return_inverse=True, return_counts=True)
    repeat = main[:, 0]
    extra = np.column_stack((main, timing * repeat[:, None]))

    def daily(x):
        return np.bincount(day, weights=errors(x, y, day)) / n

    base, added = daily(main), daily(extra)
    gain = base - added
    yield name, (len(y), int(y.sum()), int(repeat.sum()), len(n), base.mean(), added.mean(),
                 gain.mean(), sum(gain > 0), np.average(gain, weights=n))
    dup = daily(np.column_stack((main, timing)))
    yield f"diagnostic {name}", (dup.mean(), (base - dup).mean(), sum(dup < base))
    omitted = []
    for i, date in enumerate(dates):
        keep = day != i
        _, reduced, counts = np.unique(day[keep], return_inverse=True, return_counts=True)
        delta = errors(main[keep], y[keep], reduced) - errors(extra[keep], y[keep], reduced)
        omitted.append(np.mean(np.bincount(reduced, weights=delta) / counts))
        yield f"day {name} {date}", (n[i], int(y[~keep].sum()), base[i], added[i], gain[i], omitted[-1])

    # Shift the multiplier right. The observed repeat main effect stays fixed.
    groups = defaultdict(list)
    for i, w in enumerate(cases):
        groups[w.tag, w.rec].append(i)
    varying = [idx for _, idx in sorted(groups.items()) if len(set(repeat[idx])) > 1]
    rng = random.Random(1246)
    shifts = []
    for _ in range(199):
        moved = repeat.copy()
        for idx in varying:
            k = rng.randrange(len(idx))
            moved[idx] = repeat[idx[-k:] + idx[:-k]]
        shifts.append((base - daily(np.column_stack((main, timing * moved[:, None])))).mean())
    tail = sum(s >= gain.mean() for s in shifts)
    yield f"shift_gains {name}", shifts
    yield f"rotate {name}", (len(groups), len(varying), sum(map(len, varying)), np.mean(shifts),
                             f"{1 + tail}/200")
    print(f"{name} {int(y.sum())}/{len(y)} losses {base.mean():.8f} {added.mean():.8f} "
          f"gain {gain.mean():+.8f} wins {sum(gain > 0)}/{len(n)} min_omit {min(omitted):+.7f} "
          f"shifts_ge {tail}/{len(shifts)}")


def compare(lines, key, values):
    """Compare counts and fractions exactly, allowing half a printed unit plus solver noise."""
    matches = [line for line in lines if line.startswith(key + " ")]
    if len(matches) != 1:
        raise ValueError(f"Expected one result for {key}, found {len(matches)}")
    fields = [s for s in matches[0][len(key):].split() if not s[0].isalpha()]
    tolerance = 5.01e-8 if key.startswith("day ") else 5.01e-9
    for i, (actual, expected) in enumerate(zip(fields, values, strict=True), 1):
        if isinstance(expected, (float, np.floating)):
            ok = math.isclose(float(actual), expected, rel_tol=0, abs_tol=tolerance)
        else:
            ok = actual == str(expected)
        if not ok:
            raise ValueError(f"{key} value {i} printed {actual}, independently calculated {expected}")


def main(path, report):
    lines = report.read_text(encoding="utf-8").splitlines() if report else None
    if lines is not None and not any(line.startswith("shift_gains ") for line in lines):
        raise ValueError("Regenerate the report with role_recovery_views.py --shifts")
    all_cases = list(rebuild(path))
    later = [w for w in all_cases if w.b and w.x.start - w.a.end > D(".25")]
    if (len(all_cases), sum(w.x.role != w.a.role for w in all_cases),
            len(later), sum(w.x.role == w.b.role for w in later)) != (970, 401, 714, 298):
        raise ValueError("Original #1262 samples differ")
    eligible = {w.x.row for w in later}
    checks = Counter()
    for order in ("first", "last"):
        retained = retain(all_cases, order == "last")
        for task, cases in (("arrival", retained),
                            ("advance", [w for w in retained if w.x.row in eligible]),
                            ("advance_only", retain(later, order == "last"))):
            for key, values in calculate(f"{order}_{task}", cases, task != "arrival"):
                if lines is not None:
                    compare(lines, key, values)
                    checks[key.split()[0]] += len(values) if key.startswith("shift_gains ") else 1
    if lines is not None:
        print(f"Matched {checks['rotate']} comparisons and shift summaries, "
              f"{checks['diagnostic']} duplicate timing controls, {checks['day']} daily scores "
              f"and omission refits, and {checks['shift_gains']} individual shift gains.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("report", type=Path, nargs="?", help="saved stdout of role_recovery_views.py with --shifts")
    args = parser.parse_args()
    main(args.retagged, args.report)
