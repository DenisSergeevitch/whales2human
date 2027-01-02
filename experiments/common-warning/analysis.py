#!/usr/bin/env python3
"""Common clocks and common ending labels. Run from the repository root."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

ROOT = Path("experiments/own-clicks")
HASH = {
    "calls": (
        "654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f",
        "ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5"),
    "live": (
        "a559654b55335acf80512ca3ace4cc79962a5852de3d80b960468659daea2e37",
        "91f85e1351313b2e1130f8111285c97d76c4de61955b257d3fbbf072ed3a972a",
        "53b7efb11ac4bb2301c0387385a1d88ebf6b602ca02ca585e1d4f30df86ca540"),
    "others": (
        "2262ffea53743e91d2f2679f44dc907d6ad8bf7095e7abbd5f4cba57bd43746d",
        "68fa6fe6783bfa88357105e28e980c95870a367abb2fe6f11377883d5dec932c")}
READERS = ("cut", "second")
TRACKS = ("place", "second", "voice")


def rows(name):
    for part, digest in enumerate(HASH[name], 1):
        path = ROOT / f"{name}-{part}.csv"
        assert sha256(path.read_bytes()).hexdigest() == digest, path
        with path.open(encoding="utf-8", newline="") as f:
            for line, r in enumerate(csv.DictReader(f), 2):
                r["id"] = f"{part}:{line}"
                yield r


def sure(r, p):
    return (r["kind"] != "lost" and r[p+"_click"] != "" and
            r[p+"_after"] == "0" and r[p+"_sure"] == "1" and r[p+"_left"] != "")


def blocks(live):
    """Connected components of encounter and date, before requiring a forecast."""
    dates = defaultdict(set)
    for r in live:
        dates[r["encounter"]].add(r["file"][:8])
    label = {d: d for days in dates.values() for d in days}
    while True:
        old = label.copy()
        for days in dates.values():
            first = min(label[d] for d in days)
            for d in days:
                label[d] = first
        if label == old:
            return label


def us(value):
    return int(Decimal(value) * 1000)  # printed ms to microseconds


def tracks(c, o):
    offset = int((Decimal(o["voice_start"]) - Decimal(c["start"])) * 1_000_000)
    for name, gaps, start, n in (
            ("place", c["gaps_ms"], 0, c["clicks"]),
            ("second", o["second_gaps_ms"], 0, c["second_clicks"]),
            ("voice", o["voice_gaps_ms"], offset, c["voice_clicks"])):
        times = list(accumulate(map(us, gaps.split()), initial=start))
        assert len(times) == int(n) and times == sorted(times)
        yield name, times


def advance(count):
    return count in (1, 2)


def score(times, end, voice):
    """Remaining at the credited sound cutoff, its label range and legacy hit."""
    delta = [t - end - 21000 for t in times]
    err = [50 * (i + 1) + 100 * voice for i in range(len(times))]
    n = sum(d > 0 for d in delta)
    lo = sum(d > e for d, e in zip(delta, err))
    hi = sum(d > -e for d, e in zip(delta, err))
    possible = [advance(i) for i in range(lo, hi+1)]
    legacy = sum(t > end + 1600 for t in times) <= 2
    # Independent order-statistic check. No count of suffix members.
    third = times[-3] if len(times) >= 3 else float("-inf")
    assert advance(n) == (third <= end + 21000 < times[-1])
    assert legacy == (third <= end + 1600)
    return n, min(possible), max(possible), legacy


def compare(r, c, o):
    ends = [us(r[p+"_end_ms"]) for p in READERS]
    ans = {}
    exact, outer = [], []
    for name, times in tracks(c, o):
        a, b = [score(times, t, name == "voice") for t in ends]
        ans[name] = (a[0], b[0], a[3], b[3])
        exact.append(advance(a[0]) - advance(b[0]))
        outer.extend([a[1] - b[2], a[2] - b[1]])
    ans["bounds"] = (min(exact), max(exact), min(outer), max(outer))
    ans["id"], ans["date"], ans["enc"] = r["id"], r["file"][:8], r["encounter"]
    ans["ends"], ans["diff"] = ends, min(ends) - us(r["since_ms"])
    return ans


def bounds(panel):
    return tuple(sum(v) for v in zip(*(x["bounds"] for x in panel)))


def rates(counts, n):
    return " ".join(f"{v:+d}({100*v/n:+.2f})" for v in counts)


def report(panel, label, title):
    n = len(panel)
    groups = defaultdict(list)
    for x in panel:
        groups[label[x["date"]]].append(x)
    print(f"\n{title} n={n} file dates={len(set(x['date'] for x in panel))}"
          f" encounters={len(set(x['enc'] for x in panel))} blocks={len(groups)}")
    if len(groups) < 2:
        return None
    print("A later / equal / B later", *(sum((a > b, a == b, a < b)[i]
          for a, b in (x["ends"] for x in panel)) for i in range(3)))
    for name in TRACKS:
        pairs = [x[name] for x in panel]
        print(name)
        for j, p in enumerate(READERS):
            left = [z[j] for z in pairs]
            print(" ", p, "0 / 1-2 / 3+", left.count(0), sum(map(advance, left)),
                  sum(k >= 3 for k in left), "legacy <=2", sum(z[j+2] for z in pairs))
        table = Counter((advance(a), advance(b)) for a, b, _, _ in pairs)
        print("  both / A only / B only / neither", table[1,1], table[1,0],
              table[0,1], table[0,0], "A-B", rates([table[1,0]-table[0,1]], n))
        for state in ((True, False), (False, True)):
            for x in panel:
                a, b = x[name][:2]
                if (advance(a), advance(b)) == state:
                    print("  witness live part:line", x["id"], "end us", *x["ends"],
                          "remaining", a, b)
                    break
    totals = bounds(panel)
    print("bounds exact min max / widened min max, counts (percentage points)")
    print("all", rates(totals, n))
    print("block start, represented file dates, n, within-block bounds, deletion bounds")
    low = [totals[2] / n]
    largest = min(groups, key=lambda d: (-len(groups[d]), d))
    for key, group in sorted(groups.items()):
        within = bounds(group)
        rest = tuple(a-b for a, b in zip(totals, within))
        m = n - len(group)
        low.append(rest[2] / m)
        dates = ",".join(sorted(set(x["date"] for x in group)))
        print(key, dates, len(group), *within, "omit", rates(rest, m),
              "*" if key == largest else "-")
    print("minimum widened lower end over full and omissions, pp", f"{100*min(low):+.3f}")
    return min(low), totals[3] / n


def main():
    t = [0, 40000, 100000, 220000, 300000]
    assert [score(t, e, False)[0] for e in [79000, 79000, 279000]] == [2, 2, 0]
    assert score(t, 79000, False)[1:3] == (False, True)
    live = [r for r in rows("live") if r["sea"] == "gulf"]
    print("Gulf live rows", len(live))
    live = [r for r in live if not (r["deployment"] == "dep04_s9" and r["file"][:8] >= "20200402")]
    print("after S9 screen", len(live), sorted(Counter(r["kind"] for r in live).items()))
    label = blocks(live)
    key = lambda r: tuple(r[k] for k in ("deployment", "encounter", "file", "start", "clicks"))
    calls, others = defaultdict(list), defaultdict(list)
    for c in rows("calls"):
        calls[key(c)].append(c)
    for o in rows("others"):
        others[o["file"], o["start"]].append(o)
    for p in READERS:
        chosen = [r for r in live if sure(r, p)]
        print(p, "parent", sum(int(r[p+"_left"]) <= 2 for r in chosen), "/", len(chosen))
    both = [r for r in live if all(sure(r, p) for p in READERS)]
    counted = [r for r in both if r["kind"] == "counted"]
    print("both", len(both), "both counted", len(counted))
    frequency = Counter(key(r) for r in counted)
    pairs = []
    for r in counted:
        cs, os = calls[key(r)], others[r["file"], r["start"]]
        if frequency[key(r)] == len(cs) == len(os) == 1:
            pairs.append(compare(r, cs[0], os[0]))
        else:
            print("ambiguous or unmatched live part:line", r["id"])
    print("linked", len(pairs))
    strict = report([x for x in pairs if x["diff"] > 100], label, "strict")
    ties = report([x for x in pairs if x["diff"] >= -100], label, "allow ties")
    verdict = "unresolved"
    if strict and ties:
        if strict[1] < .10:
            verdict = "below ten points even at the strict upper bound"
        elif min(strict[0], ties[0]) >= .10:
            verdict = "robust lead of at least ten points"
    print("verdict:", verdict)


if __name__ == "__main__":
    main()
