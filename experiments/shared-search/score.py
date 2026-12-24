"""T-610. Five-second body direction after a single train on two tags."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree

SEC = 10**9
# Add offset in hundredths of a second to the right tag (#429).
PAIRS = [("sw14_119a", "sw14_119b", 187017), ("sw15_061b", "sw15_061c", 383384),
         ("sw15_078a", "sw15_078c", 246684), ("sw15_090a", "sw15_090b", 144972),
         ("sw15_091a", "sw15_091b", 201147)]
RELEASE = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
PINS = {f: h for h, f in map(str.split, Path(__file__).parents[1].joinpath("inputs.sha256")
                             .read_text(encoding="utf8").splitlines())}
PINS.update({
    "S06/sw15_061cprh10.mat": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
})


def checked(root, name):
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Wrong input version: {name}")
    return path


def clicks(root, pairs):
    lookup = {f'"{tag}"'.encode(): tag for a, b, _ in pairs for tag in (a, b)}
    marks, totals = defaultdict(dict), Counter()
    with checked(root, "clall.txt").open("rb") as stream:
        next(stream)
        for n, line in enumerate(stream, 2):
            _, t, label, _ = line.split()
            if label in lookup:
                tag = lookup[label]
                totals[tag] += 1
                marks[tag].setdefault(round(Decimal(t.decode()) * SEC), n)
    for tag in lookup.values():
        print(tag, "marks", totals[tag], "duplicate times", totals[tag] - len(marks[tag]))
    return {k: np.array(sorted(v.items()), dtype=np.int64).T for k, v in marks.items()}


def matches(x, y):
    """Search seven-gap vectors once, then test actual and displaced clocks."""
    def regular(t):
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t), 7)
        i = np.flatnonzero(((gaps >= SEC // 5) & (gaps <= 3 * SEC // 2)).all(axis=1))
        return i, cKDTree(gaps[i])

    left, a = regular(x)
    right, b = regular(y)
    # All ns differences here are exactly representable in double precision.
    links = a.query_ball_tree(b, 2_000_000, p=np.inf)
    i = np.repeat(left, [len(js) for js in links])
    j = right[[k for js in links for k in js]]
    dt = x[i] - y[j]
    decoys = [np.count_nonzero(abs(dt - s * SEC) <= 3 * SEC)
              for s in range(-150, 151, 30) if s]
    hits = abs(dt) <= 3 * SEC
    return sorted((max(x[l+7], y[r+7]) + SEC, l, r)
                  for l, r in zip(i[hits], j[hits])), decoys


def select(x, y, links, audit):
    """A rival can only veto an issue once its two eighth clicks are known."""
    arrivals = defaultdict(list)
    for t, i, j in links:
        arrivals[0, i].append(t - SEC)
        arrivals[1, j].append(t - SEC)
    last = prev = -10**15
    bout = 0
    for t, i, j in links:
        bout += int(t - prev > 15 * SEC)
        prev = t
        if any(len(v) > 1 and v[1] <= t for v in [arrivals[0, i], arrivals[1, j]]):
            audit["ambiguous"] += 1
        elif min(x[i], y[j]) <= last or t - last < 5 * SEC:
            audit["too_close"] += 1
        else:
            last = t
            yield bout, t, i, j


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def angle(x, y):
    return np.degrees(np.arccos(np.clip((x * y).sum(axis=-1), -1, 1)))


def toward(start, goal):
    dot = start @ goal
    tangent = goal - dot * start
    if np.linalg.norm(tangent) < 1e-12:
        return start
    step = np.radians(min(5, 0.1 * angle(start, goal)))
    return np.cos(step) * start + np.sin(step) * unit(tangent)


def sensor(root, tag):
    f = checked(root, f"S06/{tag}prh10.mat")
    d = loadmat(f, variable_names=["fs", "p", "pitch", "head"], squeeze_me=True)
    if d["fs"] != 10:
        raise ValueError("Expected 10 Hz")
    stop = (RELEASE[tag[-4:]] - 30) * 10 if tag[-4:] in RELEASE else None
    z, p, h = (d[k][:stop] for k in ("p", "pitch", "head"))
    return np.column_stack((np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p), z))


def samples(traces, marks, times, offsets, yaw):
    """Both tags on the same comparison clock. No centered smoothing."""
    states = []
    for side, (trace, times_seen, offset) in enumerate(zip(traces, marks, offsets)):
        ticks = (times - offset) // (SEC // 10)
        data = trace[ticks[:, None] - np.arange(10)].mean(axis=1)
        if side and yaw:
            r = np.radians(yaw)
            data[:, :2] = data[:, :2] @ [[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]]
        data[:, :3] = unit(data[:, :3])
        count = np.searchsorted(times_seen, times, "right") - np.searchsorted(
            times_seen, times - 10 * SEC, "right")
        states.append(np.column_stack((data, count)))
    return np.stack(states, axis=1)  # times x tag x (body axis, depth, click count)


def forecast(series):
    # Rows are t+5, t, t-5, ..., t-185. Controls end no later than t-5.
    now = series[1:-1]
    change = now - series[2:]
    features = np.column_stack(((now / [.5, .5, .5, 100, 10]).reshape(len(now), -1),
                                (change[:, :, :4] / [.2, .2, .2, 5]).reshape(len(now), -1),
                                angle(now[:, 0, :3], now[:, 1, :3]) / 30))
    d2 = ((features[2:] - features[0]) ** 2).sum(axis=1)
    k = np.argsort(d2, kind="stable")[:5] + 3
    current = series[1, :, :3]
    future = series[0, :, :3]
    history = unit(current + (series[k-1, :, :3] - series[k, :, :3]).mean(axis=0))
    result = {"neighbors_s": " ".join(str(5 * (i - 1)) for i in k)}
    for b in (0, 1):
        a = 1 - b
        adjusted = toward(history[b], current[a])
        persist = angle(current[b], future[b])
        base = angle(history[b], future[b])
        cue = angle(adjusted, future[b])
        # Post-score diagnostic. Is the capped turn useful on a simpler baseline?
        simple = angle(toward(current[b], current[a]), future[b])
        result.update({f"{key}{b}": v for key, v in [
            ("stay", persist), ("history", base), ("cue", cue), ("save", base - cue),
            ("simple", simple),
            ("closer", angle(current[b], current[a]) - angle(future[b], current[a]))]})
    return result


SCENARIOS = {"main": (0, 0, 0), "early15": (15, 0, 0), "early30": (30, 0, 0),
             "yaw-10": (0, -10, 0), "yaw+10": (0, 10, 0),
             "tick-2": (0, 0, -2), "tick+2": (0, 0, 2)}


def cases(root, pair, data):
    a, b, delta = pair
    offset = delta * (SEC // 100)
    x, lx = data[a]
    y, ly = data[b]
    y = y + offset
    traces = [sensor(root, tag) for tag in (a, b)]
    links, decoys = matches(x, y)
    audit = Counter(candidates=len(links))
    audit["exact_gap_copies"] = sum(np.array_equal(np.diff(x[i:i+8]), np.diff(y[j:j+8]))
                                    for _, i, j in links)
    print(a, "shift counts", *decoys)
    for bout, t, i, j in select(x, y, links, audit):
        initial = min(x[i], y[j])
        ticks = [(t - origin) // (SEC // 10) for origin in (0, offset)]
        if any(k < 2610 or not np.isfinite(z[k-2610:k+1]).all()
               for k, z in zip(ticks, traces)):
            audit["history_missing"] += 1
            continue
        if any(k+50 >= len(z) or not np.isfinite(z[k+1:k+51]).all()
               for k, z in zip(ticks, traces)):
            audit["followup_missing"] += 1
            continue
        audit["kept"] += 1
        # A pre-prefix turn ends strictly before the earliest first mark.
        past = samples(traces, [x, y], initial - 1 - np.array([5, 0])*SEC, [0, offset], 0)
        row = dict(day=a[5:8], bout=bout, line0=lx[i], line1=ly[j],
                   end0=lx[i+7], end1=ly[j+7])
        for side in (0, 1):
            goal = past[0, 1-side, :3]
            row[f"prior{side}"] = angle(past[0, side, :3], goal) - angle(past[1, side, :3], goal)
        for variant, (lead, yaw, shift) in SCENARIOS.items():
            times = t + (np.arange(5, -186, -5) - lead)*SEC
            offsets = [0, offset - shift * (SEC // 10)]
            if any((times[0] - o) // (SEC // 10) >= len(z)
                   for o, z in zip(offsets, traces)):
                audit[variant + "_missing"] += 1
                continue
            series = samples(traces, [x, y], times, offsets, yaw)
            if not np.isfinite(series).all():
                audit[variant + "_missing"] += 1
                continue
            yield dict(row, variant=variant, **forecast(series))
    print(a, dict(audit))


def bounds(rows):
    """Average the extrema, or take extrema after averaging within each bout."""
    groups = defaultdict(list)
    for row in rows:
        s = np.array([row["save0"], row["save1"]])
        loss = [[row[key + str(j)] for j in range(2)] for key in ("stay", "history", "cue")]
        gains = np.subtract(loss[0], loss[2])
        simple = [row["simple0"], row["simple1"]]
        groups[row["day"], row["bout"]].append(
            [*sorted(s), *s, *np.mean(loss, axis=1), *sorted(gains),
             *gains, *np.subtract(loss[0], simple), np.mean(simple)])
    days = defaultdict(list)
    for (day, _), values in groups.items():
        m = np.mean(values, axis=0)
        for start in (2, 9, 11):  # fixed role within bout
            m[start:start+2] = sorted(m[start:start+2])
        days[day].append(m)
    return np.mean([np.mean(v, axis=0) for v in days.values()], axis=0)


def report(rows):
    main = [r for r in rows if r["variant"] == "main"]
    bouts = Counter((r["day"], r["bout"]) for r in main)
    print("Bouts", sorted(bouts.items()))
    print("Sample n | flexible low high | fixed/bout low high | equal-role stay history cue"
          " | flexible vs stay low high | fixed vs stay low high"
          " | fixed simple turn vs stay low high | equal-role simple error")

    def show(name, subset):
        if subset:
            print(name, len(subset), *(f"{v:.6f}" for v in bounds(subset)))

    for day in sorted({r["day"] for r in main}):
        show(day, [r for r in main if r["day"] == day])
        show("omit-" + day, [r for r in main if r["day"] != day])
    for variant in SCENARIOS:
        show(variant, [r for r in rows if r["variant"] == variant])
    first = {}
    for r in main:
        first.setdefault((r["day"], r["bout"]), r)
    show("first", list(first.values()))
    # Post-score influence check, without retuning either forecast.
    for key in first:
        other = [r for r in main if (r["day"], r["bout"]) != key]
        show("drop-" + "-".join(map(str, key)), other)
        show("first-drop-" + "-".join(map(str, key)), [r for k, r in first.items() if k != key])
    for key in ("prior", "closer", "save"):
        print(key, "number of favorable assignments per issue",
              sorted(Counter(int(r[key+"0"] > 0) + int(r[key+"1"] > 0) for r in main).items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--april", action="store_true", help="score only the spent April pair")
    parser.add_argument("--rows", type=Path, help="write locators, both assignments and errors")
    args = parser.parse_args()
    pairs = PAIRS[-1:] if args.april else PAIRS[:-1]
    data = clicks(args.root, pairs)
    rows = [r for p in pairs for r in cases(args.root, p, data)]
    report(rows)
    if args.rows and rows:
        with args.rows.open("w", newline="", encoding="utf8") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
