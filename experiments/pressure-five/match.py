"""Compare sw106 to dates of similar prior pressure and role. Standard library."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    day: str
    rec: str
    role1: bool
    five: bool
    depth: D
    speed: D


def read(path, digest):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"input version differs for {Path(path).name}")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def checked(path):
    data = read(path, S01)
    tables = [read(HERE.parents[1] / name, digest)
              for digest, name in (s.split() for s in (HERE / "inputs.sha256").read_text().splitlines())]
    motion, deployments, wear, faults, paired, shared = tables
    assert len(data) == len(motion) == 3840
    raw = defaultdict(list)
    for r in data:
        tag = r["REC"][:6]
        raw[tag if tag.startswith("sw106") else "other"].append(int(r["nClicks"]) == 5)
    for k, expected in [("sw106a", (43, 107)), ("sw106b", (25, 68)), ("other", (2881, 3665))]:
        result = sum(raw[k]), len(raw[k])
        assert result == expected
        print("raw", k, *result)
    early = [r for r in data if r["REC"][:6] == "sw106a" and r["Whale"] == "1"
             and D(r["TsTo"]) <= 30625]
    assert len(early) == 25 and sum(int(r["nClicks"]) == 5 for r in early) == 7
    print("sw106a role 1 through 30625 s, before pressure screen: 7 of 25")

    calendar = {r["tag"]: r for r in deployments}
    windows = {r["tag"]: (D(r["on_whale_s"]), D(r["off_whale_s"])) for r in wear}
    bad = defaultdict(list)
    for r in faults:
        bad[r["tag"]].append((D(r["start_s"]) - 1, D(r["end_s"]) + 1))

    def lines(table):
        return {int(r[k]) for r in table if r["table"] == "dialogues"
                for k in ("line", "other_line")}

    views = lines(paired)
    overlaps = lines(shared)
    result, screen, dates = [], defaultdict(Counter), set()
    for i, (r, m) in enumerate(zip(data, motion), 2):
        assert int(m["row"]) == i
        tag = r["REC"][:6]
        day = calendar[tag]["date"]
        dates.add(day)
        assert date.fromisoformat(day).strftime("%j") == tag[2:5]
        name = "sw" + day[2:4] + "_" + tag[2:]
        reasons = screen[tag if tag.startswith("sw106") else "other"]
        start = D(r["TsTo"])
        lo, hi = start - 7, start + D(r["Duration"])
        on, off = windows[name]
        if tag == "sw106a":
            off = min(off, D(30625))
        n = int(r["nClicks"])
        if m["motion"] != "ok":
            reasons[m["motion"]] += 1
        elif tag in ("sw078c", "sw091a"):
            reasons["skip"] += 1
        elif lo < on or hi > off:
            reasons["wear"] += 1
        elif any(a <= hi and b >= lo for a, b in bad[name]):
            reasons["pressure"] += 1
        elif i in views:
            reasons["paired"] += 1
        elif i in overlaps:
            reasons["shared"] += 1
        elif not 2 <= n <= 29 or any(D(r[f"ICI{j}"]) < D(".015") for j in range(1, n)):
            reasons["gaps"] += 1
        else:
            reasons["used"] += 1
            result.append(Mark(i, tag, day, r["REC"], int(r["Whale"]) == 1, n == 5,
                               D(m["depth_m"]), D(m["vertical_ms"])))
    assert len(dates) == 13
    print("first failed screen and retained")
    for tag in sorted(screen):
        print(tag, *[f"{k}={n}" for k, n in sorted(screen[tag].items())])
    for tag in ("sw106a", "sw106b"):
        same = [k for k, r in calendar.items() if r["wearer_code"] == calendar[tag]["wearer_code"]
                and r["date"] != calendar[tag]["date"] and int(r["marks"]) > 0]
        print(tag, "other-date dialogue tags with same wearer code", len(same))
    return result, sorted(dates - {"2014-04-16"})


def match(a, donors, depth, speed):
    # First average over all available marks of each REC on each date.
    records = defaultdict(list)
    for b in donors:
        if a.day == b.day or a.role1 != b.role1:
            continue
        if depth is not None and (abs(a.depth - b.depth) > depth or abs(a.speed - b.speed) > speed):
            continue
        records[b.day, b.rec].append(b)
    groups = defaultdict(list)
    for (day, _), rows in records.items():
        groups[day].append(rows)
    return groups


def report(label, subset, matches, omit=None, rec_weight=False):
    size = Counter(a.rec for a in subset)
    used = set()
    observed = reference = covered = weight = target = 0.
    n = 0
    for a in subset:
        w = 1 / size[a.rec] if rec_weight else 1
        weight += w
        target += w * a.five
        groups = [g for d, g in matches[a].items() if d != omit]
        if len(groups) < 3:
            continue
        used.update(b for g in groups for rec in g for b in rec)
        p = mean(mean(mean(b.five for b in rec) for rec in g) for g in groups)
        covered += w
        reference += w * p
        observed += w * a.five
        n += 1
    summary = [label, len(subset), len(size), n, len(used),
               len({b.rec for b in used}), len({b.day for b in used})]
    if not covered:
        print(*summary, "unsupported")
        return
    upper = (target - reference) / weight
    lower = upper - (weight - covered) / weight
    scores = (target / weight, observed / covered, reference / covered,
              (observed - reference) / covered, lower, upper)
    print(*summary, *(f"{100*x:.5f}" for x in scores))


def main(path):
    records, dates = checked(path)
    donors = [r for r in records if r.day != "2014-04-16"]
    print("donor candidates by date: rows, REC, fives")
    for day in dates:
        rows = [r for r in donors if r.day == day]
        print(day, len(rows), len({r.rec for r in rows}), sum(r.five for r in rows))
    # Descriptive support by recording, added after seeing the different
    # coverage of the two tags. Never uses donors’ five-click outcomes.
    print("audit REC marks | >=3 dates matching role and: depth, speed, both")
    for rec in sorted({r.rec for r in records if r.day == "2014-04-16"}):
        counts = Counter()
        cases = [a for a in records if a.rec == rec]
        for a in cases:
            days = defaultdict(set)
            for b in donors:
                if a.role1 != b.role1:
                    continue
                near = abs(a.depth - b.depth) <= 2
                pace = abs(a.speed - b.speed) <= D(".10")
                for name, take in (("depth", near), ("speed", pace), ("both", near and pace)):
                    if take:
                        days[name].add(b.day)
            for name in days:
                counts[name] += int(len(days[name]) >= 3)
        print("audit", rec, len(cases), counts["depth"], counts["speed"], counts["both"])
    print("label marks REC supported donors donor_REC dates | five% supported_five% "
          "reference% difference_pp lower_pp upper_pp")
    for tag in ("sw106a", "sw106b"):
        cases = [r for r in records if r.tag == tag]
        print(tag, sum(r.five for r in cases), "of", len(cases))
        primary = {a: match(a, donors, D(2), D(".10")) for a in cases}
        report("main", cases, primary)
        report("equal_REC", cases, primary, rec_weight=True)
        for role in (True, False):
            report("role1" if role else "others", [a for a in cases if a.role1 == role], primary)
        for label, d, v in [("tight", D(1), D(".05")), ("no_pressure", None, None)]:
            report(label, cases, {a: match(a, donors, d, v) for a in cases})
        for day in dates:
            report("omit_" + day, cases, primary, omit=day)


if __name__ == "__main__":
    main(sys.argv[1])
