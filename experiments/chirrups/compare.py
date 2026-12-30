"""Are the quick rows of T-3250 what old papers call chirrups? The counts for the page. We had looked at the rows before we wrote this, so nothing here is a planned test.

python3 compare.py CLALL.txt S01.csv S02.csv > compare.txt

CLALL.txt is clall.txt of S429C, S01.csv is sperm-whale-dialogues.csv, S02.csv is pacific_coda_data.csv. The tables of T-3250 lie in ../own-clicks. Needs NumPy.
Other questions about the ends of the longer rows of T-3250 wait for a planned test. So the last eight gaps of its rows of 17 clicks and more, the last seven of those of 16, and all that says how they end, are dropped here as soon as a line is read."""
import csv
import importlib.util
import pathlib
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "own-clicks")]
import closing                                                       # noqa: E402  W01
import words                                                         # noqa: E402  its rules in T-3250

DOLPHIN, UNREAD = -7, 8                                              # dB, the colour above which T-3250 leaves a row out; gaps that we do not read
LONG, EVEN = 36, 1.15                                                # clicks of a long row; its pace changes by less than this factor
CLASSES = (11, 16, 21, 31, 10 ** 6)                                  # clicks, the classes of Weilgart 1990, Table 2, p. 38, but for the one below 11
GALAPAGOS = 75, 46, 39, 24                                           # her creaks in these classes


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cover, theirs = module("cover", HERE.parent / "day-intervals" / "cover.py"), module("rows", HERE.parent / "hunting-rows" / "rows.py")


