"""Second program for plan.md, written from its text alone: second.py CLICKS_FOLDER NAME ... [--repo FOLDER] [--counts]"""
import argparse
import csv
import datetime
import gzip
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from scipy import stats

HALF, PAUSE, MERGE, REACH, DELAY = 30.0, 3.0, 0.3, 1.0, 0.010   # s
HIGHEST, WIDTH, CORE, CLEAR, NEAR, FAR, APART = 60.0, 5.0, 2.5, 5.0, 4.0, 8.0, 12.0   # degrees
SHORT, LONG = 4, 8        # half minutes
FEWEST, WEEKS = 10, 8     # clicks of a direction, weeks of a place with a slope
CUT, HALF_OF_BLAKE = 4.0, 0.19   # degrees a minute, slope
EPS = 1e-6                # bearings come in steps of 0.1 degrees, so many distances fall on a limit
BLAKE, NORTHEAST = "Blake Escarpment", "Northeast Channel"
SEEN = {("Savannah Deep", d) for d in ("20181130", "20190424", "20190801", "20200412", "20200817")} \
    | {("Wilmington", "20200511"), ("Charleston Bump", "20200808")}


def turn(a):
    return (np.asarray(a) + 180.0) % 360.0 - 180.0


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        return list(csv.DictReader(f))


def usable(repo, name, recorders):
    """{recording: seconds} of one recorder after every "left out" rule."""
    base, place = repo / "experiments", recorders[name]["place"]
    tables = {r: rows(base / f"whale-minutes/recordings/{r}.csv.gz") for r in recorders if recorders[r]["place"] == place}
    begin = {r: min(x["recording"] for x in t) for r, t in tables.items()}
    closed = {x["recording"][:8] for r, t in tables.items() if begin[r] < begin[name] for x in t}
    closed |= {x["day"] for x in rows(base / "whale-minutes/days.csv") if x["recorder"] == name and x["kind"] == "other"}
    closed |= {day for where, day in SEEN if where == place}
    closed |= {x["day"] for x in rows(base / "next-way-elsewhere/closed-days.csv") if place == NORTHEAST}
    held = [x["path"].rsplit("/", 1)[-1].split(".") for x in rows(base / "adeon-coupling-files.csv") if x["split"] == "held"]
    out = {start for device, start, *_ in held if device == recorders[name]["amar"]}
    out |= {x["recording"] for x in rows(base / "silent-neighbour/left-out.csv") if x["recorder"] == name}
    return {x["recording"]: float(x["seconds"]) for x in tables[name]
            if x["fit"] and float(x["fit"]) >= 70 and x["recording"][:8] not in closed and x["recording"] not in out}


def recordings(path, wanted):
    """Yield recording, seconds, bearings, loudness."""
    t = pq.read_table(path, columns=["recording", "second", "bearing", "height", "loud"]).unify_dictionaries()
    names = t["recording"].chunk(0).dictionary.to_pylist()
    code = np.concatenate([c.indices.to_numpy() for c in t["recording"].chunks])
    second, bearing, height, loud = (t[c].to_numpy().astype(float) for c in t.column_names[1:])
    order = np.lexsort((second, code))
    order = order[height[order] <= HIGHEST]
    edges = np.searchsorted(code[order], np.arange(len(names) + 1))
    for i, name in enumerate(names):
        pick = order[edges[i]:edges[i + 1]]
        if name in wanted:
            yield name, second[pick], np.round(bearing[pick], 1), loud[pick]


def directions(bearing, free):
    """[(direction, indices of the clicks behind it)] of one half minute."""
    found = []
    while len(free) >= FEWEST:
        b = np.sort(bearing[free])
        round_ = np.r_[b, b + 360.0]
        end = np.minimum(np.searchsorted(round_, b + WIDTH + EPS, side="right"), np.arange(len(b)) + len(b))
        i = int(np.argmax(end - np.arange(len(b))))
        if end[i] - i < FEWEST:
            break
        middle = np.median(round_[i:end[i]])
        off = turn(bearing[free] - middle)
        core = np.abs(off) <= CORE + EPS
        if core.sum() < FEWEST:
            break
        direction = float(turn(middle + np.median(off[core])))
        found.append((direction, free[core]))
        free = free[np.abs(turn(bearing[free] - direction)) > CLEAR + EPS]
    return found


