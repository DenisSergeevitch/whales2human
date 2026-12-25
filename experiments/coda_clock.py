"""Test coda to detection joins, then stress #297's April depth comparison."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_FLOOR
from itertools import accumulate
from math import isfinite
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE / "pair_range.py"))
TAGS = {day + side: year for day, year in
        (("090", "15"), ("119", "14"), ("091", "15")) for side in "ab"}
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
DELTA = D("11.27")
CANDIDATES = (D(0), DELTA, -DELTA)
WINDOW = D("0.1")


def read(root):
    path = root / "S429C/clall.txt"
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("unexpected click file")
    names = {f'"sw{year}_{tag}"': tag for tag, year in TAGS.items()}
    detections = defaultdict(set)
    with path.open() as f:
        if next(f).split() != ['"sss"', '"tag"', '"z"']:
            raise ValueError("unexpected columns")
        for line in f:
            _, time, name, _ = line.split()
            if name in names:
                detections[names[name]].add(D(time))
    calls = defaultdict(list)
    totals = Counter()
    with PARENT["checked"](root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["REC"][2:6]
            if tag not in TAGS:
                continue
            totals[tag] += 1
            gaps = tuple(D(row[f"ICI{k}"]) for k in (1, 2, 3))
            if int(row["nClicks"]) >= 4 and min(gaps) > 0:
                calls[tag].append((i, row["REC"], D(row["TsTo"]), gaps))
    if set(detections) != set(TAGS):
        raise ValueError("missing tags")
    return calls, totals, {tag: sorted(values) for tag, values in detections.items()}


def match(calls, times, offset, tolerance, reverse=False):
    near, unique, ambiguous, used = 0, {}, [], Counter()
    for line, rec, start, gaps in calls:
        lo = bisect_left(times, start + offset - WINDOW)
        hi = bisect_right(times, start + offset + WINDOW)
        near += hi > lo
        relative = list(accumulate(gaps[::-1] if reverse else gaps))
        hits = [i for i in range(lo, min(hi, len(times)-3))
                if all(abs(times[i+k]-times[i]-dt) <= tolerance
                       for k, dt in enumerate(relative, 1))]
        if len(hits) > 1:
            ambiguous.append(line)
        if len(hits) == 1:
            indices = range(hits[0], hits[0]+4)
            unique[line] = (rec, indices)
            used.update(indices)
    kept = {line: rec for line, (rec, indices) in unique.items()
            if all(used[i] == 1 for i in indices)}
    return near, ambiguous, sorted(unique.keys()-kept.keys()), kept


def test(tag, rows, times, ms, details=False, omit=False):
    other = tag[:3] + ("b" if tag.endswith("a") else "a")
    offsets = CANDIDATES + tuple(D(i) for i in range(-30, 31) if i)
    tests = [(dt, "own") for dt in offsets]
    tests += [(dt, mode) for dt in CANDIDATES for mode in ("reverse", "other")]
    results = {}
    for dt, mode in tests:
        out = match(rows, times[other if mode == "other" else tag],
                    dt, D(ms)/1000, mode == "reverse")
        near, ambiguous, veto, hits = out
        results[dt, mode] = hits
        if details or (not omit and ms == 3 and mode == "own" and dt in CANDIDATES):
            print(" ", tag, mode, dt, "near", near, "ambiguous", ambiguous,
                  "veto", veto, "hits", len(hits), "RECs", len(set(hits.values())),
                  "lines", sorted(hits))
    best = max(len(x) for x in results.values())
    winners = [key for key, x in results.items() if len(x) == best]
    decoy = max(len(x) for (dt, mode), x in results.items()
                if mode != "own" or dt not in CANDIDATES)
    choice = None
    if best >= 3 and len(winners) == 1:
        dt, mode = winners[0]
        if dt in CANDIDATES and mode == "own" and len(set(results[dt, mode].values())) >= 2:
            choice = dt
    print(tag, ms, "ms", "REC deletion" if omit else "full", "counts",
          [len(results[x, "own"]) for x in CANDIDATES], "best decoy", decoy, "choice", choice)
    if ms == 3 and not omit:
        # Score every tied largest contributing REC for each candidate.
        drop = set()
        for dt in CANDIDATES:
            freq = Counter(results[dt, "own"].values())
            drop.update(k for k in freq if freq[k] == max(freq.values()))
        if not drop:
            print("  no matching REC to delete")
        for rec in sorted(drop):
            print("  remove", rec)
            test(tag, [r for r in rows if r[1] != rec], times, ms, omit=True)
    return choice


def unrestricted(rows, times, ms):
    """Ignore clock and uniqueness. Index all quadruples by their first gap."""
    pool = sorted((times[i+1]-t, times[i+2]-t, times[i+3]-t)
                  for i, t in enumerate(times[:-3]))
    first = [x[0] for x in pool]
    tol = D(ms)/1000
    hits = []
    for line, _, _, gaps in rows:
        a, b, c = accumulate(gaps)
        lo, hi = bisect_left(first, a-tol), bisect_right(first, a+tol)
        if any(abs(y-b) <= tol and abs(z-c) <= tol for _, y, z in pool[lo:hi]):
            hits.append(line)
    return hits


def selftest():
    gaps = tuple(map(D, ("0.15", "0.2", "0.25")))
    rows = [(i, "demo", D(1), gaps) for i in (1, 2)]
    times = list(accumulate(gaps, initial=D(1)+DELTA))
    tol = D("0.003")
    assert match(rows[:1], times, DELTA, tol)[3] == {1: "demo"}
    assert match(rows, times, DELTA, tol)[2] == [1, 2]
    assert match(rows, times, D(0), tol)[0] == 0
    assert unrestricted(rows, times, 3) == [1, 2]


def vertical(root):
    data = PARENT["read"](root)
    pairs, _, marks = PARENT["link"](data)
    links, _ = PARENT["direct"](pairs, marks)
    a, b = (PARENT["load_depth"](root, "091"+side) for side in "ab")

    def depth(trace, time, shift):
        tick = int(((D(str(time))+shift)*10).to_integral_value(rounding=ROUND_FLOOR))
        if tick < 0 or tick >= len(trace) or not isfinite(trace[tick]):
            return None
        return float(trace[tick])

    def gaps(episode, sa, sb):
        for x in episode:
            za, zb = depth(a, x["ta"], sa), depth(b, x["tb"], sb)
            yield None if None in (za, zb) else abs(za-zb)

    def transitions(x):
        cuts = {D(0), DELTA}
        for t in (D(str(x["ta"])), D(str(x["tb"])) - DELTA):
            # Right-continuous floor sampling, fixed to 10 Hz by the reader.
            k = int(t*10)+1
            while k/D(10) <= t+DELTA:
                cuts.add(k/D(10) - t)
                k += 1
        return cuts

    for episode in PARENT["bouts"](links["091a", "091b"]):
        original = PARENT["score"](episode)
        if original["kind"] != "two-way":
            print("excluded", len(episode), original["kind"])
            continue
        print("bout", episode[0]["ra"], episode[-1]["ra"], "calls", len(episode),
              "acoustic change m", round(original["dr"], 6))
        base = list(gaps(episode, D(0), D(0)))
        for sa, sb in [(D(0), D(0))] + [(d, D(0)) for d in (DELTA, DELTA-WINDOW, DELTA+WINDOW)] + [
                (D(0), -d) for d in (DELTA, DELTA-WINDOW, DELTA+WINDOW)]:
            dist = list(gaps(episode, sa, sb))
            valid = [(x, y) for x, y in zip(base, dist) if None not in (x, y)]
            moved = sum(abs(x-y) >= 1 for x, y in valid)
            shifted = [dict(x, ta=x["ta"]+float(sa), tb=x["tb"]+float(sb),
                            d=x["d"]+float(sb-sa)) for x in episode]
            if abs(PARENT["score"](shifted)["dr"] - original["dr"]) > 1e-6:
                raise ArithmeticError("acoustic change depends on constant offset")
            print(" ", sa, sb, "start end change",
                  "missing" if None in (dist[0], dist[-1]) else
                  "%.6f %.6f %+.6f" % (dist[0], dist[-1], dist[-1]-dist[0]),
                  "moved/valid", moved, len(valid))

        # Post hoc sensitivity. A different offset split for each row is
        # permitted when taking the worst single-row difference.
        deviations = []
        for x, old in zip(episode, base):
            for u in transitions(x):
                new = next(gaps([x], u, u-DELTA))
                if None in (old, new):
                    raise ValueError("incomplete split sensitivity")
                deviations.append((abs(new-old), x["ra"], x["rb"], u))
        ends = [episode[0], episode[-1]]
        changes = []
        for u in transitions(ends[0]) | transitions(ends[1]):
            first, last = gaps(ends, u, u-DELTA)
            changes.append((last-first, u))
        print("  split: min deviation, rows, x", *min(deviations))
        print("  split: change range", min(changes), max(changes))


def main(root, details):
    selftest()
    calls, totals, times = read(root)
    choices = {}
    for tag in TAGS:
        print(tag, "total eligible unique detections", totals[tag], len(calls[tag]), len(times[tag]))
        choices[tag] = test(tag, calls[tag], times, 3, details)
        for ms in (1, 5):
            test(tag, calls[tag], times, ms)
    control = all(choices[k] == 0 for k in TAGS if not k.startswith("091"))
    answer = choices["091a"], choices["091b"]
    if not control or None in answer:
        verdict = "abstain"
    elif answer in ((DELTA, 0), (0, -DELTA)):
        verdict = f"compatible offsets {answer}"
    else:
        verdict = "incompatible"
    print("controls", control, "one-tag test", verdict)
    for tag in TAGS:
        for ms in (3, 5):
            hits = unrestricted(calls[tag], times[tag], ms)
            print("anywhere", tag, ms, len(hits), hits if details else "")
    vertical(root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
