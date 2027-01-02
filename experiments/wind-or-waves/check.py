"""When wave height and wind disagree, which day has the longer echo?"""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction as F
import gzip
import sys
from hashlib import sha256
from io import StringIO
from itertools import combinations
from math import isfinite, log, sqrt
from pathlib import Path
from statistics import mean, fmean

BASE = Path(__file__).resolve().parents[1]
GULF, PACIFIC, ATLANTIC = "Gulf", "Pacific", "Atlantic"
P, A = "echo-steps/new/", "one-against-four/new/"
SHA = {
    "gulf-mended/echo-and-waves/waves.csv":
        "2d9d12eaeb4e8c579fa24b2f25bb56cee0861df2160a035df477fc67d96386dc",
    "echo-and-waves/weather.csv":
        "476ec9cea19586cefd46587cc4afce34c50ebe57f537c23ba1861b29407aa7d7",
    P + "recordings.csv.gz": "a1a56d4619b57dde928560a052835ffaa5c91c10420cd38e66440c282a7840c6",
    P + "lines.csv.gz": "feb52cab0f8007ea7795b867c4eef91f430a676aa21dc6905c72dc8dcb0cf20f",
    P + "tails.csv.gz": "b065c37896d967e8f7742ec783cfba42e88fc7a6f2e8ff690231e4d2a1146266",
    P + "weather.csv": "64199d217f733aaa26ec7cb624dc52ce6bc9b68ce6deb81918f6616bc7030833",
    A + "recordings.csv": "b5b49b49e03be76620082d8d4919acf387138a07a46a590e537e86b9c52a7f51",
    A + "tails.csv": "4fac4c1f478d152307cc94ae394c1f393fe761436548b00ba471c912c9480703",
    A + "weather.csv": "d5ad5deca4ff5429fc92714642e4c42049175a2fc4a3891eb17ef163e541f8f8",
}


def table(name):
    data = (BASE / name).read_bytes()
    packed = name.endswith(".gz")
    if not packed:
        data = data.replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == SHA[name], name
    return list(DictReader(StringIO((gzip.decompress(data) if packed else data).decode())))


def weather(name):
    data = table(name)
    lookup = {r["call"]: r for r in data}
    assert len(lookup) == len(data)
    return lookup


@dataclass(frozen=True)
class Unit:
    rec: str
    times: tuple
    echo: float
    direct: float
    wind: F
    height: F
    flag: bool

    @property
    def dates(self):
        return {t.date() for t in self.times}


def combine(rows):
    return Unit(rows[0].rec, tuple(sorted(t for r in rows for t in r.times)),
                fmean(r.echo for r in rows), fmean(r.direct for r in rows),
                mean(r.wind for r in rows), mean(r.height for r in rows),
                any(r.flag for r in rows))


def gulf(revision=None):
    weather_by_id = weather("echo-and-waves/weather.csv")
    if revision is not None:
        # Post hoc. #5709 places the third S1 farther east.
        data = Path(revision).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(data).hexdigest() == (
            "688836962a766e2a94deb69c70c3ec0ec7fef1440048ae1645e23fae36eea169")
        fixes = {r["call"]: r for r in DictReader(StringIO(data.decode()))}
        assert len(fixes) == 14 and fixes.keys() <= weather_by_id.keys()
        assert all(weather_by_id[k]["time"] == r["time"] for k, r in fixes.items())
        weather_by_id.update(fixes)
    chains = []
    for r in sorted(table("gulf-mended/echo-and-waves/waves.csv"),
                    key=lambda r: (r["deployment"], r["time"])):
        t, rec = datetime.fromisoformat(r["time"]), r["deployment"]
        if revision is not None:
            assert (r["call"] in fixes) == (rec == "dep03_s1")
        w = weather_by_id[r["call"]]
        if (not chains or rec != chains[-1][-1].rec or
                (t-chains[-1][-1].times[0]).total_seconds() >= 86400):
            chains.append([])
        bad = r["place"].upper().startswith("S9") and t >= datetime(2020, 4, 2)
        chains[-1].append(Unit(rec, (t,), float(r["value"]), float(r["click"]),
                              F(w["wind"]), F(w["height"]), bad))
    # compare.py excludes a deployment with just one day after joining.
    counts = Counter(g[0].rec for g in chains)
    return [combine(g) for g in chains if counts[g[0].rec] >= 2]


