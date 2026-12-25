"""T-126. Search a millisecond grid for peak alignment, without behavior labels."""
import argparse
from collections import Counter
from pathlib import Path
from runpy import run_path

import numpy as np
import soundfile as sf
import xlrd
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt

# Use the released checksums, TOA reader and source-day split from #126.
original = run_path(str(Path(__file__).with_name("coda_sonar.py")))
checked = original["checked"]
S, MS, FS = 10**9, 10**6, 96000
STEP = FS // 1000
RADIUS = STEP * 2
OFFSETS = np.arange(-5, 6) * STEP * 50


def load_audio(root, name):
    audio, fs = sf.read(checked(root, f"Remote/{name}.WAV"))
    assert fs == FS and audio.ndim == 1
    bands = butter(4, [2000, 20000], btype="bandpass", fs=fs, output="sos")
    signal = np.abs(sosfilt(bands, audio))
    peaks = maximum_filter1d(signal, size=2*RADIUS+1)
    # Lookup for any eligible mark. A tie with even one rival loses.
    win = np.zeros(len(audio), dtype=bool)
    a, b = 252*STEP, len(audio)-252*STEP+1
    win[a:b] = True
    for delta in OFFSETS[OFFSETS != 0]:
        win[a:b] &= peaks[a:b] > peaks[a+delta:b+delta]
    return signal, peaks, win


