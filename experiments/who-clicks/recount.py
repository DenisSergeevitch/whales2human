"""A second program for the scores of who-clicks, written from the words of plan.md alone (rules 12 and 14 to 22).

    python recount.py voices.csv          (or voices.csv.gz; needs numpy only)

It was finished and run on the development nights before score.py was read. The comparison changed three things here.
Rule 20 had been read as a difference in ms per ms of voice, it means the share of pairs per ms of difference. In rule 21
two visits of one night never 3 degrees apart are now left out of the draws as well. A draw that cannot be scored is left
out instead of counted against the finding. The conditions added to questions 1 to 3 before the score came later, from the
author of score.py. The ordered line of question 5 is not counted here.

Where the words leave a choice, this program takes:
 a. "Voice" without a place is the one from all hydrophones together. Rule 15 says "own group": voiceA or voiceB.
 b. Two directions differ by the short way round. Differences are rounded to 1e-6, so .1 ms in the table is .1 ms here.
 c. "Nearer" is strict: a tie is wrong. Cases are in order of time, then group, then line of the table.
 d. Rule 17: who is i and who is j does not matter. A case joins the first pair it fits. Every line of results numbers
    its own pairs. "Counts once" is the mean over pairs of males of the share right within the pair.
 e. Rule 19: only visits read at most 45 minutes ago compete for "nearest". A reading whose nearest visit already has
    one in this minute is dropped, not passed on.
 f. Rule 20: visits to both groups go into one pool.
 g. Rule 21: "gets the night of another visit at random" is a shuffle of the nights within each group.
 h. Rule 22: the nights drawn are those with a case, as many as there are.
 i. "Fullest" is the night with most cases (question 4: most visits). "The night that adds most" in question 5 is the
    one with most pairs that fall silent together, or with most that do not if the share is below the usual. Its visits are
    taken out before the shuffle. The night with most pairs is printed too.
 j. Beginnings mirror rule 21: no pairs where either begins before 20:45. Across the groups 3 degrees are not asked.
"""

import csv
import gzip
import sys
from itertools import combinations, permutations

import numpy as np

DRAWS = 10_000
rng = np.random.default_rng(20231217)


