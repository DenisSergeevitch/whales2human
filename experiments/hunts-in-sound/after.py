"""Checks made after the answer was known, so none of them has a say. The answer of the plan stands in result.txt.

python3 after.py HUNTS.csv CALLS.csv S01.csv S02.csv CLALL.txt SHEET2,SHEET3 FOLDER > after.txt

HUNTS.csv and CALLS.csv are the tables of the test. FOLDER holds the practice tables: practice.csv, drop.csv, drop3.csv, drop6.csv, drop-3.csv, drop-6.csv, drop-10.csv, drop-20.csv by lay.py, lined-up.csv by lined_up.py, own.csv and even.csv by own_loudness.py.
Writes rows.csv, too: what became of every row of the test, without the times of its clicks. How many clicks a row has stands there only as few, some or many, because a long row and the 10.5 s of lay.py would tell its pace.
beside: calls beside a sure forecast of a hunting row, three at most, as question 1 takes them. beside_right: how many of these are right. With them question 1 can be counted from rows.csv."""
import contextlib
import csv
import functools
import io
import pathlib
import re
import sys
from collections import Counter

import numpy as np

import lay

count = lay.module("count_here", lay.HERE / "count.py")              # by its place, because own-clicks has a count.py, too
GULF, LONG = (846, 795), (193, 171)                                  # sure forecasts of T-3250 in the Gulf and the right ones: all, and in rows of more than 25 clicks
HIDDEN = "cut", "click", "after_ms", "pace_ms", "ends_early_s", "end_db"      # what could tell something about the times of S429C or the loudness of S243C


print = functools.partial(print, flush=True)


def everything(path):
    return list(csv.DictReader(open(path)))


def table(path):
    return [r for r in everything(path) if r["counted"] != "0"]


def sure(rows):
    return [r for r in rows if r["word"] in ("right", "wrong")]


def asked(rows, both):
    """Question 1 as in count.py, without printing."""
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        answer, ranges, _ = count.same_moment(sure(rows), *both)
    return answer, ranges, text.getvalue()


def question(name, rows, both):
    answer, ranges, text = asked(rows, both)
    beside = re.search(r"(\d+) forecasts from (\d+) different rows of (\d+) tags", text)
    shares = re.search(r"right \d+ \((\d+%)\), in their calls (\d+%)", text)
    print(f"   {name}: {beside[1]} forecasts from {beside[2]} rows of {beside[3]} tags, {shares[1]} against {shares[2]}, " + " and ".join(f"{100 * d:+.0f} ({100 * a:+.0f} to {100 * b:+.0f})" for d, a, b in ranges) + f": {answer}")


def recorder(r):
    return r["host"].split("@")[0].rsplit("_", 2)[0]


def trial(name, rows, both):
    s = count.share(sure(rows), lambda r: r["word"] == "right", "tag")
    wrong = [r for r in rows if r["truth_sure"] == "wrong"]
    answer, ranges, text = asked(rows, both)
    different = re.search(r"from (\d+) different rows of (\d+) tags", text)
    print(f"   {name}: W01 is right in {s[0]:.0%} ({s[1]:.0%} to {s[2]:.0%}) of {s[3]}, all rows together {s[5]:.0%} | of {len(wrong)} wrong before the microphone {sum(r['word'] == 'right' for r in wrong)} look right | question 1, {different[1]} rows of {different[2]} tags: "
          + " and ".join(f"{100 * d:+.0f} ({100 * a:+.0f} to {100 * b:+.0f})" for d, a, b in ranges) + f": {answer}")


def public(r):
    """A row as it stands in rows.csv."""
    size = lambda n: "" if n == "" else "9 to 12" if int(n) < 13 else "13 to 25" if int(n) < 26 else "26 and more"
    return dict(r, clicks=size(r["clicks"]), clicks_read=size(r["clicks_read"]), own="" if r["own"] == "" else f"{int(r['own']) / int(r['clicks_read']):.0%}", left="3 and more" if r["left"] not in ("", "0", "1", "2") else r["left"])


