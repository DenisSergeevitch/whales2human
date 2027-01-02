"""Enumerate nonfocal external endings and exact disjoint sets without scoring."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
inputs, scorer = map(Path, sys.argv[1:])
raw = scorer.read_bytes()
if sha256(raw).hexdigest() != '8478170d4e4f33bf50722b5e58803c13f94b6bce37e6743be3f8717dc672de8a':
    raise ValueError('Unexpected #3235 scorer')
manifest = (here/'stereo-caller-label.sha256').read_bytes()
assert sha256(manifest).hexdigest() == '1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
table = inputs/'S19A/retagged.csv'
counts = Counter()
with TemporaryDirectory() as tmp:
    path = Path(tmp)/'external'/'score.py'
    path.parent.mkdir()
    path.write_bytes(raw)
    (Path(tmp)/'stereo-caller-label.sha256').write_bytes(manifest)
    api = runpy.run_path(str(path))
    crops, marks = api['read_inputs'](inputs/'S07', table, counts)
roots, blocks = api['components'](crops,counts)
index = {c.clip:c for c in crops}
np = api['np']
with table.open(encoding='utf-8-sig') as f:
    source = dict(enumerate(csv.DictReader(f),2))
flags, bouts = {}, {}
for c in crops:
    r = source[c.line]
    assert c.rec == r['REC'] and c.slot == Decimal(r['Whale'])
    flags[c.clip] = Decimal(r['Focal'])
    bouts[c.clip] = r['Bout'].strip()

backgrounds = []


def inventory(y, removal, offsets, *_):
    if offsets == api['OFFSETS']:
        backgrounds.append(y)
    return None


def forbidden(*args):
    raise RuntimeError('No detector scores in the support audit')


api['planted'].__globals__['calibration_case'] = inventory
cases = api['planted'](crops,marks,roots,blocks,counts,[],forbidden,api['fit_nuisance'])
assert len(cases)==len(backgrounds)==101
assert all(e['clean'] is None and e['masked'] is None for e in cases)

eligible = []
slots = defaultdict(set)
for c in crops:
    if c.clip not in roots or not c.complete or len(c.marks)<4:
        continue
    last = len(c.marks)-1
    if not api['isolated'](c,last,marks) or api['target_template'](c,last,marks) is None:
        continue
    center = c.center(c.marks[-1])
    wave = None if center is None else c.segment(center,90)
    if wave is None or not np.linalg.norm(wave*api['tukey'](180,.25)[:,None]):
        continue
    eligible.append(c)
    if flags[c.clip]==0 and bouts[c.clip].lower() not in ('','nan','na'):
        slots[c.rec,bouts[c.clip]].add(c.slot)
assert len(eligible)==counts['eligible_final_donors']==180


def pcm(q):
    return frozenset(roots[i] for i in q)


@lru_cache(None)
def maximum(edges):
    """A packing skips the busiest component or uses exactly one edge through it."""
    if not edges:
        return 0
    key = Counter(i for e in edges for i in e).most_common(1)[0][0]
    skip = maximum(frozenset(e for e in edges if key not in e))
    use = max(1+maximum(frozenset(f for f in edges if f.isdisjoint(e))) for e in edges if key in e)
    return max(skip,use)


tests = ('template_zero','same_zero','other_zero','bout','prior','separate')
audit = defaultdict(Counter)
panels = defaultdict(lambda:defaultdict(list))
for case,y in zip(cases,backgrounds):
    block = case['block']
    stats = audit[block]
    bg,t = index[case['clip']],index[case['donor']]
    assert np.shares_memory(bg.filtered,y)
    frame = (y.ctypes.data-bg.filtered.ctypes.data)//y.strides[0]+3600
    times = [u for u in bg.marks if bg.center(u)==frame]
    assert len(times)==1
    pool = [c for c in eligible if c.rec==bg.rec and c.clip not in (bg.clip,t.clip)]
    same = [c for c in pool if c.slot==t.slot]
    other = [c for c in pool if c.slot!=t.slot]
    stats['backgrounds'] += 1
    stats['nonfocal_template'] += flags[t.clip]==0
    trials = []
    for a,b in product(same,other):
        q = bg.clip,t.clip,a.clip,b.clip
        x,z = [abs(c.marks[-1]-t.marks[-1]) for c in (a,b)]
        criteria = (flags[t.clip]==0, flags[a.clip]==0, flags[b.clip]==0,
                    len({bouts[i] for i in q})==1 and bouts[t.clip].lower() not in ('','nan','na'),
                    max(a.marks[-1],b.marks[-1]) < times[0], len(pcm(q))==4)
        trials.append(((abs(x-z),x+z,a.clip,b.clip),q,criteria))
    trials.sort()
    old = [(q,c) for _,q,c in trials if c[4] and c[5]]
    if old:
        stats['original'] += 1
        if all(old[0][1]):
            panels[block]['old'].append(old[0][0])
    feasible = [q for _,q,c in trials if all(c)]
    if feasible:
        panels[block]['all'].extend(feasible)
        panels[block]['ranked'].append(feasible[0])
    for j,k in enumerate(tests):
        stats['without_'+k] += any(all(c[:j]+c[j+1:]) for _,_,c in trials)
    for k,j in [('template',1),('also_same',2),('also_other',3),('also_bout',4)]:
        stats[k] += any(all(c[:j]) for _,c in old)
    stats['either_nonfocal_donor'] += any(c[0] and (c[1] or c[2]) for _,c in old)

for (rec,bout), ids in slots.items():
    audit[blocks[rec]]['bouts_with_nonfocal'] += 1
    audit[blocks[rec]]['bouts_two_nonfocal_slots'] += len(ids)>=2
rows = []
all_components = set()
for block,c in sorted(audit.items()):
    edges = frozenset(map(pcm,panels[block]['all']))
    used = set().union(*edges)
    assert used.isdisjoint(all_components)
    all_components.update(used)
    c['components_available'] = len(used)
    for label in ('old','ranked','all'):
        options = panels[block][label]
        sets = frozenset(map(pcm,options))
        assert all(len(e)==4 for e in sets)
        c[label+'_quartets'] = len(options)
        c[label+'_sets'] = len(sets)
        c[label+'_maximum'] = maximum(sets)
        # Independent subset enumeration over the observed 16 components.
        # Each iteration adds one disjoint quartet to all reachable masks.
        bits = {node:1<<i for i,node in enumerate(sorted(used))}
        masks = {sum(bits[x] for x in e) for e in sets}
        reachable = {0}
        for mask in masks:
            reachable |= {old | mask for old in reachable if not old & mask}
        assert max(m.bit_count() for m in reachable) == 4*c[label+'_maximum']
    assert panels[block]['old'] == panels[block]['ranked']
    rows.append(c)
fields = list(dict.fromkeys(k for c in rows for k in c))
total = sum(rows,Counter())
assert (total['original'],total['old_quartets']) == (72,8)
assert total['ranked_quartets']==total['also_bout']
with (here/'id-bandcopy-poolimp-support.csv').open('w',newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['block',*fields])
    for block,c in [('all',total),*sorted(audit.items())]:
        out.writerow([block,*[c[k] for k in fields]])
