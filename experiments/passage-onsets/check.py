"""Recount with text keys, SQLite, scalar angles and FFmpeg."""

import csv
import gzip
import hashlib
import itertools
import math
import sqlite3
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[1]
w = root / "whale-minutes"
g = w / "gulf/ours"
l = root / "slow-listeners"
case = "20230601T232138Z"


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        yield from csv.DictReader(f)


def coverage():
    db = sqlite3.connect(":memory:")
    db.create_function(
        "utc",
        1,
        lambda s: s[:4] + "-" + s[4:6] + "-" + s[6:11] + ":" + s[11:13] + ":" + s[13:],
    )
    db.execute("create table files(k text, source text, duration int)")
    db.execute("create table points(t int)")
    for year in ["2022", "2023", "2024"]:
        db.execute("delete from files")
        db.execute("delete from points")
        for src, path in [
            ("old", l / f"{year}-bouts.csv"),
            ("new", w / f"slow/{year}.csv.gz"),
            ("len1", l / f"{year}-recordings.csv"),
            ("len2", w / f"recordings/{year}.csv.gz"),
            ("passed", g / "ships-passed.csv.gz"),
            ("heard", g / "ships-heard.csv.gz"),
        ]:
            for r in rows(path):
                if r.get("recorder", year) != year:
                    continue
                key = r["recording"][-16:]
                db.execute(
                    "insert into files values(?,?,?)", (key, src, r.get("seconds"))
                )
                if src == "passed":
                    db.execute(
                        "insert into points values(unixepoch(utc(?))+?)",
                        (key, int(r["second"])),
                    )
        db.execute("create index if not exists by_time on points(t)")
        counts = db.execute("""
            with passes as (select k from files where source='heard'
                            intersect select k from files where source='passed'),
            calls as (select k, max(duration) as d, unixepoch(utc(k)) as t from files
                      group by k having max(source in ('old','new')))
            select count(*),sum(substr(k,1,8) in (select substr(k,1,8) from passes)),
                   sum(k in passes),sum(exists(select 1 from points p
                     where p.t>=calls.t-182 and p.t<calls.t+d+182)),
                   group_concat(case when k in passes then k end)
            from calls
        """).fetchone()
        print(year, "slow, date, exact, padded, keys", counts)


def direction():
    p = [
        (int(r["second"]), complex(int(r["north"]), int(r["east"])))
        for r in rows(g / "ships-passed.csv.gz")
        if r["recording"] == case
    ]
    lean = math.radians(6.1)
    az = math.radians(-25)
    a, b, c = (
        math.sin(lean) * math.cos(az),
        math.sin(lean) * math.sin(az),
        math.cos(lean),
    )
    results = Counter()
    for r in rows(g / "ships-heard.csv.gz"):
        s = float(r["second"])
        if (
            r["recording"] != case
            or not (5 <= s < 65 or 70 <= s < 130)
            or float(r["agree"]) <= 0.65
        ):
            continue
        x, y, z = (float(r[k]) for k in ("x", "y", "up"))
        angle = (
            math.degrees(math.atan2(c * y - b * z, x - a * (a * x + b * y + c * z)))
            - 123
        )
        q = s - 18 - 104 / (12.6 * 0.514)
        (((t, u), (v, h)),) = [
            (i, j)
            for i, j in itertools.pairwise(p)
            if i[0] <= q < j[0] and j[0] - i[0] < 420
        ]
        pos = (v - q) * u + (q - t) * h
        ship = math.degrees(math.atan2(pos.imag, pos.real))
        errs = [abs(math.remainder(angle - ref, 360)) for ref in (ship, 196.1)]
        results[s < 65, errs[0] < 15, errs[1] < 15] += 1
        print(s, "ship/slow error", *(round(x, 2) for x in errs))
    print("strong bins (before, ship, slow)", results)


def power(file):
    digest = next(r["sha256"] for r in rows(l / "sha256.csv") if case in r["recording"])
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == digest
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", file, "-t", "130", "-f", "f64le", "-"]
    )
    samples = np.frombuffer(data, dtype="<f8").reshape(26, 50, 1600, 4)
    levels = []
    win = (1 - np.cos(2 * np.pi * np.arange(1600) / 1599)) / 2
    for segment in samples:
        matrix = segment.transpose(1, 0, 2).reshape(1600, -1)
        centered = matrix - matrix.sum(0) / 1600
        fft = np.fft.fft(win[:, None] * centered, axis=0)[40:351]
        levels.append(
            10 * math.log10(statistics.median((fft * fft.conj()).real.sum(0)))
        )
    print(
        "dB change",
        round(statistics.median(levels[14:]) - statistics.median(levels[1:13]), 5),
    )


if __name__ == "__main__":
    coverage()
    direction()
    power(sys.argv[1])
