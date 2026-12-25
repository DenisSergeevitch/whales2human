"""Usage: python3 -I experiments/hawaii_codas_quality.py DATA_DIR TASK [--procs N] [--out DIR]

How good is hawaii-codas.csv? Hidden codas and the first two samples use the development encounters. The rules are in hawaii-codas-plan.md. Tasks:
  plant   hides codas in the recordings and counts what the finder returns: --out/hawaii-codas-planted.csv
  draw    draws the blind sample as pictures: --out/pictures/*.png, and the answers: --out/key.csv
  draw-second  the same for the second sample, which tests the column `likely`
  draw-third   the same for the other 45 detections, chosen by date: eight of them continue a development encounter
hawaii_codas_score.py then prints the numbers.
Needs numpy, scipy and flac; draw also needs matplotlib.
"""

import argparse
import csv
import multiprocessing
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hawaii_coda_effect_encounters as he  # noqa: E402
import hawaii_codas as hc  # noqa: E402

ac = hc.ac
DEVELOPMENT = ("2017-07-16", "2017-07-19", "2017-07-31", "2017-09-18", "2017-10-28")
LATE = 77164  # s on 28 October: from here to the end the first two samples and version 0.1 were one second off
KEY = "number class encounter start end delay_ms kind flags stratum hidden".split()
SEED = 1062
LEVELS = (6.0, 24.0)  # dB over noise of hidden codas
CUT = (60, 340)  # samples of a real click taken along on both sides of its peak: 1.2 and 6.8 ms
DONOR = 20.0  # dB: real codas at least this loud are hidden again, fainter, elsewhere
NEARLY = {"near clicks": 35, "three": 25, "long": 15, "slow": 15, "burst": 10}  # near misses to judge, by kind


def new_detections():
    """The rows of hawaii-codas-encounters.csv whose field encounter holds no development detection."""
    e = hc.encounters()
    used = {e[k]["field_encounter"] for k in DEVELOPMENT}
    return {k for k in e if e[k]["field_encounter"] not in used}


def check_new(names):
    """Fails if a detection called new belongs to a development encounter: by the list of field encounters of #1415, or
    because the same ship heard it less than six hours from a detection of one."""
    noaa, table = {(d["cruise"], d["detection"]): d for d in he.listed()}, hc.encounters()
    when = lambda d: [datetime.fromisoformat(d[k]) for k in ("start_utc", "end_utc")]  # noqa: E731
    of = {k: [noaa[e["cruise"], n] for n in e["detections"].split()] for k, e in table.items()}
    for k, some in of.items():
        if {d["encounter"] for d in some} != {table[k]["field_encounter"]}:
            raise ValueError(f"{k}: field_encounter differs from hawaii-coda-effect-detections.csv")
    used = {d["encounter"] for k in DEVELOPMENT for d in of[k]}
    old = [(d["cruise"], *when(d)) for d in noaa.values() if d["encounter"] in used]
    bad = []
    for k in sorted(names):
        for d in of[k]:
            a, b = when(d)
            near = any(c == d["cruise"] and max(a - y, x - b) < timedelta(hours=he.HOURS) for c, x, y in old)
            if near or d["encounter"] in used:
                bad.append(k)
    if bad:
        raise ValueError(f"not new, they continue a development encounter: {' '.join(bad)}")


def start_of(e, stem):
    return (ac.when(stem) - hc.midnight(e["encounter"])).total_seconds()


def around(data, e, stem):
    """A file with the ones before and after it in its stretch."""
    return next(x for part in hc.stretches(data, e["files"]) for x in ac.neighbours(part) if x[0] == stem)


def all_runs(data, e, pool):
    """Every run of three or more clicks of an encounter, as array_codas.table gives them, in the table's seconds."""
    out = []
    for part in hc.stretches(data, e["files"]):
        base = (ac.when(part[0]) - hc.midnight(e["encounter"])).total_seconds()
        found = pool.map(hc.minute, [(data, e["wire"], x) for x in ac.neighbours(part)], chunksize=2)
        for i, (c, *_) in enumerate(found):
            c[:, 0] += base + ac.MINUTE * i
        out += ac.table(np.concatenate([c for c, *_ in found]))
    return out


# ---------------------------------------------------------------- hidden codas


