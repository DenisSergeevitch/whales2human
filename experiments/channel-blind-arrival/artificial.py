"""Artificial three-receiver arrays with controlled causal emissions."""
from itertools import permutations, product
from math import dist
from directions import SETTINGS, evaluate
from assignment import screen

RECEIVERS = [(0, 0, 5000), (30000, 0, 5000), (0, 600000, 5000)]
LEFT = (-2000000, 0, 100000)
RIGHT = (2000000, 0, 100000)


def simulate(first, second, delay, mask=0, speed=14691):
    values = []
    for row, (source, time) in enumerate(((first, 0), (second, delay))):
        arrivals = []
        for j, (x, y, z) in enumerate(RECEIVERS):
            if mask & (1 << (3 * row + j)):
                z = -z
            arrivals.append(time + round(10000 * dist(source, (x, y, z)) / speed))
        values.append(arrivals)
    return values


def examples():
    motion = [0] * 3
    causes = ((LEFT, LEFT, 25000), ((0, 0, 100000), (146910, 0, 100000), 100000),
              (LEFT, RIGHT, 3000000))
    count = 0
    for first, second, delay in causes:
        for mask in range(64):
            stamps = simulate(first, second, delay, mask)
            result, _ = evaluate(RECEIVERS, motion, stamps, SETTINGS["surface"])
            assert result[0] == "open"
            count += 1
        for key in ("direct", "slow", "fast", "wide", "interval"):
            setting = SETTINGS[key]
            if setting.high < 14691 and delay == 100000:
                continue
            stamps = simulate(first, second, delay, speed=setting.high)
            result, _ = evaluate(RECEIVERS, motion, stamps, setting)
            assert result[0] == "open"
            count += 1
    opposite, _ = evaluate(RECEIVERS, motion, simulate(LEFT, RIGHT, 0), SETTINGS["direct"])
    assert opposite[0] == "order" and opposite[1] != "open"
    result, strict = evaluate(RECEIVERS, motion, simulate(LEFT, RIGHT, 70000), SETTINGS["direct"])
    assert strict and result[0].startswith("direction-") and result[1] == "order"

    direct = simulate((0, 0, 100000), (146910, 0, 100000), 100000)
    surface = simulate((0, 0, 100000), (146910, 0, 100000), 100000, 63)
    paths = direct + surface
    options = list(permutations(range(3), 2))
    for shift in range(len(options)):
        choice = [options[(shift + i) % len(options)] for i in range(3)]
        columns = list(zip(*[[paths[k][i] for k in p] for i, p in enumerate(choice)]))
        assert screen(RECEIVERS, motion, columns, SETTINGS["surface"])[0] == "open"
        count += 1
    for pattern in product((0, 1), repeat=3):
        rows = [[direct[k ^ v][i] for i, v in enumerate(pattern)] for k in (0, 1)]
        assert screen(RECEIVERS, motion, rows, SETTINGS["surface"])[0] == "open"
        count += 1
    print("Artificial causal and assignment examples retained", count)
