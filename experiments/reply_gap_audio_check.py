"""Independent recount for reply-gap-audio-plan.md; gate before scoring.

python3 -I experiments/reply_gap_audio_check.py DATA_DIR [--gate | --cases | --posthoc | --tags | --injection]
"""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import hashlib
import math
from pathlib import Path
import random
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.stats import binom, fisher_exact


T124_HASHES = {
    'reply_direction_2018.py': 'c91b7c41b49dd2b6392049da5cf25acc9efab52839bb71c94b739cff98c0b577',
    'reply_direction.py': '0e1cfbec42da624d593907e1a827a70fd3e1308d9861ac34715906607992cc0a',
    'ipi_roles.py': 'f7df4415392dbf532ce04bb6d5eb9b93af6bbdc9dfbcbfbfbdec2ea779fbebe2',
}


def manifest(filename):
    return {path: digest for digest, path in
            (line.split(maxsplit=1) for line in Path(__file__).with_name(filename).read_text().splitlines())}


def verify(path, expected):
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != expected:
        raise SystemExit(f"Checksum mismatch: {path}")


def worksheet(path):
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    return [tuple(float(value) for value in sheet.row_values(i, 4) if value != "")
            for i in range(1, sheet.nrows)]


def alignment(x, fs, clicks, rng):
    radius = round(fs * .002)
    centers = np.rint(np.asarray(clicks) * fs).astype(int)
    noise = np.median(x[rng.integers(len(x), size=200)])

    def ratio(peak):
        return peak / noise if noise else (math.inf if peak else 0.)

    peak = np.median([x[max(i - radius, 0):min(i + radius + 1, len(x))].max(initial=0)
                      if -radius <= i < len(x) + radius else 0 for i in centers])
    before = ratio(peak)
    if before >= 5:
        return before, before, 0.
    envelope = maximum_filter1d(x, 2 * radius + 1, mode="constant")
    offsets = np.arange(-1000, 1001) / 1000
    indices = centers + np.rint(offsets[:, None] * fs).astype(int)
    values = np.where((indices >= 0) & (indices < len(x)),
                      envelope[indices.clip(0, len(x) - 1)], 0)
    medians = np.median(values, axis=1)
    best = medians.argmax()
    return before, ratio(medians[best]), float(offsets[best])


def bounds(coda):
    return coda["s"], coda["s"] + coda["d"]


def overlaps(a, b, pad=0.):
    return a[0] <= b[1] + pad and b[0] - pad <= a[1]


def waveform(path):
    wave, fs = sf.read(path)
    if wave.ndim == 2:
        wave = wave.mean(axis=1)
    return sosfiltfilt(butter(4, (2000, 24000), fs=fs, btype="bandpass", output="sos"), wave), fs


def click_peaks(x, fs, times):
    radius = round(fs * .002)
    centers = np.rint(np.asarray(times) * fs).astype(int)
    return np.array([x[max(i - radius, 0):min(i + radius + 1, len(x))].max(initial=0)
                     if -radius <= i < len(x) + radius else 0 for i in centers])


def load(data, recs, tags=False):
    audio = manifest('may-audio.sha256')
    rng = np.random.default_rng(20261221)
    pool = defaultdict(list)
    inputs = {}
    for name, codas in recs.items():
        if not codas:
            continue
        rows = [r for r in worksheet(data / "S04" / f"{name}.xls") if len(r) >= (2 if tags else 1)]
        clicks = {(r[0], r[-1] - r[0]): r for r in rows}
        known = {speaker: [t for c in codas if c['spk'] == speaker
                           for t in clicks[c['s'], c['d']]] for speaker in 'WO'}
        path = f'S04/{name}.flac'
        verify(data / path, audio[path])
        x, fs = waveform(data / path)
        if tags:
            x = x.astype(np.float32)
        np.abs(x, out=x)
        before, after, offset = alignment(x, fs, known['W'], rng)
        if after < 5:
            print(f"{name}: alignment {before:.3f} -> {after:.3f}, best offset {offset:+.3f} s; dropped")
            continue
        peaks = {speaker: click_peaks(x, fs, np.asarray(times) + offset) for speaker, times in known.items()}
        pool[name[:6]].extend(peaks['W'])
        base = np.percentile(peaks['W'], 10) if len(peaks['W']) >= 20 else None
        # Peaks below the smallest tested threshold cannot suppress taller peaks.
        distance = round(.030 * fs) if tags else .030 * fs
        idx, props = find_peaks(x, height=0 if base is None else (.5 if tags else .3) * base, distance=distance)
        inputs[name] = (before, after, offset, base, peaks, idx / fs - offset, props['peak_heights'],
                        [(r[0], r[-1]) for r in rows])
    return {name: (before, after, offset, base if base is not None else np.percentile(pool[name[:6]], 10),
                   peaks, times, heights, rows)
            for name, (before, after, offset, base, peaks, times, heights, rows) in inputs.items()}


