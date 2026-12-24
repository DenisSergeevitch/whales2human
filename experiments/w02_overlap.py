"""Audit S01 1197/1198. Keep the original W02 decisions as the only observed score."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from math import floor
from pathlib import Path
from statistics import median
import sys

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w02_measurement as m
from w02_measurement import check, clicks, gaps, onset, read

PAIR = (1197, 1198)


def anchors(peaks, fs, template):
    """Find possible alignments, floating the first peak anywhere in a clip."""
    if len(peaks) < len(template):
        return []
    wanted = peaks[:, None] + fs * np.array([float(t-template[0]) for t in template[1:]])
    j = np.searchsorted(peaks, wanted)
    delta = np.minimum(abs(peaks[np.minimum(j, len(peaks)-1)]-wanted), abs(peaks[j-1]-wanted))
    return (peaks[(delta <= .002*fs).all(axis=1)] / fs).tolist()


def calibration(folder, library, clips, spectra):
    """Repeat spectra.identify scoring only in its excluded 120 kHz block."""
    from scipy.signal import welch

    reference = spectra.detail(library[:, 10:173])
    matches = defaultdict(list)
    n = 0
    for i in range(1, 1258):
        fs, x = clips.pcm(folder, i)
        if fs != 120000:
            continue
        n += 1
        x = x[:, 0].astype(float)
        y = abs(x - np.median(x))
        peaks = find_peaks(y, height=max(10*np.median(y), .02*y.max()), distance=1200)[0]
        peaks = peaks[(peaks >= 240) & (peaks+180 <= len(y))]
        if not len(peaks):
            continue
        snippets = x[peaks[:, None] + np.arange(-240, 180)]
        features = spectra.detail(welch(snippets, fs, nperseg=420, nfft=512)[1][:, 8:171])
        for reverse in (False, True):
            scores = (features[:, ::-1].copy() if reverse else features) @ reference.T
            for peak, row in zip(peaks, scores):
                best = row.argmax()
                if row[best] >= .95 and row[best]-np.partition(row, -2)[-2] >= .025:
                    code, mark = library[best, :2].astype(int)
                    matches[i, str(code), reverse].append((int(mark), int(peak)))
    print("Additional calibration files", n)
    return matches


def spectral_hits(assigned, codes, common):
    print("6108 spectral peak matches", sum(len(v) for (_, c, _), v in assigned.items() if c == "6108"))
    for (i, c, reverse), peaks in sorted(assigned.items()):
        if c not in ("6108", "6128", "4987") and i not in common:
            continue
        if c not in codes:
            print("No timing reference", i, c)
            continue
        times = clicks(codes[c])
        order = [j for j, _ in peaks]
        if max(order) > len(times):
            print("Index conflict", i, c, order)
            continue
        offset = [float(times[j-1])-p/120000 for j, p in peaks]
        valid = (not reverse and len(order) >= 2 and all(np.diff(order) > 0)
                 and np.ptp(offset) <= .001)
        print("Spectral candidate", i, c, order, "mirrored", reverse, "verified", bool(valid),
              "tag", codes[c]["Tag"], "inferred clip start", round(median(offset), 6))


def audio(root, calls):
    sys.path.insert(0, str(HERE / "recipient"))
    import clips
    import forecast
    import spectra
    import wham

    folder = root / "S07"
    clips.check(folder)
    patterns = {str(i): clicks(calls[i]) for i in (*PAIR, 58)}
    patterns["combined"] = sorted(patterns["1197"] + patterns["1198"])
    patterns.update({name+" reversed": [-t for t in reversed(ts)] for name, ts in patterns.items()})
    found = defaultdict(dict)
    formats = Counter()
    for i in range(1, 1502):
        fs, x = clips.pcm(folder, i)
        formats[fs, x.shape[1]] += 1
        power = wham.energy(x.astype(float), fs, False).sum(axis=1)
        base = np.median(power)
        if base <= 0:
            print("No positive energy median", i, "nonzero samples", np.count_nonzero(x))
            continue
        peaks = find_peaks(power, height=100*base, distance=round(.004*fs))[0]
        for name, ts in patterns.items():
            matches = anchors(peaks, fs, ts)
            if matches:
                found[name][i] = matches
    print("Verified 1501 S07 files by (Hz, channels)", dict(formats))
    for name in patterns:
        print("Timing", name, "clips", len(found[name]), "starts", sum(map(len, found[name].values())))
    common = found["1197"].keys() & found["1198"].keys()
    for i in sorted(common):
        print("Common clip", i, "delays ms", [round(1000*(b-a), 4)
              for a in found["1197"][i] for b in found["1198"][i]])
    # Post hoc duplication check at the common 1197-like peak, on both channels.
    for i, j in combinations(sorted(common), 2):
        fs, x = clips.pcm(folder, i)
        rate, y = clips.pcm(folder, j)
        if rate != fs or x.shape[1] != y.shape[1]:
            continue
        for u in found["1197"][i]:
            for v in found["1197"][j]:
                shift = round((u-v)*fs)
                a, b = max(0, shift), min(len(x), len(y)+shift)
                same = np.array_equal(x[a:b], y[a-shift:b-shift])
                inside = all(a/fs <= t-.002 and t+float(patterns[key][-1]-patterns[key][0])+.002 <= b/fs
                             for key in ("1197", "1198") for t in found[key][i])
                print("Common PCM", i, j, "shift and shared frames", shift, b-a,
                      "seconds", (b-a)/fs, "identical", same, "patterns inside", inside)
    print("Control 58 in 1260", 1260 in found["58"])
    library = np.loadtxt(forecast.checked(root, "S13/clickspec.csv"), delimiter=",", skiprows=1)
    check(library.shape == (7168, 259), "Check S2B table")
    for code in (6108, 6128, 4987):
        print("S2B", code, "indices", library[library[:, 0] == code, 1].astype(int).tolist())
    # Unchanged S07 identification rule, including the calibration exclusion.
    print("Spectral search files", sum(clips.pcm(folder, i)[0] == 120000 for i in range(1258, 1502)))
    assigned = spectra.identify(folder, library)
    codes = {r["codaNUM2018"]: r for r in read(root / "retagged/codas.csv").values()}
    spectral_hits(assigned, codes, common)
    spectral_hits(calibration(folder, library, clips, spectra), codes, common)


def annotations(root, calls):
    file = root / "S81A/Shane_Annotations.xlsx"
    check(sha256(file.read_bytes()).hexdigest() == m.S81, "S81A")
    book = load_workbook(file, read_only=True, data_only=True)
    it = iter(book["AllCodas"].values)
    fields = next(it)
    sheets = {n: dict(zip(fields, row)) for n, row in enumerate(it, 2)}
    book.close()
    file = root / "retagged/codas.csv"
    check(sha256(file.read_bytes()).hexdigest() == m.paired.HASHES["retag.csv"], "S19A")
    other = read(file)

    def spacing(i):
        c = calls[i]
        copies = []
        for table in [calls, other, sheets]:
            hits = [(n, r) for n, r in table.items() if str(r["REC"]).startswith("sw061b")
                    and abs(onset(r)-onset(c)) <= D(".001")]
            check(len(hits) == 1, f"Ambiguous onset {i}")
            n, r = hits[0]
            check(onset(r) == onset(c) and gaps(r) == gaps(c) and int(r["nClicks"]) == 5
                  and str(r["Whale"]) == c["Whale"], f"Timing or role discrepancy {i}")
            if table is calls:
                continue
            ipi = [D(str(r[f"IPI{k}"])) for k in range(1, 6)]
            check(min(ipi) > 0, f"Incomplete pulse information {i}")
            copies.append((n, int(r["codaNUM2018"]), ipi))
        check(copies[0][1:] == copies[1][1:], f"Different IPI or ID {i}")
        print("Rows S01 S19A S81A, code, role, bout, start s", i, copies[0][0], copies[1][0],
              copies[0][1], c["Whale"], other[copies[0][0]]["Bout"], onset(c))
        return copies[0][2]

    times, ipi, ref = {}, {}, {}
    for letter, i in zip("AB", PAIR):
        c = calls[i]
        check(c["REC"] == "sw061b003" and c["Whale"] == {"A": "1", "B": "3"}[letter], "Role")
        seq = spacing(i)
        for n, (t, value) in enumerate(zip(clicks(c), seq, strict=True), 1):
            key = letter + str(n)
            times[key], ipi[key] = t, value
        pool = [(onset(r), j) for j, r in calls.items()
                if j not in PAIR and r["REC"] == c["REC"] and r["Whale"] == c["Whale"]
                and r["nClicks"] == "5"]
        left = max(p for p in pool if p[0] < onset(c))
        right = min(p for p in pool if p[0] > onset(c))
        ref[letter] = median(spacing(left[1]) + spacing(right[1]))
        print(letter, "IPI ms", min(seq), max(seq), "flanking median", ref[letter],
              "distance s", onset(c)-left[0], right[0]-onset(c))
    check(len(set(times.values())) == 10, "Coincident marks")
    for name in sorted(times, key=times.get):
        print(name, "relative ms", 1000*(times[name]-times["A1"]), "IPI ms", ipi[name])
    return times, ipi, ref


def replay(root):
    path = HERE / "dive-events.csv"
    check(sha256(path.read_bytes()).hexdigest() == m.MANIFEST, "W02")
    rows = list(read(path).values())
    for r in rows:
        for key in ("descending", "fast", "away"):
            r[key] = int(r[key])
    for tag, group in m.dive.grouped(rows, "tag").items():
        m.paired.checked(root, f"S06/sw{group[0]['date'][2:4]}_{tag[2:]}prh10.mat")
    source = m.paired.checked(root, "S01/sperm-whale-dialogues.csv")
    m.dive.reconstruct(rows, source, root / "S06")
    events = {int(r["dialogue_row"]): r for r in rows}
    check(1197 in events and 1198 not in events and len(events) == 45, "W02 sample")
    print("Baseline speed:sound", m.score(events, {}))
    raw = loadmat(root / "S06/sw15_061bprh10.mat", squeeze_me=True, variable_names=["p"])
    z = np.asarray(raw["p"], dtype=float)[:10*(26830-30)]
    z[0] = z[1]
    depth = np.roll(median_filter(z, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    starts = np.flatnonzero(np.convolve((depth <= 10).astype(int), np.ones(50, int), "valid") == 50)
    return read(source), events, depth, starts


def exchange(events, depth, starts, times, ipi, ref):
    order = sorted(times, key=times.get)
    original = {n for n in order if n.startswith("A")}
    other = set(order)-original

    def measure(keys):
        chosen = sorted(times[n] for n in keys)
        if len(chosen) < 5:
            return None
        t, fifth = float(chosen[0]), floor(chosen[4]*10)
        span = 1000*(chosen[4]-chosen[0])
        check(depth[fifth] > 10 and fifth+12050 <= len(depth), "Lost pressure coverage")
        v = (depth[round((t-1)*10)]-depth[round((t-6)*10)])/5
        delay = (starts[starts.searchsorted(fifth)]-fifth)/10
        result = (int(v >= .9), int(span < 500), int(delay >= 1200))
        return result, float(v), float(depth[fifth]), float(delay), span

    rows = []
    for seq in combinations(order, 5):
        result, v, z, delay, span = measure(seq)
        loss = sum(abs(ipi[n]-ref["A" if n in seq else "B"]) for n in order)
        removed = tuple(sorted(original-set(seq)))
        rows.append(dict(seq=seq, loss=loss, result=result, span=span, speed=v,
                         depth=z, delay=delay, removed=removed, k=len(removed)))
    check(len(rows) == 252, "Incomplete enumeration")
    check(measure(original)[0] == tuple(events[1197][f] for f in ("descending", "fast", "away")),
          "Different original outcome")
    for key in ["speed", "depth", "delay"]:
        print("All assignments", key, min(r[key] for r in rows), max(r[key] for r in rows))
    for result, n in sorted(Counter(r["result"] for r in rows).items()):
        print(n, "(descending, fast, away)", result, m.score(events, {1197: result}))
    both = [r for r in rows if "A1" in r["seq"] and "B1" not in r["seq"]]
    fixed_a = [r for r in rows if "A1" in r["seq"]]
    for name, subset in [("Both starts", both), ("A start", fixed_a), ("All", rows)]:
        fast = [r for r in subset if r["result"][1]]
        print(name, "fast/total", len(fast), len(subset), "by exchanged pairs",
              [(sum(r["k"] == k for r in fast), sum(r["k"] == k for r in subset)) for k in range(6)])
        k = min(r["k"] for r in fast)
        removed = Counter(r["removed"] for r in fast if r["k"] == k)
        print("Fewest exchanges", k, "marks removed", dict(removed))
        for title, choices in [("all", subset), ("fast", fast)]:
            best = min(r["loss"] for r in choices)
            print("Lowest total absolute IPI deviation", title, best, "ms",
                  [(r["seq"], str(r["span"])) for r in choices if r["loss"] == best])
    for r in rows:
        if r["k"] in (0, 5):
            print("Original" if not r["k"] else "Whole role swap", r)
    for key in sorted(other):
        result, *values = measure(original | {key})
        print("Transfer to A", key, values, m.score(events, {1197: result}))
    check(all(measure(original-{key}) is None for key in original), "Unexpected eligibility")
    kept = {i: r for i, r in events.items() if i != 1197}
    print("Transfer any A to B, omit ineligible row", m.score(kept, {}))
    # Additional case after the single-transfer check. Neither series keeps its size.
    for keep_starts in (True, False):
        counts = Counter()
        for pair in combinations(sorted(other), 2):
            if keep_starts and "B1" in pair:
                continue
            result, _, _, _, span = measure(original.union(pair))
            counts[str(span), m.score(events, {1197: result})] += 1
        print("Two to A, both starts fixed" if keep_starts else "Two to A, all", dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--audio", action="store_true", help="Also search S07 and S13/clickspec.csv")
    args = parser.parse_args()
    calls, events, depth, starts = replay(args.root)
    exchange(events, depth, starts, *annotations(args.root, calls))
    if args.audio:
        audio(args.root, calls)