def summarize(signal, peaks, mid, parity, crop, labels=None):
    """Direct check of candidate heights and of contact between closed windows."""
    levels = peaks[mid[:, None]+OFFSETS]
    first = levels == levels.max(axis=1, keepdims=True)
    first[first.sum(axis=1) != 1] = False
    odd = parity == 1
    delta = np.abs(mid[odd, None]-mid[~odd])
    # Differences of two rival offsets range from -500 to +500 ms in 50 ms steps.
    nearest = np.minimum(np.rint(delta/(50*STEP)), 10).astype(int) * 50*STEP
    clean = odd.copy()
    clean[odd] = (np.abs(delta-nearest) > 2*RADIUS).all(axis=1)

    def tally(mask):
        counts = first[mask].sum(axis=0)
        n, h, rival = int(mask.sum()), counts[5], np.delete(counts, 5).max()
        return f"{h}/{n}", rival, n >= 10 and 2*h >= n and h > rival

    even, _, _ = tally(~odd)
    test, rival, passed = tally(odd)
    disjoint, other, guard = tally(clean)
    passed = passed and 2*first[~odd, 5].sum() >= (~odd).sum()
    if labels is not None:
        for (t, row, _), p, o, w, g in zip(labels, mid, odd, first, clean):
            peak = p-RADIUS + signal[p-RADIUS:p+RADIUS+1].argmax()
            lag = (w.argmax()-5)*50 if w.any() else "tie"
            print("mark", row, t//S, crop, "odd" if o else "even", peak, lag, int(g))
        for side, mask in (("even", ~odd), ("odd", odd), ("disjoint", clean)):
            ids = np.flatnonzero(mask & first[:, 5])
            pos = {p-RADIUS + signal[p-RADIUS:p+RADIUS+1].argmax() for p in mid[ids]}
            print("distinct", side, len(ids), len(pos), len({labels[i][0]//S for i in ids}))
    return bool(passed), bool(guard), (even, test, rival, disjoint, other)


def search(kind, key, rows, audio, details, tally=None):
    signal, peaks, win = audio
    ts = np.array([r[0] for r in rows])
    parity = ts//S % 2
    at = np.rint(ts*FS/S).astype(int)
    # Crop bounds are inclusive in ms, from 0.252 <= t-crop < length-0.252.
    lo = np.maximum(0, ((ts+252*MS)*FS-len(win)*S)//(MS*FS)+1)
    hi = (ts-252*MS)//MS
    size = int(ts.max()//MS+1)
    assert (hi >= lo).all()  # All pinned marks admit some nonnegative crop.
    cover = np.zeros((2, size+1), dtype=np.int32)
    np.add.at(cover, (parity, lo), 1)
    np.add.at(cover, (parity, hi+1), -1)
    n, m = np.cumsum(cover[:, :-1], axis=1)
    grid = np.flatnonzero((n >= 10) & (m >= 10))
    if not len(grid):
        print(kind, key, "unsupported")
        return False, False, None, []

    def hits(side):
        total = np.zeros(size, dtype=np.int32)
        for a, b, p in zip(lo[side], hi[side], at[side]):
            # Each further millisecond moves the mark 96 samples earlier.
            if b >= a:
                total[a:b+1] += win[p-b*STEP:p-a*STEP+1:STEP][::-1]
        return total

    fit = hits(parity == 0)

    def choose(candidates):
        count = n[candidates]
        score = (fit[candidates]-count/11)/np.sqrt(count)
        return candidates[score == score.max()]

    best = choose(grid)
    crop = int(best[0])
    whole = grid[grid % 1000 == 0]
    integer = int(choose(whole)[0]) if len(whole) else None
    # Only now look up odd wins. The ceiling must never replace the pick.
    test = hits(parity == 1)
    half = grid[(2*fit[grid] >= n[grid]) & (2*test[grid] >= m[grid])]

    def assess(d, verbose=False):
        take = (lo <= d) & (d <= hi)
        mid = at[take]-d*STEP
        labels = [rows[j] for j in np.flatnonzero(take)] if verbose else None
        result = summarize(signal, peaks, mid, parity[take], d, labels)
        assert result[2][:2] == (f"{fit[d]}/{n[d]}", f"{test[d]}/{m[d]}")
        return result

    if kind == "match" and integer is not None:
        print("whole", key, len(whole), integer, *assess(integer)[2][:3])
    passed, guard, counts = assess(crop, details and kind == "match")
    ceiling = [int(d) for d in half if assess(d)[0]]
    if tally is not None:
        tally.update(pairs=1, eligible=len(grid), even=int(2*fit[crop] >= n[crop]),
                     odd=int(2*test[crop] >= m[crop]), passed=int(passed),
                     half=len(half), ceiling=len(ceiling))
    print(kind, key, "marks", len(ts), "eligible", len(grid), "crop", crop,
          "ties", len(best), best[-1], "wins", *counts, "pass", int(passed),
          "guard", int(guard), "half", len(half), "ceiling", len(ceiling),
          "first/last", *([ceiling[0], ceiling[-1]] if ceiling else []))
    return passed, guard and best[-1]-crop <= 4, crop, ceiling


def continuous(name, rows, audio):
    """Maximize the weaker fraction, ignoring all guards except counts and coverage."""
    signal, peaks, win = audio
    # One sample = 62,500 ticks at 6 GHz. Every possible change is at an
    # even tick, so the next tick also represents the open interval to its right.
    step, margin = 62500, 252*MS*6
    ts = np.array([r[0] for r in rows])
    parity = ts//S % 2
    left, right = ts*6-len(win)*step+margin+1, ts*6-margin+1  # [left, right)
    if name == "CETI23-225":
        left = np.maximum(left, 19980*MS*6)
        right = np.minimum(right, 20020*MS*6+1)

    # In crop coordinates, a run of center wins at samples k..l starts
    # at the upper rounding boundary of l and ends at the lower one of k.
    k, l = np.flatnonzero(np.diff(win)).reshape(-1, 2).T
    k = k+1
    start = -l*step-step//2 + l%2
    stop = -k*step+step//2 + (1-k%2)
    segments = [[] for _ in range(4)]
    for t, side, a, b in zip(ts, parity, left, right):
        if a >= b:
            continue
        segments[side].append(np.array([[a, b]]))
        x, y = np.maximum(a, 6*t+start), np.minimum(b, 6*t+stop)
        use = x < y
        segments[side+2].append(np.column_stack((x[use], y[use])))

    # Counts at each change. Count starts at or before d minus ends at
    # or before d, processing all coincident changes together.
    spans = [np.concatenate(part) for part in segments]
    offsets = np.unique(np.concatenate(spans))

    def active(bounds):
        a, b = np.sort(bounds, axis=0).T
        return a.searchsorted(offsets, side="right") - b.searchsorted(offsets, side="right")

    n, m, h, j = map(active, spans)
    keep = np.flatnonzero((n >= 10) & (m >= 10))
    i = keep[np.minimum(h[keep]/n[keep], j[keep]/m[keep]).argmax()]
    d = offsets[i]
    # Direct recount from windows at the maximizing witness.
    pos = ts*6-d
    take = (pos >= margin) & (pos+margin < len(win)*step)
    q, r = divmod(pos[take], step)
    mid = q + ((2*r > step) | ((2*r == step) & (q%2 == 1)))
    counts = summarize(signal, peaks, mid, parity[take], d)[2]
    assert counts[:2] == (f"{h[i]}/{n[i]}", f"{j[i]}/{m[i]}")
    print("continuous", name, "ticks", d, "wins", *counts[:2],
          "at-least-half", int(2*h[i] >= n[i] and 2*j[i] >= m[i]))


def retention(path, signal, rows, xls, shifts):
    """Sensitivity on 225 only. Freeze the link IDs at the original 20 s."""
    raw = np.abs(sf.read(path)[0])
    xls = np.array([t for t, _, _ in xls])

    def peaks(t):
        mid = round(int(t)*FS/S)
        a, b = max(0, mid-RADIUS), min(len(raw), mid+RADIUS+1)
        return tuple(a + int(y[a:b].argmax()) for y in (raw, signal))

    def links(d):
        shared, other = set(), set()
        for toa, row, _ in rows:
            t = toa-d*MS
            if not 0 <= t*FS < len(raw)*S:
                continue
            near = xls[np.argmin(np.abs(xls-t))]
            if abs(t-near) <= 2*MS and peaks(t) == peaks(near):
                shared.add((row, *peaks(t)))
            if row in (21842, 21832, 21837):
                other.add((row, *peaks(t)))
        return shared, other

    fixed, three = links(20000)
    assert len(fixed) == 56 and len(three) == 3
    for d in shifts:
        shared, other = links(d)
        print("retained", d, "distinct", len({f for _, _, f in shared}),
              "original", len(fixed & shared), "extra", *sorted(r for r, _, _ in three & other))


def main(root, details, bounds):
    data = {}
    for split in ("dev", "reserve"):
        for (day, name, sheet), marks in original["first_clicks"](root, split).items():
            data[name] = day, sheet, sorted(marks)
    matches, rivals, recovered = {}, set(), []
    same, different, targets = Counter(), Counter(), Counter()
    for name, (day, sheet, rows) in sorted(data.items()):
        audio = load_audio(root, name)
        key = f"{name[-3:]}/{day}/{sheet}"
        tally = None if name == "CETI23-225" else targets
        matches[name] = search("match", key, rows, audio, details, tally)
        for other, (date, _, marks) in sorted(data.items()):
            if other == name:
                continue
            cell = f"{name[-3:]}/{day}<-{other[-3:]}/{date}"
            decoy = same if day == date else different
            if search("wrong", cell, marks, audio, False, decoy)[0]:
                rivals.update((name, other))
        xls = xlrd.open_workbook(str(checked(root, f"Remote/{name}.xls"))).sheet_by_index(0)
        points = sorted((round(t*S), i+1, j) for i in range(xls.nrows)
                        for j, t in enumerate(xls.row_values(i)) if t != "")
        planted = [(t+31371*MS, i, j) for t, i, j in points]
        ok, _, shift, _ = search("plant", key, planted, audio, False)
        if ok and abs(shift-31371) <= 2:
            recovered.append(name)
        if bounds:
            continuous(name, rows, audio)
            if name == "CETI23-225":
                retention(checked(root, f"Remote/{name}.WAV"), audio[0],
                          rows, points, matches[name][3])
        del audio
    for label, group in (("eleven", targets), ("same-day wrong", same),
                         ("other-day wrong", different)):
        print("total", label, dict(group))
    ok, _, d, _ = matches["CETI23-225"]
    control = ok and abs(d-20000) <= 2
    new = [k for k, (passed, clear, shift, _) in matches.items() if k != "CETI23-225"
           and passed and clear and 2 < shift % 1000 < 998 and k not in rivals]
    print("control", control, "planted", len(recovered), "new", len(new), *new)
    for day in sorted({v[0] for v in data.values()}):
        left = [k for k in matches if k != "CETI23-225" and data[k][0] != day]
        print("omit", day, len(set(left) & set(new)), len(left))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--continuous", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details, args.continuous)