def detect(times, heights, threshold, max_gap):
    clicks = times[heights >= threshold]
    candidates = []
    trains = 0
    for group in np.split(clicks, np.flatnonzero(np.diff(clicks) > max_gap) + 1):
        if len(group) < 3:
            continue
        if len(group) > 15 or group[-1] - group[0] > 3.:
            trains += 1
        else:
            candidates.append((group[0], group[-1], len(group)))
    return candidates, trains


def posthoc_groups(clicks, rows, max_gap):
    row_starts = []
    keep = np.ones(len(clicks), dtype=bool)
    for start, end in rows:
        start, end = start - .05, end + .05
        left, right = clicks.searchsorted(start), clicks.searchsorted(end, side='right')
        keep[left:right] = False
        row_starts.append(start)
    clicks = clicks[keep]
    if not len(clicks):
        return clicks, []
    row_starts = np.sort(row_starts)
    # Neither surviving endpoint is inside any widened row.
    intervening = row_starts.searchsorted(clicks[1:]) > row_starts.searchsorted(clicks[:-1], side='right')
    split = np.flatnonzero((np.diff(clicks) > max_gap) | intervening) + 1
    return clicks, np.split(clicks, split)


def gap_bin(start, previous):
    if previous is None or previous['spk'] != 'O':
        return None
    gap = start - bounds(previous)[1]
    return 'overlap' if gap < 0 else 'quick' if gap <= 2 else 'later' if gap <= 4 else None


def annotated(codas):
    for i, c in enumerate(codas):
        if c['spk'] == 'W':
            yield c, gap_bin(c['s'], codas[i - 1] if i else None)


def recall(codas, candidates):
    hits = total = near_hits = near_total = 0
    for c, label in annotated(codas):
        hit = any(overlaps(bounds(c), span) for span in candidates)
        hits += hit
        total += 1
        if label in ('quick', 'later'):
            near_hits += hit
            near_total += 1
    return hits, total, near_hits, near_total


def tag_report(inputs, recs, reference):
    by_tag, updated, _, _ = score(inputs, recs)
    before = reference.per_recording(recs)
    after = reference.per_recording(updated)
    for tag, (unmarked, marked) in sorted(by_tag.items()):
        names = [name for name in reference.FILES if name.startswith(tag)]
        recordings = [name for name in names if name in inputs]
        coverage = []
        for name in recordings:
            _, _, _, base, _, times, heights, _ = inputs[name]
            coverage.append(recall(recs[name], detect(times, heights, .5 * base, 1.)[0]))
        hits, total, near_hits, near_total = map(sum, zip(*coverage))
        added = sum(len(updated[name]) - len(recs[name]) for name in names)
        bins = ('overlap', 'quick', 'later')
        u, a = ('/'.join(str(counts[b]) for b in bins) for counts in (unmarked, marked))
        o, e, r = reference.ratio(*before, names, 'W')
        new_o, new_e, new_r = reference.ratio(*after, names, 'W')
        print(f"{tag}: recordings {len(recordings)}; wearer {total}; recall {hits}/{total}; "
              f"recall 0–4 s {near_hits}/{near_total}; unmarked {added}; overlap/quick/later {u} vs {a}; "
              f"T-124 {o} vs {e:.6f} (O/E {r:.6f}); rerun {new_o} vs {new_e:.6f} (O/E {new_r:.6f})")


