"""One unavailable equality bit, keeping every other answer."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
family = runpy.run_path(str(HERE.parent/'caller-checks/families.py'))


def audit(ends, masks):
    direct, _, edges = family['edges'](ends)
    vulnerable = set()
    affected = set()
    maximum = 0
    for i, edge in enumerate(edges):
        bit = 1 << i
        for m in masks:
            if m & bit or (m | bit) not in masks:
                continue
            x, y = [family['outcome'](v, ends, edges) for v in (m, m | bit)]
            diff = {j for j, a, b in zip(ends, x, y) if a != b}
            # Each changed direct bit affects its own W only, regardless
            # of the other bits. A UV-only comparison cannot enter d.
            assert diff == ({edge[1]} if edge in direct else set())
            if diff:
                vulnerable.add(edge)
                affected.update(diff)
                maximum = max(maximum, len(diff))
            break
    return Counter(edges=len(edges), direct=len(direct), outcomes=len(ends),
                   vulnerable=len(vulnerable), union=len(affected)), maximum


def summarize(E, scope, days):
    totals = Counter()
    for counts, _ in days:
        totals.update(counts)
    return dict(E=E, scope=scope, **totals, maximum=max(v for _, v in days))


def evaluate(folder):
    blocks = family['blocks'](folder, HERE.parent/'turn-consensus/windows.py')
    for E in range(3):
        by_day = defaultdict(list)
        for day, _, a, b, ends in blocks:
            if not ends:
                continue
            _, alternatives = family['costs'](a, b, ends, E)
            for group, masks in family['panels'](ends, alternatives, E):
                by_day[day].append(audit(group, masks))
        all_days = [p for values in by_day.values() for p in values]
        pooled = summarize(E, 'all', all_days)
        assert pooled['outcomes'] == 116 and pooled['direct'] == 232
        yield pooled
        for day in sorted(by_day):
            yield summarize(E, day, by_day[day])
            yield summarize(E, 'omit-'+day, [p for d, v in by_day.items() if d != day for p in v])


if __name__ == '__main__':
    rows = list(evaluate(Path(sys.argv[1])))
    with (HERE/'edge.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
