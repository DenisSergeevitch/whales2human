"""Recheck the nominal margins using the median arrival difference in each pair."""

import collections, csv, gzip, hashlib, statistics, sys
from pathlib import Path

target = Path(sys.argv[1]) / "table.csv.gz"
assert (
    hashlib.sha256(target.read_bytes()).hexdigest()
    == "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
)
diff = collections.defaultdict(list)
with gzip.open(target, "rt") as f:
    for v in csv.DictReader(f):
        key = tuple(v["recording_" + k].split(".")[1] for k in ("384", "705"))
        diff[key].append(float(v["later_at_384"]))
with Path(__file__).with_name("coverage.csv").open() as f:
    records = list(csv.DictReader(f))
bykey = collections.defaultdict(list)
for row in records:
    bykey[row["A"], row["B"]].append(row)
assert (
    len(bykey) == 190
    and all(len(x) == 3 for x in bykey.values())
    and diff.keys() <= bykey.keys()
)
out = []
for k, delays in sorted(diff.items()):
    m = statistics.median(delays)
    nominal = float(max(bykey[k], key=lambda r: r["UTC"])["B_margin_s"])
    out.append((nominal, m, nominal + m - 51))
print(
    "pairs",
    len(out),
    "median arrival offset range",
    *(round(f(m for _, m, _ in out), 5) for f in [min, max]),
)
print(
    "before end (nominal, measured), short of 10 s",
    sum(x < 0 for x, _, _ in out),
    sum(z < 0 for _, _, z in out),
    sum(z < 10 for _, _, z in out),
)
