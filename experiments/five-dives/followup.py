"""Post hoc checks for #4616. Compare annotation counts and stress-test timing alone."""

from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def focal_counts(rows):
    counts = defaultdict(Counter)
    for row in rows:
        if row["Focal"] == "1.0" and row["IDN"] in {"5987", "5981"}:
            counts[row["IDN"], row["Tag"]][int(row["nClicks"])] += 1
    return counts


def histories(root, dives):
    path = root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != S19A:
        raise ValueError("check S19A release")
    with path.open(encoding="utf-8-sig") as f:
        counts = focal_counts(csv.DictReader(f))
    with match.checked(match.EXPERIMENTS / "behaviour-labels/deployments.csv").open() as f:
        off = {r["tag"]: int(r["off_whale_s"]) for r in csv.DictReader(f)}
    earlier = [t for t in off if t.startswith(("sw14_", "sw15_"))]
    print("2014-15 deployments by deep dive count", len(earlier), Counter(len(dives[t]) for t in earlier))
    print("ID tag deep before_removal focal_rows annotated_clicks clicks_per_row")
    for (whale, short), sizes in sorted(counts.items()):
        # Only the four focal tags in this check have to resolve uniquely.
        tag, = [t for t in off if t.endswith("_" + short[2:])]
        complete = sum(end < off[tag] for _, end in dives[tag])
        print(whale, tag, len(dives[tag]), complete, sizes.total(),
              sum(k * n for k, n in sizes.items()), dict(sizes))


def window(times, start, end):
    selected = times[(times >= start) & (times < min(start + 600, end))]
    train = match.train(selected)
    if match.eligible(train):
        return match.ticks(train[0] - 1000 * start)
    return None


def tag_windows(root, dives):
    labels = {"sw16_133a": "sw16_133a", "sw16_134ad": "sw16_134a"}
    times = defaultdict(list)
    with match.checked(root / "S429C/clall.txt").open() as f:
        next(f)
        for line in f:
            if "sw16_13" in line:
                _, t, label, _ = line.split()
                tag = labels.get(label.strip('"'))
                if tag:
                    times[tag].append(float(t))
    windows = defaultdict(dict)
    for tag in labels.values():
        marks = np.asarray(times[tag])
        for start, end in dives[tag]:
            for delay in (0, 800, 1400, 2000):
                ticks = window(marks, start + delay, end)
                if ticks is not None:
                    windows[delay][tag, start] = ticks
    return windows


def shuffled(boat, width, rng):
    gaps = np.diff(boat)
    groups = [gaps[i:i + width] for i in range(0, len(gaps), width)]
    order = rng.permutation(len(groups))
    return np.r_[0, np.cumsum(np.concatenate([groups[i] for i in order]))]


def score(boat, windows):
    reverse = boat[-1] - boat[::-1]
    wins = {key: match.fit(boat, t)["main"][0] for key, t in windows.items()}
    best = max(wins, key=wins.get)
    hits = wins.pop(best)
    rival = max(wins.values())
    back = max(match.fit(reverse, t)["main"][0] for t in windows.values())
    lead = hits - max(rival, back)
    enough = 5 * hits >= 3 * len(boat)
    return best, hits, rival, back, enough, enough and 5 * lead >= len(boat), lead / len(boat)


def main(root):
    dives = defaultdict(list)
    with match.checked(match.EXPERIMENTS / "labels-use/dives.csv").open() as f:
        for r in csv.DictReader(f):
            if int(r["max_depth_m"]) >= 200:
                dives[r["tag"]].append((int(r["start_s"]), int(r["end_s"])))
    histories(root, dives)
    windows = tag_windows(root, dives)
    boats = {}
    for i, (_, times) in enumerate(match.boat_files(root), 1):
        train = match.train(times, boat=True)
        if match.eligible(train):
            boats[i] = train[0] - train[0][0]
    if len(boats) != 12 or len(windows[0]) != 11:
        raise ValueError("check the original file and dive inventory")

    rng = np.random.default_rng(4616)
    print("delay width file draw N tag start H A R hit timing lead_pp")
    for delay, width in [(800, 0), (1400, 0), (2000, 0), (0, 1), (0, 5)]:
        results = []
        for i, boat in boats.items():
            for draw in range(1, 11 if width else 2):
                b = shuffled(boat, width, rng) if width else boat
                key, h, a, r, hit, passed, lead = score(b, windows[delay])
                results.append((hit, passed, lead))
                print(delay, width, i, draw, len(b), *key, h, a, r, int(hit), int(passed), 100 * lead)
        hits, passes, leads = zip(*results)
        print("delay, width, dives, trials, hits, passes, max lead pp", delay, width, len(windows[delay]),
              len(results), sum(hits), sum(passes), 100 * max(leads), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