def injection_report(data, recs):
    audio = manifest('may-audio.sha256')
    rng = random.Random(20261221)
    offsets = (.25, .75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75)
    skips = Counter()
    counts = np.zeros((len(offsets), 2, 3), dtype=int)
    attempted = 0
    for name, codas in recs.items():
        if not any(c['spk'] == 'O' for c in codas):
            continue
        rows = [r for r in worksheet(data / 'S04' / f'{name}.xls') if len(r) >= 2]
        clicks = {(r[0], r[-1] - r[0]): r for r in rows}
        wearer = [clicks[c['s'], c['d']] for c in codas if c['spk'] == 'W']
        marked = [(r[0], r[-1]) for r in rows]
        starts = [c['s'] for c in codas]
        path = f'S04/{name}.flac'
        verify(data / path, audio[path])
        y, fs = waveform(data / path)
        y = y.astype(np.float32)
        # SciPy's peak finder takes float64; store the exact float32 envelope values once.
        envelope = np.empty(len(y))
        np.abs(y, out=envelope)
        wearer_peaks = click_peaks(envelope, fs, [t for row in wearer for t in row]).astype(np.float32)
        threshold = .5 * np.percentile(wearer_peaks, 10)
        distance = round(.030 * fs)
        for i, c in enumerate(codas):
            if c['spk'] != 'O':
                continue
            loud = click_peaks(envelope, fs, clicks[c['s'], c['d']]).max() >= threshold
            for k, g in enumerate(offsets):
                donor = rng.choice(wearer)
                attempted += 1
                start = bounds(c)[1] + g
                stop = start + (donor[-1] - donor[0])
                if i + 1 < len(codas) and starts[i + 1] <= start:
                    skips['next coda'] += 1
                    continue
                if any(overlaps((start, stop), r, .05) for r in marked):
                    skips['marked'] += 1
                    continue
                i0, i1 = round((donor[0] - .010) * fs), round((donor[-1] + .010) * fs)
                j0 = round((start - .010) * fs)
                j1 = j0 + i1 - i0
                if min(i0, j0) < 0 or max(i1, j1) > len(y):
                    skips['outside signal'] += 1
                    continue
                envelope[j0:j1] = np.abs(y[j0:j1] + y[i0:i1])
                idx, props = find_peaks(envelope, height=threshold, distance=distance)
                np.abs(y[j0:j1], out=envelope[j0:j1])
                times = idx / fs
                label = 'quick' if g <= 2 else 'later'
                target = (start - .010, stop + .010)

                def matches(span):
                    if not overlaps(span, target):
                        return False
                    prev = bisect_left(starts, span[0])
                    return gap_bin(span[0], codas[prev - 1] if prev else None) == label

                candidates, _ = detect(times, props['peak_heights'], threshold, 1.)
                frozen = any(matches(span) and not any(overlaps(span, r, .05) for r in marked)
                             for span in candidates)
                _, groups = posthoc_groups(times, marked, 1.)
                clickwise = any(3 <= len(group) <= 15 and group[-1] - group[0] <= 3.
                                and matches((group[0], group[-1])) for group in groups)
                counts[k, 0] += (1, frozen, clickwise)
                if loud:
                    counts[k, 1] += (1, frozen, clickwise)
    assert counts[:, 0, 0].sum() + skips.total() == attempted
    print("Skips: " + ', '.join(f"{reason} {skips[reason]}" for reason in ('next coda', 'marked', 'outside signal')))
    print("Counts: valid/frozen/click-by-click")
    quick, later = counts[:4].sum(axis=0), counts[4:].sum(axis=0)
    for label, (all_counts, loud_counts) in zip([*(f"g={g:.2f}" for g in offsets), 'quick', 'later'],
                                                [*counts, quick, later]):
        a, b = ('/'.join(map(str, row)) for row in (all_counts, loud_counts))
        print(f"{label}: all {a}; loud {b}")
    for label, (valid, frozen, clickwise) in zip(('all', 'loud'), quick):
        print(f"Quick power {label}: frozen P(X<=3)={binom.cdf(3, 8, frozen / valid):.9g}; "
              f"click-by-click P(X=0)={(1 - clickwise / valid)**8:.9g}")


