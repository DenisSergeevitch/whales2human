#!/usr/bin/env python3
"""The second program for "are deep callers on the move?", written from the text of plan.md and not from move.py or sure.py.

It takes what recount_second.py found when it read every call again (whole-recount.csv), the words of the look (whole-looks.csv) and the
hunting whales of sure.py (sure-hunting.csv). It reads the 90 s around every deep caller again, follows its echo by rule G with
clicks and levels of recount.py, and makes encounters, lots, votes and chances itself.

    python3 recount_move.py
"""
import csv, datetime, hashlib, math, pathlib, random
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
import recount as ear, whale

HERE = pathlib.Path(__file__).resolve().parent
table = lambda name: list(csv.DictReader(open(HERE / name)))
SLOPES = np.arange(-25, 26) / 10
BINS = 4 * ear.STEP / ear.RATE * 1e3                                # ms


def when(call):
    stamp, second = call.split("@"); return datetime.datetime.strptime(stamp + "+0000", "%Y%m%d_%H%M%S%z").timestamp() + float(second)


def way(r):
    """Rule G. Echo levels as a table of clicks by delay, then every line through the echo as one sum over that table."""
    name, size = ear.FILES[r["deployment"], r["call"].split("@")[0]]; first, gaps = float(r["call"].split("@")[1]), [float(g) / 1e3 for g in r["gaps"].split()]; middle = first + sum(np.cumsum([0] + gaps)) / (len(gaps) + 1)
    x, a = whale.sound(name, size, max(0, middle - 46), min(whale.length(name), middle + 46.5)); level, t, s, _ = ear.ear(x); t = t + a; dt = t - middle; use = np.flatnonzero((abs(dt) <= 45) & (s >= float(r["m"]) - 8)); loud = r["strong"] == "True"
    if len(use) < 15: return "cannot tell"
    if len(use) > 300: use = use[np.linspace(0, len(use) - 1, 300).astype(int)]
    ms, capped, wide = float(r["ms"]), np.minimum(level, 16.), int((float(r["ms"]) + 117) / BINS) + 4; best = {}
    for side in (1, -1):
        G = np.full((len(use), wide + 30), np.nan)
        for i, u in enumerate(use):
            at = np.round(((t[u] - a) * 1e3 + side * BINS * np.arange(wide + 30)) / (BINS / 4) - 2).astype(int); inside = (at >= 0) & (at + 4 <= len(capped)); G[i, inside] = np.mean([capped[at[inside] + k] for k in range(4)], 0)
            if not loud:
                gap = (t - t[u]) * 1e3 * side
                for k in np.round(gap[(abs(gap) >= 3.5) & (abs(gap) <= (wide + 40) * BINS) & (s >= s[u] - 8)] / BINS).astype(int): low, high = (k - 2, k + 8) if side > 0 else (k - 8, k + 2); G[i, max(0, low):max(0, high)] = np.nan
        known = np.isfinite(G); total, number = np.cumsum(np.where(known, G, 0), 1), np.cumsum(known, 1); part = lambda C, lo, hi: C[:, hi - 1] - (C[:, lo - 1] if lo > 0 else 0); V = np.full((len(use), wide), np.nan)
        for j in range(2, wide):
            before = max(2, j - 14), j - 3; m = part(number, j + 6, j + 20) + (part(number, *before) if before[1] > before[0] else 0); b = part(total, j + 6, j + 20) + (part(total, *before) if before[1] > before[0] else 0); V[:, j] = np.where(known[:, j] & (m >= 8), G[:, j] - b / np.maximum(m, 1), np.nan)
        scale = math.sqrt(np.nanmean(V[:, 4:] ** 2)); limit = (.2 if float(r["H"]) + 10 < 1000 else .3) - .01
        for v in SLOPES:
            line = []
            for j in range(round((ms - 3) / BINS) - 1, round((ms + 3) / BINS) + 2):
                k = j + np.round(v * dt[use] / BINS).astype(int); ok = (k >= 4) & (k < wide); y = V[np.flatnonzero(ok), k[ok]]; y = y[np.isfinite(y)]; line.append(y.sum() / math.sqrt(len(y)) / scale if len(y) >= max(3, .3 * len(use)) else np.nan)
            three = [np.mean([y for y in line[i - 1:i + 2] if y == y] or [-9]) * math.sqrt(3) for i in range(1, len(line) - 1)]; k = (side, abs(v) >= limit); best[k] = max(best.get(k, (-99, 0)), (max(three), v))
    (move, v), (level_, _) = best[1, True], best[1, False]; top = max(move, level_); back = max(best[-1, True][0], best[-1, False][0])
    if top < 6 or abs(move - level_) < 2 or back >= max(6, top / 2): return "cannot tell"
    return "level" if level_ > move else "down" if v > 0 else "up"


