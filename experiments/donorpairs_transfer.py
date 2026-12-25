"""Within-archive S02 transfer to dates outside the target and matched donor dates."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from functools import lru_cache
from math import comb, fsum, log2
from pathlib import Path
import argparse
import csv

import numpy as np


def load(path):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("unexpected S02")
    groups = defaultdict(list)
    counts, keys = Counter(), set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, r in enumerate(csv.DictReader(source), 2):
            counts["rows"] += 1
            try:
                d = date.fromisoformat(r["date"])
            except ValueError:
                counts["invalid date"] += 1
                continue
            key = d, r["grpvar"], r["coda_number"]
            if key in keys:
                raise ValueError(f"duplicate on {line}")
            keys.add(key)
            if r["clan_name"] in ("", "#N/A") or r["loc"] in ("", "#N/A"):
                counts["missing labels"] += 1
                continue
            gaps = [Decimal(r[f"ICI{i}"] or "0") for i in range(1, 5)]
            if int(r["nclicks"]) < 5 or min(gaps) <= 0:
                counts["short"] += 1
                continue
            shape = 0
            for a, b in zip(gaps, gaps[1:]):
                shape = shape*3 + (0 if 10*b < 9*a else 2 if 10*b > 11*a else 1)
            groups[r["loc"], r["clan_name"], d.year].append((line, d, r["coda_type"], shape))
    eligible = {k: rows for k, rows in groups.items() if len(rows) >= 20}
    print(dict(counts), "small cells/rows", len(groups)-len(eligible),
          sum(len(v) for v in groups.values() if len(v) < 20))
    print("eligible cells/rows", len(eligible), sum(map(len, eligible.values())))
    return groups, eligible


@lru_cache(None)
def loss(n, h, k):
    denom = comb(n, k)
    return fsum(comb(h, j)*comb(n-h, k-j)/denom * log2((k+13.5)/(j+.5))
                for j in range(max(0, k+h-n), min(h, k)+1))


def previous(cells):
    """Rebuild #680 pools and sampled dates. Retain only original #690 donor blocks."""
    rng = np.random.default_rng(3215)
    reference = [set(), set(), set()]
    used = [set(), set(), set()]
    target_dates, blocks = set(), set()
    for a, c, y in sorted(cells):
        pools = [[], [], []]
        for (b, v, t), values in sorted(cells.items()):
            if t >= y:
                continue
            pools[2].extend(values)
            if b != a and v == c:
                pools[0].extend(values)
            if b == a and v != c:
                pools[1].extend(values)
        n = min(200, len(pools[0]), len(pools[1]))
        if not n:
            continue
        target_dates.update(row[1] for row in cells[a, c, y])
        for i, rows in enumerate(pools):
            reference[i].update(r[0] for r in rows)
            # The seeded choice among row numbers follows the same index
            # sequence as #680's choice among shapes in that same order.
            nums = np.array([r[0] for r in rows])
            for _ in range(200):
                used[i].update(map(int, rng.choice(nums, n, replace=False)))
        for b, v, t in cells:
            if b != a and t < y and v == c and any(
                h == b and u != c and w == t for h, u, w in cells
            ):
                blocks.add((b, t))
    donor_dates = {r[1] for (b, v, t), rows in cells.items() if (b, t) in blocks for r in rows}
    print("#680 target dates, #690 blocks, donor dates, common", len(target_dates), len(blocks),
          len(donor_dates), len(target_dates & donor_dates))
    return target_dates | donor_dates, blocks, reference, used


def panels(all_cells, cells, banned, blocks):
    typed = {}
    for key, rows in all_cells.items():
        a, c, y = key
        # Reproduce the support bound before imposing a target cell floor.
        if not any(b != a and t < y and (b, c, t) in cells for b, t in blocks):
            continue
        typed[key] = [r for r in rows if r[1] not in banned and r[2] not in ("", "#N/A")]
    targets = {k: v for k, v in typed.items() if len(v) >= 20}
    for name, table in (("possible", typed), ("size floor", targets)):
        print(name, "calls dates cells", sum(map(len, table.values())),
              len({r[1] for rows in table.values() for r in rows}), sum(map(bool, table.values())))
    totals, bytype = defaultdict(Counter), defaultdict(Counter)
    for (b, z, t), calls in cells.items():
        if (b, t) not in blocks:
            continue
        for i, d, name, shape in calls:
            if name in ("", "#N/A"):
                continue
            totals[b, z, t][shape] += 1
            bytype[b, z, t, name][shape] += 1
    records = []
    for (a, c, y), rows in sorted(targets.items()):
        for label in sorted({r[2] for r in rows}):
            hist = defaultdict(dict)
            for (b, z, t), count in totals.items():
                if b != a and t < y:
                    kept = count-bytype[b, z, t, label]
                    if kept.total() >= 20:
                        hist[b, t][z] = kept
            tables = {}
            for key, pool in hist.items():
                if c not in pool or len(pool) < 2:
                    continue
                same = pool[c]
                other = sum([v for z, v in pool.items() if z != c], Counter())
                k = min(200, same.total(), other.total())
                tables[key] = other, same, other+same, k
            if not tables:
                continue
            for i, d, tag, x in rows:
                if tag == label:
                    scores = {b: [loss(h.total(), h[x], k) for h in (first, second, union)]
                              for b, (first, second, union, k) in tables.items()}
                    records.append((d, a, c, label, scores, i))
    return records



