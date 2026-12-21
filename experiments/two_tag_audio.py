"""T02 #81. Search S07 without Y1 and repeat the order test on S04."""

import argparse
import sys
from collections import Counter, defaultdict
from itertools import accumulate, combinations, product
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sensor_shape as may  # noqa: E402
import two_tag_order as order  # noqa: E402
from recipient import clips  # noqa: E402


def filtered(data, rate):
    bands = (2000, min(18000, 0.45 * rate))
    sos = signal.butter(3, bands, "bandpass", fs=rate, output="sos")
    return np.abs(signal.sosfiltfilt(sos, data, axis=0))


def peaks(amplitude, radius):
    high = ndimage.maximum_filter1d(amplitude, 2 * radius + 1, axis=0)
    return (amplitude == high) & (amplitude > 6 * np.median(amplitude, axis=0))


def anchors(x, y=None):
    times = list(accumulate(x["gaps"], initial=0.0))
    if y:
        # Only Y2 onward. Y1 contributes no peak to the score.
        times.extend(y["t"] - x["t"] + gap for gap in accumulate(y["gaps"]))
    return np.array(times)


def residuals(points, rate, pattern):
    """Nearest peak distance (ms) for each offset and mark."""
    if not len(points):
        return np.empty((0, len(pattern)))
    # S01 gives at most seven fractional digits for these times. Compare
    # cross-products so a peak exactly 1 ms away is always included.
    points = points * 10_000_000
    ticks = np.rint(pattern * 10_000_000).astype(np.int64)
    targets = points[:, None] + ticks * rate
    i = np.searchsorted(points, targets)
    padded = np.r_[-np.inf, points, np.inf]
    return np.minimum(targets - padded[i], padded[i + 1] - targets) / (10_000 * rate)


def april(root, unpack):
    wav = root / "S07/wav"
    if unpack:
        clips.extract([root / f"S07/parts/{i}.parquet" for i in (0, 1)], wav)
    clips.check(wav)
    rows = {
        r["row"]: r for group in order.load(root / "S01/sperm-whale-dialogues.csv").values() for r in group
    }
    trials = {}
    for tag, row in (("a", 2720), ("b", 2790)):
        pattern = anchors(rows[row], rows[row + 1])
        trials[tag] = pattern
        shifted = pattern.copy()
        shifted[5:] += 0.030
        trials[tag + "+30"] = shifted
    totals, files = Counter(), defaultdict(set)
    spans = [sum(rows[r]["gaps"]) for r in (2720, 2721, 2790, 2791)]
    crops = []
    channels = 0
    for clip in range(1, 1502):
        rate, pcm = clips.pcm(wav, clip)
        if rate == 120000 and min(abs(len(pcm) / rate - 1 - s) for s in spans) <= 0.001:
            crops.append(clip)
        mask = peaks(filtered(pcm, rate), round(rate / 1000))
        for channel, track in enumerate(mask.T, 1):
            channels += 1
            points = np.flatnonzero(track)
            if clip in (1258, 1260):
                control = anchors(rows[{1258: 56, 1260: 58}[clip]])
                distance = residuals(points, rate, control).max(axis=1)
                for tol in (1, 0.15):
                    starts = points[distance <= tol] / rate
                    nearby = starts[abs(starts - 0.5) <= 0.001]
                    print("known", clip, channel, tol, "ms", len(starts), "near 0.5 s", nearby.round(6))
            for name, pattern in trials.items():
                distance = residuals(points, rate, pattern)
                for tol in (1, 0.15):
                    hits = distance <= tol
                    good = hits[:, :5].all(axis=1) & (hits[:, 5:].sum(axis=1) >= 3)
                    key = (name, tol)
                    totals[key] += int(good.sum())
                    if good.any():
                        files[key].add(clip)
                        if tol == 0.15:
                            for k in np.flatnonzero(good):
                                print(
                                    "tight",
                                    name,
                                    clip,
                                    channel,
                                    points[k] / rate,
                                    "errors (ms)",
                                    distance[k].round(3),
                                )
    print("S07", channels, "channels, 120 kHz crop candidates", crops)
    for key, n in totals.items():
        print(*key, "ms, hits", n, "in", len(files[key]), "clips")


RATE = 60000
MS = RATE // 1000


def as_order_row(call):
    return dict(row=call.row, t=float(call.marks[0]) / RATE, gaps=(np.diff(call.marks) / RATE).tolist())


