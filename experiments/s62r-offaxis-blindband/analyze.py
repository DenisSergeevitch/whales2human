"""T03 receiver-side audit. Run dev before remote, see plan.md."""

import argparse
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]


def inputs(directory, dev):
    manifest, prefix, count = (
        ("stereo-caller-label", "S07/", 219)
        if dev
        else ("paired-opening", "Remote/", 66)
    )
    checked = []
    for line in (ROOT / (manifest + ".sha256")).read_text().splitlines():
        digest, name = line.split()
        if not name.startswith(prefix):
            continue
        path = directory / Path(name).name
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                raise ValueError(name)
        checked.append(path)
    assert len(checked) == count
    return checked


def band(a, rate, lower=2000, upper=24000):
    sos = signal.butter(4, (lower, upper), btype="bandpass", fs=rate, output="sos")
    return signal.sosfiltfilt(sos, a, axis=0)


def peak(a, i, rate, left=0.002, right=0.004):
    start = i - round(left * rate)
    return start + abs(a[start : i + round(right * rate) + 1]).argmax()


def db(a):
    return 20 * math.log10(max(abs(a), 1e-12))


def tilt(lo, hi, i, rate):
    sl = slice(i - round(0.002 * rate), i + round(0.004 * rate) + 1)
    return 10 * math.log10(np.sum(hi[sl] ** 2) / np.sum(lo[sl] ** 2))


def ipi(lo, k, rate, multi=False):
    env = abs(
        signal.hilbert(lo[k - round(0.0005 * rate) : k + round(0.008 * rate) + 1])
    )
    env -= np.median(env)
    ac = signal.correlate(env, env, method="fft")[len(env) - 1 :]
    start = math.ceil(0.0018 * rate)
    j = start + ac[start : math.floor(0.005 * rate) + 1].argmax()
    if multi:
        local = signal.find_peaks(ac, height=0.06 * ac[0])[0]
        return [
            1000 * t / rate for t in local if start <= t <= math.floor(0.005 * rate)
        ]
    return 1000 * j / rate if ac[j] >= 0.08 * ac[0] > 0 else None


def template(lo, anchors, rate):
    lags = [ipi(lo, peak(lo, i, rate, 0.001, 0.001), rate) for i in anchors]
    good = [v for v in lags if v is not None]
    if len(good) < 3:
        return None
    m = float(np.median(good))
    if sum(abs(v - m) <= 0.2 for v in good) >= max(3, len(anchors) / 2):
        return m


def search(bb, lo, rate, bounds, marks, floor, med, multi=True):
    a, b = bounds
    y = abs(lo[a : b + 1])
    threshold = max(9 * np.median(y), 10 ** ((floor - 24) / 20))
    peaks = signal.find_peaks(y, height=threshold, distance=round(0.010 * rate))[0]
    found = []
    for k in a + peaks:
        if np.any(abs(marks - k / rate) < 0.005):
            continue
        level = db(bb[peak(bb, k, rate)])
        if floor - 6 <= level <= med - 6:
            lags = ipi(lo, k, rate, multi)
            for lag in lags if multi else [lags]:
                if lag is not None:
                    found.append((k, level, lag))
    return found


