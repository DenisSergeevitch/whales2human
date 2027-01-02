"""T-411. Look for the marked exchange at receivers excluded from assignment."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from runpy import run_path
from statistics import median

audit = run_path(str(Path(__file__).with_name("audit.py")))
near = audit["near"]
MS = 50
AFTER = "2023-12-19--22-20-00.flac"


def matches(seq, peaks, limit, width):
    """First four freeze the shift. Count every fit, including alternative peaks."""
    choices = [[v-t for v in near(peaks, t, limit)] for t in seq[:4]]
    # Restrict the product to offsets close to the first, then test full span.
    starts = [(u, *more) for u in choices[0]
              for more in product(*(near(c, u, width) for c in choices[1:]))
              if max(u, *more)-min(u, *more) <= width]
    if len(starts) != 1:
        print("starting quartets", len(starts))
        return {}
    offsets = starts[0]
    center = median(offsets)
    hits = {t: t+d for t, d in zip(seq, offsets)}
    counts = []
    for shift in range(-100, 101, 20):
        later = [near(peaks, t+center+shift*MS, width) for t in seq[4:]]
        counts.append((sum(len(v) == 1 for v in later), sum(len(v) > 1 for v in later)))
        if not shift:
            hits.update((t, v[0]) for t, v in zip(seq[4:], later) if len(v) == 1)
    print("first offsets ms", [d/MS for d in offsets], "later", len(seq)-4,
          "single/multiple (-100 to 100)", counts)
    return hits


def witness(root, log):
    files, rows = audit["read_log"](log)
    clip, = [name for name in files if name.endswith(".wav")]
    paths, links = defaultdict(set), []
    for status, a, b, *marks in rows[clip]:
        assert status == "scored"
        paths[a].update(p[0] for p in marks[:4])
        paths[b].update(p[0] for p in marks[4:])
        links.append([marks[i][0] for i in [6, 2, 7, 3, 8]])
    assert len(links) == 6 and len(paths) == 2

    boxes = root/"annotated_no_orca_clicks.csv"
    audit["check"](boxes)
    with boxes.open(encoding="utf-8-sig") as src:
        spans = [(float(r["onset"]), float(r["offset"])) for r in csv.DictReader(src)
                 if r["species"] == "sperm whale" and r["channelIndex"] == "1"]
    for key in sorted(paths):
        seq = sorted(paths[key])
        tagged = [(t, i) for t in seq for i, (start, end) in enumerate(spans)
                  if start-.002 <= t/50000 <= end+.002]
        print("root", key[0], "marks", len(seq), "distinct boxes", len({i for t, i in tagged}),
              "unmarked", sorted(set(seq)-{t for t, i in tagged}))

    for name in (clip, AFTER):
        extra = name == clip
        signals, _ = audit["detect"](root/name, fourth=extra)
        # 1325.14030 s after 21:55:13, or 161.85970 s before 22:20.
        clock = 0 if extra else 8092985
        for i, peaks in enumerate(signals):
            print("buoy A" if extra else f"bottom {i+1}", len(peaks))
            mapping = {}
            for key in sorted(paths):
                times = sorted(t-clock for t in paths[key])
                hits = matches(times, peaks, 5500 if extra else 500000, 200 if extra else 1000)
                mapping.update({k+clock: v for k, v in hits.items()})
            multiplicity = Counter(mapping.values())
            safe = {k: v for k, v in mapping.items() if multiplicity[v] == 1}
            print("reused", len(mapping)-len(safe), "smallest link per exchange (ms)",
                  [min(safe[v]-safe[u] for u, v in zip(s, s[1:]))/MS
                   if all(k in safe for k in s) else None for s in links])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    witness(args.root, args.log)
