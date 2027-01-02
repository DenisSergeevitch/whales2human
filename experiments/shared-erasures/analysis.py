"""Do earlier donor sounds erase the same distant peaks as inserted slow clicks at the same phase?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict

FILES = {
    "experiments/slow-inserts/dates.csv":
        "623b10e0dce883f66be292bc0fca88df543bda347931b2531c6b58315e9230ab",
    "experiments/slow-inserts/trials.csv":
        "112f345ff69b917de38233ba8502dc20080e77739647b2951ed3f9f8b8b7b9a8",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


def eligible(host, donor, phase):
    series = [tuple(map(int, t.split("/"))) for t in donor["series"].split()]
    delta = 32000 + 2000 * phase - series[0][0]
    start = series[1][0] + delta + 43200
    centres = [p + delta for s, p in series if s <= series[1][0] + 371200]
    clean = {t for t in map(int, host["field"].split()) if start < t <= start + 320000}
    far = {t for t in clean if all(abs(t - c) > 4000 for c in centres)}
    return clean, far


def rotations(left, right):
    sums = [sum(len(left[i] & right[(i + j) % 8]) for i in range(8)) for j in range(8)]
    x = Counter(p for group in left for p in group)
    y = Counter(p for group in right for p in group)
    assert sum(sums) == sum(n * y[t] for t, n in x.items())
    return sums


dates = {int(x["week"]): x for x in table1}
records = defaultdict(dict)
for r in table2:
    h, d, phase, ms = map(int, (r["host"], r["donor"], r["phase"], r["ms"]))
    rec = records[h, d]
    key = ms, phase, r["kind"]
    clean, far = eligible(dates[h], dates[d], phase)
    samples = set(map(int, r["samples"].split()))
    assert (len(clean), len(far)) == (int(r["clean"]), int(r["far"]))
    assert samples <= far and len(samples) == int(r["rescued"]) and key not in rec
    rec[key] = far, samples
assert all(len(r) == 32 for r in records.values())
print("dates, pairs, trials", len(dates), len(records), len(table2))


def analyse(ms):
    counts = Counter()
    unique = {"slow": set(), "prior": set()}
    comparisons = {}
    example = None
    for (h, d), rec in sorted(records.items()):
        slots = range(8)
        common = set.intersection(*(rec[ms, i, "slow"][0] for i in slots))
        left, right = [], []
        for i in slots:
            far, slow = rec[ms, i, "slow"]
            ref, prior = rec[ms, i, "prior"]
            assert far == ref
            counts.update(far=len(far), slow=len(slow), prior=len(prior),
                          agree=len(slow & prior), support=len(common))
            unique["slow"].update((h, p) for p in slow)
            unique["prior"].update((h, p) for p in prior)
            left.append(slow & common)
            right.append(prior & common)
            if example is None and slow != prior:
                example = h, d, i, len(slow-prior), len(prior-slow)
        counts.update(kept_slow=sum(map(len, left)), kept_prior=sum(map(len, right)))
        comparisons[h, d] = rotations(left, right)

    def total(block):
        return [sum(g) for g in zip(*block)]

    full = total(comparisons.values())
    print(ms, "ms")
    print("all slots: far, slow, prior, both", *(counts[k] for k in ("far", "slow", "prior", "agree")))
    print("distinct host peaks: slow, prior, both", len(unique["slow"]), len(unique["prior"]),
          len(unique["slow"] & unique["prior"]))
    print("first mismatch: host/donor/phase/slow only/prior only", example)
    print("common slots: far, slow, prior", counts["support"], counts["kept_slow"], counts["kept_prior"])
    print("intersections at shifts 0..7", *full)
    print("week, host intersections at shifts 0..7, margin deleting week in both roles")
    margins = []
    for w in sorted(dates):
        hosts = total(v for (h, d), v in comparisons.items() if h == w)
        keep = total(v for pair, v in comparisons.items() if w not in pair)
        margin = keep[0] - max(keep[1:])
        print(w, *hosts, margin)
        margins.append(margin)
    print("omission margin", min(margins), max(margins))


analyse(400)
analyse(90)
