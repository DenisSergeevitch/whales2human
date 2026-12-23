"""Check the compatibility of Gulf click-table origins and published tag-off times."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
from statistics import median

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Local minutes from midnight. The 2003 tags came off the next day.
# Madsen et al. Table I. Second entries from Ward via #180, except the 165b decoy.
WINDOWS = {
    "sw03_165a": ((815, 966), 1819),
    "sw03_165b": ((818, 818+151), 1805),
    "sw02_254a": ((613, 669), 1305),
    "sw02_254b": ((628,), 1372),
    "sw02_254c": ((634,), 1376),
}


def read(path):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("unexpected click table")
        f.seek(0)
        next(f)
        values = {k: defaultdict(list) for k in WINDOWS}
        counts = defaultdict(Counter)
        for line in f:
            if b"sw03_165" not in line and b"sw02_254" not in line:
                continue
            _, sec, key, z = line.decode().split()
            key = key.strip('"')
            if key not in WINDOWS:
                continue
            counts[key]["rows"] += 1
            t = Decimal(sec) if sec != "NA" else Decimal("NaN")
            if not t.is_finite() or t < 0:
                counts[key]["invalid_time"] += 1
                continue
            depths = values[key][t]
            v = Decimal(z) if z != "NA" else Decimal("NaN")
            if v.is_finite():
                depths.append(v)
            else:
                counts[key]["invalid_depth"] += 1
    for key, rows in values.items():
        c = counts[key]
        print(key, "rows", c["rows"], "bad times", c["invalid_time"],
              "bad depths", c["invalid_depth"], "times", len(rows),
              "missing depth", sum(not x for x in rows.values()),
              "repeats", c["rows"]-c["invalid_time"]-len(rows),
              "conflicts", sum(len(set(x)) > 1 for x in rows.values()))
        yield key, {t: median(v) if v else None for t, v in rows.items()}


def count(times, limit):
    later = [t for t in times if t > limit]
    return len(later), len({int(t//60) for t in later})


def missed(intervals, width):
    """Maximize the number of disjoint, ordered intervals wholly inside width."""
    left = best = 0
    for right, (_, end) in enumerate(intervals):
        while left <= right and end-intervals[left][0] > width:
            left += 1
        best = max(best, right-left+1)
    return len(intervals)-best


def bounds(rows, deep, deeper, trimmed):
    # First black mark near 19:14 from #180. End 06:19 next day from Table I.
    available = 1819-(19*60+14)
    last = deep[-1]//3600
    groups = [("all", rows), ("deep", deep), ("deeper", deeper)]
    groups += [("trim_all", [t for t in rows if t//3600 != last]),
               ("trim_deep", trimmed), ("trim_deeper", [t for t in deeper if t//3600 != last])]
    for name, values in groups:
        minutes = defaultdict(list)
        values = sorted(values)
        for t in values:
            minutes[int(t//60)].append(t)
        # Count a minute as affected even if only one of its marks lies outside.
        bins = [(v[0], v[-1]) for v in minutes.values()]
        points = [(t, t) for t in values]
        for buffer in (0, 15, 30):
            width = (available+2*buffer)*60
            print("bound", name, buffer, "missed times", missed(points, width),
                  "of", len(points), "affected minutes", missed(bins, width), "of", len(bins))


def evaluate(tag, rows):
    starts, off = WINDOWS[tag]
    deep = sorted(t for t, z in rows.items() if z is not None and z > 100)
    deeper = [t for t in deep if rows[t] > 200]
    support = len({int(t//60) for t in deep})
    if support < 10:
        print(tag, "insufficient deep minutes", support)
        return None
    last_hour = int(deep[-1]//3600)
    trimmed = [t for t in deep if t//3600 != last_hour]
    span = (deep[-1]-deep[0])/60
    excess = span-(off-starts[0])
    bound = off+15-deep[-1]/60
    print(tag, "deep times", len(deep), "minutes", support,
          f"span minus duration {excess:.3f} latest origin {bound:.3f}",
          "last deep hour", last_hour)
    failures = []
    for start in starts:
        duration = (off-start)*60
        print(tag, "start", start, f"last minus off {(max(rows)-duration)/60:.3f}",
              f"deep minus off {(deep[-1]-duration)/60:.3f}")
        for buffer in (0, 1, 15, 30):
            limit = duration+buffer*60
            checks = [count(v, limit) for v in (rows, deep, deeper, trimmed)]
            print("buffer", buffer, *(f"{n}/{m}" for n, m in checks))
            if buffer == 15:
                failures.append(checks[1][1] >= 2)
    if tag == "sw03_165a":
        bounds(rows, deep, deeper, trimmed)
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clall", type=Path)
    args = parser.parse_args()
    print("past limit, times/minutes: all, >100, >200, >100 without last deep hour")
    flags = {key: evaluate(key, rows) for key, rows in read(args.clall)}
    a, b = flags["sw03_165a"], flags["sw03_165b"]
    if a is None or b is None:
        result = "inconclusive"
    else:
        result = "pass" if a == [False, True] and not b[0] else "fail"
        print("165b artificial shift rejected", b[1])
    print("2003 discrimination", result)
