"""Locate the six W03 May triplets on the S04 mono sample clock."""
import argparse
import csv
import subprocess
from collections import defaultdict
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
from bisect import bisect_left, bisect_right
from itertools import combinations, product

import numpy as np
import xlrd
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
STEM = 'S04/sw140b_Coda_27'
MS = 60                  # 60 kHz mono
TOL = 2*MS


def checked(root, ext, manifest):
    rel = STEM + ext
    hashes = {n: h for h, n in (line.split() for line in (HERE/manifest).read_text().splitlines())}
    path = root/rel
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != hashes[rel]:
            raise ValueError(f'Check {rel} against {manifest}')
    return path


def load(root):
    sheet = xlrd.open_workbook(str(checked(root, '.xls', 'inputs.sha256'))).sheet_by_index(0)
    labels = defaultdict(list)
    for i in range(1, sheet.nrows):
        for j, value in enumerate(sheet.row_values(i)[4:], 1):
            if value != '':
                labels[round(value*60000)].append(f'{i+1}.{j}')
    path = checked(root, '.flac', 'may-audio.sha256')
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-'])
    audio = np.frombuffer(raw, '<i2').astype(float)/32768
    print('sheet rows, marks, unique samples, audio samples', sheet.nrows-1,
          sum(map(len, labels.values())), len(labels), len(audio))
    return labels, audio


