"""Counterfactual endings on the frozen #3235 backgrounds and thresholds."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
from statistics import median
import sys
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
inputs, external = map(Path, sys.argv[1:])
raw = external.read_bytes()
if sha256(raw).hexdigest() != '8478170d4e4f33bf50722b5e58803c13f94b6bce37e6743be3f8717dc672de8a':
    raise ValueError('Unexpected external scorer digest')
manifest = (here/'stereo-caller-label.sha256').read_bytes()
assert sha256(manifest).hexdigest() == '1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
# Run the pinned external file in its expected directory layout outside Git.
with TemporaryDirectory() as folder:
    path = Path(folder)/'upstream'/'score.py'
    path.parent.mkdir()
    path.write_bytes(raw)
    (Path(folder)/'stereo-caller-label.sha256').write_bytes(manifest)
    up = runpy.run_path(str(path))
    counts = Counter()
    crops, marks = up['read_inputs'](inputs/'S07', inputs/'S19A/retagged.csv', counts)

np = up['np']
roots, blocks = up['components'](crops, counts)
lookup = {c.clip:c for c in crops}
captured = []


def capture(y, subtraction, offsets, search, injection, template, match):
    if offsets == up['OFFSETS']:
        captured.append((y, subtraction, template, injection))
    return up['calibration_case'](y, subtraction, offsets, search, injection, template, match)


# Observe unchanged inputs to the scoring call without changing its output.
up['planted'].__globals__['calibration_case'] = capture
cases = up['planted'](crops, marks, roots, blocks, counts, [], up['best_match'], up['fit_nuisance'])
up['planted'].__globals__['calibration_case'] = up['calibration_case']
assert len(cases) == len(captured) == 101
baseline = {k:up['decisions'](cases,k) for k in ('masked','clean')}
assert up['totals'](baseline['masked']) == [[140,404,6],[220,404,5]]
assert [x[:2] for x in up['totals'](baseline['clean'])] == [[261,404],[261,404]]
print('Baseline', up['totals'](baseline['masked']), up['totals'](baseline['clean']))

# Reconstruct the frozen eligibility screen for third-party endings.
donors = {}
for c in crops:
    if c.clip not in roots or not c.complete or len(c.marks) < 4:
        continue
    last = len(c.marks)-1
    if not up['isolated'](c,last,marks):
        continue
    target = up['target_template'](c,last,marks)
    at = c.center(c.marks[-1])
    if target is None or at is None:
        continue
    sample = c.segment(at,90)
    if sample is not None:
        tapered = sample * up['tukey'](180,.25)[:,None]
        if np.linalg.norm(tapered):
            donors[c.clip] = (target,tapered)
assert len(donors) == counts['eligible_final_donors']
print('Eligible donors', len(donors))


def choose(index):
    case = cases[index]
    noise, target = lookup[case['clip']], lookup[case['donor']]
    y, removal, template, original = captured[index]
    assert np.array_equal(template, donors[target.clip][0])
    assert np.shares_memory(y,noise.filtered)
    center = (y.ctypes.data - noise.filtered.ctypes.data)//y.strides[0] + 3600
    times = [t for t in noise.marks if noise.center(t) == center]
    assert len(times) == 1
    stamp = times[0]
    level = np.linalg.norm(y[3510:3690]) * 10**(-12/20)

    def wavelet(i):
        w = donors[i][1]
        return w * (level / np.linalg.norm(w))

    assert np.array_equal(original,wavelet(target.clip))
    banned = {roots[noise.clip], roots[target.clip]}
    assert len(banned)==2 and target.marks[-1]<stamp and target.rec==noise.rec
    age = {i: abs(lookup[i].marks[-1]-target.marks[-1]) for i in donors
           if roots[i] not in banned and lookup[i].rec == noise.rec and lookup[i].marks[-1] < stamp}
    same = [i for i in age if lookup[i].slot == target.slot]
    other = [i for i in age if lookup[i].slot != target.slot]
    entry = dict(clip=noise.clip,block=case['block'],same=bool(same),other=bool(other))
    pair = min(((abs(age[i]-age[j]),age[i]+age[j],i,j) for i,j in product(same,other)
                if roots[i]!=roots[j]),default=None)
    if pair is None:
        return entry
    diff, _, i, j = pair
    ids = (noise.clip,target.clip,i,j)
    components = tuple(roots[x] for x in ids)
    assert len(set(components)) == 4
    entry.update(ids=ids, pcm=components, imbalance=diff, ages=(age[i],age[j]))
    outcomes = {}
    for regime in ('masked','clean'):
        prefix = '' if regime=='masked' else 'CLEAN_'
        offsets = up[prefix+'OFFSETS']
        search = up['MASKED_SEARCH' if regime=='masked' else 'CLEAN_SEARCH']
        ref = baseline[regime][index]
        assert ref['clip']==noise.clip and ref['block']==case['block']
        for slot, donor in zip(('same','other'),(i,j)):
            measured = up['calibration_case'](y,removal,offsets,search,wavelet(donor),template,up['best_match'])
            for m,(negative,values) in enumerate(measured):
                assert negative == case[regime][m][0]
                threshold = ref['scored'][m][3]
                outcomes[regime,slot,m] = [(value>threshold,error<=60) for value,error,_ in values]
    entry['outcomes'] = outcomes
    return entry


all_cases = [choose(i) for i in range(len(cases))]
paired = [e for e in all_cases if 'pcm' in e]
used, greedy = set(), []
for e in sorted(paired,key=lambda e:e['clip']):
    if used.isdisjoint(e['pcm']):
        used.update(e['pcm'])
        greedy.append(e)
print('Support',len(paired),len(greedy))


def save(key, rows):
    with (here/f'id-bandcopy-impostor-{key}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def support(panel, rows):
    roles = [Counter(e['ids'][i] for e in rows) for i in range(4)]
    donors_used = roles[2]+roles[3]
    counts = Counter(j for e in rows for j in e['pcm'])
    return dict(panel=panel, backgrounds=len(rows), blocks=len({e['block'] for e in rows}),
                templates=len(roles[1]), same_donors=len(roles[2]), other_donors=len(roles[3]),
                distinct_donors=len(donors_used), max_donor_uses=max(donors_used.values(),default=0),
                distinct_components=len(counts), max_component_uses=max(counts.values(),default=0),
                median_same_s=median(e['ages'][0] for e in rows) if rows else '',
                median_other_s=median(e['ages'][1] for e in rows) if rows else '',
                median_imbalance_s=median(e['imbalance'] for e in rows) if rows else '',
                max_imbalance_s=max((e['imbalance'] for e in rows),default=''))


def score(panel, rows, regime, metric):
    flags = {}
    for slot,m in product(('same','other'),range(2)):
        flags[slot,m] = [dict(alert=alert,localized=local,recovered=alert and local)[metric]
                         for e in rows for alert,local in e['outcomes'][regime,slot,m]]
    summary = dict(panel=panel, search=regime, metric=metric, trials=len(rows)*4)
    for m,method in enumerate(('before','after')):
        x, y = flags['same',m],flags['other',m]
        summary[method+'_same'] = sum(x)
        summary[method+'_other'] = sum(y)
        summary[method+'_same_only'] = sum(a and not b for a,b in zip(x,y))
        summary[method+'_other_only'] = sum(b and not a for a,b in zip(x,y))
        summary[method+'_gap'] = sum(x)-sum(y)
    summary['gap_change'] = summary['after_gap']-summary['before_gap']
    for slot in ('same','other'):
        p,q = flags[slot,0],flags[slot,1]
        summary[slot+'_gained'] = sum(b and not a for a,b in zip(p,q))
        summary[slot+'_lost'] = sum(a and not b for a,b in zip(p,q))
    return summary


coverage, grouping, outcomes = [], [], []
labels = sorted({e['block'] for e in all_cases})
for k in [None]+labels:
    eligible = [e for e in all_cases if k is None or k==e['block']]
    coverage.append(dict(block=k or 'all', original=len(eligible),
                         same_only=sum(e['same'] and not e['other'] for e in eligible),
                         other_only=sum(e['other'] and not e['same'] for e in eligible),
                         neither=sum(not e['same'] and not e['other'] for e in eligible),
                         shared_only=sum(e['same'] and e['other'] and 'pcm' not in e for e in eligible),
                         paired=sum('pcm' in e for e in eligible)))
for panel, source in [('all',paired),('greedy',greedy)]:
    panels = {panel:source}
    for b in labels:
        panels[panel+'_only_'+b] = [e for e in source if e['block']==b]
        panels[panel+'_omit_'+b] = [e for e in source if e['block']!=b]
    for key, rows in panels.items():
        grouping.append(support(key,rows))
        for regime,metric in product(('masked','clean'),('alert','localized','recovered')):
            outcomes.append(score(key,rows,regime,metric))
save('support',coverage)
save('reuse',grouping)
save('scores',outcomes)