def binomial_limit(k, n):
    """Upper 97.5% limit of a share by halving."""
    if k == n: return 1.
    a, b = k / n, 1.
    for _ in range(60):
        m = (a + b) / 2; tail = sum(math.comb(n, i) * m ** i * (1 - m) ** (n - i) for i in range(k + 1)); a, b = (m, b) if tail > .025 else (a, m)
    return b


def main():
    place = {r["deployment"]: r["place"] for r in table("deployments.csv")}; depth = {r["deployment"]: float(r["depth_m"]) - 10 for r in table("deployments.csv")}; eye = {r["call"]: r["eye"] for r in table("whole-looks.csv") if r["eye"]}; gaps = {f"{r['file']}@{float(r['start']):.4f}": r["gaps"] for r in table("whole.csv")}; calls = defaultdict(list)
    for r in table("whole-recount.csv"): calls[r["deployment"]].append((when(r["call"]), dict(r, H=depth[r["deployment"]], gaps=gaps[r["call"]])))
    encounter, deep = 0, []
    for d in sorted(calls):
        last = None
        for t, r in sorted(calls[d], key=lambda x: x[0]):
            if last is None or t - last >= 21600: encounter += 1
            last = t
            if r["readable"] == "True" and r["ms"] and float(r["ms"]) >= 100: deep.append((encounter, r))
    for d in {r["deployment"] for _, r in deep}: ear.FILES.update({(d, whale.stamp(n)): (n, s) for n, s, _ in whale.recordings(d)})
    ballots = defaultdict(list)
    with Pool(5) as p:
        for (e, r), w in zip(deep, p.map(way, [r for _, r in deep], chunksize=1)):
            if w != "cannot tell": ballots[e].append(dict(r, way=w))
    votes, unseen = [], 0
    for e, C in ballots.items():
        for r in sorted(C, key=lambda r: hashlib.sha256(r["call"].encode()).hexdigest())[:5]:
            if r["call"] not in eye: unseen += 1; continue
            if eye[r["call"]] == "call": votes.append(r); break
    k, n = sum(r["way"] != "level" for r in votes), len(votes); all_ = [r["way"] for C in ballots.values() for r in C]; print(f"{len(deep)} readable calls with an echo at 100 ms or more, the way of {len(all_)} is known ({all_.count('up')} up, {all_.count('down')} down, {all_.count('level')} level) in {len(ballots)} encounters; {unseen} passed over because the first program did not choose them for a look\n{n} votes: {k} on the move, {sum(r['way'] == 'up' for r in votes)} up, {sum(r['way'] == 'down' for r in votes)} down")
    if not n: return
    days = defaultdict(list)
    for h in table("sure-hunting.csv"):
        if h["way"] in ("up", "down", "level"): days[h["deployment"], h["name"][:8]].append((math.log(float(h["ms"])), h["way"] != "level", place[h["deployment"]]))
    W = [h for D in days.values() for h in D]; fit = []
    for r in votes:
        x, p = math.log(float(r["ms"])), place[r["deployment"]]; same = [h for h in W if abs(h[0] - x) < math.log(1.2) and h[2] == p]; fit.append((x, p if len(same) >= 30 else None))
    names, rng, as_many, tries, mean = list(days), random.Random(2), 0, 4000, 0.
    sums = [[(sum(h[1] for h in D), len(D)) for D in ([h for h in days[d] if abs(h[0] - x) < math.log(1.2) and p in (None, h[2])] for d in names)] for x, p in fit]
    for _ in range(tries):
        drawn = [rng.randrange(len(names)) for _ in names]; share = [sum(s[i][0] for i in drawn) / max(1, sum(s[i][1] for i in drawn)) for s in sums]; mean += sum(share) / tries; ways = [1.]
        for s in share: ways = [(ways[i] * (1 - s) if i < len(ways) else 0) + (ways[i - 1] * s if i else 0) for i in range(len(ways) + 1)]        # chance of 0, 1, 2 ... on the move
        as_many += sum(ways[k:]) / tries
    high = binomial_limit(k, n); print(f"{mean:.1f} of {n} would be on the move if they did as hunting whales; p = {as_many:.2g}; at most {high:.0%} of deep callers are on the move\n" + ("ON THE MOVE HERE TOO" if n >= 8 and as_many <= .05 and 3 * k >= 2 * n else "NOT SO HERE" if n >= 8 and high < 2 / 3 else "UNDECIDED"))


if __name__ == "__main__": main()
