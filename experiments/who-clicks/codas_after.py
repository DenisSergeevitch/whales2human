"""Counted after the score of codas-plan.md, no vote. The last caller, an echo, the path of a direction, chance, all directions at once, and how far six encounters carry.

python3 -I codas_after.py TABLES FOLDER        TABLES as for codas.py, FOLDER holds codas-voices.csv
"""
import csv
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import codas  # noqa: E402
from codas import say  # noqa: E402

ECHO = 1006          # row of hawaii-codas.csv: the rhythm of row 1004, from where row 1005 came, which the table marks as a second arrival of 1004
PATH = .75           # ms
RIVALS = {"loudness": lambda a, m: abs(a["db"] - m["db"]), "tempo": lambda a, m: abs(a["tempo"] - m["tempo"]),
          "last readable caller": lambda a, m: m["t"] - a["t"], "spectrum": lambda a, m: float(np.linalg.norm(a["bands"] - m["bands"]))}


def clear_runs(tables, folder, wanted):
    """The runs with a clear spacing (rule 7), in order of time, with their reading."""
    voices = {int(r[0]): np.array(r[2:], float) for r in list(csv.reader((folder / "codas-voices.csv").open()))[1:]}
    return [c | {"v": voices[c["row"]][0], "upright": voices[c["row"]][4], "third": voices[c["row"]][5], "bands": voices[c["row"]][6:]} for c in codas.needed(codas.runs(tables, wanted))
            if c["row"] in voices and voices[c["row"]][1] >= codas.CLEAR and round(abs(voices[c["row"]][2] - voices[c["row"]][3]), 3) <= codas.AGREE]


def cases_of(ok):
    """Rule 8: own run, other run, coda."""
    three = [(own[-1], other[-1], m) for m in ok if m["coda"] for own, other in [codas.before(ok, m)] if own and other]
    return [c for c in three if round(abs(c[0]["v"] - c[1]["v"]), 3) >= codas.LEAST]


def sign(own, other, m):
    return np.sign(round(abs(other["v"] - m["v"]) - abs(own["v"] - m["v"]), 6))


def last_caller(some, m):
    """1 if the last of these runs before the coda came from its own direction, -1 if from another one."""
    own, other = codas.before(some, m)
    return 1 if own[-1]["t"] > other[-1]["t"] else -1


def speed(some, other, m, until=90):
    """The ship passes, so the direction of one place moves. How fast does the coda's own one move, ms per s? None if that cannot be told.

    The middle slope between any two runs of rule 1 that begin 5 s or more apart. They begin from 90 s before the coda to until s after it and lie within 1.5 ms of it.
    The coda is one of them, the other run is not. Three runs at least."""
    near = [c for c in some if c["enc"] == m["enc"] and -90 <= c["t"] - m["t"] <= until and abs(c["d"] - m["d"]) <= 1.5 and c["row"] != other["row"]]
    slopes = [(b["d"] - a["d"]) / (b["t"] - a["t"]) for a, b in itertools.combinations(near, 2) if b["t"] - a["t"] >= 5]
    return np.median(slopes) if len(near) >= 3 and slopes else None


def on_path(some, other, m, way=1, until=90):
    """Does the coda's own direction, followed back in time, meet the other run? way = -1 turns the movement round and shows what chance gives"""
    v = speed(some, other, m, until)
    return v is not None and abs(other["d"] - m["d"] - way * v * (other["t"] - m["t"])) <= PATH


def by_chance(cases, pool):
    """Share of right answers if each coda had the spacing of another run, ties left out."""
    got = []
    for i, j, m in cases:
        v = np.array([c["v"] for c in pool(m)])
        if len(v):
            near = np.sign(np.round(abs(v - j["v"]) - abs(v - i["v"]), 6))
            got.append((near > 0).sum() / (near != 0).sum())
    return f"{np.mean(got):.0%} ({len(got)} cases)"