def trim(values):
    x = sorted(values)
    k = len(x)//5
    return fmean(x[k:len(x)-k])


def recordings(region):
    pacific = region == PACIFIC
    prefix = P if pacific else A
    ext = ".csv.gz" if pacific else ".csv"
    records = table(prefix+"recordings"+ext)
    wx = weather(prefix+"weather.csv")
    if pacific:
        counts = Counter((r["recording"], r["sense"]) for r in table(P+"lines.csv.gz"))

    def key(row):
        return row["recording"] if pacific else row["recorder"]+"_"+row["stamp"]

    usable = defaultdict(list)
    for r in table(prefix+"tails"+ext):
        if float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25 and float(r["ms"]) >= 80:
            usable[key(r)].append(r)
    grouped = defaultdict(list)
    for r in records:
        identifier = key(r)
        v = usable[identifier]
        if r["error"] or len(v) < 5 or identifier not in wx:
            continue
        w = wx[identifier]
        if pacific:
            n, rev = counts[identifier, "1"], counts[identifier, "-1"]
            rec = identifier[2:-16]
            t = datetime.fromisoformat(w["time"])
            flag = any(k in identifier.lower() for k in
                       ("wake", "kauai_a_01", "phr_a_05", "saipan_a_06_150529_004945",
                        "saipan_a_06_20150529_004945"))
        else:
            n, rev = int(r["lines_twice"]), int(r["turned_twice"])
            rec = r["recorder"]
            t = datetime.strptime(r["stamp"], "%Y%m%dT%H%M%SZ")
            flag = rec in ("VAC2019-510", "WIL2020-371")
        if n < 5 or 5*rev > n:
            continue
        echo = trim(log(float(q["tail_ms"])) - .51*log(float(q["ms"])/200) for q in v)
        clicks = [float(q["click_ms"] or "nan") for q in v]
        direct = (trim(map(log, clicks)) if all(x > 0 and isfinite(x) for x in clicks)
                  else float("nan"))
        unit = Unit(rec, (t,), echo, direct, F(w["wind"]), F(w["height"]), flag)
        grouped[identifier if pacific else (rec, t.date())].append(unit)
    batches = [combine(rows) for rows in grouped.values()]
    cnt = Counter(u.rec for u in batches)
    return [u for u in batches if cnt[u.rec] >= 2]


def rank_tie(rows, field, within):
    def ranks(k):
        data = [getattr(u, k) for u in rows]
        out = []
        for i, u in enumerate(rows):
            same = [j for j, v in enumerate(rows) if v.rec == u.rec]
            pool = [data[j] for j in same] if within else data

            def mid(d):
                return .5 + sum(1 if z < d else .5 if z == d else 0 for z in pool)
            out.append(mid(data[i])/(len(pool)+1) - .5 if within
                       else mid(data[i]) - fmean(mid(data[j]) for j in same))
        return out
    a, b = ranks("echo"), ranks(field)
    return sum(x*y for x, y in zip(a, b))/sqrt(sum(x*x for x in a)*sum(y*y for y in b))


@dataclass(frozen=True)
class Pair:
    high: Unit
    low: Unit
    echo: int
    direct: int

    @property
    def dates(self):
        return self.high.dates | self.low.dates

    @property
    def rec(self):
        return self.high.rec


def pairs(rows, opposed):
    def twice(d):
        return 1 if abs(d) <= 1e-12 else 2*int(d > 0)

    out = []
    for a, b in combinations(rows, 2):
        if a.rec != b.rec or a.dates & b.dates or not all(isfinite(x.direct) for x in (a, b)):
            continue
        if a.wind == b.wind or a.height == b.height:
            continue
        high, low = (a, b) if a.height > b.height else (b, a)
        if (high.wind < low.wind) == opposed:
            out.append(Pair(high, low, twice(high.echo-low.echo), twice(high.direct-low.direct)))
    # Check every ordered comparison by a second enumeration.
    independent = set()
    for x in rows:
        for y in rows:
            if x.rec != y.rec or not isfinite(x.direct+y.direct) or y.height >= x.height:
                continue
            if x.wind == y.wind or (x.wind < y.wind) != opposed:
                continue
            if any(a.date() == b.date() for a in x.times for b in y.times):
                continue
            scores = [(a-b > 1e-12) + (a-b >= -1e-12)
                      for a, b in ((x.echo, y.echo), (x.direct, y.direct))]
            independent.add(Pair(x, y, *scores))
    assert set(out) == independent and len(out) == len(independent)
    return out


