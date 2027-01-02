"""Reassign the T-3654 acoustic flags and check new tracks in T-3642."""
import csv
import datetime as dt
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "next-way-elsewhere"
VAC = {"VAC2018-510": "20190711T134700Z", "VAC2019-510": "20200630T164700Z"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


for line in (HERE / "inputs.sha256").read_text().splitlines():
    digest, filename = line.split()
    check(hashlib.sha256((HERE.parents[1] / filename).read_bytes()).hexdigest() == digest, filename)
sys.path.insert(0, str(PARENT))
import live  # T-3642, verified above


def night(rec):
    """Sun at minute four, from virginia-ticks/after.py by @codeproger."""
    t = dt.datetime.strptime(rec, "%Y%m%dT%H%M%SZ") + dt.timedelta(minutes=4)
    n = (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    lat, e = np.radians([37.2, 23.439])
    g = np.radians(357.528 + 0.9856003 * n)
    lon = np.radians(280.46 + 0.9856474*n + 1.915*np.sin(g) + 0.02*np.sin(2*g))
    ra = np.arctan2(np.cos(e)*np.sin(lon), np.cos(lon))
    dec = np.arcsin(np.sin(e)*np.sin(lon))
    hour = np.radians((280.46062 + 360.98564737*n - 74.5) % 360) - ra
    return np.sin(lat)*np.sin(dec) + np.cos(lat)*np.cos(dec)*np.cos(hour) < np.sin(np.radians(-0.8))


def labels():
    """Each printed role has a standard flag and a union-of-windows flag."""
    by_key = {}
    report = HERE.parent / "virginia-ticks/results/later.txt"
    for line in report.read_text().splitlines():
        if " half minute " not in line or "whale at " not in line:
            continue
        name, rec, c, b, text = re.fullmatch(
            r"  (VAC\S+) (\S+) half minute (\d+), whale at (-?\d+): (.+)", line
        ).groups()
        key = name, rec, int(c), int(b)
        check(key not in by_key, key)
        flags = defaultdict(list)
        for part in text.split("; "):
            a, z = part.split(", with the earlier window ")
            flags[a.split()[0]].append((a.endswith("double"), "double" in part))
        by_key[key] = flags
    return by_key


def samples(directory, name, records):
    path = live.pinned(directory / (name + ".parquet"), name + ".parquet")
    query = """
        SELECT recording, second::DOUBLE AS t, bearing::DOUBLE AS b, loud::DOUBLE AS l
        FROM read_parquet(?) WHERE recording IN (SELECT unnest(?))
        AND isfinite(bearing) AND height <= 60 ORDER BY recording, t
    """
    with duckdb.connect(config={"threads": 1}) as con:
        data = con.execute(query, [str(path), sorted(records)]).fetchnumpy()
    ids = data["recording"].astype(str)
    for rec in sorted(records):
        start, end = np.searchsorted(ids, rec), np.searchsorted(ids, rec, "right")
        t, b, loud = (data[col][start:end] for col in ("t", "b", "l"))
        yield rec, t, b.round(1), loud


def prefix(t, b, loud, c):
    """Compare the real prefix to the same prefix followed by artificial clicks."""
    cut = np.searchsorted(t, 30*c)
    x, y, z = t[:cut], b[:cut], loud[:cut]
    tracks = live.follow(x, y, z, c)
    tail = 30*c + np.arange(60)*0.5
    noise = live.follow(np.r_[x, tail], np.r_[y, np.zeros(60)], np.r_[z, np.ones(60)], c)
    check([tr["way"] for tr in tracks] == [tr["way"] for tr in noise], "cutoff")
    for a, copy in zip(tracks, noise):
        for chunk, same in zip(a["t"], copy["t"], strict=True):
            np.testing.assert_array_equal(chunk, same)
    roles = {}
    for tr in tracks:
        way = tr["way"]
        if max(way) < c-2 or sum(k >= c-8 for k in way) < 3:
            continue
        clicks = [(u, v) for u, v in tr["t"] if u[0] >= 30*(c-8)]
        times, levels = (np.concatenate(a) for a in zip(*clicks))
        pace, share = live.steady(times, levels)
        if not (0.35 <= pace <= 2 and share >= 0.5):
            continue
        bearing = round(way[max(way)], 3)
        check(bearing not in roles, ("ambiguous", bearing))
        roles[bearing] = (way, pace, times)
    return roles


def match(r, roles, flags, expected):
    c, b = r["c"], r["bearing"]
    key = r["recorder"], r["recording"], c, b
    w, pace, t = roles[b]
    check(c-1 in w and round(live.drift(w, c-4, c, 3), 4) == r["last"], key)
    check(round(live.drift(w, c-8, c, 3), 4) == r["long"], key)
    r["resident"] = pace < 1.4 and c-5 in w and sum(c-8 <= k < c-4 for k in w) >= 3
    r["pre"] = live.drift(w, c-8, c-4, 3)
    r["night"], r["pace"] = night(r["recording"]), pace
    r["new"], r["slow"], near = set(), set(), []
    for a, (v, p, ticks) in roles.items():
        gaps = [abs(live.turn(w[k], v[k])) for k in w.keys() & v.keys() if k >= c-8]
        if len(gaps) < 2 or min(gaps) < 12-1e-6 or live.copies(t, ticks) >= 0.25:
            continue
        if min(v) >= c-4:
            r["new"].add(len(near))
        if p >= 1.5:
            r["slow"].add(len(near))
        near.append((a, round(live.drift(v, c-8, c, 3), 4)))
    check(near == r["near"], (key, near, r["near"]))
    if not np.isfinite(r["next"]):
        return
    slow = pace >= 1.5 or bool(r["slow"])
    check(slow == (key in expected), key)
    tags = flags.pop((*key[:3], round(b))) if slow else defaultdict(list)
    own, others = tags["whale"], tags["neighbour"]
    check(len(own) == int(pace >= 1.5) and len(others) == len(r["slow"]), key)
    r["target"] = own[0] if own else (False, False)
    r["double"] = [{i for i, pair in zip(sorted(r["slow"]), others) if pair[j]} for j in (0, 1)]
    if slow:
        check(tuple(r["target"][j] or bool(r["double"][j]) for j in (0, 1)) == expected.pop(key), key)


def reconstruct(rows, directory):
    flags = labels()
    expected = {(r["recorder"], r["recording"], int(r["half_minute"]), float(r["bearing"])):
                (int(r["double_click"]), int(r["earlier_window"]))
                for r in csv.DictReader((PARENT / "double-clicks.csv").open())}
    for name in VAC:
        records = defaultdict(lambda: defaultdict(list))
        for r in rows:
            if r["recorder"] == name:
                check(r["recording"] < VAC[name], "after lift")
                records[r["recording"]][r["c"]].append(r)
        for rec, t, b, loud in samples(directory, name, records):
            for c, group in records[rec].items():
                roles = prefix(t, b, loud, c)
                for r in group:
                    match(r, roles, flags, expected)
    check(not flags and not expected, (flags, expected))


def gain(r, remove=(), reverse=()):
    """Hold the target fixed. Removing all neighbours restores the own model."""
    kept = [(i, a, d) for i, (a, d) in enumerate(r["near"]) if i not in remove]
    if not kept:
        return 0.
    bearing = np.radians([r["bearing"]] + [a for _, a, _ in kept])
    target, *others = np.column_stack((-np.sin(bearing), np.cos(bearing)))
    x = np.array(others)
    d = np.array([v for _, _, v in kept])
    signed = [(-v if i in reverse else v) for i, _, v in kept]
    way = target @ np.linalg.solve(np.eye(2) + x.T @ x, x.T @ signed)
    spin = d.sum() / (1 + len(d))
    a = .113*r["last"] + .269*r["long"]
    b = .111*r["last"] + .240*r["long"] + .380*way - .162*spin
    return (r["next"] - a)**2 - (r["next"] - b)**2


def sensitivity(pairs):
    """Sum and its range deleting each date and each week in turn."""
    total = sum(v for r, v in pairs)
    out = f"{total:+.5f}"
    for field in ("day", "week"):
        groups = Counter()
        for r, v in pairs:
            groups[r[field]] += v
        if len(groups) > 1:
            out += f" [{total-max(groups.values()):+.5f},{total-min(groups.values()):+.5f}]"
        else:
            out += " NA"
    return out


def describe(rows):
    return (f"{len(rows)} rows, {len(set(r['recording'] for r in rows))} files, "
            f"{len(set(r['day'] for r in rows))} dates, {len(set(r['week'] for r in rows))} weeks")


def roles(rows, j):
    focus, inputs, other = [], [], []
    for r in rows:
        mask = r["double"][j]
        if r["target"][j]:
            focus.append((r, gain(r)))
        elif mask:
            group = inputs if r["pace"] < 1.4 else other
            group.append((r, gain(r)-gain(r, mask)))
    for title, pairs in (("F", focus), ("N", inputs), ("other", other)):
        print(title, describe([r for r, _ in pairs]), sensitivity(pairs))
    print("F-N", sensitivity(focus + [(r, -v) for r, v in inputs]))
    counts = Counter((len(r["near"]), len(r["near"])-len(r["double"][j])) for r, _ in inputs)
    print("N neighbours before/after", counts)
    print("F with flagged neighbour", sum(bool(r["double"][j]) for r, _ in focus))


def entry(rows):
    eligible = [r for r in rows if r["resident"] and r["new"]]
    scored = [r for r in eligible if np.isfinite(r["next"])]
    missing = [r for r in eligible if not np.isfinite(r["next"])]
    print("Resident with new track", describe(eligible), sum(len(r["new"]) for r in eligible), "entries")
    print("missing", describe(missing), "new slow in", sum(bool(r["new"] & r["slow"]) for r in missing))
    print("scored", describe(scored), sum(len(r["new"]) for r in scored), "entries")
    print("real", sensitivity([(r, gain(r)) for r in scored]))
    print("reversed", sensitivity([(r, gain(r, reverse=r["new"])) for r in scored]))
    print("real minus reversed", sensitivity([(r, gain(r)-gain(r, reverse=r["new"])) for r in scored]))
    print("remove all new: loss", sensitivity([(r, gain(r)-gain(r, r["new"])) for r in scored]))
    for j in (0, 1):
        affected = [(r, r["new"] & r["double"][j]) for r in scored if r["new"] & r["double"][j]]
        print("new doubles", j, describe([r for r, m in affected]), "loss",
              sensitivity([(r, gain(r)-gain(r, m)) for r, m in affected]))
        if affected:
            print("fixed panel after removal", sensitivity([
                (r, gain(r, r["new"] & r["double"][j])) for r in scored
            ]))
        for r, m in affected:
            print(" ", r["recording"], "before/after", len(r["near"]), len(r["near"])-len(m),
                  "pre", round(r["pre"], 4), "last", r["last"])


def report(rows):
    table = live.Table(rows)
    check((len(rows), len(table.rows)) == (1909, 1344), "parent population")
    a = np.column_stack(table.own) @ live.ALONE
    b = np.column_stack(table.own + [table.way, table.spin]) @ live.TOGETHER
    np.testing.assert_allclose([gain(r) for r in table.rows], (table.next-a)**2-(table.next-b)**2, atol=1e-10)
    print("Seven places", len(rows), len(table.rows), f"{live.gain(table)[0]:.5f}%")
    for j in (None, 0, 1):
        sample = [r for r in table.rows if j is None or r["recorder"] not in VAC
                  or not (r["target"][j] or r["double"][j])]
        t = live.Table(sample)
        slope = live.slope(t.next, t.way, t.own + [t.spin], t.week)[0]
        print("row exclusion", j, len(sample), f"slope {slope:+.5f}", f"gain {sum(map(gain,sample)):+.5f}")
    vac = [r for r in rows if r["recorder"] in VAC]
    print("All 510 prefixes", describe(vac))
    print("Rows with slow roles, by availability of follow-up",
          Counter(bool(np.isfinite(r["next"])) for r in vac if r["pace"] >= 1.5 or r["slow"]))
    for name in sorted(VAC):
        part = [r for r in vac if r["recorder"] == name]
        print(name, describe(part), sum(np.isfinite(r["next"]) for r in part), "scored")
    print("Sums followed by leave-date and leave-week ranges. 0 standard, 1 either window.")
    for dark in (True, False):
        group = [r for r in vac if not dark or r["night"]]
        scored = [r for r in group if np.isfinite(r["next"])]
        print()
        print("Night" if dark else "All hours", describe(group), "scored", len(scored))
        for j in (0, 1):
            print("Window", j)
            roles(scored, j)
        entry(group)
    print("\nUTC c bearing night own_s target(standard/either) neighbours double(standard/either)"
          " resident new new_slow pre last next gain")
    for r in sorted(vac, key=lambda x: (x["recording"], x["c"], x["bearing"])):
        if not ((r["resident"] and r["new"]) or r["pace"] >= 1.5 or r["slow"]):
            continue
        scored = np.isfinite(r["next"])
        own = "".join(str(int(v)) for v in r["target"]) if scored else "??"
        near = "".join(str(len(v)) for v in r["double"]) if scored else "??"
        print(r["recording"], r["c"], r["bearing"], int(r["night"]), f"{r['pace']:.4f}",
              own, len(r["near"]), near, int(r["resident"]), len(r["new"]), len(r["new"] & r["slow"]),
              f"{r['pre']:.4f}", r["last"], r["next"], f"{gain(r):+.5f}")


if __name__ == "__main__":
    rows = live.load(PARENT / "forecasts", live.FAMILIES["seven other places"])
    reconstruct(rows, Path(sys.argv[1]))
    report(rows)
