"""Score frozen thresholds, including all cold starts."""
from pathlib import Path
import contextlib
import csv
import io
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()) as support:
    from id_weakquota import HERE, natural, masked, modes, cuts, checked, files, json
if support.getvalue() != (HERE/'id-weakquota-support.txt').read_text():
    raise ValueError('cutoff replay')
ref = json.loads(checked('cuts.json','00331d394e2c666eb69980461dc755be991093af91a068a14b2f255e685d07a6').read_text())
rows = natural+masked
for r in rows:
    file = r['file']
    r['raw'] = int(r['called'])
    key = (float(r['winner'] or 0),-int(r['sample']),-int(r['index']))
    r['half'] = int(r['raw'] and key >= tuple(ref[file]['winner']))
    for mode in modes:
        cut = cuts[mode,file]
        r[mode] = int(r['raw'] and cut is not None and key[0]>=cut)
if sum(r['half'] for r in rows)!=120 or any(r['half'] and r['hit']!='1' for r in rows):
    raise ValueError('within-file check')


def report(label, mode, part):
    known, outside, mask = ([r for r in part if r['kind']==k] for k in ('known','outside','mask'))
    hits = [r for r in known if r['hit']=='1']
    for method in ('raw','half',mode):
        print(mode,label,method,len(known),len(outside),len(mask),
              sum(r[method] for r in known+outside),sum(r[method] for r in hits),
              sum(r[method] for r in known if r['hit']!='1'),sum(r[method] for r in outside),
              sum(r[method] for r in mask),
              sum(r[method] and not r['half'] for r in hits),
              sum(r['half'] and not r[method] for r in hits))


print('history selection method known outsiders masked calls hits wrong_known outsider_calls mask_calls gained_vs_half lost_vs_half')
for mode in modes:
    report('all',mode,rows)
    for ready in (True,False):
        report('ready' if ready else 'cold',mode,[r for r in rows if (cuts[mode,r['file']] is not None)==ready])
    for day in sorted({r['day'] for r in rows}):
        report(day,mode,[r for r in rows if r['day']==day])
    for f in files:
        report(f,mode,[r for r in rows if r['file']==f])
with (HERE/'id-weakquota-decisions.csv').open('w') as f:
    fields = ['file','block','index','sample','kind','hit','raw','half',*modes]
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
