"""Guaranteed distinct starting clicks among positive T-3198 silences."""
import csv
import hashlib
import math
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "coda-answer"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name, expected):
    path = ROOT / name
    check(hashlib.sha256(path.read_bytes()).hexdigest() == expected, name)
    with path.open(newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            key = row["recorder"], row["recording"], row["first"]
            yield line, key, row


def micros(s):
    return int(Decimal(s)*1000000)


@dataclass(frozen=True)
class Gap:
    line: int
    lo: int
    hi: int
    bearing: float
    height: float
    printed: str

    def distance(self, other):
        a, b = map(math.radians, (self.height, other.height))
        d = math.radians(self.bearing-other.bearing)
        z = math.sin((a-b)/2)**2 + math.cos(a)*math.cos(b)*math.sin(d/2)**2
        return math.degrees(2*math.asin(math.sqrt(min(1., max(0., z)))))


def data():
    ends, groups, dates = defaultdict(list), defaultdict(list), set()
    total, censored, before_first, before_last = 0, 0, [], []
    for _, key, r in read("rows.csv",
                          "73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b"):
        if not r["out"]:
            ends[key].append(micros(r["last"]))
    for line, key, r in read("scored/score-listeners.csv",
                             "b890b90e45cf36e7bdf3ad743a3f09eba97e7eee18fea428c908198e4adcd54a"):
        if r["window"] != "coda":
            continue
        total += 1
        dates.add(key[1][:8])
        check(len(ends[key]) == 1 and micros(key[-1]) == micros(r["start"]), key)
        if float(r["silence"]) == 0:
            continue
        a, z, p = micros(key[-1]), ends[key][0], micros(r["pace"])
        lo = a - 2*(p+500) - 1000
        hi = z + 4000000 + 1000
        if r["silence"] == "inf":
            censored += 1
        else:
            length = micros(r["silence"])
            check(length >= 4000000, line)
            hi = min(hi, z+17000000-length+1500)
            if hi < a:
                before_first.append(line)
            if hi < z:
                before_last.append(line)
        check(lo <= hi, line)
        groups[key[:2]].append(Gap(line, lo, hi, float(r["bearing"]), float(r["height"]), r["silence"]))
    n = sum(map(len, groups.values()))
    check((total,n)==(402,72), "parent totals")
    print("total, positive, censored, positive files, dates", total,n,censored,len(groups),len(dates))
    print("necessarily before first or last, by listener file line", before_first,before_last)
    return groups, dates


def partition(rows, allowed):
    """Try every unlabeled partition better than the incumbent, one row at a time."""
    best = [[i] for i in rows]

    def visit(index, blocks):
        nonlocal best
        if len(blocks) >= len(best):
            return
        if index == len(rows):
            best = [list(g) for g in blocks]
            return
        i = rows[index]
        for group in blocks:
            if all(j in allowed[i] for j in group):
                group.append(i)
                visit(index+1, blocks)
                group.pop()
        visit(index+1, blocks+[[i]])

    visit(0, [])
    return best


def certificate(rows, allowed):
    """A subset with every pair incompatible must contribute that many events."""
    for n in range(len(rows), 0, -1):
        for choice in combinations(rows,n):
            if all(b not in allowed[a] for a,b in combinations(choice,2)):
                return choice


def audit(groups, dates, mode):
    print(mode)
    lower, isolated, pair_count = 0, 0, 0
    totals = defaultdict(lambda: [0,0])
    for (rec,file), rows in sorted(groups.items()):
        allowed = {r:set() for r in rows}
        for a,b in combinations(rows,2):
            time = max(a.lo,b.lo) <= min(a.hi,b.hi)
            angle = a.distance(b) <= 6.2 + 1e-8
            if mode == "both" and a.printed == b.printed != "inf":
                print("  additional equal printed lengths", a.line,b.line,a.printed,
                      "possible", time and angle)
            if (mode == "time" or angle) and (mode == "angle" or time):
                allowed[a].add(b)
                allowed[b].add(a)
                pair_count += 1
                if mode == "both":
                    print("  possible", rec,file,a.line,b.line,a.printed,b.printed,"separation",
                          f"{a.distance(b):.5f} deg", "time",
                          f"{max(a.lo,b.lo)/1e6:.6f}..{min(a.hi,b.hi)/1e6:.6f}")
        cover = partition(rows, allowed)
        witness = certificate(rows, allowed)
        check(len(cover)==len(witness), (mode,file,"need separate search"))
        isolated += sum(not v for v in allowed.values())
        lower += len(cover)
        if len(cover) < len(rows):
            print("  ", rec, file, "joint candidates", [[k.line for k in c] for c in cover if len(c)>1],
                  "separated", [k.line for k in witness])
        totals[file[:8]][0] += len(cover)
        totals[file[:8]][1] += len(rows)
    print("pairs possible", pair_count, "isolated", isolated, "distinct at least", lower)
    if mode == "both":
        for date in sorted(dates):
            bound,n = totals[date]
            print(date, f"{bound}/{n}", "omitted", f"{lower-bound}/{72-n}", f"{(lower-bound)/(72-n):.6f}")


if __name__ == "__main__":
    groups, dates = data()
    for mode in ("both","time","angle"):
        audit(groups, dates, mode)
