"""Chosen after the score, for the reviews by @siriusfreak and @DenisSergeevitch. score.py's functions, unchanged.

python3 -I experiments/one-echo/after_review.py          the two planned seasons
python3 -I experiments/one-echo/after_review.py DIR      also 2018-2019, from the two files that third_season.py reads
"""
import collections, contextlib, importlib.util, io, math, os, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def module(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    return m


S = module("score")
HEAVY = ("ble20200615", "ble20180910")


def reach(r, most=4.0):
    """widest bearing in degrees at which one of the two could lend the other its echo: `cand` in lander.py takes an echo within
    `most` degrees of the click across the line of sight, at the mean height of the two"""
    h, out = S.LANDER[r["site"]], []
    for i in (0, 1):                                                   # the click of i, the echo of the other
        (d, D), (f, F) = (r["deep"][i], r["deep"][1 - i]), (r["far"][i], r["far"][1 - i])
        path = -F + math.sqrt(F * F + 4 * h * max(D, 0))
        click, echo = math.asin(max(-1, min(1, (h - d) / f))), math.asin(min(1, (h + D) / (F + path)))
        out.append(most / math.cos((click + echo) / 2))
    return max(out)


def same_day(rows, least):
    """the same pairs against whale-minutes of the same day but other recordings, range within 10%"""
    pool, level = collections.defaultdict(list), {}
    for season, (minutes, _) in S.SEASONS.items():
        by = collections.defaultdict(list)
        for q in S.table(minutes):
            pool[q["station_day"]].append((q["recording"], float(q["depth"]), float(q["range"])))
            by[q["station_day"][:3]].append(float(q["depth"]))
        level.update({(season, s): (st.mean(v), st.pstdev(v)) for s, v in by.items()})
    out = []
    for r in rows:
        mean, sd = level[r["season"], r["site"]]
        z = [[(d - mean) / sd for rec, d, f in pool[r["day"]] if rec != r["rec"] and abs(f - far) <= S.NEAR_RANGE * far] for far in r["far"]]
        if min(map(len, z)) >= least:
            out.append((r, dict(r, chance=st.mean(z[0]) * st.mean(z[1]))))
    return [a for a, _ in out], [b for _, b in out]


def main(rows, label):
    wide = [r for r in rows if r["angle"] >= 20]
    print(f"== {label}")
    for most in (4.0, 4.3, 5.0):
        can = [r for r in rows if r["angle"] < reach(r, most)]
        print(f"an echo within {most} degrees could be borrowed in {len(can)} of {len(rows)} pair-minutes, at most {max(r['angle'] for r in can):.1f} degrees apart, "
              f"{sum(r['angle'] >= 20 for r in can)} of them at 20 and more; all others: E {S.E([r for r in rows if r['angle'] >= reach(r, most)]):+.3f}, all {S.E(rows):+.3f}")
    total = sum(r["real"] - r["chance"] for r in wide)
    for day in HEAVY:
        q = [r for r in wide if r["day"] == day]
        print(f"{day}: {len(q)} of {len(wide)} pair-minutes at 20 degrees and more, E {S.E(q):+.2f}, {sum(r['real'] - r['chance'] for r in q) / total:.0%} of the sum")
    S.show("20 degrees and more", wide)
    S.show("  without both", [r for r in wide if r["day"] not in HEAVY])
    for least in (20, 5):
        a, b = same_day(wide, least)
        print(f"strangers of the same day, other recordings, at least {least} whale-minutes each:")
        S.show("  the same pairs against other days", a)
        S.show("  against the same day", b)


main(S.load(), "2017-2018 and 2019-2020")
if len(sys.argv) > 1:
    T = module("third_season")                                         # checks both files and adds the season to its own copy of score.py
    S.table, S.SEASONS = T.S.table, T.S.SEASONS
    main(S.load(), "all three seasons")
