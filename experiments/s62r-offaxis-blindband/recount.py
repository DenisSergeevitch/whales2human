"""Independent raw-input audit. No imports from the project or saved scores."""

import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import xlrd
from scipy.io.wavfile import read
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

HZ = 96000


def sheets(folder):
    manifest = Path(__file__).resolve().parents[1] / "paired-opening.sha256"
    paths = []
    for entry in manifest.read_text().splitlines():
        sha, rel = entry.split()
        if rel.startswith("Remote/"):
            path = folder / Path(rel).name
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                raise ValueError(path.name)
            paths.append(path)
    assert len(paths) == 66
    all_times = {}
    keep = {}
    duplicates = defaultdict(list)
    for fn in sorted(p for p in paths if p.suffix == ".xls"):
        sheet = xlrd.open_workbook(filename=str(fn)).sheets()[0]
        for number, line in enumerate(sheet.get_rows()):
            ts = [cell.value for cell in line if cell.value != ""]
            assert all(isinstance(x, float) for x in ts)
            key = fn.stem, number
            all_times[key] = np.array(ts)
            jumps = np.array([round(ts[i] - ts[i - 1], 6) for i in range(1, len(ts))])
            if np.any(jumps <= 0):
                continue
            for old, gaps in keep.items():
                if len(gaps) == len(jumps) and np.all(abs(gaps - jumps) < 0.002):
                    duplicates[old].append(key)
                    break
            else:
                keep[key] = jumps
    clean = {}
    for key in keep:
        t = all_times[key]
        if t.size < 4:
            continue
        near = any(
            np.any(abs(other[:, None] - t[[0, -1]]) < 0.010)
            for k, other in all_times.items()
            if k[0] == key[0] and k != key and k not in duplicates[key]
        )
        if not near:
            clean[key] = t
    assert (len(all_times), len(keep), len(clean)) == (1184, 1099, 1061)
    return all_times, clean


def group_map(clean):
    runs = []
    for name in sorted({f[:10] for f, _ in clean}):
        if (
            not runs
            or name[:6] != runs[-1][-1][:6]
            or int(name[-3:]) - int(runs[-1][-1][-3:]) > 5
        ):
            runs.append([])
        runs[-1].append(name)
    return {
        f: run[0] + (".." + run[-1][-3:] if len(run) > 1 else "")
        for run in runs
        for f in run
    }


def coarse(name):
    n = int(name[7:10])
    for a, b in [(157, 164), (203, 225), (232, 239)]:
        if a <= n <= b:
            return "march" + {157: "07", 203: "13", 232: "15"}[a]
    return name


def load(fn):
    rate, pcm = read(fn)
    assert rate == HZ and pcm.dtype == np.int16
    a = pcm.astype(float) / 32768
    return a.mean(1) if a.ndim == 2 else a


def filter_audio(y, lo=2, hi=24):
    sections = butter(4, np.array([lo, hi]) / 48, "band", output="sos")
    return sosfiltfilt(sections, y)


def strongest(y, t):
    return t - 192 + np.argmax(np.abs(y[t - 192 : t + 385]))


def amplitude(y, t):
    return 20 * np.log10(max(1e-12, abs(y[strongest(y, t)])))


def level_floor(events, levels):
    file_data = defaultdict(list)
    group_data = defaultdict(list)
    for row, x in zip(events, levels):
        file_data[row["name"]].extend(x[1:-1])
        group_data[row["group"]].extend(x[1:-1])
    cutoffs = {}
    for row in events:
        f = row["name"]
        if f not in cutoffs:
            pool = file_data[f] if len(file_data[f]) >= 20 else group_data[row["group"]]
            cutoffs[f] = np.quantile(pool, 0.05) if len(pool) >= 20 else np.nan
    return np.array([cutoffs[r["name"]] for r in events])


def curve(lf, i):
    e = abs(hilbert(lf[i - 48 : i + 769]))
    x = e - np.quantile(e, 0.5)
    c = np.correlate(x, x, "full")[len(e) - 1 :]
    return c / c[0] if c[0] else np.zeros_like(c)


def reference(lf, peaks):
    periods = []
    for p in peaks:
        k = p - 96 + np.argmax(abs(lf[p - 96 : p + 97]))
        z = curve(lf, k)[173:481]
        if z.max() >= 0.08:
            periods.append((173 + np.argmax(z)) / 96)
    if len(periods) < 3:
        return None
    ref = np.median(periods)
    support = np.count_nonzero(abs(np.array(periods) - ref) <= 0.20)
    if support >= 3 and support * 2 >= len(peaks):
        return ref


