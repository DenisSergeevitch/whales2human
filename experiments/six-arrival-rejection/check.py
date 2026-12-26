"""Ordered local timing with a six-click query. No pulse or C values in rank()."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal as D
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import csv
import gzip
import hashlib
import sys

PINS = {
    "who-clicks/voices.csv.gz": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "who-clicks/decisive-A.csv.gz": "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
    "who-clicks/decisive-B.csv.gz": "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33",
    "who-clicks/delays.csv.gz": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
    "who-clicks/development.csv.gz": "18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5",
    "pace-on-new-nights/arrivals.csv": "5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57",
}


def tables(root):
    data = {}
    for path, digest in PINS.items():
        raw = (root / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(path)
        content = gzip.decompress(raw) if path.endswith(".gz") else raw
        data[Path(path).name.split(".")[0]] = list(csv.DictReader(content.decode("ascii").splitlines()))
    return data


def stamp(r):
    return int(r["time"]), r["site"], D(r["way"])


def separation(a, b):
    angle = abs(D(a["way"]) - D(b["way"]))
    return min(angle, 360-angle)


def pulse(r):
    x = D(r["voice"+r["site"]] or "NaN")
    q = D(r["quality"+r["site"]] or "NaN")
    if q.is_finite() and q >= 2 and x.is_finite() and x > D("5.750"):
        return x
    return None


def eligible(a, b):
    x, y = pulse(a), pulse(b)
    return (x is not None and y is not None and abs(x-y) >= D(".100")
            and separation(a, b) >= 3)


def panels(data):
    old = dict(enumerate(data["voices"], 2))
    loc = {stamp(r): i for i, r in old.items()}
    assert len(loc) == len(old)
    for r, d in zip(old.values(), data["delays"], strict=True):
        assert stamp(r) == stamp(d)
        r["arr"] = {}
    for side in "AB":
        for v in data["decisive-"+side]:
            r = old[loc[stamp(v)]]
            h = v["hydrophone"]
            assert v["site"] == side and h not in r["arr"]
            marks = {10*D(t) for t in v["clicks"].split()}
            assert all(int(x) == x for x in marks)
            r["arr"][h] = set(map(int, marks))

    dev = dict(enumerate(data["development"], 2))
    by_minute = defaultdict(list)
    for r in dev.values():
        if D(r["share"]) < D(".3") and int(r["channels"]) >= 4:
            by_minute[r["time"]].append(r)
    wanted = {k for k, v in by_minute.items() if {r["site"] for r in v} == set("AB")
              and any(a["site"] == b["site"] and eligible(a, b) for a, b in combinations(v, 2))}
    assert len(wanted) == 30
    new = {i: r for i, r in dev.items() if r["time"] in wanted}
    assert sorted(new) == sorted(int(r["line"]) for r in data["arrivals"])
    for row in data["arrivals"]:
        r = new[int(row["line"])]
        r["arr"] = {h: set(map(int, row[h].split())) for h in ("A1", "B1", "C")}
        assert not r["arr"]["C"] or int(r["channels"]) >= 4
    return [("T-2942", old, 80), ("T-2956", new, 8)]


def choices(records):
    minutes = defaultdict(list)
    middle, local = {}, {}
    for i, r in records.items():
        if D(r["share"]) >= D(".3") or not r["arr"].get("C"):
            continue
        middle[i] = r["arr"]["C"]
        local[i] = sorted(r["arr"].get(r["site"]+"1", ()))
        minutes[int(r["time"])].append(i)
    for t, ids in sorted(minutes.items()):
        day = datetime.fromtimestamp(t-4*3600, timezone.utc).date().isoformat()
        edges = defaultdict(list)
        for i, j in combinations(ids, 2):
            if records[i]["site"] != records[j]["site"] and len(middle[i] & middle[j]) >= 3:
                edges[i].append(j)
                edges[j].append(i)
        for q in sorted(ids):
            if len(edges[q]) != 1:
                continue
            a, = edges[q]
            n = len(middle[q] & middle[a])
            if len(edges[a]) != 1 or n < 8 or 2*n < max(len(middle[q]), len(middle[a])):
                continue
            rivals = [i for i in ids if i != a and records[i]["site"] == records[a]["site"]
                      and len(middle[i] & middle[a]) <= 2 and eligible(records[a], records[i])]
            if rivals:
                nearest = min(rivals, key=lambda i: (separation(records[i], records[a]), i))
                yield day, q, a, nearest, local[q], {i: local[i] for i in sorted([a]+rivals)}


def match(x, y, tolerance):
    # Units throughout are tenths of a millisecond. An entry can only add edges.
    lags = {-30000}
    for v in x:
        for w in y:
            lo = v-w-tolerance
            if -30000 <= lo <= 30000:
                lags.add(lo)
    best = 0
    for lag in lags:
        i = j = count = 0
        while i < len(x) and j < len(y):
            d = x[i] - (y[j]+lag)
            if d < -tolerance:
                i += 1
            elif d > tolerance:
                j += 1
            else:
                count += 1
                i += 1
                j += 1
        best = max(best, count)
        if best == min(len(x), len(y)):
            break
    return best


def rank(x, offers, need, ms):
    if not x or not offers or not all(offers.values()) or (need and len(x) < 6):
        return None
    scores = {}
    for i, y in offers.items():
        hits = match(x[:6] if need else x, y, ms*10)
        scores[i] = hits if need else Fraction(hits, max(len(x), len(y)))
    top = max(scores.values())
    winners = [i for i in scores if scores[i] == top]
    return winners[0] if top >= need and len(winners) == 1 else None


def tally(cases, need, ms):
    rows = []
    for day, q, a, nearest, x, options in cases:
        present = rank(x, options, need, ms)
        absent = rank(x, {i:y for i, y in options.items() if i != a}, need, ms)
        rows.append((day, present == a, present is not None and present != a, absent is not None))
    return rows


def summary(rows):
    n = len(rows)
    good, wrong, false = (sum(r[j] for r in rows) for j in (1, 2, 3))
    return (f"{n}: {good} {wrong} {n-good-wrong} / {false} {n-false}"
            f"   {good/n:.3f} {false/n:.3f}")


def run(root):
    for name, records, goal in panels(tables(root)):
        cases = list(choices(records))
        assert len(cases) == goal
        print(name, "directed", len(cases), "links", len({tuple(sorted(c[1:3])) for c in cases}))
        print("options including answer", sorted(Counter(len(c[-1]) for c in cases).items()))
        print("short queries", sum(len(c[4]) < 6 for c in cases),
              "incomplete reference sets", sum(not all(c[-1].values()) for c in cases))
        full = [rank(x, {i:y for i,y in opts.items() if i in (a,b)}, 0, 40) == a
                for _, _, a, b, x, opts in cases]
        print("T-3029 full two-option correct", sum(full), "/", goal)
        print("n: correct wrong abstain / accepted-when-absent abstain   correct-rate false-rate")
        for need, ms in [(5, 40), (4, 40), (6, 40), (5, 20), (5, 80)]:
            out = tally(cases, need, ms)
            print(f"{need}/6 {ms} ms", summary(out))
            if (need, ms) == (5, 40):
                for day in sorted({r[0] for r in out}):
                    print("  only", day, summary([r for r in out if r[0] == day]))
                    print("  omit", day, summary([r for r in out if r[0] != day]))
        print("Post-score diagnostic: maximum below five and wrong links (query, answer, counts)")
        below = 0
        for day, q, a, b, x, offers in cases:
            scores = {i: match(x[:6], y, 400) for i, y in offers.items()}
            below += max(scores.values()) < 5
            chosen = rank(x, offers, 5, 40)
            if chosen is not None and chosen != a:
                print(day, q, a, scores)
        print("below five", below)
        print()


if __name__ == "__main__":
    run(Path(sys.argv[1]))
