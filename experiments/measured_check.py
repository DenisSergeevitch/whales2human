"""Re-read LATTE rectangles and Gulf pixels independently of the primary scorer."""
from collections import Counter
from io import BytesIO
from math import sqrt
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image
from pypdf import PdfReader


def raw(path):
    stream = PdfReader(path).pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    series = []
    for block in re.findall(rb"(?:(?:[\d.]+ ){4}re\nf\n)+", stream):
        centers = {}
        for record in block.splitlines()[::2]:
            x, y, w, h = map(float, record.split()[:4])
            assert x not in centers
            centers[x] = y+h/2
        series.append(centers)
    assert list(map(len, series)) == [13739, 13749, 13743, 6958, 7527, 7041]
    # Match the raw abscissa against B, which has no missing slots.
    result = {}
    for i, x in enumerate(sorted(series[1])):
        z = {name: (1829.88-v[x])*800/(1829.88-1029.55)
             for name, v in zip("ABC", series) if x in v}
        r = {pair: (v[x]-276.293)*3000/(914.719-276.293)
             for pair, v in zip(("AB", "BC", "AC"), series[3:]) if x in v
             and all(t in z for t in pair)}
        for pair in list(r):
            if r[pair]+20 < abs(z[pair[0]]-z[pair[1]]):
                del r[pair]
        if len(r) == 3 and 2*max(r.values()) > sum(r.values())+20:
            r.clear()
        result[37732+2450+i*3] = z, r
    return result


def gulf(path):
    data = PdfReader(path).pages[127]["/Resources"]["/XObject"]["/Im12"].get_data()
    im = Image.open(BytesIO(data))
    rgb = np.asarray(im, int)
    ink = np.asarray(im.convert("L")) < 45
    dy, dx = np.nonzero(ink[164:176, 247:262])
    scores = sum(np.roll(ink, (6-y, 7-x), (0, 1)).astype(int) for y, x in zip(dy, dx))
    z, marks = {}, {}
    for k, zero in zip("BCA", (68, 334, 600)):
        cols = np.nonzero(scores[zero+20:zero+185].max(0) >= 31)[0]
        marks[k] = {660+(int(x)-249)*240//717 for x in cols}
        for t in range(673, 931):
            x = round(249 + (t-660)*717/240)
            ys = [h for h in range(-2, 185) for r, g, b in [rgb[zero+h, x]]
                  if max(r, g, b)-min(r, g, b) > 55 and g-max(r, b) <= 55]
            if ys:
                z[k, t] = 4*float(np.median(ys))
    return z, marks


def compatible(z, r):
    # Can the three horizontal triangle inequalities all hold?
    if len(r) != 3:
        return False
    limits = []
    for pair, length in r.items():
        dz = abs(z[pair[0]]-z[pair[1]])
        if length+20 < dz-4:
            return False
        lo = sqrt(max(0, (length-20)**2-(dz+4)**2))
        hi = sqrt(max(0, (length+20)**2-max(0, dz-4)**2))
        limits.append((lo, hi))
    return all(lo <= sum(v[1] for j, v in enumerate(limits) if j != i)
               for i, (lo, hi) in enumerate(limits))


def get(r, a, b):
    return r["".join(sorted(a+b))]


def order(delta):
    return 0 if abs(delta) < 20 else (1 if delta > 0 else -1)


def report(title, rows):
    e = np.array(rows)
    print(title, len(rows), int(e[:, 0].sum()), Counter(map(int, e[:, 1])),
          np.mean(e[:, 2:], axis=0).round(5))


def verify(folder, log):
    chart = raw(folder/"latte.pdf")
    z, marks = gulf(folder/"swss.pdf")
    ref = {}
    for ln in log.read_text().splitlines():
        if ln.startswith("trial "):
            _, source, minute, *v = ln.split()
            ref["BCA"[int(source)], int(minute)] = list(map(float, v))
    for k in "BCA":
        for period in (range(675, 796), range(796, 931)):
            e = [abs(z[k, t]-chart[60*t][0][k]) for t in period
                 if (k, t) in z and k in chart[60*t][0]]
            print("alignment", k, len(e), round(np.mean(e), 3))
    groups = {key: [] for key in ["all", "horizontal", "stable", "100 m", "LATTE order"]}
    diff = []
    for t in range(796, 929):
        depths, r = chart[t*60]
        for a in "ABC":
            try:
                layer = (z[a, t-2]+z[a, t-1])/2
                (rn, n), (rf, f) = sorted((get(r, a, b), b) for b in "ABC" if b != a)
                if rf-rn < 50 or min(z[n, t], z[f, t], layer) < 50:
                    continue
                if not all((b, t+h) in z for b in (n, f) for h in range(-2, 3)):
                    continue
            except KeyError:
                continue
            def gap(h):
                return abs(z[f, t+h]-layer)-abs(z[n, t+h]-layer)

            def projected(b):
                return abs(max(0, (3*z[b, t]-z[b, t-2])/2)-layer)
            pred = projected(f)-projected(n)-gap(0)
            obs = gap(2)-gap(0)
            flag = int(t-2 in marks[a])
            item = ref.pop((a, t))
            diff.extend([abs(item[2]-rn), abs(item[3]-rf)])
            assert item[:2]+item[4:] == [flag, "BCA".index(n), order(gap(0)),
                                          gap(0)-gap(-2), pred, obs]
            basic = abs(pred-obs)
            marked = abs(pred+10*flag-obs)
            row = (flag, order(gap(0)), basic, marked)
            groups["all"].append(row)
            if compatible(depths, r):
                groups["horizontal"].append(row)
            if rf-rn >= 100:
                groups["100 m"].append(row)
            old = chart[t*60-60][1]
            if all("".join(sorted(a+b)) in old for b in (n, f)):
                if get(old, a, f)-get(old, a, n) >= 50:
                    groups["stable"].append(row)
            recent = [chart[(t-i)*60][0] for i in (1, 2)]
            if all(a in x for x in recent):
                l = (recent[0][a]+recent[1][a])/2
                sign = order(abs(depths[f]-l)-abs(depths[n]-l))
                groups["LATTE order"].append((flag, sign, basic, marked))
    assert not ref and max(diff) < 1
    print("largest difference in retained ranges (m)", max(diff))
    for name, rows in groups.items():
        report(name, rows)


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
