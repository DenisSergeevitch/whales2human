"""Printed group labels on p. 17 of S5835W. Times in seconds."""
from itertools import product
from statistics import mean


def seconds(t):
    return int(t[:2])*3600 + int(t[2:])*60


def check():
    # First trio surfacing and common departure, four blocks from left to right.
    rows = [('1537', '1549'), ('1631', '1643'), ('1725', '1736'), ('1818', '1827')]
    surf, leave = zip(*[(seconds(s), seconds(d)) for s, d in rows])
    underwater = [s-d for s, d in zip(surf[1:], leave)]
    cycle = [s-u for s, u in zip(surf[1:], surf)]
    # Departures 2 and 3. No history at 1, no next surface for 4.
    print("submerged min", *[v/60 for v in underwater])
    print("surface period min", *[v/60 for v in cycle])
    for name, origin, intervals in [('departure', leave, underwater), ('surface', surf, cycle)]:
        errors = [(origin[i]+intervals[i-1]-surf[i+1])/60 for i in (1, 2)]
        print(name, "signed errors min", *errors, "MAE min", mean(map(abs, errors)))
    # Absolute error is convex. A maximum on this box occurs at a corner.
    for e in (0, 30, 60):
        bounds = []
        for shifts in product((-e, e), repeat=6):
            durations = [v+shifts[2*i+1]-shifts[2*i] for i, v in enumerate(underwater)]
            bounds.append(mean(abs(a-b)/60 for a, b in zip(durations, durations[1:])))
        print("label range +/- s", e, "max possible MAE saving min", max(bounds))


if __name__ == '__main__':
    check()
