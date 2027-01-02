"""Independent recount using SQL windows, vector means and a linear control search."""

import csv
import sys
from collections import Counter
from itertools import groupby
from math import atan2, cos, degrees, radians, sin
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent


def windows(site, folder, loud):
    db = duckdb.connect()
    for name in ("slow", "recordings", "whales"):
        db.read_csv(
            str(HERE.parent / "whale-minutes" / name / (site + ".csv.gz"))
        ).create_view(name)
    db.read_csv(str(HERE.parent / "whale-minutes/days.csv")).create_view("days")
    db.read_parquet(str(folder / (site + ".parquet"))).create_view("clicks")
    return db.execute(
        """
        with valid as (
          select w.recording, w.whale
          from whales w join recordings r using(recording)
          join days d on d.recorder = ? and cast(d.day as varchar) = left(r.recording,8)
          anti join slow using(recording)
          where d.kind='sperm' and r.fit>=70 and w.steady>=60
            and w.uneven>=0.5 and w.uneven<10 and (not ? or w.loud>=20)
            and (not ? or (r.recording>='20191114' and
                 left(r.recording,8) not in ('20200126','20200322','20200706')))
            and strptime(r.recording,'%Y%m%dT%H%M%SZ') + r.seconds*interval 1 second
                < strptime(left(r.recording,8),'%Y%m%d') + interval 1 day
          qualify count(*) over(partition by w.recording)>=2
        ), marks as (
          select recording, whale, round_even(second::double*16000,0)::int t,
                 round(bearing::double,1) a, round(loud::double*10)::int snr
          from clicks join valid using(recording, whale) where not echo
        )
        select *, lag(t) over w, lead(t) over w, lag(a) over w, lead(a) over w
        from marks window w as (partition by recording, whale order by t)
        order by recording,t
        """,
        [site, loud, site.startswith("BLE")],
    ).fetchall()


def distance(a, b):
    return abs(degrees(atan2(sin(radians(a - b)), cos(radians(a - b)))))


def recount(marks):
    candidates, isolated = [], []
    for i, (_, b, t, x, s, p, q, y, z) in enumerate(marks):
        if (
            p is None
            or q is None
            or min(t - p, q - t) < 5600
            or max(t - p, q - t) > 16000
        ):
            continue
        if distance(y, z) > 5.000001:
            continue
        ref = degrees(
            atan2(sin(radians(y)) + sin(radians(z)), cos(radians(y)) + cos(radians(z)))
        )
        err = round(20 * distance(x, ref))
        near = []
        for direction in (-1, 1):
            j = i + direction
            while 0 <= j < len(marks) and abs(marks[j][2] - t) <= 1600:
                _, a, u, v, *_ = marks[j]
                if a != b:
                    near.append((abs(u - t), u, a, v))
                j += direction
        if not near:
            isolated.append((b, t, s, err))
        else:
            gap, u, a, v = min(near)
            if 128 <= gap <= 400 and distance(v, ref) >= 19.999999:
                candidates.append((b, t, s, a, u, err))
    for b, t, s, a, u, err in candidates:
        options = [
            (abs(t - c), c, e)
            for w, c, l, e in isolated
            if w == b and abs(l - s) <= 30 and abs(t - c) <= 160000
        ]
        _, c, e = min(options, default=(0, "", ""))
        yield ("after" if u < t else "before", b, t, a, u, err, c, e)


def main(folder):
    expected = Counter()
    sums = Counter()
    for site in ("SAV2018-509", "BLE2019-705"):
        for screen in ("all", "loud"):
            rows = windows(site, folder, screen == "loud")
            for rec, group in groupby(rows, lambda r: r[0]):
                for case in recount(list(group)):
                    expected[tuple(map(str, (site, screen, rec, *case)))] += 1
                    if case[-1] != "":
                        key = (site, screen, rec[:8], case[0])
                        sums[key, 0] += 1
                        sums[key, 1] += case[5]
                        sums[key, 2] += case[-1]
    with (folder / "cases.csv").open() as f:
        actual = Counter(map(tuple, list(csv.reader(f))[1:]))
    if actual != expected:
        raise ValueError(
            ((actual - expected).most_common(1), (expected - actual).most_common(1))
        )
    with (HERE / "daily.csv").open() as f:
        daily = {
            tuple(row[:4]): list(map(int, row[4:])) for row in list(csv.reader(f))[1:]
        }
    if daily != {k: [sums[k, i] for i in range(3)] for k, j in sums}:
        raise ValueError("Daily totals differ")
    print(
        "Verified",
        expected.total(),
        "cases including unmatched,",
        len(daily),
        "daily rows",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
