"""Count decisions over all rival subsets, without refitting any track."""
from itertools import combinations
from pathlib import Path
import runpy

m = runpy.run_path(str(Path(__file__).with_name('id_rangeselect.py')))
m['verify']()
c = runpy.run_path(str(m['SRC']/'count.py'))
rows = c['table'](m['HERE']/'id-rangecandidates.csv')
results = []
for r in c['table'](m['HERE']/'id-rangedecisions.csv'):
    if not r['reference'] or r['method']!='both':
        continue
    ref = int(r['reference'])
    scores = {int(v['track']):float(v['both']) for v in rows if
              (v['mic'],v['sequence'])==(r['mic'],r['sequence']) and int(v['support'])>=2}
    assert scores[ref]<=.20
    rivals = sorted(set(scores)-{ref})
    passing = [j for j in rivals if scores[j]<=.2]
    choices = []
    for n in range(len(rivals)+1):
        for keep in combinations(rivals,n):
            selected = m['unique']([j for j in keep if j in passing])
            choices.append(selected is not None)
    assert sum(choices)==len(passing)*2**(len(rivals)-len(passing))
    single = [j for j in rivals if m['unique']([k for k in passing if k!=j]) is not None]
    results.append(dict(mic=r['mic'],sequence=r['sequence'],rivals=len(rivals),
                        passing=len(passing),absent_subsets=len(choices),
                        false_declarations=sum(choices),single_removals_with_false_pick=' '.join(map(str,single))))
m['write']('thin',results)
