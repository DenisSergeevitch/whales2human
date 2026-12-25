"""Second count for codas-plan.md, written by another agent from the words of the plan, without its program.

python3 -I codas_recount.py TABLES CUTS_DIR ENCOUNTER...
TABLES holds hawaii-codas.csv, -encounters.csv, -minutes.csv. ENCOUNTER is a field_encounter such as 1706-58.
CUTS_DIR holds one <file>.npz per minute: cuts (click, hydrophone 0-5, 2000 samples at 100 kHz), who (table row from 0).
"""
import csv
import pathlib
import sys
from collections import defaultdict

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d

RATE, BEFORE, LENGTH = 100_000, 400, 2000        # rule 4: 20 ms from 4 ms before the expected arrival
OWN_S, OTHER_S, SAME_MS, APART_MS = 60, 120, 0.3, 1.0
MIN_CLICKS, QUALITY, ARRAYS_MS, DIFFER_MS = 3, 1.2, 0.1, 0.1
UPRIGHT = 17                                     # rule 11 in steps of 0.01 ms
STEPS = np.arange(160, 749, 2)                   # rule 6: 1.6 to 7.48 ms, in steps of 0.01 ms
EPS = 1e-9                                       # a value on a limit counts as on it, whatever the last binary digit
FREQ_CUT, FREQ = np.fft.rfftfreq(LENGTH, 1 / RATE), np.fft.rfftfreq(4096, 1 / RATE)
FADE = np.ones(1200)
FADE[:60] = 0.5 - 0.5 * np.cos(np.pi * np.arange(60) / 60)
FADE[-150:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(150) / 150)


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def load_runs(tables):
    """Rules 1 and 2, with the click times of rule 4 and the expected arrival at each hydrophone, in seconds."""
    array = {r["encounter"]: r for r in read(tables / "hawaii-codas-encounters.csv")}
    runs = []
    for row, r in enumerate(read(tables / "hawaii-codas.csv")):
        if {"endfire", "double"} & set(r["flags"].split()):
            continue
        a, start, delay, gaps = array[r["encounter"]], float(r["start"]), float(r["delay_ms"]), np.array(r["gaps_ms"].split(), float)
        pair, far, step = int(a["pair"].split()[0]), int(a["far"]), delay / float(a["ratio"])
        near = range(3) if pair < 3 else range(3, 6)            # hydrophones 0-2 are one array, 3-5 the other
        arrive = [(h - pair) * step if h in near else delay + (h - far) * step for h in range(6)]
        runs.append(dict(row=row, field=a["field_encounter"], encounter=r["encounter"], start=start, end=float(r["end"]),
                         delay=delay, level=float(r["level_db"]), tempo=gaps.mean(), coda=float(r["likely"]) >= 0.5,
                         times=start + np.r_[0, np.cumsum(gaps)] / 1000, arrive=np.array(arrive) / 1000))
    return runs


def candidates(runs):
    """Rule 3: every coda with at least one run that can be its own and one that can be the other, the last one first."""
    groups, found = defaultdict(list), []
    for r in sorted(runs, key=lambda r: r["start"], reverse=True):
        groups[r["encounter"]].append(r)
    for coda in (r for r in runs if r["coda"]):
        earlier = [(r, coda["start"] - r["start"], abs(r["delay"] - coda["delay"]))
                   for r in groups[coda["encounter"]] if r["end"] < coda["start"]]
        own = [r for r, ago, off in earlier if ago <= OWN_S and off <= SAME_MS + EPS]
        other = [r for r, ago, off in earlier if ago <= OTHER_S and off >= APART_MS - EPS]
        if own and other:
            found.append((coda, own, other))
    return found


def places(run, minutes):
    """Rule 4: (file, click, first sample at each hydrophone) of every click that lies in a recorded minute."""
    for click, t in enumerate(run["times"]):
        for m in minutes[run["encounter"]]:
            inside = t - float(m["start"])
            if 0 <= inside < float(m["seconds"]):
                yield m["file"], click, np.round((inside + run["arrive"]) * RATE).astype(int) - BEFORE


def correlation(cuts):
    """Rules 5 and 6, first half: one normalised correlation per click and hydrophone, lags in steps of 0.01 ms."""
    x = np.asarray(cuts, float)
    band = np.fft.irfft(np.fft.rfft(x) * ((FREQ_CUT >= 2000) & (FREQ_CUT <= 20000)), LENGTH)
    loud = uniform_filter1d(band ** 2, 30, axis=-1)
    peak = BEFORE - 80 + loud[..., BEFORE - 80:BEFORE + 81].argmax(-1)
    piece = np.take_along_axis(x, peak[..., None] + np.arange(-100, 1100), -1)
    power = np.abs(np.fft.rfft((piece - piece.mean(-1, keepdims=True)) * FADE, 4096)) ** 2
    ac = np.fft.irfft(power * ((FREQ >= 3000) & (FREQ <= 15000)), 4096)[..., :1000]
    return ac / ac[..., :1]


def spacing(ac):
    """Rule 6, second half: spacing in ms and quality of one averaged correlation."""
    y = gaussian_filter1d(np.maximum(ac, 0), 5)[STEPS]
    y = y / median_filter(y, 151, mode="mirror")
    allowed = (STEPS >= 200) & (STEPS <= 650)
    top = np.where(allowed, y, 0).argmax()
    around = slice(max(top - 8, 0), top + 9)
    rest = y[allowed & (np.abs(STEPS - STEPS[top]) > 30)].max()
    return (STEPS[around] * y[around]).sum() / y[around].sum() / 100, y[top] / rest


