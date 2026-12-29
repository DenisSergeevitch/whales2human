"""Busy-period-preserving control for T-4476, the method @abarsegov ran for T-737/T-1408 (joining-summary.md): within each REC and each whale, every coda start time is replaced by a uniform random time inside its own 2-second bin. Bin occupancy (who is busy when) is kept; exact alignment is lost. Then count label pairs whose closest starts are under 100 ms, as chance.py does.

    python3 -I busy-control.py sperm-whale-dialogues.csv"""
import bisect, collections, csv, itertools, random, sys

starts = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    starts[r["REC"]][r["Whale"]].append(float(r["TsTo"]))

def count(data):
    total = 0
    for W in data.values():
        for a, b in itertools.combinations(sorted(W), 2):
            x = sorted(W[a]); y = sorted(W[b])
            if min(abs(v - y[j]) for v in x for j in (bisect.bisect(y, v) - 1, bisect.bisect(y, v)) if 0 <= j < len(y)) < .1:
                total += 1
    return total

print("observed:", count(starts))
rng = random.Random(4476); n = []
for _ in range(400):
    ctrl = {}
    for rec, W in starts.items():
        ctrl[rec] = {}
        for w, ts in W.items():
            ctrl[rec][w] = sorted(rng.uniform(int(t // 2) * 2, int(t // 2) * 2 + 2) for t in ts)
    n.append(count(ctrl))
n.sort()
print("uniform-within-2s-bin:", round(sum(n) / len(n), 1), "mean,", n[10], "to", n[-11], "in 95 of 400")