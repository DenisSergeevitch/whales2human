"""Independent recount of T-3217, optionally compare an exact replay case file."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from itertools import accumulate, combinations
import json
from pathlib import Path
from runpy import run_path
from statistics import mean, median


def exact_recount(read, allowed):
    """Use rational clocks, interval endpoint sweeps, and middle-first enumeration."""
    def by_encounter(filename):
        groups = defaultdict(list)
        for row in read(filename):
            groups[row["encounter"]].append(row)
        return groups

    def clock(key, timestamp):
        date_delta = datetime.fromisoformat(timestamp) - datetime.fromisoformat(key[:10])
        ticks = (date_delta.days * 86400 + date_delta.seconds) * 1000000 + date_delta.microseconds
        return Fraction(ticks, 1000000)

    def species_spans(key, rows):
        events = Counter()
        for r in rows:
            if r["species"] == "Sperm whale":
                events[clock(key, r["start_utc"])] += 1
                events[clock(key, r["end_utc"])] -= 1
        active, spans = 0, []
        for time, change in sorted(events.items()):
            if active == 0 and change > 0:
                begin = time
            active += change
            if active == 0 and change < 0:
                spans.append((begin, time))
        return spans

    fields = {row["encounter"]: row["field_encounter"] for row in read("hawaii-codas-encounters.csv")}
    files = by_encounter("hawaii-codas-minutes.csv")
    species = by_encounter("hawaii-codas-noaa-times.csv")
    sample, descriptions, rejects = defaultdict(dict), {}, []
    for i, row in enumerate(read("hawaii-codas.csv")):
        key = row["encounter"]
        field = fields[key]
        if field not in allowed:
            continue
        if Fraction(row["likely"]) < Fraction(1, 2) or not set(row["flags"].split()).isdisjoint({"double", "echo", "loose", "endfire", "turning", "edge"}):
            rejects.append((i, "catalogue gate"))
            continue
        try:
            t, end, d, db = (Fraction(row[column]) for column in ("start", "end", "delay_ms", "level_db"))
            gaps = [Fraction(g) / 1000 for g in row["gaps_ms"].split()]
        except ValueError:
            rejects.append((i, "invalid timing or marks"))
            continue
        if int(row["clicks"]) != len(gaps) + 1 or len(gaps) < 3 or min(gaps) <= 0:
            rejects.append((i, "invalid timing or marks"))
            continue
        marks = list(accumulate(gaps, initial=t))
        end = max(end, marks[-1])
        lo, hi = t - 3, end + 3
        covering = []
        for f in files[key]:
            opening = Fraction(f["start"])
            closing = opening + Fraction(f["seconds"])
            if opening <= hi and closing > lo:
                covering.append((opening, closing, f["file"]))
        if (len(covering) != 1 or covering[0][0] > lo or covering[0][1] <= hi
                or covering[0][1] - covering[0][0] < 60):
            rejects.append((i, "file coverage"))
            continue
        detection = next((span for span in species_spans(key, species[key])
                          if span[0] <= lo and hi < span[1]), None)
        if detection is None:
            rejects.append((i, "sperm mark coverage"))
            continue
        mixed = any(r["species"].strip() not in {"", "Sperm whale"}
                    and clock(key, r["start_utc"]) <= hi and clock(key, r["end_utc"]) > lo
                    for r in species[key])
        sample[field, key, covering[0], detection][i] = t, end, d, db, marks, mixed
        descriptions[i] = t, mixed

    def three_copies(xs, ys):
        # Subtract the first match offset and intersect the three allowable lag intervals.
        tolerance = Fraction(1, 500)
        for x, y in ((x, y) for x in combinations(xs, 3) for y in combinations(ys, 3)):
            shifted = (y[1] - y[0] - x[1] + x[0], y[2] - y[0] - x[2] + x[0])
            lower = max(-tolerance, *(value - tolerance for value in shifted))
            upper = min(tolerance, *(value + tolerance for value in shifted))
            if lower <= upper:
                return True
        return False

    matched, unused = [], []
    for (field, *_), rows in sample.items():
        chosen = {"ABA": [], "AAA": []}
        for m, (tm, em, dm, _, *_) in rows.items():
            past = [l for l, (tl, el, *_) in rows.items() if el < tm and tm - tl <= 15]
            future = [r for r, (tr, *_) in rows.items() if em < tr and tr - tm <= 15]
            rivals = {"ABA": [], "AAA": []}
            for l in past:
                tl, _, dl, _, *_ = rows[l]
                for r in future:
                    tr, _, dr, _, *_ = rows[r]
                    if round(1000 * abs(dl - dr)) > 300:
                        continue
                    if all(round(1000 * abs(dm - d)) <= 300 for d in (dl, dr)):
                        kind = "AAA"
                    elif (all(round(1000 * abs(dm - d)) >= 1000 for d in (dl, dr))
                          and (dm > max(dl, dr) or dm < min(dl, dr))):
                        kind = "ABA"
                    else:
                        continue
                    if not any(three_copies(rows[a][4], rows[b][4]) for a, b in ((l, m), (l, r), (m, r))):
                        rivals[kind].append((tr - tl, max(tm - tl, tr - tm), l, r))
            for kind, candidates in rivals.items():
                if candidates:
                    _, _, l, r = min(candidates)
                    chosen[kind].append((l, m, r))

        edges = []
        for a in chosen["ABA"]:
            for b in chosen["AAA"]:
                if len(set(a + b)) != 6:
                    continue
                left_dif = abs((rows[a[1]][0] - rows[a[0]][0]) - (rows[b[1]][0] - rows[b[0]][0]))
                right_dif = abs((rows[a[2]][0] - rows[a[1]][0]) - (rows[b[2]][0] - rows[b[1]][0]))
                time_dif = abs(rows[a[1]][0] - rows[b[1]][0])
                level_dif = abs(rows[a[1]][3] - rows[b[1]][3])
                if time_dif <= 15 and level_dif <= 6 and left_dif <= 5 and right_dif <= 5:
                    edges.append((left_dif + right_dif, time_dif, level_dif, a[1], b[1], a, b))
        used_trials, used_centers = set(), set()
        for _, _, _, m1, m2, a, b in sorted(edges):
            if m1 not in used_centers and m2 not in used_centers:
                matched.append((field, a, b))
                used_trials.update((a, b))
                used_centers.update((m1, m2))
        unused.extend((field, kind, triple) for kind, trials in chosen.items()
                      for triple in trials if triple not in used_trials)

    pulses = {}
    invalid = set()
    for row in read("who-clicks/codas-voices.csv"):
        i = int(row["row"])
        try:
            readings = tuple(Fraction(row[c]) for c in ("front_ms", "rear_ms"))
            if min(readings) > 0 and int(row["clicks"]) >= 3 and Fraction(row["quality"]) >= Fraction(6, 5):
                pulses[i] = readings
            else:
                invalid.add(i)
        except ValueError:
            invalid.add(i)

    def double_residual(triple):
        l, m, r = triple
        tl, tm, tr = (descriptions[i][0] for i in triple)
        return tuple((q * (tr - tl) - a * (tr - tm) - b * (tm - tl)) / (tr - tl)
                     for a, q, b in zip(pulses[l], pulses[m], pulses[r]))

    output = {}
    for field, a, b in matched:
        record = {"group": field, "ABA": a, "AAA": b,
                  "other_species": any(descriptions[i][1] for i in a + b)}
        absent = set(a + b) - pulses.keys()
        if absent:
            record["unreadable"] = {str(i): "quality or invalid" if i in invalid else "missing" for i in absent}
        else:
            fa, ra = double_residual(a)
            fb, rb = double_residual(b)
            record["residuals_ms"] = tuple(map(str, (fa, ra, fb, rb)))
            record["contrast_ms2"] = str(fa * ra - fb * rb)
        output[a, b] = record
    return output, unused, rejects


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--against", type=Path, help="Compare every pair and exclusion with score.py --cases")
    args = parser.parse_args()
    source = run_path(str(Path(__file__).with_name("score.py")))
    allowed = source["GROUPS"]
    pairs, unused, rejects = exact_recount(source["read"], allowed)
    if args.against:
        expected = json.loads(args.against.read_text(encoding="utf-8"))
        actual = sorted(pairs.values(), key=lambda pair: (pair["ABA"], pair["AAA"]))
        expected_pairs = sorted(expected["pairs"], key=lambda pair: (pair["ABA"], pair["AAA"]))
        if json.loads(json.dumps(actual)) != expected_pairs:
            raise ValueError("Pair or residual mismatch")
        if sorted(rejects) != sorted(tuple(row) for row in expected["row_misses"]):
            raise ValueError("Coverage exclusion mismatch")
        if sorted(unused) != sorted((field, kind, tuple(trial)) for field, kind, trial in expected["unmatched"]):
            raise ValueError("Unmatched bracket mismatch")
        print("Every pair, residual, coverage exclusion and unmatched bracket agrees.")
    for only_clear in (False, True):
        selected = defaultdict(list)
        for row in pairs.values():
            if "contrast_ms2" in row and (not only_clear or not row["other_species"]):
                selected[row["group"]].append(Fraction(row["contrast_ms2"]))
        medians = [median(selected[group]) for group in allowed if selected[group]]
        support = [(group, len(selected[group])) for group in allowed]
        result = f"{float(mean(medians)):+.8f} ms^2" if medians else "unavailable"
        excluded = "outside other marks" if only_clear else "primary"
        print(excluded, f"{sum(len(state) for state in selected.values())}/{len(pairs)} measured", result, support)
    print(f"{len(unused)} unmatched brackets; {len(rejects)} excluded catalogue rows")


if __name__ == "__main__":
    main()