def development(directory, variant="dev"):
    counts = Counter()
    shifts = defaultdict(list)
    for path in inputs(directory, True):
        raw, rate = sf.read(path)
        assert raw.shape[1] == 2 and rate == 120000
        stereo = band(raw, rate)
        bb = stereo[:, 0]
        lo = band(raw[:, 0], rate, upper=6000)
        pk = signal.find_peaks(abs(bb), height=20 * np.median(abs(bb)), distance=4800)[
            0
        ]
        coherent = []
        for i in sorted(pk, key=lambda i: -abs(bb[i]))[:8]:
            if i < 1200 or i + 1800 >= len(raw):
                continue
            a, b = bb[i - 120 : i + 120], stereo[i - 125 : i + 125, 1]
            cc = np.correlate(b, a, "valid") / (np.linalg.norm(a) * np.linalg.norm(b))
            if cc.max() >= 0.60:
                coherent.append((i, cc.argmax() - 5))
        counts["coherent"] += len(coherent)
        stable = [i for i, lag in coherent if abs(lag - coherent[0][1]) <= 1]
        counts["stable"] += len(stable)
        if len(stable) < 4:
            continue
        counts["four"] += 1
        if variant == "dev":
            donor, *anchors = stable
        else:
            *anchors, donor = sorted(stable)
        ref = template(lo, anchors, rate)
        if ref is None:
            continue
        counts["templates"] += 1
        med = float(np.median([db(bb[i]) for i in anchors]))
        floor = med - 9.5
        blocks = range(0, len(raw) - 30000 + 1, 30000)
        start = min(blocks, key=lambda x: abs(bb[x : x + 30000]).max())
        bg = raw[start : start + 30000, 0].copy()
        bounds = (1200, 28800)
        center = 15000
        empty = np.array([])

        def screen(
            x,
            rate=rate,
            bounds=bounds,
            empty=empty,
            floor=floor,
            med=med,
            center=center,
            ref=ref,
        ):
            wide, low = band(x, rate), band(x, rate, upper=6000)
            hits = search(
                wide, low, rate, bounds, empty, floor, med, variant != "latest-single"
            )
            change = tilt(low, band(x, rate, 10000, 22000), center, rate)
            return [k for k, _, lag in hits if abs(lag - ref) <= 0.2], change

        counts["control"] += bool(screen(bg)[0])
        pulse = raw[donor - 1200 : donor + 1800, 0].copy()
        pulse -= pulse.mean()
        freq = np.fft.rfftfreq(len(pulse), 1 / rate)
        true_tilt = tilt(lo, band(raw[:, 0], rate, 10000, 22000), donor, rate)
        for roll in (6, 9, 12):
            gain = np.interp(freq, [6000, 10000], [1, 10 ** (-roll / 20)])
            shaped = np.fft.irfft(np.fft.rfft(pulse) * gain)
            shaped_bb = band(shaped, rate)
            norm = db(shaped_bb[peak(shaped_bb, 1200, rate)])
            for loss in (7, 10, 14.5):
                x = bg.copy()
                x[center - 1200 : center + 1800] += shaped * 10 ** (
                    (med - loss - norm) / 20
                )
                hits, value = screen(x)
                localized = any(abs(k - center) <= 120 for k in hits)
                counts[f"{roll}/{loss}"] += localized
                if not localized:
                    print("miss", path.stem, roll, loss)
                shifts[roll].append(value - true_tilt)
    print(counts)
    for r, v in shifts.items():
        print(r, len(v), np.percentile(v, [5, 50, 95]))
        if variant != "dev":
            continue
        assert abs(np.median(v) + r) <= 0.5
        assert all(
            counts[f"{r}/{loss}"] >= 0.85 * counts["templates"]
            for loss in (7, 10, 14.5)
        )
    assert counts["control"] <= 0.05 * counts["templates"]


def dateblock(g):
    n = int(g[7:10])
    if 157 <= n <= 164:
        return "march07"
    if 203 <= n <= 225:
        return "march13"
    if n in (232, 239):
        return "march15"
    return g


