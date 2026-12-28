"""Crosswalk the April path runs to a middle-gap-blind linkage in S01."""
from collections import Counter
import csv
from fractions import Fraction as F
from decimal import Decimal as D
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
loader = here/'id-bandcopy-jointpath.py'
assert sha256(loader.read_bytes()).hexdigest() == 'c4a70d2a63eb7f65073506ce6d7759e665c198fd6f4fd795960a4d559135540c'
joint = runpy.run_path(str(loader))
key, depths = joint['inputs'](root, Path(sys.argv[2]))
runs = []
for p, q in key['switches']:
    if not runs or runs[-1][-1] != p:
        runs.append([p])
    runs[-1].append(q)
assert list(map(len, runs)) == [2, 8, 10, 3]
runs = runs[1:]

source = root/'S01/sperm-whale-dialogues.csv'
assert sha256(source.read_bytes()).hexdigest() == '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
rec, start, n, gaps = {}, {}, {}, {}
with source.open(encoding='utf-8-sig') as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        section = row['REC'].strip()
        if section[:6] not in ('sw091a', 'sw091b'):
            continue
        rec[i], start[i], n[i] = section, D(row['TsTo']), int(row['nClicks'])
        if 5 <= n[i] <= 29 and start[i].is_finite():
            v = tuple(D(row[f'ICI{k}'] or 0) for k in range(1, n[i]))
            if all(x.is_finite() and x > 0 for x in v):
                gaps[i] = v

# Within each recording compare all views, including non-targets.
links = [(a, b) for a, b in product(key['rec'], rec) if key['rec'][a] == rec[b]
         and abs(key['start'][a] - start[b]) <= D('.001')]
outdegree, indegree = [Counter(p[k] for p in links) for k in (0, 1)]
mapping = {a: b for a, b in links if outdegree[a] == indegree[b] == 1}


def compatible(v, w):
    return len(v) == len(w) and all(abs(x-y) <= D('.002') for x,y in zip(v,w))


left, right = [[i for i in gaps if rec[i].startswith(tag)] for tag in ('sw091a', 'sw091b')]
assert [sum(n[i] == 5 for i in side) for side in (left, right)] == [98, 118]
calibration = {(a,b): round(start[b]-start[a]) for a,b in product(left, right)
               if not start[a] <= 6432 <= start[a]+sum(gaps[a]) and compatible(gaps[a], gaps[b])}


anchors = {}


def status(a, b, bank=calibration, shift=0, audit=None):
    if n[a] != 5 or n[b] != 5:
        return 'other_count'
    if a not in gaps or b not in gaps:
        return 'incomplete'
    if not compatible(gaps[a][::3], gaps[b][::3]):
        return 'outer'
    pool = {pair: v for pair,v in bank.items() if a != pair[0] and b != pair[1]}
    votes = Counter(pool.values()).most_common()
    if not votes or votes[0][1] < 5 or (len(votes)>1 and votes[1][1] == votes[0][1]):
        return 'mode'
    modal = [p for p,v in pool.items() if v == votes[0][0]]
    freq = Counter(i for p in modal for i in p)
    ref = [(x,y) for x,y in modal if freq[x] == freq[y] == 1]
    if audit is not None:
        audit['references'] = len(ref)
        audit['before'] = any(0 < start[a]-start[x] <= 180 for x,_ in ref)
        audit['after'] = any(0 < start[x]-start[a] <= 180 for x,_ in ref)
    bracket = []
    for sign in (-1, 1):
        choices = [(sign*(start[x]-start[a]), x, y) for x,y in ref
                   if 0 < sign*(start[x]-start[a]) <= 180]
        if not choices:
            return 'no_bracket'
        _, x, y = min(choices)
        bracket.append((x, y))
    if audit is not None:
        audit['sections'] = [(rec[x],rec[y]) == (rec[a],rec[b]) for x,y in bracket]
        audit['pair'] = tuple(bracket)
    if any((rec[x],rec[y]) != (rec[a],rec[b]) for x,y in bracket):
        return 'section'
    if any(not 0 < s*(start[y]-start[b]) <= 180 for s,(_,y) in zip((-1,1),bracket)):
        return 'time'
    if start[bracket[0][0]] <= 6432 <= start[bracket[1][0]]:
        return 'clock'
    lo, hi = [start[y]-start[x] for x,y in bracket]
    if abs(lo-hi) > D('.15'):
        return 'offset'
    if abs(start[b]-start[a]-(lo+hi)/2-shift) > D('.25'):
        return 'projection'
    if audit is None:
        anchors[a,b] = bracket
    return 'pass'


passing = {p for p in product(left, right) if n[p[0]] == n[p[1]] == 5 and status(*p) == 'pass'}
freq = Counter(i for p in passing for i in p)
kept = {(a,b) for a,b in passing if freq[a] == freq[b] == 1}
assert len(kept) == 46 and len({(rec[a],rec[b]) for a,b in kept}) == 6


def explain(p):
    if any(not outdegree[i] for i in p):
        return 'missing'
    if any(i not in mapping for i in p):
        return 'ambiguous_map'
    a,b = map(mapping.get,p)
    if any(n[mapping[i]] != 1+len(key['gaps'][i]) for i in p):
        return 'count_change'
    if (a,b) in passing and (a,b) not in kept:
        return 'ambiguous_link'
    return status(a,b)


