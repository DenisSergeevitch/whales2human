"""Fixed trajectories. Perturb only other receivers' rounded detection times."""
from itertools import product
from pathlib import Path
import runpy
import json
import sys
import numpy as np

here = Path(__file__).parent
driver = runpy.run_path(str(here/'id_rangeout.py'))
m,c = driver['m'],driver['c']
j = c['Judge'](m['SRC'],c['TEST'])
tracks = json.loads(Path(sys.argv[1]).read_text())
clicks = c['table'](m['SRC']/'clicks.csv')
decisions = c['table'](here/'id-rangeout-decisions.csv')
scores = c['table'](here/'id-rangeout-scores.csv')
results = []
orig = dict(j.A)
for r in decisions:
    if r['method']!='both' or not int(r['eligible']):
        continue
    mic,seq = r['mic'],r['sequence']
    j.P = {k:np.array(track) for k,track in enumerate(tracks[mic])}
    others = [k for k in c['TEST'] if k!=mic]
    def match(row):
        return row['mic']==mic and row['sequence']==seq
    times = np.array([float(v['s']) for v in clicks if v['microphone']==mic and v['whale']==seq])
    supported = {int(v['track']) for v in scores if match(v) and int(v['minutes'])>=2}
    ref = int(r['reference']) if r['reference'] else None
    if ref is not None and not r['pick']:
        passed = [int(v['track']) for v in scores if match(v) and v['both'] and float(v['both'])<=.2]
        print('after hiding reference',mic,seq,'passing rivals',sorted(set(passed)-{ref}))
    for label,signs in [('single',[s for s in product((-1,0,1),repeat=4) if sum(map(abs,s))==1]),
                        ('joint',list(product((-1,1),repeat=4)))]:
        choices = []
        for shifts in signs:
            for tag,s in zip(others,shifts):
                j.A[tag] = orig[tag]+.00049*s
            vals = {k:j.support(k,mic,times) for k in j.P}
            best,second = sorted(vals,key=vals.get,reverse=True)[:2]
            choices.append(best if best in supported and vals[best]>=max(.75,2*vals[second]) else None)
        results.append(dict(mic=mic,sequence=seq,stress=label,reference=ref,trials=len(signs),
                            qualified=sum(v is not None for v in choices),
                            same_label=choices.count(ref) if ref is not None else None,
                            all_minus=choices[0] if label=='joint' else None,
                            all_plus=choices[-1] if label=='joint' else None))
m['write']('shift',results)
