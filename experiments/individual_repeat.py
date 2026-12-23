"""Compare earlier personal and unit-mate rhythms on later years (S01)."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean as mean

# Older-era labels and release from role_from_voice.py (#27).
SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
YOUNG = {"5703": "Thumb", "5727": "Scar", "5978": "Oedipus",
         "6035": "Spoon", "6058": "Canopener"}
UNITS = {w: u for u, ids in {
    "F": "5703 5727 5722 5560 5561 5130 5563",
    "U": "6035 6058 5151 5562", "J": "5978 5987 5979 5981",
    "A": "5586 5720 5712"}.items() for w in ids.split()}


def select(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected S01 release")
    counts, keys, cells = Counter(), defaultdict(list), defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
            if not 2005 <= y <= 2010:
                continue
            counts["older"] += 1
            g = tuple(float(r[f"ICI{i}"]) for i in range(1, 5))
            if r["CodaType"] in ("1+1+3", "5R1") and int(r["nClicks"]) == 5 and min(g) > 0:
                keys[f"{y}-{m:02}-{d:02}", g].append(r)
    for (date, gaps), rows in keys.items():
        w = rows[0]["IDN"].strip()
        if len(rows) > 1:
            counts["duplicate"] += len(rows)
        elif w not in UNITS:
            counts["unknown" if w == "0" else "unlabelled"] += 1
        elif UNITS[w] != rows[0]["Unit"]:
            counts["unit mismatch"] += 1
        else:
            counts["young" if w in YOUNG else "adult"] += 1
            cells[w, rows[0]["CodaType"], date].append(gaps)
    print(counts)
    return cells


def average(rows):
    return tuple(map(mean, zip(*rows)))


def error(target, dates, keys):
    template = average(dates[k] for k in keys)
    return sum(abs(a-b) for a, b in zip(target, template))


def references(cells, w, kind, day, duration, mode):
    factor = 1.05 if mode == "tight" else 1.10
    years = defaultdict(lambda: defaultdict(dict))
    for (peer, label, date), calls in cells.items():
        if date[:4] >= day[:4] or kind != label or UNITS[peer] != UNITS[w]:
            continue
        if mode == "young" and peer not in YOUNG:
            continue
        nearby = [tuple(x/sum(g) for x in g) for g in calls
                  if max(duration, sum(g)) <= factor*min(duration, sum(g))+1e-12]
        if nearby:
            years[date[:4]][peer][date] = average(nearby)
    return years


def compare(target, w, years, mode, omit, used):
    scores = []
    for group in years.values():
        own = group.get(w, {})
        peers = []
        for peer, other in group.items():
            if peer == w:
                continue
            a, b = own.keys()-{omit}, other.keys()-{omit}
            if mode == "shared":
                a = b = a & b
            if a and b:
                used.update(a | b)
                peers.append((error(target, own, a), error(target, other, b)))
        if peers:
            scores.append(average(peers))
    return average(scores)


def evaluate(cells, mode):
    cases = []
    for (w, kind, day), calls in sorted(cells.items()):
        if w in YOUNG and not (mode == "without_canopener" and w == "6058"):
            for g in calls:
                if mode == "common":
                    narrow = references(cells, w, kind, day, sum(g), "tight")
                    if not any(w in group and len(group) > 1 for group in narrow.values()):
                        continue
                refs = references(cells, w, kind, day, sum(g), mode)
                cases.append((w, kind, day, tuple(x/sum(g) for x in g), refs))

    def score(omit=None):
        daily = defaultdict(list)
        used, counts = set(), Counter()
        for w, kind, day, target, refs in cases:
            if day == omit:
                continue
            counts[w, kind, day] += 1
            pair = compare(target, w, refs, mode, omit, used)
            if pair:
                daily[w, kind, day].append(pair)
        types, callers = defaultdict(list), defaultdict(list)
        for key, n in counts.items():
            w, kind, day = key
            pairs = daily[key]
            if pairs:
                types[w, kind].append(average(pairs))
            if omit is None and mode == "primary":
                print(YOUNG[w], kind, day, len(pairs), "/", n, *average(pairs))
        for (w, kind), values in types.items():
            callers[w].append(average(values))
        if omit is None:
            print(mode, "training dates", *sorted(used))
            print("targets", sum(map(len, daily.values())), "/", len(cases),
                  "dates", len({k[2] for k in daily if daily[k]}))
            for w, values in callers.items():
                a, b = average(values)
                print(YOUNG[w], a, b, b-a)
        if callers:
            a, b = average(average(v) for v in callers.values())
            return len(callers), a, b, b-a
        return ()

    print(mode, "callers own peer difference", *score())
    if mode == "primary":
        for date in sorted({k[2] for k in cells}):
            print("omit", date, *score(date))


if __name__ == "__main__":
    data = select(Path(sys.argv[1]))
    for version in ("primary", "tight", "shared", "young", "common", "without_canopener"):
        evaluate(data, version)
