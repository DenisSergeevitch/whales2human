"""Reconstruct main eligibility and switch contrasts by enumerating each focal track."""
from collections import defaultdict
from datetime import datetime, timedelta
from math import acos, cos, degrees, isclose, log, radians, sin
from pathlib import Path
from runpy import run_path
from statistics import mean, median

METHOD = run_path(str(Path(__file__).with_name("score.py")))


def check_minutes(source):
    accepted = {}
    for recorder, days, file_rows, whale_rows, minute_rows in source:
        files = {r["recording"]: r for r in file_rows}
        by_track = defaultdict(dict)
        by_window = defaultdict(dict)
        for row in minute_rows:
            f, w, m = row["recording"], row["whale"], int(row["minute"])
            by_track[f, w][m] = row
            if int(row["clicks"]) >= 15:
                by_window[f, m][w] = row
        qualified = {(r["recording"], r["whale"]) for r in whale_rows
                     if float(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10}

        def valid(file, w, row):
            return ((file, w) in qualified and float(row["interval"] or 0) > 0
                    and row["height"] != "" and row["bearing"] != "")

        start, end = METHOD["DEPLOYMENTS"][recorder]
        for file, whale in qualified:
            rows = by_track[file, whale]
            if not rows or not start <= file[:8] <= end:
                continue
            if days.get((recorder, file[:8])) == "other" or float(files[file]["fit"] or 0) < 70:
                continue
            timestamp = datetime.strptime(file, "%Y%m%dT%H%M%SZ")
            for minute in range(min(rows) + 1, max(rows)):
                endpoint = timestamp + timedelta(minutes=minute + 1)
                if endpoint.date() != timestamp.date() and endpoint.time() != datetime.min.time():
                    continue
                if (minute + 1) * 60 > float(files[file]["seconds"]):
                    continue
                active = by_window[file, minute]
                if whale not in active or len(active) > 2 or not valid(file, whale, active[whale]):
                    continue
                focal = active[whale]
                peer = next((w for w in active if w != whale), None)
                if peer is not None:
                    other = active[peer]
                    if not valid(file, peer, other):
                        continue
                    a, b = radians(float(focal["height"])), radians(float(other["height"]))
                    d = radians(float(focal["bearing"]) - float(other["bearing"]))
                    cosine = sin(a) * sin(b) + cos(a) * cos(b) * cos(d)
                    if round(degrees(acos(max(-1, min(1, cosine)))), 1) < 15:
                        continue
                accepted.setdefault((recorder, file, whale), {})[minute] = (
                    peer, log(float(focal["interval"])))
    return accepted


def check_cases(tracks):
    stable = defaultdict(list)
    switches = {}
    for track, minutes in tracks.items():
        for first in minutes:
            rows = [minutes.get(m) for m in range(first, first + 3)]
            if None in rows:
                continue
            ids, y = zip(*rows)
            if ids[0] != ids[1]:
                continue
            key = track[0], track[1][:8], ids[0] is not None
            second_difference = y[2] - 2 * y[1] + y[0]
            if ids[0] == ids[2]:
                stable[key].append((track, first + 1, second_difference))
            elif (ids[0] is None) != (ids[2] is None):
                direction = "gain" if ids[0] is None else "loss"
                switches[track, first + 1, direction] = key, second_difference

    matched, counts = {}, {}
    for (track, minute, direction), (key, change) in switches.items():
        baseline = [value for ref, centre, value in stable[key] if
                    ref != track and abs(centre - minute) <= 1]
        counts[track, minute, direction] = len(baseline)
        if baseline:
            matched[track, minute, direction] = (1 if direction == "loss" else -1) * (change - median(baseline))
    return counts, matched


def verify():
    source = list(METHOD["inputs"]())
    tracks = check_minutes(source)
    assert tracks == METHOD["table"](source)
    counts, matched = check_cases(tracks)
    cases = METHOD["comparisons"](tracks)
    assert counts == {(t, m, d): n for t, m, d, _, _, n, _, _ in cases}
    expected = {(t, m, d): v for t, m, d, _, _, _, _, v in cases if v is not None}
    assert matched.keys() == expected.keys()
    assert all(isclose(value, expected[key], abs_tol=1e-12) for key, value in matched.items())

    blocks, _ = METHOD["reduce_cases"](cases)
    daily = defaultdict(list)
    for ((_, file, _), _, direction), value in matched.items():
        daily[file[:8], direction].append(value)
    outputs = []
    for direction in ("gain", "loss"):
        grouped = defaultdict(list)
        for (day, kind), values in daily.items():
            if kind == direction:
                grouped[blocks[day]].append(mean(values))
        outputs.append(mean(mean(values) for values in grouped.values()) if grouped else None)
    _, base = METHOD["reduce_cases"](cases)
    for check, primary in zip(outputs, METHOD["combine"](list(base.values()))[:2]):
        assert check is primary or isclose(check, primary, abs_tol=1e-12)
    print(f"Independent recount agrees: {len(tracks)} tracks, {len(matched)}/{len(counts)} matched switches.")


if __name__ == "__main__":
    verify()