def scan(lf, wide, start, end, annotations, limits):
    floor, mid = limits
    left = abs(lf[start : end + 1])
    cut = max(np.quantile(left, 0.5) * 9, 10 ** ((floor - 24) / 20))
    candidates = []
    for p in find_peaks(left, distance=960, height=cut)[0] + start:
        if np.min(abs(annotations - p / HZ)) < 0.005:
            continue
        v = amplitude(wide, p)
        if floor - 6 <= v <= mid - 6:
            ac = curve(lf, p)
            local = np.flatnonzero((ac[1:-1] > ac[:-2]) & (ac[1:-1] > ac[2:])) + 1
            for j in local[(local >= 173) & (local <= 480) & (ac[local] >= 0.06)]:
                candidates.append((p, j / 96, v))
    return candidates


def inject(audio, p, end_time, spacing, window, marks, limits, period):
    lo, hi = window
    first = max(0, lo - 2880)
    x = audio[first : hi + 2881].copy()
    t = round(HZ * (end_time + spacing)) - first
    if p < 960 or t < 960 or p + 1440 > len(audio) or t + 1440 > len(x):
        return None
    snippet = audio[p - 960 : p + 1440]
    spectrum = np.fft.fft(snippet - snippet.mean())
    w = np.clip((abs(np.fft.fftfreq(2400)) * HZ - 6000) / 4000, 0, 1)
    pulse = np.fft.ifft(spectrum * (1 + w * (10 ** (-0.45) - 1))).real
    factor = 10 ** ((np.mean(limits) - 6 - amplitude(filter_audio(pulse), 960)) / 20)
    results = []
    for scale in [0, factor]:
        x[t - 960 : t + 1440] += scale * pulse
        found = scan(
            filter_audio(x, hi=6),
            filter_audio(x),
            lo - first,
            hi - first,
            marks - first / HZ,
            limits,
        )
        results.append(
            int(any(abs(p - t) <= 96 and abs(d - period) <= 0.2 for p, d, _ in found))
        )
    return results


def rebuild(folder):
    raw, selected = sheets(folder)
    labels = group_map(selected)
    events = []
    for f in sorted({f for f, _ in selected}):
        y = filter_audio(load(folder / (f + ".WAV")))
        for (source, line), t in selected.items():
            if source != f:
                continue
            ticks = np.rint(t * HZ).astype(int)
            if min(ticks) < 240 or max(ticks) + 1152 >= len(y):
                continue
            values = np.array([amplitude(y, k) for k in ticks])
            gaps = np.diff(t)
            group = labels[f[:10]]
            events.append(
                {
                    "name": f,
                    "key": f"{f}:{line}",
                    "group": group,
                    "block": coarse(group),
                    "y": values,
                    "t": t,
                    "slow": gaps[-1] >= 1.5 * np.median(gaps[:-1]),
                    "bb": values[-1] - values[0],
                }
            )
        del y
    floors = level_floor(events, [r["y"] for r in events])
    for event, value in zip(events, floors):
        event["floor"] = value
    events = [r for r in events if np.isfinite(r["floor"])]
    assert len(events) == 1055
    for f in sorted({r["name"] for r in events}):
        audio = load(folder / (f + ".WAV"))
        low, high, wide = (
            filter_audio(audio, hi=6),
            filter_audio(audio, 10, 22),
            filter_audio(audio),
        )
        marks = np.hstack([times for (name, _), times in raw.items() if name == f])
        for r in events:
            if r["name"] != f:
                continue
            t = r["t"]
            q = np.rint(t * HZ).astype(int)

            def energy(u, k):
                seg = u[k - 192 : k + 385]
                return np.dot(seg, seg)

            ratios = [energy(high, k) / energy(low, k) for k in (q[0], q[-1])]
            r["tilt"] = 10 * np.log10(ratios[1] / ratios[0])
            peaks = [strongest(wide, k) for k in q]
            spacing = np.median(np.diff(t))
            prior = [round(HZ * (t[0] - d * spacing)) for d in (2.5, 0.5)]
            post = [round(HZ * (t[-1] + d * spacing)) for d in (0.5, 2.5)]
            r["width"] = np.median(r["y"]) - r["floor"] + 20 * np.log10(0.5)
            limits = r["floor"], np.median(r["y"])
            if limits[1] < limits[0]:
                r["skip"] = "band"
            elif prior[0] < 960 or post[1] + 960 >= len(audio):
                r["skip"] = "edge"
            elif (value := reference(low, peaks)) is None:
                r["skip"] = "ipi"
            else:
                r["ref"] = value
                r["found"] = [
                    scan(low, wide, *win, marks, limits) for win in [post, prior]
                ]
                short = reference(low, peaks[:-1])
                if short is not None:
                    r["add"] = inject(
                        audio, peaks[-1], t[-1], spacing, post, marks, limits, short
                    )
        del audio, low, high, wide
    test = [r for r in events if "found" in r]
    for idx, r in enumerate(test):
        others = [v["ref"] for v in test if v["block"] != r["block"]]
        wrong = others[idx % len(others)]
        flags = []
        for ref, strict in [(r["ref"], False), (wrong, False), (r["ref"], True)]:
            for seq in r["found"]:
                flags.append(
                    int(
                        any(
                            abs(d - ref) <= 0.20
                            and (not strict or 0 <= v - r["floor"] <= r["width"])
                            for _, d, v in seq
                        )
                    )
                )
        r["flags"] = flags
    return events


