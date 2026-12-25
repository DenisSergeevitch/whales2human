"""Forward forecasts over the release screened by cohort.py. Run without -O."""
import math
import json
import random
import sys
from collections import Counter, defaultdict
from itertools import groupby, pairwise, product
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cohort
from screen import S, write

MODELS = 'ABDRGPM'
DIFFS = ('AB', 'DB', 'RB', 'GP', 'MP')
SEED = 211226


def arrange(runs, historical):
    """All views of the test date are withheld. Within-run shuffling leaves A fixed."""
    past = defaultdict(Counter, {w: c.copy() for w, c in historical.items()})
    priors, blocks, inventory = {}, [], []
    for day, daily in groupby(runs, lambda run: run[0].day):
        today = list(daily)
        for tag, subset in groupby(today, lambda run: run[0].tag):
            batch = list(subset)
            m = batch[0][0]
            if past[m.who]:
                priors[day, m.who] = past[m.who].copy()
            k = [run for run in batch if len(run) > 1]
            blocks.extend(k)
            edges = sum(len(r)-1 for r in k)
            inventory.append(dict(date=day, tag=tag, wearer=m.name, calls=sum(map(len, batch)),
                                  clicks=sum(v.n for r in batch for v in r), turns=len(k),
                                  singles=len(batch)-len(k), edges=edges,
                                  changed=sum(a.kind != b.kind for r in k for a,b in pairwise(r)),
                                  prior=past[m.who].total(), history=historical.get(m.who, Counter()).total(),
                                  targets=edges if past[m.who] else 0))
        for run in today:
            past[run[0].who].update(m.kind for m in run)
    return priors, blocks, inventory


def events(blocks, sequences):
    result = []
    for r, seq in zip(blocks, sequences, strict=True):
        for i, (a, b) in enumerate(pairwise(r)):
            gap = b.t - a.end
            result.append((a, b, seq[i], seq[i+1], int(gap > S)+int(gap > 2*S), int(i > 0)))
    return result


def probs(prior, tables, x, k):
    """B, D and R use the same set of earlier edges. P never reuses G as its prior."""
    d, t, g, p, equal = tables
    nd, nt, ng, np = (v.total() for v in (d,t,g,p))
    denom = prior.total() + k/2
    old_mass = (prior[x] + .5) / denom
    repeat = (equal + .5) / (nd + 1)

    def predict(y):
        a = (prior[y] + .5) / denom
        b = (t[y] + 4*a) / (nt + 4)
        dest = (d[y] + 4*a) / (nd + 4)
        r = repeat if y == x else (1-repeat)*a/(1-old_mass)
        gap = (g[y] + 4*b) / (ng + 4)
        pos = (p[y] + 4*b) / (np + 4) if np else gap
        match = (g[y] * np/ng + 4*b) / (np + 4) if np else gap
        return (a, b, dest, r if nd else a, gap, pos, match)
    return predict


def score(edges, priors, labels, pooled=False, detail=False):
    tables, repeats, rows = defaultdict(Counter), Counter(), []
    for day, daily in groupby(edges, lambda e: e[1].day):
        pending = []
        for a, b, old, y, band, later in daily:
            w = '*' if pooled else b.who
            ctx = [(w,), (w, old), (w, old, band), (w, old, band, later)]
            pending.append((w, ctx, y, y == old))
            if (day, b.who) not in priors:
                continue
            base = priors[day, b.who]
            cells = [tables[c] for c in ctx]
            predict = probs(base, [*cells, repeats[w]], old, len(labels))
            ys = predict(y)
            row = dict(date=day, wearer=b.name, previous=a.key, target=b.key,
                       switch=int(old != y), **dict(zip(MODELS, (-math.log2(v) for v in ys))))
            if y != old:
                row.update({'conditional_'+model:-math.log2(q/(1-r))
                            for model,q,r in zip(MODELS, ys, predict(old))})
            if detail:
                full = {z: predict(z) for z in labels}
                for i, m in enumerate(MODELS):
                    assert abs(sum(v[i] for v in full.values())-1) < 1e-12
                    row['miss_'+m] = int(max(labels, key=lambda z: full[z][i]) != y)
                d, t, g, p = [c.total() for c in cells]
                row.update(old=old, observed=y, n=base.total(), donors=d, prior_type=t,
                           prior_gap=g, prior_position=p, both=int(0 < p < g),
                           later=later, gap=(b.t-a.end)/S, different=int(any(
                               abs(v[5]-v[6]) > 1e-12 for v in full.values())))
            rows.append(row)
        for w, ctx, y, repeat in pending:
            repeats[w] += repeat
            for c in ctx:
                tables[c][y] += 1
    return rows


def avg(items):
    seq = list(items)
    return fmean(seq) if seq else None


def contrasts(rows):
    by_date = [list(batch) for _,batch in groupby(rows, lambda r: r['date'])]
    result = {}
    for pair in DIFFS:
        a, b = pair
        result[pair] = avg(fmean(r[a]-r[b] for r in date) for date in by_date)
    for name, prefix in [('switch',''), ('destination','conditional_')]:
        result[name] = avg(fmean(r[prefix+'A']-r[prefix+'B'] for r in date if r['switch'])
                           for date in by_date if any(r['switch'] for r in date))
    return result


