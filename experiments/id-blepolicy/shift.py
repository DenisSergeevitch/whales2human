"""Rotate training outcomes by date, always score intact held outcomes."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import math
from pathlib import Path
import random
import sys

PIN = "1fc4602af88a7693f57e28d38e09bcf80319723c4998c4085f1ef04d576630c1"
N = 10000


def load():
    raw = (Path(__file__).resolve().parents[1]/"ble-joint-assignment"/"assignments.csv").read_bytes().replace(b"\r\n",b"\n")
    assert sha256(raw).hexdigest() == PIN
    rows = sorted(csv.DictReader(raw.decode().splitlines()), key=lambda r:r["utc"])
    assert len({r["utc"] for r in rows}) == len(rows) == 228
    totals, both = Counter(), defaultdict(list)
    for r in rows:
        if not r["first"]:
            assert not r["L280"]
            continue
        d = r["utc"][:10]
        totals[d] += 1
        if r["first_real"] == r["L280_real"] == "1":
            bits = [all(r["first_"+t] == r[k+"_"+t] for t in ("old","new"))
                    for k in ("ranked","L280")]
            cell = 4*bits[0]+2*bits[1]+int(r["L89_real"])
            both[d].append((cell, (int(r["first"]),int(r["L280"]))))
    assert sum(totals.values()) == 143
    return totals, both


def rotations(rows):
    if not rows:
        return [tuple([0]*8)], 1
    cells, labels = zip(*rows)
    vectors, distinct = [], set()
    for i in range(len(rows)):
        rotated = labels[-i:] + labels[:-i]
        distinct.add(rotated)
        gain = [0]*8
        for c,(first,rank) in zip(cells,rotated):
            gain[c] += first-rank
        vectors.append(tuple(gain))
    return vectors, len(distinct)


def main():
    totals, both = load()
    dates = sorted(totals)
    banks, unique = zip(*(rotations(both[d]) for d in dates))
    actual = [v[0] for v in banks]
    denom = math.lcm(*totals.values())
    weights = [denom//totals[d] for d in dates]

    def score(train):
        summed = list(map(sum,zip(*train)))
        # Subtract the held contribution, then evaluate on unshifted labels.
        changes = [sum(v for v,t,h in zip(truth,summed,held) if t>h)
                   for truth,held in zip(actual,train)]
        pooled = sum(changes)
        return pooled, sum(w*g for w,g in zip(weights,changes)), pooled-max(changes)

    obs = score(actual)
    rng = random.Random(3311)
    draws = [score([rng.choice(v) if both[d] else v[0] for d,v in zip(dates,banks)])
             for _ in range(N)]
    print("dates, both minutes, dates with both, rotatable paired labels, varying votes",
          len(dates),sum(map(len,both.values())),sum(bool(both[d]) for d in dates),
          sum(n>1 for n in unique),sum(len(set(v))>1 for v in banks),file=sys.stderr)
    print("distinct joint label and vote patterns",math.prod(unique),
          math.prod(len(set(v)) for v in banks),file=sys.stderr)
    print("passing draws",sum(a>=5 and b>0 and c>0 for a,b,c in draws),file=sys.stderr)
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("metric observed draws mean p025 median p975 ge_observed".split())
    for name,value,sample,scale in zip(("pooled","equal_date","minimum_omit"),obs,
                                       zip(*draws),(1,denom*len(dates),1)):
        ordered = sorted(sample)
        stats = [sum(sample)/N, *(ordered[k-1] for k in (250,5000,9750))]
        writer.writerow([name,f"{value/scale:.8f}",N,*(f"{s/scale:.8f}" for s in stats),
                         sum(s>=value for s in sample)])


if __name__ == "__main__":
    main()
