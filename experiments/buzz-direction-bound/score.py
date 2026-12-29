"""Panel reconstruction from #4482 by @loglapa. Test all positive weights."""
import hashlib
import itertools
import math
import sys
from fractions import Fraction as Q
from statistics import mean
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


def sign(x):
    return int(x > 0) - int(x < 0)


def contrast(records, unit):
    # Each record is pass, baseline residual, and proposed direction.
    groups = sorted({s for s, _, _ in records})
    parts = [[(r, Q(sign(d)) if unit else d) for s, r, d in records if s == key]
             for key in groups]
    slope = mean(mean(abs(d) if r == 0 else -sign(r)*d for r, d in part)
                 for part in parts)
    first = min([Q(1)] + [r/d for part in parts for r, d in part if r*d > 0])
    # Compute the loss itself, with no derivative formula.
    def loss(w):
        return sum((sum(abs(r-w*d) for r, d in part) / len(part)
                    for part in parts), Q(0)) / len(parts)
    base = loss(Q(0))
    probe = first/2
    assert (loss(probe)-base)/probe == slope
    return slope, loss(Q(1, 2))-base


def audit(data, label, tags, expected, midpoint):
    count, rows = panel(data, tags)
    check_coverage(rows)
    assert (count, len(rows), sum(row[3] for row in rows)) == expected
    cases = []
    counts = [0]*4
    for s, receiver, t, mark, inputs in rows:
        other = next(tag for tag in tags if tag != receiver)
        a = Q(inputs[other][1][1])
        b = Q(inputs[receiver][1][1])
        r = Q(data[receiver][t][0])-Q(data[receiver][t-minute][0])-b
        d = (a-b)*mark
        if mark:
            index = 3 if not d else 2 if not r else int(r*d < 0)
            counts[index] += 1
        cases.append((s, r, d))
    print(label, "toward away on-target unchanged", *counts)
    for omit in range(count+1):
        kept = [row for row in cases if row[0] != omit]
        slope, extra = contrast(kept, False)
        unit, _ = contrast(kept, True)
        if not omit:
            assert round(float(extra), 6) == midpoint
        print(label, omit, *(f"{float(x):+.6f}" for x in (extra, slope, unit)),
              slope < 0, unit < 0)


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    print("pair omit midpoint-extra slope sign-slope possible sign-possible")
    audit(data, "241", ("sw19_241a", "sw19_241b"), (3, 77, 27), 3.768870)
    audit(data, "244-245", ("sw19_244a", "sw19_245a"), (2, 49, 6), 1.345046)
