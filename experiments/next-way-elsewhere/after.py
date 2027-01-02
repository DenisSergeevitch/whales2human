#!/usr/bin/env python3
"""After the score, no vote.

  after.py OUT             one week or one forecast more or less, other intervals, forecasts with odd click trains, and how many weeks would settle it
  after.py repeat OUT      how many new weeks a test of its own would need, without the double clicks of #3654 (results/repeat.txt)
  after.py find CLICKS OUT list the forecasts with odd trains, from the clicks (odd-trains.csv): a whale or neighbour that clicks every 1.5 s or slower,
                           or two neighbours that are copies of each other. Prints how fast the whales of the scored forecasts click (results/find.txt)"""
import csv
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import live

ODD, SLOW = pathlib.Path(__file__).parent / "odd-trains.csv", 1.5
DOUBLE = pathlib.Path(__file__).parent / "double-clicks.csv"          # measured in #3654, added on 27 December 2026


def find(clicks, out, name):
    rows, pace = {}, []
    for r in csv.DictReader(live.opened(pathlib.Path(out) / f"{name}.csv.gz")): rows.setdefault(r["recording"], []).append(r)
    found = []
    for rec, end, t, b, loud in live.tables(clicks, name) if rows else ():
        if rec not in rows: continue
        tracks = live.follow(t, b, loud, int(end // live.BIN))
        for r in rows[rec]:
            c = int(r["half_minute"]); trains = {}
            for tr in tracks:
                past = [k for k in tr["way"] if c - live.BACK <= k < c]
                if len(past) < 3: continue
                x, y = (np.concatenate(v) for v in zip(*[(a[m], d[m]) for a, d in tr["t"] for m in [(a >= (c - live.BACK) * live.BIN) & (a < c * live.BIN)]]))
                trains[f"{tr['way'][max(past)]:.3f}"] = live.steady(x, y)[0], x
            near = [trains[n.split(":")[0]] for n in r["neighbours"].split(";")]; own = trains[r["bearing"]][0]; pace.append(((name, rec, c, float(r["bearing"])), own)); slowest = max(n[0] for n in near)
            twice = any(live.copies(near[i][1], near[j][1]) >= live.COPY for i in range(len(near)) for j in range(i))
            if max(own, slowest) >= SLOW or twice: found.append((name, rec, c, r["bearing"], f"{own:.2f}", f"{slowest:.2f}", int(twice)))
    return found, pace


def other_ways(out):
    rows = live.load(out, live.FAMILIES["seven other places"]); odd = {(r["recorder"], r["recording"], int(r["half_minute"]), float(r["bearing"])): r for r in csv.DictReader(open(ODD))}
    mark = [odd.get((r["recorder"], r["recording"], r["c"], r["bearing"])) for r in rows]; slow = np.array([bool(m) and max(float(m["own_s"]), float(m["slowest_neighbour_s"])) >= SLOW for m in mark])
    double = np.array([bool(m) and m["neighbour_twice"] == "1" for m in mark]); T = live.Table(rows)
    def one(name, keep, cut=live.MOST, places=None):
        P = live.Table([r for r, k in zip(rows, keep) if k and (places is None or r["place"] in places)]); live.say(f"{name} ({len(P.next)})", live.slope(np.clip(P.next, -cut, cut), P.way, P.own + [P.spin], P.week))
    print("seven other places, looked at after the score"); every = np.ones(len(rows), bool)
    one("the score", every); one("no whale that clicks every 1.5 s or slower", ~slow); one("no two neighbours that are copies", ~double)
    one("outcome cut at 2 degrees a minute", every, 2.0); one("... and no such slow whale", ~slow, 2.0)
    one("Virginia Canyons, no such slow whale", ~slow, places=("Virginia Canyons",)); one("the others, no such slow whale", ~slow, places=live.FAMILIES["seven other places"][1:])
    heard = {(r["recorder"], r["recording"], int(r["half_minute"]), float(r["bearing"])): (r["double_click"] == "1", r["earlier_window"] == "1") for r in csv.DictReader(open(DOUBLE))}; click, wider = np.array([heard.get((r["recorder"], r["recording"], r["c"], r["bearing"]), (False, False)) for r in rows]).T; scored = np.isfinite([r["next"] for r in rows])
    print(f"  sound of the slow trains measured in {len(heard)} of {(slow & scored).sum()} forecasts, a double click in {(click & scored).sum()}, in {(wider & scored).sum()} with the earlier window"); one("no double click", ~click); one("no double click with the earlier window either", ~wider)
    own = (T.next - np.column_stack(T.own) @ live.ALONE) ** 2; both = (T.next - np.column_stack(T.own + [T.way, T.spin]) @ live.TOGETHER) ** 2; s = slow[scored]
    print(f"  squared error with the numbers of Blake, own drift alone less with the neighbours: {(own - both).sum():+.1f} of {own.sum():.0f}, the {s.sum()} with a slow whale or neighbour {(own - both)[s].sum():+.1f}, the others {(own - both)[~s].sum():+.1f} ({100 * (own - both)[~s].sum() / own[~s].sum():+.2f}%)")
    seen, live.SEEN = live.SEEN, {}; X = live.Table(live.load(out, live.FAMILIES["seven other places"])); live.SEEN = seen; live.say(f"with the dates that the plan leaves out ({len(X.next)})", live.slope(X.next, X.way, X.own + [X.spin], X.week))
    north = live.load(out, ("Northeast Channel",)); N = live.Table([r for r in north if not (m := odd.get((r["recorder"], r["recording"], r["c"], r["bearing"]))) or max(float(m["own_s"]), float(m["slowest_neighbour_s"])) < SLOW]); live.say(f"Northeast Channel, no slow whale ({len(N.next)} of {sum(r['next'] == r['next'] for r in north)})", live.slope(N.next, N.way, N.own + [N.spin], N.week))
    given = T.own + [T.spin]; full = live.quick(T.next, T.way, given); all_ = np.arange(len(T.next))
    alone = [live.quick(T.next[k], T.way[k], [x[k] for x in given]) for k in (all_ != i for i in all_)]; i = int(np.argmax(abs(np.array(alone) - full)))
    s = live.slope(np.delete(T.next, i), np.delete(T.way, i), [np.delete(x, i) for x in given], np.delete(T.week, i)); live.say(f"without one forecast, {T.recorder[i]} {T.recording[i][:13]}", s)
    X = np.column_stack([T.way] + given); u, w = np.unique(T.week, return_inverse=True); A = np.zeros((len(u), 4, 4)); B = np.zeros((len(u), 4)); rng = np.random.default_rng(5)
    np.add.at(A, w, X[:, :, None] * X[:, None, :]); np.add.at(B, w, X * T.next[:, None]); k = rng.integers(len(u), size=(9999, len(u)))
    draws = np.linalg.solve(A[k].sum(1), B[k].sum(1)[..., None])[:, 0, 0]; print(f"  weeks drawn again instead of left out, 9,999 draws: {np.percentile(draws, 2.5):+.3f} to {np.percentile(draws, 97.5):+.3f}")
    Z = np.column_stack(given); null = Z @ np.linalg.lstsq(Z, T.next, rcond=None)[0]; error = T.next - null; q = T.way - Z @ np.linalg.lstsq(Z, T.way, rcond=None)[0]; inverse = np.linalg.inv(X.T @ X)
    def student(y):
        b = inverse @ (X.T @ y); return b[0] / np.sqrt((np.bincount(w, q * (y - X @ b)) ** 2).sum()) * (q @ q)
    wild = np.array([student(null + error * rng.choice([-1, 1], len(u))[w]) for _ in range(9999)]); print(f"  signs of whole weeks drawn at random under no effect (wild bootstrap), 9,999 draws: p {(1 + (abs(wild) >= abs(student(T.next))).sum()) / 10000:.3f}")


def left_out(out, name):
    T = live.Table(live.load(out, live.FAMILIES[name])); given = T.own + [T.spin]; full = live.slope(T.next, T.way, given, T.week); weeks = np.unique(T.week); rows = []
    for w in weeks:
        k = T.week != w; rows.append((*live.slope(T.next[k], T.way[k], [x[k] for x in given], T.week[k])[:3], w))
    low, high = min(rows), max(rows); said = [live.verdict(r) for r in rows]
    lines = [f"{name}: slope {full[0]:+.3f}, error {(full[2] - full[0]) / live.student.ppf(0.975, full[5] - 1):.3f}. Without one of its {len(weeks)} weeks from {low[0]:+.3f} ({low[3]}) to {high[0]:+.3f} ({high[3]}), "
             f"by the table 'yes' in {said.count('yes')}, 'too uncertain' in {said.count('uncertain')}, 'less than half of Blake' in {said.count('weaker')}"]
    y = T.next - np.column_stack(T.own) @ live.ALONE; side = np.sign(T.way) == np.sign(y); clear = abs(T.way) > 0.25
    lines.append(f"  the neighbours' way points to the side on which the whale ends, seen from where its own drift would take it: {side.mean():.1%} of {len(side)}, if their way is over 0.25 degrees a minute {side[clear].mean():.1%} of {clear.sum()}")
    return "\n".join(lines)


def more_weeks(task):
    out, times, planted, tries = task
    T = live.Table(live.load(out, live.FAMILIES["seven other places"])); given = np.column_stack(T.own + [T.way, T.spin]); rest = T.next - given @ np.linalg.lstsq(given, T.next, rcond=None)[0]
    base = np.column_stack(T.own) @ live.ALONE + planted * T.way; week = np.concatenate([np.char.add(T.week, f" copy {k}") for k in range(times)]); u, i = np.unique(week, return_inverse=True)
    rng = np.random.default_rng(7); many = lambda x: np.tile(x, times)
    yes = sum(live.verdict(live.slope(many(base) + many(rest) * rng.choice([-1, 1], len(u))[i], many(T.way), [many(x) for x in T.own + [T.spin]], week)) == "yes" for _ in range(tries))
    return f"  {times} times these {len(np.unique(T.week))} weeks, true slope {planted:.2f}: yes {yes / tries:4.0%}"


def new_weeks(task):
    """A test on new weeks only. They are drawn from the scored ones, so they are taken to be like them"""
    out, weeks, planted, tries = task
    double = [r for r in csv.DictReader(open(DOUBLE)) if "1" in (r["double_click"], r["earlier_window"])]
    is_double = lambda r: any((r["recorder"], r["recording"], r["c"]) == (d["recorder"], d["recording"], int(d["half_minute"])) and abs(r["bearing"] - float(d["bearing"])) < 0.06 for d in double)
    T = live.Table([r for r in live.load(out, live.FAMILIES["seven other places"]) if not is_double(r)]); given = np.column_stack(T.own + [T.way, T.spin]); rest = T.next - given @ np.linalg.lstsq(given, T.next, rcond=None)[0]
    base = np.column_stack(T.own) @ live.ALONE + planted * T.way; u, i = np.unique(T.week, return_inverse=True); members = [np.flatnonzero(i == k) for k in range(len(u))]; rng = np.random.default_rng(7); yes = 0
    for _ in range(tries):
        drawn = [members[k] for k in rng.integers(len(u), size=weeks)]; q = np.concatenate(drawn); week = np.repeat(np.arange(weeks), [len(d) for d in drawn])
        yes += live.verdict(live.slope(base[q] + rest[q] * rng.choice([-1, 1], weeks)[week], T.way[q], [x[q] for x in T.own + [T.spin]], week)) == "yes"
    return f"  {weeks} new weeks, drawn from {len(T.next)} forecasts in {len(u)} weeks, true slope {planted:.2f}: yes {yes / tries:4.0%}"


if __name__ == "__main__":
    if sys.argv[1] == "repeat":
        print("seven other places, a test on new weeks only, if they are like the scored ones (seed 7, 1000 tries)")
        with ProcessPoolExecutor(4) as pool: print("\n".join(pool.map(new_weeks, [(sys.argv[2], n, p, 1000) for p in (0.25, live.HALF) for n in (50, 90, 140, 200, 240, 300)])))
        sys.exit()
    if sys.argv[1] == "find":
        with ProcessPoolExecutor(4) as pool: got = list(pool.map(find, *zip(*[(sys.argv[2], sys.argv[3], n) for n in live.NAMES])))
        rows = [r for x, _ in got for r in x]; pace = dict(p for _, x in got for p in x)
        for family, places in (*live.FAMILIES.items(), ("Blake Escarpment", ("Blake Escarpment",))):
            v = np.array([pace[r["recorder"], r["recording"], r["c"], r["bearing"]] for r in live.load(sys.argv[3], places) if r["next"] == r["next"]])
            print(f"{family}: {len(v)} scored forecasts. The whale clicks every {v.min():.2f} to {v.max():.2f} s: under 1.4 s {(v < 1.4).sum()}, 1.4 to 1.5 s {((v >= 1.4) & (v < 1.5)).sum()}, 1.5 s or more {(v >= 1.5).sum()}")
        with open(ODD, "w") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(("recorder", "recording", "half_minute", "bearing", "own_s", "slowest_neighbour_s", "neighbour_twice")); w.writerows(rows)
        sys.exit()
    other_ways(sys.argv[1])
    for family in live.FAMILIES: print(left_out(sys.argv[1], family))
    print("seven other places, if there were more weeks like these (seed 7, 400 tries)")
    with ProcessPoolExecutor(6) as pool: print("\n".join(pool.map(more_weeks, [(sys.argv[1], n, p, 400) for p in (live.HALF, 0.25, live.TOGETHER[2]) for n in (1, 2, 3)])))