def donors(data, e, runs):
    """Sounds of up to 40 loud clean codas that the table calls likely: per coda the clicks' offsets (s), waveforms on the three hydrophones, peak
    energy of the middle click, and delay. The waveforms keep what the sea did to them on the way to each hydrophone."""
    (a, b), c, ratio = e["wire"]
    good = [r for r in runs if r[5] == "coda" and r[4] >= DONOR and r[6] <= hc.STRAY and r[1] - r[0] < 2.5]
    good = [r for r in good if abs(r[3]) < e["full"] - hc.END and not hc.echoed(r[7])]
    with (HERE / "hawaii-codas.csv").open(newline="") as f:
        likely = {r["start"] for r in csv.DictReader(f) if r["encounter"] == e["encounter"] and float(r["likely"]) >= 0.5}
    good = [r for r in good if f"{r[0]:.4f}" in likely]
    rng, out = np.random.default_rng(SEED), []
    for k in rng.permutation(len(good))[:40]:
        t0, t1, n, delay, *_, gaps = good[k]
        stem = max((s for s in e["files"] if start_of(e, s) <= t0), key=ac.when)
        at = np.concatenate([[0], np.cumsum(gaps)])
        first = t0 - start_of(e, stem)
        if first < 1 or first + at[-1] > ac.MINUTE - 1:
            continue
        x = ac.samples(data / "S08C" / f"{stem}.flac").astype(np.float32)
        y = ac.bandpass(x)
        taper = np.ones(sum(CUT), np.float32)
        taper[:20], taper[-60:] = np.linspace(0, 1, 20), np.linspace(1, 0, 60)
        waves, tops = [], []
        for u in at:
            w = []
            for ch, ms in ((a, 0.0), (b, delay / ratio), (c, delay)):
                p = round((first + u) * ac.FS) + round(ms / 1000 * ac.FS)
                w.append((x[ch, p - CUT[0] : p + CUT[1]] - x[ch, p - 400 : p + 400].mean()) * taper)
            waves.append(w)
            p = round((first + u) * ac.FS)
            tops.append(ac.uniform_filter1d((y[[a, b], p - 60 : p + 60] ** 2).mean(0), 25).max())
        out.append((at, waves, float(np.median(tops)), float(delay)))
    return out


def transplant(x, e, coda, t, level, noise):
    """Adds a real coda at time t so that its middle click is `level` dB over the noise there."""
    (a, b), c, ratio = e["wire"]
    at, waves, top, delay = coda
    size = np.sqrt(noise[int(t * ac.FS)] * 10 ** (level / 10) / top)
    for u, w in zip(at, waves, strict=True):
        for ch, ms, v in zip((a, b, c), (0.0, delay / ratio, delay), w, strict=True):
            k = round((t + u) * ac.FS) + round(ms / 1000 * ac.FS) - CUT[0]
            x[ch, k : k + len(v)] += size * v
    return t, t + at[-1], len(at), delay, level


def hide(job):
    """Hides five codas in one minute, artificial or real ones, and says what the finder makes of them."""
    data, e, stem, how, stock, seed = job
    rng = np.random.default_rng(seed)
    x = ac.audio(data, stem)
    before = ac.clicks(x.copy(), e["wire"])[0]
    count = hc.directions(before[before[:, 3] < ac.HIGH, 2]) if len(before) else 0
    times = [4 + 11 * i + rng.uniform(0, 8) for i in range(5)]
    if how == "made":
        true = ac.plant(x, e["wire"], stock, rng, times)
    else:
        noise = ac.energy(ac.bandpass(x), e["wire"][0])[1]
        true = [transplant(x, e, stock[rng.integers(len(stock))], t, rng.uniform(*LEVELS), noise) for t in times]
    c = ac.clicks(x, e["wire"])[0]
    table, out = ac.table(c), []
    for t in true:
        what = ac.recovered(table, t)
        same = [r for r in table if r[0] < t[1] + 0.05 and r[1] > t[0] - 0.05 and abs(r[3] - t[3]) < 0.3]
        best = max(same, key=lambda r: r[2], default=None)
        kind = "coda" if what == "coda" else best[5] if best else "lost"
        out.append((e["encounter"], how, count, t[4], what == "coda", kind))
    return out


def stock_wave(job):
    data, e, stem = job
    ac.wiring = lambda _: e["wire"]
    return ac.template(data, stem)


