"""Compare yearly profiles within a social unit. See run.py."""

from collections import Counter, defaultdict
from math import fsum, sqrt
from statistics import mean


def profile(days, selected):
    p = Counter()
    for d in sorted(selected):
        n = len(selected) * sum(days[d].values())
        p.update({k: v / n for k, v in days[d].items()})
    return p


def h(p, q):
    return sqrt(fsum((sqrt(p[k]) - sqrt(q[k])) ** 2 for k in sorted(p.keys() | q.keys())) / 2)


def compare(
    cells,
    start=2,
    stop=None,
    shared=0,
    minimum=1,
    drop_id=None,
    drop_day=None,
    drop_unit=None,
    metric=h,
):
    """Average over peers, then year pairs within ID, then IDs. Positive favors self."""
    years = defaultdict(dict)
    for (g, i, d), types in cells.items():
        if i != drop_id and d != drop_day and g != drop_unit:
            years[g, i, d.year][d] = types
    years = {k: v for k, v in years.items() if len(v) >= minimum}
    by_id = defaultdict(list)
    used = set()
    elapsed = []
    breakdown = []
    first = min(year for _, _, year in years)
    for (g, i, t), late in years.items():
        for s in range(first if stop is None else t - stop, t - start + 1):
            own = years.get((g, i, s))
            if not own:
                continue
            pairs = []
            for (unit, j, y), peer in years.items():
                if unit != g or y != s or i == j:
                    continue
                a, b, c = own.keys(), peer.keys(), late.keys()
                # Align peer-specific early dates, optionally late sampling dates too.
                if shared:
                    a = b = a & b
                if shared == 2:
                    c = c & years.get((g, j, t), {}).keys()
                if not a or not c:
                    continue
                elapsed.append((min(c) - max(a)).days)
                target = profile(late, c)
                pairs.append((metric(target, profile(own, a)), metric(target, profile(peer, b))))
                used.update((g, i, d) for d in a | c)
                used.update((g, j, d) for d in b)
            if pairs:
                by_id[g, i].append(tuple(map(mean, zip(*pairs))))
                if not shared:
                    own_h, mean_peer = by_id[g, i][-1]
                    closest = min(v for _, v in pairs)
                    rank = (
                        "win"
                        if own_h < closest - 1e-12
                        else "tie"
                        if abs(own_h - closest) <= 1e-12
                        else "miss"
                    )
                    breakdown.append((g, i, s, t, own_h, mean_peer, closest, rank))
    values = {k: tuple(map(mean, zip(*v))) for k, v in by_id.items()}
    contrast = {k: b - a for k, (a, b) in values.items()}
    own, other = map(mean, zip(*values.values()))
    stats = dict(
        animals=len(values),
        by_unit={g: sum(k == g for k, _ in values) for g in sorted({k for k, _ in values})},
        by_animal={f"{g}/{i}": contrast[g, i] for g, i in sorted(contrast)},
        year_pairs=sum(map(len, by_id.values())),
        minimum_days_apart=min(elapsed),
        own=own,
        other=other,
        advantage=mean(contrast.values()),
        positive=sum(x > 1e-12 for x in contrast.values()),
    )
    if (
        start == 2
        and stop is None
        and not shared
        and minimum == 1
        and drop_id is None
        and drop_day is None
        and drop_unit is None
    ):
        stats["pair_results"] = sorted(breakdown)
        stats["closest"] = dict(Counter(v[-1] for v in breakdown))
        stats["dates"] = sorted({str(k[2]) for k in used})
    return stats, contrast, used


def coverage(cells, used):
    return dict(
        codas=sum(sum(cells[k].values()) for k in used),
        days=len({d for g, i, d in used}),
        all_ids=len({i for g, i, d in used}),
    )


def partition(cells, lengths):
    """Split squared Hellinger distances; the primary comparison is unsquared."""
    counts = {}
    for k, types in cells.items():
        counts[k] = Counter()
        for t, n in types.items():
            counts[k][lengths[t]] += n

    def squared(p, q):
        return h(p, q) ** 2

    full, count = [compare(data, metric=squared)[1] for data in (cells, counts)]
    remainder = {g + "/" + i: full[g, i] - count[g, i] for g, i in sorted(full)}
    return dict(
        full=mean(full.values()),
        count=mean(count.values()),
        within=mean(remainder.values()),
        by_id=remainder,
        by_unit={
            g: mean(v for k, v in remainder.items() if k.startswith(g + "/"))
            for g in sorted({k[0] for k in full})
        },
    )


def run(cells, lengths):
    long, a, used = compare(cells)
    short, b, adjacent = compare(cells, 1, 1)
    common = sorted(a.keys() & b.keys())
    delta = [a[i] - b[i] for i in common]
    checks = {}
    for key, index in (("drop_id", 1), ("drop_day", 2)):
        runs = [compare(cells, **{key: x})[0] for x in sorted({k[index] for k in used})]
        checks[key] = dict(repeats=len(runs))
        for field in ("advantage", "animals", "positive"):
            v = [r[field] for r in runs]
            checks[key][field] = [min(v), max(v)]
    by_gap = {}
    for gap in (2, 3, 4, 5):
        by_gap[gap] = compare(cells, gap, gap)[0]
    older, _, used3 = compare(cells, 3)
    return dict(
        squared=partition(cells, lengths),
        long=long | coverage(cells, used),
        short=short | coverage(cells, adjacent),
        same_animals=dict(
            animals=len(common),
            long=mean(a[i] for i in common),
            short=mean(b[i] for i in common),
            change=mean(delta),
            positive_change=sum(v > 1e-12 for v in delta),
        ),
        same_early_days=compare(cells, shared=1)[0],
        same_days_both_years=compare(cells, shared=2)[0],
        min_two_dates=compare(cells, minimum=2)[0],
        at_least_three=older | coverage(cells, used3),
        drop_unit={g: compare(cells, drop_unit=g)[0] for g in sorted({k[0] for k in used})},
        by_gap=by_gap,
        **checks,
    )
