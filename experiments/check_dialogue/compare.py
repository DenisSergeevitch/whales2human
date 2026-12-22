"""Compare public aggregates and all full-panel predictions from two implementations."""
import ast, csv, json, sys
from pathlib import Path

data, cases, independently = sys.argv[1:]
reference = json.loads(Path(data).read_text())
other = json.loads(Path(independently).read_text())
trials = {}
for sample in ['full','disjoint','spaced']:
    for panel in ('development','later'):
        r = reference[sample][panel]
        o = other[sample][panel]
        assert (r['n'],r['first_returns']) == (o['n'],o['returns'])
        assert r['support']['flexible'] == o['flexibility']['flexible']
        for tag,day in o['tags'].items():
            for name,loss in day['loss'].items():
                col = {'A':'first','B':'second'}.get(name,name)
                assert abs(loss-r['by_tag'][tag]['bits'][col])<1e-9
            for t in day.get('trials',[]):
                trials[t['rec'],*t['lines']] = t
worst = 0
n = 0
with open(cases,newline='') as f:
    for r in csv.DictReader(f):
        t = trials.pop((r['rec'],int(r['A']),int(r['B']),int(r['C'])))
        assert [int(r[k]) for k in ('order','a','b','y')] == [t[k] for k in ('role','a','b','y')]
        assert float(r['lag']) == t['gap'] and list(ast.literal_eval(r['history'])) == t['past']
        worst = max(worst, *(abs(float(r[k])-t[k]) for k in ('separate','joint')))
        n += 1
assert not trials and worst<1e-9
print(f'{n} triples matched, maximum probability discrepancy {worst:.3g}. All six panels matched.')
