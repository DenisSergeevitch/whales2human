"""Verify the proposed opposite orders directly. No search or optimization here."""
from datetime import datetime
import itertools
import math
from models import PAIRS


def proposed(n, row):
    # File epoch plus sample offset in ms, 705 minus 384. "clock" is in mark-centred time.
    x, y = row["sites"]
    epoch = lambda t: datetime.strptime(t["stamp"], "%Y%m%dT%H%M%SZ")
    return (epoch(y)-epoch(x)).total_seconds()*1000 + (y["ticks"][0]-x["ticks"][0])/16 + PAIRS[n]["clock"]


def verify(n, row, reads):
    """Maximum absolute errors per configuration, across all marks and all 36 lags."""
    param = PAIRS[n]
    assert max(map(abs, param["yaw"])) <= 10
    results = []
    for direction, w in zip((1, -1), param["worlds"], strict=True):
        dt = w[6]
        assert direction*dt >= 50 and all(40 <= w[j] <= 828 for j in (2, 5))
        plane, sphere, stamps, gaps, ranges = [], [], [], [], []
        for i, (site, measured) in enumerate(zip(row["sites"], reads, strict=True)):
            yaw = math.radians(param["yaw"][i])
            x, y, z = site["matrix"]
            X = [math.cos(yaw)*a-math.sin(yaw)*b for a, b in zip(x, y, strict=True)]
            Y = [math.sin(yaw)*a+math.cos(yaw)*b for a, b in zip(x, y, strict=True)]
            xs, ys = [q/1000 for q in site["mm"]]
            origin = (281*i, 0., 0.)
            dev = [(xs, 0., 0.), (0., 0., 0.), (0., ys, 0.)]
            sensors = [tuple(o+sum(a*b for a,b in zip(axes, q, strict=True))
                             for o, axes in zip(origin, (X, Y, z), strict=True)) for q in dev]
            arrival = []
            for j, p in enumerate(measured["pulses"]):
                point = w[3*j:3*j+3]
                r = math.dist(point, origin)
                ranges.append(r)
                assert math.dist(point[:2], origin[:2]) > 0
                unit = [(a-b)/r for a,b in zip(point, origin, strict=True)]
                arrival.append(j*dt+r/1.5+i*param["clock"])
                # A common absolute origin is free. Mark residuals include both picks.
                for off in (0, p["shift"]):
                    stamps.append((measured["gaps"][0]*j+off)/16-arrival[-1])
                linear = [sum((u-v)*b for u,v,b in zip(origin, s, unit, strict=True))*16/1.5
                          for s in sensors]
                exact = [math.dist(s, point)*16/1.5 for s in sensors]
                for lags in p["best"]:
                    for target, (a, b) in zip(lags, itertools.combinations(range(3), 2), strict=True):
                        plane.append(abs(linear[a]-linear[b]-target/16))
                        sphere.append(abs(exact[a]-exact[b]-target/16))
            gaps.extend(abs(arrival[1]-arrival[0]-t/16) for t in measured["gaps"])
        # Pick the common origin halfway between extreme residuals, with the two zeros tied.
        pick = (max(stamps)-min(stamps))/2
        assert len(stamps) == 8 and len(sphere) == len(plane) == 36
        if not (min(ranges) >= 100 and max(ranges) <= 2500 and max(plane+sphere) < .5
                and max(gaps) < 4 and pick < 2):
            raise ValueError((n, direction, max(plane), max(sphere), pick, max(gaps), ranges))
        results.append((dt, max(plane), max(sphere), max(gaps), pick, min(ranges), max(ranges)))
    return results
