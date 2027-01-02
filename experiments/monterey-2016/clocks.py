"""Rows that a machine has made: finds that keep the beat of one clock for minutes. From the authors' tables, without sound

    python3 clocks.py try TABLES.zip                 what the search sees: clocks laid into real days, and days with nothing regular left
    python3 clocks.py find TABLES.zip IN [PROCESSES] all days. Writes clocks.csv

A whale clicks regularly but not like a clock: its pace wanders by some percent from click to click, so after some clicks the beat is lost. A machine keeps it, also across a pause. We take 256 s at a time, every 128 s. If n finds keep one beat, the spectrum of their times has a sharp line at this beat and at all its multiples. We add up the first 20.
"""

import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.fft

import chance
import detector as d

HERE = pathlib.Path(__file__).resolve().parent
LONG, BIN, LINES = 256, 0.002, 20
N = int(LONG / BIN)
BEATS = np.arange(0.47, 2.67, 1e-4)  # a second: periods of 0.375 to 2.13 s, those that the authors' rule lets through
AT = np.rint(np.outer(np.arange(1, LINES + 1), BEATS) * LONG).astype(np.int32)
LEAST, STRONG = 20, 10  # finds in a window, and the strength from which we call it a clock
NEAR = 0.01  # s: a find this close to the beat keeps it


def beats(t):
    """The beats among the finds of one window that are strong enough, at most five: strength and period. Finds at random give strength 1"""
    x = np.bincount((t / BIN).astype(int), minlength=N)[:N].astype(np.float32)
    p = np.abs(scipy.fft.rfft(x)) ** 2 / len(t)
    s = p[AT].mean(axis=0)
    out = []
    while len(out) < 5:
        i = int(np.argmax(s))
        if s[i] < STRONG:
            break
        out.append((float(s[i]), 1 / BEATS[i]))
        s[max(0, i - 40) : i + 41] = 0
    return out


def clocks_of(t):
    """The clocks of a day as (begin of the window, strength, period)"""
    out = []
    for a in np.arange(0, 86400 - LONG / 2, LONG / 2):
        i, j = np.searchsorted(t, (a, a + LONG))
        if j - i >= LEAST:
            out += [(a, *b) for b in beats(t[i:j] - a)]
    return out


def keeps(x, period):
    """Do four of five finds of a row stand within 10 ms of one beat, or of its half, third or fourth part?"""
    for part in (1, 2, 3, 4):
        p = period / part
        off = x - np.angle(np.exp(2j * np.pi * x / p).sum()) / 2 / np.pi * p
        if p >= 0.15 and (np.abs((off + p / 2) % p - p / 2) < NEAR).mean() >= 0.8:
            return True
    return False


def rows(t):
    """First and last find of each row that the authors' rule lets through"""
    q = np.diff(t)
    q = np.round(np.where(q < 0.4, np.nan, q) / 0.25) * 0.25
    out, i = [], 0
    while i < len(q):
        j = i
        while j + 1 < len(q) and q[j + 1] == q[i]:
            j += 1
        if j - i + 1 >= 6 and 0.5 <= q[i] <= 2:
            out.append((i, j + 1))
        i = j + 1
    return out


def judge(t):
    """Rows of a day, how many of them keep the beat of a clock, minutes with a clock, the period of the strongest"""
    w, r = clocks_of(t), rows(t)
    on = sum(any(a <= (t[i] + t[j]) / 2 < a + LONG and keeps(t[i : j + 1], period) for a, _, period in w) for i, j in r)
    return len(r), on, round(len({a for a, _, _ in w}) * LONG / 2 / 60, 1), round(max(w, key=lambda x: x[1])[2], 4) if w else None


def times(day):
    k = d.OLD if day[:4] == "2016" else d.NEW
    start = np.sort(chance.TABLES.finds(day, k)[0])
    return d.begin(start, k), start, k


def one(day):
    return day, *judge(times(day)[0])


def attempt():
    """Clocks and whales laid into 60 real days without rows: how many of their rows are called a clock? A whale keeps its pace, but each distance is some percent longer or shorter than the last"""
    r = np.random.default_rng(12)
    quiet = []
    for day in r.permutation(sorted(chance.TABLES.names)):
        t = times(day)[0]
        if len(t) >= 500 and not d.whales(t):
            quiet.append(t)
        if len(quiet) == 60:
            break
    for name, wander in (("a clock", 0), ("a whale whose distances change by 0.5%", 0.005), ("1%", 0.01), ("2%", 0.02), ("4%", 0.04)):
        for minutes, heard in ((1, 1), (1, 0.7), (5, 1), (5, 0.7)):
            seen = made = 0
            for t in quiet:
                period = r.uniform(0.5, 2)
                gaps = period * np.exp(np.cumsum(r.normal(0, wander, int(60 * minutes / period))))
                beats = r.uniform(3600, 80000) + np.cumsum(gaps[(gaps > 0.4) & (gaps < 2.1)])
                beats = beats[r.random(len(beats)) < heard]
                got = judge(np.sort(np.r_[t, beats + r.normal(0, 0.003, len(beats))]))
                made, seen = made + got[0], seen + got[1]
            print(f"{name}, {minutes} minutes, {100 * heard:.0f}% of the clicks heard: {seen} of {made} rows called a clock")


if __name__ == "__main__":
    chance.tables(sys.argv[2])
    if sys.argv[1] == "try":
        attempt()
    else:
        with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4, chance.tables, sys.argv[2:3]) as pool:
            q = pd.DataFrame(pool.imap(one, sorted(chance.TABLES.names), chunksize=20), columns=["date", "rows", "on_a_clock", "minutes_with_a_clock", "period"]).set_index("date")
        q["published"] = pd.read_csv(pathlib.Path(sys.argv[3]) / "presence.csv").set_index("date").yn
        q.to_csv(HERE / "clocks.csv")
        assert ((q.rows > 0) == (q.published > 0)).all()
        print("year  days  with whales as published  days with a clock  rows, of them on a clock  days whose rows are all on a clock  share without them")
        for y, g in q.groupby(q.index.str[:4]):
            alone = (g.rows > 0) & (g.on_a_clock == g.rows)
            print(
                f"{y}  {len(g):4}  {int(g.published.sum()):5} ({100 * g.published.mean():.1f}%)  {int((g.minutes_with_a_clock > 0).sum()):5}  {int(g.rows.sum()):6,}  {100 * g.on_a_clock.sum() / g.rows.sum():4.1f}%  {int(alone.sum()):5}  {100 * (g.published.sum() - alone.sum()) / len(g):.1f}%"
            )
