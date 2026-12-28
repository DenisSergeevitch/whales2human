"""Independent BLE half-angle prediction and within-date reassignment."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from math import asin, cos, dist, pi, radians, sin
from pathlib import Path
from statistics import mean, median
import sys
import runpy


def predict(a, b):
    return 2*868*1000/1500 * sin((b-a)/2) / cos((b+a)/2)


def audit(rows, tilt):
    u, v = radians(tilt), radians(125)
    vertical = (sin(u)*cos(v), sin(u)*sin(v), cos(u))

    def ray(h):
        y = h['y']
        dot = sum(x*w for x,w in zip(y, vertical)) / dist(y, (0,0,0))
        return asin(max(-1, min(1, dot))), h['lag']

    def shift(a, sign):
        return min(pi/2, max(-pi/2, a + sign*radians(3)))

    days = defaultdict(list)
    counts = Counter()
    for r in rows:
        pairs = []
        for (a,x),(b,y) in combinations(sorted(map(ray,r['alts'])), 2):
            order = 'tie' if x == y or a == b else 'right' if x > y else 'reverse'
            counts[order] += 1
            if a+b <= 0 or max(abs(a),abs(b)) >= pi/2:
                counts['invalid_'+order] += 1
                continue
            lag = (x-y)/1000
            corners = [predict(shift(a,i), shift(b,j)) for i,j in product((-1,1), repeat=2)]
            counts['inside_'+order] += int(min(corners) <= abs(lag) <= max(corners))
            pairs.append((predict(a,b), abs(lag), lag))
        if pairs:
            days[r['day']].append(pairs)
    print('lean', tilt, counts)
    daily = {}
    print('day queries pairs magnitude signed other_date_median exchanged')
    for day, groups in sorted(days.items()):
        baseline = median(z for d, g in days.items() if d != day for q in g for _,z,_ in q)
        scores = []
        for i, query in enumerate(groups):
            own = mean(abs(f-z) for f,z,_ in query)
            signed = mean(abs(f-s) for f,_,s in query)
            fixed = mean(abs(baseline-z) for _,z,_ in query)
            row = [own, signed, fixed]
            if len(groups) > 1:
                row.append(mean(mean(abs(f-z) for f,_,_ in query for _,z,_ in other)
                                for j,other in enumerate(groups) if j != i))
            scores.append(row)
        daily[day] = list(map(mean,zip(*scores)))
        print(day, len(groups), sum(map(len,groups)), *(round(x,6) for x in daily[day]))
    for label, series in [('all',list(daily.values())), ('contrast',[s for s in daily.values() if len(s)==4])]:
        print(label, len(series), list(map(mean,zip(*series))))
        for k in range(2,min(map(len,series))):
            omitted = [mean(s[k]-s[0] for j,s in enumerate(series) if j != i) for i in range(len(series))]
            print('gain after omissions', k, min(omitted), max(omitted))


if __name__ == '__main__':
    data = Path(sys.argv[1]).read_bytes()
    runpy.run_path(str(Path(__file__).with_name('id_raybuild.py')))['validate'](data)
    for lean in (1.7, 0):
        audit(json.loads(data), lean)
