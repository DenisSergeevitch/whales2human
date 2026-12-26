"""Compare two fixed phase grids on the published T-2256 Hawaiian click tables."""
import argparse
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from math import floor, sqrt
from pathlib import Path
from statistics import mean, median
import subprocess
import sys

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
ROOT = "experiments/coda-hush/"
CODAS = "ebb84cfec6d286ec1d52437e06e6de4deee96604"
TABLES = {
    "2017-07-16": [
        "c16a141ea0193d2ce19224ecef8179a5ea480cd7",
    ],
    "2017-07-31": [
        "8ee5ddf0d8816dfbcdcdafcdbbf1fc7d40525f0d",
    ],
    "2017-09-18": [
        "9a833976272a286e2dbe8da32951f80bc6f5c1c6",
        "048da08cfcaacac59346f57ee7dbb40a9665fd07",
    ],
    "2017-10-28": [
        "48c739b47b459756f0a407b692998466f9d3c127",
        "6cd51b555e21e54d92e46d4a9a34cef20189efe4",
        "b150c20fd1749175404a05eb9dbce94ff360d4fe",
    ],
}
ENCOUNTERS = dict(zip(TABLES, ("1706-41", "1706-121", "1706-285", "1705-264")))
SHIFTS = (-15, 15, -30, 30, -60, 60, -120, 120, -240, 240)


def blob(path, expected):
    ref = f"{BASE}:{ROOT}{path}"
    actual = subprocess.check_output(["git", "rev-parse", ref], text=True).strip()
    if actual != expected:
        raise ValueError(f"{path}: unexpected blob {actual}")
    data = subprocess.check_output(["git", "show", ref])
    header = f"blob {len(data)}\0".encode()
    if hashlib.sha1(header + data).hexdigest() != expected:
        raise ValueError(f"{path}: Git blob digest mismatch")
    return data.decode("ascii")


def read_table(date):
    lines = []
    for piece, digest in enumerate(TABLES[date], 1):
        lines.extend(blob(f"clicks/{date}-{piece}.txt", digest).splitlines())
    name, length, digest = lines[0].split()
    encoded = array("i")
    raw_times, raw_delays, elapsed = [], [], 0
    for line in lines[1:]:
        for token in line.split():
            delta, delay = map(int, token.split("/"))
            elapsed += delta
            encoded.extend((elapsed, delay))
            raw_times.append(elapsed * 1e-5)
            raw_delays.append(delay * 1e-4)
    if encoded.itemsize != 4:
        raise ValueError("32-bit integers required")
    if sys.byteorder == "big":
        encoded.byteswap()
    if name != date or len(raw_times) != int(length) or hashlib.sha256(encoded).hexdigest() != digest:
        raise ValueError(f"{date}: decoded table digest mismatch")
    return raw_times, raw_delays


def read_codas():
    found = defaultdict(list)
    reader = csv.DictReader(io.StringIO(blob("codas.csv", CODAS)))
    for row_number, row in enumerate(reader, 2):
        date = row["table"]
        if date in TABLES:
            if row["encounter"] != ENCOUNTERS[date]:
                raise ValueError(f"{date}: inconsistent encounter label")
            found[date].append((
                float(row["first_click_s"]), float(row["last_click_s"]),
                float(row["direction_ms"]), row_number,
            ))
    return found


class Track:
    def __init__(self, identity, time, delay):
        self.identity = identity
        self.state = (time, delay, 0.0, 0.02 ** 2, 0.0, 0.02 ** 2)
        self.raw_times = [time]
        self.times, self.delays = [time], [delay]

    def prediction(self, time, delay):
        prior_t, prior_z, speed, variance, covariance, speed_variance = self.state
        dt = time - prior_t
        predicted_z = prior_z + speed * dt
        predicted_v = variance + 2 * dt * covariance + dt * dt * speed_variance + 0.08 ** 2 * dt ** 3 / 3
        off = delay - predicted_z
        scaled_error = abs(off) / min(4 * sqrt(predicted_v + 0.02 ** 2), 0.25)
        return scaled_error, dt, predicted_z, predicted_v, off

    def add(self, time, delay, prediction):
        _, dt, z, variance, off = prediction
        _, _, speed, _, covariance, speed_variance = self.state
        next_covariance = covariance + dt * speed_variance + 0.08 ** 2 * dt ** 2 / 2
        next_speed_variance = speed_variance + 0.08 ** 2 * dt
        denominator = variance + 0.02 ** 2
        a, b = variance / denominator, next_covariance / denominator
        self.state = (time, z + a * off, speed + b * off, (1 - a) * variance,
                      (1 - a) * next_covariance, next_speed_variance - b * next_covariance)
        if time - self.raw_times[-1] > 0.03:
            self.times.append(time)
            self.delays.append(delay)
        self.raw_times.append(time)


