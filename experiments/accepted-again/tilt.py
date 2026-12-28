"""After #2968, no vote: the forecast of part 2 again, its weights learned from the corrected tracks of AMAR384.

    python tilt.py          (from this folder; needs ../lander-moved/tables/development-whales.csv of #2968)

AMAR384 tilted in autumn 2019, twice. It is in the learning table only (2018-2019), so only the weights can change; the
whales that are foretold (2017-2018 and 2019-2020) are the same rows as before. Same arithmetic as hour/again.py.
"""
from pathlib import Path
import numpy as np
from widen import again, grouped, show

NEW = Path(__file__).resolve().parents[1] / "lander-moved" / "tables"
NEW_SUM = "f64d631a2ef64fd1477257272aa0480a814972b9f8f833e817a42ab45cc5c32c"


def tables(corrected):
    old, sums = again.TABLES, dict(again.SUMS)
    test = again.load("test")
    if corrected:
        again.TABLES, again.SUMS["development"] = NEW, NEW_SUM
    learn = again.load("development")
    again.TABLES, again.SUMS = old, sums
    return {"development": learn, "test": test}


def vote(t, m):
    """The verdict of the plan and its amendment, the same calls as in again.score, and how sure "at least half" is, as in half.py."""
    names, found = ("development", "test"), []
    for options in ({}, {"centre": "velocity"}) if m == "course" else ({},):
        sides = [again.Side(t[n], m, **options) for n in names]
        values = [t[n][m][s.rows][:, None] for n, s in zip(names, sides)]
        r = again.steps(*sides, *values)
        week = np.asarray(sides[1].t["week"])[sides[1].scored]
        g0, g2 = (float(again.gain(r[k]["error"], r[k]["square"])[0]) for k in ("G0", "G2"))
        low, high = again.interval(r["G2"]["error"], r["G2"]["square"], week)
        p = again.wrong_day_p(*sides, *values, again.stand_ins(*sides), r["a"], 2000)[0][0]
        found.append(again.repaired(g0, g2, float(low[0]), float(high[0]), p))
        if not options:
            number = np.unique(week, return_inverse=True)[1]
            n = number.max() + 1
            w = np.random.default_rng(1).multinomial(n, np.full(n, 1 / n), size=10000)
            a, b = (1 - (w @ np.bincount(number, r[k]["error"][:, 0], n)) / (w @ np.bincount(number, r[k]["square"][:, 0], n)) for k in ("G0", "G2"))
            print(f"    {g2 / g0:.1%} of the gain left, at least half in {(b >= a / 2).mean():.0%} of redraws of weeks; against wrong days p {p:.4f}")
    print(f"    VERDICT {min(found, key=again.ORDER.index).upper()}")


def forecast(t):
    """Every measure, with all earlier whales and with only those too far away to be the same one."""
    for far in (False, True):
        for m in again.MEASURES:
            sides = [again.Side(t[n], m, far) for n in ("development", "test")]
            r = again.steps(*sides, *(t[n][m][s.rows][:, None] for n, s in zip(("development", "test"), sides)))
            week = np.asarray(sides[1].t["week"])[sides[1].scored]
            gains = {k: float(again.gain(r[k]["error"], r[k]["square"])[0]) for k in ("G0", "G1", "G2")}
            print(f"{m}{', only whales too far to be the same' if far else ''}: weight {r['G0']['w'][0]:.2f}, {sides[0].scored.sum()} whales learned from; "
                  f"published opponent {gains['G0']:.1%}, harder opponent {gains['G2']:.1%}, {gains['G2'] / gains['G0']:.0%} of the gain left")
            print(f"    with each stay's own average alone {gains['G1']:.1%}; weight of the hour {float(np.ravel(r['a'])[0]):.2f}")
            low, high = again.interval(r["G2"]["error"], r["G2"]["square"], week)
            print(f"    as in again.py, weeks drawn: harder opponent {gains['G2']:.1%} ({low[0]:.1%} to {high[0]:.1%})")
            show("    by widen.py", *grouped(week, (r["G2"]["square"] - r["G2"]["error"])[:, 0], r["G2"]["square"][:, 0]))
            if not far and m != "vertical_speed":
                vote(t, m)


if __name__ == "__main__":
    for corrected in (False, True):
        t = tables(corrected)
        print(f"\nWEIGHTS LEARNED FROM {'THE CORRECTED TRACKS (#2968)' if corrected else 'THE PUBLISHED TRACKS'}: "
              f"{len(t['development']['hour'])} whales, {sum('AMAR384' in r for r in t['development']['recording'])} of them on AMAR384")
        forecast(t)
