"""Independent May recount, collision-aware rotations, and reversal control."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from math import lcm
from pathlib import Path

import numpy as np
import soundfile
import xlrd


def extract(base):
    # Use the manifests separately from the first implementation.
    sheets = {}
    for file in ("inputs.sha256", "may-audio.sha256"):
        for line in Path(__file__).with_name(file).read_text().splitlines():
            digest, name = line.split()
            if not name.startswith("S04/"):
                continue
            path = base/name
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(name)
            if path.suffix == ".xls":
                sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
                for line_no in range(1, sheet.nrows):
                    n, role, _, ipi, *x = sheet.row_values(line_no)
                    samples = tuple(round(Q(str(t))*60000) for t in x[:int(n)])
                    sheets[path.stem, line_no+1] = role, Q(str(ipi)), samples
    # Independent duplicate search on whole-row sample differences.
    bad = set()
    for k, (_, _, t) in sheets.items():
        for j, (_, _, s) in sheets.items():
            if k[0][:5] == j[0][:5] and k[0][5] != j[0][5] and len(t) == len(s):
                if np.max(abs(np.diff(t)-np.diff(s))) < 120:
                    bad.add(k)
    for name in sorted({k[0] for k in sheets} - {"sw140b_Coda_27", "sw143a_Coda_8"}):
        rows = {i:v for (f, i), v in sheets.items() if f == name}
        if {v[0] for v in rows.values()} != {0, 1}:
            continue
        audio, fs = soundfile.read(base/"S04"/(name+".flac"), dtype="int32")
        if fs != 60000 or audio.ndim != 1:
            raise ValueError("audio")
        bins = defaultdict(lambda: defaultdict(list))
        for i, (_, _, times) in rows.items():
            for t in times:
                bins[t//120000][i].append(t)
        for slot, candidates in sorted(bins.items()):
            if len(candidates) != 2 or (slot+1)*120000 > audio.size:
                continue
            i, j = sorted(candidates, key=lambda k: -rows[k][0])
            if rows[i][0] == rows[j][0] or {(name,i), (name,j)} & bad:
                continue
            x, y = candidates[i], candidates[j]
            if min(len(x), len(y)) < 3 or x[-1] <= y[0] or y[-1] <= x[0]:
                continue
            others = {k:[t for h, (_, _, a) in rows.items() if h != k
                         for t in a if slot*120000-300 <= t < (slot+1)*120000+300]
                      for k in (i,j)}

            def clean(u, v):
                for a, b, idx in ((u,v,i), (v,u,j)):
                    spare = [t for t in others[idx] if t//120000 != slot]
                    if any(abs(t-z) <= 300 for t in a for z in [*b,*spare]):
                        return False
                return True

            if not clean(x, y):
                continue
            peaks = []
            for t in x+y:
                if t < 1200 or t+120 >= audio.size:
                    break
                bg = audio[t-1200:t-300].astype(float)
                sig = np.abs(audio[t-120:t+121] - sum(bg)/900)
                var = np.var(bg)
                if var <= 0 or max(sig)**2 < 9*var:
                    break
                peaks.append(t-120+int(np.argmax(sig)))
            if len(peaks) == len(x+y):
                yield ((name, 2*slot, i, j), x, y, clean,
                       int(abs(rows[i][1]-rows[j][1]) >= Q(1, 2)),
                       peaks[:len(x)], peaks[len(x):])


def rebuild(a, b, allowed=None, reversal=False):
    def transform(t):
        if reversal:
            return [t, t[-1]+t[0]-np.array(t[::-1])]
        return [np.r_[t[0], t[0]+np.cumsum(np.roll(np.diff(t), k))]
                for k in range(len(t)-1)]
    return [int(np.diff(np.sort(np.r_[x,y])).max())
            for x in transform(a) for y in transform(b) if allowed is None or allowed(x,y)]


def compare(label, values, even=False):
    clips = Counter(name for name, _ in values)
    days = Counter(name[:5] for name in clips)
    draws = np.zeros(999999, dtype=np.int64)
    rng = np.random.RandomState(21789)
    divisors = [sum(c for k,c in clips.items() if k[:5] == name[:5]) if even else
                days[name[:5]]*clips[name] for name, _ in values]
    unit = lcm(*divisors)
    obs = expected = 0
    for (_, v), divisor in zip(values, divisors):
        w = unit//divisor
        obs += w*v[0]
        expected += w*Q(sum(v), len(v))
        draws += w*np.take(v, rng.randint(len(v), size=draws.size))
    denominator = 60*unit*len(days)
    print(label, "combinations", sum(len(v) for _, v in values), "ms",
          obs/denominator, float(expected/denominator), "plus-one tail",
          (1+np.count_nonzero(draws <= obs))/1000000)


def main(root, details):
    with details.open() as f:
        data = list(csv.reader(f, delimiter="\t"))[1:]
    recorded = {(r[0], *map(int, r[1:4])): list(map(int,r[4:])) for r in data}
    if len(recorded) != len(data):
        raise ValueError("duplicate bin")
    base, kept, reverse = [], [], []
    totals = Counter()
    for key, a, b, clean, ipi, x, y in extract(root):
        score = rebuild(a,b)
        signal = rebuild(x,y)
        if recorded.pop(key) != [score[0],sum(score),len(score),ipi,signal[0],sum(signal)]:
            raise ValueError(key)
        totals["marks"] += len(a+b)
        delta = sum(score)-score[0]*len(score)
        totals["shorter" if delta > 0 else "longer" if delta < 0 else "equal"] += 1
        base.append((key[0], score))
        kept.append((key[0], rebuild(a,b,clean)))
        reverse.append((key[0], rebuild(a,b,reversal=True)))
    if recorded:
        raise ValueError("unmatched cases")
    print("windows",len(data),dict(totals))
    compare("primary",base)
    compare("collision restriction",kept)
    compare("reversal",reverse)
    compare("equal windows within dates",base,even=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