def follow(second, bearing, bins):
    """Tracks as {half minute: (bearing, clicks)}."""
    tracks, alive = [], []
    edge = np.searchsorted(second, np.arange(bins + 1) * HALF)
    for k in range(bins):
        found, pairs = directions(bearing, np.arange(edge[k], edge[k + 1])), []
        alive = [t for t in alive if max(t) >= k - 2]
        for i, t in enumerate(alive):
            for j, (b, _) in enumerate(found):
                gap = round(abs(float(turn(b - t[max(t)][0]))), 6)
                if gap <= (NEAR if max(t) == k - 1 else FAR):
                    pairs.append((gap, i, j))
        used_t, used_d = set(), set()
        for _, i, j in sorted(pairs):
            if i not in used_t and j not in used_d:
                alive[i][k] = found[j]
                used_t, used_d = used_t | {i}, used_d | {j}
        new = [{k: d} for j, d in enumerate(found) if j not in used_d]
        tracks, alive = tracks + new, alive + new
    return tracks


def drift(track, a, b):
    """Degrees a minute over half minutes a to b - 1, None with fewer than three directions."""
    ks = [k for k in sorted(track) if a <= k < b]
    if len(ks) < 3:
        return None
    y = np.r_[0.0, np.cumsum(turn(np.diff([track[k][0] for k in ks])))]
    x = (np.array(ks) - np.mean(ks)) * HALF / 60.0
    return float(np.clip(x @ y / (x @ x), -CUT, CUT))


def hunting(times, loud):
    low, high = np.searchsorted(times, times - MERGE, side="right"), np.searchsorted(times, times + MERGE)
    free, kept = np.ones(len(times), bool), []
    for i in np.argsort(-loud, kind="stable"):
        if free[i]:
            kept.append(i)
            free[low[i]:high[i]] = False
    gap = np.diff(times[np.sort(kept)])
    short = gap < PAUSE
    both = short[:-1] & short[1:]
    alike = np.abs(np.diff(gap)) < 0.2 * gap[:-1]
    return short.sum() >= 15 and 0.35 <= np.median(gap[short]) <= 2.0 and both.sum() >= 10 and alike[both].mean() >= 0.5


def is_echo(a, b):
    few, many = (a, b) if len(a) <= len(b) else (b, a)
    low, high = np.searchsorted(many, few - REACH), np.searchsorted(many, few + REACH, side="right")
    who = np.repeat(np.arange(len(few)), high - low)
    lag = many[np.arange(len(who)) - np.repeat(np.cumsum(high - low) - high, high - low)] - few[who]
    order = np.argsort(lag)
    lag, who = lag[order], who[order]
    end, need = np.searchsorted(lag, lag + DELAY, side="right"), 0.25 * len(few)
    return any(len(np.unique(who[s:end[s]])) >= need for s in np.flatnonzero(end - np.arange(len(lag)) >= need))


