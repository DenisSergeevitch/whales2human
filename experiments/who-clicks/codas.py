"""Which of two whales made this coda? The spacing of the pulses inside its clicks, checked by direction, off Hawaii.

python3 -I codas.py TABLES FOLDER selftest|count|depth|power|fetch|measure|score ENCOUNTER ... [--procs N]

TABLES is the folder experiments/ of this repository: hawaii-codas.csv, -encounters.csv and -minutes.csv of T-1539 and three
checksum lists. FOLDER receives cuts/ (20 ms round each click at six hydrophones) and codas-voices.csv. The sound itself is
deleted after cutting. ENCOUNTER is a field_encounter: 1706-58 (tuning) or `test` (the seven others).
Rules are numbered as in codas-plan.md. Needs numpy, scipy, soundfile and curl; `count`, `power` and `score` need numpy alone.
"""
import csv
import datetime
import hashlib
import multiprocessing
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

TEST = ("1706-41", "1706-77", "1706-121", "1706-168", "1705-97", "1706-285", "1705-264")
BUCKET = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/"
OWN, OTHER, SAME, APART = 60, 120, .3, 1.        # s, s, ms, ms (rule 3)
CLEAR, AGREE, LEAST = 1.2, .1, .1                # quality, ms, ms (rules 7 and 8)
FS = 100000                                      # one sample is .01 ms
LAG = np.arange(160, 749, 2)                     # in samples (rule 6)


def runs(tables, wanted):
    """Rules 1, 2 and 4: the runs of the wanted encounters, with their file, click times and expected lag at each hydrophone."""
    enc = {r["encounter"]: r for r in csv.DictReader((tables / "hawaii-codas-encounters.csv").open())}
    minutes = {}
    for r in csv.DictReader((tables / "hawaii-codas-minutes.csv").open()):
        minutes.setdefault(r["encounter"], []).append((float(r["start"]), r["file"]))
    out = []
    for n, r in enumerate(csv.DictReader((tables / "hawaii-codas.csv").open())):
        e = enc[r["encounter"]]
        if e["field_encounter"] not in wanted or {"endfire", "double"} & set(r["flags"].split()):
            continue
        ms = sorted(minutes[r["encounter"]])
        t, d = float(r["start"]), float(r["delay_ms"])
        start, file = ms[np.searchsorted([m[0] for m in ms], t, "right") - 1]
        a, far, step = int(e["pair"].split()[0]), int(e["far"]), d / float(e["ratio"])
        near = range(3) if a < 3 else range(3, 6)
        gaps = [float(g) / 1000 for g in r["gaps_ms"].split()]
        out.append(dict(row=n, field=e["field_encounter"], enc=r["encounter"], t=t, end=float(r["end"]), d=d, db=float(r["level_db"]),
                        tempo=float(np.mean(gaps)), coda=float(r["likely"]) >= .5, block=f"{r['encounter']} {int(t // 300)}",
                        file=file, at=t - start + np.r_[0, np.cumsum(gaps)],
                        lag=[(k - a) * step if k in near else d + (k - far) * step for k in range(6)]))
    return sorted(out, key=lambda c: (c["enc"], c["t"]))


def before(some, m):
    """Rule 3: the earlier runs from the coda's own direction and those from another one, in order of time."""
    past = [c for c in some if c["enc"] == m["enc"] and c["end"] < m["t"]]
    return ([c for c in past if m["t"] - c["t"] <= OWN and round(abs(c["d"] - m["d"]), 3) <= SAME],
            [c for c in past if m["t"] - c["t"] <= OTHER and round(abs(c["d"] - m["d"]), 3) >= APART])


def needed(some):
    use = {}
    for m in some:
        own, other = before(some, m) if m["coda"] else ((), ())
        if own and other:
            use |= {c["row"]: c for c in (m, *own, *other)}
    return sorted(use.values(), key=lambda c: (c["enc"], c["t"]))