report = []
parts = []
for run in runs:
    ids = [i for pair in run for i in pair]
    comparable = [i for i in ids if i in mapping and mapping[i] in gaps
                  and len(key['gaps'][i]) == n[mapping[i]]-1]
    aligned = [i for i in comparable if compatible(key['gaps'][i],gaps[mapping[i]])]
    counts = Counter(explain(p) for p in run)
    blocks = [list(v) for flag,v in groupby(run, lambda p: explain(p) == 'pass') if flag]
    parts.extend((run, block) for block in blocks if len(block)>=3)
    peers = {tuple(mapping[i] for i in p) for p in run if all(i in mapping for i in p)}
    linked = peers & kept
    report.append(dict(exact_start_views=sum(key['start'][i] == start[mapping[i]] for i in comparable),
                       exact_gap_views=sum(key['gaps'][i] == gaps[mapping[i]] for i in comparable),
                       peer_brackets=sum(bool(set(anchors[p]) & peers) for p in linked),
                       both_peer_brackets=sum(set(anchors[p]) <= peers for p in linked),
                       events=len(run), views=len(ids), mapped=sum(i in mapping for i in ids),
                       comparable_views=len(comparable), within_2ms_views=len(aligned),
                       **{k:counts[k] for k in ('missing','ambiguous_map','count_change','other_count',
                          'incomplete','outer','mode','no_bracket','section','time','clock','offset',
                          'projection','ambiguous_link','pass')},
                       edges=sum(len(g)-1 for g in blocks), longest=max(map(len,blocks), default=0)))
print(report)
print('Qualifying subruns',[(len(run),run.index(block[0])+1,len(block)) for run,block in parts])


def save(suffix, rows):
    with (here/f'id-bandcopy-blindpath-{suffix}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


save('coverage',report)
if parts:
    path = here/'id-bandcopy-jointpath-drift.py'
    assert sha256(path.read_bytes()).hexdigest() == '7de9e54d58defe28f7e5e08c4d5a4575414bbd48e4f383f0f1136bc81128d327'
    drift = runpy.run_path(str(path))
    original = drift['original']('id-bandnull-jointpath.csv',
                                 'ecae7066c3e74a8ef3ac978a7ef67e0e29589e1966ce0cd7d66f5ba531626cf9')
    ref = {(int(r['first_A']),r['roles']): r for r in csv.DictReader(original.decode().splitlines())}
    result = []
    for run, block in parts:
        for roles in ('listed','reversed'):
            model = joint['terms'](block, roles == 'reversed', key, depths)
            data = [(l-1500*F(key['anchor']), s, d, h, F(3,2)) for l,d,s,h in model]
            lower, upper, _, _ = drift['solve'](data)
            old = ref[run[0][0], roles]
            if run == block:
                assert lower <= F(old['span_upper_m']) and upper >= F(old['span_lower_m'])
            result.append(dict(events=len(run), retained=len(block), roles=roles,
                               original_lower_m=old['span_lower_m'], original_upper_m=old['span_upper_m'],
                               lower_m=int(lower*1000000)/1000000, upper_m=-((-upper*1000000)//1)/1000000))
    save('spans',result)

# Rebuild the comparison for each full-run mask. All five-click calls remain
# candidates, including endpoints with a different partner under the new mask.
masked = []
retained = []
for run in runs:
    targets = [tuple(mapping[i] for i in p) for p in run]
    excluded = {i for p in targets for i in p}
    assert len(excluded) == 2*len(run)
    bank = {(a,b): round(start[b]-start[a]) for a,b in product(left, right)
            if a not in excluded and b not in excluded
            and not start[a] <= 6432 <= start[a]+sum(gaps[a]) and compatible(gaps[a], gaps[b])}
    other_runs = {mapping[i] for other in runs if other != run for p in other for i in p}
    for shift in (0,-30,30):
        diagnostic = {}
        outcomes = {}
        for i,j in product(left, right):
            if n[i] == n[j] == 5:
                why = {}
                outcomes[i,j] = status(i,j,bank,shift,why)
                if (i,j) in targets:
                    diagnostic[i,j] = why
        possible = {p for p,v in outcomes.items() if v == 'pass'}
        degree = Counter(i for p in possible for i in p)
        selected = {p for p in possible if all(degree[i] == 1 for i in p)}
        reasons = Counter('ambiguous' if p in possible-selected else outcomes[p] for p in targets)
        lost = [diagnostic[p] for p in targets if outcomes[p]=='no_bracket']
        section = [diagnostic[p]['sections'] for p in targets if outcomes[p]=='section']
        blocks = [list(v) for flag,v in groupby(range(len(run)), lambda i: targets[i] in selected) if flag]
        pairs = {diagnostic[p]['pair'] for p in targets if p in selected}
        assert all(excluded.isdisjoint(link) for pair in pairs for link in pair)
        masked.append(dict(events=len(run), shift_s=shift, masked_views=len(excluded),
                           date_passing=len(possible), date_unique=len(selected),
                           reference_pairs=len(pairs),
                           links_touching_other_runs=len({p for pair in pairs for p in pair
                                                          if other_runs.intersection(p)}),
                           missing_before=sum(not x['before'] for x in lost),
                           missing_after=sum(not x['after'] for x in lost),
                           wrong_before=sum(not x[0] for x in section),
                           wrong_after=sum(not x[1] for x in section),
                           **{k:reasons[k] for k in ('mode','no_bracket','section','time','clock',
                                                      'offset','projection','ambiguous','pass')},
                           edges=sum(len(g)-1 for g in blocks), longest=max(map(len,blocks), default=0)))
        if not shift:
            retained.extend((run,[run[i] for i in block]) for block in blocks if len(block)>=3)
# This equality makes the existing span replay exact for the masked panels too.
assert retained == parts
save('masked',masked)
print('Masked qualifying subruns',[(len(run),run.index(block[0])+1,len(block)) for run,block in retained])