def gate(inputs, recs):
    hits = total = near_hits = near_total = 0
    for name, (before, after, offset, base, peaks, times, heights, _) in inputs.items():
        threshold = .5 * base
        candidates, _ = detect(times, heights, threshold, 1.)
        shares = []
        for speaker, p in peaks.items():
            k = np.count_nonzero(p > threshold)
            shares.append(f"{speaker} {k}/{len(p)} ({k / len(p):.2%})" if len(p) else f"{speaker} 0/0 (n/a)")
        print(f"{name}: alignment {before:.3f} -> {after:.3f}, offset {offset:+.3f} s, "
              f"T={threshold:.9g} ({'recording' if len(peaks['W']) >= 20 else 'tag pool'}), " + ', '.join(shares))
        h, t, nh, nt = recall(recs[name], candidates)
        hits += h
        total += t
        near_hits += nh
        near_total += nt
    print(f"Recall overall: {hits}/{total}" + (f" ({hits / total:.2%})" if total else " (n/a)"))
    print(f"Recall 0–4 s: {near_hits}/{near_total}" + (f" ({near_hits / near_total:.2%})" if near_total else " (n/a)"))
    passed = bool(total and 5 * hits >= 4 * total and (near_total < 10 or 5 * near_hits >= 4 * near_total))
    print(f"Gate: {'PASS' if passed else 'FAIL (not informative)'}")
    return passed


def score(inputs, recs, factor=.5, max_gap=1., remaining_picks=None):
    by_tag = defaultdict(lambda: (Counter(), Counter()))
    updated = {name: codas.copy() for name, codas in recs.items()}
    quick_cases = []
    trains = Counter()
    for name, (_, _, _, base, _, times, heights, rows) in inputs.items():
        tag = name[:6]
        unmarked, marked = by_tag[tag]
        codas = recs[name]
        starts = [c['s'] for c in codas]
        marked.update(label for _, label in annotated(codas) if label is not None)
        if remaining_picks is None:
            candidates, n = detect(times, heights, factor * base, max_gap)
        else:
            clicks, groups = posthoc_groups(times[heights >= factor * base], rows, max_gap)
            for click in clicks:
                i = bisect_left(starts, click)
                label = gap_bin(click, codas[i - 1] if i else None)
                if label in ('quick', 'later'):
                    remaining_picks[label] += 1
            candidates = [(g[0], g[-1], len(g)) for g in groups if 3 <= len(g) <= 15 and g[-1] - g[0] <= 3.]
            n = len(groups) - len(candidates)
        trains[tag] += n
        for candidate in candidates:
            if remaining_picks is None and any(overlaps(candidate, r, .05) for r in rows):
                continue
            start, end, size = candidate
            updated[name].append({'s': start, 'd': end - start, 'spk': 'W', 'date': tag})
            i = bisect_left(starts, start)
            previous = codas[i - 1] if i else None
            label = gap_bin(start, previous)
            if label is not None:
                unmarked[label] += 1
            if label == 'quick':
                quick_cases.append((name, start, end, size, start - bounds(previous)[1]))
        updated[name].sort(key=lambda c: c['s'])
    return by_tag, updated, quick_cases, trains


