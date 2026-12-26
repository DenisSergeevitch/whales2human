"""Metadata and prefix support at T-3008 origins. Never read return outcomes."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

EXP = Path("experiments").resolve()
reader = EXP/"lead_placebo.py"
assert sha256(reader.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c")
sys.path.insert(0, str(EXP))
import lead_placebo as L


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def bounds():
    path = EXP/"behaviour-labels"/"deployments.csv"
    assert sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    return {("20"+r["tag"][2:4], "sw"+r["tag"][5:]):
            (int(r["on_whale_s"])*L.SEC, int(r["off_whale_s"])*L.SEC)
            for r in records(path)}


def origins(rr):
    """Prefix eligibility only. Hold the archive flags and blocks fixed."""
    by_end = Counter(r.end for r in rr if r.focal == 1 and r.complete)
    for i, o in enumerate(rr):
        if o.focal != 1 or not o.complete or by_end[o.end] != 1:
            continue
        pre = [r for r in rr if r.start <= o.end]
        if any(r.focal == 1 for r in pre[i+1:]):
            continue
        if any(r.flag and r.reach >= o.end-60*L.SEC for r in pre):
            continue
        if any(r.block is not None and r.block <= o.end <= r.reach+7*L.SEC for r in pre):
            continue
        yield o, [r for r in pre if r.focal == 0]


def pulse(meta, r, cutoff):
    """Median of valid pulse marks on the click prefix, as in T-865."""
    vals = []
    for i, t in enumerate(r.clicks[:40], 1):
        v = meta[r.line]["IPI"+str(i)].strip()
        if t <= cutoff and v and 0 < F(v) < 20:
            vals.append(F(v))
    return median(vals) if vals else None


def run(root):
    rows, dates = L.load(root)
    L.flag_duplicates(rows, dates)
    meta = dict(enumerate(records(root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv"), 2))
    s01 = records(root/"S01"/"DominicaCodas.csv")
    ids = {r["codaNUM2018"].strip(): r["IDN"].strip() for r in s01}
    assert len(ids) == len(s01)
    wear = bounds()
    units, names = defaultdict(list), defaultdict(set)
    total, pair = Counter(), Counter()
    print("tag IDN B mapped disagree origins named_in_bounds mapped_in_bounds history X both")
    for r in rows:
        units[r.tag].append(r)
    for tag, rr in sorted(units.items()):
        rr.sort(key=lambda r: (r.start, r.line))
        assert len({meta[r.line]["Name"] for r in rr}) == 1
        focal = [r for r in rr if r.focal == 1]
        total["A"] += sum(r.focal == 0 for r in rr)
        total["A_known"] += sum(r.focal == 0 and int(meta[r.line]["IDN"]) not in (0, 9999)
                                for r in rr)
        if not focal:
            continue
        person, = {int(meta[r.line]["IDN"]) for r in focal}
        assert all(meta[r.line]["Whale"] == "1" for r in focal)
        valid = person > 0 and person != 9999
        if valid:
            names[person].add(dates[tag])
        mapped = {r.line: ids.get(meta[r.line]["codaNUM2018"].strip().removesuffix(".0"))
                  for r in focal}
        c = Counter(B=len(focal), mapped=sum(v is not None for v in mapped.values()),
                    disagree=sum(v is not None and v != str(person) for v in mapped.values()))
        on, off = wear[dates[tag][-4:], tag]
        for o, other in origins(rr):
            c["origins"] += 1
            b, e = o.start, o.end
            if not valid:
                c["unnamed"] += 1
                continue
            if b-7*L.SEC < on or e+4*L.SEC > off:
                c["bounds_lost"] += 1
                continue
            c["named_in_bounds"] += 1
            c["mapped_in_bounds"] += mapped[o.line] == str(person)
            earlier = [r for r in other if b-7*L.SEC < r.start <= b-L.SEC]
            witness = [r for r in other if b-L.SEC < r.start <= b
                       and any(b <= t <= e for t in r.clicks)]
            c["history"] += bool(earlier)
            c["X"] += bool(witness)
            c["both"] += bool(earlier and witness)
            for r in earlier:
                for w in witness:
                    a, v = meta[r.line], meta[w.line]
                    pair["pairs"] += 1
                    pair["known_distinct"] += (int(a["IDN"]) not in (0, 9999)
                                               and int(v["IDN"]) not in (0, 9999)
                                               and a["IDN"] != v["IDN"])
                    if not (a["REC"] == v["REC"] and a["Bout"] == v["Bout"]):
                        pair["different_context"] += 1
                        continue
                    slot = "same" if a["Whale"] == v["Whale"] else "different"
                    pair[slot+"_slot"] += 1
                    x, y = pulse(meta, r, b-L.SEC), pulse(meta, w, e)
                    if x is None or y is None:
                        pair[slot+"_no_ipi"] += 1
                    elif 25*max(x, y) > 26*min(x, y):
                        pair[slot+"_ipi_gt4pct"] += 1
        print(tag, person, *(c[k] for k in ("B", "mapped", "disagree", "origins",
              "named_in_bounds", "mapped_in_bounds", "history", "X", "both")))
        total.update(c)
    assert total["origins"] == 1052
    print("named wearers by number of dates", sorted(Counter(map(len, names.values())).items()))
    print("support", sorted(total.items()))
    print("earlier A and witness A pairs with multiplicity", sorted(pair.items()))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
