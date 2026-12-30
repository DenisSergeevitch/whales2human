"""Apply the frozen dive search to S120 files without using the date to pick a dive."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from itertools import combinations
from math import isfinite
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "five-dives"))
import match


def same_day(value, day):
    try:
        return date(1899, 12, 30) + timedelta(days=int(float(value))) == day
    except (ValueError, OverflowError, TypeError):
        return False


def shared_windows(trains):
    """Twenty marks have nineteen gaps. Count each pair of files just once."""
    owners = defaultdict(set)
    for key, train in trains.items():
        if match.eligible(train):
            times = train[0].tolist()
            gaps = [b - a for a, b in zip(times, times[1:])]
            for i in range(len(gaps) - 18):
                owners[tuple(gaps[i:i + 19])].add(key)
    return {pair for keys in owners.values() for pair in combinations(sorted(keys), 2)}


def recordings(root, year=2016):
    arrivals, days = defaultdict(list), defaultdict(set)
    year_cell = str(year)
    for _, row in match.rows(root / "S120/IPI_dataset.xlsx"):
        if row.get("A") == year_cell and row.get("B", "").startswith("1"):
            name = row["D"].strip()
            days[name].add(row.get("C"))
            t = float(row.get("E", "nan"))
            if isfinite(t) and t >= 0:
                arrivals[name].append(t)

    reference = {dt.date() for dt, _ in match.CAMERA.values()}
    numbers, stamps, trains, flags = Counter(), {}, {}, defaultdict(set)
    for dt, name in sorted((match.start(f), f) for f in days):
        if year == 2015:
            group = "2015"
        else:
            group = "reference" if dt.date() in reference else "other"
        numbers[group] += 1
        key = (group, numbers[group])
        # Use the same nominal 2015 clock correction as #4620.
        start = stamps[key] = dt - timedelta(hours=3) if year == 2015 else dt
        train = trains[key] = match.train(arrivals[name], boat=True)
        if not all(same_day(c, dt.date()) for c in days[name]):
            flags[key].add("date")
        if start.date() != dt.date() or (len(train[1]) and
                (start + timedelta(seconds=train[1][0] + 180)).date() != dt.date()):
            flags[key].add("midnight")
    dates = Counter(group for group, day in {(k[0], dt.date()) for k, dt in stamps.items()})
    if year == 2015:
        if numbers != {"2015": 46} or dates != {"2015": 17}:
            raise ValueError("expected 46 files on 17 dates in 2015")
    elif numbers != {"reference": 13, "other": 46} or dates != {"reference": 2, "other": 10}:
        raise ValueError("expected the same 13 files on two days and 46 on ten others")
    pairs = shared_windows(trains)
    for a, b in pairs:
        flags[a].add("shared")
        flags[b].add("shared")
    print("Names", dict(numbers), "shared pairs", len(pairs), sorted(pairs))
    return stamps, trains, flags


@dataclass(frozen=True)
class Score:
    index: int
    day: date
    size: int
    hits: int
    rival: int
    reverse: int
    full: bool

    @property
    def hit_only(self):
        return 5 * self.hits >= 3 * self.size

    @property
    def surplus(self):
        lead = self.hits - max(self.reverse, self.rival)
        return min(Fraction(self.hits, self.size) - Fraction(3, 5),
                   Fraction(lead, self.size) - Fraction(1, 5))

    @property
    def timing(self):
        return self.surplus >= 0


def search(index, dt, boat, dives):
    b = boat[0] - boat[0][0]
    forward, reverse = {}, {}
    for key, tag in dives.items():
        t = match.ticks(tag[0] - 1000 * key[1])
        forward[key] = match.fit(b, t)
        reverse[key] = match.fit(b[-1] - b[::-1], t)
    for mode in ("main", "tight", "fixed"):
        fits = {k: f[mode] for k, f in forward.items()}
        backwards = {k: f[mode] for k, f in reverse.items()}
        key, counts, _, clock = match.outcome(dt, boat[1][0], len(b), fits, backwards)
        # The parent applies date and clock gates. Recover the two timing gates alone.
        score = Score(index, dt.date(), len(b), *counts, clock[1])
        # After scoring, show runs even for rejected fits. They never affect acceptance.
        run = match.runs(boat, dives[key], key[1], fits[key], 3 if mode == "tight" else 6)
        yield mode, score, key, fits[key], run


def summarize(rows, days, *, whole_files=True):
    rates = []
    for day in sorted(days):
        sample = [r for r in rows if r.day == day]
        passed = sum(r.timing for r in sample)
        print("day", day, "timing/eligible", passed, len(sample),
              "hit threshold", sum(r.hit_only for r in sample), "full", sum(r.full for r in sample))
        if sample:
            rates.append(passed / len(sample))
    if rates:
        print("represented, days with a pass, mean", len(rates), sum(x > 0 for x in rates), mean(rates))
        if len(rates) > 1:
            leave = [mean(rates[:i] + rates[i + 1:]) for i in range(len(rates))]
            print("omit one day", min(leave), max(leave))
        if not any(rates):
            print("illustration, independent days only", 1 - 0.05 ** (1 / len(rates)))
    for label, subset in (("all", rows), ("<48", [r for r in rows if r.size < 48]),
                          (">=48", [r for r in rows if r.size >= 48])):
        print(label, "eligible, hit threshold, timing, full", len(subset),
              sum(r.hit_only for r in subset), sum(r.timing for r in subset), sum(r.full for r in subset))
    misses = [r for r in rows if not r.timing]
    if misses and whole_files:
        closest = max(misses, key=lambda r: (r.surplus, -r.index))
        print("closest miss", closest.index, "surplus pp", float(100 * closest.surplus))
    if any(rates):
        return "other-day pass"
    return "none observed" if len(rates) == len(days) and rates else "coverage incomplete"


def blocks(boat):
    """Fixed blocks of retained marks. Preserve times and original indices for run checks."""
    size = 25
    for i in range(len(boat[0]) // size):
        yield i + 1, tuple(column[i * size:(i + 1) * size] for column in boat)


def follow_up(root, dives, stamps, trains, flags):
    print("Post hoc controls: 2015 files and 25-mark blocks")
    earlier, boats, issues = recordings(root, year=2015)
    combined = trains | boats
    if shared_windows(combined) or any(flags.values()) or any(issues.values()):
        raise ValueError("review the date and overlap flags before pooling controls")

    samples, totals = control_samples(earlier | stamps, combined)
    print("complete blocks before span check", dict(totals))
    print("sample file block day mode N H A R tag start k offset timing full kept_run raw_run")
    for label, sample in samples.items():
        scores = defaultdict(list)
        for index, number, dt, boat in sample:
            for mode, s, dive, fit, run in search(index, dt, boat, dives):
                scores[mode].append(s)
                print(label, index, number, s.day, mode, s.size, s.hits, s.rival, s.reverse,
                      *dive, *fit[1:], int(s.timing), int(s.full), *run)
        print(label, "contributing files", len({(dt.year, i) for i, _, dt, _ in sample}))
        days = {dt.date() for _, _, dt, _ in sample}
        for mode, rows in scores.items():
            print(label, mode)
            summarize(rows, days, whole_files=label != "block")


def control_samples(stamps, trains):
    samples, totals = defaultdict(list), Counter()
    for key, dt in stamps.items():
        group, index = key
        if group == "reference":
            continue
        boat = trains[key]
        if not match.eligible(boat):
            if group == "2015":
                t = boat[0]
                print("excluded 2015", index, dt.date(), len(t), t[-1] - t[0] if len(t) else 0)
            continue
        if group == "2015":
            samples["2015"].append((index, 0, dt, boat))
        for number, piece in blocks(boat):
            totals[dt.year] += 1
            if match.eligible(piece):
                samples["block"].append((index, number, dt, piece))
    return samples, totals


def main(root):
    dives = {k: match.train(t) for k, t in match.tag_dives(root)}
    counts = Counter(tag for tag, start in dives)
    if counts != {"sw16_133a": 7, "sw16_134a": 4} or not all(map(match.eligible, dives.values())):
        raise ValueError("expected all eleven eligible dives")
    stamps, trains, flags = recordings(root)
    groups = defaultdict(list)
    matched = defaultdict(dict)
    print("group index day flags mode N H A R tag start k offset timing full kept_run raw_run")
    for key, dt in stamps.items():
        group, index = key
        boat = trains[key]
        flag = ",".join(sorted(flags[key])) or "-"
        if not match.eligible(boat):
            t = boat[0]
            print(group, index, dt.date(), flag, "excluded", len(t), t[-1] - t[0] if len(t) else 0)
            continue
        for mode, score, dive, fit, run in search(index, dt, boat, dives):
            groups[group, mode].append(score)
            if group == "reference" and score.full:
                matched[mode][index] = dive
            print(group, index, dt.date(), flag, mode, score.size, score.hits, score.rival,
                  score.reverse, *dive, *fit[1:], int(score.timing), int(score.full), *run)

    reference = {3: ("sw16_133a", 7006), 7: ("sw16_133a", 17088),
                 8: ("sw16_134a", 4008), 12: ("sw16_134a", 10985)}
    for mode in ("main", "tight", "fixed"):
        if matched[mode] != ({7: reference[7]} if mode == "fixed" else reference):
            raise ValueError(f"could not reproduce #4616 at {mode}")
        for group in ("reference", "other"):
            rows = groups[group, mode]
            days = {dt.date() for k, dt in stamps.items() if k[0] == group}
            clean = [r for r in rows if not flags[group, r.index]]
            print(group, mode, "all eligible, hits, timing, full", len(rows),
                  sum(r.hit_only for r in rows), sum(r.timing for r in rows), sum(r.full for r in rows))
            print(group, mode, "after exclusions")
            verdict = summarize(clean, days)
            if group == "other" and mode == "main":
                print("Decision:", verdict)
    follow_up(root, dives, stamps, trains, flags)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
