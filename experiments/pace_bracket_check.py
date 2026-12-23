"""Independent streaming recount, native precision in seconds, explicit tag list."""
import csv
import sys
from collections import defaultdict
from decimal import Decimal as D
from statistics import mean

tags = '091a 061b 097a 100a 103a 133a 134a 106a 078a 114b 115b 085a 119a 090a'.split()
streams = defaultdict(list)
with open(sys.argv[1], encoding='utf-8-sig') as source:
    for r in csv.DictReader(source):
        if r['Tag'][2:] in tags and r['Focal']:
            streams[r['Tag'], r['REC']].append(
                (D(r['TsTo']), r['Focal'], D(r['ICI1'] or 0)))
errors = defaultdict(list)
for (tag, rec), calls in streams.items():
    history = []
    cue = None
    if '--unique' in sys.argv and len({t for t, _, _ in calls}) < len(calls):
        continue
    for t, f, gap in sorted(calls, key=lambda c: (c[0], -D(c[1]), c[2])):
        if f == '0.0':
            cue = t, gap
            continue
        if cue and len(history) >= 2:
            (start, a), (last, b) = history[-2:]
            s, h = cue
            if (last < s and t-start <= 30 and start+a < t and last+b < t and
                    abs(a-b) >= D('.01') and s+h <= t-D('.3')):
                assert min(a,b,h,gap) > 0 and gap <= 1
                mid = (a+b)/2
                near = min((a,b), key=lambda x: abs(x-h))
                estimate = mid if h == mid else (near+mid)/2
                errors[tag].append([abs(gap-x)*1000 for x in (mid,b,estimate)])
        history.append((t,gap))
        cue = None
print(sum(map(len,errors.values())), len(errors))
for j in range(3):
    print(mean(mean(e[j] for e in group) for group in errors.values()))