def fetch(job):
    """Rule 4: one minute of sound, cut and thrown away."""
    import soundfile as sf
    from scipy.signal import resample_poly
    folder, file, digest, name, some = job
    out, raw = folder / "cuts" / f"{file}.npz", folder / f"{file}.flac"
    if out.exists():
        return 0
    subprocess.run(["curl", "-sSf", "--retry", "3", "-o", str(raw), BUCKET + name], check=True)
    if hashlib.new("md5" if len(digest) == 32 else "sha256", raw.read_bytes()).hexdigest() != digest:
        raise ValueError(f"checksum mismatch for {name}")
    size, (x, fs) = raw.stat().st_size, sf.read(raw, dtype="int16", always_2d=True)
    os.remove(raw)
    cuts, who = [], []
    for c in some:
        for t in c["at"]:
            got = np.zeros((6, 2000), np.float32)
            for k in range(6):
                a = round((t + c["lag"][k] / 1000 - .004) * fs)
                if a >= 200 and a + 10200 <= len(x):
                    got[k] = resample_poly(x[a - 200: a + 10200, k].astype(float), 1, 5)[40:2040]
            if (np.abs(got).max(1) > 0).all():
                cuts.append(got)
                who.append(c["row"])
    np.savez_compressed(out, cuts=np.array(cuts, np.float32).reshape(-1, 6, 2000), who=np.array(who, int))
    return size


def recut(x):
    """Rule 5: from 1 ms before to 11 ms after the strongest 0.3 ms, for one click at some hydrophones."""
    f = np.fft.rfftfreq(2000, 1 / FS)
    e = np.fft.irfft(np.fft.rfft(x) * ((f >= 2000) & (f <= 20000)), 2000) ** 2
    e = np.array([np.convolve(v, np.ones(30) / 30, "same") for v in e])
    p = 320 + e[:, 320:481].argmax(1)
    y = np.array([v[k - 100: k + 1100] for v, k in zip(x, p)])
    fade = np.ones(1200)
    fade[:60], fade[-150:] = .5 - .5 * np.cos(np.pi * np.arange(60) / 60), .5 + .5 * np.cos(np.pi * np.arange(150) / 150)
    return (y - y.mean(1, keepdims=True)) * fade


def curve(y):
    """Rule 6: each cut correlated with itself between 3 and 15 kHz, averaged; one value per .01 ms."""
    f = np.fft.rfftfreq(4096, 1 / FS)
    a = np.fft.irfft(np.abs(np.fft.rfft(y.reshape(-1, 1200), 4096)) ** 2 * ((f >= 3000) & (f <= 15000)), 4096)
    return (a / a[:, :1]).mean(0)[:1200]


def spacing(a):
    """Rule 6: spacing in ms and its quality."""
    from scipy.ndimage import gaussian_filter1d, median_filter
    h = gaussian_filter1d(np.maximum(a, 0), 5)[LAG]
    h = h / np.maximum(median_filter(h, 151, mode="mirror"), 1e-9)
    g = np.where((LAG >= 200) & (LAG <= 650), h, 0)
    k = int(g.argmax())
    w = slice(max(0, k - 8), k + 9)
    return round(float((LAG[w] * h[w]).sum() / h[w].sum() / 100), 3), round(float(h[k] / max(g[abs(np.arange(len(LAG)) - k) > 15].max(), 1e-9)), 3)


def upright(a, ms):
    """Rule 11: near the spacing the curve reaches higher above zero than below."""
    lobe = a[round(ms * 100) - 17: round(ms * 100) + 18]
    return int(lobe.max() > -lobe.min())


def third(a, ms):
    """Rule 12: share of the other lags from 4 to 9.5 ms at which the curve is lower than at twice the spacing."""
    from scipy.ndimage import maximum_filter1d, median_filter
    from scipy.signal import hilbert
    if ms >= 4.75:
        return np.nan
    e = np.abs(hilbert(np.r_[a, np.zeros(200)]))[:1200]
    e = maximum_filter1d(e / np.maximum(median_filter(e, 151, mode="nearest"), 1e-9), 17)
    twice, lag = round(200 * ms), np.arange(400, 951)
    return float((e[lag[(abs(lag - twice) > 30) & (abs(lag - round(100 * ms)) > 30)]] < e[twice]).mean())