def report(result, reference, passed):
    by_tag, updated, _, trains = result
    u, a = Counter(), Counter()
    for tag, (unmarked, annotated_counts) in sorted(by_tag.items()):
        u.update(unmarked)
        a.update(annotated_counts)
        print(f"{tag}: unmarked {dict(unmarked)}, annotated {dict(annotated_counts)}, long trains {trains[tag]}")
    cells = [[c['quick'], c['later']] for c in (u, a)]
    print(f"Unmarked: overlap {u['overlap']}, quick {u['quick']}, later {u['later']}")
    print(f"Annotated: overlap {a['overlap']}, quick {a['quick']}, later {a['later']}")
    p = fisher_exact(cells, alternative='greater').pvalue
    print(f"One-sided Fisher p: {p:.9g}")
    obs, exp = reference.per_recording(updated)
    o, e, r = reference.ratio(obs, exp, reference.FILES, 'W')
    rng = random.Random(1)
    draws = [reference.ratio(obs, exp, [rng.choice(reference.FILES) for _ in reference.FILES], 'W')[2]
             for _ in range(2000)]
    draws = sorted(d for d in draws if not math.isnan(d))
    lo, hi = draws[int(.025 * len(draws))], draws[int(.975 * len(draws)) - 1]
    print(f"Rerun wearer: {o} vs {e:.6f}; O/E {r:.6f}, 95% recording CI [{lo:.6f}, {hi:.6f}]")
    if passed is None:
        return
    verdict = 'inconclusive'
    if not passed:
        verdict = 'not informative'
    elif u['quick'] >= 8 and p <= .05 and (r >= .8 or hi >= 1):
        verdict = 'missing marks explain the 2018 shortage'
    elif u['quick'] <= 3 and r < .8 and hi < 1:
        verdict = 'the shortage is not missing marks'
    print(f"Verdict under primary rules: {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_dir', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--gate', action='store_true')
    mode.add_argument('--cases', action='store_true')
    mode.add_argument('--posthoc', action='store_true')
    mode.add_argument('--tags', action='store_true')
    mode.add_argument('--injection', action='store_true')
    args = parser.parse_args()
    assert [gap_bin(s, {'s': 0., 'd': 1., 'spk': 'O'}) for s in (0., 1., 3., 3.01, 5., 5.01)] == [
        'overlap', 'quick', 'quick', 'later', 'later', None]
    data = args.data_dir
    for path, digest in T124_HASHES.items():
        verify(data / 't124' / path, digest)
    sys.path.insert(0, str(data / 't124'))
    import reply_direction_2018 as reference

    xls = manifest('inputs.sha256')
    for name in reference.FILES:
        path = f'S04/{name}.xls'
        verify(data / path, xls[path])
    recs, _, _ = reference.read(data / 'S04')
    if args.injection:
        injection_report(data, recs)
        return
    inputs = load(data, recs, tags=args.tags)
    if args.tags:
        tag_report(inputs, recs, reference)
        return
    if args.posthoc:
        clicks, groups = posthoc_groups(np.array([0., .1, .2, .4, .5]), [(.2, .3)], 1.)
        assert clicks.tolist() == [0., .1, .4, .5] and [g.tolist() for g in groups] == [[0., .1], [.4, .5]]
        for factor in (.5, .3):
            print(f"\nPOST HOC (not in the plan): threshold factor={factor}")
            picks = Counter()
            result = score(inputs, recs, factor=factor, remaining_picks=picks)
            report(result, reference, None)
            print(f"Remaining picks: quick {picks['quick']}, later {picks['later']}")
            print("Unmarked quick cases (recording, start, end, clicks, gap):")
            for name, start, end, size, gap in result[2]:
                print(f"{name}\t{start:.6f}\t{end:.6f}\t{size}\tg={gap:.6f}")
            if not result[2]:
                print("None")
        return
    if args.cases:
        for name, start, end, size, gap in score(inputs, recs)[2]:
            print(f"{name}\t{start:.6f}\t{end:.6f}\t{size}\tg={gap:.6f}")
        return
    passed = gate(inputs, recs)
    if args.gate:
        return
    print('\nPrimary')
    report(score(inputs, recs), reference, passed)
    for factor, max_gap in [(.3, 1.), (.7, 1.), (.5, .7)]:
        print(f'\nSensitivity: threshold factor={factor}, maximum gap={max_gap} s')
        report(score(inputs, recs, factor, max_gap), reference, passed)
    all_focal, _, _ = reference.read(data / 'S04', voice=False)
    print('\nSensitivity: all focal rows')
    report(score(inputs, all_focal), reference, passed)


if __name__ == '__main__':
    main()
