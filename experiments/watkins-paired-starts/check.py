"""Two-pair candidate test on tape 84015. Python 3.10+, standard library."""
from bisect import bisect_left
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv
import gzip
import sys

root = Path(sys.argv[1])
pins = {
    '84015_12.csv.gz': '8507a6cb8e693d750dc68c9c3757e5911670f8594aa4a9e74a628c7655de062c',
    '84015_34.csv.gz': '4a96188940558a6d8b4f08560995c21b6ba760c2f63577c3d9b58138b9bc9052',
    'located.csv': 'bfea70415d036448cab3c0adf52f37cdda11e0cdd494a605a73a4f22eaa60422',
    'clicks.csv': '82a81364b206b595e8875e017ab8fa09cef456653edd88e1ecee5bc78b697a3c',
    'w04-order-align-anchors.csv': 'a593577259ff9bb3ef9b51be6765ea1268400467696a5acf1a401c43053aa0b0',
}


def rows(name):
    path = root/name
    if sha256(path.read_bytes()).hexdigest() != pins[name]:
        raise ValueError('Wrong input ' + name)
    with (gzip.open if name.endswith('.gz') else open)(path, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def us(s):
    return round(Decimal(s)*1000000)


def extract(pair):
    last, starts, times = {}, set(), []
    clicks = sorted((us(r['t_s']),r['source']) for r in rows('84015_'+pair+'.csv.gz'))
    for time, source in clicks:
        if source not in last or time-last[source] >= 600000:
            starts.add(time)
        last[source] = time
        times.append(time)
    return times, starts


def supported(candidates, other, radius):
    for time in candidates:
        j = bisect_left(other, time-radius)
        if j < len(other) and other[j] <= time+radius:
            yield time


def hits(ref, times, radius, shift):
    i = count = 0
    for x in ref:
        t = x + shift*1000000
        while i < len(times) and times[i] < t-radius:
            i += 1
        if i < len(times) and times[i] <= t+radius:
            count += 1
            i += 1
    return count


def compare(ref, methods, radius, show=False):
    scores = []
    for name, times in methods.items():
        matched = hits(ref,times,radius,0)
        controls = [hits(ref,times,radius,s) for s in (-20,-10,-5,5,10,20)]
        scores.append((matched,sum(controls)))
        if show:
            print(name, 'candidates',len(times),'unmatched',len(times)-matched,
                  'hits',matched,'shifted',controls,
                  'adjusted %',round(100*(matched-sum(controls)/6)/len(ref),3))
    baseline = scores[int(scores[1][0] >= scores[0][0])]
    extra = scores[-1][0]-baseline[0]
    moved = scores[-1][1]-baseline[1]
    return (100*extra/len(ref),100*moved/(6*len(ref)),
            100*(6*extra-moved)/(6*len(ref)),
            10*extra >= len(ref) and 20*moved <= 6*len(ref))


trust = {r['table']:r['trusted'] for r in rows('clicks.csv')}
assert trust['84015_12'] == trust['84015_34'] == 'yes'
x, a = extract('12')
y, b = extract('34')
lo = max(x[0],y[0])+20100000
hi = min(x[-1],y[-1])-20100000
trials = {}
for width in (50,25,100):
    eps = width*1000
    both = set(supported(a,y,eps)) | set(supported(b,x,eps))
    trials[width] = dict(zip(('12','34','union','supported'),map(sorted,(a,b,a|b,both))))

reference = sorted(us(r['start_s']) for r in rows('w04-order-align-anchors.csv') if r['tape']=='84015')
panel = [t for t in reference if lo <= t <= hi]
minutes = sorted({t//60000000 for t in panel})
print('anchors',len(reference),'used',len(panel),'range us',lo,hi,'minutes',minutes)
if not panel:
    sys.exit('inconclusive')
for width, methods in trials.items():
    print('radius ms',width)
    score = compare(panel,methods,width*1000,True)
    print('gain pp, extra control pp, adjusted gain pp, pass',*(round(v,3) for v in score[:3]),score[-1])
    tests = [compare([x for x in panel if x//60000000 != m],methods,width*1000) for m in minutes]
    print('drop minute ranges',[(round(min(v),3),round(max(v),3)) for v in list(zip(*tests))[:3]],
          'passes',sum(v[-1] for v in tests),'of',len(tests))

# This contextual check uses the marked answers. Candidate generation never does.
placed = list(rows('located.csv'))
u,v = [{r['coda']:int(r['start_kept']) for r in placed if r['table']=='84015_'+k} for k in ('12','34')]
print('placed overlap',len(u.keys() & v.keys()),
      sorted(Counter((u[j],v[j]) for j in u.keys() & v.keys()).items()))
