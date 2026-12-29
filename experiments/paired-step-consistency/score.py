"""Audit dependencies between the two forecast directions. No raw output."""
import hashlib
import itertools
import math
import sys
from pathlib import Path

import rdata

minute = 600  # deciseconds


def load(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8":
        raise ValueError("Unexpected S160W release")
    constructors = dict(rdata.conversion.DEFAULT_CLASS_MAP)
    for cls in ("POSIXct", "POSIXt"):
        constructors[cls] = lambda values, attrs: values
    table = rdata.read_rda(path, constructor_dict=constructors)["mtab"]
    rows = {}
    fields = ["ind", "datetime", "depth_first", "BUZZ_pres", "SEL_max_incr"]
    for tag, time, depth, mark, level in table[fields].itertuples(index=False, name=None):
        target = rows.setdefault(str(tag), {})
        tick = round(float(time) * 10)
        assert tick not in target
        target[tick] = tuple(float(v) if str(v) != "<NA>" else math.nan
                             for v in (depth, mark, level))
    return rows


def passes(series):
    active = sorted(t for t, (_, _, level) in series.items() if level > 0)
    for _, run in itertools.groupby(enumerate(active), lambda x: x[1] - minute*x[0]):
        times = [t for i, t in run]
        if 35 <= len(times) <= 45:
            yield times[0], times[-1] + minute


def history(series, t, left):
    end = t - (t - next(iter(series))) % minute
    if end - 2*minute < left:
        return None
    depth = [series.get(end-j*minute, (math.nan,))[0] for j in range(3)]
    cues = [series.get(end-j*minute, (None, math.nan, math.nan)) for j in (2, 3, 4)]
    if not all(map(math.isfinite, depth)) or not all(c[1] in (0, 1) for c in cues):
        return None
    if not 0 < cues[0][2] < math.inf:
        return None
    d, e, f = depth
    return end, (d, d-e, e-f), int(cues[0][1])


def panel(data, tags):
    rows = []
    count = 0
    for a, b in itertools.product(*(passes(data[name]) for name in tags)):
        if max(abs(x-y) for x, y in zip(a, b)) > 2*minute:
            continue
        count += 1
        left, right = max(a[0], b[0]), min(a[1], b[1])
        for receiver, donor in itertools.permutations(tags):
            series = data[receiver]
            start = left + (next(iter(series)) - left) % minute
            for t in range(start, right-minute+1, 3*minute):
                inputs = {name: history(data[name], t, left) for name in tags}
                if not all(inputs.values()) or not math.isfinite(series.get(t+minute, (math.nan,))[0]):
                    continue
                rows.append((count, receiver, t+minute, inputs[donor][2], inputs))
    return count, rows


def check_coverage(rows):
    # Of the two lost-mark periods in #3980, only 244a is in this panel.
    from datetime import datetime
    def tick(hm):
        return round(datetime.fromisoformat("2019-09-02T" + hm + ":00+00:00").timestamp()*10)
    start, stop = tick("15:51"), tick("20:15")
    for _, receiver, endpoint, _, inputs in rows:
        if "sw19_244a" in inputs:
            end = inputs["sw19_244a"][0]
            last = endpoint if receiver == "sw19_244a" else end
            if end - 4*minute < stop and start <= last:
                raise ValueError("Overlaps the known missing marks on 244a")


def audit(rows, data, mark):
    # Index depth samples by which direction uses them.
    uses = set()
    for _, wearer, _, _, inputs in rows:
        for name, (end, _, _) in inputs.items():
            uses.update((name, end-j*minute, wearer == name) for j in range(3))
    total = own = reverse = both = 0
    for _, name, endpoint, marked, _ in rows:
        if marked != mark:
            continue
        total += 1
        flags = [(name, endpoint, same) in uses for same in (True, False)]
        # Independent check from the three numeric history features.
        found = [False, False]
        for _, wearer, _, _, inputs in rows:
            end, (depth, recent, prior), _ = inputs[name]
            age = end - endpoint
            if 0 <= age <= 2*minute:
                assert age % minute == 0
                rebuilt = depth - (recent if age else 0) - (prior if age == 2*minute else 0)
                assert abs(rebuilt - data[name][endpoint][0]) < 1e-8
                found[int(wearer != name)] = True
        assert flags == found
        own += flags[0]
        reverse += flags[1]
        both += all(flags)
    return total, own, reverse, both, own + reverse - both


data = load(Path(sys.argv[1]))
print("pair omitted-pass mark total own reverse both union")
for label, tags, expected in [
    ("241", ("sw19_241a", "sw19_241b"), (3, 77, 27)),
    ("244-245", ("sw19_244a", "sw19_245a"), (2, 49, 6)),
]:
    for tag in tags:
        assert len({t % minute for t in data[tag]}) == 1
    count, rows = panel(data, tags)
    actual = count, len(rows), sum(row[3] for row in rows)
    assert actual == expected, actual
    check_coverage(rows)
    for omit in range(count+1):
        kept = [row for row in rows if row[0] != omit]
        for mark in (1, 0):
            print(label, omit, mark, *audit(kept, data, mark))
