"""Independent reconstruction with FFT and pair enumeration, then local controls."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


BASE = Path(__file__).resolve().parents[2]
SHIFT = np.arange(-17, 18)
LINKS = BASE/"tools/coda-pairs.csv"
WEAR = BASE/"experiments/behaviour-labels/deployments.csv"
SOURCES = BASE/"experiments/coda-in-progress/inputs.tsv"
TAGS = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a".split()
OFF = dict(zip(TAGS, [30625, 23360, 33440, 26800, 35570, 34230, 36851, 31520,
                   23060, 33920, 22118, 3220, 22280, 13510], strict=True))


def validate(file, digest):
    assert sha256(file.read_bytes()).hexdigest() == digest, file.name


def catalog(source, directory):
    validate(SOURCES, "c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0")
    validate(WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    validate(LINKS, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    files = {}
    with SOURCES.open() as src:
        for path, digest, size, url in csv.reader(src, delimiter="\t"):
            if path.startswith("S19A/"):
                validate(source, digest)
            elif path.startswith("S06/"):
                file = directory/Path(path).name
                validate(file, digest)
                files[file.stem.split("_")[-1][:4]] = file
    assert set(files) == set(TAGS)
    with WEAR.open() as src:
        limits = {r["tag"][-4:]:(int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(src)}
    return files, limits


def read(source):
    with source.open() as src:
        label, *rows = csv.reader(src)
    def at(line, name):
        return rows[line-2][label.index(name)]
    bad = set()
    with LINKS.open() as src:
        for r in csv.DictReader(src):
            if r["table"] == "S19A":
                key = int(r["line"]), int(r["other_line"])
                if all(F(at(i, "Focal") or 0) == 1 for i in key):
                    bad.update(key)
    marks = defaultdict(list)
    names = {}
    calls = []
    for i in range(2, len(rows)+2):
        tag = at(i, "Tag")[-4:]
        if tag not in TAGS:
            continue
        assert names.setdefault(tag, at(i, "Name")) == at(i, "Name")
        rec = at(i, "REC")
        n = int(at(i, "nClicks"))
        c = int(at(i, "codaNUM2018"))
        if (7284 <= c <= 7288 or 7452 <= c <= 7454 or 7564 <= c <= 7569 or
            8533 <= c <= 8544 or 8566 <= c <= 8573 or 8610 <= c <= 8626 or not 2 <= n <= 41):
            bad.add(i)
        t = F(at(i, "TsTo"))
        calls.append((tag, rec, at(i, "Bout"), int(F(at(i, "Focal"))), t, i))
        marks[tag, rec].append((t, i))
        for j in range(1, min(n, 41)):
            gap = F(at(i, "ICI"+str(j)) or 0)
            if gap < F(3, 200):
                bad.add(i)
            if gap <= 0:
                break
            t += gap
            marks[tag, rec].append((t, i))
    for key, events in marks.items():
        # 2 ms bins. Only this bin or its neighbours can contain another credit.
        bins = defaultdict(list)
        for t, i in events:
            b = t*500//1
            for k in range(b-1, b+2):
                for u, j in bins[k]:
                    if j != i and 500*abs(t-u) <= 1:
                        bad.update((i, j))
            bins[b].append((t, i))
    scenes = defaultdict(lambda: ([], []))
    for tag, rec, bout, role, t, i in sorted(calls):
        if i not in bad:
            scenes[tag, rec, bout][role].append(t)
    return names, scenes


def parts(times):
    cuts = [0]+[i for i in range(1, len(times)) if times[i]-times[i-1] > 15]+[len(times)]
    for first, last in zip(cuts, cuts[1:]):
        if last-first >= 4 and times[last-1]-times[first] >= 5:
            yield times[first:last]


def fourier(x, t, m):
    # The dropped right endpoint has weight zero. The window centre is
    # exactly two cycles from the left edge, so bin 4 needs no rotation.
    w = (1-np.cos(np.arange(2*m)*np.pi/m))/(2*m)
    blocks = x[t[..., None]+np.arange(-m, m)]*w[:, None]
    z = np.fft.rfft(blocks, axis=-2)[..., 4, :]
    length = np.sqrt((abs(z)**2).sum(-1, keepdims=True))
    return z/np.where(length < 1e-12, np.inf, length)


def pairs(u):
    i, j = np.triu_indices(u.shape[-2], 1)
    return (u[..., i, :]*u[..., j, :].conj()).real.sum(axis=-1).mean(axis=-1)


def profile(x, t, m):
    reflected = t.min()+t.max()-t
    both = np.stack([t, reflected])
    steps = np.sign(SHIFT)*((abs(SHIFT)*m+5)//10)
    u = fourier(x, both[:, None, :]+steps[:, None], m)
    q = pairs(u)
    interior = pairs(u[:, 17, 1:-1])
    return q[0]-q[1], q[:, 17], interior[0]-interior[1]


def pulse(t, events, m):
    first = t[0]-m
    n = t[-1]-first+m+1
    x = np.zeros((n, 1))
    for tick in events:
        if 0 <= tick-first < n:
            x[tick-first] = 1
    q = pairs(fourier(x, np.stack([t, t[0]+t[-1]-t])-first, m))
    return q[0]-q[1]


@dataclass
class Case:
    key: tuple
    ticks: np.ndarray
    wear: bool
    original: np.ndarray
    controls: np.ndarray
    curve: np.ndarray

    @property
    def start(self):
        return self.ticks[0]

    @property
    def end(self):
        return self.ticks[-1]


def cases(tag, file, scenes, limits):
    mat = loadmat(file, variable_names=["A", "M", "fs"], squeeze_me=True)
    fs = F(float(mat["fs"]))
    def tick(time):
        return (time*fs+F(1, 2))//1
    m = int(10*fs)
    pad = m+tick(17)
    result = ([], [])
    for key, events in scenes.items():
        if key[0] != tag:
            continue
        for role, starts in enumerate(events):
            for part in parts(starts):
                t = np.array(list(map(tick, part)))
                a, b = t[0]-pad, t[-1]+pad
                if len(t) != len(set(t)) or a < 0 or b >= min(OFF[tag]*fs, len(mat["A"])):
                    continue
                if tag == "091a" and a < 6432*fs <= b:
                    continue
                wear = limits[0]*fs <= a and b < limits[1]*fs
                for sensor in ["A", "M"]:
                    assert np.isfinite(mat[sensor][a:b+1]).all()
                d, q, u = profile(mat["A"], t, m)
                mag = profile(mat["M"], t, m)[0]
                planted = [pulse(t, map(tick, events[r]), m) for r in [1, 0]]
                result[role].append(Case(key, t, wear,
                    np.r_[q, d[17], mag[17]], np.r_[u, planted], np.stack([d, mag])))
    return result[::-1]  # wearer first


def match(a, b):
    choices = []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if x.key != y.key:
                continue
            share = min(x.end, y.end)-max(x.start, y.start)
            duration = min(x.end-x.start, y.end-y.start)
            if 2*share >= duration:
                choices.append((-F(int(share), int(duration)), x.start, y.start, i, j))
    left, right = {}, {}
    for _, _, _, i, j in sorted(choices):
        if i not in left and j not in right:
            left[i], right[j] = a[i], b[j]
    return list(left.values()), list(right.values())


def fmt(values):
    return " ".join(f"{v if abs(v) >= .5e-6 else 0:.6f}" for v in values)


def leave(x):
    y = (x.sum()-x)/(len(x)-1)
    return fmt([y.min(), y.max()])


def tail(x):
    p = sum(np.dot(x, s) >= x.sum()-1e-12 for s in product([1, -1], repeat=len(x)))
    return f"{p}/{2**len(x)}"


def get(panel, field="original"):
    return np.array([[np.mean([getattr(v, field) for v in seq], axis=0)
                      for seq in roles] for roles in panel.values()])


def describe(panel, minimum):
    selected = {t:pair for t, pair in panel.items() if min(map(len, pair)) >= minimum}
    y = get(selected)
    print("Dates", len(selected), "own bouts starts then other bouts starts")
    for role in [0, 1]:
        records = [v for e in selected.values() for v in e[role]]
        print(len(records), sum(len(v.ticks) for v in records), fmt(y[:, role, :].mean(axis=0)))
    print("Own sign reference and omission range", tail(y[:, 0, 2]), leave(y[:, 0, 2]))
    return selected


def plant():
    x = np.arange(-270, 771)/10
    curves = []
    for phi in [lambda t:t/5, lambda t:t*(150+t)/1000,
                lambda t:t/5+np.sin(t*np.pi/25)/np.pi]:
        # The containing sample is determined by phase at the half samples.
        grid = np.arange(-.05, 50, .1)
        marks = 270+np.searchsorted(phi(grid), np.arange(11), side="right")-1
        v = np.cos(2*np.pi*phi(x))[:, None]
        curves.append(profile(v, marks, 100)[0])
    return np.array(curves)


def main(source, directory):
    files, limits = catalog(source, directory)
    names, scenes = read(source)
    full = {t:cases(t, files[t], scenes, limits[t]) for t in TAGS}
    strict = {t:tuple([v for v in seq if v.wear] for seq in roles) for t, roles in full.items()}
    print("Full and stricter support. Columns own, other")
    for tag in TAGS:
        print(tag, *map(len, full[tag]), *map(len, strict[tag]))
    print("Main reconstruction. Columns actual reflected D M-D")
    original = describe(full, 2)
    for t, row in zip(original, get(original)):
        print(t, fmt(np.r_[row[:, 2], row[0, 3]]))
    print("Stricter wear")
    panel = describe(strict, 2)
    y = get(panel)
    gap = y[:, 0, 2]-y[:, 1, 2]
    print("Gap A mean, omissions, sign reference", fmt([gap.mean()]), leave(gap), tail(gap))
    groups = defaultdict(list)
    for tag, q in zip(panel, y):
        groups[names[tag]].append(q[:, 2])
    print("Wearer labels", len(groups), fmt(np.mean([np.mean(g, axis=0) for g in groups.values()], axis=0)))
    print("Without possible moves")
    describe({t:v for t, v in panel.items() if t not in {"061b", "078a", "100b"}}, 2)
    print("Matched counts and own A,M then other A,M")
    matched = {t:match(*v) for t, v in panel.items()}
    for t, p in matched.items():
        print(t, len(p[0]), fmt(get({t:p})[0, :, 2:].ravel()) if p[0] else "-")
    sub = describe(matched, 1)
    print("Sufficient support", len(sub) >= 6 and sum(len(x[0]) for x in sub.values()) >= 20)
    print("Interior, pulses own only, pulses other only")
    for r in get(panel, "controls").mean(axis=0):
        print(fmt(r))
    z = get(panel, "curve").reshape(len(panel), 4, -1)
    print("Shift own A M then other A M then steady sweep symmetric")
    for k, q in zip(SHIFT, np.vstack([z.mean(axis=0), plant()]).T):
        print(k, fmt(q))
    print("Shifts reaching zero's score, zero minus mean +/-5 and omission range")
    for values in z.transpose(1, 0, 2):
        q = values.mean(axis=0)
        gain = values[:, 17]-(values[:, 12]+values[:, 22])/2
        print((q >= q[17]-1e-12).sum(), fmt([gain.mean()]), leave(gain))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