def pulse(wave, center):
    """Offsets (samples) of strongest and first peaks, plus nearest rival."""
    window = wave[center - 50 * MS : center + 50 * MS + 1]
    if len(window) != 100 * MS + 1:
        raise ValueError("Insufficient local coverage")
    threshold = 6 * np.median(window)
    local = ndimage.maximum_filter1d(window, 2 * MS + 1)
    offsets = np.flatnonzero((window == local) & (window > threshold)) - 50 * MS
    near = offsets[abs(offsets) <= 2 * MS]
    other = offsets[(abs(offsets) > 2 * MS) & (abs(offsets) <= 10 * MS)]
    strongest = peak_offset(wave, center, 2 * MS)
    detected = wave[center + strongest] > threshold
    return (
        int(strongest) if detected else None,
        int(near[0]) if len(near) else None,
        int(other[np.argmin(abs(other))]) if len(other) else None,
    )


def fmt(value):
    return "-" if value is None else f"{value / MS:.3f}"


def inspect_pair(pair, source, waves, seen):
    flags = []
    print(
        "pair",
        pair["tag_a"],
        pair["tag_b"],
        pair["class"],
        pair["abstained"] or "pass",
        "adjacent",
        pair["adjacent"],
        "lag contrast (ms)",
        pair["d_diff_ms"],
    )
    for tag in ("a", "b"):
        name = pair["tag_" + tag]
        x, y = (source[name, pair[k + "_row_" + tag]] for k in ("x", "y"))
        flags.append((x.role, y.role))
        start, second = x.marks[:2]
        later, next_mark = y.marks[:2]
        offsets = []
        for row, t in ((x.row, start), (y.row, later), (x.row, second)):
            key = name, row, t
            if key not in seen:
                seen[key] = pulse(waves[name], t), pulse(waves[name], t + 30 * MS)
            offsets.append(seen[key][0])
        margins = []
        for peak in (0, 1):
            y1, x2 = offsets[1][peak], offsets[2][peak]
            margins.append(None if y1 is None or x2 is None else later + y1 - second - x2)
        print(
            " ",
            tag,
            x.row,
            y.row,
            "flags",
            x.role,
            y.role,
            "lag",
            fmt(later - start),
            "margins [marked, strongest, first, Y2]",
            *map(fmt, [later - second, *margins, next_mark - second]),
            "ms, offsets [strongest/first/rival] X1 Y1 X2",
            *("/".join(map(fmt, o)) for o in offsets),
        )
    return flags in ([(1, 0), (0, 1)], [(0, 1), (1, 0)])


def tail_links(a, b):
    """No first mark from the longer series enters the timing match."""
    candidates = []
    for x, y in product(a, b):
        n, m = sorted((len(x.marks), len(y.marks)))
        if m < 4 or m - n > 1:
            continue
        offsets = y.marks[1 - m :] - x.marks[1 - m :]
        if max(abs(np.diff(offsets))) < 2 * MS:
            candidates.append((x, y, float(np.median(offsets))))
    mode = Counter(round(d / RATE) for _, _, d in candidates).most_common(1)[0][0]
    near, decoys = [], [0, 0]
    for x, y, d in candidates:
        # Keep each tested row out of its own reference clock.
        others = [v for u, w, v in candidates if u is not x and w is not y and round(v / RATE) == mode]
        if not others:
            raise ValueError("No independent tail clock")
        residual = d - np.median(others)
        for k, shift in enumerate((-RATE, RATE)):
            decoys[k] += int(abs(residual - shift) <= 15 * MS)
        if abs(residual) <= 15 * MS:
            near.append((x, y, d))
    counts = Counter(obj.key for x, y, _ in near for obj in (x, y))
    unique = [(x, y, d) for x, y, d in near if counts[x.key] == counts[y.key] == 1]
    print("tail candidates, near, unique, decoys", len(candidates), len(near), len(unique), decoys)
    return unique


