"""Keep station positions fixed across two distinct explanations."""
from collections import Counter
from decimal import Decimal as D, localcontext
from pathlib import Path
import sys

from fits import run


def window(x, stations):
    return (1000 <= x[2] <= 2000000 and
            all(abs(4*x[k]-sum(y[k] for y in stations)) <= 100000000
                for k in (0,1)))


def verify(points, times, stations, marks):
    """Integer squared ranges in mm and us, then a direct travel-time check."""
    def squared(a, b):
        return sum((x-y)**2 for x,y in zip(a,b))

    assert squared(*points)*10**6 > 100*(times[1]-times[0])**2
    for row in (0,1):
        for i in range(4):
            q = marks[i][row]-times[row]
            d = squared(points[row],stations[row*4+i])*10**8
            assert q >= -1000
            assert (14691*max(0,q-1000))**2 <= d <= (14691*(q+1000))**2

    with localcontext() as ctx:
        ctx.prec = 70
        def distance(u,v):
            return sum((D(x)/1000-D(y)/1000)**2 for x,y in zip(u,v)).sqrt()
        assert distance(*points) > D('0.00001')*abs(times[1]-times[0])
        for i, receiver in enumerate(stations):
            row = i//4
            delay = distance(receiver,points[row])*10**6/D('1469.1')
            assert abs(times[row]+delay-marks[i%4][row]) <= 1000


class Check:
    def __init__(self):
        self.by_date = {}

    def __call__(self, clocks, case, before, fit):
        pair, marks, samples, _, _ = case
        point, shifts, moved, _ = fit
        assert not any(moved)
        corrected = [tuple(a+b for a,b in zip(p,shifts[i%4]))
                     for i,p in enumerate(samples)]
        count = self.by_date.setdefault(pair.group[2],Counter())
        count['tried'] += 1
        rival = clocks.locations(pair,corrected)
        if not rival:
            return

        a,t,b,u = rival
        verify([a,b],[t,u],corrected,marks)
        count['same'] += 1
        count['prior-separate'] += before['distinct'] != '-'
        count['unchanged'] += not any(any(s) for s in shifts)
        count['window'] += all(window(x,receivers) and window(point,receivers)
                               for x,receivers in ((a,corrected[:4]),(b,corrected[4:])))

    def report(self):
        for day,row in [*sorted(self.by_date.items()),
                        ('all',sum(self.by_date.values(),Counter()))]:
            print(day, *(key+'='+str(row[key]) for key in
                          ('tried','same','prior-separate','unchanged','window')))


if __name__ == '__main__':
    check = Check()
    run(Path(sys.argv[1]), Path(sys.argv[2]), check)
    check.report()
