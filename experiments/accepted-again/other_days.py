"""After #2986, no vote: parts 1 and 2 again without the days marked `other` there (dolphins or pilot whales, probably).

    python other_days.py CLICK_DIR          (from this folder; CLICK_DIR as for course/score.py, recorder AMAR705)

The list is ../whale-minutes/days.csv of #2986 by @lemonleks. Part 1 is the main sample of course/score.py with the
verdicts of the plan. Part 2 is tilt.py, with the published and with the corrected tracks of AMAR384.
"""
import csv, sys
from pathlib import Path
import numpy as np
import tilt
sys.path.insert(0, "course")
import score

LIST = Path(__file__).resolve().parents[1] / "whale-minutes" / "days.csv"


def marked():
    """{(recorder, date): kind}, the recorder by its last number, as in AMAR705."""
    return {(r["recorder"].split("-")[-1], r["day"]): r["kind"] for r in csv.DictReader(LIST.open())}


def without(t, kinds):
    key = [(r.split(".")[0].removeprefix("AMAR"), d[-8:]) for r, d in zip(t["recording"], t["station_day"])]
    other = np.array([kinds.get(k) == "other" for k in key])
    days = sorted({k for k, o in zip(key, other) if o})
    print(f"  {other.sum()} of {len(other)} whales left out, on {len(days)} days:", ", ".join(f"AMAR{a} {d}" for a, d in days))
    print(f"  {sum(k not in kinds for k in key)} whales on days the list does not hold")
    return tilt.again.take(t, np.flatnonzero(~other))


def days_of(t):
    return np.array([r.split(".")[0].removeprefix("AMAR") + " " + d[-8:] for r, d in zip(t["recording"], t["station_day"])])


def by_chance(t, kinds, draws=1000):
    """How much of the depth gain is left when as many days of the same recorders, drawn by lot, are left out instead."""
    again, rng, left = tilt.again, np.random.default_rng(1), []
    names = {n: days_of(t[n]) for n in t}
    for _ in range(draws):
        kept = {}
        for n, day in names.items():
            gone = []
            for number in sorted({d[:3] for d in day}):
                own = np.unique(day[np.char.startswith(day, number)])
                gone += list(rng.choice(own, sum(kinds.get(tuple(d.split())) == "other" for d in own), replace=False))
            kept[n] = again.take(t[n], np.flatnonzero(~np.isin(day, gone)))
        sides = [again.Side(kept[n], "depth") for n in ("development", "test")]
        r = again.steps(*sides, *(kept[n]["depth"][s.rows][:, None] for n, s in zip(("development", "test"), sides)))
        g0, g2 = (float(again.gain(r[k]["error"], r[k]["square"])[0]) for k in ("G0", "G2"))
        left.append(g2 / g0)
    low, middle, high = np.percentile(left, [2.5, 50, 97.5])
    print(f"  depth, as many days of the same recorders left out by lot, {draws} times: {middle:.1%} of the gain left ({low:.1%} to {high:.1%}), at least half in {np.mean(np.array(left) >= .5):.0%}")


if __name__ == "__main__":
    kinds = marked()
    for name in ("BLE2019-705", "BLE2017-501", "BLE2018-508"):
        found = [r["kind"] for r in csv.DictReader(LIST.open()) if r["recorder"] == name]
        print(f"{name} in the list:", ", ".join(f"{found.count(kind)} days {kind or 'left open'}" for kind in ("sperm", "other", "")))
    dates = {p.name.split(".")[1][:8] for p in Path(sys.argv[1]).glob("AMAR705.*.npz")}
    keep = {d for d in dates if kinds.get(("705", d)) != "other"}
    print("\nPART 1, AMAR705 without", ", ".join(sorted(dates - keep)))
    score.report(score.sample(sys.argv[1], ["course/geometry-amar705.json"], ["AMAR705"], keep))
    for corrected in (False, True):
        print(f"\nPART 2, WEIGHTS LEARNED FROM {'THE CORRECTED TRACKS (#2968)' if corrected else 'THE PUBLISHED TRACKS'}")
        t = tilt.tables(corrected)
        tilt.forecast({n: without(t[n], kinds) for n in t})
        by_chance(t, kinds)
