"""Reconstruct #3481, then ask what the prefix already contains. Python 3.10+."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path


def read(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unrecognized input: {path}")
    with open(path, encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


@dataclass(frozen=True)
class Mark:
    line: int
    day: str
    tag: str
    rec: str
    bout: str
    role: str
    focal: str
    wearer: str
    start: float
    end: float
    form: str
    agrees: bool


def mark(i, r):
    d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
    t = float(r["TsTo"])
    typ = r["guy_coda_type"].strip()
    return Mark(
        i,
        f"{y}-{m}-{d}",
        r["Tag"],
        r["REC"],
        r["Bout"],
        r["Whale"],
        r["Focal"],
        r["IDN"],
        t,
        t + float(r["Duration"]),
        typ,
        typ == r["decision_tree_coda_type"].strip(),
    )


def screened(rows):
    spans = read(
        "experiments/behaviour-labels/deployments.csv",
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    )
    bounds = {
        r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in spans
    }
    bad = set()
    for p in read(
        "tools/coda-pairs.csv",
        "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    ):
        if p["table"] == "S19A":
            i, j = int(p["line"]), int(p["other_line"])
            if rows[i].focal == rows[j].focal == "1.0":
                bad.update((i, j))
    keep = {}
    for i, r in rows.items():
        lo, hi = bounds["sw" + r.day[2:4] + "_" + r.tag[2:]]
        if (
            i not in bad
            and lo <= r.start <= r.end <= hi
            and r.tag != "sw061b"
            and r.day != "2014-04-29"
        ):
            keep[i] = r
    return keep


def order(r):
    return r.start, r.end, r.line


def parent(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.rec].append(r)
    counts = Counter()
    for group in groups.values():
        group.sort(key=order)
        hist = []
        for i, b in enumerate(group):
            if b.focal != "1.0" or not b.form:
                continue
            h = hist[-5:]
            hist.append(b)
            if not i:
                counts["first"] += 1
                continue
            a = group[i - 1]
            recent = {r.form for r in h}
            if a.focal != "0.0" or not a.form:
                counts["not outside"] += 1
            elif a.end > b.start:
                counts["overlap"] += 1
            elif b.start - a.end > 10:
                counts["late"] += 1
            elif len(h) < 2:
                counts["short"] += 1
            elif a.form in recent:
                counts["recent"] += 1
            else:
                counts["foreign"] += 1
                options = {a.form} | {
                    r.form
                    for r in group[: i - 1]
                    if r.focal == "0.0"
                    and r.form
                    and b.start - 60 <= r.start < a.start
                    and r.form not in recent
                }
                yield a, b, h, options
    print("B", sum(counts.values()), dict(counts))


def prefix(rows, a, wearer):
    local = sorted(
        (r for r in rows if r.tag == a.tag and r.end < a.start and r.form), key=order
    )
    own = [r.form for r in local if r.focal == "1.0"]
    earlier = [
        r.form
        for r in rows
        if r.day < a.day
        and r.focal == "1.0"
        and r.form
        and wearer not in ("0", "9999", "")
        and r.wearer == wearer
    ]
    first = {}
    third = Counter()
    for r in local:
        if r.bout == a.bout:
            assert r.focal in {"0.0", "1.0"}
            who = "B" if r.focal == "1.0" else "A" if r.role == a.role else "C"
            if who == "C":
                third[r.form] += 1
            first.setdefault(r.form, who)
    return own, earlier, first, third


def audit(rows, cases, verify=False):
    totals = Counter()
    days = defaultdict(Counter)
    matches = []
    for a, b, h, options in cases:
        if any(r.line not in rows for r in [a, b, *h]):
            continue
        hit = int(a.form == b.form)
        prior = prefix(rows.values(), a, h[-1].wearer)
        if verify:
            truncated = [
                r
                for r in rows.values()
                if r.day < a.day or (r.tag == a.tag and r.start < a.start)
            ]
            assert prefix(truncated, a, h[-1].wearer) == prior
            truncated.append(replace(b, start=a.start, end=a.start))
            assert prefix(truncated, a, h[-1].wearer) == prior
        own, earlier, first, third = prior
        n = own.count(a.form)
        m = earlier.count(a.form)
        c = third[a.form]
        origin = first.get(a.form, "unseen")
        s = Counter(
            N=1,
            hits=hit,
            miss=1 - hit,
            older=int(n + m > 0),
            C=int(c > 0),
            Cfirst=int(origin == "C"),
            both=int(n + m > 0 and c > 0),
            priorHit=hit * int(n + m + c > 0),
        )
        s["B" + str(min(n + m, 2))] += 1
        s["first_" + origin] += 1
        if len(options) > 1:
            s["parentN"] += 1
            s["parentHit"] += hit
            s["expected"] += Fraction(int(b.form in options), len(options))
        if len(own) >= 6:
            s["control"] += 1
            if own[-1] not in own[-6:-1]:
                s["hidden"] += 1
                s["rediscovered"] += int(own[-1] in own[:-6])
        freq = Counter(own + earlier)
        rivals = {
            f
            for f, who in first.items()
            if who == "C"
            and f != a.form
            and f not in {r.form for r in h}
            and min(freq[f], 2) == min(n + m, 2)
        }
        if a.bout != b.bout:
            s["otherBout"] += 1
        elif any(r.end >= a.start for r in h):
            s["unfinished"] += 1
        elif not rivals:
            s["noRival"] += 1
        else:
            s["pairs"] += 1
            s["Awin"] += hit
            s["Cscore"] += Fraction(int(b.form in rivals), len(rivals))
        if hit:
            matches.append(
                (
                    b.day,
                    b.tag,
                    b.start,
                    b.line,
                    len(options) > 1,
                    n,
                    len(own),
                    m,
                    len(earlier),
                    origin,
                    c,
                )
            )
        days[b.day].update(s)
        totals.update(s)
    print("totals", dict(totals))
    print(
        "date N hit miss older C Cfirst both priorHit pairs Awin Cscore | omit date: priorHit A-C"
    )
    for day, s in sorted(days.items()):
        print(
            day,
            *(
                s[k]
                for k in [
                    "N",
                    "hits",
                    "miss",
                    "older",
                    "C",
                    "Cfirst",
                    "both",
                    "priorHit",
                    "pairs",
                    "Awin",
                    "Cscore",
                ]
            ),
            "|",
            totals["priorHit"] - s["priorHit"],
            totals["Awin"] - s["Awin"] - totals["Cscore"] + s["Cscore"],
        )
    print("date comparison Bsame/total earlierID/total first Ccount")
    for day, _, _, _, *values in sorted(matches):
        print(day, *values)


def inspect_matches(rows, cases):
    """Post hoc timing checks on the original four, with no change to eligibility."""
    for a, b, h, options in sorted(
        cases, key=lambda x: (x[1].day, x[1].tag, *order(x[1]))
    ):
        if a.form != b.form:
            continue
        local = [r for r in rows if r.tag == a.tag]
        prior = [r for r in local if r.form == a.form and r.end < a.start]
        outside = [
            r
            for r in prior
            if r.bout == a.bout and r.focal == "0.0" and r.role != a.role
        ]
        clean = [
            r
            for r in prior
            if not any(t != r and t.start <= r.end and t.end >= r.start for t in local)
        ]
        seen = {}
        for r in sorted(prior, key=order):
            if r.bout == a.bout:
                who = "B" if r.focal == "1.0" else "A" if r.role == a.role else "C"
                seen.setdefault(who, round(a.start - r.start, 2))
        print(
            b.day,
            "parent comparison",
            len(options) > 1,
            "gap ms",
            round((b.start - a.end) * 1000, 1),
            "unfinished B",
            sum(r.end >= a.start for r in h),
            "isolated B",
            sum(r.focal == "1.0" for r in clean),
            "isolated C",
            sum(r in outside for r in clean),
            "C lead s",
            sorted(round(a.start - r.start, 2) for r in outside),
            "first appearances before A (lead s)",
            seen,
        )


if __name__ == "__main__":
    raw = read(
        sys.argv[1], "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    rows = {i: mark(i, r) for i, r in enumerate(raw, 2)}
    cases = list(parent(rows.values()))
    print("all")
    audit(rows, cases, True)
    print("screened")
    audit(screened(rows), cases)
    inspect_matches(rows.values(), cases)
    print("classifier agreement on original hits and witnesses only")
    for a, b, h, _ in cases:
        if a.form == b.form:
            own, earlier, _, third = prefix(
                [r for r in rows.values() if r.agrees], a, h[-1].wearer
            )
            print(
                b.day,
                "A+B",
                a.agrees and b.agrees,
                "B",
                own.count(a.form) + earlier.count(a.form),
                "C",
                third[a.form],
            )