def follow(times, delays):
    """Causal T-1171 assignments, retaining even tracks with short final length."""
    active, all_tracks, assignments = [], [], []
    for time, delay in zip(times, delays, strict=True):
        active = [track for track in active if time - track.raw_times[-1] <= 12]
        winner, best = None, 1.0
        for track in active:
            candidate = track.prediction(time, delay)
            if candidate[0] < best:
                winner, best, selected = track, candidate[0], candidate
        if winner is None:
            winner = Track(len(all_tracks), time, delay)
            all_tracks.append(winner)
            active.append(winner)
        else:
            winner.add(time, delay, selected)
        assignments.append(winner.identity)
    return all_tracks, assignments


def phase_error(time, anchor, period):
    cycles = (time - anchor) / period
    return abs(cycles - floor(cycles + 0.5))


def echo(times, track, tracks, cutoff):
    for other in tracks:
        if other is track:
            continue
        lo = bisect_left(other.raw_times, times[0] - 2)
        hi = bisect_left(other.raw_times, min(cutoff, times[-1] + 2))
        if hi - lo < 8:
            continue
        lags = []
        for b_index, time in enumerate(times):
            for a_index in range(lo, hi):
                lag = time - other.raw_times[a_index]
                if -2 <= lag <= 2:
                    lags.append((lag, b_index, a_index))
        lags.sort()
        for left, (lag, _, _) in enumerate(lags):
            links = defaultdict(set)
            for next_lag, b_index, a_index in lags[left:]:
                if next_lag - lag > 0.003:
                    break
                links[b_index].add(a_index)
            if len(links) < 8:
                continue
            matched = {}
            def augment(b_index, seen):
                for a_index in links[b_index] - seen:
                    seen.add(a_index)
                    if a_index not in matched or augment(matched[a_index], seen):
                        matched[a_index] = b_index
                        return True
                return False
            for b_index in links:
                augment(b_index, set())
            if len(matched) >= 8:
                return True
    return False


def prefix(track, tracks, first, cutoff, a_delays, edge, separation):
    i = bisect_left(track.times, first)
    if i < 9 or track.times[i - 9] < first - 15:
        return "short_prefix", None
    recent = track.times[i - 9:i]
    gaps = [right - left for left, right in zip(recent, recent[1:])]
    b, period = recent[-1], median(gaps)
    if not 0.3 <= period <= 2 or first - b > period or any(abs(gap - period) > 0.15 * period for gap in gaps):
        return "irregular_prefix", None
    if i < bisect_left(track.times, cutoff):
        return "already_marked", None
    if b + period <= cutoff + 0.05 * period:
        return "already_due", None
    band = track.delays[i - 9:i]
    center = median(band)
    if max(band) - min(band) > 0.25 or min(abs(center - delay) for delay in a_delays) < separation:
        return "direction", None
    if phase_error(cutoff, b, period) < 0.20:
        return "indistinguishable", None
    if first - 15 < edge[0] or cutoff + 5 * period > edge[1]:
        return "extent", None
    if echo(recent, track, tracks, first):
        return "echo", None
    return "eligible", (b, period, center)


def cue(first, last, direction, times, delays, assignments):
    i, j = bisect_left(times, first - 0.000020001), bisect_right(times, first + 0.000020001)
    initial = [index for index in range(i, j) if abs(delays[index] - direction) <= 0.12]
    if len(initial) != 1:
        return "onset", None
    source = initial[0]
    lo, hi = bisect_left(times, first + 0.06), bisect_right(times, first + 0.45)
    for index in range(lo, hi):
        if abs(delays[index] - delays[source]) > 0.12:
            continue
        if times[index] > last + 1e-9 or assignments[index] != assignments[source]:
            return "second_conflict", None
        return "eligible", (times[index], (delays[source], delays[index]), assignments[source])
    return "second_absent", None


