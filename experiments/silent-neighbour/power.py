#!/usr/bin/env python3
"""What could T-3112 find, if its moved silences see the planted turns too?

  power.py FOLDER [--tries 100] [--moves 999] [--jobs 6]     FOLDER is the one that silent.py fetch has filled for all 32 recorders

The gate of the plan (silent.py gate) planted each turn alone, at its own moment. That made two mistakes. A whale that turns to the silent one
swims on that way, and most recordings last nine minutes, so the moves see a part of the turn as well, and that part is lost. And at the next
silence it may be on its way there already, which the score takes off. Here a listener has one track for the whole recording, it turns at one
silence after the other, and every move is scored anew. Two kinds of whale: one keeps to its turn until the next silence, the end of the recording
or its arrival, the other swims on as before after a minute. A third line plants as the gate did, to show that the rest is the same.
Moved silences only: the true moments are never looked at.
"""
import argparse
import csv
import multiprocessing
import pathlib

import numpy as np

import silent

SHARES = ((0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.15), (0, 0.04, 0.06, 0.1, 0.15, 0.2, 0.3), (0, 0.1, 0.2, 0.3, 0.4))
KEPT = {"kept to the end": np.inf, "for a minute": 60.0, "as in the gate": None}
WHOLE = list(KEPT)[:2]
BENDS = (3, 6, 9)                                    # degrees by which every listener bends its course to the silent whale


def about(axis, angle, u):
    """each row of u turned about the axis by its angle"""
    c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
    return u * c + np.cross(np.broadcast_to(axis, u.shape), u) * s + axis * (u @ axis)[:, None] * (1 - c)


def swim(t, u, x, d, kept, bend=None):
    """The clicks of a whale that from the moment x on swims at its own pace straight to d, for `kept` seconds or until it is there. With `bend`
    it only bends its course to d by so many degrees. Its clicks keep their scatter. Pace and course as in silent.Recording.planted."""
    near = np.abs(t - x) <= silent.HALF
    if near.sum() < silent.FEW:
        return u
    p = u[near].mean(0)                              # where it is, and from there: e towards d, f across
    p /= np.linalg.norm(p)
    e = d - (d @ p) * p
    e /= np.linalg.norm(e)
    f = np.cross(p, e)
    k = (t >= x - silent.HALF) & (t <= x + silent.SPAN + silent.HALF)
    v = np.polyfit(t[k] - x, np.stack([u[k] @ e, u[k] @ f], 1), 1)[0]
    pace = np.linalg.norm(v)
    if pace < 1e-9:
        return u
    way = pace * np.clip(t - x, 0, kept)
    old = np.cross(p, (v[0] * e + v[1] * f) / pace)
    straight = about(old, -way, u)                   # its own way taken out
    if bend is None:
        return about(f, np.minimum(way, np.arccos(np.clip(p @ d, -1, 1))), straight)
    side = np.arctan2(v[1], v[0])
    side = np.sign(side) * max(abs(side) - np.radians(bend), 0)
    return about(np.cross(p, np.cos(side) * e + np.sin(side) * f), way, straight)


def scores(r, k, place, x):
    """silent.Recording.courses for whale k alone, at other places. x: moves by silences"""
    s, G = int(silent.SPAN / silent.STEP), len(r.grid)
    i = np.round(x / silent.STEP).astype(int)
    inside = (i - s >= 0) & (i + s < G)
    i = np.where(inside, i, 0)
    a, p, z = (place[np.clip(i + n, 0, G - 1)] for n in (-s, 0, s))
    d = np.broadcast_to(r.d[None], p.shape)
    across = lambda v: v - (v * p).sum(-1, keepdims=True) * p
    a, z, c = across(a), across(z), across(d)
    la, lz, lc = (np.linalg.norm(v, axis=-1) for v in (a, z, c))
    short = np.sin(np.radians(silent.MOVED))
    side = np.degrees(np.arctan2(p[..., 1], p[..., 0]) - np.arctan2(d[..., 1], d[..., 0]))
    apart = np.abs((side + 180) % 360 - 180) >= silent.APART
    told = inside & (la >= short) & apart & (p[..., 2] <= np.sin(np.radians(silent.HIGH))) & (r.own != k) & (lz >= short)
    with np.errstate(all="ignore"):
        return np.where(told, (z * c).sum(-1) / lz / lc + silent.RHO * (a * c).sum(-1) / la / lc, np.nan)