def voice(cuts):
    """Rules 7 and 11, or None if fewer than three clicks have sound at all six hydrophones."""
    cuts = [c for c in cuts if (np.ptp(c, axis=-1) > 0).all()]
    if len(cuts) < MIN_CLICKS:
        return None
    ac = correlation(cuts)
    mean = ac.mean((0, 1))
    ms, quality = np.round(spacing(mean), 3)
    front, rear = (round(spacing(ac[:, part].mean((0, 1)))[0], 3) for part in (slice(0, 3), slice(3, 6)))
    around = mean[round(ms * 100) - UPRIGHT:round(ms * 100) + UPRIGHT + 1]
    agree, upright = abs(front - rear) <= ARRAYS_MS + EPS, around.max() > -around.min()
    return dict(ms=ms, quality=quality, agree=agree, upright=upright, clear=bool(quality >= QUALITY and agree))


def nearer(value, own, other):
    """1 if value is nearer to own, 0 if nearer to other, None for a tie."""
    a, b = abs(value - own), abs(value - other)
    return None if abs(a - b) < EPS else int(a < b)


def score(found, voices):
    """Rules 3 (the last clear one), 8, 9, 10 and 11."""
    clear, cases = {row: v["ms"] for row, v in voices.items() if v and v["clear"]}, []
    for coda, owns, others in found:
        own, other = (next((r for r in rs if r["row"] in clear), None) for rs in (owns, others))
        if coda["row"] not in clear or not own or not other:
            continue
        mine, a, b = (clear[r["row"]] for r in (coda, own, other))
        if abs(a - b) >= DIFFER_MS - EPS:
            cases.append(dict(coda=coda["row"], own=own["row"], other=other["row"], field=coda["field"],
                              block=(coda["encounter"], int(coda["start"] // 300)), spacing=nearer(mine, a, b),
                              upright=all(voices[r["row"]]["upright"] for r in (coda, own, other)),
                              loudness=nearer(coda["level"], own["level"], other["level"]),
                              tempo=nearer(coda["tempo"], own["tempo"], other["tempo"]), time=int(own["start"] > other["start"])))
    return cases


def share(cases, key="spacing"):
    got = [c[key] for c in cases if c[key] is not None]
    return f"{sum(got)} of {len(got)}" + (f" ({100 * np.mean(got):.0f}%)" if got else "")


def per_group(cases, group):
    groups = defaultdict(list)
    for c in cases:
        if c["spacing"] is not None:
            groups[c[group]].append(c["spacing"])
    return np.array([[sum(g), len(g)] for g in groups.values()]).T


def main(tables, cuts_dir, *fields):
    tables, cuts_dir, minutes, pieces = pathlib.Path(tables), pathlib.Path(cuts_dir), defaultdict(list), defaultdict(list)
    for m in read(tables / "hawaii-codas-minutes.csv"):
        minutes[m["encounter"]].append(m)
    runs = [r for r in load_runs(tables) if r["field"] in fields]
    found = candidates(runs)
    need = {r["row"]: r for coda, own, other in found for r in [coda, *own, *other]}
    files = sorted({p[0] for r in need.values() for p in places(r, minutes)})
    for name in files:
        with np.load(cuts_dir / f"{name}.npz", allow_pickle=False) as z:
            for cut, row in zip(z["cuts"], z["who"].reshape(len(z["cuts"]), -1)[:, 0]):
                pieces[int(row)].append(cut)
    voices = {row: voice(pieces[row]) for row in need}
    cases, ok = score(found, voices), [v for v in voices.values() if v]
    print(f"runs {len(runs)}, codas {sum(r['coda'] for r in runs)}, candidate codas {len(found)}, runs needed {len(need)}, minutes {len(files)}")
    print(f"with three clicks {len(ok)}, quality {sum(v['quality'] >= QUALITY for v in ok)}, arrays agree {sum(v['agree'] for v in ok)}, "
          f"upright {sum(v['upright'] for v in ok)}, clear {sum(v['clear'] for v in ok)}, cases {len(cases)}")
    for field in fields:
        mine = [c for c in cases if c["field"] == field]
        print(f"{field}: candidates {sum(c[0]['field'] == field for c in found)}, " + ", ".join(f"{k} {share(mine, k)}" for k in ("spacing", "loudness", "tempo", "time")))
    if cases:
        print("all: " + ", ".join(f"{k} {share(cases, k)}" for k in ("spacing", "loudness", "tempo", "time")))
        print("spacing where loudness is wrong:", share([c for c in cases if c["loudness"] == 0]),
              "| where the other whale called last:", share([c for c in cases if c["time"] == 0]),
              "| where all three runs are upright:", share([c for c in cases if c["upright"]]))
        rng, (right, n), (enc_right, enc_n) = np.random.default_rng(1), per_group(cases, "block"), per_group(cases, "field")
        swapped = np.where(rng.random((20_000, len(n))) < 0.5, right, n - right).sum(1)
        print(f"own and other swapped in {len(n)} blocks: as many right or more in {np.mean(swapped >= right.sum()):.4f} of 20,000 draws")
        pick = rng.integers(0, len(enc_n), (10_000, len(enc_n)))
        low, high = np.percentile(enc_right[pick].sum(1) / enc_n[pick].sum(1), [2.5, 97.5])
        print(f"whole encounters drawn: 95% limits {low:.3f} to {high:.3f}; encounters with three cases or more: {sum(enc_n >= 3)}")
    return found, voices, cases


if __name__ == "__main__":
    main(*sys.argv[1:])
