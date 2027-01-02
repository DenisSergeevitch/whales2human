"""Audit entry boundaries without using the final count for selection."""
import csv
import hashlib
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

TAGS = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a".split()
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def us(value):
    return round(Decimal(value) * 1_000_000)


def extra(row):
    return any(Decimal(row[f"ICI{i}"] or "0") > 0
               for i in range(int(row["nClicks"]), 41))


def audit(rows, tag, lo, hi):
    starts = sorted((us(r["TsTo"]), line, r) for line, r in enumerate(rows, 2)
                    if r["Tag"] == tag and lo <= us(r["TsTo"]) <= hi)
    times = Counter(t for t, _, _ in starts)
    counts = Counter(on=len(starts))
    for j, (t, _, row) in enumerate(starts):
        counts["extra"] += extra(row)
        if Decimal(row["Focal"]) == 0:
            continue
        assert Decimal(row["Focal"]) == 1
        counts["focal"] += 1
        counts["fextra"] += extra(row)
        if t < lo + 10_000_000 or (j and starts[j-1][0] >= t - 2000):
            continue
        # The next row also censors every issue at or after its onset.
        nxt = starts[j+1] if j+1 < len(starts) else None
        issue = t
        for click in range(2, 7):
            gap = us(row[f"ICI{click-1}"] or "0")
            if not 15_000 <= gap <= 600_000:
                break
            issue += gap
            if issue + 2_000_000 > hi or (nxt and nxt[0] <= issue):
                break
            if click < 4:
                continue
            assert row["REC"].strip()
            if click == 4:
                counts["calls"] += 1
                counts["cextra"] += extra(row)
            counts["issues"] += 1
            counts["beyond"] += click > int(row["nClicks"])
            if nxt and nxt[0] <= issue + 2_000_000:
                counts["starts"] += 1
                counts["cross"] += nxt[2]["REC"] != row["REC"]
                counts["ties"] += times[nxt[0]] > 1
    return counts


def main(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S19A version")
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    bounds = Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv"
    with bounds.open(newline="") as stream:
        wear = {r["tag"][-4:]: (us(r["on_whale_s"]), us(r["off_whale_s"]))
                for r in csv.DictReader(stream) if r["tag"][-4:] in TAGS}
    wear["091a"] = wear["091a"][0], 6431_000000
    print("All rows with excess intervals:", sum(map(extra, rows)), "/", len(rows))
    keys = "on extra focal fextra calls cextra issues beyond starts cross ties".split()
    print("tag", *keys)
    total = Counter()
    for suffix in TAGS:
        counts = audit(rows, "sw"+suffix, *wear[suffix])
        print("sw"+suffix, *(counts[k] for k in keys))
        total.update(counts)
    print("total", *(total[k] for k in keys))
    for key in ("issues", "starts"):
        print(f"Cross-REC per {key}: {total['cross']/total[key]:.4%}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
