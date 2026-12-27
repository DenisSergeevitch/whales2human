"""How many pairs of two different calls would the rule in plan.md take by chance? Needs numpy.

  python3 chance.py data_MedSpermWhales_RawCodas.csv

Step 1, by region, clicks and whether the gaps are whole milliseconds: the pairs of one file within 8 ms that the rule did not take, times the
share of pairs from two files within 8 ms that are also within 0.2 ms. Step 2, for each file with three sure pairs or more: the places looked
at, times the share of the other pairs of that file within 10 ms.

Step 3, after a check by @abarsegov with OpenAI Codex: the pairs found by their place, if the codas that are in no sure pair are dealt out anew among
the places of the file with the same number of clicks, 2,000 times.

Added after the published programs had run: does one coda stand in two recordings of a day? The pairs of equal length from two files of one day
within 0.2 ms, against the share of such pairs from two days. The second rows are left out.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import repeats  # noqa: E402


def step1(files, taken):
    kinds = defaultdict(list)
    for key, rows in files.items():
        for number, region, gaps in rows:
            whole = max(abs(g - round(g)) for g in gaps) <= 1e-6
            kinds[region, len(gaps) + 1, "whole ms" if whole else "finer"].append((key, number, gaps))
    total = 0
    for kind, calls in sorted(kinds.items()):
        gaps, n = np.array([c[2] for c in calls]), Counter()
        for a in range(len(calls) - 1):
            apart = np.abs(gaps[a + 1:] - gaps[a]).max(1)
            for b in np.flatnonzero(apart <= 8.05):
                one, two = calls[a], calls[a + 1 + b]
                if one[0] == two[0] and tuple(sorted((one[1], two[1]))) in taken:
                    continue
                n[one[0] == two[0], "near"] += 1
                n[one[0] == two[0], "equal"] += apart[b] <= repeats.SAME
        expected = n[True, "near"] * n[False, "equal"] / n[False, "near"] if n[False, "near"] else 0
        total += expected
        if n[True, "near"]:
            print(*kind, "| one file", n[True, "near"], "| two files", n[False, "near"], "of them equal", int(n[False, "equal"]), f"| expected {expected:.3f}")
    print(f"step 1: {total:.2f} pairs expected by chance")


def step2(files):
    total = 0
    for key, rows in files.items():
        found = [p for p in repeats.pairs(rows) if p[3] != "open"]
        if not any(p[3] == "place" for p in found):
            continue
        used, taken, look = {x for p in found for x in p[:2]}, {p[:2] for p in found}, set()
        for i, j in taken:
            look |= {(i + s * x, j + s * y) for s in (1, -1) for x in (1, 2) for y in (1, 2)}
        look = {(a, b) for a, b in look if 0 <= a < b < len(rows) and not {a, b} & used}
        others = [repeats.apart(rows[i], rows[j]) for i in range(len(rows)) for j in range(i + 1, len(rows)) if (i, j) not in taken]
        by_place, near = sum(p[3] == "place" for p in found), np.mean([d <= repeats.NEAR for d in others])
        total += (len(look) + by_place) * near
        print(key[1], "| other pairs", len(others), f"within 10 ms {near:.2%} | places looked at", len(look) + by_place, f"| expected {(len(look) + by_place) * near:.2f}")
    print(f"step 2: {total:.2f} pairs expected by chance")


def step3(files, tries=2000):
    rng = np.random.default_rng(7)
    for key, rows in files.items():
        found = repeats.pairs(rows)
        seen, fixed = sum(p[3] == "place" for p in found), {x for p in found if p[3] == "sure" for x in p[:2]}
        for words, group in (("whole file", lambda i: len(rows[i][2])), ("within a dozen rows", lambda i: (len(rows[i][2]), i // 12))) if seen else ():
            places, counts = defaultdict(list), []
            for i in range(len(rows)):
                if i not in fixed:
                    places[group(i)].append(i)
            for _ in range(tries):
                new = list(rows)
                for old in places.values():
                    for a, b in zip(old, rng.permutation(old)):
                        new[a] = rows[b]
                counts.append(sum(p[3] == "place" for p in repeats.pairs(new)))
            print(f"step 3: {key[1]}, {seen} pairs by place. Dealt out anew, {words}: {np.mean(counts):.2f} on average, {seen} or more in {np.mean(np.array(counts) >= seen):.1%}")


def two_recordings(files, second):
    kinds, near, every = defaultdict(list), Counter(), Counter()
    for (region, name, *day), rows in files.items():
        for number, _, gaps in rows:
            if number not in second:
                kinds[region, len(gaps)].append((name, "-".join(day), gaps))
    for calls in kinds.values():
        name, day, gaps = np.array([c[0] for c in calls]), np.array([c[1] for c in calls]), np.array([c[2] for c in calls])
        for a in range(len(calls) - 1):
            equal, other = np.abs(gaps[a + 1:] - gaps[a]).max(1) <= repeats.SAME, day[a + 1:] != day[a]
            here = ~other & (name[a + 1:] != name[a])
            for word, which in (("one day", here), ("two days", other)):
                every[word] += int(which.sum())
                near[word] += int((which & equal).sum())
    expected = near["two days"] / every["two days"] * every["one day"]
    print(f"two recordings of one day: {near['one day']} of {every['one day']} pairs of equal length within {repeats.SAME} ms, {expected:.2f} expected "
          f"from two days ({near['two days']} of {every['two days']})")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] == "--help":
        print(__doc__)
        sys.exit(sys.argv[1:] != ["--help"])
    tables = repeats.codas(sys.argv[1])
    step1(tables, {tuple(sorted((rows[i][0], rows[j][0]))) for rows in tables.values() for i, j, _, kind in repeats.pairs(rows) if kind != "open"})
    step2(tables)
    step3(tables)
    two_recordings(tables, {int(r["second"]) for r in repeats.listed()})