def plant_audio(row, raw, rate, marks, bounds, anchors):
    left, right = bounds
    a, b = (
        max(0, left - round(0.03 * rate)),
        min(len(raw), right + round(0.03 * rate) + 1),
    )
    x = raw[a:b].copy()
    i = anchors[-1]
    j = round((row["times"][-1] + row["gap"]) * rate) - a
    pre, post = round(0.01 * rate), round(0.015 * rate)
    if i < pre or j < pre or i + post > len(raw) or j + post > len(x):
        return None
    pulse = raw[i - pre : i + post].copy()
    pulse -= pulse.mean()
    f = np.fft.rfftfreq(len(pulse), 1 / rate)
    gain = np.interp(f, [6000, 10000], [1, 10 ** (-9 / 20)])
    shaped = np.fft.irfft(np.fft.rfft(pulse) * gain, n=len(pulse))
    y = band(shaped, rate)
    target = (row["M"] + row["F"]) / 2 - 6
    add = shaped * 10 ** ((target - db(y[peak(y, pre, rate)])) / 20)

    def seen():
        hits = search(
            band(x, rate),
            band(x, rate, upper=6000),
            rate,
            (left - a, right - a),
            marks - a / rate,
            row["F"],
            row["M"],
        )
        return int(
            any(
                abs(k - j) <= 0.001 * rate and abs(lag - row["prefix"]) <= 0.2
                for k, _, lag in hits
            )
        )

    old = seen()
    x[j - pre : j + post] += add
    return [old, seen()]


def remote(directory):
    inputs(directory, False)
    sys.path.insert(0, str(ROOT))
    import s62r_end_level as el
    import w04_remote as w4

    times = {(f, i): np.array(t) for f, i, t in w4.read_rows(directory)}
    records, excluded = el.collect(directory, directory)
    floors = el.floors(records)
    rows = []
    for r in records:
        r["F"] = floors[r["key"]]
        if r["F"] is None:
            excluded["floor"].append(r["key"])
            continue
        r["times"] = times[r["file"], int(r["key"].split(":")[1])]
        r["gap"] = np.median(np.diff(r["times"]))
        r["M"] = np.median(r["lv"])
        r["block"] = dateblock(r["group"])
        rows.append(r)
    assert len(rows) == 1055 and len({r["group"] for r in rows}) == 16
    print("exclusions", dict(excluded))
    for name in sorted({r["file"] for r in rows}):
        data, rate = sf.read(directory / (name + ".WAV"), always_2d=True)
        raw = data.mean(axis=1)
        del data
        wide = band(raw, rate)
        low = band(raw, rate, upper=6000)
        high = band(raw, rate, 10000, 22000)
        marks = np.concatenate([v for (f, _), v in times.items() if f == name])
        for r in rows:
            if r["file"] != name:
                continue
            t = r["times"]
            idx = [round(u * rate) for u in t]
            r["tilt"] = tilt(low, high, idx[-1], rate) - tilt(low, high, idx[0], rate)
            r["bb"] = r["lv"][-1] - r["lv"][0]
            anchors = [peak(wide, i, rate) for i in idx]
            g = r["gap"]
            windows = [
                (round((u + a * g) * rate), round((u + b * g) * rate))
                for u, a, b in [(t[-1], 0.5, 2.5), (t[0], -2.5, -0.5)]
            ]
            r["ref"] = template(low, anchors, rate)
            r["prefix"] = template(low, anchors[:-1], rate)
            if r["M"] < r["F"]:
                r["skip"] = "band"
            elif windows[1][0] < round(0.01 * rate) or windows[0][1] + round(
                0.01 * rate
            ) >= len(raw):
                r["skip"] = "edge"
            elif r["ref"] is None:
                r["skip"] = "ipi"
            else:
                r["candidates"] = [
                    search(wide, low, rate, w, marks, r["F"], r["M"]) for w in windows
                ]
                if r["prefix"] is not None:
                    r["transfer"] = plant_audio(
                        r, raw, rate, marks, windows[0], anchors
                    )
        del wide, low, high, raw
    eligible = [r for r in rows if "skip" not in r]
    for i, r in enumerate(eligible):
        donors = [x for x in eligible if x["block"] != r["block"]]
        decoy = donors[i % len(donors)]["ref"]

        def pair(ref, strict=False, r=r):
            return [
                int(
                    any(
                        abs(lag - ref) <= 0.2
                        and (not strict or r["F"] <= v <= r["M"] + db(0.5))
                        for _, v, lag in side
                    )
                )
                for side in r["candidates"]
            ]

        r["pair"] = pair(r["ref"]) + pair(decoy) + pair(r["ref"], True)
    return rows