def disjoint(items):
    taken, keep = set(), []
    for p in sorted(items, key=lambda z: (max(z.dates), min(z.dates), z.rec,
                                          *sorted((z.high.times, z.low.times)))):
        if not p.dates & taken:
            keep.append(p)
            taken.update(p.dates)
    return keep


def rates(items):
    return tuple(F(sum(getattr(p, k) for p in items), 2*len(items)) for k in ("echo", "direct"))


def fmt(v):
    return round(100*float(v), 2)


def describe(label, items):
    if not items:
        print(label, "unavailable")
        return
    recs = sorted({p.rec for p in items})
    dates = set().union(*(p.dates for p in items))
    print(label, "pairs", len(items), "recorders", len(recs), "dates", len(dates),
          "echo, direct points", *(float(v*len(items)) for v in rates(items)),
          "rates", *map(fmt, rates(items)))
    if label != "opposed":
        return
    print("joint counts (2=right, 1=tie, 0=wrong)",
          sorted(Counter((p.echo, p.direct) for p in items).items()))
    for recorder in recs:
        part = [p for p in items if p.rec == recorder]
        print(recorder, len(part), *(float(v*len(part)) for v in rates(part)))
    by_rec = [rates([p for p in items if p.rec == k]) for k in recs]
    equal = tuple(map(mean, zip(*by_rec)))
    print("equal", *map(fmt, equal))
    if len(recs) < 3 or len(items) < 10:
        print("undecided")
        return
    leave = [rates([p for p in items if p.rec != r]) for r in recs]
    date = [rates(part) for d in dates if (part := [p for p in items if d not in p.dates])]
    for title, versions in [("recorder", leave), ("date", date)]:
        print("drop", title, "ranges echo, direct, difference",
              [(fmt(min(x)), fmt(max(x))) for x in zip(*[(a, b, a-b) for a, b in versions])])
    print("passes", all(a > max(F(1, 2), b) for a, b in (rates(items), equal, *leave)))
    for p in items:
        if p.echo == 0:
            print("counterexample", p.rec, [(u.times[0].date().isoformat(), float(u.height),
                  float(u.wind), round(u.echo, 4)) for u in [p.high, p.low]])
            break


def examples():
    low = Unit("r", (datetime(2020, 1, 1),), .1, .3, F(2), F(1), False)
    high = Unit("r", (datetime(2020, 1, 2),), .2, .2, F(1), F(2), False)
    tie = Unit("r", (datetime(2020, 1, 1),), .2, .1, F(2), F(1), False)
    assert pairs([low, high], True) == [Pair(high, low, 2, 0)]
    assert pairs([high, tie], True) == [Pair(high, tie, 1, 2)]
    assert not pairs([high, low], False)
    assert not pairs([low, tie], True)
    assert trim([0, 1, 2, 3, 100]) == 2


def main():
    examples()
    data = [(GULF, gulf(), (78, .65, .79)),
            (PACIFIC, recordings(PACIFIC), (86, .33, .45)),
            (ATLANTIC, recordings(ATLANTIC), (57, .51, .24))]
    if len(sys.argv) == 2:
        data.append(("Gulf after #5709 (post hoc)", gulf(sys.argv[1]), (78, .67, .78)))
    elif len(sys.argv) != 1:
        raise SystemExit("usage: check.py [path to #5709 weather.csv]")
    for name, rows, reference in data:
        stats = (len(rows), *(round(rank_tie(rows, k, name == ATLANTIC), 2)
                               for k in ("wind", "height")))
        print(name, stats, "excluded from paired test", sum(not isfinite(r.direct) for r in rows))
        assert stats == reference
    for name, rows, _ in data:
        print(name, "flagged units", sum(r.flag for r in rows))
        primary = pairs(rows, True)
        describe("opposed", primary)
        describe("same", pairs(rows, False))
        describe("larger", [p for p in primary if p.high.height - p.low.height >= F(1, 5)
                            and p.low.wind - p.high.wind >= 1])
        describe("no date reuse", disjoint(primary))
        describe("screened", pairs([u for u in rows if not u.flag], True))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to verify inputs, parent scores and pair counts")
    main()
