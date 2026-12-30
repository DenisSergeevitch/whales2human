"""Retrospective magnitude audit. See scatter-plan.md. No live forecasts."""

import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from itertools import product
from math import log
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "foreign-click" / "entry.py"
LINKS = HERE.parents[1] / "tools" / "coda-pairs.csv"


def sources():
    for path, sha in [
        (PARENT, "2706378faddfd378222d674325a42c4e5ad4792a1d4f3e7278cd8c25da4e579b"),
        (LINKS, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"),
    ]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError("version mismatch: " + path.name)
    with LINKS.open(encoding="utf8", newline="") as fh:
        excluded = {
            int(row[x]) - 2
            for row in csv.DictReader(fh)
            if row["table"] == "S19A"
            for x in ("line", "other_line")
        }
    return runpy.run_path(str(PARENT)), excluded


def flank(x, donor):
    """Absolute B and placebo misses and two fixed-sample calibration changes."""
    out = []
    for i, y in enumerate(donor):
        ref = median(donor[:i] + donor[i + 1 :])
        u = 100 * (y - ref)
        extra = [(abs(u + s) + abs(u - s)) / 2 - abs(u) for s in (5, 10)]
        out.append((100 * abs(x - ref), abs(u), *extra))
    return tuple(map(mean, zip(*out, strict=True)))


def metrics(b, q):
    before, after = [flank(b[i], [row[i] for row in q]) for i in (0, 1)]
    delta = (after[0] - after[1]) - (before[0] - before[1])
    return (*before[:2], *after[:2], delta, *after[2:])


def candidate(d, post, tail, dates, omits, secondary):
    return (
        min(d) >= 2
        and min(post) > 0
        and tail <= 0.05
        and dates >= 7
        and min(omits) > 0
        and min(secondary) > 0
    )


def sample(m, calls, tags, mode, bad):
    cases, quiet, _ = m["split"](calls)
    dropped = Counter()
    by = defaultdict(list)
    for c in calls:
        by[c.group].append(c)
    if mode == "restricted" and tags:
        quiet = [q for q in quiet if q.row not in bad]
    pool = defaultdict(list)
    for q in quiet:
        pool[q.day, len(q.gaps)].append((q.row, tuple(map(log, q.gaps))))
    accepted = []
    for b, k, a in cases:
        if mode == "restricted":
            if tags and (b.row in bad or a.row in bad):
                dropped["linked"] += 1
                continue
            if (
                not tags
                and sum(
                    o is not b
                    and o.marks[0] <= b.marks[-1] + 0.25
                    and o.marks[-1] >= b.marks[0] - 0.25
                    for o in by[b.group]
                )
                != 1
            ):
                dropped["multiple"] += 1
                continue
        x = tuple(map(log, b.gaps))
        match = [j for j in range(len(x)) if j not in (k - 1, k + 1)]
        distances = sorted(
            (mean(abs(x[j] - v[j]) for j in match), i, v)
            for i, v in pool[b.day, len(x)]
        )
        donors = [(i, v) for d, i, v in distances[:8] if d <= 0.15]
        if len(donors) < 3:
            dropped["donors"] += 1
            continue
        sides = (x[k - 1], x[k + 1])
        q = [(v[k - 1], v[k + 1]) for _, v in donors]
        diff = tuple(sides[j] - median(v[j] for v in q) for j in (0, 1))
        if mode != "untrimmed" and max(map(abs, diff)) > 0.4:
            dropped["trim"] += 1
            continue
        # The parent returns (after, before); our vectors are chronological.
        if mode == "primary" and diff[::-1] != m["change"](b, k, quiet):
            raise ValueError("parent residual mismatch")
        accepted.append(
            (
                b.day,
                b.row,
                a.row,
                k + 1,
                [i for i, _ in donors],
                100 * (diff[1] - diff[0]),
                metrics(sides, q),
            )
        )
    if len(cases) != len(accepted) + sum(dropped.values()):
        raise ValueError("attrition")
    return accepted, len(cases), dropped


def avg(rows):
    return tuple(map(mean, zip(*rows, strict=True)))


def ref(ds):
    observed = abs(mean(ds))
    n = sum(
        abs(mean(x * y for x, y in zip(ds, sign, strict=True))) >= observed - 1e-10
        for sign in product((-1, 1), repeat=len(ds))
    )
    return n / 2 ** len(ds)


def out(row):
    return " ".join(f"{x:+.6f}" for x in row)


def report(m, label, tags, mode, result, detail):
    rows, n, dropped = result
    groups = defaultdict(list)
    use = Counter()
    for d, b, a, k, donors, signed, scores in rows:
        groups[d].append(scores)
        use.update(donors)
        if detail:
            print(
                "detail",
                d,
                "B A (reader indices)",
                b,
                a,
                "k",
                k,
                "donors",
                donors,
                "signed",
                signed,
                "metrics",
                out(scores),
            )
    print(
        label,
        mode,
        "cases",
        n,
        "dropped",
        dict(sorted(dropped.items())),
        "used",
        len(rows),
        "donors uses/unique/max",
        sum(use.values()),
        len(use),
        max(use.values()),
    )
    if mode == "primary":
        signed = m["total"]([(r[0], r[5]) for r in rows])
        if (len(rows), round(signed, 2)) != ((78, 0.71) if tags else (291, 1.23)):
            raise ValueError("parent not reproduced")
        print("parent signed", f"{signed:+.6f}")
    group_mean = {d: avg(data) for d, data in sorted(groups.items())}

    def combined(omit=None):
        if tags:
            return avg([g for d, g in group_mean.items() if d != omit])
        return avg([r[-1] for r in rows if r[0] != omit])

    values = combined()
    tail = ref([g[4] for g in group_mean.values()]) if tags else None
    omit = {d: combined(d)[4] for d in group_mean}
    print("columns: B-before Q-before B-after Q-after D cal5 cal10")
    print("overall", out(values), "tag sign tail", tail if tags else "not applicable")
    print(
        "excess before/after",
        out((values[0] - values[1], values[2] - values[3])),
        "min/max omitted D",
        out((min(omit.values()), max(omit.values()))),
    )
    if mode == "primary":
        for d, v in group_mean.items():
            print(d, len(groups[d]), out(v), "omit D", f"{omit[d]:+.6f}")
        q = min(rows, key=lambda r: (r[-1][4], r[1]))
        print(
            "minimum D: unit, B and A (zero-based reader indices), k:",
            *q[:4],
            out(q[-1]),
        )
    return values[4], values[2] - values[3], tail, len(groups), min(omit.values())


def main(tag, birth, detail=False):
    m, bad = sources()
    results = []
    controls = []
    for label, calls in m["panels"](tag, birth).items():
        tags = label.startswith("tags")
        for mode in ("primary", "untrimmed", "restricted"):
            r = report(m, label, tags, mode, sample(m, calls, tags, mode, bad), detail)
            if mode == "primary":
                results.append(r)
            else:
                controls.append(r[0])
    yes = candidate(
        [r[0] for r in results],
        [r[1] for r in results],
        results[0][2],
        results[0][3],
        [r[4] for r in results],
        controls,
    )
    print(
        "DESCRIPTIVE LEAD"
        if yes
        else "NO LEAD: extra error did not pass all conditions"
    )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--detail" in sys.argv[3:])
