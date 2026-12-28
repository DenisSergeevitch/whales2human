"""Can an answer still stand in the moved tables? Asked by the maintainer in the review of 27 December 2026 (#3587), after the score.

  python3 -I experiments/no-answer/windows.py measure RETAG.csv TABLES   how much of a link between two whales is left on the moved tables, by its length. Prints left.csv
  python3 -I experiments/no-answer/windows.py check DECIDED.csv          windows.csv against the programs that it names, and against the values that say yes too often
  python3 -I experiments/no-answer/windows.py count DECIDED.csv          for how many commands no more than a quarter of an answer can be left, world by world

TABLES is the folder that tools/no_answer.py wrote, DECIDED.csv comes from `sort.py decide`. windows.csv has a row or more for each command about two whales that says
yes too often on the tables of one world at least. It was filled in by hand, from the program at the commit that read.py names. The columns:

  printed    a pattern for the printed lines that the row is about, looked for in "PLACE | LINE". The first row that fits counts. Empty: all lines
  asks       what     what the other whale's call was like (type, tempo, rhythm, caller), beside a call or a movement of the listener
             coda     whether or when another whale called, near a call of the listener
             second   whether or when another whale called, near any moment of the record: a movement, a click, the end of a rest
  seconds    how long the window is, from start to start. Where the program counts from the end of a coda, one second is added, the length of the median coda.
             Of two windows in one test the shorter
  program    where the line stands, below experiments/
  line       the line that sets the window
  note       what is compared

left.csv says how much of a link is left, between 0 (as by chance) and 1 (as in the published table), as a mean over the tables of a world:

  pair       two calls of two whales, one within that many seconds after the other: the share that still stands so, in the same order
  what       the last call of another whale before each coda of the wearer: is one of the same type there now? Beyond how common the type is
  tempo      the same call: how far its length goes with the length of the one that is there now, among calls of one type and one number of clicks
  coda       did another whale call in the seconds before a coda of the wearer, or after it (the larger counts)? Beyond how often one called in that many seconds
  second     the same before every second of the record

A command counts with `what`, `coda` or `second`. `pair` and `tempo` are there to compare. measure needs numpy and pandas, the others only the standard library.
"""
import csv
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import read as R  # noqa: E402

WORLDS = "turned", "family", "all"
LIMIT = .25                                # no more than this may be left. Chosen when we had seen left.csv, so `count` prints two others as well
SHOWN = 1, 2, 5, 10, 30, 60, 300
ASKS = "pair", "what", "tempo", "coda", "second"


def rows():
    out = defaultdict(list)
    for r in csv.DictReader(open(HERE / "windows.csv", newline="", encoding="utf-8")):
        out[r["id"]].append(r)
    return out


def often(path):
    """id -> the values about two whales that say yes too often in a world, for the commands that count on the page."""
    read, found = R.load(path)
    two = [k for k, row in read.items() if row["set"] == "flagged" and R.goes_by(found[k]) == R.TWO]
    return {k: v for k in two if (v := [x for x in found[k] if x["about"] == R.TWO and x["often"]])}


def row_of(value, known):
    return next((r for r in known if re.search(r["printed"], f"{value['place']} | {value['line']}")), None)


def measure(table, tables):
    import numpy as np
    import pandas as pd

    windows = sorted({*map(float, SHOWN), *(float(r["seconds"]) for v in rows().values() for r in v)})
    key = ["codaNUM2018", "ICI1"]                              # tell every coda of the table apart
    use = [*key, "Tag", "REC", "TsTo", "Focal", "Whale", "Duration", "nClicks", "guy_coda_type"]

    def load(path):
        d = pd.read_csv(path, usecols=use)
        long = np.log(pd.to_numeric(d.Duration, errors="coerce").where(lambda x: x > 0))
        return d.assign(tempo=long - long.groupby([d.guy_coda_type, d.nClicks]).transform("mean"))

    old = load(table)
    wearer = {t: np.sort(g.TsTo.to_numpy()) for t, g in old[old.Focal == 1].groupby("Tag")}
    record = {t: np.arange(g.TsTo.min() - 600, g.TsTo.max() + 600) for t, g in old.groupby("Tag")}
    common = old[old.Focal != 1].guy_coda_type.value_counts(normalize=True)

    def together(d):
        """every two calls of two whales in one recording, the second within the longest window after the first"""
        for _, g in d.groupby("REC"):
            g = g.sort_values("TsTo")
            t, who, at = g.TsTo.to_numpy(), g.Whale.to_numpy(), g.index.to_numpy()
            for i in range(len(g)):
                j = np.arange(i + 1, np.searchsorted(t, t[i] + windows[-1], "right"))
                j = j[(t[j] > t[i]) & (who[j] != who[i])]
                yield np.c_[np.full(len(j), at[i]), at[j], t[j] - t[i]]

    first, second, apart = np.concatenate(list(together(old))).T
    first, second = first.astype(int), second.astype(int)

    def look(d):
        """window -> did another whale call before and after each coda of the wearer, and before each second, and which call was the last before the coda (-1: none)"""
        others = {t: g for t, g in d[d.Focal != 1].sort_values("TsTo").groupby("Tag")}
        out = {}
        for w in windows:
            before, after, any_time, last = [], [], [], []
            for t in record:
                s = others[t].TsTo.to_numpy() if t in others else np.array([])
                at = wearer.get(t, np.array([]))
                k = np.searchsorted(s, at, "left")
                before.append(k > np.searchsorted(s, at - w, "left"))
                after.append(np.searchsorted(s, at + w, "right") > np.searchsorted(s, at, "right"))
                any_time.append(np.searchsorted(s, record[t], "left") > np.searchsorted(s, record[t] - w, "left"))
                last.append(np.where(before[-1], others[t].index.to_numpy()[k - 1], -1) if len(s) else np.full(len(at), -1))
            out[w] = [np.concatenate(x) for x in (before, after, any_time, last)]
        return out

    def beyond(was, now):
        return (now[was].mean() - now.mean()) / (1 - now.mean())

    was, left = look(old), defaultdict(list)
    kind, tempo = old.guy_coda_type.to_numpy(), old.tempo.to_numpy()
    for folder in sorted(Path(tables).iterdir()):
        world, new = re.sub(r"\d+$", "", folder.name), load(folder / "retag.csv")
        now, moved = look(new), old[key].merge(new, on=key, how="left")
        t, rec, kind2, tempo2 = moved.TsTo.to_numpy(), moved.REC.to_numpy(), new.guy_coda_type.to_numpy(), new.tempo.to_numpy()
        gap = np.where(rec[first] == rec[second], t[second] - t[first], -1)
        for w in windows:
            (b, a, s, i), (b2, a2, s2, j) = was[w], now[w]
            both = b & b2
            i, j, there = i[both], j[both], both.sum() / b.sum()
            chance, fine = np.mean([common.get(x, 0) for x in kind[i]]), np.isfinite(tempo[i]) & np.isfinite(tempo2[j])
            left[world, "pair", w].append(((gap > 0) & (gap <= w))[apart <= w].mean())
            left[world, "what", w].append(there * ((kind[i] == kind2[j]).mean() - chance) / (1 - chance))
            left[world, "tempo", w].append(there * np.corrcoef(tempo[i][fine], tempo2[j][fine])[0, 1])
            left[world, "coda", w].append(max(beyond(b, b2), beyond(a, a2)))
            left[world, "second", w].append(beyond(s, s2))
    print("world,asks,seconds,left")
    for world in WORLDS:
        for asks in ASKS:
            for w in windows:
                print(f"{world},{asks},{w:g},{np.mean(left[world, asks, w]):.4f}")


