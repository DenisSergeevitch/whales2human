"""T-779 audit. Independent PDF stencil, event joins and scalar Brier changes."""
from csv import DictReader
from hashlib import sha256
from io import BytesIO
from math import floor, isfinite
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from PIL import Image
from pypdf import PdfReader
import rdata
from scipy.ndimage import correlate


def verify(blob, key):
    if sha256(blob).hexdigest() != key:
        raise ValueError(key)


def nordic(file):
    verify(file.read_bytes(), '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb')
    grid = [{}, {}, {}]
    target = ['sw05_199a', 'sw05_199b', 'sw05_199c']
    table = rdata.read_rda(file)['mtab']
    fields = ['Tag_ID', 'Start_UTC', 'Session', 'depth_first', 'nBUZZ']
    for label, start, session, depth, n in table[fields].itertuples(index=False, name=None):
        if label not in target:
            continue
        try:
            z = float(depth)
        except (ValueError, TypeError):
            z = float('nan')
        try:
            flag = float(n)
        except (ValueError, TypeError):
            flag = float('nan')
        grid[target.index(label)][round(start*1000)] = (z, flag, session == 'Baseline')
    return grid


def figure(file):
    verify(file.read_bytes(), 'd63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3')
    b = PdfReader(file).pages[127]['/Resources']['/XObject']['/Im12'].get_data()
    verify(b, '9502e0911167d043dd2e4a719bbc9123f0108d2c0b50a43028877f582d7ba528')
    pic = Image.open(BytesIO(b))
    ref = pic.convert('RGB')
    # Correlate the 37-pixel outline directly. The centre is the 7th scanline.
    template = np.zeros((13, 15), dtype=int)
    for i, span in enumerate([0, 1, 1, 2, 3, 3, 4, 4, 5, 6, 6, 7]):
        template[i, 7-span] = template[i, 7+span] = 1
    template[11, :] = 1
    template[9, 2] = 1  # T-174 rolls by (-3,+5), reading y+3, x-5.
    assert template.sum() == 37
    matches = correlate((np.asarray(pic.convert('L')) < 45).astype(int), template)
    return ref.load(), matches


def gulf(pic, matches, shift=0, limit=31):
    frames = []
    for zero, left, right in [(68, 156, 1085), (334, 174, 1085), (600, 278, 1082)]:
        rows = {}
        marked = {floor(660+(col-249)*240/717+shift)
                  for col in range(left, right+1)
                  if max(matches[zero+20:zero+185, col]) >= limit}
        for minute in range(600, 960):
            col = round(249+(minute-660)*717/240)
            if left <= col <= right:
                ys = []
                for y in range(-2, 185):
                    r, g, b = pic[col, zero+y]
                    if max(r, g, b)-min(r, g, b) > 55 and g <= max(r, b)+55:
                        ys.append(y)
                depth = 4*median(ys) if ys else float('nan')
                rows[60000*minute] = depth, int(minute in marked), True
        frames.append(rows)
    return frames


def decisions(grid):
    result = {}
    # Look up integer grid positions from first timestamps, with no binary search.
    for number, t in enumerate(sorted(grid[0]), 1):
        z, seen = [], []
        for stream in grid:
            origin = min(stream)
            edge = origin+(t-origin)//60000*60000
            try:
                h = [stream[edge+60000*d] for d in [-5, -4, -3, -2, -1, 0, 2]]
            except KeyError:
                break
            if any(not ok or not isfinite(d) for d, _, ok in h):
                break
            if any(not isfinite(n) for _, n, _ in h[:5]):
                break
            z.append([d for d, _, _ in h])
            seen.append(any(n for _, n, _ in h[1:4]))
        if len(z) != 3 or min(a[5] for a in z) <= 50:
            continue
        mid = sorted(range(3), key=lambda i: z[i][5])[1]
        def distance(i, k):
            return abs(z[i][k]-z[mid][k])
        near, far = sorted({0, 1, 2}-{mid}, key=lambda i: distance(i, 5))
        if distance(near, 5) < 20 or distance(near, 5) == distance(far, 5) or seen[near] == seen[far]:
            continue
        if distance(near, 6) == distance(far, 6):
            continue
        response = int(distance(near, 6) < distance(far, 6))
        values = []
        for k in [3, 4, 5]:
            x = distance(near, k)
            y = distance(far, k)
            values.append((y-x)/(x+y+1))
        result[number] = near, mid, far, int(seen[near]), response, .5+.45*sorted(values)[1]
    return result


def risks(data):
    # Expand each update as a change in square loss, then aggregate by subset.
    n = len(data)
    base = sum((p-y)**2 for *_, y, p in data)
    diff = [.1*(p-y)+.0025 for *_, y, p in data]
    chosen = sum(change for change, item in zip(diff, data) if item[3])
    count = sum(item[3] for item in data)
    return [(base+d)/n for d in [0, chosen, sum(diff)-chosen, sum(diff), sum(diff)*count/n]]


def audit(key, data, saved):
    original = {int(row['minute']): row for row in saved if row['record'] == key}
    assert set(original) == set(data)
    for i, vals in data.items():
        assert vals[:5] == tuple(int(original[i][s]) for s in ('near', 'middle', 'far', 'marked', 'stayed'))
        assert abs(vals[5]-float(original[i]['p'])) < 1e-12
    print(key, len(data), 'rows agree, losses', [round(x, 9) for x in risks(list(data.values()))])
    if key in ('Norway', 'Gulf'):
        changes = []
        for deleted in data:
            history, update, reverse, blanket, matched = risks([r for i, r in data.items() if i != deleted])
            changes.append([z-update for z in [history, reverse, blanket, matched]])
        print('omissions (worst, reversals)', [(round(min(g), 9), sum(x <= 0 for x in g))
                                                  for g in zip(*changes)])


def main(norway, report, details):
    with details.open(newline='') as f:
        saved = list(DictReader(f, delimiter='\t'))
    audit('Norway', decisions(nordic(norway)), saved)
    pix, count = figure(report)
    for name, shift, threshold in [('Gulf', 0, 31), ('Gulf-1', -1, 31),
                                   ('Gulf+1', 1, 31), ('Gulf36', 0, 36)]:
        audit(name, decisions(gulf(pix, count, shift, threshold)), saved)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
