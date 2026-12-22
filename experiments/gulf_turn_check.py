"""Read the displayed pages with MuPDF and reconstruct all fixed-clock trials."""
from io import BytesIO
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import pymupdf


def read(folder):
    with pymupdf.open(folder/'latte.pdf') as doc:
        depth = np.full((13749, 3), np.nan)
        for obj in doc[378].get_drawings():
            if obj['type'] != 'f':
                continue
            l, t, r, b = obj['rect']
            x, y = (l+r)/2, (t+b)/2
            if x > 280:
                continue
            # Map point centers to tick labels on the rotated page (#344).
            seconds = 10000 + (495.850-y)*30000/(495.850-201.411)
            i = round((seconds-2450)/3)
            red, green, _ = obj['fill']
            j = 1 if red else 2 if green else 0
            assert np.isnan(depth[i, j]) and 0 <= i < len(depth)
            depth[i, j] = 800*(x-93.548)/(262.416-93.548)
    with pymupdf.open(folder/'hildebrand.pdf') as doc:
        img, = [e[0] for e in doc[9].get_images() if e[7] == 'Im9']
        pixels = Image.open(BytesIO(doc.extract_image(img)['image'])).convert('L')
        strips = [{x for x in range(lo, hi+1) if pixels.getpixel((x, y)) < 80}
                  for y, lo, hi in [(374, 264, 624), (354, 240, 633), (337, 245, 634)]]
    assert list(map(len, strips)) == [254, 192, 230]
    return depth, strips


def clocks(z, rows):
    i = np.where(np.isfinite(z).all(axis=1))[0][-1]
    end = 40182+3*i
    shift = end-21*3600-45*60
    print('last joint time, depth, minimum shift', end, z[i].round(1), shift)
    print('last joint deep', 40182+3*np.where((z > 300).all(axis=1))[0][-1])
    for start, stop in [(675, 930), (945, 1300)]:
        stamps = range(60*start, 60*stop+1, 30)
        idx = (np.array(stamps)-40182)//3
        ink = np.array([[round(201+(t-32400)*708/82800) in row for row in rows] for t in stamps])
        for offset in ([0, shift] if start == 675 else [0]):
            values = z[idx+offset//3]
            ok = np.isfinite(values).all(axis=1)
            err = [np.mean((values[ok][:, p] > 100) != ink[ok]) for p in permutations(range(3))]
            print('match', start, offset, sum(ok), np.round(err, 5))


def rebuild(z, rows, order, start, stop):
    # Use integer arithmetic to compare a column's right boundary to time.
    tracks = [rows[order.index(j)] for j in range(3)]
    def due(c):
        return 708*32460 + (2*c-401)*41400
    events = [(j, c+1) for j, row in enumerate(tracks) for c in sorted(row)
              if c+1 not in row and {c-2, c-1} <= row]
    used = set()
    for m in range(start, stop+1, 2):
        t = 60*m
        i = (t-40182)//3
        col = max(x for x in range(200, 635) if due(x) <= 708*t)
        for b, row in enumerate(tracks):
            now = z[i, b]
            if col not in row or now < 300 or z[i-40, b]-now >= 30:
                continue
            a, c = sorted((j for j in range(3) if j != b), key=lambda j: z[i, j])
            dur = col
            while dur in row:
                dur -= 1
            feat = np.array([now, 2*(now-z[i-40, b]), now-z[i-80, b], 20*(col-dur),
                             z[i, a], 2*(z[i, a]-z[i-40, a]), z[i, c], 2*(z[i, c]-z[i-40, c])])
            rise = now-z[i+120, b]
            if not np.isfinite([*feat, rise]).all():
                continue
            warnings = {(b, j, x) for j, x in events if j != b and 708*(t-240) < due(x) <= 708*t}
            retain = not warnings or bool(warnings-used)
            used.update(warnings)
            if order == (0, 1, 2) and warnings and rise >= 100:
                print('hit', m, b, [(j, x, round(due(x)/708, 2)) for _, j, x in sorted(warnings)],
                      'depths -2, -1, now, +6 min', z[[i-40, i-20, i, i+120], b].round(1))
            dive = np.count_nonzero((z[:i+1, b] > 50) & np.r_[True, ~(z[:i, b] > 50)])
            yield m, b, int(bool(warnings)), int(rise >= 100), dive, int(retain), feat


def check(z, rows, order, logs):
    perm = ''.join('ABC'[i] for i in order)
    early = list(rebuild(z, rows, order, 680, 924))
    ref = np.stack([r[-1] for r in early])
    train = np.array([r[:4] for r in early])
    for later, lines in enumerate(logs):
        records = [tuple(map(int, row.split()[3:])) for row in lines if row.startswith('trial '+perm+' ')]
        compare = list(rebuild(z, rows, order, 950, 1294)) if later else early
        loss = []
        for record, (m, b, w, y, dive, keep, x) in zip(records, compare, strict=True):
            def numerator(n):
                d = np.linalg.norm(ref[:, :n]-x[:n], axis=1)
                nearest = np.lexsort((train[:, 1], train[:, 0], d))
                chosen = nearest[abs(train[nearest, 0]-m) >= 10][:10]
                return int(1+train[chosen, 3].sum())
            p, own = numerator(8), numerator(4)
            assert record == (m, b, w, y, p, own, dive, keep), (perm, record, p, own, dive)
            risks = np.clip([5*own, 5*p, 5*p+9*w, 5*p-9*w, 5*own+9*w], 0, 60)
            loss.append((risks-60*y)**2)
        print('checked', perm, later, len(records), (np.mean(loss, axis=0)/3600).round(6))


if __name__ == '__main__':
    data, bars = read(Path(sys.argv[1]))
    traces = [Path(p).read_text().splitlines() for p in sys.argv[2:4]]
    assert len(traces) == 2
    clocks(data, bars)
    for assignment in permutations(range(3)):
        check(data, bars, assignment, traces)
