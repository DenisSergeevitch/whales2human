"""One previously analysed recording per ISO week. Standard library only."""
import csv
import gzip
import sys
from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRAIN = HERE.parent / "slow-click-beat"
SLOW = HERE.parent / "slow-listeners"
FIELDS = "week season recording cases interior first last file bytes sha256".split()


def cases(season):
    with gzip.open(TRAIN / f"trains-{season}.csv.gz", "rt") as fp:
        return list(csv.DictReader(fp))


def selected():
    with (SLOW / "sha256.csv").open() as fp:
        sources = {r["recording"]: r for r in csv.DictReader(fp)}
    result = {}
    for year in ("2022", "2023", "2024"):
        weight, number = Counter(), Counter()
        for row in cases(year):
            k = row["recording"]
            weight[k] += len(row["slow_clicks"].split()) - 2
            number[k] += 1
        for k, n in weight.items():
            w = date.fromisoformat(k.split(".")[1][:8]).strftime("%G-W%V")
            if w not in result or (-n, k) < result[w][0]:
                result[w] = (-n, k), dict(week=w, season=year, cases=number[k],
                                          interior=n, first=0, last="EOF", **sources[k])
    return [result[w][1] for w in sorted(result)]


def local(folder, r):
    p = folder / Path(r["file"]).name
    if p.stat().st_size != int(r["bytes"]) or sha256(p.read_bytes()).hexdigest() != r["sha256"]:
        raise ValueError(f"source mismatch {p.name}")
    return p


if __name__ == "__main__":
    writer = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
    writer.writeheader()
    for rec in selected():
        if len(sys.argv) > 1:
            local(Path(sys.argv[1]), rec)
        writer.writerow(rec)
