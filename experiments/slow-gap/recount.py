"""Independent SQL grouping and enumeration of possible boundary lags.

Run after audit.py verifies the inputs. All 56 passed the file screens.
"""
import csv
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import median

import duckdb


def read(directory):
    cases = Path(__file__).resolve().parents[1] / "slow-answers/cases.csv"
    with cases.open() as f:
        keys = [r["recording"].split(".")[1] for r in csv.DictReader(f)]
    assert len(set(keys)) == 56
    paths = [str(directory / f"{year}.parquet") for year in range(2022, 2025)]
    meta = Path(__file__).resolve().parents[1] / "whale-minutes/recordings"
    return duckdb.execute("""
        with raw as (
            select recording, seconds, second::double as t, bearing::double as az,
                   loud::double as db, low::double as bass, echo
            from read_parquet(?) join read_csv_auto(?) using(recording)
            where recording in (select unnest(?)) and fit >= 70 and second >= 0
            and second < seconds and loud::double > 11.8 and alike::double > .4
            and sqrt(x::double**2 + y::double**2 + up::double**2) > .88
            and sqrt(x::double**2 + y::double**2 + up::double**2) < 1.12
        ), sectors as (
            select *, abs((az - g + 540) % 360 - 180) as dist
            from raw cross join range(-180,180,4) as dirs(g) where dist < 6
        ), breaks as (
            select *, t - lag(t) over (partition by recording,g order by t,az) as gap
            from sectors
        ), grouped as (
            select *, countif(coalesce(gap, 0) > .7) over (partition by recording,g order by t) as block
            from breaks
        ), marks as (
            select recording,seconds,g,block,min(t) as a,max(t) as b,
              first(bass order by db desc,t,az) as spectral,
              first(dist order by db desc,t,az) as delta, bool_or(echo) as reflected
            from grouped group by all
        )
        select recording,seconds,g,a,floor(b+2.5)::int+1 as d,reflected from marks
        window w as (partition by recording,g order by a)
        qualify a-lag(b,1,-1) over w > 2.5 and a >= 2.5 and lead(a,1,seconds) over w - b > 2.5
           and spectral > .55 and delta < 4 and b-a < .6
        order by recording, g, a
    """, [paths, [str(meta / f"{y}.csv.gz") for y in range(2022,2025)], keys]).fetchall()


def possible(a, b, spacing=2.2):
    # A nonempty closed intersection has an endpoint from one constraint or ±9.
    diff = [x-y for x in a for y in b]
    ends = {-9, 9} | {d+s for d in diff for s in (-spacing, -.1, .1, spacing)}
    for shift in sorted(ends):
        if abs(shift) <= 9 and all(abs(d-shift) <= .1000000001 or
                                   abs(d-shift) >= spacing-1e-10 for d in diff):
            return shift
    return None


def challenge(a, b):
    lo, hi = 0., 2.2
    for _ in range(40):
        mid = (lo + hi) / 2
        if possible(a, b, mid) is None:
            hi = mid
        else:
            lo = mid
    drop = [(round(x, 3), round(s, 4)) for x in a+b if
            (s := possible([t for t in a if t != x], [t for t in b if t != x])) is not None]
    print("sizes", len(a), len(b), "max floor", round(lo, 5),
          "lag", round(possible(a, b, lo), 5), "deletion fits", drop)


def segment(times, i):
    first, end = i, i+1
    while first and 3.5 < times[first]-times[first-1] < 9:
        first -= 1
    while end < len(times) and 3.5 < times[end]-times[end-1] < 9:
        end += 1
    return times[first:i+1], times[first:end]


def intervals(times):
    return [v-u for u, v in pairwise(times)]


def recount(directory):
    records = defaultdict(lambda: defaultdict(list))
    for k, length, g, t, d, echo in read(directory):
        records[k, length][g].append((t, d, echo))
    print("files", len(records))
    for size in (4, 5, 3):
        counts, prefixes, events = Counter(), {}, set()
        for (k, length), tracks in records.items():
            for u, left in tracks.items():
                for i, (_, d, _) in enumerate(left):
                    a, whole_a = segment([r[0] for r in left], i)
                    if len(a) < size:
                        continue
                    for v, right in tracks.items():
                        if min(abs(u-v), 360-abs(u-v)) <= 40:
                            continue
                        j = sum(r[1] <= d for r in right)-1
                        if j < size-1 or right[j][0] <= d-9:
                            continue
                        b, whole_b = segment([r[0] for r in right], j)
                        if len(b) < size:
                            continue
                        ag, bg = intervals(a), intervals(b)
                        p, q = median(ag[:-1]), median(bg[:-1])
                        if not (4.3 < p < 8 and 4.3 < q < 8):
                            continue
                        lag = possible(a,b)
                        if .95*p <= ag[-1] <= 1.05*p:
                            verdict = "ordinary"
                        elif not .95*q <= bg[-1] <= 1.05*q:
                            verdict = "B-moving"
                        elif lag is not None:
                            verdict = "copy"
                        elif min(abs(x-y) for x in a for y in b) <= .5:
                            verdict = "mask"
                        else:
                            assert d+22 <= length
                            verdict = "issue"
                        counts[verdict] += 1
                        prefixes[k,d,tuple(a),tuple(b)] = verdict
                        events.add((k,d,a[-1],b[-1]))
                        if size != 4:
                            continue
                        if k == "20240622T000124Z" and d == 510:
                            print(k,d,u,v,"whole lag",possible(whole_a,whole_b),
                                  "next", [t for t,_,_ in right[j+1:j+3]])
                        if verdict != "issue":
                            continue
                        print(k,d,u,v)
                        challenge(a,b)
                        challenge(whole_a,whole_b)
                        x,y = [t for t,_,_ in right[j+1:j+3]]
                        base = median(bg)
                        assert d+1.5 < x < y <= d+18 and 3.5 < y-x < 9
                        assert .95*base <= x-b[-1] <= 1.05*base
                        assert all(abs(t-z) > .5 for t,_,_ in left for z in [x,y])
                        assert not any(e for _,_,e in left[i-len(a)+1:i+1]+right[j-len(b)+1:j+3])
                        stale = ag[-2] / median(ag[:-2]+ag[-1:])
                        print("gap",y-x,"errors", [abs(y-x-base*m) for m in (1,ag[-1]/p,stale)])
        print(size, "angles", sorted(counts.items()), "prefixes",
              sorted(Counter(prefixes.values()).items()), "events", len(events))


if __name__ == "__main__":
    recount(Path(sys.argv[1]))
