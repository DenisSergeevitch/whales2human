"""Forced-sorting secondary check for arbitrary three-receiver associations."""
from dataclasses import replace
from directions import Scenario, evaluate
from independent import verify as check, measurements

COMBINED = Scenario(14500, 15000, 5000, 3000, True)
ALL = (0, 1, 2)


def screen(stations, motion, arrivals, setting, keep=ALL):
    assert setting.surface
    ordered = list(zip(*(sorted(pair) for pair in zip(*arrivals))))
    strong = []
    limit = (setting.high * (setting.pick + 1) + 9999) // 10000
    for i in keep:
        observed = ordered[1][i] - ordered[0][i]
        error = motion[i] + 1 + setting.position + limit
        if observed * setting.low // 10000 > 2 * (error + stations[i][2]):
            strong.append(i)
    independent = measurements(stations, motion, setting)
    assert strong == [i for i in keep if independent(ordered[1][i] - ordered[0][i], i, i)[0] > 0]
    if len(strong) < 2:
        return "open", len(strong), None
    result, strict = evaluate(stations, motion, ordered, setting, strong)
    assert strict
    check(stations, motion, ordered, setting, strong, result, strict)
    return result[0].split("-")[0], len(strong), result