def confidence(part, field):
    here = [r for r in part if "flags" in r]
    result = []
    for subset in (part, here):
        keys = sorted({r[field] for r in subset})
        result.append(len(keys))
    for spectral, subset in [(True, part), (False, here)]:
        keys = sorted({r[field] for r in subset})
        rng = np.random.default_rng(420)
        idx = rng.choice(len(keys), (10000, len(keys)))
        cl = [[r for r in subset if r[field] == k] for k in keys]
        if spectral:
            frames = [np.array([[r["tilt"], r["bb"]] for r in rs]).T for rs in cl]
            samples = np.vstack(
                [np.median(np.hstack([frames[j] for j in p]), axis=1) for p in idx]
            )
        else:
            freq = np.vstack([np.bincount(d, minlength=len(keys)) for d in idx])
            pair = np.stack([np.sum([r["flags"] for r in rs], axis=0) for rs in cl])
            means = (freq @ pair) / (freq @ np.array(list(map(len, cl))))[:, None]
            a, b, c, d, e, f = means.T
            samples = np.column_stack([a - b, c - d, a - b - c + d, e - f])
        result.append(np.quantile(samples, [0.025, 0.975], axis=0).T.tolist())
    return result


def tabulate(part, resample=False):
    matched = [r for r in part if "flags" in r]
    adds = [x["add"] for x in matched if x.get("add")]

    def mid(key):
        return np.quantile([row[key] for row in part], 0.5)

    out = {
        "n": len(part),
        "eligible": len(matched),
        "width": mid("width"),
        "positive": sum(int(r["width"] > 0) for r in part),
        "strict": sum(int(r["width"] >= 0) for r in matched),
        "hits": [sum(col) for col in zip(*(r["flags"] for r in matched))]
        if matched
        else 0,
        "transfer": [len(adds)] + list(map(sum, zip(*adds))) if adds else [],
        "tilt": mid("tilt"),
        "bb": mid("bb"),
        "skip": Counter(x["skip"] for x in part if "skip" in x),
    }
    if resample:
        out["group"] = confidence(part, "group")
        out["block"] = confidence(part, "block")
    return out


def comparisons(events):
    groups = sorted({e["group"] for e in events})
    for group in groups:
        yield group, tabulate([e for e in events if e["group"] == group])
    for label, sizes in [
        ("all", ()),
        ("six", (6,)),
        ("seven", (7,)),
        ("long", (6, 7)),
        ("slow", ()),
    ]:
        part = [
            x
            for x in events
            if (not sizes or len(x["t"]) in sizes) and (label != "slow" or x["slow"])
        ]
        yield label, tabulate(part, True)
        for group in groups:
            yield (
                label + " / " + group,
                tabulate([x for x in part if x["group"] != group]),
            )