def directions(ok, m):
    """The last clear run from each other direction that called in the two minutes before the coda."""
    seen = []
    for c in reversed(codas.before(ok, m)[1]):
        if all(round(abs(c["d"] - s["d"]), 3) > codas.SAME for s in seen):
            seen.append(c)
    return seen


def whole(tables, use, ok, every, cases):
    """The counts that take all cases together."""
    from scipy.stats import binomtest
    n, rng = len(cases), np.random.default_rng(4)
    right, where = np.array([sign(*c) for c in cases]), np.array([m["field"] for *_, m in cases])
    asked, clear = [m for m in use if m["coda"] and all(codas.before(use, m))], {c["row"] for c in ok}
    print(f"  codas that may give a case {len(asked)}, with a clear spacing of their own {sum(m['row'] in clear for m in asked)}")
    called = np.array([last_caller(use, m) for *_, m in cases])
    print(f"  the last caller if every call counts, readable or not: right in {say(called)}; the spacing where he is wrong {say(right[called < 0])}; he is right in {say([last_caller(use, m) for m in asked])} codas that may give a case")
    alone = binomtest(int((right > 0).sum()), int((right != 0).sum())).proportion_ci()
    print(f"  95% limits if every case stood alone: {alone.low:.0%} to {alone.high:.0%}; spacing minus " + ", ".join(
        f"{name} " + " to ".join(f"{v:+.2f}" for v in codas.limits((right - x) / 2, np.ones(n), np.arange(n), rng))
        for name, x in {**{r: np.array([np.sign(round(f(j, m) - f(i, m), 6)) for i, j, m in cases]) for r, f in RIVALS.items()}, "last caller, every call": called}.items()))
    each = [right[where == e].sum() for e in dict.fromkeys(where)]
    if len(each) > 1:
        print("  spacing minus last caller, every call, whole encounters drawn: " + " to ".join(f"{v:+.2f}" for v in codas.limits((right - called) / 2, np.ones(n), where, rng)))
        swaps = [np.dot(s, each) >= sum(each) for s in itertools.product((1, -1), repeat=len(each))]
        print(f"  own and other swapped in whole encounters: as good in {sum(swaps)} of {len(swaps)}")
    print("  by chance, the coda with the spacing of a coda of another encounter:", by_chance(cases, lambda m: [c for c in every if c["coda"] and c["field"] != m["field"]]),
          "of a run of the same encounter five minutes away or more:", by_chance(cases, lambda m: [c for c in ok if c["enc"] == m["enc"] and abs(c["t"] - m["t"]) >= 300]))
    others = [directions(ok, m) for *_, m in cases]
    best, crowd = np.array([1 if all(sign(i, j, m) > 0 for j in o) else -1 for (i, _, m), o in zip(cases, others)]), np.array([len(o) for o in others])
    heard = {(r["encounter"], r["file"]): int(r["directions"]) for r in csv.DictReader((tables / "hawaii-codas-minutes.csv").open())}
    print(f"  picked out of all directions with a clear run in the last two minutes: {say(best)}, with two or more others {say(best[crowd > 1])}; "
          f"clicks from three or more directions in that minute: {sum(heard[m['enc'], m['file']] >= 3 for *_, m in cases)} cases")
    raw = list(csv.DictReader((tables / "hawaii-codas.csv").open()))
    whales = np.array([raw[m["row"]]["whales"] or "new encounter" for *_, m in cases])
    print("  by T-1539's column `whales`: " + ", ".join(f"{g} {say(right[whales == g])}" for g in dict.fromkeys(whales)))
    age = np.array([[m["t"] - i["end"], m["t"] - j["end"]] for i, j, m in cases])
    print(f"  in the middle case the own run ended {np.median(age[:, 0]):.1f} s before the coda and the other {np.median(age[:, 1]):.1f} s; the own one less than 10 s before in {(age[:, 0] < 10).sum()}, more than 30 s in {(age[:, 0] > 30).sum()}")


