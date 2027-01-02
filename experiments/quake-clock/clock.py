"""Are the clocks of the recorders off eastern Canada UTC? Earthquakes tell. See plan.md. Needs numpy.

  python3 -I clock.py LEVELS known     stations 14, 15 and 19, on which the rule was made
  python3 -I clock.py LEVELS score     stations 13, 16 and 17, once, after the plan is public

LEVELS holds the twelve files of sound levels named in inputs.sha256.
"""
import csv
import datetime as dt
import hashlib
import pathlib
import sys
import warnings

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ZERO = dt.datetime(2015, 8, 1)
PLACE = {"386": ("13", 55.22797, -54.19047), "507": ("13", 55.22797, -54.19012), "376": ("14", 53.01567, -53.46022), "504": ("14", 53.01567, -53.46050),
         "377": ("15", 50.41327, -49.19638), "506": ("15", 50.41327, -49.19592), "384": ("16", 44.19230, -53.27441), "510": ("16", 44.19273, -53.27477),
         "383": ("17", 44.97141, -48.73373), "505": ("17", 44.97141, -48.73358), "385": ("19", 48.72873, -49.38087), "509": ("19", 48.38020, -46.52543)}
KNOWN = "376 504 377 506 385 509".split()
ASKED = "386 507 384 510 383 505".split()
BANDS = "Ddec10Hz", "Ddec13Hz"
SPEED = 1.48  # km/s in the sea
HALF = 60  # minutes either way for the usual level
LAGS = np.arange(-720, 721)  # minutes: file name less UTC
NEAR, FAR, ENOUGH, LEAD = 5, 10, 4.5, 1.0
TURNS, SEED = 200, 20270102


def minutes(text):
    return (dt.datetime.fromisoformat(text) - ZERO).total_seconds() / 60


def quakes():
    rows = list(csv.DictReader(open(HERE / "quakes.csv")))
    return np.array([(minutes(r["time_utc"].rstrip("Z")), float(r["latitude"]), float(r["longitude"])) for r in rows])


def levels(folder, device):
    """Level in the two lowest bands for every minute since ZERO, by the clock of the files."""
    path = next(pathlib.Path(folder).glob(f"*AMAR{device}.1.8000*.csv"))
    sums = dict(reversed(line.split()) for line in open(HERE / "inputs.sha256"))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sums[path.name], "another version of " + path.name
    with open(path, newline="") as lines:
        rows = csv.reader(lines)
        head = next(rows)
        columns = [head.index(b) for b in BANDS]
        read = [(minutes(r[0]), *(float(r[i]) for i in columns)) for r in rows]
    t, power = np.array([r[0] for r in read]), np.sum(10 ** (np.array([r[1:] for r in read]) / 10), axis=1)
    x = np.full(int(t.max()) + 2000, np.nan)
    x[np.round(t).astype(int)] = 10 * np.log10(power)
    return x


def arrivals(q, lat, lon):
    a, b, c, d = map(np.radians, (lat, lon, q[:, 1], q[:, 2]))
    h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2
    return q[:, 0] + 2 * 6371 * np.arcsin(np.sqrt(h)) / SPEED / 60


def stand_out(x):
    """For each minute: the loudest of five, 1 before to 3 after, over the usual of 121, in robust units, -3 to 6."""
    out = np.full(len(x), np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(x, 2 * HALF + 1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for first in range(0, len(windows), 20000):
            w = windows[first:first + 20000]
            usual = np.nanmedian(w, 1)
            spread = 1.4826 * np.nanmedian(np.abs(w - usual[:, None]), 1) + 0.5
            out[first + HALF:first + HALF + len(w)] = np.clip((np.nanmax(w[:, HALF - 1:HALF + 4], 1) - usual) / spread, -3, 6)
    return out


def at_lags(score, at):
    """One row for each earthquake whose whole day of lags lies inside the record."""
    i = np.round(at[:, None] + LAGS).astype(int)
    return score[i[(i[:, 0] >= HALF) & (i[:, -1] + HALF < len(score))]]


def curve(rows):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = np.nanmean(rows, 0)
    return (m - np.median(m)) / (1.4826 * np.median(np.abs(m - np.median(m))))


def judge(z):
    """Best lag, its height, and the best more than 10 minutes from it. Clear if high enough and well ahead."""
    k = int(np.argmax(z))
    rest = z[np.abs(LAGS - LAGS[k]) > FAR].max()
    return int(LAGS[k]), z[k], rest, bool(z[k] >= ENOUGH and z[k] - rest >= LEAD)


def answer(lag, clear):
    return "UTC" if clear and abs(lag) <= NEAR else f"ANOTHER CLOCK, {lag / 60:+.2f} h" if clear else "NOT CLEAR"


def run(folder, devices):
    q = quakes()
    for device in devices:
        station, lat, lon = PLACE[device]
        x, at = levels(folder, device), arrivals(q, lat, lon)
        score = stand_out(x)
        rows = at_lags(score, at)
        lag, high, rest, clear = judge(curve(rows))
        used = int(np.isfinite(rows[:, 720 - 5:720 + 6]).any(1).sum())
        # the same earthquakes at wrong days: how often does anything come out clear, and how often near 0?
        rng, wrong, zero = np.random.default_rng(SEED), 0, 0
        for _ in range(TURNS):
            days = rng.integers(3, 41, len(at)) * rng.choice([-1, 1], len(at))
            r = judge(curve(at_lags(score, at + 1440 * days)))
            wrong, zero = wrong + r[3], zero + (r[3] and abs(r[0]) <= NEAR)
        print(f"station {station}, AMAR{device}: {used:3d} earthquakes with sound near 0, best at {lag:+4d} min, height {high:4.1f}, best elsewhere {rest:3.1f} -> {answer(lag, clear)}."
              f" Wrong days: clear anywhere {wrong}, near 0 {zero} of {TURNS}", flush=True)


if __name__ == "__main__":
    run(sys.argv[1], {"known": KNOWN, "score": ASKED}[sys.argv[2]])
