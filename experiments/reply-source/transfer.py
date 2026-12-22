"""T-1199. Source audit on two tags, then a separate anonymous T-357 replay."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import may_join as may
import sensor_shape as sensor

r = SimpleNamespace(**runpy.run_path(str(ROOT / "clarification-repeat/repair.py")))
RATE = 60000


def load(root, details):
    primary = may.load_s04(root)
    sheets = primary | may.load_s04(root, screen_only=True)
    by_clip = {}
    for rec, sheet in sheets.items():
        calls = []
        for v in sheet["rows"]:
            times = [round(t*r.S) for t in v["times"]]
            gaps = tuple(b-a for a, b in pairwise(times))
            assert len(times) == v["size"] and min(gaps) > 0
            f = v["focal"]
            assert f in (0, 1, "")
            role = -1 if f == "" else int(f)
            calls.append(r.Call((rec, v["line"]), sheet["date"], sheet["tag"],
                                rec, role, role, times[0], len(times), gaps))
        by_clip[rec] = sorted(calls, key=lambda x: (x.start, x.row))
        if details:
            print("VIEW", rec, sheet["date"], "launch" if rec in primary else "duplicate",
                  "marks_ns", min(x.start for x in calls), max(x.end for x in calls),
                  "codas", len(calls), "clicks", sum(x.n for x in calls),
                  "focal", dict(Counter(x.focal for x in calls)))
    # Use the physical tag for disputed credit and the clip for collisions.
    # Comparing different clips' local seconds would invent overlaps.
    raw = [x for calls in by_clip.values() for x in calls]
    collisions, proxy = set(), set()
    for calls in by_clip.values():
        hits, other = r.screens(raw, calls)
        collisions.update(hits)
        proxy.update(other)
    return by_clip, set(primary), collisions, proxy


def pulse(data, sample):
    ratio, clipped, _ = sensor.measure(sensor.cut(data, sample, RATE), RATE)
    return float(ratio), bool(clipped)


def support(a, b, audio, shift=0):
    positions = 0
    for i in range(3):
        measurements = [pulse(audio[c.file], c.marks[i]+shift) for c in (a, b)]
        positions += all(ratio >= 3 and not clip for ratio, clip in measurements)
    return positions


def quality(seq, collision, proxy):
    for i, x in enumerate(seq):
        if not x.complete or x.row in collision or (x.focal == 1 and x.row in proxy):
            return False
        if i and not 100*r.MS <= x.start-seq[i-1].end <= 10*r.S:
            return False
        if any(x.focal != y.focal and r.copy(x, y) for y in seq[:i]):
            return False
    return True


def paired(root, clips, collision, proxy, details):
    calls, audio = sensor.may_inputs(root / "S04")
    for (left, right), links in sensor.links(calls, details):
        x, y = clips[left], clips[right]
        index = {c.row: i for rows in (x, y) for i, c in enumerate(rows)}
        good = {}
        for a, b, _ in links:
            if a.role == b.role:
                continue
            ij = index[a.key], index[b.key]
            good[ij] = a.role, support(a, b, audio), support(a, b, audio, 1800)
            if details:
                print("LINK", a.key, b.key, "a_focal clean shifted", *good[ij])
        print("paired", left, right, "complementary", len(good),
              "supported / shifted", sum(g[1] >= 2 for g in good.values()),
              sum(g[2] >= 2 for g in good.values()))
        for i, j in sorted(good):
            if (i-1, j-1) in good:
                continue
            run = []
            while (i, j) in good:
                run.append((x[i].row[1], y[j].row[1], "a" if good[i, j][0] else "b"))
                i, j = i+1, j+1
            print("continuous", run)
        for n in (2, 3, 5):
            counts = Counter()
            for i, j in sorted(good):
                seq = [good.get((i+k, j+k)) for k in range(n)]
                if None in seq:
                    continue
                counts["adjacent"] += 1
                if any(a[0] == b[0] for a, b in pairwise(seq)):
                    continue
                counts["alternating"] += 1
                views = (x[i:i+n], y[j:j+n])
                if not all(quality(v, collision, proxy) for v in views):
                    continue
                counts["quality"] += 1
                if all(g[1] >= 2 for g in seq):
                    counts["audio"] += 1
                    w = tuple(views[0 if seq[0][0] else 1])
                    if n >= 3:
                        first = r.classify(w[:3])
                        print("paired first", first.rows, first.cue, first.outcome)
                        if n == 5 and (first.cue, first.outcome) == ("short", "slow"):
                            print("paired second", r.classify(w))
            print(n, "adjacent alternating quality audio",
                  *(counts[k] for k in ("adjacent", "alternating", "quality", "audio")))

def show(cases, details):
    for day in ["all"] + sorted({t.window[0].day for t in cases}):
        for cue in ("short", "equal", "long"):
            sub = [t for t in cases if t.cue == cue and day in ("all", t.window[0].day)]
            print(day, cue, "n repeat slow fast briefer", len(sub),
                  *(sum(t.score(k) for t in sub) for k in ("repeat", "slow", "fast")),
                  sum(t.window[1].duration < t.window[0].duration for t in sub))
    for t in cases:
        if details or t.outcome == "slow":
            print("CASE", t.rows, t.cue, t.outcome,
                  [x.n for x in t.window], [x.duration for x in t.window])


def coverage(clips, panel, collision, proxy, first):
    # The cue uses only the first two counts. Eligibility (including any
    # disputed assignments or collisions) is a retrospective screen.
    kept = {t.rows[:2]: t.cue for t in first}
    seen = Counter()
    for rec in sorted(panel):
        rows = clips[rec]
        for j, (a, b) in enumerate(pairwise(rows)):
            if (a.focal, b.focal) != (1, 0) or not quality((a, b), collision, proxy):
                continue
            cue = "short" if b.n < a.n else "long" if b.n > a.n else "equal"
            if j+2 == len(rows):
                reason = "end"
            elif rows[j+2].focal != 1:
                reason = "role"
            elif not 100*r.MS <= rows[j+2].start-b.end <= 10*r.S:
                reason = "pause"
            elif (a.row, b.row) not in kept:
                reason = "screen"
            else:
                assert kept[a.row, b.row] == cue
                reason = "return"
            seen[cue, reason] += 1
    assert sum(v for (_, key), v in seen.items() if key == "return") == len(first)
    print("B0 by cue", sorted(seen.items()))


def single(clips, panel, collision, proxy, details):
    sample = [x for rec in sorted(panel) for x in clips[rec]]
    print("launch", len(panel), len(sample), sum(x.n for x in sample),
          "focal", dict(Counter(x.focal for x in sample)),
          "disputed wearer", sum(x.focal == 1 and x.row in proxy for x in sample),
          "collision", sum(x.row in collision for x in sample))
    first, fives = r.select(sample, False, collision, proxy, details)
    second = [t for t in fives if t.window[1].n < t.window[0].n]
    coverage(clips, panel, collision, proxy, first)
    show(first, details)
    print("all slow fives", len(fives), "second", len(second))
    for t in fives:
        print("FIVE", t.rows, t.cue, t.outcome)
    days = sorted({x.day for x in sample})
    for cases, cue, outcome in ((first, "short", "slow"), (second, "match", "switch"),
                                (first, "long", "slow")):
        r.compare(cases, cue, outcome, days, False, details)

    # After the first recount. All three are labelled wearer. Apply the
    # cross-role copy veto to the middle mark as if it were the other role.
    same = []
    for rec in sorted(panel):
        rows = clips[rec]
        for triple in zip(rows, rows[1:], rows[2:]):
            a, b, c = triple
            if (all(x.focal == 1 for x in triple) and quality(triple, collision, proxy)
                    and not r.copy(a, b) and not r.copy(b, c)):
                same.append(r.classify(triple))
    print("same wearer")
    show(same, details)


def challenge(root, clips):
    name = "sw143a_Coda_8"
    path = "S04/" + name + ".flac"
    if sha256((root/path).read_bytes()).hexdigest() != sensor.manifest("may-audio.sha256")[path]:
        raise ValueError(path)
    data, rate = sf.read(root/path)
    assert rate == RATE and data.ndim == 1
    rows = {x.row[1]: x for x in clips[name]}
    original = tuple(rows[i] for i in (3, 4, 6))
    peaks = []
    print("candidate", name, "samples", len(data))
    for x in original:
        marks = [round(t*RATE/r.S) for t in accumulate(x.gaps, initial=x.start)]
        found = []
        for mark in marks:
            ratio, clipped = pulse(data, mark)
            decoy, _ = pulse(data, mark+1800)
            win = data[mark-120:mark+121]
            peak = mark-120+int(np.argmax(abs(win-win.mean())))
            found.append(peak)
            noise = np.std(data[mark-1200:mark-300])
            check = abs(data[mark-601:mark+602]-win.mean())
            outside = abs(np.arange(mark-600, mark+601)-peak) > 120
            local = (check[1:-1] >= check[:-2]) & (check[1:-1] > check[2:])
            strengths = np.where(outside & local, check[1:-1], 0.)
            alt = int(strengths.argmax())
            rival = noise > 0 and strengths[alt] >= 3*noise
            print("click", x.row[1], mark, "peak offset", peak-mark,
                  "ratio clip shifted rival", round(ratio, 2), int(clipped),
                  round(decoy, 2), "offset", mark+alt-600-peak if rival else None)
        peaks.append(x._replace(start=round(found[0]*r.S/RATE),
                                gaps=tuple(round((v-u)*r.S/RATE) for u, v in pairwise(found))))
    for label, w in (("marks", original), ("peaks", tuple(peaks))):
        a, b, c = w
        p, q = r.variation(a, c)
        print(label, r.classify(w).outcome, "durations ns", *(x.duration for x in w),
              "min gaps ns", min(a.gaps), min(c.gaps), "TV", round(p/q, 7))
        for u, v in pairwise(w):
            pause = v.start-u.end
            print("pause ns, ±20 ms range", pause, pause-20*r.MS, pause+20*r.MS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    clips, primary, collision, proxy = load(args.root, args.details)
    paired(args.root, clips, collision, proxy, args.details)
    single(clips, primary, collision, proxy, args.details)
    single(clips, primary.difference(may.DISPUTED), collision, proxy, args.details)
    challenge(args.root, clips)
