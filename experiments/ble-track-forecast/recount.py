"""Independent CSV recount using standard-library arithmetic. No waveform inputs."""

from csv import DictReader
from statistics import mean
from pathlib import Path
import sys

with Path(sys.argv[1]).open() as f:
    records = list(DictReader(f))
size = len({r["utc"] for r in records})
assert size in (17, 126)
assert sum(not r["L"] for r in records) == {17: 3, 126: 29}[size]
print("All models use the same evaluation windows. Lower is better.")
for L, prefix in [("280", ""), ("250", ""), ("89.037", ""), ("280", "db_")]:
    group = [r for r in records if r["L"] == L and r[prefix + "two"]]
    assert len(group) == len(set(r["utc"] for r in group))
    dates = sorted({r["utc"][:10] for r in group})
    models = ["image", "two", "constant"]

    def scores(skip="none"):
        return {
            k: mean(
                mean(float(r[prefix + k]) for r in group if r["utc"].startswith(day))
                for day in dates
                if day != skip
            )
            for k in models
        }

    def better(z, k):
        return all(z[k] < v for j, v in z.items() if j != k)

    print(L, prefix or "loss", len(group), "minutes", len(dates), "dates")
    for k, x in scores().items():
        wins_all = sum(
            better({j: float(r[prefix + j]) for j in models}, k) for r in group
        )
        print("minute wins", k, wins_all)
        count = sum(better(scores(day), k) for day in dates)
        print(k, "%.5f" % x, "wins omitting one date", count)
        if not prefix and k != "constant":
            eligible = [r for r in group if int(r[k + "_physical"])]
            wins = [r for r in eligible if better({j: float(r[j]) for j in models}, k)]
            print(
                "physical",
                len(eligible),
                "wins",
                len(wins),
                "selected capped",
                sum(int(r[k + "_cap"]) for r in group),
            )
    if not prefix:
        both = [r for r in group if int(r["image_physical"]) and int(r["two_physical"])]
        clean = [r for r in both if int(r["image_cap"]) + int(r["two_cap"]) == 0]
        print("both physical", len(both), "and neither selected fit capped", len(clean))