def interval(rows, group, h1):
    names = sorted({r[group] for r in rows})
    pieces = []
    for name in names:
        part = [r for r in rows if r[group] == name]
        if h1:
            pieces.append(np.array([[r["tilt"], r["bb"]] for r in part]))
        else:
            hits = np.array([r["pair"] for r in part])
            a, b, c, d, e, f = hits.sum(axis=0)
            pieces.append([a - b, c - d, a - b - c + d, e - f, len(part)])
    draws = np.random.default_rng(420).integers(len(names), size=(10000, len(names)))
    if h1:
        values = [
            np.median(np.concatenate([pieces[i] for i in draw]), axis=0)
            for draw in draws
        ]
    else:
        totals = np.array(pieces)[draws].sum(axis=1)
        values = totals[:, :4] / totals[:, 4, None]
    return np.percentile(values, [2.5, 97.5], axis=0).T.tolist()


def summary(rows, ci=False):
    ok = [r for r in rows if "pair" in r]
    checked = [r["transfer"] for r in ok if r.get("transfer")]
    s = {
        "n": len(rows),
        "tilt": np.median([r["tilt"] for r in rows]),
        "bb": np.median([r["bb"] for r in rows]),
        "eligible": len(ok),
        "width": np.median([r["M"] + db(0.5) - r["F"] for r in rows]),
        "positive": sum(r["M"] + db(0.5) > r["F"] for r in rows),
        "strict": sum(r["M"] + db(0.5) >= r["F"] for r in ok),
        "hits": np.sum([r["pair"] for r in ok], axis=0).tolist(),
        "transfer": [len(checked), *np.sum(checked, axis=0).tolist()]
        if checked
        else [],
        "skip": Counter(r["skip"] for r in rows if "skip" in r),
    }
    if ci:
        for g in ["group", "block"]:
            s[g] = [
                len({r[g] for r in rows}),
                len({r[g] for r in ok}),
                interval(rows, g, True),
                interval(ok, g, False),
            ]
    return s


def panels(rows):
    groups = sorted({r["group"] for r in rows})
    sets = {
        "all": rows,
        "long": [r for r in rows if r["n"] in (6, 7)],
        "six": [r for r in rows if r["n"] == 6],
        "seven": [r for r in rows if r["n"] == 7],
        "slow": [r for r in rows if r["slowed"]],
    }
    for name, part in sets.items():
        yield name, summary(part, True)
        for g in groups:
            yield name + " / " + g, summary([r for r in part if r["group"] != g])
    for g in groups:
        yield g, summary([r for r in rows if r["group"] == g])


def bootstrap_weights(index, size):
    rand = random.Random(index)
    pick = np.array([rand.randrange(size) for _ in range(size * 1000)]).reshape(
        1000, size
    )
    return np.array([np.bincount(x, minlength=size) for x in pick], float)


def score(levels, floors, group, weights=None):
    # Each matrix cell counts successful ordered row/drop pairs. A repeated
    # group contributes once per copy on each axis, as in a literal bootstrap.
    ends = np.array([x[-1] for x in levels])
    start = np.array([x[0] for x in levels])
    trend = ends + np.minimum(0, ends - np.array([x[-2] for x in levels])) <= floors
    margins = ends - floors
    delta = np.concatenate([np.diff(x[1:-1]) for x in levels])
    owners = np.repeat(group, [len(x) - 3 for x in levels])
    counts = np.bincount(group)
    nd = np.bincount(owners)
    mat = []
    for i in range(len(counts)):
        drops = np.sort(-delta[owners == i])
        success = np.where(
            margins <= 0, len(drops), len(drops) - np.searchsorted(drops, margins)
        )
        mat.append(np.bincount(group, weights=success))
    mat = np.asarray(mat)
    s = start - floors
    back = np.where(s <= 0, 1, 1 - np.searchsorted(np.sort(delta), s) / len(delta))
    result = {
        "E": mat.sum() / len(delta) / len(ends),
        "start": back.mean(),
        "trend": trend.mean(),
    }
    if weights is not None:

        def estimate(w):
            return ((w @ mat) * w).sum(axis=1) / ((w @ nd) * (w @ counts))

        omit = 1 - np.eye(len(counts))
        result.update(
            hi=np.sort(estimate(weights))[974],
            logo=estimate(omit).tolist(),
            trend_logo=(
                omit @ np.bincount(group, weights=trend) / (omit @ counts)
            ).tolist(),
        )
        result["hit"] = int(
            result["E"] > 0.10
            or result["trend"] > 0.10
            or result["hi"] > 0.15
            or max(result["logo"]) > 0.15
        )
    return result


