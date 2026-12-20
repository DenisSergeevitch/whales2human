"""Replay the annotation audit from the pressure-defined windows and the small WhAM index."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blind import prepare, tail, miss_probability
from forecast import SEC as S, EARLY, EXTRA, LATE, checked, dialogues, sensor
from review import read, write
from timing import present

HERE = Path(__file__).resolve().parent


def ticks(value):
    return round(Decimal(value)*S)


def coverage(ranges, tag, clips):
    """Union on the recorder clock. Never sum overlapping WAV lengths."""
    pieces = sorted((max(a, x), min(b, y), i) for a, b in ranges
                    for x, y, i in clips[tag] if a < y and b > x)
    end = total = 0
    for a, b, _ in pieces:
        total += max(0, b - max(a, end))
        end = max(b, end)
    return total / S, " ".join(map(str, sorted({i for _, _, i in pieces})))


def flank(starts, center):
    return int(present(starts, center-300*S, center-60*S) or
               present(starts, center+60*S, center+300*S))


def strata(root, folder, groups):
    """Do the two crossing minutes have similar neighbouring annotation?"""
    counts = defaultdict(Counter)
    last_tag = None
    for r in read(folder / "directions.csv"):
        if not r["up"]:
            continue
        tag = r["tag"]
        if tag != last_tag:
            starts = sorted(c.times[0] for c in groups[tag])
            depth, pitch, step = sensor(root, tag)
            finite = np.isfinite(depth) & np.isfinite(pitch)
            last_tag = tag
        t, u = ticks(r["tau"]), ticks(r["up"])
        up, down = map(int, r["depth"].split())
        band = flank(starts, t), flank(starts, u)
        counts["both flanks searched", band].update(n=1, down=down, up=up)
        if all(0 <= j-300*S//step and j+300*S//step < len(finite)
               and finite[j-300*S//step:j+300*S//step+1].all() for j in (t//step, u//step)):
            counts["full sensor coverage", band].update(n=1, down=down, up=up)
            outside = present(starts, t-300*S, t-60*S), present(starts, u+60*S, u+300*S)
            counts["surface side only", outside].update(n=1, down=down, up=up)
    for method, band in sorted(counts):
        print(folder.name, method, band, dict(counts[method, band]))


def sides(folder, groups, other, clips):
    records = []
    for job in read(folder / "operator/key.csv"):
        if not job["kept_seconds"]:
            continue
        t = ticks(job["start_s"]) + 5*S
        tag, keep = job["tag"], job["kept_seconds"]
        side = {"down_post": "down", "up_pre": "up"}[job["window"]]
        bins = [(t+j*S, t+(j+1)*S) for j in map(int, keep.split())]
        fifths = [c.times[4] for c in groups[tag] if len(c.times) >= 5]
        any_click = [x for c in groups[tag] for x in c.times]

        def has(stamps):
            return int(any(a <= x < b for x in stamps for a, b in bins))

        seconds, files = coverage(bins, tag, clips)
        records.append(dict(event=job["event"], side=side, tag=tag, clip_id=job["clip_id"],
                            start_s=job["start_s"], end_s=job["end_s"], keep=keep,
                            matched_s=len(bins), positive=has(fifths), retagged=has(other[tag]),
                            any_click=has(any_click), minute=int(any(t <= x < t+60*S for x in any_click)),
                            audio_s=seconds, files=files))
    return sorted(records, key=lambda x: (x["event"], x["side"]))


def threshold(rows):
    """Fewest and most extra positive ascents to erase the equal-date contrast."""
    n = Counter(r["tag"] for r in rows if r["side"] == "up")
    difference = sum(Fraction(1 if r["side"] == "down" else -1, n[r["tag"]])
                     for r in rows if r["positive"])
    weights = [Fraction(1, n[r["tag"]]) for r in rows if r["side"] == "up" and not r["positive"]]
    for reverse in (True, False):
        remaining = difference
        for i, weight in enumerate(sorted(weights, reverse=reverse), 1):
            remaining -= weight
            if remaining <= 0:
                yield i
                break


def audit(root, run, out):
    groups = dialogues(root, {d[:3] for d in EARLY + LATE})
    groups.update(dialogues(root, {"103"}, EXTRA))
    other = defaultdict(list)
    for r in read(checked(root, EXTRA)):
        # Several retagged rows lack later intervals. Only require the first four here.
        if int(r["nClicks"]) >= 5:
            gaps = [ticks(r[f"ICI{i}"] or "0") for i in range(1, 5)]
            if min(gaps) > 0:
                other[r["Tag"][2:]].append(ticks(r["TsTo"]) + sum(gaps))
    clips = defaultdict(list)
    for r in read(HERE / "wham.csv"):
        clips[r["tag"]].append((ticks(r["start_s"]), ticks(r["end_s"]), int(r["clip"])))
    primary = run / "primary"
    windows = read(primary / "windows.csv")
    for w in windows:
        span = [(ticks(w["start_seconds"]), ticks(w["end_seconds_exclusive"]))]
        w["audio_s"], w["files"] = coverage(span, w["tag"], clips)
    rows = sides(primary, groups, other, clips)
    out.mkdir(parents=True, exist_ok=False)
    write(out / "windows.csv", windows)
    write(out / "sides.csv", rows)
    print("Wide windows with audio", [(w["window_id"], w["audio_s"]) for w in windows if w["files"]])
    for side in ("down", "up"):
        sub = [r for r in rows if r["side"] == side]
        print(side, len(sub), {k: sum(r[k] for r in sub) for k in
              ("matched_s", "positive", "retagged", "any_click", "minute", "audio_s")})
        unmarked = [r for r in sub if not r["positive"]]
        print("Unmarked sides, any mark in their full minute, any recovered audio",
              len(unmarked), sum(r["minute"] for r in unmarked), sum(bool(r["files"]) for r in unmarked))
        print("Marked sides changed with retagging", sum(r["positive"] != r["retagged"] for r in sub))
        print("Sides with audio (event, marked)", [(r["event"], r["positive"]) for r in sub if r["files"]])
    for name in ("primary", "alternate"):
        strata(root, run / name, groups)
    prepare(rows, out)
    print("Equal-date threshold range", *threshold(rows))
    print("Design only, zero detections given 10 misses, n=16 and 17", tail(0, 16), tail(0))
    print("With 80% sensitivity, n=17, minimum n at .05", miss_probability(17, .8),
          next(n for n in range(1, 71) if miss_probability(n, .8) <= .05))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "run", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    audit(args.inputs, args.run, args.out)
