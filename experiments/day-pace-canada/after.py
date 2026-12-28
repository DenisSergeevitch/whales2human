"""After the score, so exploratory: how near the edge is the answer, and do the six stations agree? python3 after.py TABLES"""

import collections
import concurrent.futures
import gzip
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_pace as p
import daylight

DEALS = 5000
SEEDS = 200
LOCAL = (2.5, 3, 3.5, 4)  # hours by which names in local time would be behind world time
CONFIRMED = ("stn14", "stn15", "stn19")  # by dolphins or by shared shots, see clock.py
SLOW = np.log(0.65)


def by_text(path):
    """The logarithm of the middle interval, as the plan says. The score took the middle of the logarithms."""
    out = {}
    with gzip.open(path, "rt") as lines:
        for r in map(json.loads, lines):
            whale = [q for q in r.get("pieces") or [] if q]
            if len(whale) >= p.MINUTES:
                out[p.when(r["file"])] = np.log(np.median(np.exp(np.concatenate([p.steady(np.array(q["tc"])) for q in whale]))))
    return out


def percent(r):
    return f"{100 * np.expm1(r[0]):+5.1f}% ({100 * np.expm1(r[1][0]):+.1f} to {100 * np.expm1(r[1][1]):+.1f})"


def line(name, r):
    print(f"{name:42s} {percent(r)}, {r[2]} by day, {r[3]} in the evening, {r[4]} weeks")


def room(r, c):
    """How far the lower end is from the line of 5%. Below 0 it is "not clear"."""
    return r[1][0] + min(0, p.CROWD * c[1][0]) - p.MARGIN[1] - p.EDGE