def bands(y):
    """Rule 10, spectrum: the strongest pulse alone, 18 bands of 1 kHz from 2 to 20 kHz, dB from their mean."""
    f, window = np.fft.rfftfreq(1024, 1 / FS), np.zeros(300)
    window[20:250] = np.hanning(230)
    p = np.abs(np.fft.rfft(y[..., :300] * window, 1024)) ** 2
    p = (p / p.sum(-1, keepdims=True)).mean((0, 1))
    b = 10 * np.log10([p[(f >= k) & (f < k + 1000)].mean() for k in range(2000, 20000, 1000)])
    return b - b.mean()


def voice(row, cuts):
    """One line of codas-voices.csv."""
    y = np.array([recut(c) for c in cuts])
    a = curve(y)
    ms, quality = spacing(a)
    return [row, len(y), ms, quality, spacing(curve(y[:, :3]))[0], spacing(curve(y[:, 3:]))[0], upright(a, ms),
            f"{third(a, ms):.3f}", *(f"{b:.2f}" for b in bands(y))]


def measure(path):
    z = np.load(path)
    return [voice(row, z["cuts"][z["who"] == row]) for row in np.unique(z["who"]) if (z["who"] == row).sum() >= 3]


def limits(top, bottom, unit, rng, draws=10000):
    """95% limits of a share when whole units are drawn with replacement."""
    u = np.unique(unit, return_inverse=True)[1]
    a, b = np.bincount(u, top), np.bincount(u, bottom)
    pick = rng.integers(len(a), size=(draws, len(a)))
    return np.percentile(a[pick].sum(1) / np.maximum(b[pick].sum(1), 1), [2.5, 97.5])


def chance(x, block, rng, draws=20000):
    """Own and other swapped together within blocks of five minutes."""
    each = np.bincount(np.unique(block, return_inverse=True)[1], x)
    return (np.sum((rng.choice([-1, 1], (draws, len(each))) * each).sum(1) >= each.sum()) + 1) / (draws + 1), each


def enough(where):
    return len(where) >= 30 and sum(n >= 3 for n in Counter(where).values()) >= 4


def say(x):
    x = np.asarray(x)
    return f"{(x > 0).sum()} of {(x != 0).sum()}" + (f" ({(x > 0).sum() / (x != 0).sum():.0%})" if (x != 0).any() else "")