def report(name, group, use):
    x, block, where = np.array([sign(*c) for c in group]), np.array([m["block"] for *_, m in group]), np.array([m["field"] for *_, m in group])
    print(f"  {name}: {say(x)}", end="")
    if len(x):
        others = {n: [np.sign(round(f(j, m) - f(i, m), 6)) for i, j, m in group] for n, f in RIVALS.items()}
        others["last caller, every call"] = [last_caller(use, m) for *_, m in group]
        print(f", {len(set(block))} blocks, p = {codas.chance(x, block, np.random.default_rng(2))[0]:.4f}; " + ", ".join(f"{e} {say(x[where == e])}" for e in dict.fromkeys(where)))
        print("    " + ", ".join(f"{n} {v.count(1)} of {len(v) - v.count(0)}" for n, v in others.items()))
        every = lambda good: say(x[[all(good(c) for c in t) for t in group]])  # noqa: E731
        unit = where if len(set(where)) > 1 else block
        low, high = codas.limits(x > 0, x != 0, unit, np.random.default_rng(1))
        ahead = ", ".join(f"{n} " + " to ".join(f"{v:+.2f}" for v in codas.limits((x - np.array(others[n])) / 2, np.ones(len(x)), unit, np.random.default_rng(1))) for n in others if "caller" in n)
        print(f"    95% limits {low:.0%} to {high:.0%}, minus {ahead}; the spacing where loudness is wrong {say(x[np.array(others['loudness']) < 0])}, all three upright {every(lambda c: c['upright'])}, all three with the third pulse {every(lambda c: c['third'] >= .9)}")
    else:
        print()