def observed(track, times, delays, cutoff, prior, a_delay):
    b, period, center = prior
    end = cutoff + 5 * period
    lo, hi = bisect_right(times, cutoff), bisect_right(times, end)
    if hi < len(times) and hi > 0:
        hi += 1
    if any(times[i] - times[i - 1] > 2 * period for i in range(max(lo, 1), hi)):
        return {"state": "coverage"}
    l, r = bisect_right(track.times, cutoff), bisect_right(track.times, end)
    if r - l < 3:
        return {"state": "fewer_than_three"}
    returns = track.times[l:l + 3]
    if any(abs(delay - center) > 0.25 for delay in track.delays[l:l + 3]):
        return {"state": "return_direction"}
    if any(not 0.75 * period <= second - first <= 1.25 * period
           for first, second in zip(returns, returns[1:])):
        return {"state": "return_gaps"}
    targets = list(returns)
    k = floor((cutoff - b) / period) + 1
    while b + k * period <= returns[0]:
        targets.append(b + k * period)
        k += 1
    masked = any(
        abs(delays[index] - a_delay) <= 0.12
        for time in targets
        for index in range(bisect_left(times, time - 0.025), bisect_right(times, time + 0.025))
    )
    result = {"state": "masking" if masked else "clean", "returns": returns,
              "b": b, "c": cutoff, "period": period, "interrupted": returns[0] - b >= 1.5 * period}
    result["own"], result["reset"] = (
        [phase_error(time, anchor, period) for time in returns] for anchor in (b, cutoff)
    )
    return result


def control_for(track, tracks, opportunity, all_codas, used, edge, separation, shifts):
    first, cutoff, a_delays, prior = opportunity
    b, period, _ = prior
    for shift in shifts:
        a, c = first + shift, cutoff + shift
        if (track.identity, c) in used:
            continue
        state, other = prefix(track, tracks, a, c, a_delays, edge, separation)
        if state != "eligible":
            continue
        u, q, _ = other
        if abs(q / period - 1) > 0.15 or phase_error((c - u) / q, (cutoff - b) / period, 1.0) > 0.10:
            continue
        if any(start <= c + 5 * q and end >= a - 2 * q for start, end, _, _ in all_codas):
            continue
        used.add((track.identity, c))
        return c, other
    return None


def panel(date, times, delays, codas, separation):
    tracks, assignments = follow(times, delays)
    edge = (times[0], times[-1])
    counts, eligible = Counter(), []
    for first, last, direction, row in codas:
        counts["codas"] += 1
        state, reference = cue(first, last, direction, times, delays, assignments)
        counts[f"cue_{state}"] += 1
        if reference:
            cutoff, a_delays, a_track = reference
            eligible.append((cutoff, row, first, a_delays, a_track))
    lockouts, used, used_placebo, rows = {}, set(), set(), []
    for cutoff, row, first, a_delays, a_track in sorted(eligible):
        for track in tracks:
            if track.identity == a_track or track.times[0] >= first:
                continue
            if track.times[0] > first - 2:
                continue
            state, prior = prefix(track, tracks, first, cutoff, a_delays, edge, separation)
            counts[f"prefix_{state}"] += 1
            if state != "eligible":
                continue
            if cutoff - lockouts.get(track.identity, float("-inf")) < 15:
                counts["lockout"] += 1
                continue
            lockouts[track.identity] = cutoff
            opportunity = first, cutoff, a_delays, prior
            matched = control_for(track, tracks, opportunity, codas, used, edge, separation, SHIFTS)
            placebo = control_for(track, tracks, opportunity, codas, used_placebo, edge, separation, (-15,))
            real = observed(track, times, delays, cutoff, prior, a_delays[0])
            control = observed(track, times, delays, *matched, a_delays[0]) if matched else None
            before = observed(track, times, delays, *placebo, a_delays[0]) if placebo else None
            stable = all(prefix(track, tracks, first, cutoff + shift, a_delays, edge, separation)[0] == "eligible"
                         for shift in (-0.025, 0.025))
            counts[f"real_{real['state']}"] += 1
            counts[f"control_{control['state'] if control else 'unmatched'}"] += 1
            counts[f"placebo_{before['state'] if before else 'unmatched'}"] += 1
            if not stable:
                counts["cutoff_unstable"] += 1
            rows.append({"date": date, "coda": row, "track": track.identity,
                         "stable": stable, "real": real, "control": control, "placebo": before})
    return counts, rows