def score(some, voices, brief=False):
    """Rules 7 to 12 and the decision; brief for the made echoes."""
    keys = ("v", "quality", "front", "rear", "upright", "third")
    read = [c | dict(zip(keys, voices[c["row"]])) | {"bands": voices[c["row"]][6:]} for c in some if c["row"] in voices]
    ok = [c for c in read if c["quality"] >= CLEAR and round(abs(c["front"] - c["rear"]), 3) <= AGREE]
    cases, alike = [], 0
    for m in ok:
        own, other = before(ok, m) if m["coda"] else ((), ())
        if own and other:
            if round(abs(own[-1]["v"] - other[-1]["v"]), 3) >= LEAST:
                cases.append((own[-1], other[-1], m))
            else:
                alike += 1
    print(f"runs needed {len(some)}, with three clicks {len(read)}, quality {CLEAR} or more {sum(c['quality'] >= CLEAR for c in read)}, clear {len(ok)}; "
          f"codas that may give a case {sum(m['coda'] and all(before(some, m)) for m in some)}, cases {len(cases)}, left out because the two earlier spacings are alike {alike}")
    if not cases:
        return
    far = {"spacing": lambda a, m: abs(a["v"] - m["v"]), "loudness": lambda a, m: abs(a["db"] - m["db"]), "tempo": lambda a, m: abs(a["tempo"] - m["tempo"]),
           "time": lambda a, m: m["t"] - a["t"], "spectrum": lambda a, m: float(np.linalg.norm(a["bands"] - m["bands"]))}
    right = {n: np.array([np.sign(round(f(j, m) - f(i, m), 6)) for i, j, m in cases]) for n, f in far.items()}
    main, rng = right["spacing"], np.random.default_rng(1)
    where, block = np.array([m["field"] for *_, m in cases]), np.array([m["block"] for *_, m in cases])
    names = [e for e in ("1706-58", *TEST) if e in where]
    double = np.array([c["third"] for c in ok if c["third"] == c["third"]])
    pulses = f"  third pulse: {np.mean(double > .5):.0%} of {len(double)} clear runs stand higher at twice their spacing than at half of the other lags, median {np.median(double):.2f}"
    must = {"loudness is wrong": right["loudness"] < 0, "the other whale called last": right["time"] < 0,
            "all three runs are upright": np.array([all(c["upright"] for c in t) for t in cases]),
            "all three show the third pulse (.9 or more)": np.array([all(c["third"] >= .9 for c in t) for t in cases])}
    if brief:
        print(f"  spacing right {say(main)}; all three upright {say(main[must['all three runs are upright']])}; all three with the third pulse {say(main[must['all three show the third pulse (.9 or more)']])}")
        print(pulses)
        return
    for n, x in right.items():
        print(f"  {n:9s} right {say(x):18s} " + "  ".join(f"{e} {say(x[where == e])}" for e in names))
    unit = where if len(names) > 1 else block
    low, high = limits(main > 0, main != 0, unit, rng)
    p, each = chance(main, block, rng)
    print(f"  95% limits, whole {'encounters' if len(names) > 1 else 'blocks of five minutes'} drawn: {low:.1%} to {high:.1%}")
    print(f"  chance, own and other swapped in {len(each)} blocks of five minutes: p = {p:.4f}; blocks with more right than wrong {(each > 0).sum()}, less {(each < 0).sum()}")
    print(pulses)
    for n, g in must.items():
        print(f"  spacing right where {n}: {say(main[g])}")
    for n in list(right)[1:]:
        gap = (main - right[n]) / 2
        print(f"  spacing minus {n}: {gap.mean():+.2f}, 95% limits " + " to ".join(f"{v:+.2f}" for v in limits(gap, np.ones(len(gap)), unit, rng))
              + f"; spacing right where {n} is wrong {say(main[right[n] < 0])}")
    v = np.array([[c["v"] for c in t] for t in cases])
    common = max(v[:, 2], key=lambda s: ((abs(v[:, 2] - s) <= .08).sum(), s))
    pair = list(zip(v[:, 0].round(1), v[:, 1].round(1), block))
    age = np.array([m["t"] - i["end"] for i, _, m in cases])
    nearest = abs(v[:, :2] - v[:, 2:]).min(1).round(3)
    largest = max(names, key=lambda e: (where == e).sum())
    also = {"loudness, tempo and time are all wrong": (right["loudness"] < 0) & (right["tempo"] < 0) & (right["time"] < 0),
            "both earlier runs are codas too": np.array([i["coda"] and j["coda"] for i, j, _ in cases]),
            "the own run ended up to 15 s before": age <= 15, "the own run ended more than 15 s before": age > 15,
            "the coda lies within .1 ms of one of the two": nearest <= .1, "the coda lies within .1 ms of neither": nearest > .1,
            f"no run lies within .08 ms of the commonest spacing, {common:.2f} ms": (abs(v - common) > .08).all(1),
            "each pair of spacings (.1 ms) counts once in a block": np.array([q not in pair[:k] for k, q in enumerate(pair)]),
            f"the largest encounter, {largest}, is left out": where != largest}
    for n, g in also.items():
        print(f"  spacing right where {n}: {say(main[g])}")
    print("  coda read at the rear three hydrophones, earlier runs at the front three:",
          say(np.array([np.sign(round(abs(j["front"] - m["rear"]) - abs(i["front"] - m["rear"]), 3)) for i, j, m in cases])))
    print(f"  within .1 ms of the coda: own {(abs(v[:, 0] - v[:, 2]).round(3) <= .1).mean():.0%}, other {(abs(v[:, 1] - v[:, 2]).round(3) <= .1).mean():.0%}")
    part = lambda x: f"{np.mean(x):.0%} of {len(x)}" if x else "none of 0"  # noqa: E731
    for a, b in ((0, 10), (10, 30), (30, 60), (300, 900)):
        same, apart = [], []
        for k, m in enumerate(ok):
            for c in ok[:k]:
                if c["enc"] == m["enc"] and a <= m["t"] - c["end"] < b:
                    turn = round(abs(c["d"] - m["d"]), 3)
                    (same if turn <= SAME else apart if turn >= APART else []).append(round(abs(c["v"] - m["v"]), 3) <= .1)
        print(f"  clear runs {a} to {b} s apart with spacings within .1 ms: {part(same)} pairs from one direction, {part(apart)} from two")
    if len(names) > 1:
        checks = {"size": enough(where), "lower limit above 50%": low > .5, "chance at most .01": p <= .01, "third pulse in 70%": np.mean(double > .5) >= .7,
                  **{n: (main[g] > 0).sum() > (main[g] < 0).sum() for n, g in must.items()}}
        print("  what decides: " + "; ".join(f"{n} {'yes' if y else 'NO'}" for n, y in checks.items()))
        print("  the rule", "HOLDS" if all(checks.values()) else "FAILS" if checks["size"] and high < .65 else "is UNDECIDED")


