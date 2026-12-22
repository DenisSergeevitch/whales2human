"""W02, March 31 and March 2. Replay the original decisions before testing sensitivity."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations
from math import floor
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from openpyxl import load_workbook
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dive
import paired_descent as paired

MARCH31 = (2472, 2552)
MARCH2 = (232, 514, 1197)
S81 = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
MANIFEST = "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def gaps(r):
    return tuple(D(str(r[f"ICI{k}"])) for k in range(1, 5))


def onset(r):
    return D(str(r["TsTo"]))


def clicks(r):
    intervals = (D(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
    return list(accumulate(intervals, initial=onset(r)))


def check_overlap(calls):
    by_row = {i: clicks(c) for i, c in calls.items() if c["REC"].startswith("sw061b")}
    for i in MARCH2:
        first = by_row[i][:5]
        other = [(t, j) for j, seq in by_row.items() if j != i for t in seq]
        inside = Counter(j for t, j in other if first[0] <= t <= first[-1])
        closest = min(abs(t-s) for t, _ in other for s in first)
        print(i, "other marks by row", dict(inside), "nearest ms", closest*1000,
              "competing within 2 ms", closest < D(".002"))


def compare_copies(root, calls):
    path = root / "S81A/Shane_Annotations.xlsx"
    check(sha256(path.read_bytes()).hexdigest() == S81, "Check S81A")
    book = load_workbook(path, read_only=True, data_only=True)
    values = iter(book["AllCodas"].values)
    fields = next(values)
    sheets = {i: dict(zip(fields, row)) for i, row in enumerate(values, 2)}
    book.close()
    other = root / "retagged/codas.csv"
    check(sha256(other.read_bytes()).hexdigest() == paired.HASHES["retag.csv"], "Check S19A")
    for label, source in (("S01", calls), ("S81A", sheets), ("S19A", read(other))):
        print(label, "March 2 tag keys", sorted({r["REC"][:6] for r in source.values()
                                                if str(r["REC"]).startswith("sw061")}))
        if source is calls:
            continue
        for i in MARCH31 + MARCH2:
            c = calls[i]
            hits = [j for j, r in source.items() if r["REC"] == c["REC"]
                    and abs(onset(r)-onset(c)) <= D(".001")]
            if not hits and c["REC"] == "sw061b003":
                # Two related exports shorten some recording keys. Do not
                # choose among starts on the basis of the gaps under test.
                def nearby(table, t):
                    return [k for k, r in table.items() if str(r["REC"]).startswith("sw061b")
                            and abs(onset(r)-t) <= D(".001")]
                near = nearby(source, onset(c))
                if len(near) == 1 and source[near[0]]["REC"] == "sw061b00" and (
                        nearby(calls, onset(source[near[0]])) == [i]):
                    print(i, label, "no exact REC, unique onset", c["REC"], "→ sw061b00")
                    hits = near
            if len(hits) != 1:
                print(i, label, "no unique copy", hits)
                continue
            r = source[hits[0]]
            print(i, label, hits[0], "same onset, count and gaps",
                  onset(c) == onset(r), int(c["nClicks"]) == int(r["nClicks"]), gaps(c) == gaps(r))


def other_view(i, calls, openings):
    """Find the second start before inspecting the target's inter-click intervals."""
    by_offset = defaultdict(list)
    for b in openings["090b"]:
        if b.row == i:
            continue
        for a in openings["090a"]:
            if max(abs(x-y) for x, y in zip(a.gaps, b.gaps)) < .002:
                by_offset[round(b.times[0]-a.times[0])].append((a.row, b.row))
    bins = sorted(by_offset.values(), key=len, reverse=True)
    if not bins or len(bins[0]) < 5 or (len(bins) > 1 and len(bins[0]) == len(bins[1])):
        return None
    multiplicity = Counter(j for pair in bins[0] for j in pair)
    t = onset(calls[i])
    neighbors = sorted((abs(onset(calls[b])-t), a, b) for a, b in bins[0]
                       if multiplicity[a] == multiplicity[b] == 1 and abs(onset(calls[b])-t) <= 120)
    if len(neighbors) < 3:
        return None
    offset = median(onset(calls[b])-onset(calls[a]) for _, a, b in neighbors[:3])
    # Include even starts too short to score when checking uniqueness.
    candidates = [j for j, r in calls.items() if r["REC"].startswith("sw090a")
                  and abs(onset(r)-(t-offset)) <= D(".100")]
    print(i, "local anchors", len(neighbors), [(a,b) for _,a,b in neighbors[:3]],
          "offset", offset, "candidates", candidates)
    if len(candidates) != 1 or int(calls[candidates[0]]["nClicks"]) < 5:
        return None
    j = candidates[0]
    diffs = [(a-b)*1000 for a,b in zip(gaps(calls[j]), gaps(calls[i]))]
    print(i, "a row", j, "start residual ms", (onset(calls[j])-t+offset)*1000,
          "span ms", sum(gaps(calls[j]))*1000, "gap deltas ms", *diffs)
    return sum(gaps(calls[j]))


