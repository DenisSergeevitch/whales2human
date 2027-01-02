"""Cross-check two offline track assignments. No sound or annotation code required."""
import csv
import gzip
import hashlib
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

LEFT, RIGHT = "BLE2018-384", "BLE2019-705"


def read(folder, name):
    path = folder / name
    line = hashlib.sha256(path.read_bytes()).hexdigest() + "  " + name
    if line not in Path(__file__).with_name("plan.md").read_text(encoding="utf-8").splitlines():
        raise ValueError(f"Check the pinned input {name}")
    with (gzip.open if name.endswith(".gz") else open)(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def stamp(name):
    return (datetime.strptime(name, "%Y%m%dT%H%M%SZ") - datetime(2018, 1, 1)).total_seconds()


def assign(a, links):
    """Predict 705 without its buzz label. Missing 384 labels cannot be matches."""
    if not links:
        return "no window", None, None
    if a == "":
        return "no 384 number", None, None
    choices, swaps = set(), set()
    for x, u, y, v in links:
        assert x != y and u != v
        if int(a) in (x, y):
            choices.add(u if int(a) == x else v)
            swaps.add(v if int(a) == x else u)
    if not choices:
        return "not linked", None, None
    if len(choices) > 1:
        return "ambiguous", None, None
    return "called", choices.pop(), swaps.pop() if len(swaps) == 1 else None


def pairs(records, buzzes, shift):
    offsets = {LEFT: shift, RIGHT: 0}
    spans = {}
    for rec, offset in offsets.items():
        spans[rec] = [(t, t + float(r["seconds"])) for r in records[rec] if int(r["whales"])
                      for t in (stamp(r["recording"]) + offset,)]
    overlap = [(max(a, c), min(b, d)) for a, b in spans[LEFT] for c, d in spans[RIGHT]
               if min(b, d) > max(a, c)]
    heard, taken = {LEFT: [], RIGHT: []}, set()
    for r in buzzes:
        rec, label = r["recorder"], r["buzz"]
        if rec not in heard or r["both_say_buzz"] != "yes" or taken.intersection(r["same_sound"].split()):
            continue
        taken.add(label)
        _, file, seconds, _ = label.split("_")
        t = stamp(file) + float(seconds) + offsets[rec]
        if any(lo + 5 <= t <= hi - 5 for lo, hi in overlap):
            heard[rec].append((t, file, r))

    left, right = heard[LEFT], heard[RIGHT]
    order = sorted((abs(a[0] - b[0]), i, j) for i, a in enumerate(left)
                   for j, b in enumerate(right) if abs(a[0] - b[0]) < 3)
    seen_a, seen_b, matches = set(), set(), []
    for _, i, j in order:
        if i not in seen_a and j not in seen_b:
            matches.append((left[i], right[j]))
            seen_a.add(i)
            seen_b.add(j)
    return (len(overlap), len(left), len(right), len(matches)), matches


def group(s):
    return tuple(map(int, s.strip("()").split(",")))


def links(a, b, windows, stable, mode):
    start = stamp(a[1]) - 51
    t = min(a[0], b[0])
    out = []
    for w in windows:
        if w["A"] != a[1] or w["B"] != b[1] or w["full"] != "True":
            continue
        end = start + 60 * (1 + int(w["minute"]))
        if mode == "during":
            if not end - 60 <= t < end:
                continue
        elif not 40 <= t - end <= 160:
            continue
        ids = group(w["group"])
        if mode == "stable":
            if (a[1], b[1], w["minute"], ids) not in stable:
                continue
        elif mode != "multiple" and w["multi"] != "False":
            continue
        out.append(ids)
    return out


def check(matches, windows, stable, mode, detail=False):
    results = {}
    for a, b in matches:
        pool = links(a, b, windows, stable, mode)
        why, predicted, swap = assign(a[2]["whale_number"], pool)
        answer = b[2]["whale_number"]
        if predicted is None:
            result = "abstain"
        elif not answer:
            result = "missing"
        else:
            result = "correct" if predicted == int(answer) else "swap" if swap == int(answer) else "other"
        key = a[2]["buzz"], b[2]["buzz"]
        results[key] = (a[2]["start_utc"][:10], predicted, result)
        if detail:
            print(*key, "firm", a[2]["firm"], b[2]["firm"], "windows", len(pool), why,
                  "left", a[2]["whale_number"] or "-", "forecast", predicted, "control", swap,
                  "right", answer or "-", result)
    print(mode, dict(Counter(v[2] for v in results.values())))
    return results

def schedule(records, matches, shift, windows):
    """Post-score ceiling for seeing a minute before and a minute after on both."""
    span = {}
    for rec, correction in ((LEFT, shift), (RIGHT, 0)):
        span[rec] = {r["recording"]: (t, t + float(r["seconds"])) for r in records[rec]
                     if int(r["whales"]) for t in (stamp(r["recording"]) + correction,)}
    long = sum(min(b, d) - max(a, c) >= 200 for a, b in span[LEFT].values()
               for c, d in span[RIGHT].values())
    n_pre = n_post = n_both = 0
    for a, b in matches:
        t = min(a[0], b[0])
        last = max(x[0] + float(x[2]["lasts_s"]) for x in (a, b))
        first_file, second_file = span[LEFT][a[1]], span[RIGHT][b[1]]
        pre = t - max(first_file[0], second_file[0])
        post = min(first_file[1], second_file[1]) - last
        n_pre += pre >= 100
        n_post += post >= 100
        n_both += min(pre, post) >= 100
        if shift == -51:
            w = [q for q in windows if q["A"] == a[1] and q["B"] == b[1]
                 and 40 <= t - first_file[0] - 60 * (1 + int(q["minute"])) <= 160]
            print(a[2]["buzz"], f"pre {pre:.2f} post {post:.2f}", "minutes / full / unique",
                  len(w), sum(q["full"] == "True" for q in w), len(links(a, b, windows, set(), "prior")))
    print("Schedule", shift, "at least 200 s", long, "pre / post / both", n_pre, n_post, n_both)


def main(folder):
    assert assign("0", [(0, 3, 1, 0)]) == ("called", 3, 0)
    assert assign("1", [(0, 3, 1, 0), (1, 3, 0, 2)])[0] == "ambiguous"
    assert assign("", [(0, 3, 1, 0)])[1] is None
    buzzes, windows = read(folder, "buzzes.csv"), read(folder, "windows.csv")
    records = {r: read(folder, r + ".csv.gz") for r in (LEFT, RIGHT)}
    stable = {(r["A"], r["B"], r["m"], group(r["original_group"])) for r in read(folder, "shortlist.csv")}
    counts, matches = pairs(records, buzzes, -51)
    print("Joint pieces / 384 / 705 / pairs", *counts)
    assert counts == (145, 24, 20, 10) and len(stable) == 17
    result = check(matches, windows, stable, "prior", True)
    days = sorted({v[0] for v in result.values()})
    assert len(result) == 10 and len(days) == 4
    remaining = []
    for day in days:
        other = [r for d, _, r in result.values() if d != day]
        remaining.append(other.count("correct") * 2 >= len(other))
        print("Without", day, other.count("correct"), "of", len(other))
    wins = [d for d, _, r in result.values() if r == "correct"]
    swaps = sum(r == "swap" for d, _, r in result.values())
    passed = len(wins) >= 6 and len(set(wins)) >= 3 and len(wins) > swaps and all(remaining)
    print("Coverage passed" if passed else "Coverage failed")
    for mode in ("during", "multiple", "stable"):
        check(matches, windows, stable, mode)
    schedule(records, matches, -51, windows)
    for shift in (-52, -50):
        counts, other = pairs(records, buzzes, shift)
        after = check(other, windows, stable, str(shift))
        shared = result.keys() & after.keys()
        print("Offset", shift, counts, "lost", 10 - len(shared), "added", len(after) - len(shared),
              "predictions changed", sum(result[k][1] != after[k][1] for k in shared))
        schedule(records, other, shift, windows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
