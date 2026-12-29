"""What became of the rows that lay.py laid into the sound. Rules: plan.md. No sound and no lists of clicks are needed.

python3 count.py HUNTS.csv CALLS.csv S01.csv S02.csv > result.txt

S01.csv is sperm-whale-dialogues.csv, S02.csv is pacific_coda_data.csv."""
import contextlib
import csv
import importlib.util
import io
import pathlib
import re
import runpy
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
DRAWS = 20000
CONTROL = .80                                                        # W01 has to be right in so many of the calls that we lay. The bar of T-3250 for "as good as published"
ROWS, SMALL = 30, .10                                                # different rows that question 1 needs; a difference below 10 points is small


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cover = module("cover", HERE.parent / "day-intervals" / "cover.py")


def share(rows, test, unit):
    """Every unit counts the same: mean share, its 95% range (units drawn anew, widened for their number by T-2716), rows, units, and the share of all rows together."""
    by = defaultdict(list)
    for r in rows:
        by[r[unit]].append(test(r))
    m = np.array([np.mean(v) for v in by.values()])
    lo, hi = np.quantile(np.random.default_rng(1).choice(m, (DRAWS, len(m))).mean(1), [.025, .975])
    wide = float(cover.factor(np.ones(len(m))))
    return m.mean(), max(0, m.mean() - wide * (m.mean() - lo)), min(1, m.mean() + wide * (hi - m.mean())), len(rows), len(m), np.mean([test(r) for r in rows])


def said(x):
    return f"{100 * x[0]:.0f}% ({100 * x[1]:.0f}% to {100 * x[2]:.0f}%), {x[3]} rows of {x[4]}; all rows together {100 * x[5]:.0f}%"


def less(a, b):
    """The difference of two independent shares, the ranges joined like independent errors."""
    d = a[0] - b[0]
    return d, d - np.hypot(a[0] - a[1], b[2] - b[0]), d + np.hypot(a[2] - a[0], b[0] - b[1])


def with_open(rows):
    """Right ones if W01 is wrong in every open row that can be read so, right ones if it is right in every one that can, and all rows with a forecast in some reading."""
    f = [(r["word"], set(r["readings"].split("|"))) for r in rows if set(r["readings"].split("|")) & {"right", "wrong"}]
    return sum(w == "right" or w == "open" and "wrong" not in x for w, x in f), sum(w == "right" or w == "open" and "right" in x for w, x in f), len(f)


def beside_them(s01, s02):
    """The program of T-3316, and its calls with a sure forecast."""
    theirs, closing = module("rows", HERE.parent / "hunting-rows" / "rows.py"), runpy.run_path(str(HERE.parent / "closing.py"))
    return theirs, [r for sea, path in (("dominica", s01), ("pacific", s02)) for day, g, _ in closing["calls"](sea, pathlib.Path(path)) if (r := theirs.read(f"{sea} {day}", [1000 * x for x in g])) and r.word in ("right", "wrong")]


def same_moment(sure, theirs, calls):
    """The first question of T-3316 by its own program: each sure forecast of a hunting row beside up to three calls with a sure forecast at the same click, within 100 ms of time and 10 ms of pace.
    Gives the answer, both differences with their ranges, and how many forecasts each tag has."""
    heard = [theirs.Row(r["tag"], [], int(r["click"]) - 1, float(r["after_ms"]), float(r["pace_ms"]), r["word"], False, 0.) for r in sure]
    beside = [r for r, near in zip(sure, theirs.beside(heard, calls)) if near]
    different, line = len({r["row"] for r in beside}), io.StringIO()
    with contextlib.redirect_stdout(line):
        verdict = theirs.compare(heard, calls, "W01 at the same click, time and pace")
    print(f"   {len(beside)} forecasts from {different} different rows of {len({r['tag'] for r in beside})} tags have a call beside them")
    print("  ", line.getvalue().strip())
    ranges = [tuple(map(float, x)) for x in re.findall(r"([+-]\d\.\d\d) \(([+-]\d\.\d\d) to ([+-]\d\.\d\d)\)", line.getvalue())]     # every forecast alike, every tag alike
    each = Counter(r["tag"] for r in beside).values()
    if different < ROWS or verdict in (None, "no verdict"):
        return "OPEN, too few", ranges, each
    assert len(ranges) == 2, line.getvalue()
    return "THE DIFFERENCE STAYS" if verdict == "it belongs to calls" else "THE MICROPHONE CAN MAKE IT" if min(d for d, _, _ in ranges) > -SMALL else "OPEN", ranges, each


