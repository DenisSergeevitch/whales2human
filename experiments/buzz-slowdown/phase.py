"""T-402. Can the first bin expose an ending's position on the clock?"""
import argparse
import csv
import hashlib
import io
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


def ms(x):
    return round(float(x) * 1000)


def grid(tag_series, totals):
    """Second clock check. Units are seconds here, without ms rounding."""
    for tag in sorted(tag_series):
        seq = sorted(tag_series[tag])
        group = ("train" if tag.startswith("sw05_199") else
                 "test" if tag.startswith(("sw17_182", "sw17_186")) else "other")
        s = totals[group]
        for (_, age, width, key), (_, _, moved, _) in zip(seq, seq[1:] + seq[:1]):
            s["n"] += 1
            for name, value in [("actual", width), ("shift", moved)]:
                delta = age + .010 - value
                off = abs(delta - .5*round(2*delta))
                s[name] += off <= 1e-6
                if name == "actual" and off > 1e-6:
                    print("grid miss", key, off)
                # Restrict the illustration to 0.1 s precision.
                if abs(age-round(age, 1)) <= 1e-6 and age > 9.900001:
                    end = age <= 10.000001
                    s[name+"_n"] += 1
                    s[name+"_ends"] += end
                    if abs(value-.010) <= 1e-6:
                        s[name+("_hits" if end else "_false")] += 1
    for group, s in sorted(totals.items()):
        print("grid", group, dict(s))


def fixed(folder, marks):
    """Compare first full bins with an onset-anchored count on paired tags."""
    import runpy
    import numpy as np

    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    streams = scorer["clicks"](folder, {tag: tag[-4:] for tag in marks})
    for tag in sorted(marks):
        ticks, _ = streams[tag[-4:]]
        ticks = ticks - scorer["ORIGIN"][tag[-4:]]*10**9
        counts = Counter()
        for start, w, rate in marks[tag]:
            a, b = round(start*1e9), round((start+w)*1e9)
            x, y = np.diff(np.searchsorted(ticks, [a, a+500000000, b, b+500000000]))[::2]
            counts["full"] += 1
            counts["different"] += int(x != y)
            if rate is None:
                counts["no_rate"] += 1
            else:
                counts["mismatch"] += int(2*y != rate)
        print("first full", tag, dict(counts))


def inspect(path, transfer=False, folder=None):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Expected S101B Data Sheet 1")

    groups = defaultdict(list)
    precise = defaultdict(list)
    status = defaultdict(Counter)
    sample = defaultdict(list)
    rates = defaultdict(list)
    with zipfile.ZipFile(path) as book:
        def rows(table):
            blank = 0
            with book.open(f"IsojunnoMiller_2018_{table}.csv") as csvfile:
                for r in csv.DictReader(io.TextIOWrapper(csvfile)):
                    tag = r["ind"]
                    if tag == "NA" and all(v == "NA" for k, v in r.items() if k):
                        blank += 1
                        continue
                    if transfer or not tag.startswith(("sw17_182", "sw17_186")):
                        t = float(r["sfromtot"])
                        if folder and table == "ltab":
                            rate = r["clickrate"]
                            rates[tag, ms(t)].append(None if rate == "NA" else float(rate))
                        yield tag, t, float(r["duration"]), r[""]
            print(table, "empty records", blank)

        widths = defaultdict(list)
        raw = defaultdict(list)
        for tag, start, width, _ in rows("ltab"):
            widths[tag, ms(start)].append(ms(width))
            raw[tag, start].append(width)
        for tag, t, length, key in rows("btab"):
            if len(raw[tag, t]) == 1:
                precise[tag].append((t, length, raw[tag, t][0], key))
            start, duration = ms(t), ms(length)
            s = status[tag]
            s["marks"] += 1
            first = widths.get((tag, start), [])
            if len(first) != 1:
                s["ambiguous" if first else "no_bin"] += 1
                continue
            w = first[0]
            if widths.get((tag, start + w)) != [500] or w + 500 > duration + 10:
                s["no_full_second_bin"] += 1
                continue
            groups[tag].append((start, duration, w, key))
            s["scored"] += 1
            if folder and tag.startswith(("sw05_199", "sw17_182", "sw17_186")):
                sample[tag].append((t, raw[tag, t][0], rates[tag, start+w][0]))

    totals = defaultdict(Counter)
    for tag in sorted(status):
        s = status[tag]
        seq = sorted(groups[tag])
        if len(seq) == 1:
            s["singleton"] += 1
        for (_, length, w, key), (_, _, placebo, _) in zip(seq, seq[1:] + seq[:1]):
            expected = 10 + length % 500
            if w != expected:
                s["wrong"] += 1
                print("wrong", key, w, expected)
            s["rotated_right"] += placebo == expected
            s["off_tenth"] += length % 100 != 0
            if length > 9900:
                s["at_risk"] += 1
                s["end"] += length <= 10000
                for label, width in [("actual", w), ("rotated", placebo)]:
                    if width == 10:
                        s[label + ("_hit" if length <= 10000 else "_false")] += 1
        group = ("train" if tag.startswith("sw05_199") else
                 "test" if tag.startswith(("sw17_182", "sw17_186")) else "other")
        totals[group].update(s)
        totals[group]["tags"] += 1
        print(tag, dict(s))
    for group, s in sorted(totals.items()):
        print(group, dict(s))
    grid(precise, defaultdict(Counter))
    if folder:
        fixed(folder, sample)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("--all", action="store_true", help="include the two test encounters")
    parser.add_argument("--clicks", type=Path, help="directory with the S243C archives")
    args = parser.parse_args()
    inspect(args.sheet, args.all, args.clicks)
