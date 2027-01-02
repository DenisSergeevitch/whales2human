"""Cross-check catalogue endings against both #3250 readers, by mark time."""
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "own-clicks"
CAT = Path(sys.argv[1])
SHA = dict(re.findall(r"\| (\S+\.csv) \| ([a-f0-9]{64}) \|",
                      (HERE / "plan.md").read_text()))
assert len(SHA) == 8


def read(folder, name):
    data = (folder / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA[name]
    return list(csv.DictReader(data.decode().splitlines()))


def marks(start, intervals, unit):
    # Time unit is 0.1 ms, matching the catalogue gap precision.
    steps = [Decimal(start)*10000] + [Decimal(v)*unit for v in intervals]
    assert all(v == int(v) for v in steps)
    return tuple(accumulate(map(int, steps)))


annotations = {}


def earlier():
    other = {}
    for j in (1, 2):
        for s in read(DATA, f"others-{j}.csv"):
            key = (s["file"], s["start"])
            assert key not in other
            other[key] = marks(s["start"], s["second_gaps_ms"].split(), 10)
    by_file = defaultdict(list)
    totals = Counter()
    for j in (1, 2):
        for i, r in enumerate(read(DATA, f"calls-{j}.csv"), 2):
            a = marks(r["start"], r["gaps_ms"].split(), 10)
            b = other.pop((r["file"], r["start"]))
            assert len(a) == int(r["clicks"]) and len(b) == int(r["second_clicks"])
            key = (r["sea"], r["deployment"], r["file"])
            label = f"{j}:{i}"
            by_file[key].append((label, r["encounter"], a, b))
            annotations[label] = (r["place"], r["forecast_click"], r["left"], r["second"])
            totals[key[0]] += 1
    assert not other and totals == {"gulf": 3243, "pacific": 1951}
    print("earlier", dict(totals))
    return by_file


def catalogue(sea):
    items = []
    for name in ("codas", "left-out"):
        for c in read(CAT, name+"-"+sea+".csv"):
            key = (sea, c["recorder"], c["recording"])
            gaps = [c[f"ICI{i}"] for i in range(1, int(c["nClicks"]))]
            x = marks(c["start_s"], gaps, 10000)
            assert 3 <= len(x) <= 10
            items.append((c["coda"], c["grade"], key, x))
    assert len(set(i for i, *_ in items)) == len(items)
    return items


def scan(records, tolerance=40, shift=0):
    matched, eligible, overlap, multi = [], 0, 0, 0
    events = []
    for cid, _, key, t in records:
        k = len(t)
        if k < 5:
            continue
        eligible += 1
        overlap += key in rows
        candidates = []
        for place, encounter, a, b in rows.get(key, ()):
            if min(len(a), len(b)) < k or abs(a[0]-t[0]-shift) >= tolerance:
                continue
            if all(max(abs(u-w-shift), abs(v-w-shift)) < tolerance
                   for u, v, w in zip(a, b, t)):
                candidates.append((place, encounter, a, b))
        if len(candidates) != 1:
            multi += len(candidates) > 1
            continue
        place, encounter, a, b = candidates[0]
        matched.append(place)
        m = max(10, k+3)
        if min(len(a), len(b)) >= m and all(abs(a[i]-b[i]) < tolerance for i in range(m)):
            delta = max(abs(a[i]-b[i]) for i in range(m))
            events.append((cid, place, encounter, key, k, len(a), len(b), m,
                           a[m-1]-t[k-1]-shift, b[m-1]-t[k-1]-shift, delta))
    print(len(records), eligible, overlap, multi, len(matched), len(matched)-len(set(matched)),
          len(events), len(set(e[3] for e in events)), len(set(e[2] for e in events)))
    return events


def compare(sea, n):
    all_rows = catalogue(sea)
    clear = [r for r in all_rows if r[1] == "clear"]
    assert len(clear) == n
    print(sea, "total eligible file_overlap ambiguous matched reused continuations files encounters")
    print("clear", end=" ")
    hits = scan(clear)
    print("1ms", end=" ")
    scan(clear, tolerance=10)
    print("9plus", end=" ")
    scan([r for r in clear if len(r[-1]) >= 9])
    for shift in (-10000, 10000):
        print("shift", shift//10000, end=" ")
        scan(clear, shift=shift)
    for grade in sorted({r[1] for r in all_rows}-{"clear"}):
        print(grade.replace(" ", "_"), end=" ")
        scan([r for r in all_rows if r[1] == grade])
    print("ID part:line encounter k n1 n2 m extra1_ms extra2_ms max_reader_difference_ms")
    for cid, place, encounter, _, k, na, nb, m, da, db, diff in hits:
        print(cid, place, encounter, k, na, nb, m, da/10, db/10, diff/10)
    # Post-plan: is the common continuation elsewhere in the short catalogue?
    for cid, place, _, key, k, na, nb, m, *_ in hits:
        a, b = next((a, b) for p, _, a, b in rows[key] if p == place)
        c = next(t for id_, _, _, t in clear if id_ == cid)
        common = 0
        for u, v in zip(a, b):
            if abs(u-v) >= 40:
                break
            common += 1
        other = {other_id for other_id, _, f, t in all_rows if f == key and other_id != cid
                 if any(abs(x-y) < 40 or abs(x-z) < 40
                        for x in t for y, z in zip(a[k:common], b[k:common]))}
        print("review", cid, key[1], key[2], "through", common,
              "from catalogue end ms", (a[common-1]-c[-1])/10, (b[common-1]-c[-1])/10,
              "other rows sharing a later mark", sorted(other),
              "earlier words", annotations[place])
    return bool(hits)


rows = earlier()
print("prediction held", all([compare("gulf", 3381), compare("pacific", 2647)]))
