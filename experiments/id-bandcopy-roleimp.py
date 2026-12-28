"""Cross-tabulate S19A Focal status on unchanged external-ending trials."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
directory, scorer = [Path(p).resolve() for p in sys.argv[1:]]
if sha256(scorer.read_bytes()).hexdigest() != '8478170d4e4f33bf50722b5e58803c13f94b6bce37e6743be3f8717dc672de8a':
    raise ValueError('Unexpected #3235 scorer')
# The published #3236 version changes the external digest check to ValueError.
allowed = {'c42bc69e544141e7937625a42f754e265524ac531e0cba73fc53e5b47c16c8e5',
           '8a31712f38dc2b988604c11e8a5d773814d6ed394ed41348dcb90b6a1d129de0'}
with TemporaryDirectory() as tmp:
    path = Path(tmp)/'id-bandcopy-impostor.py'
    module = (here/path.name).read_bytes()
    if sha256(module).hexdigest() not in allowed:
        raise ValueError('Unexpected #3236 driver')
    path.write_bytes(module)
    manifest = 'stereo-caller-label.sha256'
    (path.parent/manifest).write_bytes((here/manifest).read_bytes())
    original = runpy.run_path(str(path))
    for label in ('support','reuse','scores'):
        file = f'id-bandcopy-impostor-{label}.csv'
        assert (here/file).read_bytes() == (path.parent/file).read_bytes()

with (directory/'S19A/retagged.csv').open(encoding='utf-8-sig') as file:
    source = dict(enumerate(csv.DictReader(file), 2))


def info(clip):
    crop = original['lookup'][clip]
    x = source[crop.line]
    assert x['REC'] == crop.rec and Decimal(x['Whale']) == crop.slot
    f = x['Focal'].strip()
    flag = int(Decimal(f)) if f in ('1','0','1.0','0.0') else 'unknown'
    bout = x['Bout'].strip()
    return flag, bout if bout.lower() not in ('','nan','na') else None


def annotate(e):
    bg, template, same, other = map(info,e['ids'])
    flags = tuple(x[0] for x in (bg,template,same,other))
    if 'unknown' in flags:
        match = 'unknown'
    else:
        match = {(1,1):'both', (1,0):'same_only', (0,1):'other_only', (0,0):'neither'}[
            same[0]==template[0], other[0]==template[0]]
    return dict(case=e, flags=flags, match=match, bouts=(template[1],same[1],other[1]))


def save(name, table):
    with (here/f'id-bandcopy-roleimp-{name}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=table[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)


def summarize(panel, key, rows):
    bg,t,s,o = key
    out = dict(panel=panel, background=bg, template=t, same=s, other=o,
               match=rows[0]['match'], quartets=len(rows), blocks=len({r['case']['block'] for r in rows}))
    for j,k in enumerate(('same','other'),1):
        known = [r['bouts'] for r in rows if r['bouts'][0] and r['bouts'][j]]
        out[k+'_bout_available'] = len(known)
        out[k+'_bout_agrees'] = sum(b[0]==b[j] for b in known)
    return out


inventory, results = [], []
for panel, name, size in [('all','paired',72),('greedy','greedy',14)]:
    rows = [annotate(e) for e in original[name]]
    assert len(rows)==size
    groups = defaultdict(list)
    for r in rows:
        groups[r['flags']].append(r)
    for key, group in groups.items():
        inventory.append(summarize(panel,key,group))
    for match in ('any','both','same_only','other_only','neither','unknown'):
        for focal in ('any',0,1,'unknown'):
            selected = [r['case'] for r in rows if (match=='any' or match==r['match'])
                        and (focal=='any' or focal==r['flags'][1])]
            if not selected and focal!='any':
                continue
            slices = {'all':selected}
            for block in sorted({e['block'] for e in selected}):
                slices['only_'+block] = [e for e in selected if e['block']==block]
                slices['omit_'+block] = [e for e in selected if e['block']!=block]
            for selection, items in slices.items():
                scores = original['score'](panel,items,'masked','recovered')
                results.append(dict(match=match, template=focal, selection=selection,
                                    quartets=len(items), blocks=len({e['block'] for e in items}),**scores))
save('flags',inventory)
save('scores',results)