def summaries(rows):
    dates = [list(batch) for _,batch in groupby(rows, lambda r: r['date'])]
    for sample in ('all','switches','conditional'):
        prefix = 'conditional_' if sample == 'conditional' else ''
        by_day = [[r for r in day if sample == 'all' or r['switch']] for day in dates]
        for d, day in enumerate(by_day + [sum(by_day, [])]):
            is_mean = d == len(by_day)
            groups = by_day if is_mean else [day]
            rec = dict(date='mean' if is_mean else dates[d][0]['date'], sample=sample,
                       wearer='+'.join(sorted({r['wearer'] for r in day})),
                       n=len(day), switches=sum(r['switch'] for r in day),
                       used_days=sum(bool(dt) for dt in groups),
                       with_edges=sum(r['donors'] > 0 for r in day),
                       with_prev=sum(r['prior_type'] > 0 for r in day),
                       both=sum(r['both'] for r in day), distinct=sum(r['different'] for r in day))
            for m in MODELS:
                rec[m] = avg(fmean(r[prefix+m] for r in dt) for dt in groups if dt)
                rec['miss_'+m] = (sum(r['miss_'+m] for r in day)
                                  if day and sample != 'conditional' else None)
            for a,b in DIFFS:
                rec[a+b] = rec[a]-rec[b] if day else None
            yield rec


def orders(values):
    """Generate each distinct multiset order exactly once."""
    counts = Counter(values)
    def visit(prefix):
        if len(prefix) == len(values):
            yield prefix
        for value in counts:
            if counts[value]:
                counts[value] -= 1
                yield from visit((*prefix, value))
                counts[value] += 1
    yield from visit(())


def permutations(groups):
    size = math.prod(math.factorial(len(g)) // math.prod(math.factorial(n)
                     for n in Counter(g).values()) for g in groups)
    if size <= 50000:
        return size, product(*(orders(g) for g in groups))
    rng = random.Random(SEED)
    return size, (tuple(rng.sample(g, len(g)) for g in groups) for _ in range(9999))


def vary(edges, blocks, kind):
    if kind == 'types':
        size, draws = permutations([[m.kind for m in r] for r in blocks])
        return size, (events(blocks, d) for d in draws)
    strata = defaultdict(list)
    for i, (_,b,x,_,gap,_) in enumerate(edges):
        strata[b.day, b.who, x, gap].append(i)
    cells = [ids for ids in strata.values() if len({edges[i][-1] for i in ids}) > 1]
    size, draws = permutations([[edges[i][-1] for i in ids] for ids in cells])
    def remap(draw):
        result = edges.copy()
        for ids, pos in zip(cells, draw):
            for i,p in zip(ids, pos):
                result[i] = (*edges[i][:-1], p)
        return result
    return size, (remap(d) for d in draws)


def randomize(edges, blocks, priors, labels, pooled, rows):
    base = contrasts(rows)
    for kind in ('types','ordinal'):
        size, stream = vary(edges, blocks, kind)
        stats = {k:[] for k in (base if kind == 'types' else ('GP','MP'))}
        total = 0
        for draw in stream:
            total += 1
            q = contrasts(score(draw, priors, labels, pooled))
            for k,v in stats.items():
                if q[k] is not None:
                    v.append(q[k])
        assert total == (size if size <= 50000 else 9999)
        for k,values in stats.items():
            values.sort()
            n = len(values)
            ref = base[k]
            add = int(size > 50000)
            ge = sum(v >= ref-1e-12 for v in values) if ref is not None else None
            yield dict(shuffle=kind, metric=k, observed=ref, space=size, draws=total,
                       defined=n, average=avg(values), low=values[int(n*.025)] if n else None,
                       high=values[int(n*.975)] if n else None,
                       distinct=len({round(v,12) for v in values}), at_least=ge,
                       tail=(ge+add)/(n+add) if n and ge is not None else None)


def run(root, out):
    out.mkdir(exist_ok=True, parents=True)
    panels, historical, labels, audit = cohort.build(root, out)
    (out/'audit.json').write_text(json.dumps(audit, sort_keys=True, indent=2)+'\n')
    dates, null, influence, coverage = [], [], [], []
    for panel in ('timed','extended','strict'):
        runs = panels['strict' if panel == 'strict' else 'expanded']
        history = {} if panel == 'timed' else historical
        priors, blocks, inventory = arrange(runs, history)
        coverage.extend(dict(panel=panel, **v) for v in inventory)
        edges = events(blocks, [[m.kind for m in r] for r in blocks])
        for method in ('personal','pooled'):
            meta = dict(panel=panel, method=method)
            pooled = method == 'pooled'
            rows = score(edges, priors, labels, pooled, True)
            for r in rows:
                for m in MODELS:
                    r.setdefault('conditional_'+m, None)
            write(out/f'private_{panel}_{method}.csv',rows)
            dates.extend(dict(**meta, **s) for s in summaries(rows))
            print(panel, method, len(rows), contrasts(rows), flush=True)
            for attr in ('date','wearer'):
                for val in sorted({getattr(e[1], 'day' if attr=='date' else 'name') for e in edges}):
                    if attr == 'date':
                        rem = [r for r in rows if r['date'] != val]
                    else:
                        rem = score([e for e in edges if e[1].name != val], priors, labels, pooled)
                    influence.append(dict(**meta, omit=attr, value=val, n=len(rem), **contrasts(rem)))
            null.extend(dict(**meta, **v) for v in randomize(edges, blocks, priors, labels, pooled, rows))
    for path,data in [('dates',dates),('randomization',null),('influence',influence),('coverage',coverage)]:
        write(out/(path+'.csv'), data)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Re-enable input guards before running')
    run(*map(Path, sys.argv[1:]))
