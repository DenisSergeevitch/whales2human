"""Sum the injection runs: usage injsum.py DIR [expected_runs] (reads DIR/inj_*.json; stops if the number of
runs differs). gate2 = v4 separator, gate1 = first tracker."""
import json, glob, os, sys
tot = {'gate2': {}, 'gate1': {}}; rows = []
files = sorted(glob.glob(os.path.join(sys.argv[1], 'inj_*.json')))
if len(sys.argv) > 2 and len(files) != int(sys.argv[2]):
    sys.exit(f'{len(files)} injection runs, expected {sys.argv[2]}')
for f in files:
    d = json.load(open(f)); rows.append((os.path.basename(f), d['injected'], d['gate2'], d['gate1']))
    for s in ('gate2', 'gate1'):
        for k, v in d[s].items(): tot[s][k] = tot[s].get(k, 0) + v
for r in rows: print(r)
for s in ('gate2', 'gate1'):
    t = tot[s]; print(s, t, 'intact/det9 %.2f intact/n %.2f clean/n %.2f' % (t['intact'] / t['det9'], t['intact'] / t['n'], t['clean'] / t['n']))