def summarize(rows, flags, scope, comparator):
    """Weight each coda within each encounter equally."""
    grouped = defaultdict(list)
    for row in rows:
        left = row["real"]
        right = row[comparator] if comparator else left
        if not right or any(item["state"] not in flags for item in (left, right)):
            continue
        if scope != "all" and any(item["interrupted"] != (scope == "interrupted") for item in (left, right)):
            continue
        grouped[row["coda"]].append([mean(left["own"]), mean(left["reset"]), mean(right["own"]), mean(right["reset"]),
                                    left["own"][0], left["reset"][0], right["own"][0], right["reset"][0]])
    if not grouped:
        return {"pairs": 0, "codas": 0}
    per_coda = [[mean(column) for column in zip(*opportunities)] for opportunities in grouped.values()]
    real_own, real_reset, control_own, control_reset, first_own, first_reset, control_first_own, control_first_reset = [
        mean(column) for column in zip(*per_coda)
    ]
    return {"pairs": sum(map(len, grouped.values())), "codas": len(grouped),
            "real_own": real_own, "real_reset": real_reset,
            "comparator_own": control_own, "comparator_reset": control_reset,
            "contrast": (real_reset - real_own) - (control_reset - control_own),
            "first_contrast": (first_reset - first_own) - (control_first_reset - control_first_own)}


def test():
    for shift in (0.20, 0.35, 0.50):
        for jitter in ((0, 0, 0), (-0.02, 0.02, 0)):
            for reset in (False, True):
                b, period = 20.0, 1.0
                c = b + shift
                anchor = c if reset else b
                marks = [anchor + cycle * period + noise for cycle, noise in zip((2, 3, 4), jitter)]
                own = mean(phase_error(mark, b, period) for mark in marks)
                cue_error = mean(phase_error(mark, c, period) for mark in marks)
                assert abs(own - cue_error) >= 0.16 and (cue_error < own) == reset
    b_times = [float(i) for i in range(14, 23)]
    times = b_times + [23, 24, 25]
    tracks, _ = follow(times, [2.0] * len(times))
    state, before = prefix(tracks[0], tracks, 22.1, 22.4, (0.0, 0.0), (0, 30), 1.0)
    assert state == "eligible"
    changed, _ = follow(b_times + [22.4, 23.2, 24.1, 27.0], [2.0] * (len(b_times) + 4))
    assert prefix(changed[0], changed, 22.1, 22.4, (0.0, 0.0), (0, 30), 1.0) == (state, before)
    print("Synthetic grid, deletion and cutoff checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.test:
        test()
        return
    codas = read_codas()
    output, all_cases = {}, []
    for date in TABLES:
        times, delays = read_table(date)
        for separation in (1.0, 2.0):
            counts, rows = panel(date, times, delays, codas[date], separation)
            outcome = {"encounter": ENCOUNTERS[date], "counts": counts, "matched": 0,
                       "real_interrupted": 0, "control_interrupted": 0}
            for row in rows:
                row["separation"] = separation
                if row["control"]:
                    outcome["matched"] += 1
                    for side in ("real", "control"):
                        result = row[side]
                        if result["state"] == "clean" and result["interrupted"]:
                            outcome[f"{side}_interrupted"] += 1
            all_cases.extend(rows)
            for kind in ("all", "interrupted", "continued"):
                outcome[kind] = summarize(rows, ("clean",), kind, "control")
                outcome[f"{kind}_real_only"] = summarize(rows, ("clean",), kind, None)
            outcome["interrupted_include_masking"] = summarize(rows, ("clean", "masking"), "interrupted", "control")
            outcome["interrupted_stable"] = summarize([row for row in rows if row["stable"]],
                                                      ("clean",), "interrupted", "control")
            outcome["interrupted_pre_cue"] = summarize(rows, ("clean",), "interrupted", "placebo")
            output[f"{date} / {separation:g} ms"] = outcome
    if args.cases:
        args.cases.write_text(json.dumps(all_cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