def forecasts(second, bearing, loud, seconds):
    """Rows next (nan without an outcome), way, last, long, spin of one recording."""
    bins, out = int(seconds // HALF), []
    tracks = follow(second, bearing, bins)
    for m in range(4, bins - 3, 4):
        whales = []
        for t in tracks:
            known = [k for k in t if m - LONG <= k < m]
            if len(known) >= 3 and max(known) >= m - 2:
                clicks = np.sort(np.concatenate([t[k][1] for k in known]))
                if hunting(second[clicks], loud[clicks]):
                    whales.append((t, set(known), second[clicks], drift(t, m - LONG, m), t[max(known)][0]))
        for w, known, times, long_, at in whales:
            last = drift(w, m - SHORT, m)
            if m - 1 not in known or last is None:
                continue
            near = []
            for n, theirs, clicks, d, b in whales:
                both = known & theirs
                if n is not w and len(both) >= 2 and not is_echo(times, clicks) \
                        and min(abs(float(turn(w[k][0] - n[k][0]))) for k in both) >= APART - EPS:
                    near.append((d, b))
            if near:
                d, x = np.array(near).T
                a = np.column_stack([-np.sin(np.radians(x)), np.cos(np.radians(x))])
                u, v = np.linalg.solve(a.T @ a + np.eye(2), a.T @ d)
                after, me = drift(w, m, m + SHORT), np.radians(at)
                out.append((np.nan if after is None else after, v * np.cos(me) - u * np.sin(me), last, long_,
                            d.sum() / (len(d) + 1)))
    return out


def score(y, x, week):
    """Slope of the first column of x, the ends of its interval, and the worth in equal weeks."""
    names, unit = np.unique(week, return_inverse=True)
    rest = x[:, 0] - x[:, 1:] @ np.linalg.lstsq(x[:, 1:], x[:, 0], rcond=None)[0]
    w = np.bincount(unit, rest ** 2)
    worth, g = w.sum() ** 2 / np.sum(w ** 2), len(names)
    if g < WEEKS:
        return None, None, None, worth
    fit = lambda keep: np.linalg.lstsq(x[keep], y[keep], rcond=None)[0][0]
    left = np.array([fit(unit != i) for i in range(g)])
    reach = stats.t.ppf(0.975, max(worth - 1, 1)) * np.sqrt((g - 1) / g * np.sum((left - left.mean()) ** 2))
    slope = fit(slice(None))
    return slope, slope - reach, slope + reach, worth


def report(title, kept, counts):
    data = np.array([r[3:] for r in kept], float).reshape(-1, 5)
    scored = np.isfinite(data[:, 0])
    done = [r for r, s in zip(kept, scored) if s]
    week = np.array([f"{p} {datetime.date(int(r[:4]), int(r[4:6]), int(r[6:8])).isocalendar()[:2]}" for p, _, r, *_ in done])
    print(f"{title}: {len(kept)} forecasts, {len(done)} with an outcome, "
          f"in {len({r[1:3] for r in done})} recordings and {len(set(week))} weeks")
    if counts or not done:
        return
    y, x = data[scored, 0], data[scored, 1:]
    for label, columns in (("score", [0, 1, 2, 3]), ("way without spin", [0, 1, 2])):
        slope, low, high, worth = score(y, x[:, columns], week)
        found = f"under {WEEKS} weeks, no slope" if slope is None else f"{slope:+.3f} ({low:+.3f} to {high:+.3f})"
        print(f"  {label}: {found}, worth {worth:.1f} weeks")
        if title != BLAKE and label == "score" and slope is not None:
            print("  reading:", "the neighbours, or water that carries them all, foretell it" if low > 0 else
                  "less than half of the slope at Blake" if high < HALF_OF_BLAKE else "too uncertain to tell")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("names", nargs="+")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--counts", action="store_true")
    args = parser.parse_args()
    recorders = {r["recorder"]: r for r in rows(args.repo / "experiments/whale-minutes/recorders.csv")}
    kept = []
    for name in dict.fromkeys(args.names):
        wanted, place = usable(args.repo, name, recorders), recorders[name]["place"]
        for recording, second, bearing, loud in recordings(args.clicks / f"{name}.parquet", wanted):
            kept += [(place, name, recording, *row) for row in forecasts(second, bearing, loud, wanted[recording])]
    places = {recorders[n]["place"] for n in args.names}
    groups = [(p, {p}) for p in sorted(places - {NORTHEAST})]
    groups += [("Seven other places together", places - {BLAKE, NORTHEAST})] + [(NORTHEAST, places & {NORTHEAST})]
    for title, group in groups:
        if group:
            report(title, [r for r in kept if r[0] in group], args.counts)


if __name__ == "__main__":
    main()