def read(path):
    """The table without echoes (rule 14). Night is the day number of its evening, clock the seconds since 00:00 of that day."""
    with (gzip.open if path.endswith(".gz") else open)(path, "rt", newline="") as file:
        table = csv.DictReader(file)
        rows = [r for r in table if float(r["share"]) < 0.3]
    t = {k: np.array([r[k] if k == "site" else float(r[k]) for r in rows]) for k in table.fieldnames}
    t["night"] = ((t["time"] - 43200) // 86400).astype(int)
    t["clock"] = t["time"] - 86400 * t["night"]
    return t


def clear(t, place=""):
    """Rule 12."""
    return (t["quality" + place] >= 2) & (t["voice" + place] > 5.75)


def apart(a, b):
    return np.round(np.abs(a - b), 6)


def turn(a, b):
    return np.round(np.abs((a - b + 180) % 360 - 180), 6)


def date(night):
    return str(np.datetime64(int(night), "D"))


def cases(t):
    """Rules 15 and 16. A case is (night, group, voice i, voice j, far place, right by voice, by pace, by loudness)."""

    def nearer(value, of):
        return apart(value, of[i]) < apart(value, of[j])

    minute = {}
    for k, key in enumerate(zip(t["time"], t["site"])):
        minute.setdefault(key, []).append(k)
    ok = {place: clear(t, place) for place in ("", "A", "B", "C")}
    way, voice, ears, again = t["way"], t["voice"], [], []
    for (time, site), trains in sorted(minute.items()):
        own = t["voice" + site]
        for i, j in permutations(trains, 2):
            night, wide = t["night"][i], turn(way[i], way[j])
            if wide >= 3 and ok[site][i] and ok[site][j]:
                for far in ("C", "B" if site == "A" else "A"):
                    if ok[far][i]:
                        ears.append((night, site, own[i], own[j], far, nearer(t["voice" + far][i], own)))
            if wide >= 5 and ok[""][i] and ok[""][j]:
                for m in [m for later in (60, 120, 180) for m in minute.get((time + later, site), [])]:
                    if ok[""][m] and turn(way[m], way[i]) <= 2 and turn(way[m], way[j]) >= 3:
                        right = [nearer(t[sign][m], t[sign]) for sign in ("voice", "gap", "level")]
                        again.append((night, site, voice[i], voice[j], "", *right))
    return ears, again


def males(rows):
    """Rule 17. The number of the pair of males each case belongs to."""
    first, number = [], []
    for night, site, a, b, *_ in rows:
        case = night, site, min(a, b), max(a, b)
        fits = [
            n for n, f in enumerate(first)
            if f[:2] == case[:2] and apart(f[2], case[2]) <= 0.12 and apart(f[3], case[3]) <= 0.12
        ]
        if not fits:
            fits = [len(first)]
            first.append(case)
        number.append(fits[0])
    return np.array(number)


def interval(night, right):
    """Rule 22, for every column of right."""
    nights, index = np.unique(night, return_inverse=True)
    n, sums = np.bincount(index), np.array([np.bincount(index, column) for column in right.T])
    pick = rng.integers(len(nights), size=(DRAWS, len(nights)))
    return np.percentile(sums[:, pick].sum(axis=2) / n[pick].sum(axis=1), [2.5, 97.5], axis=1).T


def shares(title, rows, signs):
    """Counts, shares and intervals of one set of cases. Returns (cases, nights, share and interval of every sign)."""
    if not rows:
        print(f"  {title}: no cases")
        return 0, 0, None
    night = np.array([r[0] for r in rows])
    right = np.array([r[5:] for r in rows], float)
    names = list(signs)
    for k in range(1, len(signs)):  # question 2: voice minus each rival
        right = np.column_stack([right, right[:, 0] - right[:, k]])
        names.append(f"{signs[0]} minus {signs[k]}")
    share, limits = right.mean(axis=0), interval(night, right)
    print(f"  {title}: {len(rows)} cases on {len(set(night))} nights")
    for name, column, s, (low, high) in zip(names, right.T, share, limits):
        count = "" if " minus " in name else f"{column.sum():.0f} right"
        print(f"    {name:20} {count:>10} {100 * s:6.1f}%   95% interval {100 * low:.1f} to {100 * high:.1f}")
    return len(rows), len(set(night)), np.column_stack([share, limits])


def by_chance(t, scored):
    """Question 1 when the far voice is that of a train of another night. Prints the mean, returns the highest 97.5% of draws."""
    draws = []
    for night, site, a, b, far, _ in scored:
        others = t["voice" + far][clear(t, far) & (t["site"] == site) & (t["night"] != night)]
        x = rng.choice(others, DRAWS)
        draws.append(apart(x, a) < apart(x, b))
    share = np.mean(draws, axis=0)
    print(f"  by chance {100 * share.mean():.1f}%, 97.5% of draws at most {100 * np.quantile(share, 0.975):.1f}%")
    return np.quantile(share, 0.975)


def question(rows, signs):
    """All that questions 1 and 2 ask of their cases."""
    scored = [r for r in rows if apart(r[2], r[3]) >= 0.1]
    result = shares("voices .1 ms or more apart", scored, signs)
    if scored:
        night, right = np.array([r[0] for r in scored]), np.array([r[5:] for r in scored], float)
        number = males(scored)
        once = [np.mean([column[number == n].mean() for n in set(number)]) for column in right.T]
        print(f"  each pair of males once, {len(set(number))} pairs: "
              + ", ".join(f"{sign} {100 * s:.1f}%" for sign, s in zip(signs, once)))
        print("  every night, right/cases: "
              + ", ".join(f"{date(n)} " + " ".join(f"{c[night == n].sum():.0f}/{sum(night == n)}" for c in right.T)
                          for n in np.unique(night)))
        nights, count = np.unique(night, return_counts=True)
        fullest = nights[count.argmax()]
        shares(f"without the fullest night {date(fullest)}", [r for r in scored if r[0] != fullest], signs)
    shares("voices closer than .1 ms", [r for r in rows if apart(r[2], r[3]) < 0.1], signs)
    return scored, result


def visits(t):
    """Rule 19. A visit is a dict with night, group, voice, first and last reading, and direction by minute of the clock."""
    ok, found, voice, time = clear(t), [], t["voice"], t["time"]
    for night, site in sorted(set(zip(t["night"], t["site"]))):
        rows, here = np.flatnonzero(ok & (t["night"] == night) & (t["site"] == site)), []
        for k in rows[np.lexsort((voice[rows], time[rows]))]:
            near, n = min(((apart(np.median(voice[v[-9:]]), voice[k]), n) for n, v in enumerate(here)
                           if time[k] - time[v[-1]] <= 45 * 60), default=(np.inf, None))
            if near > 0.12:
                here.append([k])
            elif time[here[n][-1]] < time[k]:
                here[n].append(k)
        found += [
            {"night": night, "site": site, "voice": np.median(voice[v]), "first": t["clock"][v[0]],
             "last": t["clock"][v[-1]], "way": {t["clock"][k] // 60: t["way"][k] for k in v}}
            for v in here if len(v) >= 4
        ]
    return found


def stay(found):
    """Rule 20. Returns the score, p, and a function that gives pairs alike, unlike and agreement by nights apart."""
    day, index = np.unique([v["night"] for v in found], return_inverse=True)
    voice, n = np.array([v["voice"] for v in found]), len(day)
    a, b = np.triu_indices(len(found), 1)
    a, b = a[index[a] != index[b]], b[index[a] != index[b]]
    gap, cell = apart(voice[a], voice[b]), index[a] * n + index[b]
    alike = np.bincount(cell[gap <= 0.03], minlength=n * n).reshape(n, n)
    unlike = np.bincount(cell[(gap >= 0.1) & (gap <= 0.25)], minlength=n * n).reshape(n, n)

    def agreement(day, low, high=np.inf):
        use = (np.abs(day[:, None] - day) >= low) & (np.abs(day[:, None] - day) <= high)
        x, y = alike[use].sum(), unlike[use].sum()
        return x, y, (x / 0.03) / (y / 0.15) if y else np.nan

    def score(day):
        return agreement(day, 1, 7)[2] - agreement(day, 14)[2]

    real, p = score(day), np.nan
    if not np.isnan(real):
        draws = np.array([score(rng.permutation(day)) for _ in range(DRAWS)])
        p = (1 + np.sum(draws >= real)) / (1 + np.sum(~np.isnan(draws)))
    return real, p, lambda low, high: agreement(day, low, high)


def pairs_of(found, side, across):
    """Rule 21. Pairs of visits heard at once as rows (visit, visit, together, of one night)."""
    pairs = []
    for (a, p), (b, q) in combinations(enumerate(found), 2):
        if (p["site"] != q["site"]) != across or apart(p["voice"], q["voice"]) < 0.25:
            continue
        both, one = p["way"].keys() & q["way"].keys(), p["night"] == q["night"]
        cut = max(p["last"], q["last"]) >= 27.25 * 3600 if side == "last" else min(p["first"], q["first"]) < 20.75 * 3600
        near = one and not across and all(turn(p["way"][m], q["way"][m]) < 3 for m in both)
        if both and not cut and not near:
            pairs.append((a, b, abs(p[side] - q[side]) <= 600, one))
    return np.array(pairs, int).reshape(-1, 4)


def leave(found, side="last", across=False):
    """Rule 21. Prints the score. Returns p, whether the share is above the usual, and by night (together, pairs)."""
    night, site = np.array([v["night"] for v in found]), np.array([v["site"] for v in found])
    a, b, together, one = pairs_of(found, side, across).T
    one = one == 1
    if not one.any():
        print("    no pairs of one night")
        return np.nan, True, {}
    real, draws, shuffled = together[one].mean(), np.full(DRAWS, np.nan), night.copy()
    for d in range(DRAWS):
        for group in "AB":
            shuffled[site == group] = rng.permutation(night[site == group])
        same = shuffled[a] == shuffled[b]
        if same.any():
            draws[d] = together[same].mean()
    draws = draws[~np.isnan(draws)]
    usual = draws.mean() if len(draws) else np.nan
    p = (1 + np.sum(np.abs(draws - usual) >= abs(real - usual) - 1e-12)) / (1 + len(draws))
    print(f"    one night: {together[one].sum()} of {one.sum()} pairs ({100 * real:.1f}%). Different nights: "
          f"{together[~one].sum()} of {(~one).sum()}. Mean of the draws {100 * usual:.1f}%. p = {p:.4f}")
    return p, real >= usual, {n: (sum(together[one & (night[a] == n)]), sum(one & (night[a] == n))) for n in np.unique(night[a[one]])}


def main(path):
    t = read(path)
    print(f"{len(t['time'])} trains that are no echoes, {clear(t).sum()} with a clear voice, {len(set(t['night']))} nights")
    ears, again = cases(t)

    print("\n1. Far ears (rule 15)")
    scored, (n, nights, share) = question(ears, ["voice"])
    shares("C alone", [r for r in scored if r[4] == "C"], ["voice"])
    shares("the other group", [r for r in scored if r[4] != "C"], ["voice"])
    passed = {1: "undecided"}
    if n >= 40 and nights >= 8:
        most = by_chance(t, scored)
        passed[1] = bool(share[0, 0] >= 0.8 and share[0, 1] >= 0.65 and share[0, 1] > most)

    print("\n2. Found again (rule 16)")
    _, (n, nights, share) = question(again, ["voice", "pace", "loudness"])
    passed[2] = "undecided"
    if n >= 40 and nights >= 12:
        passed[2] = bool(share[0, 0] >= 0.75 and share[0, 1] >= 0.6 and share[3, 1] > 0 and share[4, 1] > 0)

    print("\n3. Not an echo (rule 18): voice at the deeper over voice at the shallower hydrophone")
    medians, close = [], []
    for shallow, deep in map(str.split, ("A1 A2", "A3 A2", "A1 C", "A3 C", "A2 C", "B2 C", "B1 C", "B3 C")):
        both = clear(t, shallow) & clear(t, deep)
        ratio = t["voice" + deep][both] / t["voice" + shallow][both]
        medians.append(np.median(ratio) if both.any() else np.nan)
        close.append(np.mean(apart(t["voice" + deep][both], t["voice" + shallow][both]) <= 0.15) if both.any() else np.nan)
        print(f"  {shallow}-{deep:3} {both.sum():5} trains on {len(set(t['night'][both])):2} nights, median {medians[-1]:.4f}, within .15 ms {100 * close[-1]:.0f}%")
    passed[3] = "undecided" if np.isnan(medians).any() else all(0.98 <= m <= 1.02 for m in medians) and min(close) >= 0.6

    found = visits(t)
    night = np.array([v["night"] for v in found])
    count = {n: sum(night == n) for n in sorted(set(night))}
    print(f"\n4. The same males stay (rules 19 and 20): {len(found)} visits on {len(count)} nights")
    print("  visits every night: " + ", ".join(f"{date(n)} {c}" for n, c in count.items()))
    passed[4] = "undecided"
    if found:
        score, p, agreement = stay(found)
        for low, high in ((1, 1), (2, 3), (4, 7), (8, 13), (14, 20), (21, 99), (1, 7), (14, 99)):
            x, y, ratio = agreement(low, high)
            print(f"  {low:2} to {high:2} nights apart: {x} pairs alike, {y} unlike, agreement {ratio:.2f}")
        if not np.isnan(score):
            passed[4] = True if score > 0 and p <= 0.05 else "undecided"
            print(f"  score {score:+.2f}, one-sided p = {p:.4f}")
            fullest = max(count, key=count.get)
            score, p, _ = stay([v for v in found if v["night"] != fullest])
            print(f"  without the fullest night {date(fullest)}: score {score:+.2f}, p = {p:.4f}")

    print("\n5. They fall silent together (rule 21)")
    print("  ends, one group:")
    p, above, tally = leave(found)
    passed[5] = "undecided"
    if tally:
        print("  every night, together/pairs: " + ", ".join(f"{date(n)} {x}/{y}" for n, (x, y) in tally.items()))
        adds = max(tally, key=lambda n: (tally[n][0] if above else tally[n][1] - tally[n][0], tally[n][1]))
        fullest = max(tally, key=lambda n: tally[n][1])
        print(f"  without the night that adds most, {date(adds)}:")
        without = leave([v for v in found if v["night"] != adds])[0]
        print(f"  without the night with most pairs, {date(fullest)}:")
        leave([v for v in found if v["night"] != fullest])
        if max(p, without) <= 0.05:
            passed[5] = True if above else "the opposite"
    for title, side, across in (("beginnings, one group", "first", False), ("ends, across the groups", "last", True),
                                ("beginnings, across the groups", "first", True)):
        print(f"  {title}:")
        leave(found, side, across)

    print("\nPasses: " + ", ".join(f"{q}: {x}" for q, x in passed.items()))


if __name__ == "__main__":
    main(sys.argv[1])