def main():
    tables, folder = Path(sys.argv[1]), Path(sys.argv[2])
    every = clear_runs(tables, folder, (*codas.TEST, "1706-58"))
    turning = {n for n, r in enumerate(csv.DictReader((tables / "hawaii-codas.csv").open())) if "turning" in r["flags"].split()}
    for title, wanted in (("TEST", codas.TEST), ("19 JULY", ("1706-58",))):
        ok, some = clear_runs(tables, folder, wanted), codas.runs(tables, wanted)
        use, cases, turned = codas.needed(some), cases_of(ok), []
        still = cases_of([c for c in ok if c["row"] not in turning])
        for m in (m for m in ok if m["coda"]):
            own, other = codas.before(ok, m)
            older = [c for c in own if other and c["t"] < other[-1]["t"]]
            if older and round(abs(older[-1]["v"] - other[-1]["v"]), 3) >= codas.LEAST:
                turned.append((older[-1], other[-1], m))
        print(title)
        rest = lambda c: c[2]["t"] - c[0]["end"]  # noqa: E731
        met = [c for c in cases if on_path(some, *c[1:])]
        doubt = [c for c in cases if c[1]["row"] == ECHO or c in met]
        groups = {"as scored": cases, **({f"without row {ECHO}, an echo": cases_of([c for c in ok if c["row"] != ECHO])} if title == "TEST" else {}),
                  "the other run lies on the path of the coda's own direction": met, "that or the echo": doubt, "neither": [c for c in cases if c not in doubt],
                  f"without runs in minutes in which the line of hydrophones turns, {sum(c[2]['row'] in turning for c in cases)} of the scored codas are": still,
                  "neither, and without those minutes": [c for c in still if c[1]["row"] != ECHO and not on_path(some, *c[1:])],
                  "the other run began more than 60 s before the coda, so it is always the older one": [c for c in cases if c[2]["t"] - c[1]["t"] > codas.OWN],
                  "the two directions lie 2 ms or more apart": [c for c in cases if abs(c[1]["d"] - c[2]["d"]) >= 2],
                  "it began at most 60 s before": [c for c in cases if c[2]["t"] - c[1]["t"] <= codas.OWN], "the other whale always called last (own: the last clear run that began before the other's)": turned,
                  "own whale called last": [c for c in cases if c[0]["t"] > c[1]["t"]], "other whale called last": [c for c in cases if c[0]["t"] < c[1]["t"]],
                  **{f"own run ended {s} s or more before the coda": [c for c in cases if rest(c) >= s] for s in (1, 2, 5, 10)}}
        for n, g in groups.items():
            report(n, g, use)
        away, spacings = np.array([abs(j["d"] - m["d"]) for _, j, m in cases]), np.array([[k * c["v"] for c in t for k in (1, 2, 3, 4)] for t in cases])
        slip, rng = lambda d: (abs(d[:, None] - spacings) <= .2).any(1), np.random.default_rng(3)  # noqa: E731
        right, usual = np.array([sign(*c) for c in cases]), np.mean([slip(rng.permutation(away)).sum() for _ in range(2000)])
        print(f"  one whale a pulse off? The two directions, {np.median(away):.1f} ms apart in the middle case, lie one to four whole spacings apart (within .2 ms) in {slip(away).sum()} of {len(cases)}, {usual:.1f} with the distances mixed; right in the others {say(right[~slip(away)])}")
        fast, close, early = [abs(speed(some, *c[1:])) * 60 for c in met], [c for c in cases if abs(c[1]["d"] - c[2]["d"]) <= 2.2], [c for c in cases if on_path(some, *c[1:], until=0)]
        print(f"  on the path: codas {[m['row'] for *_, m in met]}, the direction moves by {min(fast):.1f} to {max(fast):.1f} ms a minute; with the movement turned round {sum(on_path(some, *c[1:], -1) for c in cases)} of {len(cases)}; "
              f"where the other run lies within 2.2 ms of the coda {sum(c in met for c in close)} of {len(close)}; too few runs to tell for codas {[m['row'] for _, j, m in cases if speed(some, j, m) is None]}")
        rest = [c for c in cases if c not in early and c[1]["row"] != ECHO]
        print(f"    with runs up to the coda only: {len(early)}, turned round {sum(on_path(some, *c[1:], -1, 0) for c in cases)}; without these and the echo {say([sign(*c) for c in rest])}, last readable caller {sum(c[0]['t'] > c[1]['t'] for c in rest)}")
        agree = [c for c in cases if (sign(*c) > 0) == (c[0]["t"] > c[1]["t"])]
        print(f"  spacing and the last caller name the same whale in {len(agree)} of {len(cases)} cases: right in {say([sign(*c) for c in agree])}")
        if title == "TEST":
            print("  each wrong case: encounter, UTC, spacing of the coda, own run (seconds before), other run (seconds before)")
            for i, j, m in (c for c in cases if sign(*c) <= 0):
                clock = f"{int(m['t'] // 3600) % 24:02d}:{int(m['t'] // 60) % 60:02d}:{int(m['t'] % 60):02d}"
                print(f"    {m['field']} {m['enc']} {clock}  {m['v']:.2f}  {i['v']:.2f} ({m['t'] - i['end']:.0f})  {j['v']:.2f} ({m['t'] - j['end']:.0f})")
        whole(tables, use, ok, every, cases)
        print("  pairs of clear runs, both spacings within .1 ms, by the time between them")
        for a, b in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 60), (60, 120), (120, 300)):
            got = {"one": [], "two": []}
            for k, m in enumerate(ok):
                for c in ok[:k]:
                    if c["enc"] == m["enc"] and a <= m["t"] - c["end"] < b:
                        turn = round(abs(c["d"] - m["d"]), 3)
                        if turn <= codas.SAME or turn >= codas.APART:
                            got["one" if turn <= codas.SAME else "two"].append(1 if round(abs(c["v"] - m["v"]), 3) <= .1 else -1)
            print(f"    {a} to {b} s: from one direction {say(got['one'])}, from two {say(got['two'])}")


if __name__ == "__main__":
    main()
