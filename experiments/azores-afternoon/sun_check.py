"""T-2842, after the review: a third look at sun time, distance and missed whales. Uses the loader and the measure of hours.py,
the time zone database of Python and NOAA's short formula for the sun.  Needs numpy.   python3 -I sun_check.py MONICET"""
import collections as C, datetime as D, importlib.util, math, pathlib, sys
from zoneinfo import ZoneInfo
import numpy as np
spec = importlib.util.spec_from_file_location('hours', pathlib.Path(__file__).resolve().parent / 'hours.py')
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
E = [e for e in H.monicet(sys.argv[1], C.Counter()) if e['kind'] == 'sperm']; ZONE = ZoneInfo('Atlantic/Azores')

def sun(e):
    """Hour by the sun: 12 = sun highest."""
    u = e['t'].replace(tzinfo=ZONE).astimezone(D.timezone.utc); g = 2*math.pi/365*((u.date()-D.date(u.year, 1, 1)).days+.5)
    late = 229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    return u.hour+u.minute/60+e['p'][1]/15+late/60

P = C.defaultdict(lambda: ([], []))
for e in E:
    if H.half(e) is not None: P[e['day'], e['firm']][H.half(e)].append(e)
P = [v for v in P.values() if v[0] and v[1]]
morning, later = [e for v in P for e in v[0]], [e for v in P for e in v[1]]
print(len(P), 'pairs,', len(morning), 'and', len(later), 'meetings')
for name, v in (('before 12:00', morning), ('after 14:00', later)):
    print(name, 'is by the sun, 5%%, middle, 95%%: %.1f %.1f %.1f h' % tuple(np.percentile([sun(e) for e in v], (5, 50, 95))))
s = [sun(e) for e in later]; print('after 14:00: at 15 h by the sun or later', sum(x >= 15 for x in s), ', at 16 h or later', sum(x >= 16 for x in s))
middle = lambda v: (np.mean([e['p'][0] for e in v]), np.mean([e['p'][1] for e in v]))
print('km between the mean places of the two halves, quarter, middle, three quarters: %.1f %.1f %.1f' % tuple(np.percentile([H.km(middle(a), middle(b)) for a, b in P], (25, 50, 75))))
T = H.Table(E); weeks = np.unique(T.week); W = H.draw(weeks, np.random.default_rng(5), 4000); rng = np.random.default_rng(6)

def odds(y):
    up, down = T.weekly(y, weeks); lo, hi = H.ends(H.ratio(up, down, W)); return [math.exp(x) for x in (H.ratio(up, down), lo, hi)]

print('main %.2f (%.2f to %.2f)' % tuple(odds(H.big(T))))
for f in (.98, .97, .96, .95):
    r = []
    for _ in range(40):
        n = np.array([e['n']/f if b else e['n'] for e, b, _ in T.rows]); r.append(odds((np.floor(n)+(rng.random(len(n)) < n % 1) >= 4)*1.))
    print('afternoon crews wrote down %.2f of the whales: %.2f, upper end %.2f, 1.5 or more in %d of 40' % (f, *np.mean(r, 0)[[0, 2]], sum(x[2] >= 1.5 for x in r)))