def score(events, changes):
    # changes maps the S01 row to (speed, sound, away). Never change membership.
    dates = defaultdict(list)
    speed = sound = 0
    for i, r in events.items():
        v, f, y = changes.get(i, (r["descending"], r["fast"], r["away"]))
        speed += int(v == y)
        sound += int(f == y)
        dates[r["date"]].append(int(v == y) - int(f == y))
    equal = mean(Fraction(sum(xs), len(xs)) for xs in dates.values())
    return (f"{speed}:{sound}/{len(events)}, pp pooled {100*(speed-sound)/len(events):+.3f}, "
            f"dates {float(100*equal):+.3f}")


def pressure_grid(raw, calls, rows, events, targets):
    raw[0] = raw[1]
    z = np.full_like(raw, np.nan)
    z[4:] = np.median(sliding_window_view(raw, 5), axis=1)
    visits = np.flatnonzero(sliding_window_view(z <= 10, 50).all(axis=1))
    grid = {k: {} for k in range(-10, 11)}
    for i in rows:
        c = calls[i]
        t, span = float(onset(c)), sum(map(float, gaps(c)))
        a, b = round(10*(t-6)), round(10*(t-1))
        fifth = floor(10*(t+span))
        if i in targets:
            pos = visits.searchsorted(fifth)
            delay = (visits[pos]-fifth)/10 if pos < len(visits) else None
            print(i, "observed return seconds", delay)
        speeds = {}
        for k, updates in grid.items():
            j = fifth+k
            if not (a+k >= 4 and j+12050 <= len(z) and z[j] > 10):
                check(k != 0, f"Lost original case {i}")
                continue
            runs = sliding_window_view(z[j:j+12050], 50)[:12000]
            margin = np.min(np.max(runs, axis=1)) - 10
            speeds[k] = (z[b+k]-z[a+k])/5
            updates[i] = (int(speeds[k] >= .9), int(span < .5), int(margin > 0))
            if k == 0:
                check(updates[i] == tuple(events[i][f] for f in ("descending", "fast", "away")),
                      f"Baseline mismatch at {i}")
                print(i, "depth at click five, minimum peak minus 10 m", z[j], margin)
        print(i, "speed at -1,0,+1 sample", *(speeds[k] for k in (-1,0,1)),
              "range", min(speeds.values()), max(speeds.values()),
              "closest index shift", min(speeds, key=lambda k: abs(speeds[k]-.9)))
        need = 4.5-(z[b]-z[a])
        print(i, "depth endpoints m", z[a], z[b], "change to equality", need, "per endpoint", abs(need)/2)
        # Uniform errors within each five-sample window attain the median bound.
        for side in (-1, 1):
            e = (abs(need)/2 + side*1e-6)*np.sign(need)
            diff = np.median(raw[b-4:b+1]+e) - np.median(raw[a-4:a+1]-e)
            check(((diff/5 >= .9) != (speeds[0] >= .9)) == (side == 1), "Boundary replay")
        rounding(i, c)
    for k, updates in grid.items():
        lost = set(rows) - updates.keys()
        kept = {i: r for i, r in events.items() if i not in lost}
        changed = [i for i in updates if updates[i] != grid[0][i]]
        if lost:
            print("Lost eligibility at shift", k, sorted(lost))
        print(f"shift {k:+} samples", score(kept, updates), "changed", changed)
        for i in targets:
            if i in changed:
                print("Only this target shifted", i, score(events, {i: updates[i]}))
    return z


def replace_span(c, span, depth, speed):
    """Hold the caller's first arrival fixed and re-index its fifth click."""
    fifth = floor(10*(float(onset(c))+float(span)))
    check(depth[fifth] > 10 and fifth+12050 <= len(depth), "Lost fifth-click eligibility")
    runs = sliding_window_view(depth[fifth:fifth+12050], 50)[:12000]
    return speed, int(span < D(".5")), int(np.min(np.max(runs, axis=1)) > 10)


def rounding(i, call):
    # Conditional on rounding to the last displayed place of each field.
    def half(x):
        return D(5).scaleb(x.as_tuple().exponent-1)
    t, g = onset(call), gaps(call)
    dt, ds = half(t), sum(map(half, g))
    phase = (t+sum(g))*1000 % 100
    print(i, "span ms", sum(g)*1000, "change to equality", 500-sum(g)*1000,
          "onset and span rounding ms", dt*1000, ds*1000,
          "speed and fifth grid margins ms", abs(t*1000 % 100-50), min(phase,100-phase))


