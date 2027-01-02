import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "coda-catalogue"
PIN = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3",
}


def catalogue(sea, include_left=False):
    rows, days = [], set()
    for name in (["codas", "left-out"] if include_left else ["codas"]):
        key = f"{name}-{sea}"
        raw = (CAT / f"{key}.csv").read_bytes()
        if sha256(raw).hexdigest() != PIN[key]:
            raise ValueError(key)
        for r in csv.DictReader(raw.decode().splitlines()):
            r["date"] = date.fromisoformat(r["recording"][:8])
            r["day"] = date.fromisoformat(r["utc"][:10]) if r["utc"] else r["date"]
            days.update([r["date"], r["day"]])
            r["n"] = int(r["nClicks"])
            r["g"] = tuple(int(Decimal(r[f"ICI{i}"]) * 10000) for i in range(1, r["n"]))
            rows.append(r)
    group, end = {}, {}
    last = None
    for d in sorted(days):
        if last is None or (d - last).days > 1:
            first = d.isoformat()
        group[d] = first
        end[first] = d.isoformat()
        last = d
    good = []
    for r in rows:
        if "s9" in r["recorder"].lower() and sea == "gulf" and r["date"] >= date(2020, 4, 2):
            continue
        if min(r["g"]) > 0:
            r["block"] = group[r["date"]]
            good.append(r)
    print(sea, "input", len(rows), "removed for faults or invalid gaps", len(rows)-len(good))
    print("calendar blocks (start through end)", " ".join(f"{k}/{v}" for k,v in end.items()))
    return good


from fractions import Fraction


def assess(row):
    def clear(both):
        return not int(row["copy"]) and not int(row["goes_on"]) and (
            not int(row["louder"]) or both and int(row["louder"]) < 4)
    joint = row["found_by"] == "both"
    old, new = clear(joint), clear(False)
    assert old == (row["grade"] == "clear")
    assert (old and not new) == (joint and old and int(row["louder"]) > 0)
    return (1, joint, old, old and joint, new, new and joint)


def combine(rows):
    return tuple(map(sum,zip(*rows)))


def compare(counts):
    all_n, all_j, n, joint, new_n, new_j = counts
    assert n-new_n == joint-new_j
    difference = Fraction(joint,n)-Fraction(new_j,new_n)
    assert difference == Fraction((n-new_n)*(n-joint), n*new_n)
    return difference


for ocean in ["gulf","pacific"]:
    data = catalogue(ocean)
    blocks, lengths = defaultdict(list), defaultdict(list)
    for r in data:
        assert r["grade"] in ("clear","likely") and 3 <= r["n"] <= 10
        counts = assess(r)
        blocks[r["block"]].append(counts)
        lengths["3-5" if r["n"] <= 5 else "6-7" if r["n"] <= 7 else "8-10"].append(counts)
    print("n and joint counts in union, clear, stricter clear")
    print("all groups included",Counter(r["found_by"] for r in data))
    totals = combine(combine(a) for a in blocks.values())
    print("full",totals,"joint fractions", [round(a/b,6) for a,b in zip(totals[1::2],totals[::2])],
          "exception",round(float(compare(totals)),6))
    for length, part in sorted(lengths.items()):
        v = combine(part)
        print(length,v,"exception",round(float(compare(v)),6))
    drops = []
    for block, rows in sorted(blocks.items()):
        v = combine(rows)
        change = compare(tuple(a-b for a,b in zip(totals,v)))
        drops.append((round(float(change),6),block))
        print(block,*v,"omission effect",round(float(change),6))
    print("omission range",min(drops),max(drops))
