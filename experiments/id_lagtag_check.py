"""Standard-library audit of all competing windows, starting from derived marks."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import math


def link(row):
    # At most one vote per anchor and integer millisecond.
    winners = {}
    for key, times in row['early']:
        if len(times) < 5:
            continue
        options = []
        for partner, marks in row['receiver']:
            votes = Counter()
            for t in times:
                bins = set()
                for u in marks:
                    if u >= 10:
                        continue
                    d = (u-t)*1000
                    bins.update(range(max(-2000, math.ceil(d-5-1e-7)),
                                      min(2000, math.floor(d+5+1e-7))+1))
                votes.update(bins)
            options.extend((-n, abs(ms), ms, partner) for ms, n in votes.items()
                           if n >= 4 and 10*n >= 7*len(times))
        if options:
            _, _, ms, partner = min(options)
            winners[key] = [partner, ms, len(times)]
    counts = Counter(v[0] for v in winners.values())
    return [[k, *v] for k, v in sorted(winners.items()) if counts[v[0]] == 1]


def audit(row, stream):
    seeds = row['seeds']
    assert [s[:4] for s in seeds] == link(row)
    c = Counter(windows=1)
    popular = max(seeds, key=lambda s: s[3])[0]
    for t, truth, pick, inside, distances in row['queries']:
        hits = [i for i, s in enumerate(seeds)
                if any(abs(u-t-s[2]/1000) <= .0100000001 for u in stream)]
        shifted = [s[0] for s in seeds
                   if any(abs(u-t-.5-s[2]/1000) <= .0100000001 for u in stream)]
        outsider = all(s[0] != truth for s in seeds)
        c['outside' if outsider else 'known'] += 1
        if len(shifted) == 1:
            c['shift_right'] += shifted[0] == truth
            c['shift'] += 1
            c['shift_out'] += outsider
        for masked in range(1 if outsider else 2):
            valid = [i for i, s in enumerate(seeds) if not masked or s[0] != truth]
            j = min(valid, key=distances.__getitem__)
            ok = distances[j] <= seeds[j][4]
            if not masked:
                assert (seeds[j][0], ok) == (pick, inside)
            votes = [i for i in hits if i in valid]
            if len(votes) != 1:
                continue
            right = seeds[votes[0]][0] == truth
            veto = votes[0] == j and ok
            if masked:
                c['mask'] += 1
                c['mask_veto'] += veto
                continue
            c['cycle_right'] += seeds[votes[0]-1][0] == truth
            c['calls'] += 1
            c['right'] += right
            c['out'] += outsider
            c['popular'] += popular == truth
            if veto:
                c['veto'] += 1
                c['veto_right'] += right
                c['veto_out'] += outsider
                c['veto_popular'] += popular == truth
    return c


report = defaultdict(Counter)
seen = set()
for line in Path(__file__).with_name('id-lagtag-windows.jsonl').read_text().splitlines():
    row = json.loads(line)
    identity = row['first'], row['block']
    assert identity not in seen
    seen.add(identity)
    streams = {'pooled': [u for _, times in row['receiver'] for u in times]}
    if row['sample'] == 'transfer':
        streams.update(dense=row['dense'], sparse=row['sparse'])
    for name, stream in streams.items():
        counts = audit(row, stream)
        for day in ('all', row['first'].split('.')[1][:8]):
            report[row['sample'], name, day].update(counts)
cols = ('windows known outside calls right out popular cycle_right shift shift_right shift_out veto '
        'veto_right veto_out veto_popular mask mask_veto').split()
print('sample method day', *cols)
for keys, counts in sorted(report.items()):
    print(*keys, *(counts[k] for k in cols))