def power(use, clear, apart, tries=500):
    """How often size, limit and chance are met, on the real times and directions, if a clear run is a matter of luck."""
    rng = np.random.default_rng(3)
    luck = lambda p, rho: rng.beta(p * (1 / rho - 1), (1 - p) * (1 / rho - 1))  # noqa: E731
    for p in (.5, .6, .7, .75, .8):
        holds, fails, size, many = 0, 0, 0, []
        for _ in range(tries):
            ok = [c for c in use if rng.random() < clear]
            some = [m for m in ok if m["coda"] and all(before(ok, m)) and rng.random() < apart]
            many.append(len(some))
            where, block = [m["field"] for m in some], [m["block"] for m in some]
            if not enough(where):
                continue
            by_enc = {e: np.clip(luck(p, .05), .02, .98) for e in sorted(set(where))}
            by_block = {b: luck(by_enc[e], .2) for b, e in sorted(set(zip(block, where)))}
            x = np.array([1 if rng.random() < by_block[b] else -1 for b in block])
            low, high = limits(x > 0, x != 0, where, rng, 1000)
            good = low > .5 and chance(x, block, rng, 1000)[0] <= .01
            holds, fails, size = holds + good, fails + (not good and high < .65), size + 1
        print(f"  right in {p:.0%}: holds in {holds / tries:.0%}, fails in {fails / tries:.0%}, enough cases in {size / tries:.0%}; cases {np.percentile(many, [5, 50, 95]).round().astype(int).tolist()} (5, 50, 95%)", flush=True)


def depths(use, folder):
    """Depth in m of the front and the rear array at each run, median over 11 s, from NOAA's tables."""
    log, out = {}, {}
    for cruise, ship, digest in (("1706", "Sette", "cadea9bff115e40bc0bffc93e062ed21"), ("1705", "Lasker", "29307956426dc8d55c1ef850e7661eb6")):
        if any(c["field"].startswith(cruise) for c in use):
            path = folder / f"DCLDE_{ship}ArrayDepth.csv"
            if not path.exists():
                subprocess.run(["curl", "-sSf", "-o", str(path), f"{BUCKET}metadata/{path.name}"], check=True)
            if hashlib.md5(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"checksum mismatch for {path.name}")
            for utc, _, front, rear in list(csv.reader(path.open()))[1:]:
                try:
                    log[cruise, datetime.datetime.strptime(utc, "%m/%d/%Y %H:%M:%S")] = float(front), float(rear)
                except ValueError:
                    continue
    for c in use:
        t = datetime.datetime.fromisoformat(c["enc"][:10]) + datetime.timedelta(seconds=round(c["t"]))
        near = [(c["field"][:4], t + datetime.timedelta(seconds=s)) for s in range(-5, 6)]
        out[c["row"]] = np.median([log[k] for k in near if k in log], 0)
    return out


