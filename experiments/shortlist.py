"""When does a short list help? Offline S19A/S58B audit. Python 3.12 stdlib."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from functools import lru_cache
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
from statistics import median, fmean

INPUT = {
    'S19A/retagged.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S58B/codamd.csv': 'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',
}


def csv_rows(root, name, sha):
    p = root/name
    if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
        raise ValueError(f'Check version of {name}')
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def select(root):
    calls, meta = (csv_rows(root, f, sha) for f, sha in INPUT.items())
    md = {r['codanum']: r for r in meta}
    assert len(md) == len(meta)
    counts = Counter(r['codaNUM2018'] for r in calls)
    grouped = defaultdict(list)
    exclusions = Counter()
    candidates = []
    for line, r in enumerate(calls, 2):
        if r['Focal'] != '1.0' or r['Whale'] != '1':
            continue
        n = int(r['nClicks'])
        if n > 41:
            exclusions['too long'] += 1
            continue
        gaps = [D(r[f'ICI{i}']) for i in range(1, n)]
        tag = r['Tag']
        grouped[tag[2:5], n].append((line, tag, gaps))
        candidates.append((tag, D(r['TsTo']), line, r, gaps))
    disputed = set()
    for rows in grouped.values():
        for (i, a, g), (j, b, h) in combinations(rows, 2):
            if a != b and all(abs(u-v) <= D('.002') for u, v in zip(g, h)):
                disputed.update((i, j))
    names, tracks = {}, defaultdict(list)
    sources = defaultdict(list)
    ipi_stats = Counter()
    for tag, _, line, row, gaps in sorted(candidates):
        key = row['codaNUM2018']
        m = md.get(key)
        name = row['Name']
        if line in disputed:
            exclusions['cross-tag match'] += 1
        elif any(x <= 0 for x in gaps):
            exclusions['nonpositive gap'] += 1
        elif counts[key] != 1 or not m:
            exclusions['missing or nonunique join'] += 1
        elif name in ('', 'UNID') or name != m['whale'] or m['focal'] != 'True':
            exclusions['name or focal disagreement'] += 1
        elif abs(D(row['Duration'])-D(m['Duration'])) > D('.001'):
            exclusions['duration'] += 1
        else:
            assert names.setdefault(tag, name) == name
            ipi_stats['series'] += 1
            ipi_stats['clicks'] += len(gaps)+1
            for i in range(1, min(40, len(gaps)+1)+1):
                v = D(row[f'IPI{i}'] or 'NaN')
                if v.is_finite() and 1 <= v <= 7:
                    tracks[tag].append(v)
                    sources[tag].append((line, i, row['REC']))
                else:
                    ipi_stats['invalid IPI'] += 1
            ipi_stats['no IPI field'] += int(len(gaps) == 40)
    ipi_stats['used'] = sum(map(len, tracks.values()))
    assert ipi_stats['clicks'] == sum(ipi_stats[k] for k in ['invalid IPI','used','no IPI field'])
    info = dict(rows=len(calls), meta=len(meta), focal=exclusions.total()+ipi_stats['series'],
                excluded=exclusions, retained=ipi_stats, sizes={t:len(v) for t,v in tracks.items()})
    return names, tracks, sources, info


def profile(values):
    y = sorted(map(float, values))
    def q(i):
        j, r = divmod(i*(len(y)-1), 20)
        return (y[j]*(20-r) + y[j+1]*r)/20
    return [q(i) for i in range(1, 20)]


def schedules(n):
    rand = random.Random(7731050)
    w = n//16
    return dict(block=[range(16*i, 16*(i+1)) for i in range(w)],
                grid=[range(i, n, w) for i in range(w)],
                jitter=[[i*w + rand.randrange(w) for i in range(16)] for _ in range(256)])


def table(name, refs, known):
    rivals = sorted(k for k in refs if k != name)
    assert len(rivals) >= 8
    rosters = {}
    for size in (2, 4, 8, 'full'):
        neg = [tuple(rivals)] if size == 'full' else list(combinations(rivals, size))
        pos = []
        if known:
            pos = [tuple(refs)] if size == 'full' else [(name,)+r for r in combinations(rivals, size-1)]
        rosters[str(size)] = pos, neg
    if known:
        hard = sorted(rivals, key=lambda a: (abs(refs[a]-refs[name]), a))
        rosters['hard'] = [(name, hard[0])], [tuple(hard[:2])]

    @lru_cache(None)
    def score(estimate):
        distances = {k:abs(x-estimate) for k,x in refs.items()}
        def choose(group):
            a = min(group, key=distances.get)
            if distances[a] > D('.05') or sum(distances[k]==distances[a] for k in group)>1:
                return None
            return a
        results = {}
        for label, (pos,neg) in rosters.items():
            f = sum(choose(g) is not None for g in neg)/len(neg)
            result = {'false':f}
            if pos:
                summary = Counter(map(choose, pos))
                c, a = summary[name]/len(pos), summary[None]/len(pos)
                result.update(correct=c, wrong=1-c-a if c+a<1 else 0., refuse=a, S=(c+1-f)/2)
            results[label] = result
        hidden = choose(rosters['full'][1][0])
        return results, hidden
    return score


def avg(rows):
    if isinstance(rows[0], dict):
        return {k:avg([v[k] for v in rows]) for k in rows[0]}
    return fmean(rows)


def one(tag, names, tracks, sources, plans, n):
    name = names[tag]
    pools = defaultdict(list)
    for t, pulses in tracks.items():
        if len(pulses) >= 16 and t[2:5] != tag[2:5]:
            pools[names[t]].append(median(pulses))
    refs = {k:median(v) for k,v in pools.items()}
    known = name in refs
    score = table(name, refs, known)
    p = tracks[tag][:n]
    target = profile(p)
    rates, diagnostics = {}, {}
    for style, masks in plans.items():
        outcomes, errors, false_names = [], [], Counter()
        for mask in masks:
            sample = [p[i] for i in mask]
            result, hidden = score(median(sample))
            outcomes.append(result)
            errors.append(fmean(abs(a-b) for a,b in zip(target, profile(sample))))
            false_names[hidden or 'refused'] += 1
        rates[style] = avg(outcomes)
        diagnostics[style] = dict(error_ms=fmean(errors), full_without_target=false_names)
    locs = sources[tag][:n]
    nearest = min((k for k in refs if k != name), key=lambda k:(abs(refs[k]-refs[name]), k)) if known else None
    return dict(name=name, tag=tag, day=tag[2:5], known=known, gallery=len(refs),
                series=len({a for a,_,_ in locs}), recordings=len({c for _,_,c in locs}),
                first=locs[0][:2], last=locs[-1][:2], nearest_training_rival=nearest,
                rates=rates, diagnostics=diagnostics)


def macro(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row['name']].append(row['rates'])
    return avg([avg(x) for x in groups.values()])


def contrast(r):
    grid, block = r['grid']['full']['S'], r['block']['full']['S']
    restrict = r['grid']['2']['S']-grid
    return dict(restrict=restrict, spread=grid-block, difference=restrict-(grid-block))


def panel(n, names, tracks, sources):
    plans = schedules(n)
    rows = [one(t,names,tracks,sources,plans,n) for t in sorted(tracks) if len(tracks[t])>=n]
    out = {'queries':rows}
    for key, yes in [('returning',True), ('unseen',False)]:
        group = [r for r in rows if r['known']==yes]
        byname = sorted({r['name'] for r in group})
        days = sorted({r['day'] for r in group})
        summary = dict(animals=len(byname), names=byname, dates=len(days), tags=len(group))
        if group:
            summary['rates'] = macro(group)
        if yes and len(byname)>1 and len(days)>1:
            summary['contrast'] = contrast(summary['rates'])
            for col in ('name','day'):
                summary['omit_'+col] = {val:contrast(macro([r for r in group if r[col]!=val]))
                                        for val in sorted({r[col] for r in group})}
        out[key] = summary
    out['profile_ms_by_name'] = {style:fmean(fmean(row['diagnostics'][style]['error_ms']
                for row in rows if row['name']==name) for name in sorted({r['name'] for r in rows}))
                for style in plans}
    return out


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('data',type=Path)
    names, tracks, sources, info = select(args.parse_args().data)
    print(json.dumps(dict(selection=info, panels={n:panel(n,names,tracks,sources) for n in (128,64)}),
                     indent=2, allow_nan=False))
