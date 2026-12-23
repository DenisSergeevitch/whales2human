"""Two-track exchange. No playback and no signal files written.

All timing arithmetic uses 60 samples per millisecond. The selector receives
the acoustic array and anchor geometry only, except in supplied-center checks.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import runpy
from types import SimpleNamespace

import numpy as np


def pinned(stem, digest):
    file = Path(__file__).with_name(stem + ".py")
    if not __debug__ or file.is_symlink() or not file.is_file() or file.stat().st_size > 100_000:
        raise ValueError("Check interpreter flags and module path")
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{stem} differs from reviewed source")
    return SimpleNamespace(**runpy.run_path(str(file)))


def inputs():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("flac", type=Path)
    args = parser.parse_args()
    reader = pinned("pulse_swap_input", "75467da5e4a53cd5238746bb39cdd0f91e9ce8197a566859ad99e339dc75bef1")
    return reader, reader.Release(args.data, args.flac)


METHODS = ("wave", "rough", "level", "sign", "spectrum", "bands")
TOL = 1e-12


def feature(samples, position):
    """Lag comparisons use one norm for the full cut, including at the edges."""
    cut = samples[position-60:position+60].astype(float)
    if cut.size != 120:
        raise ValueError("partial cut")
    cut -= cut.mean()
    level = np.sqrt(np.mean(cut**2))
    if not level:
        return None
    return shape(cut / np.linalg.norm(cut), level)


def shape(unit, level):
    rough = np.sqrt(120 * np.mean(np.diff(unit)**2))
    polarity = np.sign(unit[np.argmax(np.abs(unit))])
    spectrum = np.abs(np.fft.rfft(unit, norm="ortho"))[1:]
    spectrum[:-1] *= np.sqrt(2)
    bands = np.linalg.norm(spectrum.reshape(6, 10), axis=1)
    return unit, rough, level, polarity, spectrum, bands


def scores(pulse, anchor):
    if pulse is None or anchor is None:
        return np.full(len(METHODS), -np.inf)
    x, rx, lx, sx, fx, bx = pulse
    y, ry, ly, sy, fy, by = anchor
    wave = max(abs(np.correlate(np.pad(x, 15), y, "valid")))
    return np.array([wave, -abs(rx-ry), -abs(lx-ly), float(sx == sy), fx @ fy, bx @ by])


def peaks(data, lo, hi):
    samples = data[lo:hi].astype(float)
    if samples.size < 3:
        return []
    height = abs(samples - samples.mean())
    maxima = 1 + np.flatnonzero((height[1:-1] > height[:-2]) &
                                (height[1:-1] >= height[2:]))
    out = []
    for index in maxima[np.argsort(-height[maxima], kind="stable")]:
        t = lo + int(index)
        if all(abs(t-other) >= 180 for other in out):
            out.append(t)
            if len(out) == 8:
                break
    return out


def winners(options, width=len(METHODS)):
    """Unique choice per column. Ties and unavailable scores lose."""
    if not options:
        return [None] * width
    names = list(options)
    out = []
    for col in np.array(list(options.values())).T:
        top = col.max()
        # The absolute tolerance alone can reward an exact distance tie at high RMS.
        ok = np.isfinite(top) and np.isclose(col, top, rtol=TOL, atol=TOL).sum() == 1
        out.append(names[col.argmax()] if ok else None)
    return out


def clock(ms):
    return 60 * (ms + 25)


ENDS = ((clock(0), clock(440)), (clock(40), clock(400)))
MID = clock(220)


def choose(signal, supplied=None):
    if len(signal) != clock(443):
        raise ValueError("wrong issue time")
    candidates = peaks(signal, clock(90), clock(350)) if supplied is None else sorted(supplied)
    cuts = {t: feature(signal, t) for t in candidates}
    return assign(signal, cuts), candidates


def assign(signal, cuts):
    by_track = []
    for track in ENDS:
        a, b = [feature(signal, t) for t in track]
        by_track.append({k: scores(v, a) + scores(v, b) for k, v in cuts.items()})
    return winners({(i, j): by_track[0][i] + by_track[1][j]
                    for i, j in permutations(cuts, 2)
                    if (i - MID) * (j - MID) < 0 and abs(i - j) >= 360})


def success(picks, truth):
    return [int(pair is not None and all(abs(i-j) <= 120 and (i-MID)*(j-MID) > 0
                                         for i, j in zip(pair, truth))) for pair in picks]


def reshape_energy(piece, q):
    out = np.empty_like(piece)
    central = abs(np.arange(240) - 119.5) < 60
    for use, energy in ((central, q), (~central, 1-q)):
        view = piece[use]
        view -= view.mean()
        out[use] = view * (np.sqrt(energy) / np.linalg.norm(view))
    assert abs(out @ out - 1) < TOL
    return out


def common(piece):
    """Keep norm, center mean and center variance. Remove the distinct shapes."""
    out = np.empty_like(piece)
    mid = slice(60, 180)
    pulse = np.zeros(120)
    pulse[60] = 1
    pulse -= pulse.mean()
    core = piece[mid]
    out[mid] = core.mean() + pulse * np.linalg.norm(core-core.mean()) / np.linalg.norm(pulse)
    ring = np.cos(2 * np.pi * np.arange(120) / 120)
    mask = abs(np.arange(240) - 119.5) >= 60
    out[mask] = ring * np.linalg.norm(piece[mask]) / np.linalg.norm(ring)
    assert abs(out @ out - 1) < TOL
    return out


def construct(noise, sources, mode, reverse):
    separation = {"long": 40, "short": 10}.get(mode, 20)
    gain = {"half": 3, "double": 12, "noise": 0}.get(mode, 6)
    block_rms = np.sqrt(np.mean(noise.astype(float).reshape(125, 240)**2, axis=1))
    scale = np.sqrt(240) * gain * np.median(block_rms)
    assert scale or mode == "noise"
    out = np.zeros(30000) if mode == "dry" else noise.astype(float)
    where = (MID-separation*30, MID+separation*30)
    if reverse:
        where = where[::-1]
    for (a, c), b, track in zip(ENDS, where, sources):
        for t, piece in zip((a, b, c), track):
            if mode.startswith("equal"):
                q = .9 if "90" in mode else .5
                piece = reshape_energy(piece, q)
            if mode == "common":
                piece = common(piece)
            window = out[t-120:t+120]
            window += piece * scale
            if mode.endswith("post"):
                window[:] = scale * reshape_energy(window, q)
    if mode.startswith("equal"):
        out /= scale
    return out[:clock(443)], where


def transfer(signal, where, bands):
    """Diagnostic after detection. Exchange magnitudes while retaining phase."""
    positions = sorted(where)
    spec = np.array([np.fft.rfft(feature(signal, t)[0], norm="ortho")[1:] for t in positions])
    weights = np.full(60, 2)
    weights[-1] = 1
    power = (weights * abs(spec)**2).reshape(2, bands, -1).sum(axis=2)
    if not power.min():
        raise ValueError("empty frequency group in diagnostic")
    scale = np.sqrt(power[::-1] / power)
    target = spec * np.repeat(scale, 60 // bands, axis=1)
    result = (weights * abs(target)**2).reshape(2, bands, -1).sum(axis=2)
    assert abs(result-power[::-1]).max() < TOL
    cuts = {}
    for t, z in zip(positions, target):
        unit = np.fft.irfft(np.r_[0, z], norm="ortho")
        assert abs(unit @ unit - 1) < TOL
        cuts[t] = shape(unit, 1.)
    picked = assign(signal, cuts)
    return success(picked, where) + success(picked, where[::-1])


def contrasts(reader, audio, positions, tracks):
    original = [audio[k-120:k+120].astype(float) for k in positions]
    out = []
    for x, y in (tuple(w-w.mean() for w in original), tuple(v[1] for v in tracks)):
        a, b = [feature(z, 120) for z in (x, y)]
        out.extend([abs(20*np.log10(reader.rms(x)/reader.rms(y))),
                    abs(reader.rms(np.diff(x))/reader.rms(x) - reader.rms(np.diff(y))/reader.rms(y)),
                    abs(20*np.log10(a[2]/b[2])), abs(a[1]-b[1])])
    return out


def trials(reader, audio, noise, rows, pair, levels):
    day, role, clean, file, a, b, _, _, unused = pair
    ref = [rows[a], rows[b]]
    clips = [[reader.snippet(audio, k) for k in r["pos"]] for r in ref]
    levels[day, role, clean].append(contrasts(reader, audio, [r["pos"][1] for r in ref], clips))
    extended = day != "23+" and clean and role == 0
    cases = ["base", "dry", "half", "double", "short", "long", "noise", "clone", "shift", "other"]
    if extended:
        cases += ["equal90", "equal90post", "equal50", "equal50post", "common"]
    for mode in cases:
        sources = [track.copy() for track in clips]
        if mode == "clone":
            sources[1][1] = sources[0][1]
        elif mode == "shift":
            if not all(r["shifted"] for r in ref):
                continue
            for z, row in zip(sources, ref):
                z[0], z[2] = (reader.snippet(audio, k) for k in row["shifted"])
        elif mode == "other":
            if len(unused) < 2:
                continue
            for z, i in zip(sources, unused):
                z[1] = reader.snippet(audio, rows[i]["pos"][1])
        outcomes = defaultdict(list)
        search_lists = []
        for reverse in (False, True):
            signal, truth = construct(noise, sources, mode, reverse)
            guess, peaks_found = choose(signal)
            fixed, _ = choose(signal, sorted(truth))
            available = all(any(abs(i-j) <= 120 for i in peaks_found) for j in truth)
            if extended and mode == "base":
                assert set(truth) <= set(peaks_found)
                search_lists.append(peaks_found)
            hits = success(guess, truth)
            outcomes[mode].append([int(available)] + hits + success(fixed, truth))
            if extended and mode == "base" and not hits[0]:
                error = None if guess[0] is None else [x-y for x, y in zip(guess[0], truth)]
                print("wave miss", file, a, b, reverse, "samples", error)
            if extended and mode in ("base", "dry"):
                for bands in (6, 60):
                    outcomes[f"{mode}-{bands}"].append(transfer(signal, truth, bands))
        if search_lists:
            first, second = search_lists
            assert len(first) == 8 and sorted(first) == sorted(second)
            assert first != second  # height order is extra information
        for test, results in outcomes.items():
            first, second = results
            wins = np.multiply(first, second)
            if test in ("clone", "noise"):
                assert not wins[1:].any()
            yield test, wins


def display(tables, levels):
    print("counts per panel, role, clean, test, file or omission")
    print("pairs, both detected, searched then supplied", *METHODS)
    print("transfer rows (-6, -60) give pairs, original then exchanged", *METHODS)
    for (day, role, clean, mode), files in sorted(tables.items()):
        prefix = (day, role, int(clean), mode)
        total = np.sum([row for values in files.values() for row in values], axis=0)
        n = sum(map(len, files.values()))
        print(*prefix, "total", n, *total)
        if mode == "other":
            first_only = [rows[0] for rows in files.values()]
            print(*prefix, "without-reuse", len(first_only), *np.sum(first_only, axis=0))
        if mode == "base":
            for name, results in sorted(files.items()):
                subtotal = np.sum(results, axis=0)
                print(*prefix, name, len(results), *subtotal)
                print(*prefix, "omit-" + name, n-len(results), *(total-subtotal))
    print("median absolute differences before and after scaling, 4 ms and 2 ms, dB and roughness")
    for group, values in sorted(levels.items()):
        print(*group, *np.median(values, axis=0).round(6))


def disjoint(pairs, rows):
    """Check all ordinary cuts, shifted cuts, unique spares and noise per panel."""
    windows, seen = defaultdict(list), set()
    for day, role, clean, file, a, b, bg, k, spare in pairs:
        panel = day, role, clean
        main = windows[panel, file]
        windows[panel, bg].append((k, k+30000))
        ref = [rows[file][i] for i in (a, b)]
        pos = [t for row in ref for t in row["pos"]]
        if all(r["shifted"] for r in ref):
            pos.extend(t for row in ref for t in row["shifted"])
        if (panel, file) not in seen and len(spare) >= 2:
            pos.extend(rows[file][i]["pos"][1] for i in spare[:2])
            seen.add((panel, file))
        main.extend((t-120, t+120) for t in pos)
    for intervals in windows.values():
        intervals.sort()
        assert all(end <= start for (_, end), (start, _) in zip(intervals, intervals[1:]))


def main():
    reader, release = inputs()
    pairs, rows, stats = release.assemble()
    for key, counts in sorted(stats.items()):
        print("selection", *key, dict(sorted(counts.items())))
    digest = sha256(json.dumps(pairs, separators=(",", ":")).encode()).hexdigest()
    print("roster", len(pairs), digest)
    assert digest == "1e4a4e86970a5d78784c27d04709b3c99420efbe711401b63894f18356785f68"
    disjoint(pairs, rows)
    groups = defaultdict(list)
    for p in pairs:
        groups[p[3], p[6]].append(p)
    tables = defaultdict(lambda: defaultdict(list))
    levels = defaultdict(list)
    for (file, background), subset in sorted(groups.items()):
        audio, back = release.decode(file), release.decode(background)
        for p in subset:
            start = p[7]
            for mode, wins in trials(reader, audio, back[start:start+30000], rows[file], p, levels):
                tables[(*p[:3], mode)][file].append(wins)
    display(tables, levels)


if __name__ == "__main__":
    main()