def simulate(rows):
    from s62r_end_level_review2 import plant

    _, groups = np.unique([r["group"] for r in rows], return_inverse=True)
    m = len(set(groups))
    floor = np.array([r["F"] for r in rows])
    fl = {r["key"]: r["F"] for r in rows}
    orig = [r["lv"] for r in rows]
    hist = Counter(map(len, orig))
    steps = [b - a for v in orig for a, b in pairwise(v[1:-1])]
    pool = np.array(steps)
    by_file = defaultdict(list)
    for i, r in enumerate(rows):
        by_file[r["file"]].append(i)

    def refloor(levels):
        out = np.empty(len(rows))
        for indices in by_file.values():
            ix = indices
            if sum(len(levels[j]) - 2 for j in ix) < 20:
                ix = np.flatnonzero(groups == groups[ix[0]])
            out[indices] = np.percentile([v for j in ix for v in levels[j][1:-1]], 5)
        return out

    assert np.array_equal(refloor(orig), floor)
    weights = [bootstrap_weights(i, m) for i in range(100)]
    yield "base", score(orig, floor, groups, weights[0])
    for drift in (0, -1, -2, -3):
        share = 0.10 if drift else 0.15
        for seed in [*range(3000, 3010), *range(4000, 4003)]:
            copy, info = plant(rows, fl, steps, share, drift, random.Random(seed))
            levels = [r["lv"] for r in copy]
            out = score(
                levels, floor, groups, weights[seed - 4000] if seed >= 4000 else None
            )
            out.update(
                added=[i[0] for i in info], over=sum(len(x) > 10 for x in levels)
            )
            yield f"walk {drift} {seed}", out
        quota = round(len(rows) * share)
        for rep in range(100):
            rng = np.random.default_rng(6000 + rep)
            levels = orig.copy()
            plants = {}
            for i in rng.permutation(len(rows)):
                k = rng.integers(1, 4)
                anchor = orig[i][-k - 1]
                if anchor < floor[i]:
                    continue
                proposals = pool[rng.integers(len(pool), size=(512, k + 1))]
                walks = anchor + np.cumsum(proposals + drift, axis=1)
                valid = np.flatnonzero(
                    (walks[:, :k] >= floor[i]).all(axis=1) & (walks[:, k] < floor[i])
                )
                if len(valid):
                    path = walks[valid[0]]
                    levels[i] = orig[i][:-k] + list(path[:-1])
                    plants[i] = path
                if len(plants) == quota:
                    break
            assert Counter(map(len, levels)) == hist and max(hist) <= 10
            updated = refloor(levels)
            out = score(levels, updated, groups, weights[rep])
            out.update(
                placed=len(plants),
                survive=sum(
                    min(v[:-1]) >= updated[i] > v[-1] for i, v in plants.items()
                ),
            )
            yield f"fixed {drift} {rep}", out


def report(rows):
    for r in rows:
        print("row", r["key"], r.get("skip", "ok"), r.get("pair"), r.get("transfer"))
    for key, value in [*panels(rows), *simulate(rows)]:
        print(json.dumps([key, value], default=float))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=["dev", "remote", "latest-single", "latest-multi"]
    )
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.action != "remote":
        development(args.directory, args.action)
    else:
        report(remote(args.directory))
