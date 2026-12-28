#!/usr/bin/env python3
"""Count codas forwards and in reversed time, by deployment and by encounter, and join the lists.

  count.py FOLDER NAME ... [--test BLE] [--out codas.csv] [--without HOURS.csv] [--after]

An encounter is a chain of days with a coda, forwards or reversed, at most two days apart at one place. If codas were
chance runs, more forwards than reversed would be as frequent as the opposite: an exact two-sided sign test over encounters.
A deployment enters the listener test with 10 codas or more on 3 days or more and four times as many forwards as reversed.
--without leaves out the days on which T-1524 searched Blake Escarpment (../adeon-codas-hours.csv).
--after adds what was looked at after the score: the encounters of the tested place one by one, and a test that weighs each
encounter by its size, the exact sign flips of T-1524 (two-sided).
"""
import argparse, collections, csv, datetime, pathlib
from math import comb


def flips(d):
    """Two-sided p: how often random signs give the differences a sum as far from 0."""
    ways = {0: 1}
    for x in d:
        new = collections.Counter()
        for k, v in ways.items(): new[k + x] += v; new[k - x] += v
        ways = new
    return sum(v for k, v in ways.items() if abs(k) >= abs(sum(d))) / sum(ways.values())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=pathlib.Path); p.add_argument("name", nargs="+"); p.add_argument("--test", default="BLE"); p.add_argument("--out"); p.add_argument("--without", type=pathlib.Path); p.add_argument("--after", action="store_true")
    a = p.parse_args(); rows = []; enter = []; skip = {r["hour"][:10].replace("-", "") for r in csv.DictReader(open(a.without)) if r["site"] == "BLE"} if a.without else set()
    for name in a.name:
        r = [q for q in csv.DictReader(open(a.folder / f"{name}-codas.csv")) if not (name[:3] == "BLE" and q["recording"][:8] in skip)]; rows += r; f = [q for q in r if q["way"] == "forward"]; b = len(r) - len(f); days = len({q["recording"][:8] for q in f})
        ok = len(f) >= 10 and days >= 3 and len(f) >= 4 * b; enter += [name] * ok; print(f"{name:12s} forwards {len(f):4d}, reversed {b:3d}, days {days:3d}{'  enters' if ok else ''}")
    places = sorted({n[:3] for n in a.name})
    for place in places:
        sums = []; first = []; last = None; q = [r for r in rows if r["recorder"][:3] == place]
        for day in sorted({r["recording"][:8] for r in q}):
            now = datetime.date(int(day[:4]), int(day[4:6]), int(day[6:]))
            if last is None or (now - last).days > 2: sums.append([0, 0]); first.append(day)
            last = now
            for r in q:
                if r["recording"][:8] == day: sums[-1][r["way"] == "reversed"] += 1
        up, down = sum(f > b for f, b in sums), sum(f < b for f, b in sums); n = up + down; tail = min(1, 2 * sum(comb(n, i) for i in range(max(up, down), n + 1)) / 2 ** n) if n else 1
        print(f"{place}{' (tested)' if place == a.test else ''}: {len(sums)} encounters, more forwards in {up}, more reversed in {down}, sign test p = {tail:.2g}; without the largest {sum(f for f, _ in sums) - max((f for f, _ in sums), default=0)} forwards")
        if a.after and place == a.test:
            d = sorted(f - b for f, b in sums); print("  first day of the encounter forwards:reversed  " + "  ".join(f"{x} {f}:{b}" for x, (f, b) in zip(first, sums)))
            print(f"  after the score: only reversed runs in {sum(f == 0 for f, _ in sums)} encounters, {sum(b for f, b in sums if f == 0)} runs; three or more forwards in {sum(f >= 3 for f, _ in sums)}, {sum(f for f, _ in sums if f >= 3)} forwards, {sum(b for f, b in sums if f >= 3)} reversed")
            print(f"  after the score: sign flips p = {flips(d):.2g}, without the largest encounter {flips(d[:-1]):.2g}")
    f = [r for r in rows if r["way"] == "forward" and r["recorder"] in enter]; again = sum(any(q is not r and q["recording"] == r["recording"] and abs(float(q["second"]) - float(r["second"])) <= 30 for q in f) for r in f)
    print("enter the listener test:", " ".join(enter) or "none", f"\n{again} of {len(f)} codas there have another within 30 s")
    if a.out:
        with open(a.out, "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)


if __name__ == "__main__": main()
