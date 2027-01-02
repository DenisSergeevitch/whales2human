"""Stress checks and detectability on two double-external pairs, no responses."""

import sys
from itertools import product
from math import log10
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import may
from common import table

F = may.FS
U = F // 1000
N = 3 * U
BANDS = {"full": (0, F // 2), "4k": (2800, 5700), "mid": (500, 20000), "upper": (3000, 20000)}
FREQ = np.fft.rfftfreq(N, 1 / F)


def db(p):
    if p <= 0:
        raise ValueError("zero energy")
    return 10 * log10(p)


def R(p):
    return round(float(p), 6)


def spectrum(samples):
    x = samples - samples.mean(axis=-1, keepdims=True)
    spec = abs(np.fft.rfft(x, axis=-1)) ** 2 / N**2
    spec[..., 1:-1] *= 2
    assert np.allclose(spec.sum(axis=-1), (x * x).mean(axis=-1), rtol=1e-12, atol=1e-12)
    return {k: spec[..., (FREQ >= a) & (FREQ <= b)].sum(axis=-1) for k, (a, b) in BANDS.items()}


def series(f, tick):
    # For every possible centre from -1000 through 0 ms inclusive. Cumulative
    # sums in int64 keep both aperture sums and the quadratic numerator exact.
    x = may.block(f, tick - 1000 * U - N // 2, tick + N // 2).astype(np.int64)

    def sums(v):
        a = np.r_[0, np.cumsum(v)]
        return a[N:] - a[:-N]

    q = (N * sums(x * x) - sums(x) ** 2) / float(N * N)
    assert len(q) == F + 1 and min(q) >= 0
    return q, x


def scan(f, m):
    pos = m.times[:3]
    powers, peaks = [], []
    margin = []
    for i, t in enumerate(pos):
        p, raw = series(f, t)
        powers.append(p)
        peaks.append(int(abs(raw).max()))
        assert np.isclose(p[-1], np.var(raw[-N:]), atol=1e-10)
        peak = int(abs(raw[-(200 * U + N) :]).max())
        best = int(np.argmax(p[-(200 * U + 1) :])) - 200 * U
        for distance in (15, 5, 30):
            last = p[-(2 * U + 1) :]
            other = p[-(200 * U + 1) : -distance * U]
            assert len(other) == (200 - distance) * U + 1 and len(last) == 2 * U + 1
            r = {
                "line": m.line,
                "tag": m.ix,
                "click": i + 1,
                "exclusion_ms": distance,
                "peak_offset_samples": best,
                "narrow": int(best >= -2 * U),
                "foil_offset_samples": int(np.argmax(other)) - 200 * U,
                "margin_dB": R(db(max(last) / max(other))),
                "nominal_dB": R(db(p[-1] / max(other))),
                "peak_count": peak,
                "rail": int(peak >= 32767),
                "soft": int(peak >= 32000),
            }
            margin.append(r)
    earlier = np.arange(-1000, -14)
    # "earlier click" tests below exclude self. At -15 the origin itself
    # touches the boundary, so self is explicitly removed from this overlap test.
    overlaps = np.array(
        [any(abs(t + d * U - v) <= 15 * U for t in pos for v in pos if t > v) for d in earlier]
    )
    allp = np.stack(powers)
    alternatives = allp[:, earlier * U + F].min(axis=0)
    own = allp[:, -1].min()
    pattern = []
    for clean in (False, True):
        idx = np.nonzero(~overlaps if clean else np.ones(len(overlaps), bool))[0]
        j = idx[np.argmax(alternatives[idx])]
        pattern.append(
            {
                "line": m.line,
                "tag": m.ix,
                "remove_other": int(clean),
                "n": len(idx),
                "best_earlier_ms": int(earlier[j]),
                "overlap": int(overlaps[j]),
                "margin_dB": R(db(own / alternatives[j])),
                "peak_count": max(peaks),
                "rail": int(max(peaks) >= 32767),
                "soft": int(max(peaks) >= 32000),
            }
        )
    return margin, pattern


def get(path, m):
    with sf.SoundFile(path) as f:
        marks = m.times[:3]
        assert min(np.diff(marks)) > 203 * U
        local, pattern = scan(f, m)
        fields = {}
        for end in (-21, -180, -339, -498):
            bg = may.block(f, marks[0] + (end - 159) * U, marks[0] + end * U).reshape(53, N)
            noise = spectrum(bg)
            for shift in [0, -30] if end == -180 else [0]:
                slices = np.stack(
                    [may.block(f, t + shift * U - N // 2, t + shift * U + N // 2) for t in marks]
                )
                sig = spectrum(slices)
                for band in BANDS:
                    for stat, summary in [("median", np.median), ("max", np.max)]:
                        den = summary(noise[band])
                        for omit in [0, 1, 2, 3] if shift == 0 else [0]:
                            y = np.delete(sig[band], omit - 1) if omit else sig[band]
                            fields[band, end, stat, omit, shift] = (
                                db(np.median(y)),
                                db(den),
                                db(min(y) / den),
                                int(max(abs(slices).max(), abs(bg).max())),
                            )
        return local, pattern, fields


def compare(x, y, key, line):
    band, end, stat, omit, shift = key
    (sa, na, ma, pa), (sb, nb, mb, pb) = x[key], y[key]
    q = (sa - na) - (sb - nb)
    peak = max(pa, pb)
    return {
        "line": line,
        "band": band,
        "end_ms": end,
        "background": stat,
        "omit": omit,
        "shift": shift,
        "Q_a": R(sa - na),
        "Q_b": R(sb - nb),
        "Q_diff": R(q),
        "signal_diff": R(sa - sb),
        "noise_diff": R(na - nb),
        "min_click": R(min(ma, mb)),
        "peak_count": peak,
        "rail": int(peak >= 32767),
        "soft": int(peak >= 32000),
        "pass_side": may.direction(q) if min(ma, mb) >= 6 and peak < 32767 else "x",
    }


def run(folder, out):
    sheets, wave = may.roster(folder)
    local, pattern, pairs, levels = [], [], [], {}
    for a, b, jitter in may.links(sheets, False):
        if a.role + b.role != "00" or abs(jitter) > 15 * U:
            continue
        assert a.line == b.line and a.ix == "a15" and b.ix == "b19"
        la, pa, x = get(wave[a.clip], a)
        lb, pb, y = get(wave[b.clip], b)
        local.extend(la + lb)
        pattern.extend(pa + pb)
        pairs.extend(compare(x, y, k, a.line) for k in x)
        key = ("full", -21, "median", 0, 0)
        levels[a.line] = (x[key][0] - y[key][0], x[key][1] - y[key][1])
    assert sorted(levels) == [2, 6]
    print(
        "full, signal difference and background difference A minus B",
        [(k, *map(R, v)) for k, v in levels.items()],
    )
    print(
        "changes 6 minus 2, signal / background / contrast",
        R(levels[6][0] - levels[2][0]),
        R(levels[6][1] - levels[2][1]),
        R(levels[6][0] - levels[6][1] - levels[2][0] + levels[2][1]),
    )
    for i, j in product(levels, repeat=2):
        print("signal row, background row, contrast dB:", i, j, R(levels[i][0] - levels[j][1]))
    table(out, "bands.tsv", pairs)
    table(out, "bands-local.tsv", local)
    table(out, "bands-pattern.tsv", pattern)
    print("Band test, native ΔQ, minimum single Q. Baselines × leave-one combinations show")
    print(
        "range, cases of +/− sign reversal, ≥6 both with all used clicks supported, clipped comparisons."
    )
    for band in BANDS:
        for stat in ("median", "max"):
            records = {
                (r["line"], r["end_ms"], r["omit"]): r
                for r in pairs
                if r["band"] == band and r["background"] == stat and r["shift"] == 0
            }
            native = [records[k, -21, 0] for k in (2, 6)]
            a, b = [
                [records[k, j, i] for j, i in product((-21, -180, -339, -498), range(4))]
                for k in (2, 6)
            ]

            def bounds(rows):
                v = [r["Q_diff"] for r in rows]
                return min(v), max(v)

            print(
                band,
                stat,
                [(r["Q_diff"], r["min_click"]) for r in native],
                bounds(a),
                bounds(b),
                sum(x["Q_diff"] > 0 > y["Q_diff"] for x, y in zip(a, b)),
                sum(x["pass_side"] == "a" and y["pass_side"] == "b" for x, y in zip(a, b)),
                sum(x["rail"] or y["rail"] for x, y in zip(a, b)),
            )
    print(
        "Shifted control: supported sides among differing bands and noise rules",
        [
            (r["line"], r["band"], r["background"], r["pass_side"])
            for r in pairs
            if r["shift"] and r["pass_side"] != "x"
        ],
    )
    for line, tag in product((2, 6), ("a15", "b19")):
        v = [r for r in local if r["line"] == line and r["tag"] == tag and r["exclusion_ms"] == 15]
        p = [r for r in pattern if r["line"] == line and r["tag"] == tag]
        print(
            line,
            tag,
            "three offsets, worst local margin, worst exact, peak count:",
            [r["peak_offset_samples"] for r in v],
            min(r["margin_dB"] for r in v),
            min(r["nominal_dB"] for r in v),
            max(r["peak_count"] for r in v),
            "pattern margins, peak:",
            [r["margin_dB"] for r in p],
            p[0]["peak_count"],
        )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
