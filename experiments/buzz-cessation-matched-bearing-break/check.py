"""Recalculate the frozen match in SQLite, and verify independent date summaries."""
import csv
import io
import math
import random
import runpy
import sqlite3
from pathlib import Path

score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def matched_in_sql():
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE events (
        idx INTEGER PRIMARY KEY, category TEXT, recorder TEXT, recording TEXT,
        seconds REAL, a TEXT, b TEXT, angle REAL, kind INTEGER, prior REAL,
        later REAL, metres REAL, buzz TEXT
    )""")
    rows = csv.reader(io.StringIO(score["raw_table"]()))
    assert next(rows) == score["FIELDS"]
    for i, row in enumerate(rows, 2):
        kind, sensor, recording, stamp, a, b, angle, stratum, pre, post, _, distance, buzz, _, stops, _ = row
        if sensor.startswith("BLE") and (kind == "silent" or (kind == "buzz" and stops == "yes")):
            db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                       (i, kind, sensor, recording, stamp, a, b, angle, stratum, pre,
                        post, distance or None, buzz))
    candidates = db.execute("""
        SELECT substr(x.recording, 1, 8), x.buzz, y.recorder, y.recording, y.seconds,
               x.prior, x.later, y.prior, y.later, x.metres, y.metres, x.idx, y.idx,
               x.recording = y.recording AS common,
               x.recording = y.recording AND x.a = y.a AND x.b = y.b AS pair
        FROM events x JOIN events y
          ON x.recorder = y.recorder AND substr(x.recording, 1, 8) = substr(y.recording, 1, 8)
          AND x.kind = y.kind
        WHERE x.category = 'buzz' AND y.category = 'silent'
          AND abs(x.prior - y.prior) <= 0.5 AND abs(abs(x.angle) - abs(y.angle)) <= 15
          AND (x.recording <> y.recording OR abs(x.seconds - y.seconds) >= 190)
        ORDER BY pair DESC, common DESC, abs(x.prior - y.prior),
                 abs(abs(x.angle) - abs(y.angle)), x.idx, y.idx
        """).fetchall()
    db.execute("CREATE TABLE selected (buzz TEXT UNIQUE, recorder TEXT, recording TEXT, seconds REAL,"
               " UNIQUE(recorder, recording, seconds))")
    selected = []
    for row in candidates:
        if db.execute("INSERT OR IGNORE INTO selected VALUES (?, ?, ?, ?)", row[1:5]).rowcount:
            selected.append(row)
    db.close()
    return candidates, selected


def means(selected, clip=False):
    buckets = {}
    for date, _, _, _, _, pre_b, post_b, pre_s, post_s, *_ in selected:
        if clip:
            pre_b, post_b, pre_s, post_s = [max(-5, min(5, x)) for x in (pre_b, post_b, pre_s, post_s)]
        b, s = post_b - pre_b, post_s - pre_s
        buckets.setdefault(date, []).append((b, s, b - s, pre_b - pre_s))
    return {
        d: (len(v), *(math.fsum(col) / len(v) for col in zip(*v)))
        for d, v in sorted(buckets.items())
    }


def independent_interval(dates):
    if not dates:
        return None, None, []
    x = [v[3] for v in dates.values()]
    n = len(x)
    rng = random.Random(4258)
    sample = [math.fsum(x[rng.randrange(n)] for _ in range(n)) / n for _ in range(10_000)]
    sample.sort()
    lo = .025 * 9999
    hi = .975 * 9999
    endpoints = [sample[int(y)] * (1 - y % 1) + sample[int(y) + 1] * (y % 1) for y in (lo, hi)]
    omit = [math.fsum(x[:i] + x[i + 1:]) / (n - 1) for i in range(n)] if n > 1 else []
    return math.fsum(x) / n, endpoints, omit


def assert_equal(items, observed):
    assert len(items) == len(observed)
    assert all(math.isclose(a, b, rel_tol=0, abs_tol=1e-12) for a, b in zip(items, observed))


def verify_interval(dates, record):
    point, bounds, omitted = independent_interval(dates)
    if point is None:
        assert record["point"] is None and record["interval"] is None and not record["omit"]
    else:
        assert_equal((point, *bounds, *omitted),
                     (record["point"], *record["interval"], *record["omit"].values()))
    return point, bounds, omitted


def verify():
    report = score["analyze"]()
    candidates, selected = matched_in_sql()
    assert len(candidates) == report["edges"]
    assert [len({row[i] for row in candidates}) for i in (11, 12)] == report["edge_supported_rows"]
    assert len(selected) == report["matched"]
    assert [sum(row[i] for row in selected) for i in (13, 14)] == [
        report["same_recording"], report["same_tracks"]]
    pairs = score["match"](score["read_rows"]()[0])[0]
    assert [(row[11], row[12]) for row in selected] == [
        (buzz["line"], stop["line"]) for _, buzz, stop in pairs]
    dates = means(selected)
    assert dates.keys() == report["dates"].keys()
    for date, expected in dates.items():
        actual = report["dates"][date]
        assert_equal(expected, [actual[k] for k in ("n", "buzz", "silent", "contrast", "pre_gap")])
    point, bounds, omit = verify_interval(dates, report["primary"])
    verify_interval(means(selected, clip=True), report["clipped"])
    close = [row for row in selected if all(x is not None and 0 <= x <= 1000 for x in row[9:11])]
    assert len(close) == report["close"]["n"]
    verify_interval(means(close), report["close"])

    if len(selected) < 12 or len(dates) < 6:
        verdict = "insufficient matched support"
    elif bounds[0] > 0 and point >= .33 and all(x > 0 for x in omit):
        verdict = "exploratory positive excess"
    elif bounds[1] < .33 and all(x < .33 for x in omit):
        verdict = "benchmark above the conditional estimates"
    else:
        verdict = "unresolved"
    assert verdict == report["verdict"]
    print(f"CHECK PASS: {len(selected)} matches / {len(dates)} dates; {verdict}")


if __name__ == "__main__":
    verify()