def longer(ranges, each):
    """The same two ranges with longer arms, because there are few tags. They have no say."""
    for name, weights, (d, low, high) in zip(("every forecast", "every tag"), (sorted(each, reverse=True), [1] * sum(n > 2 for n in each)), ranges):
        wide = float(cover.factor(np.array(weights, float)))
        print(f"   {name} alike, with arms made longer by {wide:.2f} (T-2716), without a say: {100 * d:+.0f} points ({100 * (d - wide * (d - low)):+.0f} to {100 * (d + wide * (high - d)):+.0f})")


def main(hunts, calls, s01, s02):
    H, C = ([r for r in csv.DictReader(open(f))] for f in (hunts, calls))
    for r in C:
        deployment, day, _ = r["host"].split("@")[0].rsplit("_", 2)
        r["place"] = deployment + " " + day                          # the calls have one source, so the recorder and the day are their unit
    out = {}
    for name, rows, unit in (("Hunting rows of T-3316", H, "tag"), ("Calls off Dominica", C, "place")):
        read = [r for r in rows if r["counted"] != "0"]
        sure = [r for r in read if r["word"] in ("right", "wrong")]
        true = [r for r in read if r["truth_sure"] in ("right", "wrong")]
        print(f"{name}: {len(rows)} laid, {len(read)} read as a row that counts, {sum(int(r['own']) for r in read) / sum(int(r['clicks_read']) for r in read):.0%} of the clicks in these are ours")
        print(f"   clicks in a row, quarters: laid {np.percentile([int(r['clicks']) for r in read], [25, 50, 75])}, read {np.percentile([int(r['clicks_read']) for r in read], [25, 50, 75])}")
        pairs, names = Counter((r["truth_sure"], r["word"]) for r in read), ("right", "wrong", "open", "no forecast")
        for a in (*names, "not eligible"):
            print(f"   {a} as laid, {sum(pairs[a, b] for b in names)}: read as " + ", ".join(f"{b} {pairs[a, b]}" for b in names))
        test = {"W01 is right": lambda r, x: r[x] == "right", "four steps up": lambda r, x: r[x] == "1", "three steps up": lambda r, x: r[x] == "1"}
        kept = {}
        for what, before, after in (("W01 is right", "truth_sure", "word"), ("four steps up", "truth_steady", "steady"), ("three steps up", "truth_three", "three")):
            kept[what] = share(true, lambda r: test[what](r, before), unit), share(sure, lambda r: test[what](r, after), unit)
            print(f"   {what}, as laid: {said(kept[what][0])}")
            print(f"   {what}, as read: {said(kept[what][1])}")
        low, high, every = with_open(read)
        faint = [float(r["end_db"]) <= -6 for r in sure if r["word"] == "right"]
        print(f"   with the open rows W01 is right in {low} to {high} of {every}, {low / every:.0%} to {high / every:.0%}")
        print(f"   right ones whose last three clicks are 6 dB or more fainter than the first nine: {sum(faint)} of {len(faint)}")
        out[name] = kept, sure
    (h, sure), (c, _) = out["Hunting rows of T-3316"], out["Calls off Dominica"]
    print("\nReal rows of the Gulf (T-3250): W01 is right in 795 of 846, 94%, with the open rows in 918 to 1,000 of 1,167, 79% to 86%. Three steps up in 626 of 846, 74%. 6% of the right ones end 6 dB or more fainter")
    control = c["W01 is right"][1][0]
    print(f"\nCheck: W01 is right in {control:.0%} of the calls that we laid, {CONTROL:.0%} are asked for")
    print("1. Is W01 still right less often in hunting rows when the microphone hears them?")
    verdict, ranges, each = same_moment(sure, *beside_them(s01, s02))
    longer(ranges, each)
    print("   ANSWER:", verdict if control >= CONTROL else "NONE, the laid calls themselves come out wrong")
    d = less(c["four steps up"][1], h["four steps up"][1])
    print("2. Do calls slow down in four steps more often than hunting rows when the microphone hears both?")
    print("   calls less hunting rows, as read: {:+.0f} points ({:+.0f} to {:+.0f}); as laid {:+.0f}".format(*(100 * x for x in d), 100 * less(c["four steps up"][0], h["four steps up"][0])[0]))
    print("   ANSWER:", "YES" if d[1] > 0 else "NO, THE MICROPHONE BLURS IT" if d[0] < SMALL else "OPEN")


if __name__ == "__main__":
    main(*sys.argv[1:5])
