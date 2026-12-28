"""Both-side deletion gate on the synthetic first-bout training shifts of #3327."""
import csv
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path
import runpy
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def panel(root, api):
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d/'S19A').symlink_to(root/'S19A', target_is_directory=True)
        (d/'pairs.csv').symlink_to(root/'coda-pairs-62225543.csv')
        start, bout = next(api['views']['prepare'](d))
    records = api['models']['evaluate'](bout)[1]
    assert start == 2092 and len(records) == 22
    tests = []
    for row, current, _, n in records[-15:]:
        history = {s.a: s.values() for s in bout if s.values() is not None
                   and api['models']['earlier'](s.end, row.start)}
        assert len(history) == n
        tests.append((row.a, current, history))
    sites = sorted(tests[0][2])
    assert len(sites) == 18 and [t[0] for t in tests] == list(range(2103, 2118))
    assert all(set(sites) <= history.keys() for _, _, history in tests)
    return tests, sites


def run(root, helper):
    api = runpy.run_path(str(helper))
    tests, sites = panel(root, api)
    boundary = lru_cache(maxsize=32768)(api['boundary'])

    @lru_cache(None)
    def score(x, value):
        cut = boundary(x)
        assert cut is not None
        high = value > cut
        for k in (1, 2):
            for omit in combinations(range(len(x)), k):
                fitted = boundary(tuple(v for j, v in enumerate(x) if j not in omit))
                if fitted is None or (value > fitted) != high:
                    return high, False
        return high, True

    def trial(edit):
        rows = []
        for _, (a, b), history in tests:
            x = tuple(sorted(v[0] for v in history.values()))
            y = tuple(sorted(v[1]+edit.get(i, 0) for i,v in history.items()))
            ha, sa = score(x, a)
            hb, sb = score(y, b)
            rows.append((ha, hb, sa, sb))
        return rows

    arms = dict(clean=[{}], single371=[{i:371} for i in sites],
                single555=[{i:555} for i in sites],
                double=[{i:371, j:555} for i,j in permutations(sites, 2)])
    clean = trial({})
    for name, edits in arms.items():
        trials = [trial(e) for e in edits]
        rows = [r for t in trials for r in t]
        assert all(a and b == (name != 'double') for a,b,_,_ in rows)
        coverage = [sum(sa and sb for _,_,sa,sb in t) for t in trials]
        false_rejects = sum((a,b)==c[:2] and a==b and not (sa and sb)
                            for t in trials for (a,b,sa,sb),c in zip(t,clean))
        yield dict(arm=name, placements=len(edits), decisions=len(rows),
                   errors=sum(a!=b for a,b,_,_ in rows),
                   high_a=sum(r[0] for r in rows), high_b=sum(r[1] for r in rows),
                   stable_a=sum(r[2] for r in rows), stable_b=sum(r[3] for r in rows),
                   accepted=sum(coverage), residual=sum(a!=b and sa and sb for a,b,sa,sb in rows),
                   false_rejects=false_rejects, minimum=min(coverage), maximum=max(coverage),
                   empty=coverage.count(0))


if __name__ == '__main__':
    rows = list(run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]) if len(sys.argv)>2
                    else HERE/'id_rankhold.py'))
    with (HERE/'id-rankstress.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
