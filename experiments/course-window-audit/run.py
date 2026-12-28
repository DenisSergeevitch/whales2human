"""Synthetic eligibility stress test. Reads no event list or clicks."""
from math import radians, sin, cos, atan2, degrees

def vote(b, change, symmetric):
    angles = [b] * 10 + [b + change] * (10 if symmetric else 0)
    p = degrees(atan2(sum(sin(radians(t)) for t in angles),
                      sum(cos(radians(t)) for t in angles)))
    ok = p >= 15 and all(abs(sin(radians(t-p))) >= sin(radians(.5))
                         for t in (b+2, b-4))
    # Equal weights and short arcs. Both steps always exceed half a degree.
    assert ok == (b + (change/2 if symmetric else 0) >= 15)
    return int(ok)

for symmetric in (True, False):
    print('symmetric' if symmetric else 'past central position')
    for change in (0, -2, 2):
        bs = [12.25 + i*.5 for i in range(14)]
        flips = [b for b in bs if vote(b,change,symmetric) != vote(b,0,symmetric)]
        print(change, sum(vote(b,change,symmetric) for b in bs), 'of', len(bs), 'switch at', flips)

course, pace = {}, {}
for move in range(240):
    a, z = (100+move)%240, (101+move)%240
    if abs(a-100) < 20:
        continue
    mid = 2*round(z/2)
    if 60 <= mid <= 180 and abs(z-1-100) >= 20:
        course[move] = any(abs(mid+k-100) <= 10 for k in (-60,0,60))
    if a >= 31 and a+17 <= 240:
        pace[move] = a-31 <= 100 < a-16
assert course[59] and pace[25]
for name, windows in [('course',course), ('pace before',pace)]:
    print(name, sum(windows.values()), 'intersections in',len(windows),'eligible shifts')
    print('shifts',*[k for k,v in windows.items() if v])