def heard():
    """the rows of T-3250: sea, encounter, clicks, gaps in ms without the last eight, where and when"""
    for name in ("calls-1.csv", "calls-2.csv"):
        for r in csv.DictReader(open(HERE.parent / "own-clicks" / name)):
            if float(r["colour"] or "nan") <= DOLPHIN:
                g = np.array(r["gaps_ms"].replace(";", " ").split(), float)
                yield dict(sea=r["sea"], unit=r["encounter"], n=int(r["clicks"]), g=g[:max(8, len(g) - UNREAD)], place=(r["deployment"], r["file"], int(float(r["start"]) // 240)), start=float(r["start"]))


def hunts(path):
    """the hunting rows of T-3316, chosen by its own program"""
    for tag, g, depth in theirs.tagged(path):
        if depth >= 100 and tag not in theirs.SHORT and theirs.opening(g) is not None:
            yield dict(unit=tag, n=len(g) + 1, g=np.asarray(g)[:max(8, len(g) - UNREAD)])


def share(rows, yes):
    """how many of the rows, with the 95% range from whole encounters or tags drawn anew, wider for few or uneven ones (T-2716)"""
    n = defaultdict(lambda: [0, 0])
    for r in rows:
        n[r["unit"]][0] += bool(yes(r))
        n[r["unit"]][1] += 1
    u = np.array(list(n.values()), float)
    pick = np.random.default_rng(1).integers(len(u), size=(20000, len(u)))
    x, many = u[:, 0].sum() / u[:, 1].sum(), u[pick, 0].sum(1) / u[pick, 1].sum(1)
    wide = float(cover.factor(np.sort(u[:, 1])[::-1]))
    low, high = (x + wide * (np.quantile(many, q) - x) for q in (.025, .975))
    return f"{u[:, 0].sum():.0f} of {len(rows)}, {x:.0%} ({max(0, low):.0%} to {min(1, high):.0%}), {len(u)} units. Every unit alike {np.mean(u[:, 0] / u[:, 1]):.0%}"


def alike(rows, yes):
    """the same share with every encounter or tag counted once"""
    n = defaultdict(list)
    for r in rows:
        n[r["unit"]].append(yes(r))
    u = np.array([np.mean(v) for v in n.values()])
    many = u[np.random.default_rng(1).integers(len(u), size=(20000, len(u)))].mean(1)
    wide = float(cover.factor(np.ones(len(u))))
    low, high = (u.mean() + wide * (np.quantile(many, q) - u.mean()) for q in (.025, .975))
    return f"{u.mean():.0%} ({max(0, low):.0%} to {min(1, high):.0%})"


pace = lambda r: float(np.median(r["g"][2:8]))                       # ms, gaps 3 to 8
turn = lambda r: float(np.median(r["g"][-6:])) / pace(r)             # the pace in the last six gaps that we look at, by that
even = lambda r: 1 / EVEN <= turn(r) <= EVEN


def steady(r):
    """The pace at four places, from gaps 3 to 8 to the last six that we read, with even steps between them, as @vivogf asked: all within the same factor of the first"""
    at = [int(2 + i * (len(r["g"]) - 8) / 3) for i in range(4)]
    p = np.array([np.median(r["g"][a:a + 6]) for a in at]) / pace(r)
    return bool((p >= 1 / EVEN).all() and (p <= EVEN).all())


def wander(g):
    m = [np.median(g[i:i + 7]) for i in range(len(g) - 6)]
    return max(m) / min(m)


def paired(g):
    turns, odd, other = np.sign(np.diff(g)), np.median(g[::2]), np.median(g[1::2])
    return bool(np.mean(turns[1:] * turns[:-1] < 0) >= .75 and max(odd, other) >= EVEN * min(odd, other))


def main(clall, s01, s02):
    R = list(heard())
    seas = {"Gulf of Mexico": [r for r in R if r["sea"] == "gulf"], "Pacific Islands": [r for r in R if r["sea"] == "pacific"]}
    calls = [dict(unit=str(day), n=len(g) + 1, g=1e3 * np.array(g)) for day, g, _ in closing.calls("dominica", pathlib.Path(s01))]
    sets = {**seas, "calls off Dominica (S01)": calls, "hunting rows of tagged whales (S429C)": list(hunts(clall))}

    print("1. HOW LONG ARE THE ROWS? All rows pass the opening of W01: at least nine clicks, the first six gaps 30 to 60 ms in the middle")
    for name, q in sets.items():
        n, d = np.array([r["n"] for r in q]), np.array([(r["n"] - 1) * np.median(r["g"]) / 1e3 for r in q])
        print(f"   {name}: {len(q)} rows, {n.mean():.1f} clicks on average, the middle row {np.median(n):.0f}, eight of ten rows {np.quantile(n, .1):.0f} to {np.quantile(n, .9):.0f}. Gaps {np.mean([np.median(r['g']) for r in q]):.0f} ms on average. Length about {d.mean():.2f} s (clicks times gap)")
    show = lambda v: ", ".join(f"{a} to {b - 1} clicks {x / sum(v):.0%}" if b < 10 ** 5 else f"{a} and more {x / sum(v):.0%}" for a, b, x in zip(CLASSES, CLASSES[1:], v))
    print(f"\n   Rows of 11 clicks and more, in the classes of Weilgart 1990\n   short creaks off the Galapagos, 1985 and 1987 (Table 2): {show(GALAPAGOS)}, of {sum(GALAPAGOS)}")
    for name, q in sets.items():
        v = [sum(a <= r["n"] < b for r in q) for a, b in zip(CLASSES, CLASSES[1:])]
        print(f"   {name}: {show(v)}, of {sum(v)}, {np.mean([r['n'] for r in q if r['n'] >= 11]):.1f} clicks on average. Away from her shares by {50 * sum(abs(x / sum(v) - y / sum(GALAPAGOS)) for x, y in zip(v, GALAPAGOS)):.0f} of 100 rows")
    days = Counter(r["unit"] for r in calls if r["n"] >= 11)
    (day, many), rest = days.most_common(1)[0], [r["n"] for r in calls if r["n"] >= 11 and r["unit"] != days.most_common(1)[0][0]]
    print(f"   {many} of these calls off Dominica come from {day}. Of the others {np.mean([16 <= n < 21 for n in rest]):.0%} have 16 to 20 clicks")
    laid = [r for r in csv.DictReader(open(HERE.parent / "hunts-in-sound" / "rows.csv")) if r["kind"] == "hunts" and r["clicks_read"]]
    print("\n   Rows of 26 clicks and more: " + ", ".join(f"{name} {np.mean([r['n'] > 25 for r in q]):.0%}" for name, q in sets.items() if q is not calls))
    print(f"   The hunting rows that T-4390 laid into the sound of the Gulf and that were read as rows that count, {len(laid)}: {np.mean([r['clicks'] == '26 and more' for r in laid]):.0%} as laid, {np.mean([r['clicks_read'] == '26 and more' for r in laid]):.0%} as the program read them")

    print(f"\n2. DO THEY KEEP THEIR PACE? Without the last {UNREAD} gaps. The pace of the last six gaps before them beside that of gaps 3 to 8. Even: it changes by less than a factor of {EVEN}")
    for low, high in ((LONG, 10 ** 6), (26, 10 ** 6), (26, 35), (LONG, 60), (61, 10 ** 6)):
        for name, q in sets.items():
            q = [r for r in q if low <= r["n"] <= high]
            if len(q) > 19 and not name.startswith("calls"):
                t = np.array([turn(r) for r in q])
                print(f"   rows of {low} clicks and more, {name}: " if high > 10 ** 5 else f"   rows of {low} to {high} clicks, {name}: ", end="")
                print(f"even {share(q, even)}. Quicker {np.mean(t < 1 / EVEN):.0%}, slower {np.mean(t > EVEN):.0%}")
    big = max({r["unit"] for r in seas["Pacific Islands"]}, key=lambda e: sum(r["unit"] == e and r["n"] >= LONG for r in seas["Pacific Islands"]))
    q = [r for r in seas["Pacific Islands"] if r["n"] >= LONG]
    print(f"   Pacific Islands without encounter {big}, {sum(r['unit'] == big for r in q)} rows, {np.mean([even(r) for r in q if r['unit'] == big]):.0%} of them even: {share([r for r in q if r['unit'] != big], even)}")
    print("\n   THE PACE AT FOUR PLACES, all within that factor of the first. Counted after the review of @vivogf")
    for low, high in ((LONG, 60), (61, 120), (61, 10 ** 6)):
        for name in ("Gulf of Mexico", "Pacific Islands", "hunting rows of tagged whales (S429C)"):
            q = [r for r in sets[name] if low <= r["n"] <= high]
            print((f"   four places, rows of {low} clicks and more, {name}: " if high > 10 ** 5 else f"   four places, rows of {low} to {high} clicks, {name}: ") + f"{sum(map(steady, q))} of {len(q)}, {np.mean([steady(r) for r in q]):.0%}, the middle row with {np.median([r['n'] for r in q]):.0f} clicks. Every unit alike {alike(q, steady)}, {len({r['unit'] for r in q})} units")
    q = [r for r in seas["Gulf of Mexico"] if r["n"] >= LONG]
    big = Counter(r["unit"] for r in q).most_common(1)[0]
    print(f"   Of the {len(q)} rows of {LONG} clicks and more in the Gulf {sum(map(steady, q))} have about one pace at four places. Encounter {big[0]} has {big[1]} of the rows and {sum(steady(r) for r in q if r['unit'] == big[0])} of these")
    print("\n   VERY LONG ROWS. How many rows of 61 clicks and more are there beside those of 36 to 60?")
    for name in ("Gulf of Mexico", "Pacific Islands", "hunting rows of tagged whales (S429C)"):
        q = [r["n"] for r in sets[name] if r["n"] >= LONG]
        print(f"   {name}: {sum(n > 60 for n in q)} and {sum(n <= 60 for n in q)}")
    h, few = [r for r in sets["hunting rows of tagged whales (S429C)"] if r["n"] >= LONG], sum(r["n"] > 60 for r in seas["Gulf of Mexico"])
    part = np.mean([r["n"] <= 60 for r in h])
    print(f"   If all {few} of the Gulf were hunts as long as those on the tags, {few * part / (1 - part):.0f} of the others would be, too, together {few / (1 - part) / sum(r['n'] >= LONG for r in seas['Gulf of Mexico']):.0%} of all rows of {LONG} clicks and more. Among the hunting rows {share(h, lambda r: r['n'] <= 60)} have 36 to 60 clicks")
    print("\n   How much does the pace wander within a row? The widest by the narrowest middle one of seven gaps in a row. And do the gaps go short, long, short, long? Three of four steps or more turn round, and the odd and the even gaps differ by a factor of 1.15 or more")
    rng = np.random.default_rng(1)
    for name, high in [(name, high) for high in (60, 10 ** 6) for name in ("Gulf of Mexico", "Pacific Islands", "hunting rows of tagged whales (S429C)")]:
        q = [r for r in sets[name] if LONG <= r["n"] <= high]
        pairs, mixed = np.array([paired(r["g"]) for r in q]), sum(paired(rng.permutation(r["g"])) for r in q)
        print(f"   {name}, rows of {LONG} " + ("clicks and more" if high > 60 else "to 60 clicks") + f": {np.median([wander(r['g']) for r in q]):.2f} in the middle row of {len(q)}. Short, long, short, long: {pairs.sum()}, with the gaps of each row shuffled {mixed}. Without these rows {np.mean([even(r) for r, x in zip(q, pairs) if not x]):.0%} are even")
    print("\n   The gap at a click, by the pace at the start, the middle one of rows of more than 100 clicks")
    at = 10, 20, 30, 45, 60, 90
    for name in ("Gulf of Mexico", "hunting rows of tagged whales (S429C)"):
        q = [r for r in sets[name] if r["n"] > 100]
        print(f"   {name}, {len(q)} rows: " + ", ".join(f"{k}: {np.median([np.median(r['g'][k - 1:k + 2]) / pace(r) for r in q]):.2f}" for k in at))

    print("\n3. THE CALLS OF W01 OFF DOMINICA, 17 clicks and more, ms, the middle one of the rows")
    q = [r["g"] for r in calls if r["n"] >= 17]
    print(f"   {len(q)} calls, from the first gap on: " + " ".join(f"{np.median([g[k] for g in q]):.0f}" for k in range(9)) + " and at the end: " + " ".join(f"{np.median([g[-k] for g in q]):.0f}" for k in range(8, 0, -1)))
    for name, q in seas.items():
        q = [r["g"] for r in q if r["n"] >= 26]
        print(f"   {name}, {len(q)} rows of 26 clicks and more, from the first gap on: " + " ".join(f"{np.median([g[k] for g in q]):.0f}" for k in range(16)))

    print("\n4. HOW DO THEY FOLLOW EACH OTHER? The end of a row is put at its last click if the unread gaps were as wide as the others. This is an estimate")
    for name, q in seas.items():
        places = defaultdict(list)
        for r in q:
            places[r["place"]].append(r)
        pairs = [(a, b) for v in places.values() for v in [sorted(v, key=lambda r: r["start"])] for a, b in zip(v, v[1:])]
        w = np.array([b["start"] - a["start"] - (a["n"] - 1) * float(np.median(a["g"])) / 1e3 for a, b in pairs])
        sure = sum(1e3 * (b["start"] - a["start"]) < a["g"].sum() - .05 * len(a["g"]) - .1 for a, b in pairs)
        print(f"   {name}: {len(places)} stretches of four minutes with rows, up to {max(map(len, places.values()))} rows in one. To the next row {np.median(w[w > 0]):.1f} s in the middle. By this estimate {sum(w < 0)} of {len(pairs)} rows, {np.mean(w < 0):.0%}, begin before the one before them is over. For {sure} it is sure from the gaps that we read")
    print("\n5. DO LONGER ROWS RUN QUICKER? Rank correlation of clicks and gap. Weilgart 1990, p. 86: r = -0.30")
    rank = lambda v: np.argsort(np.argsort(v))
    for name, q in sets.items():
        print(f"   {name}: {np.corrcoef(rank([r['n'] for r in q]), rank([np.median(r['g']) for r in q]))[0, 1]:+.2f}")
    print("\n6. THE FIRST GAP by the pace at the start, the middle row. Weilgart 1990, p. 86, saw the widest gaps at the beginning and at the end")
    for name, q in sets.items():
        print(f"   {name}: {np.median([r['g'][0] / pace(r) for r in q]):.2f}. Wider than the pace in {np.mean([r['g'][0] > pace(r) for r in q]):.0%}")

    print("\n7. CODAS OF THE SAME SEASONS. The later table of Pacific codas (S02) holds codas off the Galapagos from the two field seasons of Weilgart 1990")
    T = [r for r in csv.DictReader(open(s02, encoding="utf-8-sig")) if r["loc"] == "GAL" and r["year"] in ("1985", "1987")]
    g = [[x for x in (float(r[f"ICI{i}"] or 0) for i in range(1, 31)) if x > 0] for r in T]
    long = [v for v in g if len(v) >= 8]
    print(f"   {len(T)} codas, {len(long)} of them of nine clicks and more, {sum(closing.opening(v) is not None for v in long)} pass the opening of W01")
    nine = [r for r in R if r["sea"] == "gulf" and r["n"] == 9]
    print(f"   Codas of nine clicks last {np.mean([sum(v) for v in g if len(v) == 8]):.2f} s on average there, {sum(len(v) == 8 for v in g)} of them (1.70 s in Weilgart 1990, Table 2), the {len(nine)} rows of nine clicks in the Gulf {np.mean([r['g'].sum() for r in nine]) / 1e3:.2f} s")


if __name__ == "__main__":
    main(*sys.argv[1:])