def counterfactuals(calls, events, depth, targets):
    fixes = {}
    for i in targets:
        v, f, y = (events[i][key] for key in ("descending", "fast", "away"))
        # Strict sound boundary. Move the fifth alone only if order permits.
        span = D(".500000") if f else D(".499999")
        times = [t-onset(calls[i]) for t in clicks(calls[i])]
        possible = times[3] < span and (len(times) == 5 or span < times[5])
        # With marks 2–5 fixed, an edited first click must precede mark 2.
        # With 1 and 5 fixed, moving only an interior mark preserves the span.
        first_only = times[4]-span < times[1]
        if not possible:
            # Scale the first four gaps and carry the suffix with click five.
            new = [t*span/times[4] for t in times[:4]] + [span+t-times[4] for t in times[4:]]
            check(all(a < b for a, b in zip(new, new[1:])) and new[4] == span, "Order lost")
        print(i, "fourth, fifth, next, last ms", times[3]*1000, times[4]*1000,
              times[5]*1000 if len(times) > 5 else None, times[-1]*1000, "fifth alone", possible,
              "second to fifth ms", (times[4]-times[1])*1000, "first alone", first_only)
        # Post hoc bound. A replacement that keeps four marks must span those four.
        four = [seq[-1]-seq[0] for seq in combinations(times[:5], 4)]
        print(i, "minimum span of four original opening marks ms", min(four)*1000)
        sound = replace_span(calls[i], span, depth, v)
        check(sound == (v, 1-f, y), "Timing switch changed outcome or failed")
        speed = (1-v, f, y)
        print("Conditional flip", i, "speed", score(events, {i: speed}))
        print("Conditional flip", i, "sound", score(events, {i: sound}))
        fixes[i] = speed if v != y else sound
    if targets == MARCH2:
        print("Conditional both sound misses corrected", score(events, {i: fixes[i] for i in (514, 1197)}))
    print("Conditional all misses corrected for this date", score(events, fixes))


def main(root):
    manifest = HERE / "dive-events.csv"
    check(sha256(manifest.read_bytes()).hexdigest() == MANIFEST, "Check W02 manifest")
    rows = list(read(manifest).values())
    for r in rows:
        for field in ("descending", "fast", "away"):
            r[field] = int(r[field])
    for tag, group in dive.grouped(rows, "tag").items():
        paired.checked(root, f"S06/sw{group[0]['date'][2:4]}_{tag[2:]}prh10.mat")
    path = paired.checked(root, "S01/sperm-whale-dialogues.csv")
    dive.reconstruct(rows, path, root / "S06")
    events = {int(r["dialogue_row"]): r for r in rows}
    calls = read(path)
    print("Original speed:sound", score(events, {}))
    selected = [i for i, r in events.items() if r["tag"] == "sw090b"]
    check(selected == [2398, 2472, 2552], "Unexpected deployment selection")
    mat = loadmat(root / "S06/sw15_090bprh10.mat", squeeze_me=True, variable_names=["p"])
    raw = np.asarray(mat["p"], dtype=float)[:10*(paired.STOP["090b"]-30)]
    print("March 31, sw090b")
    depth = pressure_grid(raw, calls, selected, events, MARCH31)
    compare_copies(root, calls)
    openings, _ = paired.read_calls(root)
    changes = {}
    for i in MARCH31:
        span = other_view(i, calls, openings)
        if span is None:
            print(i, "no unique second view")
        else:
            changes[i] = replace_span(calls[i], span, depth, events[i]["descending"])
            print("Second view only", i, changes[i], score(events, {i: changes[i]}))
    if len(changes) == 2:
        print("Second views, same caller depth", score(events, changes))
    counterfactuals(calls, events, depth, MARCH31)
    print("March 2, sw061b")
    selected = [i for i, r in events.items() if r["tag"] == "sw061b"]
    check(len(selected) == 9 and set(MARCH2) <= set(selected), "Check March 2 manifest")
    mat = loadmat(root / "S06/sw15_061bprh10.mat", squeeze_me=True, variable_names=["p"])
    raw = np.asarray(mat["p"], dtype=float)[:10*(26830-30)]  # dive.py release guard
    depth = pressure_grid(raw, calls, selected, events, MARCH2)
    check_overlap(calls)
    counterfactuals(calls, events, depth, MARCH2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="External directory with S01, S06, retagged and S81A")
    main(parser.parse_args().root)