def depth(use, folder):
    """An echo from the surface above the array comes later the deeper the hydrophone. How far apart would the two arrays hear one of 4 ms?"""
    deep = depths(use, folder)
    for e in sorted({c["field"] for c in use}):
        gap = np.array([4 * (max(deep[c["row"]]) / min(deep[c["row"]]) - 1) for c in use if c["field"] == e])
        print(f"  {e}: an echo 4 ms late at the shallower array comes {np.median(gap):.2f} ms later at the other (middle run); .1 ms or less in {(gap <= .1).sum()} of {len(gap)} runs")


def selftest():
    """Made clicks, 100 runs each: a real second pulse is read; no pulse and an echo at the depths of the arrays are not clear; an upside-down copy is seen as such."""
    rng, t, n = np.random.default_rng(0), np.arange(150) / FS, 100
    for hz, fade in ((8000, .00008), (3500, .0003)):
        pulse = np.sin(2 * np.pi * hz * t) * np.exp(-t / fade)

        def share(second, rear=4.2):
            good = up = 0
            for _ in range(n):
                y = rng.normal(0, .05, (5, 6, 2000))
                y[..., 400:550] += pulse
                for k in range(6):
                    s = 400 + round(100 * (4.2 if k < 3 else rear))
                    y[:, k, s: s + 150] += second * pulse
                y = np.array([recut(c) for c in y])
                a = curve(y)
                ms, quality = spacing(a)
                clear = quality >= CLEAR and abs(spacing(curve(y[:, :3]))[0] - spacing(curve(y[:, 3:]))[0]) <= AGREE
                good, up = good + clear, up + (clear and upright(a, ms))
            return good, up
        real, none, depths, turned = share(.4), share(0), share(.4, 4.2 * 9.5 / 11), share(-.4)
        print(f"pulse of {hz} Hz: second pulse clear {real[0]}, upright {real[1]}; none: clear {none[0]}; echo at 11 and 9.5 m: clear {depths[0]}; upside-down copy: upright {turned[1]}")
        assert real[1] >= 95 and none[0] <= 10 and depths[0] <= 10 and turned[1] <= 5


def main():
    tables, folder, step, *wanted = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
    tables, folder = Path(tables), Path(folder)
    if step == "selftest":
        return selftest()
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1
    use = needed(runs(tables, TEST if wanted == ["test"] else wanted))
    files = sorted({c["file"] for c in use})
    if step == "count":
        for e in ("1706-58", *TEST):
            x = [c for c in use if c["field"] == e]
            if x:
                print(e, sum(m["coda"] and all(before(x, m)) for m in x), "codas that may give a case,", len(x), "runs in", len({c["file"] for c in x}), "minutes")
    elif step == "depth":
        depth(use, folder)
    elif step == "power":
        power(use, .64, .88)
    elif step == "fetch":
        lists = [line.split(maxsplit=2) for f in ("far-groups.sha256", "beat-clicks.md5", "hawaii-codas.md5") for line in (tables / f).read_text().splitlines()]
        names = {Path(x[1]).stem: x[:2] for x in lists}
        (folder / "cuts").mkdir(parents=True, exist_ok=True)
        jobs = [(folder, f, *names[f], [c for c in use if c["file"] == f]) for f in files]
        with multiprocessing.get_context("fork").Pool(procs) as pool:
            print(len(jobs), "minutes,", f"{sum(pool.imap_unordered(fetch, jobs)) / 1e9:.1f} GB passed through")
    else:
        table = folder / "codas-voices.csv"
        if step == "measure":
            with multiprocessing.get_context("fork").Pool(procs) as pool, table.open("w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow([*"row clicks spacing_ms quality front_ms rear_ms upright third".split(), *(f"khz_{k}" for k in range(2, 20))])
                w.writerows(sorted(r for x in pool.imap_unordered(measure, [folder / "cuts" / f"{f}.npz" for f in files]) for r in x))
        score(use, {int(r[0]): np.array(r[2:], float) for r in list(csv.reader(table.open()))[1:]})


if __name__ == "__main__":
    main()