def peak_rank(wave, t):
    centers = round(t) + np.arange(-10, 11) * 5 * MS
    bins = centers[:, None] + np.arange(-MS // 4, MS // 4 + 1)
    if bins.min() < 0 or bins.max() >= len(wave):
        raise ValueError("Incomplete control windows")
    power = wave[bins].max(axis=1)
    return int(np.count_nonzero(power >= power[10]))


def peak_offset(data, center, width):
    return int(np.argmax(data[center - width : center + width + 1]) - width)


def check_extra(calls, audio, waves, x, y):
    """Challenge the sole extra link, a15 row 14 and b19 row 12."""
    if len(x.marks) != len(y.marks) + 1:
        raise ValueError("Expected one additional leading mark on A")
    offsets = y.marks - x.marks[1:]
    shift = int(np.median(offsets))
    leave = [np.median(np.delete(offsets, i)) for i in range(len(offsets))]
    print("extra link tail offsets (samples)", offsets, "leave one out", min(leave), max(leave))
    for c, times in ((x, x.marks), (y, x.marks + shift)):
        wave, raw = waves[c.file], abs(audio[c.file])
        first = times[0]
        nearest = min(
            abs(first - t) for call in calls[c.file] for t in call.marks if t != first or call.row != c.row
        )
        print(c.file, "first (s)", first / RATE, "nearest other annotation (ms)", fmt(nearest))
        for t in times:
            i = peak_offset(wave, t, 2 * MS)
            unfiltered = peak_offset(raw, t, 2 * MS)
            print(
                " ",
                t,
                "filtered/raw/wide offsets (samples)",
                i,
                unfiltered,
                peak_offset(wave, t, 50 * MS),
                "rank",
                peak_rank(wave, t),
                "raw abs max",
                round(float(raw[t + unfiltered]), 6),
            )


def check_tails(calls, audio, waves):
    for a, b in ((15, 19), (16, 21)):
        print("tail test", a, b)
        first, second = f"sw140a_Coda_{a}", f"sw140b_Coda_{b}"
        links = tail_links(calls[first], calls[second])
        starts = []
        for x, y, d in links:
            u, v = x.marks[0], y.marks[0]
            imputed = ""
            if len(x.marks) < len(y.marks):
                u = v - d
                imputed = "A"
            if len(x.marks) > len(y.marks):
                v = u + d
                imputed = "B"
                check_extra(calls, audio, waves, x, y)
            ranks = peak_rank(waves[first], v - d), peak_rank(waves[second], u + d)
            print(
                "tail",
                x.row,
                y.row,
                "imputed",
                imputed or "-",
                "residual (ms)",
                "-" if imputed else fmt(v - u - d),
                "ranks",
                *ranks,
            )
            starts.append((u, v, x, y, imputed))
        for p, q in combinations(sorted(starts, key=lambda s: s[0]), 2):
            sa, sb = q[0] - p[0], q[1] - p[1]
            if min(abs(sa), abs(sb)) > order.WINDOW * RATE:
                continue
            x2_a = p[2].marks[0 if p[4] == "A" else 1]
            x2_b = p[3].marks[0 if p[4] == "B" else 1]
            print(
                "tail close",
                *((s[2].row, s[3].row) for s in (p, q)),
                "imputed",
                p[4] or q[4] or "-",
                "lags",
                fmt(sa),
                fmt(sb),
                "margins",
                fmt(q[0] - x2_a),
                fmt(q[1] - x2_b),
                "lag contrast passes",
                bool(order.separated(abs(sa - sb) / RATE, sa / RATE, sb / RATE)),
            )


def replay(root):
    calls, audio = may.may_inputs(root / "S04")
    source = {c.key: c for group in calls.values() for c in group}
    waves = {key: filtered(wave, RATE) for key, wave in audio.items()}
    a, b = ([name for name in calls if name.startswith("sw140" + tag)] for tag in "ab")
    for tolerance in (0.001, 0.002):
        print("May gap tolerance (ms)", tolerance * 1000)
        pairs, used = [], set()
        for first, second in product(a, b):
            views = {name: list(map(as_order_row, calls[name])) for name in (first, second)}
            _, matched, *_ = order.copies(*views.values(), tolerance, True)
            for c in matched:
                keys = {(first, c["row_a"]), (second, c["row_b"])}
                if used & keys:
                    raise ValueError("Reused call across clip pairs")
                used.update(keys)
            local, notes = order.analyse(views, tolerance, dates={"140": "2018-05-20"})
            print(*notes)
            pairs.extend(local)
        retained, strict, seen = [], [], {}
        for pair in pairs:
            reciprocal = inspect_pair(pair, source, waves, seen)
            if not pair["abstained"]:
                retained.append(pair)
                if reciprocal:
                    strict.append(pair)
        print(
            "linked",
            len(used) // 2,
            "close",
            len(pairs),
            "abstained",
            dict(Counter(p["abstained"] for p in pairs if p["abstained"])),
        )
        print(order.verdict(retained))
        for label, subset in (("retained", retained), ("also reciprocal", strict)):
            print(order.line(label, subset) if subset else f"{label}: no eligible pair")
        for i, name in enumerate(("marks", "+30 ms")):
            peaks_found = [value[i] for value in seen.values()]
            print(
                name,
                len(peaks_found),
                "strongest, first, rival",
                *(sum(v[k] is not None for v in peaks_found) for k in range(3)),
            )
    check_tails(calls, audio, waves)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--unpack", action="store_true", help="extract S07 into a fresh wav directory")
    parser.add_argument("--may-only", action="store_true")
    args = parser.parse_args()
    if not args.may_only:
        april(args.root, args.unpack)
    replay(args.root)
