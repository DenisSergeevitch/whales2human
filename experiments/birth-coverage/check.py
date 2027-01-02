"""Upper bounds only. No tracks, no clock estimation, no inference of silence."""
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from zipfile import ZipFile

BOOK = "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625"
KEYS = "02cb704197fe2b8831eec1ba2b9e00d23821f9f540220cde39c621ea4c1e1d67"
WITH_LABELS = "845a4874148688a606ff8575d47db1b37e07956a2950793cd0b69972a6920db9"
ORIGIN = {277: -3070, 278: -1758, 279: -320, 280: 485, 281: 818,
          282: 1185, 283: 1618, 285: 2332, 292: 9800}
ZERO = 1688831145  # 2023-07-08 15:45:45 UTC


def data(root):
    book = root / "birth.xlsx"
    if hashlib.sha256(book.read_bytes()).hexdigest() != BOOK:
        raise ValueError("Check S05 supplement 1")
    rows = defaultdict(list)
    with ZipFile(book) as z:
        strings = [s.findtext("{*}t") for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        with z.open("xl/worksheets/sheet1.xml") as sheet:
            for _, row in ET.iterparse(sheet):
                if row.tag.endswith("}row") and int(row.get("r")) > 2:
                    name = strings[int(row[0].findtext("{*}v"))]
                    rows[int(name.split("-")[1])].append(F(row[3].findtext("{*}v")))
                    row.clear()
    matches = re.findall(r'ci-explorer-data-1-filename-key">(\d+)</div><div '
                         r'class="ci-explorer-data-2-duration">(\d+:\d+)</div><div '
                         r'class="ci-explorer-data-3-minutes-since">(-?[\d.]+) to ',
                         (root / "web").read_text(encoding="utf-8"))
    keys = "".join(f"{key} {duration}\n" for key, duration, _ in matches)
    if hashlib.sha256(keys.encode()).hexdigest() != KEYS:
        raise ValueError("Check Explorer clip metadata")
    labelled = "".join(f"{k} {d} {m}\n" for k, d, m in matches)
    if hashlib.sha256(labelled.encode()).hexdigest() != WITH_LABELS:
        raise ValueError("Check Explorer time labels")
    clips = []
    labels = []
    offsets = []
    for key, duration, label in matches:
        start = F(key) / 1000 - ZERO
        m, s = map(int, duration.split(":"))
        clips.append((start, start + m * 60 + s))
        labels.append((F(label) * 60, F(label) * 60 + m * 60 + s))
        offsets.append(start - F(label) * 60)
    print("Clips, start minus display (s)", len(clips), float(min(offsets)), float(max(offsets)))
    return rows, clips, labels


def isolated(events, d):
    return [t for t in events if all(abs(t - u) >= d for u in events if t != u)]


def bounds(events, clips, origin, d, expand, relaxed):
    candidates = events if relaxed else isolated(events, d)
    windows = {}
    for t in candidates:
        ranges = []
        for a, b in clips:
            lo = max(-60, a - expand + d - origin - t)
            hi = min(60, b + expand - d - origin - t)
            if lo <= hi:
                if ranges and lo <= ranges[-1][1]:
                    ranges[-1] = ranges[-1][0], max(hi, ranges[-1][1])
                else:
                    ranges.append((lo, hi))
        if ranges:
            windows[t] = ranges

    def count(shift):
        chosen = []
        for t, ranges in windows.items():
            if any(lo <= shift <= hi for lo, hi in ranges):
                if not chosen or t - chosen[-1] >= d:
                    chosen.append(t)
        return len(chosen)

    edges = {-60, 60}
    for ranges in windows.values():
        for edge in ranges:
            edges.update(edge)
    best = max(sorted(edges), key=count)
    stable = sum(r == [(-60, 60)] for r in windows.values())
    return count(0), len(windows), stable, count(best), best


def spot_check(events, clips):
    """Direct placement for the two illustrative common shifts."""
    for offset in (0, 3):
        hits = []
        for k, origin in ORIGIN.items():
            for t in isolated(events[k], F(70, 3)):
                v = t + origin + offset
                if any(min(v - a, b - v) >= F(70, 3) for a, b in clips):
                    hits.append((k, t))
        print("common shift", offset, "guarded", len(hits))
        if offset == 0:
            baseline = set(hits)
        else:
            print("gained", [(k, float(t)) for k, t in hits if (k, t) not in baseline],
                  "lost", len(baseline.difference(hits)))


def main(root):
    rows, clips, labels = data(root)
    events = {k: [y for x, y in pairwise(sorted(ts)) if y - x >= 10]
              for k, ts in sorted(rows.items())}
    print("marks, onsets", sum(map(len, rows.values())), sum(map(len, events.values())))
    spot_check(events, clips)
    print("file marks onsets isolated(70/3,20) nominal inside before buffers")
    for k, ts in events.items():
        raw = sum(any(a <= ORIGIN[k] + t <= b for a, b in clips)
                  for t in ts) if k in ORIGIN else "-"
        print(k, len(rows[k]), len(ts), len(isolated(ts, F(70, 3))),
              len(isolated(ts, 20)), raw)
    for d in (F(70, 3), 20):
        for source, film, expand in (("keys", clips, 0), ("relaxed", clips, 1),
                                     ("labels", labels, 0), ("labels", labels, 3)):
            print(source, "D", d, "expand", expand, "file nominal ever always max shift(s)")
            counts = []
            for k, origin in ORIGIN.items():
                *score, shift = bounds(events[k], film, origin, d, expand, source == "relaxed")
                counts.append(score)
                print(k, *score, f"{float(shift):.9f}")
            print("first seven", *map(sum, zip(*counts[:7])))
            print("all nine", *map(sum, zip(*counts)))
            print("without largest", sum(c[3] for c in counts) - max(c[3] for c in counts))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