def readings(a, y):
    """The planned readings that keep all six stations."""
    week, calendar, m = p.week(a), (a["t"] // 168).astype(int), p.sides(a)[0] | p.sides(a)[1]
    fullest = lambda w: w != collections.Counter(w[m]).most_common(1)[0][0]
    yield "every day once", daylight.contrast(a, y, once=True)
    yield "without intervals of 1.4 s or more", daylight.contrast(a, y, a["pace"] < np.log(1.4))
    yield "without the fullest week", daylight.contrast(a, y, fullest(week))
    yield "without the fullest calendar week", daylight.contrast(a, y, fullest(calendar))
    yield "calendar weeks drawn", daylight.contrast({**a, "unit": np.full(len(week), "all")}, y)
    yield "only intervals below 0.8 s", daylight.contrast(a, y, a["pace"] < np.log(0.8))


def edge(d, folder):
    a, c, b = p.part(d, np.isfinite(d["pace"]) & d["calm"]), p.part(d, np.isfinite(d["company"])), p.part(d, np.isfinite(d["pace"]) & d["free"])
    y, second, quick = daylight.usual(a), daylight.usual(c, c["company"]), a["pace"] < np.log(1.4)
    score = lambda y, seed=0: (daylight.contrast(a, y, seed=seed), daylight.contrast(c, second, seed=seed), daylight.contrast(a, y, quick, seed=seed))
    r, m, slow = score(y)
    print("How near the edge")
    print(f"as scored: {r[0]:+.6f} ({r[1][0]:+.6f} to {r[1][1]:+.6f}), {p.answer(r, m, slow)}, room {room(r, m):.5f}, without the correction for company {room(r, (0, (0, 0))):.5f}")
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        text = {k: v for part in pool.map(by_text, sorted(pathlib.Path(folder).glob("*/*part-*.jsonl.gz"))) for k, v in part.items()}
    own = daylight.usual(dict(a, pace=np.array([text[k] for k in zip(a["device"], a["t"])])))
    t = score(own)
    print(f"by the plan's text: {t[0][0]:+.6f} ({t[0][1][0]:+.6f} to {t[0][1][1]:+.6f}), {p.answer(*t)}, room {room(*t[:2]):.5f}")
    many = [score(y, seed) for seed in range(SEEDS)]
    rooms = [room(r, m) for r, m, _ in many]
    print(f"seeds 0 to {SEEDS - 1}: {dict(collections.Counter(p.answer(*v) for v in many))}, room {min(rooms):.5f} to {max(rooms):.5f}, middle {np.median(rooms):.5f}")
    print("the planned readings of all six stations, put through the rule with the same company:")
    for name, v in (*readings(a, y), ("shots in the hour before allowed", daylight.contrast(b, daylight.usual(b)))):
        print(f"  {name:38s} {percent(v)}, {p.answer(v, m, v)}, room {room(v, m):+.5f}")
    k = c["station"] == "stn16"
    v = daylight.contrast(c, second, k)
    print(f"a second whale at station 16, by day less evening: {100 * v[0]:+.1f} points ({100 * v[1][0]:+.1f} to {100 * v[1][1]:+.1f})")


def difference(y, solar, group, n):
    day, evening = p.sides({"solar": solar})
    mean = lambda k: np.bincount(group[k], y[k], n) / np.maximum(np.bincount(group[k], minlength=n), 1)
    return mean(day) - mean(evening)


def chance(name, d, y, drop=(), block=None, late=0, alike=False):
    """How far apart are the stations, and how far if the hours of each block are turned by one random amount?"""
    stations, station = np.unique(d["station"], return_inverse=True)
    keep = ~np.isin(stations, drop)
    weight = np.ones(keep.sum()) if alike else np.bincount(station)[keep]
    spread = lambda v: np.sqrt(np.average((v[keep] - np.average(v[keep], weights=weight)) ** 2, weights=weight))
    _, b = np.unique(p.week(d) if block is None else block, return_inverse=True)
    solar, r = d["solar"] + late, np.random.default_rng(0)
    real = spread(difference(y, solar % 24, station, len(stations)))
    s = np.array([spread(difference(y, (solar + r.uniform(0, 24, b.max() + 1)[b]) % 24, station, len(stations))) for _ in range(DEALS)])
    print(f"  {name:44s} apart by {real:.3f}, by chance {np.median(s):.3f}, 95% below {np.quantile(s, 0.95):.3f}, as far or farther {(s >= real).sum()}")


def main(folder):
    d = p.load(folder, True)
    edge(d, folder)
    d = p.part(d, np.isfinite(d["pace"]) & d["calm"])
    y = daylight.usual(d)
    d, y = p.part(d, np.isfinite(y)), y[np.isfinite(y)]
    names, at = np.unique(d["station"]), d["station"] == "stn16"
    first = np.isin(d["device"], [u for s in names for u in np.unique(d["device"][d["station"] == s])[:1]])

    print("\nEach deployment")
    for u in np.unique(d["unit"]):
        line(u, daylight.contrast(d, y, d["unit"] == u))

    print("\nGroups of stations")
    sure = np.isin(d["station"], CONFIRMED)
    for name, k in (("station 16", at), ("  below 0.8 s", at & (d["pace"] < np.log(0.8))), ("  below 0.65 s", at & (d["pace"] < SLOW)), ("the other five", ~at),
                    ("clock confirmed: 14, 15, 19", sure), ("clock not confirmed: 13, 16, 17", ~sure)):
        line(name, daylight.contrast(d, y, k))
    line("station 14, every day once", daylight.contrast(d, y, d["station"] == "stn14", once=True))
    for name, k in (("station 16", at), ("the other five", ~at)):
        print(f"{name} by solar hour, log:", " ".join(f"{h}-{h + 3}h {y[k & (d['solar'] // 3 == h // 3)].mean():+.3f}" for h in range(0, 24, 3)))

    print("\nShare of recordings with a middle interval of 0.65 s or more, by day and in the evening")
    day, evening = p.sides(d)
    for s in names:
        k = d["station"] == s
        print(f"  {s} {100 * (d['pace'][k & day] >= SLOW).mean():.0f}% {100 * (d['pace'][k & evening] >= SLOW).mean():.0f}%")

    print("\nIf the names were local time")
    for h in LOCAL:
        late = dict(d, solar=(d["solar"] + h) % 24)
        print(f"  {h} hours behind: station 16 {percent(daylight.contrast(late, y, at))}, all six {percent(daylight.contrast(late, y))}")

    print(f"\nAre the stations apart by more than chance? All hours of a week of a deployment turned by one random amount, {DEALS} times")
    chance("six stations", d, y)
    chance("six stations, each day turned by itself", d, y, block=d["day"])
    for h in LOCAL:
        chance(f"six stations, names {h} hours behind", d, y, late=h)
    chance("without station 16", d, y, drop=["stn16"])
    chance("without station 16, each day by itself", d, y, drop=["stn16"], block=d["day"])
    chance("without station 16, four weeks together", d, y, drop=["stn16"], block=np.array([f"{u} {int(t // 672)}" for u, t in zip(d["unit"], d["t"])]))
    chance("without station 16, stations weighted alike", d, y, drop=["stn16"], alike=True)
    for name, k in (("first year", first), ("second year", ~first)):
        chance(f"without station 16, {name}", p.part(d, k), y[k], drop=["stn16"])


if __name__ == "__main__":
    main(sys.argv[1])
