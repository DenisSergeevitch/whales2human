"""Second count in plain Python, no numpy, sharing no code with penguin.py.  python3 -I check.py TABLE"""
import csv, sys
from itertools import product
g = [r for r in csv.DictReader(open(sys.argv[1], encoding='latin1')) if r['Type'] == 'call']
for r in g: r['a'] = float(r['VocalLatency']) if r['VocalYesNo'] == '1' else None; r['c'] = float(r['ApproachLatency']) if r['ApproachYesNo'] == '1' else None
print('groups', len(g), {(p, q): sum((r['a'] is not None) == p and (r['c'] is not None) == q for r in g) for p, q in product((True, False), repeat=2)}, '(answered, came)')
seen = due = 0.; by = {}
for r in g:
    if r['c'] is None: continue
    t = r['c']; wait = [s for s in g if s['c'] is None or s['c'] >= t]; f = lambda s: s['a'] is not None and s['a'] <= t - 1
    w = sum(map(f, wait)) / len(wait); seen += f(r); due += w; by[r['Date']] = by.get(r['Date'], 0) + f(r) - w
print('had answered 1 s before', seen, 'waiting groups', round(due, 2)); v = list(by.values()); T = abs(sum(v))
print('dates', len(v), 'dates above 0', sum(x > 0 for x in v), 'p by signs of dates', sum(abs(sum(s * x for s, x in zip(z, v))) >= T - 1e-9 for z in product((1, -1), repeat=len(v))) / 2 ** len(v))
# like with like: the comer against waiting groups of the same activity AND the same kind of call
seen = due = 0.; none = 0
for r in g:
    if r['c'] is None: continue
    t = r['c']; f = lambda s: s['a'] is not None and s['a'] <= t - 1
    wait = [s for s in g if s is not r and (s['c'] is None or s['c'] >= t) and s['Context'] == r['Context'] and s['CallType'] == r['CallType']]
    if not wait: none += 1; continue
    seen += f(r); due += sum(map(f, wait)) / len(wait)
print('same activity and same kind of call: had answered', seen, 'others', round(due, 2), 'without a partner', none)