class Set:
    """Recordings with their moved silences, as in silent.py"""
    def __init__(self, folder, names, moves):
        self.data = silent.load(folder, names)
        rng = np.random.default_rng(2986)
        self.week = np.concatenate([np.full(len(r.clicks), g) for r, g in zip(self.data, silent.weeks(self.data))])
        self.first = np.cumsum([0] + [len(r.clicks) for r in self.data])
        self.shift = [rng.uniform(30, r.end - 30, moves) if r.end > 60 else np.zeros(moves) for r in self.data]
        self.moved = [(r.x[None] + s[:, None]) % r.end for r, s in zip(self.data, self.shift)]
        null = [[], [], []]
        for r, x in zip(self.data, self.moved):
            score = r.courses(x)[0]
            for q in range(3):
                null[q].append(silent.votes(score, silent.pick(r, q)).astype("f4"))
        self.null = [np.hstack(v) for v in null]     # for each question the votes, moves by whales

    def plant(self, rng, q, share, kept, bend=None):
        """One try: the silences moved by one of the moves are taken for the true ones, a share of their listeners answers, and the score is made as in
        silent.py. Is it found, and what did the answers add to the effect?"""
        null = self.null[q]
        m = rng.integers(len(null))                  # this move stands for the truth
        v, total, count = null[m].copy(), np.nansum(null, 1), np.isfinite(null).sum(1)
        plain = np.nanmean(v) - (total / count).mean()
        for w in np.flatnonzero(np.isfinite(v) & (rng.random(len(v)) < share)):
            i = np.searchsorted(self.first, w, "right") - 1
            r, k, x = self.data[i], w - self.first[i], self.moved[i][m]
            use, (t, u) = silent.pick(r, q)[:, k], r.clicks[k]
            told = np.flatnonzero(np.isfinite(scores(r, k, r.place[k], x[None])[0]) & use)
            told = sorted(told, key=lambda j: x[j])  # the silences for which it is a listener, in order
            if kept is None:
                new = [r.planted(k, x[j], r.d[j]) for j in told]
                v[w] = np.nanmean(new) if np.isfinite(new).any() else np.nan
                continue
            for j in told:
                u = swim(t, u, x[j], r.d[j], kept, bend)
            place = r._places(t, u)
            vote = lambda x: silent.votes(scores(r, k, place, x)[..., None], use[:, None])[..., 0]
            v[w] = vote(x[None])[0]
            by = (self.shift[i] - self.shift[i][m]) % r.end
            close = (by < 30) | (by > r.end - 30)    # no move within 30 s of the moment, as in the score
            by[close] = rng.uniform(30, r.end - 30, close.sum())
            now = vote((x[None] + by[:, None]) % r.end)
            total += np.nan_to_num(now) - np.nan_to_num(null[:, w])
            count += np.isfinite(now).astype(int) - np.isfinite(null[:, w])
        j = silent.judge(v, self.week, total / count)
        return j["p"] <= 0.05 / 3 and j["low"] * j["high"] > 0, j["effect"] - plain


def one(job):
    where, q, share, kept, bend, seed, tries = job
    rng, found, effect = np.random.default_rng(seed), 0, 0.0
    for _ in range(tries):
        hit, more = SETS[where].plant(rng, q, share, KEPT[kept], bend)
        found += hit
        effect += more
    return (where, q, kept, share, bend), found, tries, effect


def main():
    global SETS
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder", type=pathlib.Path)
    a.add_argument("--tries", type=int, default=100)
    a.add_argument("--moves", type=int, default=999)
    a.add_argument("--jobs", type=int, default=6)
    a = a.parse_args()
    names = sorted(r["file"][:-8] for r in csv.DictReader(open(silent.HERE / "inputs.csv")) if r["file"].endswith(".parquet"))
    tested = [n for n in names if n != silent.DEVELOPMENT]
    SETS = {"tested": Set(a.folder, tested, a.moves), "Blake": Set(a.folder, [n for n in names if n.startswith("BLE")], a.moves)}
    length = np.array([r.end for r in SETS["tested"].data])
    print(f"{len(length)} recordings of the 31 tested recorders with a silence, the middle one lasts {np.median(length):.0f} s. "
          f"{a.moves} moves, {a.tries} tries. Found: p ≤ .05/3 and an interval without 0", flush=True)

    part, few = 5, max(1, a.tries // 20)
    parts = range(a.tries // part)
    jobs = [("tested", q, s, k, None, (3112, q, int(1000 * s), len(k), b), part) for q in range(3) for s in SHARES[q] for k in KEPT for b in parts]
    jobs += [("tested", 0, 1.0, k, d, (3112, 7, d, len(k), b), 1) for d in BENDS for k in WHOLE for b in range(few)]
    jobs += [("Blake", 0, 0.1, k, None, (3112, 8, len(k), b), part) for k in KEPT for b in parts]
    jobs += [("Blake", 0, 1.0, k, d, (3112, 9, d, len(k), b), 1) for d in BENDS for k in WHOLE for b in range(few)]
    got = {}
    with multiprocessing.get_context("fork").Pool(a.jobs) as pool:
        for key, found, tries, effect in pool.imap_unordered(one, jobs, chunksize=1):
            g = got.setdefault(key, [0, 0, 0.0])
            g[0], g[1], g[2] = g[0] + found, g[1] + tries, g[2] + effect

    print("\nA share of the listeners turns straight to the silent whale. Found in % of tries, and what one such listener adds to the effect")
    for q, title in enumerate(silent.QUESTIONS):
        for k in KEPT:
            g = {s: got["tested", q, k, s, None] for s in SHARES[q]}
            worth = sum(g[s][2] for s in SHARES[q] if s) / sum(g[s][1] * s for s in SHARES[q])
            print(f"  {title:17s} {k:20s} " + "  ".join(f"{s:.0%}: {100 * g[s][0] / g[s][1]:.0f}" for s in SHARES[q]) + f"   adds {worth:.2f}")
    for k in KEPT:
        g = got["Blake", 0, k, 0.1, None]
        print(f"  Blake Escarpment, four recorders, any silence, {k:20s} 10%: {100 * g[0] / g[1]:.0f}   adds {g[2] / g[1] / 0.1:.2f}")
    print("\nEvery listener bends its course to the silent whale by so many degrees, no further than straight to it. Mean effect")
    for where, title in (("tested", "tested recorders"), ("Blake", "Blake Escarpment")):
        for k in WHOLE:
            g = {d: got[where, 0, k, 1.0, d] for d in BENDS}
            print(f"  {title:17s} {k:20s} " + "  ".join(f"{d} degrees: {g[d][2] / g[d][1]:+.3f}" for d in BENDS))


if __name__ == "__main__":
    main()