def evaluate(records, skip_clan=None, skip_block=None):
    days = defaultdict(list)
    wins = []
    for d, a, c, label, by_block, i in records:
        if c == skip_clan:
            continue
        scores = [s for k, s in by_block.items() if k != skip_block]
        if scores:
            mean = np.mean(scores, axis=0)
            wins.append((mean[0]-mean[1], i, d, *mean))
            days[d].append(mean)
    if not days:
        print("no remaining observations", skip_clan, skip_block)
        return
    stats = np.array([np.mean(days[d], axis=0) for d in sorted(days)])
    gain = stats[:, 0]-stats[:, 1]
    if skip_clan or skip_block:
        print("omission", skip_clan or skip_block, len(wins), len(days), gain.mean())
        return
    for d, scores in zip(sorted(days), stats):
        print(d, len(days[d]), *np.round(scores, 6))
    print("worst best", min(wins), max(wins))
    print("calls days other same union", len(wins), len(days), *stats.mean(axis=0))
    print("gain against other, union", gain.mean(), (stats[:, 2]-stats[:, 1]).mean())
    print("day wins", sum(gain > 1e-12))
    if len(days) >= 2:
        omissions = (gain.sum()-gain)/(len(gain)-1)
        boot = np.random.default_rng(34690).choice(gain, size=(10000, len(gain))).mean(axis=1)
        print("date omissions", min(omissions), max(omissions), "95%", np.quantile(boot, [.025, .975]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    all_cells, cells = load(args.source)
    banned, blocks, reference, used = previous(cells)
    records = panels(all_cells, cells, banned, blocks)
    dates = {r[0] for r in records}
    numbers = {r[-1] for r in records}
    if banned & dates:
        raise ValueError("date reuse")
    for name, arms in (("pool", reference), ("sampled", used)):
        for arm, nums in zip(("clan", "local", "pooled", "any"), [*arms, set.union(*arms)]):
            prior = {d for rows in cells.values() for i, d, t, x in rows if i in nums}
            print("#680", name, arm, "shared dates, calls", len(prior & dates), len(numbers & nums))
    clans = sorted({r[2] for r in records})
    matched = sorted({k for row in records for k in row[4]})
    print("clans", clans, "areas", sorted({r[1] for r in records}),
          "types", len({r[3] for r in records}), "blocks", matched)
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("date line area year other same union".split())
        for d, a, c, label, scores, i in records:
            for key, v in sorted(scores.items()):
                out.writerow([d, i, *key, *v])
    evaluate(records)
    # Additional diagnostic only. Resample whole target area-years,
    # keeping equal date weights within each bootstrap sample.
    by_area = defaultdict(lambda: defaultdict(list))
    for day, area, c, label, by_block, i in records:
        by_area[area, day.year][day].append(np.mean([v[0]-v[1] for v in by_block.values()]))
    if len(by_area) > 1 and sum(map(len, by_area.values())) == len(dates):
        groups = [list(map(np.mean, by_area[k].values())) for k in sorted(by_area)]
        sums = np.array(list(map(sum, groups)))
        counts = np.array(list(map(len, groups)))
        draws = np.random.default_rng(34691).integers(len(groups), size=(10000, len(groups)))
        means = sums[draws].sum(axis=1)/counts[draws].sum(axis=1)
        print("post hoc area-year clusters, 95%", len(groups), np.quantile(means, [.025, .975]))
    for c in clans:
        evaluate(records, skip_clan=c)
    for b in matched:
        evaluate(records, skip_block=b)


if __name__ == "__main__":
    main()