def replay(events):
    # Count, for each drop in a source group, how many end margins in
    # each target group it can hide. Thresholds stay fixed within a draw.
    groups = sorted({x["group"] for x in events})
    size = len(groups)
    ids = np.array([groups.index(x["group"]) for x in events])
    positions = [np.where(ids == g)[0] for g in range(size)]
    n = np.bincount(ids)
    y = [x["y"] for x in events]
    original = np.array([x["floor"] for x in events])
    moves = [float(z) for v in y for z in np.diff(v[1:-1])]
    draws = {}
    for seed in range(100):
        rand = random.Random(seed)
        sample = np.zeros((1000, size), dtype=np.int64)
        for row in sample:
            for _ in groups:
                row[rand.choice(range(size))] += 1
        draws[seed] = sample

    def assess(seq, F, seed):
        end = np.array([v[-1] for v in seq])
        diff = np.array([v[-1] - v[-2] for v in seq])
        fall = end + np.clip(diff, None, 0) <= F
        start = np.array([v[0] for v in seq]) - F
        steps = [np.hstack([np.diff(seq[j][1:-1]) for j in inds]) for inds in positions]
        signed = np.hstack(steps)

        def count(margins, drops):
            nonpositive = (margins <= 0).sum()
            pos = np.sort(margins[margins > 0])
            return int(
                np.searchsorted(pos, drops, side="right").sum()
                + len(drops) * nonpositive
            )

        denom = len(seq) * len(signed)
        score = {
            "E": count(end - F, -signed) / denom,
            "start": count(start, signed) / denom,
            "trend": fall.mean(),
        }
        if seed is None:
            return score
        grid = np.array(
            [[count((end - F)[idx], -v) for v in steps] for idx in positions]
        )
        freq = np.vstack([draws[seed], 1 - np.identity(size, dtype=int)])
        hits = np.einsum("ij,jk,ik->i", freq, grid, freq)
        scores = hits / ((freq @ n) * (freq @ np.array(list(map(len, steps)))))
        score["hi"] = np.partition(scores[:1000], 974)[974]
        score["logo"] = scores[1000:].tolist()
        score["trend_logo"] = [np.mean(fall[ids != g]) for g in range(size)]
        score["hit"] = int(
            max(score["trend"], score["E"]) > 0.1
            or max(scores[1000:]) > 0.15
            or score["hi"] > 0.15
        )
        return score

    yield "base", assess(y, original, 0)
    for drift in range(0, -4, -1):
        share = 0.15 if drift == 0 else 0.10
        for seed in list(range(3000, 3010)) + list(range(4000, 4003)):
            rnd = random.Random(seed)
            seq = list(y)
            lengths = []
            for j, x in enumerate(y):
                if x[-1] < original[j] or rnd.random() >= share:
                    continue
                for _ in range(1000):
                    path = [float(x[-1])]
                    for _ in range(30):
                        value = path[-1] + rnd.choice(moves) + drift
                        if value < original[j]:
                            break
                        path.append(value)
                    else:
                        continue
                    lengths.append(len(path) - 1)
                    seq[j] = np.r_[x[:-1], path]
                    break
            value = assess(seq, original, seed - 4000 if seed >= 4000 else None)
            value.update(added=lengths, over=sum(len(v) > 10 for v in seq))
            yield f"walk {drift} {seed}", value

        for sample in range(100):
            rng = np.random.default_rng(sample + 6000)
            order = np.arange(len(events))
            rng.shuffle(order)
            changed = [v.copy() for v in y]
            inserted = {}
            empirical = np.asarray(moves)
            for j in order:
                width = int(rng.choice(3)) + 1
                anchor = y[j][len(y[j]) - 1 - width]
                if anchor < original[j]:
                    continue
                options = rng.choice(empirical, (512, width + 1)) + drift
                paths = np.add.accumulate(options, axis=1) + anchor
                accepted = (paths[:, -1] < original[j]) & (
                    np.min(paths[:, :-1], axis=1) >= original[j]
                )
                if accepted.any():
                    selected = paths[accepted][0]
                    changed[j][-width:] = selected[:-1]
                    inserted[j] = selected
                    if len(inserted) == round(share * len(events)):
                        break
            assert all(len(x) == len(z) <= 10 for x, z in zip(y, changed))
            F = level_floor(events, changed)
            val = assess(changed, F, sample)
            val["placed"] = len(inserted)
            val["survive"] = sum(
                int(all(t >= F[i] for t in path[:-1]) and path[-1] < F[i])
                for i, path in inserted.items()
            )
            yield f"fixed {drift} {sample}", val


if __name__ == "__main__":
    data = rebuild(Path(sys.argv[1]))
    for event in data:
        print(
            "row",
            event["key"],
            event.get("skip", "ok"),
            event.get("flags"),
            event.get("add"),
        )
    for stream in (comparisons(data), replay(data)):
        for key, value in stream:
            print(json.dumps([key, value], default=float))