def triples():
    with (HERE/'paired-starts.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if r['recording'] == Path(STEM).name:
                lag = Decimal(r['lag_ms'])
                gap = lag - Decimal(r['margin_ms'])
                yield f"{r['earlier']}/{r['later']}", np.array([0, round(MS*lag), round(MS*gap)])


def clusters(origins):
    """Candidate indices in original order, grouped by consecutive positions."""
    if len(origins):
        yield from np.split(np.arange(len(origins)), np.flatnonzero(np.diff(origins) > 2*TOL)+1)


def peaks(audio, centers, width):
    """Return sample times, peak amplitudes, ratios and near-limit flags."""
    radius = width*MS
    local = audio[centers[:, None]+np.arange(-radius, radius+1)]
    noise = audio[centers[:, None]+np.arange(-20*MS, -5*MS)]
    levels = abs(local-local.mean(1, keepdims=True))
    t = centers + levels.argmax(1) - radius
    a = levels.max(1)
    sd = noise.std(1)
    r = np.divide(a, sd, out=np.zeros_like(a), where=sd > 0)
    return t, a, r, abs(local).max(1) >= .999


def locate(times, offsets):
    origins = np.unique(times[:, None]-offsets)
    pos = origins[:, None]+offsets
    k = np.clip(np.searchsorted(times, pos), 1, len(times)-1)
    nearest = np.where(pos-times[k-1] <= times[k]-pos, times[k-1], times[k])
    errors = abs(nearest-pos)
    return origins, errors, nearest


def safe(samples):
    return (samples-1)//2 if samples > 0 else 'NA'


def describe(origin, near, offsets, labels, audio):
    print('  origin', origin, 'nearest row.click',
          *['/'.join(labels[t]) for t in near], 'samples', *near)
    for width in (2, 5):
        t, a, r, clip = peaks(audio, origin+offsets, width)
        lag, lead = t[1]-t[0], t[2]-t[1]
        print('  width', width, 'shifts', *(t-origin-offsets), 'peak', *a.round(5),
              'ratio', *r.round(3), 'clip', *map(int, clip), 'pass',
              bool(min(r) >= 5 and min(a) >= .01 and not any(clip)))
        print('  lag and lead (samples)', lag, lead, 'ms', round(lag/MS, 6),
              round(lead/MS, 6), 'safe errors (samples)',
              safe(200*MS-lag), safe(lead))


def audit(name, offsets, labels, audio):
    times = np.array(sorted(labels))
    print(name, 'offsets', *offsets)
    for shift in (0, -40, -20, 20, 40):
        adjusted = offsets + [0, shift*MS, 0]
        origins, errors, near = locate(times, adjusted)
        good = np.flatnonzero(errors.max(1) <= TOL)
        groups = [good[g] for g in clusters(origins[good])]
        pos = origins[:, None]+adjusted
        covered = (pos.min(1) >= 20*MS) & (pos.max(1)+5*MS < len(audio))
        print(' shift', shift, 'sheet exact, locations', sum(errors.max(1) == 0), len(groups),
              'audio available', sum(covered), '/', len(origins))
        # Avoid decoding the same window multiple times for different anchors.
        centers, inverse = np.unique(pos[covered].ravel(), return_inverse=True)
        for width in (2, 5):
            _, a, r, clip = peaks(audio, centers, width)
            loud = (a[inverse].reshape(-1, 3) >= .01).all(1)
            ratio = r[inverse].reshape(-1, 3).min(1)
            valid = loud & (ratio >= 5)
            hits = origins[covered][valid]
            clipped = clip[inverse].reshape(-1, 3).any(1)[valid]
            print('  width', width, 'locations, unclipped locations, best minimum ratio',
                  len(list(clusters(hits))), len(list(clusters(hits[~clipped]))),
                  round(ratio[valid].max(initial=0.), 3))
            if name == 'A6/b6' and shift == 0:
                for group in clusters(hits):
                    print('  waveform origins (sample, clipping flag)',
                          [(int(hits[i]), bool(clipped[i])) for i in group])
        if shift == 0:
            for group in groups:
                i = min(group, key=lambda j: (errors[j].max(), errors[j].sum(), origins[j]))
                if covered[i]:
                    describe(origins[i], near[i], offsets, labels, audio)
                else:
                    print('  incomplete audio at', origins[i])


def raw_peaks(audio):
    """Reproduce the failed first pass, including its distance prefilter."""
    from scipy.signal import find_peaks
    magnitude = abs(audio)
    # Fast prefilter. Verify exact rules against the original waveform.
    _, info = find_peaks(magnitude, height=.01, distance=301, plateau_size=True)
    result = []
    for i in info['left_edges']:
        if i < 1200 or i+300 >= len(audio):
            continue
        if magnitude[i-300:i+301].argmax() != 300:
            continue
        if magnitude[i-120:i+121].max() >= .999:
            continue
        sd = audio[i-1200:i-300].std()
        if sd and magnitude[i] >= 5*sd:
            result.append(int(i))
    print('raw peaks', len(result))
    return result


def independent(audio):
    """Center amplitudes, then scan in overlapping chunks to limit memory."""
    base = float(np.median(audio))
    result = []
    for start in range(0, len(audio), 1000000):
        left = max(0, start-300)
        mag = abs(audio[left:start+1000300]-base)
        possible = np.flatnonzero((mag >= .01) & (mag == maximum_filter1d(mag, 601)))
        for k in possible:
            i = int(k+left)
            if i < max(1200, start) or i >= min(len(audio)-300, start+1000000):
                continue
            if mag[k-300:k+301].argmax() != 300:
                continue
            if abs(audio[i-120:i+121]).max() >= .999:
                continue
            sd = audio[i-1200:i-300].std()
            if sd and mag[k] >= 5*sd:
                result.append(i)
    print('baseline', base, 'free peaks', len(result))
    return result


def between(ts, lo, hi):
    return ts[bisect_left(ts, lo):bisect_right(ts, hi)]


def triplets(ts, d, h, tol):
    for x in ts:
        for y in between(ts, x+d-tol, x+d+tol):
            for z in between(ts, x+h-tol, x+h+tol):
                yield x, y, z


def finish(ts, prefix):
    if len(prefix) == 5:
        if 5*(prefix[2]-prefix[0]) >= 7*(prefix[4]-prefix[2]):
            yield prefix
        return
    step = 200 if len(prefix) <= 2 else 100
    cap = 320 if len(prefix) <= 2 else 200
    for t in between(ts, prefix[-1]+step*MS, prefix[-1]+cap*MS):
        yield from finish(ts, prefix+(t,))


def full(ts, x, y, z):
    for a, b in product(finish(ts, (x, z)), finish(ts, (y,))):
        if set(a).isdisjoint(b):
            yield a, b


def search(ts, name, offsets, details):
    print(name)
    for shift in (0, -40, -20, 20, 40):
        d, h = int(offsets[1])+MS*shift, int(offsets[2])
        hits = [list(triplets(ts, d, h, tol)) for tol in (30, 120, 300)]
        print('  shift', shift, 'triple counts', *map(len, hits))
        if name == 'A6/b6':
            pairs = clean = 0
            for x, y, z in hits[1]:
                if shift == 0 and details:
                    print('   candidate', x, y, z, 'lag and lead (samples)', y-x, z-y)
                for a, b in full(ts, x, y, z):
                    extra = len(between(ts, x, max(a[-1], b[-1]))) - 10
                    pairs += 1
                    clean += extra == 0
                    if shift == 0 and details:
                        print('   tracks', a, b, 'extra', extra)
            print('  full pairs and no-extra counts', pairs, clean)


def chains(ts):
    n = 0
    hits = {}
    for name, (_, d, h) in triples():
        hits[name] = list(triplets(ts, int(d), int(h), TOL))
    for x, y, z in hits['b4/A4']:
        for y2, p, q in hits['A4/b5']:
            for p2, r, s in hits['b5/A5']:
                if y == y2 and p == p2 and len({x, y, z, p, q, r, s}) == 7:
                    n += 1
                    print('chain', x, y, z, p, q, r, s)
                    for a, b, c in hits['A6/b6']:
                        if 0 < a-r <= 960000 and 0 < b-p <= 960000:
                            print('within 16 s', a, b, c)
    print('linked chains', n)


def blocks(ts, audio, labels):
    mag = abs(audio-np.median(audio))
    cuts = np.flatnonzero(np.diff(ts) > 10*MS)+1
    groups = {int(g[mag[g].argmax()]): g.tolist() for g in np.split(ts, cuts)}
    reduced = list(groups)
    print('collapsed peaks, blocks', len(reduced), len(reduced)-9)
    d, h = dict(triples())['A6/b6'][1:]
    counts = {shift: 0 for shift in (0, -40, -20, 20, 40)}

    viable = set()
    n = 0

    def split(t):
        a, b, c, e = np.diff(t)
        return (200*MS <= a <= 320*MS and 200*MS <= b <= 320*MS
                and 100*MS <= c <= 200*MS and 100*MS <= e <= 200*MS
                and 5*(a+b) >= 7*(c+e))

    for i in range(len(reduced)-9):
        span = reduced[i:i+10]
        for slots in combinations(range(1, 10), 4):
            a = [span[0]] + [span[j] for j in slots]
            if not split(a):
                continue
            b = [v for v in span if v not in a]
            if not split(b):
                continue
            lag, lead = b[0]-a[0], a[1]-b[0]
            viable.add(i)
            n += 1
            print('partition', i, a, b, 'lag and lead', lag, lead)
            for shift in counts:
                if abs(lag-d-shift*MS) <= 5*MS and abs(a[1]-a[0]-h) <= 5*MS:
                    counts[shift] += 1
                    if shift == 0:
                        print('  peak groups', [groups[j] for j in span])
                        print('  safe errors in samples', safe(200*MS-lag), safe(lead))
                        for group in (a, b):
                            nearest = min((abs(u-v), u, v) for u in group for v in labels)
                            print('  level range', *np.round([min(mag[group]), max(mag[group])], 6),
                                  'nearest mark (distance, peak, mark)', nearest)
    print('viable blocks, partitions', len(viable), n)
    print('5 ms partitions by displacement', counts)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--details', action='store_true')
    p.add_argument('--raw', action='store_true',
                   help='only repeat the abandoned raw peak and triplet counts')
    args = p.parse_args()
    labels, audio = load(args.root)
    if args.raw:
        ts = raw_peaks(audio)
        d, h = dict(triples())['A6/b6'][1:]
        print('raw triplets only', len(list(triplets(ts, int(d), int(h), TOL))))
        return
    for name, offsets in triples():
        audit(name, offsets, labels, audio)
    ts = independent(audio)
    blocks(ts, audio, labels)
    chains(ts)
    for name, offsets in triples():
        search(ts, name, offsets, args.details)


if __name__ == '__main__':
    main()
