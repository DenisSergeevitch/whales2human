"""Independent SQLite reconstruction using direct path lengths and bisection."""
import csv
import hashlib
import io
import math
import re
import sqlite3
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FLOORS = {"ble": 868, "sav": 790, "wil": 460, "chb": 401, "jax": 317, "hat": 291, "vac": 212}


def table(name):
    plan = (HERE / "plan.md").read_text(encoding="utf-8")
    digest = re.search(rf"^\| `{re.escape(name)}` \| `([0-9a-f]{{40}})` \|$", plan, re.M)[1]
    data = subprocess.check_output(["git", "cat-file", "blob", digest], cwd=HERE.parents[1])
    if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != digest:
        raise ValueError(f"Input mismatch: {name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def depth_interval(depth, radius, floor, width):
    if depth < 0 or depth > floor:
        return 0., float(floor), 1

    def excess(z):
        return math.sqrt(radius * radius + (floor + z) ** 2) - math.sqrt(radius * radius + (floor - z) ** 2)

    def invert(target):
        bottom, top = 0., float(floor)
        for _ in range(42):
            mid = (bottom + top) / 2
            if excess(mid) < target:
                bottom = mid
            else:
                top = mid
        return (bottom + top) / 2

    path = excess(depth)
    return invert(path * (1500 - width) / 1500), invert(path * (1500 + width) / 1500), 0


def insert_depths(db, name, source, width):
    site_depths = defaultdict(list)
    for row in source:
        site_depths[row["station_day"][:3]].append(float(row["depth"]))
    standard = {site: (statistics.mean(depths), statistics.pstdev(depths))
                for site, depths in site_depths.items()}
    db.execute(f"""CREATE TABLE {name} (rec TEXT, track INT, minute INT, day TEXT, site TEXT,
        far REAL, z REAL, lo REAL, hi REAL, amb INT, PRIMARY KEY(rec, track, minute))""")
    records = []
    for row in source:
        day, depth, far = row["station_day"], float(row["depth"]), float(row["range"])
        site = day[:3]
        mean, spread = standard[site]
        low, high, ambiguous = (depth, depth, 0) if width is None else depth_interval(depth, far, FLOORS[site], width)
        records.append((row["recording"], int(row["whale"]), int(row["minute"]),
                        day, site, far, (depth - mean) / spread, (low - mean) / spread,
                        (high - mean) / spread, ambiguous))
    db.executemany(f"INSERT INTO {name} VALUES (?,?,?,?,?,?,?,?,?,?)", records)
    db.execute(f"CREATE INDEX {name}_station_range ON {name}(site, far)")
    db.execute(f"""CREATE TABLE {name}_control AS
        SELECT focal.site, focal.day, focal.far, AVG(donor.z) z, AVG(donor.lo) lo,
               AVG(donor.hi) hi, SUM(donor.amb) amb
          FROM (SELECT DISTINCT site, day, far FROM {name}) focal
          JOIN {name} donor ON donor.site=focal.site AND donor.day<>focal.day
           AND donor.far BETWEEN focal.far*0.9 AND focal.far*1.1
         GROUP BY focal.site, focal.day, focal.far HAVING COUNT(*)>=20""")
    db.execute(f"CREATE INDEX {name}_control_locator ON {name}_control(day, far)")


def reconstruct(minute_name, pair_name):
    db = sqlite3.connect(":memory:")
    old = table(minute_name)
    new = table("corrected/" + minute_name)
    insert_depths(db, "legacy", old, None)
    db.execute("CREATE TABLE wide(rec TEXT, a INT, b INT)")
    db.executemany("INSERT INTO wide VALUES (?,?,?)",
                   [(r["recording"], int(r["whale_a"]), int(r["whale_b"]))
                    for r in table(pair_name) if float(r["degrees_apart"]) >= 20])
    db.execute("""CREATE TABLE keep AS
        SELECT w.rec, w.a, w.b, a.minute, a.day, a.z*b.z real, ca.z*cb.z control
          FROM wide w
          JOIN legacy a ON w.rec=a.rec AND w.a=a.track
          JOIN legacy b ON w.rec=b.rec AND w.b=b.track AND a.minute=b.minute
          JOIN legacy_control ca ON a.day=ca.day AND a.far=ca.far
          JOIN legacy_control cb ON b.day=cb.day AND b.far=cb.far""")
    old_results = db.execute("SELECT day, real, control FROM keep").fetchall()
    envelopes = {}
    for width in (15, 16, 30):
        insert_depths(db, "fixed", new, width)
        envelopes[width] = db.execute("""SELECT a.day, a.z*b.z, ca.z*cb.z,
          MIN(a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi)
            - MAX(ca.lo*cb.lo, ca.lo*cb.hi, ca.hi*cb.lo, ca.hi*cb.hi),
          MAX(a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi)
            - MIN(ca.lo*cb.lo, ca.lo*cb.hi, ca.hi*cb.lo, ca.hi*cb.hi),
          a.amb+b.amb, ca.amb+cb.amb
          FROM keep k
          JOIN fixed a ON k.rec=a.rec AND k.a=a.track AND k.minute=a.minute
          JOIN fixed b ON k.rec=b.rec AND k.b=b.track AND k.minute=b.minute
          JOIN fixed_control ca ON a.day=ca.day AND a.far=ca.far
          JOIN fixed_control cb ON b.day=cb.day AND b.far=cb.far""").fetchall()
        db.execute("DROP TABLE fixed")
        db.execute("DROP TABLE fixed_control")
    db.close()
    return old_results, envelopes


def main():
    legacy = []
    widths = defaultdict(list)
    for minutes, pairs in (("season-minutes.csv", "season-pairs.csv"),
                           ("vertical-minutes.csv", "heading-pairs.csv")):
        old, envelopes = reconstruct(minutes, pairs)
        legacy.extend(old)
        for width, rows in envelopes.items():
            widths[width].extend(rows)
    old_nominal = statistics.mean(real - controls for _, real, controls in legacy)
    print(f"Legacy: {len(legacy)} rows, {len({row[0] for row in legacy})} station-days, "
          f"excess {old_nominal:+.6f}")
    if (len(legacy), len({r[0] for r in legacy}), round(old_nominal, 6)) != (2361, 35, .185567):
        raise ValueError("Unexpected legacy comparison")

    for width in sorted(widths):
        rows = widths[width]
        nominal, lo, hi = (statistics.mean(values) for values in zip(
            *((real - control, lo, hi) for _, real, control, lo, hi, _, _ in rows)
        ))
        print(f"{width} m/s: {len(rows)} rows, {len({r[0] for r in rows})} station-days, "
              f"excess {nominal:+.6f}, envelope [{lo:+.6f}, {hi:+.6f}]")
        if len(rows) != 2360 or round(nominal, 6) != .180700:
            raise ValueError("Corrected comparison differs")
        if width == 15 and lo <= 0 or width == 16 and lo > 0:
            raise ValueError("Tipping width differs")
        if width == 30 and (round(lo, 6), round(hi, 6)) != (-.064697, .343641):
            raise ValueError("Stress envelope differs")
    rows = widths[30]
    print(f"At least one ambiguous real depth: {sum(r[5] > 0 for r in rows)} cases")
    print(f"At least one ambiguous donor depth: {sum(r[6] > 0 for r in rows)} cases")
    print(f"Either real or donor depth ambiguous: {sum(r[5] + r[6] > 0 for r in rows)} cases")
    after = [r for r in rows if r[0][3:] not in {"20180910", "20200615"}]
    contrast = statistics.mean(r[1] - r[2] for r in after)
    lower = statistics.mean(r[3] for r in after)
    print(f"Without both heavy days: {len(after)} rows, excess {contrast:+.6f}, lower {lower:+.6f}")
    if (len(after), round(contrast, 6), round(lower, 6)) != (1637, .058348, -.103605):
        raise ValueError("Deletion sensitivity differs")


if __name__ == "__main__":
    main()
