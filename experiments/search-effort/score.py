"""T-687. Predict the other wearer's ten-second acceleration variability."""
import argparse
import csv
import hashlib
from collections import Counter
from dataclasses import dataclass, replace
from math import ceil, log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Second tag seconds + offset in hundredths of a second = first tag seconds.
PAIRS = [
    ("sw14_119a", "sw14_119b", 187017), ("sw15_061b", "sw15_061c", 383384),
    ("sw15_078a", "sw15_078c", 246684), ("sw15_090a", "sw15_090b", 144972),
]
APRIL = ("sw15_091a", "sw15_091b", 201147)
RELEASE = {"061b": 26830, "078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}
# First native 10 Hz sample after each gap, following ../ascent_steps.py.
SEAM = {"sw15_078c": 163456, "sw15_091a": 64324}
NS = 10**9
PINS = {name: key for key, name in (line.split() for line in
        Path(__file__).with_name("inputs.sha256").read_text().splitlines())}


def verified(root, name):
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Wrong version of {name}")
    return path


def read_clicks(root, pairs):
    selected = {f'"{tag}"'.encode(): [] for a, b, _ in pairs for tag in (a, b)}
    with verified(root, "clall.txt").open("rb") as stream:
        next(stream)
        for line, row in enumerate(stream, 2):
            _, seconds, tag, depth = row.split()
            if tag in selected:
                selected[tag].append((round(float(seconds)*NS), line, float(depth)))
    return {tag.decode().strip('"'): rows for tag, rows in selected.items()}


@dataclass
class Tag:
    name: str
    time: np.ndarray
    line: np.ndarray
    depth: np.ndarray
    pitch: np.ndarray
    norm: np.ndarray | None
    summaries: dict | None = None


def read_tag(root, name, rows):
    data = loadmat(verified(root, f"S06/{name}prh10.mat"), squeeze_me=True,
                   variable_names=["fs", "p", "pitch", "A"])
    stop = (RELEASE[name[-4:]] - 30)*10 if name[-4:] in RELEASE else None
    depth, pitch, accel = [data[key][:stop] for key in ("p", "pitch", "A")]
    if data["fs"] != 10 or depth.shape != pitch.shape or accel.shape != (len(depth), 3):
        raise ValueError(f"Unexpected movement data on {name}")
    ticks, line, z = map(np.array, zip(*rows))
    times, first = np.unique(ticks, return_index=True)
    index = ticks // (NS//10)
    ok = (index >= 0) & (index < len(depth)) & np.isfinite(z)
    delta = np.abs(depth[index[ok]] - z[ok])
    if not np.isfinite(delta).all() or not len(delta) or np.median(delta) > 2:
        raise ValueError(f"Check clock on {name}")
    print(name, "marks", len(rows), "unique", len(times), "depth checks", len(delta),
          "median and p95 m", np.round(np.percentile(delta, [50, 95]), 5))
    return Tag(name, times, line[first], depth, pitch, np.linalg.norm(accel, axis=1))


def shared_ends(x, y, wide=False):
    """Later end of each similar run. A veto starts only once both runs exist."""
    n, radius, tol = (4, 5*NS, 5_000_000) if wide else (5, 3*NS, 3_000_000)
    x0, y0 = x[:1-n], y[:1-n]
    left = np.searchsorted(y0, x0-radius)
    right = np.searchsorted(y0, x0+radius, side="right")
    count = right-left
    i = np.repeat(np.arange(len(count)), count)
    j = np.repeat(left - (np.cumsum(count)-count), count) + np.arange(len(i))
    dx, dy = np.diff(x), np.diff(y)
    match = np.ones(len(i), dtype=bool)
    for k in range(n-1):
        match &= np.abs(dx[i+k] - dy[j+k]) <= tol
    return np.sort(np.maximum(x[i[match]+n-1], y[j[match]+n-1]))


def tempo(tag, cutoff):
    """Right endpoints, in local nanoseconds. Return cue and source locators."""
    left, right = tag.time.searchsorted([cutoff-20*NS, cutoff], side="right")
    left = max(1, left)
    if right <= left:
        return "few"
    gaps = np.diff(tag.time[left-1:right])
    if np.min(gaps) <= 5_000_000:
        return "close"
    good = np.flatnonzero((gaps >= NS//5) & (gaps <= 3*NS//2))
    ends = tag.time[left+good]
    mid = ends.searchsorted(cutoff-10*NS, side="right")
    if min(mid, len(good)-mid) < 5 or ends[-1] < cutoff-2*NS:
        return "few"
    early, late = np.median(gaps[good[:mid]]), np.median(gaps[good[mid:]])
    return (log(early/NS), log(early/late), tag.line[left+good[-1]], len(good),
            good[-1] == len(gaps)-1)


def activity(tag, end, size=100):
    if tag.summaries is not None:
        return tag.summaries[end, size]
    values = tag.norm[end-size+1:end+1]
    if len(values) != size or not np.isfinite(values).all():
        return np.nan
    sd = np.std(values)
    return log(sd) if sd > 0 else np.nan


def motion(tag, end, size=100):
    speed = (tag.depth[end] - tag.depth[end-size]) * 10 / size
    return [tag.depth[end], tag.pitch[end], speed, abs(speed), activity(tag, end, size)]


@dataclass
class Trial:
    date: str
    b: str
    t: int
    a_line: int
    b_line: int
    x: list
    self_cue: float
    cue: float
    repeat: float
    before: float
    target: float


def clock(name, step):
    """Gap in local elapsed milliseconds, open between consecutive samples."""
    if not step or name not in SEAM:
        return None
    at = SEAM[name]*100
    return at-100, at+step


def tick(ms, gap, step):
    if gap and ms >= gap[1]:
        ms -= step
    return ms//100


def build(first, second, offset, lead=5, wide=False, verbose=False, strict=False,
          step=0, capture=None):
    day = first.name[5:8]
    # 091a search times already include the missing seconds. Only 078c
    # search times need the same step as the corresponding sensor samples.
    if step and second.name == "sw15_078c":
        times = second.time.copy()
        times[times >= SEAM[second.name]*(NS//10)] += step*10**6
        second = replace(second, time=times)
    tags = first, second
    gaps = [clock(tag.name, step) for tag in tags]
    ends = shared_ends(first.time, second.time + offset * (NS//100), wide)
    stop = min(len(tag.depth)*100 + origin + (step if gap else 0)
               for tag, origin, gap in zip(tags, (0, offset*10), gaps))
    counts = Counter(missing=0, nonfinite=0, constant=0)
    records = []
    largest_gap = 0
    for t in range(ceil((offset+6000)/1000)*10, ceil(stop/1000), 10):
        counts["grid"] += 2
        local = t*1000, t*1000-offset*10
        if any(gap and ms-60000 < gap[1] and ms+10000 > gap[0]
               for ms, gap in zip(local, gaps)):
            counts["break"] += 2
            continue
        u = (t-lead)*NS
        last = ends.searchsorted(u, side="right")
        if last and ends[last-1] > u-30*NS:
            counts["copy"] += 2
            continue
        rates = tempo(first, u), tempo(second, u-offset*(NS//100))
        if "close" in rates or "few" in rates:
            counts["close" if "close" in rates else "few"] += 2
            continue
        if strict and not all(rate[4] for rate in rates):
            continue
        issue = [tick(ms, gap, step) for ms, gap in zip(local, gaps)]
        if capture:
            for tag, i in zip(tags, issue):
                capture(tag, i)
        cut = [i-10*lead for i in issue]
        depths = [tag.depth[j] for tag, j in zip(tags, cut)]
        separation = abs(depths[0]-depths[1])
        features = [motion(tag, j-100) + motion(tag, j) + [rate[0]]
                    for tag, j, rate in zip(tags, cut, rates)]
        for a, b in ((0, 1), (1, 0)):
            recipient, i, j = tags[b], issue[b], cut[b]
            if min(*depths, recipient.depth[i]) < 100:
                counts["shallow"] += 1
                continue
            x = features[b] + motion(recipient, i, 50) + features[a] + [separation]
            repeat = activity(recipient, i)
            before = activity(recipient, j-100) - activity(recipient, j-200)
            if not np.isfinite(x + [repeat, before]).all():
                counts["history"] += 1
                continue
            target = activity(recipient, i+100)
            if not np.isfinite(target):
                window = recipient.norm[i+1:i+101]
                if len(window) < 100:
                    counts["missing"] += 1
                elif not np.isfinite(window).all():
                    counts["nonfinite"] += 1
                else:
                    counts["constant"] += 1
                continue
            records.append(Trial(day, recipient.name, t, rates[a][2], rates[b][2],
                                 x, rates[b][1], rates[a][1], repeat, before, target))
            largest_gap = max(largest_gap, separation)
            counts["scored"] += 1
            counts["gaps"] += rates[a][3]
    if verbose:
        print(day, "runs", len(ends), dict(counts), "grid times scored",
              len({r.t for r in records}), "max depth gap m", round(largest_gap, 1))
    return records


def ridge(train, test, y, days):
    """Equal date weights. Return predictions and the last slope in input units."""
    _, idx, sizes = np.unique(days, return_inverse=True, return_counts=True)
    w = 1 / (len(sizes)*sizes[idx])
    center, offset = w @ train, w @ y
    scale = np.sqrt(w @ ((train-center)**2))
    scale[scale == 0] = 1
    z = (train-center)/scale
    gram = z.T @ (w[:, None]*z)
    beta = np.linalg.solve(gram + .01*np.eye(len(scale)), z.T @ (w*(y-offset))) / scale
    return offset + (test-center) @ beta, beta[-1]


def arrays(rows):
    return (np.array([r.date for r in rows]), np.array([r.x for r in rows]),
            np.array([r.self_cue for r in rows]), np.array([r.cue for r in rows]),
            np.array([r.target for r in rows]))


def forecast(rows, label, *, april=False, distinct=False, plant=False, out=None):
    days, x, self_cue, cue, y = arrays(rows)
    if plant:
        y += log(1.1)/log(2)*cue
    context = np.column_stack((x, self_cue))
    # B contributes 5 values per motion block (three blocks) and an earlier gap.
    models = {"own": np.column_stack((x[:, :16], self_cue)), "no_self": x,
              "context": context, "plus": np.column_stack((context, cue))}
    dates = ["091"] if april else sorted(set(days))
    losses, slopes = [], []
    details = []
    for day in dates:
        test = days == day
        train = ~test
        if distinct:
            exclude = {"119": [], "078": ["090"], "090": ["078"], "091": ["119"]}
            train &= ~np.isin(days, ["061", *exclude[day]])
        pred = {"repeat": np.array([r.repeat for r in rows if r.date == day])}
        for key, features in models.items():
            pred[key], slope = ridge(features[train], features[test], y[train], days[train])
            if key == "plus":
                slopes.append(slope)
        losses.append([np.mean((p-y[test])**2) for p in pred.values()])
        diff = (pred["context"]-y[test])**2 - (pred["plus"]-y[test])**2
        if out:
            print(day, len(diff), "MSE", np.round(losses[-1], 8), "A slope", round(slopes[-1], 7),
                  "wins ties losses", *(np.sum(f(diff, 0)) for f in (np.greater, np.equal, np.less)))
            for j, i in enumerate(np.flatnonzero(test)):
                r = rows[i]
                details.append(dict(date=day, B=r.b, t=r.t, lastA=r.a_line, lastB=r.b_line,
                                    cue=r.cue, self_cue=r.self_cue, before=r.before,
                                    target=y[i], **{k: p[j] for k, p in pred.items()}, gain=diff[j]))
    if out:
        with out.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=details[0].keys())
            writer.writeheader()
            writer.writerows(details)
    mean = np.mean(losses, axis=0)
    print(label, "n", sum(np.isin(days, dates)), "MSE", np.round(mean, 8),
          "saving %", round(100*(1-mean[-1]/mean[-2]), 5),
          "positive slopes", int(np.sum(np.array(slopes) > 0)), "/", len(dates))
    return mean[-2]-mean[-1]


def rotations(rows, observed):
    days, x, own, cue, y = arrays(rows)
    blocks = {}
    for i, r in enumerate(rows):
        blocks.setdefault((r.b, r.t//600), []).append(i)
    rng = np.random.default_rng(20261221)
    # Each column holds one rotation. A circular offset of zero is possible.
    moved = np.empty((len(rows), 999))
    for ids in blocks.values():
        shift = rng.integers(len(ids), size=999)
        moved[ids] = cue[ids][(np.arange(len(ids))[:, None]-shift) % len(ids)]
    dates = sorted(set(days))
    context = np.column_stack((x, own))
    gains = np.zeros(999)
    for day in dates:
        test = days == day
        train = ~test
        target, d = y[train], days[train]
        p, _ = ridge(context[train], context[test], target, d)
        baseline = np.mean((y[test]-p)**2)
        for i, altered in enumerate(moved.T):
            features = np.column_stack((context, altered))
            p, _ = ridge(features[train], features[test], target, d)
            gains[i] += (baseline-np.mean((y[test]-p)**2))/len(dates)
    print("rotated gain p05, p50, p95", np.percentile(gains, [5, 50, 95]),
          "at least observed", int(sum(gains >= observed)), "/ 999")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", type=Path, required=True)
    parser.add_argument("--april", action="store_true")
    parser.add_argument("--corrected", action="store_true", help="restore sensor gaps from #429")
    args = parser.parse_args()
    if args.rows.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Choose an output path outside the repository")
    pairs = PAIRS + ([APRIL] if args.april else [])
    marks = read_clicks(args.data, pairs)
    tags = {k: read_tag(args.data, k, v) for k, v in marks.items()}

    def collect(chosen, step=11230 if args.corrected else 0, **options):
        return [r for a, b, delay in chosen
                for r in build(tags[a], tags[b], delay, step=step, **options)]

    print("MSE order: repeat own no_self context plus")
    rows = collect(pairs, verbose=True)
    gain = forecast(rows, "primary", april=args.april, out=args.rows)
    identified = [r for r in rows if r.date != "061"]
    forecast(identified, "distinct", april=args.april, distinct=True)
    if args.april:
        if args.corrected:
            other = [r for r in rows if r.date not in ("078", "091")]
            for march in (9000, 11230, 13000, 17000):
                dev = other + collect([PAIRS[2]], step=march)
                forecast(dev, f"March {march} ms")
                for april in (11230, 11268):
                    forecast(dev + collect([APRIL], step=april),
                             f"April {march}/{april} ms", april=True)
            return
        a, b, delay = APRIL
        for change in (-1127, 1127):
            shifted = collect([(a, b, delay+change)], verbose=True)
            forecast([r for r in rows if r.date != "091"] + shifted, f"shift {change}", april=True)
        return
    for omit in sorted({r.date for r in rows}):
        forecast([r for r in rows if r.date != omit], "omit "+omit)
    forecast(collect(PAIRS, wide=True), "wider veto")
    forecast(collect(PAIRS, strict=True), "last observed gap regular")
    longer = collect(PAIRS, lead=10)
    forecast(longer, "10 s lead")
    common = {(r.b, r.t) for r in rows} & {(r.b, r.t) for r in longer}
    for data, label in ((rows, "5 s"), (longer, "10 s")):
        forecast([r for r in data if (r.b, r.t) in common], "common "+label)
    forecast(rows, "plant", plant=True)
    rotations(rows, gain)


if __name__ == "__main__":
    main()
