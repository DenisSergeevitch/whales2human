import csv
from collections import defaultdict

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


calls = read("dive-call-labels/calls.csv",
    "935b8ec2140bb9c41e790b3ab2dd9996e8282bf7998fa693c2f8e5b4a2fc0c18")
fix = read("s19a-rows/rows.csv",
    "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")

mask = {int(r["line"]) for r in csv.DictReader(fix)}
raw, clean = [], []
for r in csv.DictReader(calls):
    if (r["source"] != "S19A" or r["how"] != "tag" or int(r["clicks"]) < 5 or
        r["fast_start"] not in ["0","1"] or r["label"] not in ["diving","not diving"]):
        continue
    row = (r["file"], int(r["clicks"]), int(r["fast_start"]), int(r["label"]=="diving"))
    raw.append(row)
    if int(r["row"]) not in mask and r["file"] not in ("sw106a","sw133a","sw133b"):
        clean.append(row)


def estimate(label, data):
    strata = defaultdict(lambda: [[],[]])
    for tag, count, fast, diving in data:
        strata[tag,count][fast].append(diving)
    lo = hi = pairs = 0
    for slow, fast in strata.values():
        n = min(len(slow),len(fast))
        if not n:
            continue
        pairs += n
        low = sum(sorted(fast)[:n]) - sum(sorted(slow)[-n:])
        high = sum(sorted(fast)[-n:]) - sum(sorted(slow)[:n])
        # A sample must use at least n minus all possible negatives.
        assert low == max(0,n-fast.count(0))-min(n,slow.count(1))
        assert high == min(n,fast.count(1))-max(0,n-slow.count(0))
        lo += low
        hi += high
    print(label, len(data), pairs, len(data)-2*pairs, lo, hi,
          f"{lo/pairs:+.4f} {hi/pairs:+.4f}" if pairs else '-')


print("rows in source",len(calls)-1)
for label, data in [("all eligible", raw),("screened",clean)]:
    print(label,"fast then slow, diving/total",
          [(sum(row[-1] for row in data if row[2]==k),
            sum(row[2]==k for row in data)) for k in (1,0)])
    print("sample rows pairs unmatched low high low_rate high_rate")
    estimate("pooled", data)
days = sorted({r[0][2:5] for r in clean})
for day in days:
    estimate(day, [r for r in clean if r[0][2:5]==day])
for day in days:
    estimate('omit-'+day, [r for r in clean if r[0][2:5]!=day])