def plant(data, out, pool):
    rows = []
    for name in DEVELOPMENT:
        e = hc.encounters()[name]
        stems = list(e["files"])
        loud = donors(data, e, all_runs(data, e, pool))
        some = [stems[i] for i in np.linspace(0, len(stems) - 1, 25).round().astype(int)]
        wave = next(w for w in pool.imap(stock_wave, [(data, e, s) for s in some]) if w is not None)
        jobs = [(data, e, s, how, stock, [SEED, k, n]) for n, (how, stock) in enumerate((("made", wave), ("real", loud)))
                if n == 0 or loud for k, s in enumerate(stems) if k % 2 == 0]  # fmt: skip
        found = [r for x in pool.imap(hide, jobs, chunksize=2) for r in x]
        rows += found
        print(name, len(loud), "loud codas;", *(f"{h}: {np.mean([r[4] for r in found if r[1] == h] or [np.nan]):.3f}"
                                               for h in ("made", "real")), flush=True)  # fmt: skip
    write_planted(rows, out / "hawaii-codas-planted.csv")


def write_planted(rows, path):
    """Counts per encounter, number of directions in the minute, and 3 dB of loudness: hidden, found with every click,
    left in the table as a coda with other clicks, found only as another kind of run (the rest was lost)."""
    cells = {}
    for name, how, count, level, whole, kind in rows:
        many = "0-2" if count < 3 else "3-5" if count < 6 else "6+"
        cell = cells.setdefault((how, name, many, min(int(level // 3) * 3, 21)), [0, 0, 0, 0])
        cell[0] += 1
        cell[1 if whole else 2 if kind == "coda" else 3] += kind != "lost"
    with path.open("w", newline="") as f:
        head = "how encounter directions level_db_from hidden whole changed other_run".split()
        csv.writer(f, lineterminator="\n").writerows([head, *([*k, *v] for k, v in sorted(cells.items()))])


# ---------------------------------------------------------------- the blind sample


def sample(data, pool):
    """What the judges get: (class, encounter, start, end, delay, kind, flags, stratum) in random order, and the
    encounters and starts of ten-second windows without a mark, all within five minutes of a coda in the table."""
    rng, out = np.random.default_rng(SEED), []
    with (HERE / "hawaii-codas.csv").open(newline="") as f:
        codas = [r for r in csv.DictReader(f) if r["kind"] == "coda" and r["encounter"] in DEVELOPMENT]
    for r in codas:
        r["part"] = hc.whales(r["encounter"], float(r["start"]))
    for part in ("many", "few"):
        for clean in (True, False):
            pool_ = [r for r in codas if r["part"] == part and (set(r["flags"].split()) <= {"turning"}) == clean]
            for k in rng.permutation(len(pool_))[:35]:
                r = pool_[k]
                out.append(("coda", r["encounter"], float(r["start"]), float(r["end"]), float(r["delay_ms"]), "coda",
                            r["flags"], f"{part} {'clean' if clean else 'flagged'}"))  # fmt: skip
    near = []
    for name in DEVELOPMENT:
        near += [(name, r) for r in all_runs(data, hc.encounters()[name], pool) if r[5] in NEARLY and r[1] - r[0] <= 4]
    for kind, n in NEARLY.items():
        some = [x for x in near if x[1][5] == kind]
        for k in rng.permutation(len(some))[:n]:
            name, r = some[k]
            out.append(("near miss", name, r[0], r[1], r[3], kind, "", hc.whales(name, r[0])))
    length = [r[3] - r[2] for r in out if r[0] == "coda"]
    for what in ("hidden", "empty"):
        for k in range(20):
            name = DEVELOPMENT[k % 5]
            e = hc.encounters()[name]
            s = list(e["files"])[rng.integers(1, len(e["files"]) - 1)]
            t, span = start_of(e, s) + rng.uniform(8, 48), length[rng.integers(len(length))]
            out.append((what, name, t, t + span, rng.uniform(-0.85, 0.85) * e["full"], what, "", hc.whales(name, t)))
    windows = []
    for part in ("many", "few"):
        at = [(r["encounter"], float(r["start"])) for r in codas if r["part"] == part]
        while sum(w[2] == part for w in windows) < 20:
            name, t = at[rng.integers(len(at))]
            t += rng.uniform(-300, 300)
            inside = [s for s in hc.encounters()[name]["files"] if 0.5 < t - start_of(hc.encounters()[name], s) < 49.5]
            if inside and hc.whales(name, t) == part:
                windows.append((name, t, part))
    return [out[k] for k in rng.permutation(len(out))], [windows[k] for k in rng.permutation(len(windows))]


def second_sample():
    """Codas nobody has judged yet, to test the column `likely`, whose weights were fitted to the first sample."""
    rng, out = np.random.default_rng(SEED + 1), []
    with (HERE / "hawaii-codas-key.csv").open(newline="") as f:
        seen = {(r["encounter"], r["start"]) for r in csv.DictReader(f)}
    with (HERE / "hawaii-codas.csv").open(newline="") as f:
        codas = [r for r in csv.DictReader(f) if r["kind"] == "coda" and (r["encounter"], r["start"]) not in seen]
    codas = [r for r in codas if r["encounter"] in DEVELOPMENT]
    for part, likely, n in (("many", True, 45), ("few", True, 45), ("many", False, 20), ("few", False, 20)):
        some = [r for r in codas if hc.whales(r["encounter"], float(r["start"])) == part]
        some = [r for r in some if (float(r["likely"]) >= 0.5) == likely]
        for k in rng.permutation(len(some))[:n]:
            r = some[k]
            out.append(("coda", r["encounter"], float(r["start"]), float(r["end"]), float(r["delay_ms"]), "coda",
                        r["flags"], f"{part} {'likely' if likely else 'unlikely'}"))  # fmt: skip
    for what in ["hidden"] * 10 + ["empty"] * 10:
        name = DEVELOPMENT[rng.integers(5)]
        e = hc.encounters()[name]
        t = start_of(e, list(e["files"])[rng.integers(1, len(e["files"]) - 1)]) + rng.uniform(8, 48)
        out.append((what, name, t, t + rng.uniform(0.4, 1.5), rng.uniform(-0.85, 0.85) * e["full"], what, "", ""))
    return [out[k] for k in rng.permutation(len(out))]


def third_sample():
    """Chosen by date, not by encounter, and kept as it was judged: some rows continue a development encounter. For the
    new-encounter test use new_detections(). Codas of the other 45 detections: up to 60 with `likely` of 0.5 or more and
    30 below, at most 10 of one date. Also the rows of 28 October that the first two samples showed one second off (see
    LATE), and ten likely rows from there."""
    rng, out = np.random.default_rng(SEED + 2), []
    with (HERE / "hawaii-codas.csv").open(newline="") as f:
        table = list(csv.DictReader(f))
    codas = [r for r in table if r["encounter"] not in DEVELOPMENT]
    for likely, n in ((True, 60), (False, 30)):
        some, used = [r for r in codas if (float(r["likely"]) >= 0.5) == likely], {}
        for k in rng.permutation(len(some)):
            r, day = some[k], some[k]["encounter"][:10]
            if sum(used.values()) < n and used.get(day, 0) < 10:
                used[day] = used.get(day, 0) + 1
                out.append(("coda", r["encounter"], float(r["start"]), float(r["end"]), float(r["delay_ms"]), "coda",
                            r["flags"], "likely" if likely else "unlikely"))  # fmt: skip
    with (HERE / "hawaii-codas-minutes.csv").open(newline="") as f:
        full = {r["file"] for r in csv.DictReader(f) if r["seconds"] == "60"}
    places = sorted({r["encounter"] for r in codas})
    late = [r for r in table if r["encounter"] == "2017-10-28" and float(r["start"]) >= LATE - 1]
    judged = []
    for name in ("hawaii-codas-key.csv", "hawaii-codas-key-second.csv"):
        with (HERE / name).open(newline="") as f:
            some = [r for r in csv.DictReader(f) if r["encounter"] == "2017-10-28" and r["class"] == "coda"]
        judged += [float(r["start"]) - 1 for r in some if float(r["start"]) >= LATE]
    again = [r for r in late if any(abs(float(r["start"]) - t) < 0.01 for t in judged)]
    fresh = [r for r in late if r not in again and float(r["likely"]) >= 0.5]
    chosen = [(r, "again") for r in again] + [(fresh[k], "late likely") for k in rng.permutation(len(fresh))[:10]]
    for r, group in chosen:
        out.append(("coda", r["encounter"], float(r["start"]), float(r["end"]), float(r["delay_ms"]), "coda", r["flags"],
                    group))  # fmt: skip
    for what in ["hidden"] * 10 + ["empty"] * 10:
        e = hc.encounters()[name := places[rng.integers(len(places))]]
        files = [s for s in e["files"] if s in full]
        t = start_of(e, files[rng.integers(len(files))]) + rng.uniform(8, 48)
        out.append((what, name, t, t + rng.uniform(0.4, 1.5), rng.uniform(-0.85, 0.85) * e["full"], what, "", ""))
    return [out[k] for k in rng.permutation(len(out))]


def bearing_map(y, wire, t0, t1, mark=None):
    """Sound per direction and time from the two neighbouring hydrophones alone: correlation over 0.8 ms at each lag.
    With a lag to mark, also how loud the sound from there is over the noise (dB), every 0.5 ms."""
    (a, b), _, _ = wire
    n = int((t1 - t0) * 2000)
    lags, at = np.arange(-38, 39), np.arange(n) * (ac.FS // 2000)
    i, side = int(t0 * ac.FS), 200  # samples around, so that the 0.8 ms windows are full
    j = i + n * (ac.FS // 2000)
    front = y[a, i - side : j + side].astype(float)
    smooth = lambda v: ac.uniform_filter1d(v, 40)[side:-side]  # noqa: E731
    own, out = np.maximum(smooth(front**2), 1e-6), np.empty((len(lags), n), np.float32)
    loud, steered = np.clip(10 * np.log10(own / np.median(own)) - 2, 0, 25), []
    for k, lag in enumerate(lags):
        back = y[b, i - side + lag : j + side + lag].astype(float)
        cross = smooth(front * back)
        r = cross / np.sqrt(own * np.maximum(smooth(back**2), 1e-6))
        out[k] = np.maximum.reduceat(np.clip(r, 0, 1) ** 3 * loud, at)
        if mark is not None and abs(lag / ac.FS * 1000 - mark) < 0.031:
            steered.append(np.where(r > 0.7, cross, 0))
    out = maximum_filter1d(out, max(1, n // 300), axis=1)  # every click at least a few pixels wide
    if mark is None:
        return lags / ac.FS * 1000, out
    level = 10 * np.log10(np.maximum(np.max(steered, 0) / np.median(own), 0.1))
    return lags / ac.FS * 1000, out, np.maximum.reduceat(level, at)


def picture(job):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data, out, number, item = job
    what, name, start, end, delay, *_ = item
    e = hc.encounters()[name]
    (a, b), _, ratio = e["wire"]
    stem = max((s for s in e["files"] if start_of(e, s) <= start), key=ac.when)
    part = around(data, e, stem)
    x = ac.audio(data, *part)
    t0 = start - start_of(e, stem) + ac.MARGIN
    t1 = t0 + end - start
    truth = ""
    if what == "hidden":
        rng = np.random.default_rng([SEED, number])
        source = e if name in DEVELOPMENT else hc.encounters()[DEVELOPMENT[1]]  # elsewhere loud clicks are rare
        wave = next(w for s in list(source["files"])[::7] if (w := stock_wave((data, source, s))) is not None)
        t0, t1, n, delay, level = ac.plant(x, e["wire"], wave, rng, [t0])[0]
        truth = f"{n} clicks, {level:.1f} dB"
        start, end = start_of(e, stem) + t0 - ac.MARGIN, start_of(e, stem) + t1 - ac.MARGIN
    y = ac.bandpass(x)
    total = y.shape[1] / ac.FS
    wide = (max(0.05, t0 - 3), min(total - 0.05, t1 + 3))
    close = (max(0.05, t0 - 0.35), min(total - 0.05, t1 + 0.35))
    fig, ax = plt.subplots(5, 1, figsize=(15, 13), constrained_layout=True, height_ratios=(3, 1.5, 3, 2, 2))
    mark = delay / ratio
    for p, q, (u, v), title in ((ax[0], ax[1], wide, "3 s around"), (ax[2], ax[4], close, "close")):
        lags, m, steered = bearing_map(y, e["wire"], u, v, mark)
        p.imshow(m, aspect="auto", origin="lower", extent=(u - t0, v - t0, lags[0], lags[-1]), cmap="magma", vmin=0,
                 vmax=12, interpolation="nearest")  # fmt: skip
        p.set_ylabel("lag between hydrophones, ms")
        p.set_title(f"{number:03d}  direction, {title}", loc="left", fontsize=11)
        for side, arrow in ((u - t0, ">"), (v - t0, "<")):
            p.plot([side], [mark], arrow, color="cyan", ms=12, clip_on=False)
        level = 10 * np.log10(ac.energy(y, (a, b))[0][int(u * ac.FS) :][: 25 * len(steered)] + 1e-9)
        x_axis = np.arange(len(steered)) / 2000 + u - t0
        q.plot(x_axis, level.reshape(-1, 25).max(1), lw=0.6, color="0.7")
        q.plot(x_axis, steered, lw=0.9, color="red")
        q.set(ylabel="dB over noise", xlim=(u - t0, v - t0), ylim=(0, 40))
        for z in (p, q):
            for w in (0, t1 - t0):
                z.axvline(w, color="cyan", lw=0.8, ls=":")
    i, j = int(close[0] * ac.FS), int(close[1] * ac.FS)
    ax[3].specgram(x[a, i:j], NFFT=128, noverlap=96, Fs=ac.FS, cmap="gray_r", xextent=(close[0] - t0, close[1] - t0))
    ax[3].set(ylabel="Hz", ylim=(1000, 25000))
    ax[4].set_xlabel("s")
    fig.savefig(out / "pictures" / f"{number:03d}.png", dpi=80)
    plt.close(fig)
    return [number, what, name, f"{start:.4f}", f"{end:.4f}", f"{delay:.3f}", *item[5:], truth]


def window(job):
    """Ten seconds without any mark, for codas the finder may have missed."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    data, out, number, (name, t, _) = job
    e = hc.encounters()[name]
    stem = max((s for s in e["files"] if start_of(e, s) <= t), key=ac.when)
    x = ac.audio(data, *around(data, e, stem))
    y, u = ac.bandpass(x), t - start_of(e, stem) + ac.MARGIN
    lags, m = bearing_map(y, e["wire"], u, u + 10)
    fig, ax = plt.subplots(4, 1, figsize=(18, 13), constrained_layout=True, height_ratios=(3, 1, 3, 1))
    i = int(u * ac.FS)
    level = 10 * np.log10(ac.energy(y, e["wire"][0])[0][i : i + 10 * ac.FS] + 1e-9).reshape(-1, 50).max(1)
    for k in (0, 1):
        p, q = ax[2 * k], ax[2 * k + 1]
        p.imshow(m[:, 10000 * k : 10000 * (k + 1)], aspect="auto", origin="lower", vmin=0, vmax=12, cmap="magma",
                 extent=(5 * k, 5 * k + 5, lags[0], lags[-1]), interpolation="nearest")  # fmt: skip
        p.set(ylabel="lag between hydrophones, ms", xticks=np.arange(5 * k, 5 * k + 5.1, 0.25))
        q.plot(np.arange(5000) / 1000 + 5 * k, level[5000 * k : 5000 * (k + 1)], lw=0.6, color="k")
        q.set(xlim=(5 * k, 5 * k + 5), ylim=(-3, 40), ylabel="dB over noise")
    ax[0].set_title(f"W{number:02d}", loc="left")
    fig.savefig(out / "windows" / f"W{number:02d}.png", dpi=80)
    plt.close(fig)


def draw_new(data, out, pool, sample=None):
    (out / "pictures").mkdir(parents=True, exist_ok=True)
    rows = pool.map(picture, [(data, out, k + 1, x) for k, x in enumerate((sample or second_sample)())], chunksize=2)
    with (out / "key.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([KEY, *rows])


def draw_third(data, out, pool):
    draw_new(data, out, pool, third_sample)


def draw(data, out, pool):
    for folder in ("pictures", "windows"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    items, windows = sample(data, pool)
    pool.map(window, [(data, out, k + 1, w) for k, w in enumerate(windows)], chunksize=1)
    with (out / "windows.csv").open("w", newline="") as f:
        rows = [[f"W{k + 1:02d}", name, f"{t:.3f}", part] for k, (name, t, part) in enumerate(windows)]
        csv.writer(f, lineterminator="\n").writerows([["window", "encounter", "start", "stratum"], *rows])
    rows = pool.map(picture, [(data, out, k + 1, x) for k, x in enumerate(items)], chunksize=2)
    with (out / "key.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([KEY, *rows])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("task", choices=("plant", "draw", "draw-second", "draw-third"))
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("."))
    args = ap.parse_args()
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        {"plant": plant, "draw": draw, "draw-second": draw_new, "draw-third": draw_third}[args.task](args.data, args.out, pool)


if __name__ == "__main__":
    main()