def main(hunts, calls, s01, s02, clicks, sheets, folder):
    H, C, both, folder = table(hunts), table(calls), count.beside_them(s01, s02), pathlib.Path(folder)
    n = len({int(r["row"]) for r in everything(hunts)})
    halves = [("laid as loud from click to click as T-3250 made its calls", 0), ("laid with the loudness of a real hunting row, stretched", 1)]
    half = lambda r: int(r["number"]) // n % 2

    print("1. QUESTION 1 FOR PARTS OF THE ROWS (every forecast alike, and every tag alike)")
    question("all, as in result.txt", H, both)
    for name, h in halves:
        question(name, [r for r in H if half(r) == h], both)
    question("rows that were not cut", [r for r in H if r["cut"] == "0"], both)
    for name, key in (("tag", lambda r: r["tag"]), ("recorder", recorder)):
        most = Counter(map(key, sure(H))).most_common(1)[0]
        question(f"without the {name} with most sure forecasts ({most[0]}, {most[1]})", [r for r in H if key(r) != most[0]], both)
    near_by = both[0].beside([both[0].Row(r["tag"], [], int(r["click"]) - 1, float(r["after_ms"]), float(r["pace_ms"]), r["word"], False, 0.) for r in sure(H)], both[1])
    beside = [r for r, near in zip(sure(H), near_by) if near]
    calls_by = {r["number"]: dict(beside=len(b[:3]), beside_right=sum(both[1][j].word == "right" for j in b[:3])) for r, b in zip(sure(H), near_by) if b}
    once = {}
    for r in beside:
        once.setdefault(r["row"], []).append(((r["word"] == "right"), calls_by[r["number"]]["beside_right"] / calls_by[r["number"]]["beside"]))
    print(f"   every row counted once, the mean of its layings: {len(once)} rows, {100 * (np.mean([np.mean([a for a, _ in v]) for v in once.values()]) - np.mean([np.mean([b for _, b in v]) for v in once.values()])):+.0f}")
    tags = sorted({r["tag"] for r in beside})
    print(f"   with any one of the {len(tags)} tags left out: " + ", ".join(f"{a} {k}" for a, k in Counter(asked([r for r in H if r["tag"] != t], both)[0] for t in tags).most_common()))
    laid = [both[0].Row(recorder(r) + r["host"].split("@")[0].rsplit("_", 2)[1], [], int(r["click"]) - 1, float(r["after_ms"]), float(r["pace_ms"]), r["word"], False, 0.) for r in sure(C)]
    question("beside the calls that we laid ourselves, read by the same program", H, (both[0], laid))

    print("\n2. WHICH WRONG FORECASTS LOOK RIGHT AFTER THE MICROPHONE?")
    wrong = [r for r in H if r["truth_sure"] == "wrong"]
    for name, h in halves:
        print(f"   {name}: {sum(r['word'] == 'right' for r in wrong if half(r) == h)} of {sum(half(r) == h for r in wrong)}")
    for a, b in ((22, 28), (28, 33), (33, 99)):
        part = [r for r in wrong if a <= float(r["level"]) < b]
        print(f"   first nine clicks {a} to {b} dB over the noise: {sum(r['word'] == 'right' for r in part)} of {len(part)}".replace("33 to 99", "33 or more"))
    print(f"   {len(wrong)} wrong ones come from {len({r['row'] for r in wrong})} different rows, the {len(sure(H))} sure forecasts as read from {len({r['row'] for r in sure(H)})}. {sum(r['word'] == 'right' and r['truth_sure'] not in ('right', 'wrong') for r in H)} right ones come from rows without a sure forecast before the microphone")

    both_times = {}
    for r in sure(H):
        both_times.setdefault(r["row"], []).append(r)
    twice = [v for v in both_times.values() if len(v) == 2]
    apart = [v for v in twice if recorder(v[0]) != recorder(v[1])]
    alike = lambda pairs: [a for a, b in pairs if a["word"] == b["word"]]
    print(f"   {len(twice)} rows have a sure forecast in both of their layings. In {len(alike(twice))} the word is the same, {sum(r['word'] == 'right' for r in alike(twice))} times right. With the two places at different recorders it is {len(alike(apart))} of {len(apart)} (@sergey-nechaev found this in rows.csv)")

    print("\n3. HOW MANY OF THE ROWS OF T-3250 CAN BE HUNTING ROWS LIKE THESE? If all of its wrong forecasts were hunting rows, and no call was ever wrong:")
    all_, right = GULF
    x = count.share(sure(H), lambda r: r["word"] == "right", "tag")
    held = lambda p: (all_ - right) / (1 - p)
    print(f"   {all_ - right} of {all_} are wrong. Every tag alike: {held(x[0]):.0f} hunting rows, {held(x[0]) / all_:.0%} ({held(x[1]) / all_:.0%} to {held(x[2]) / all_:.0%}). All rows together: {held(x[5]):.0f}")
    size = lambda r: int(r["clicks_read"])
    for name, part in (("9 to 12 clicks", [r for r in sure(H) if size(r) <= 12]), ("13 to 25", [r for r in sure(H) if 12 < size(r) <= 25]), ("more than 25", [r for r in sure(H) if size(r) > 25])):
        print(f"   our hunting rows as read, {name}: W01 is right in {sum(r['word'] == 'right' for r in part)} of {len(part)}")
    miss = np.mean([r["word"] == "wrong" for r in sure(H) if size(r) > 25])
    print(f"   rows of T-3250 of more than 25 clicks: right in {LONG[1]} of {LONG[0]}, {LONG[1] / LONG[0]:.0%}. So at most {(LONG[0] - LONG[1]) / miss:.0f} of them can be hunting rows like ours")
    print("   the tags whose hunting rows end like calls, 10 sure forecasts or more: " + ", ".join(f"{t} {sum(v)} of {len(v)}" for t, v in sorted((t, [r["word"] == "right" for r in sure(H) if r["tag"] == t]) for t in {r["tag"] for r in H}) if len(v) > 9 and np.mean(v) > .8))

    print("\n4. IF THE LOUDNESS CHANGES AT THE WIDE GAP. Practice sound")
    jump, on, slow = [], [], []
    for t, db in lay.loud_rows(sheets.split(",")):
        _, k, _ = lay.words.forecast(t)
        if k is not None and len(t) > k + 1:
            jump.append(np.nanmedian(db[k + 1:k + 4]) - np.nanmedian(db[k - 8:k + 1]))
            on.append(len(t) > k + 3)
            slow.append(np.median(np.diff(t)[k:k + 3]) if on[-1] else 0)
    jump, on, slow = np.array(jump), np.array(on), np.array(slow)
    for name, v in ((f"all {len(jump)} hunting rows of S243C with a click after the one that ends the gap", jump), (f"the {on.sum()} in which three or more follow, so that W01 is wrong", jump[on])):
        print(f"   On the tags, {name}: the next clicks are louder than the nine before them in {np.mean(v > 0):.0%}, " + ", ".join(f"{q} dB louder or more in {np.mean(v >= q):.0%}, {q} dB fainter or more in {np.mean(v <= -q):.0%}" for q in (3, 6, 10)))
    for least in (.1, .2):
        v = jump[slow >= least]
        print(f"   {len(v)} of these {on.sum()} go on with gaps of {1e3 * least:.0f} ms or more: {np.sum(v >= 10)} get 10 dB louder or more, {np.sum(v >= 20)} get 20 dB louder or more, {np.sum(v <= -10)} get 10 dB fainter or more")
    for name, file in (("no change", "practice"), ("every row 3 dB fainter after the gap", "drop3"), ("6 dB fainter", "drop6"), ("10 dB fainter", "drop"), ("3 dB louder", "drop-3"), ("6 dB louder", "drop-6"), ("10 dB louder", "drop-10"), ("20 dB louder", "drop-20"),
                       ("loudness of real hunting rows that go on at the same pace, lined up at the gap (lined_up.py)", "lined-up"), ("rows with their own loudness (own_loudness.py)", "own"), ("the same rows, as loud all along as their first nine clicks", "even")):
        trial(name, table(folder / f"{file}.csv"), both)
    print("\n   What if only the whales that go on slowly change? The middle of the three gaps after the wide one tells how slowly")
    after = []
    for _, gaps, _ in lay.hunts(clicks):
        t = np.r_[0, np.cumsum(gaps)]
        _, k, _ = lay.words.forecast(t)
        after.append(np.median(gaps[k:k + 3]) if k is not None and len(t) > k + 3 else 0)
    after = np.array(after)
    print(f"   {np.sum(after > 0)} of our {len(after)} hunting rows go on with three clicks or more. The gaps after the wide one, quarters: " + ", ".join(f"{1e3 * q:.0f}" for q in np.percentile(after[after > 0], [25, 50, 75])) + " ms")
    plain = everything(folder / "practice.csv")
    for what, file, limits in (("20 dB louder", "drop-20", (.3, .25, .2, .15, .1)), ("10 dB louder", "drop-10", (.15, .1)), ("10 dB fainter", "drop", (.15, .1))):
        other = everything(folder / f"{file}.csv")
        for least in limits:
            trial(f"the {np.sum(after >= least)} rows that go on with gaps of {1e3 * least:.0f} ms or more get {what}", [r for r in ((b if after[int(a["row"])] >= least else a) for a, b in zip(plain, other)) if r["counted"] != "0"], both)

    with open(lay.HERE / "rows.csv", "w", newline="") as f:
        w = csv.DictWriter(f, [c for c in lay.COLUMNS if c not in HIDDEN] + ["beside", "beside_right"], extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(dict(public(r), **calls_by.get(r["number"], {})) for r in everything(hunts))
        w.writerows(map(public, everything(calls)))


if __name__ == "__main__":
    main(*sys.argv[1:])