def shares():
    return {(r["world"], r["asks"], float(r["seconds"])): float(r["left"]) for r in csv.DictReader(open(HERE / "left.csv", newline="", encoding="utf-8"))}


def check(path):
    known, values, bad, seen = rows(), often(path), 0, {}
    for k in sorted(set(known) ^ set(values), key=int):
        print("only in one of the two lists:", k)
        bad += 1
    for k, some in known.items():
        for r in some:
            name = "experiments/" + r["program"]
            if name not in seen:
                seen[name] = subprocess.run(["git", "show", f"{R.AT}:{name}"], cwd=HERE, capture_output=True, text=True).stdout.splitlines()
            if r["line"] not in seen[name] or r["asks"] not in ("what", "coda", "second"):
                print("no such line:", k, name, r["line"])
                bad += 1
        used = {id(row_of(v, some)) for v in values.get(k, ())}
        if id(None) in used or used != {id(r) for r in some}:
            print("a value without a row, or a row without a value:", k)
            bad += 1
    print(f"{sum(map(len, known.values()))} rows for {len(known)} commands, {len(seen)} programs read, {bad} faults")
    sys.exit(bad > 0)


def least(path):
    """(world, id) -> how much of an answer can be left, at most, on the line where the least is left"""
    known, left, out = rows(), shares(), {}
    for k, some in often(path).items():
        for v in some:
            r = row_of(v, known[k])
            for w in v["often"]:
                out[w, k] = min(out.get((w, k), (9,)), (left[w, r["asks"], float(r["seconds"])], r["asks"], float(r["seconds"])))
    return out


def count(path):
    found = least(path)
    for world in WORLDS:
        mine = {k: v for (w, k), v in found.items() if w == world}
        gone = {k for k, v in mine.items() if v[0] <= LIMIT}
        other = Counter(v[1] for k, v in mine.items() if k not in gone)
        print(f"{world}: {len(mine)} commands say yes too often. No more than a quarter of an answer can be left in {len(gone)}, more in {len(mine) - len(gone)} "
              f"({', '.join(f'{n} {a}' for a, n in sorted(other.items()))}). With a tenth and a half as the limit: {sum(v[0] <= .1 for v in mine.values())} and {sum(v[0] <= .5 for v in mine.values())}")
        print("   more can be left:", " ".join(sorted(set(mine) - gone, key=int)))
    claims = [r for r in csv.DictReader(open(HERE / "claims.csv", newline="", encoding="utf-8")) if r["about"] == R.TWO and r["needs"] == "the family or less"]
    gone = [r["id"] for r in claims if found["family", r["id"]][0] <= LIMIT]
    print(f"published yes that the family or less is enough for: {len(claims)}. No more than a quarter of an answer can be left in {len(gone)}, more in {', '.join(r['id'] for r in claims if r['id'] not in gone)}")
    left = shares()
    print("\nleft of a link within    " + "".join(f"{w:>7} s" for w in SHOWN))
    for world in WORLDS:
        for asks in ASKS:
            print(f"{world:8s}{asks:17s}" + "".join(f"{left[world, asks, w]:9.2f}" for w in SHOWN))


def main():
    if "--help" in sys.argv:
        print(__doc__)
    elif len(sys.argv) == 4 and sys.argv[1] == "measure":
        measure(*sys.argv[2:])
    elif len(sys.argv) == 3 and sys.argv[1] in ("check", "count"):
        {"check": check, "count": count}[sys.argv[1]](sys.argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
