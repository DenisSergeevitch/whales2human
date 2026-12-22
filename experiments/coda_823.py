"""T-823 on the two reused S04 launch dates."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def files(root, directory):
    launch = {Path(s).stem for s in (directory/"launch-files.txt").read_text().splitlines()
              if s.startswith("S04/")}
    pins = {}
    for source in ("inputs.sha256", "may-audio.sha256"):
        for line in (directory/source).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = digest
    assert len(launch) == 27
    for name in sorted(launch):
        for ext in (".xls", ".flac"):
            path = root/(name+ext)
            if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError("Wrong S04 version for "+path.name)
        x, rate = sf.read(root/(name+".flac"), dtype="int16")
        assert rate == 60000 and x.ndim == 1
        s = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        rows = {}
        for i in range(1, s.nrows):
            r = s.row_values(i)
            marks = [round(v*rate) for v in r[4:] if v != ""]
            if marks:
                assert len(marks) == r[0] and np.all(np.diff(marks) > 0)
                rows[i+1] = marks
        assert name.startswith(("sw140", "sw143"))
        yield 20 if name.startswith("sw140") else 23, name, x.astype(float), rows


def peak(x, mark):
    w = x[mark-120:mark+121]
    return int(mark-120+np.argmax(abs(w-w.mean())))


def fmt(v):
    return " ".join(f"{x:.7f}" for x in v)


def pulse(x, z):
    y = x[z-60:z+61]
    y = y-y.mean()
    norm = np.linalg.norm(y)
    return y/norm if norm else y


def similarity(x, y):
    return np.max(abs(np.correlate(x, y, "full")[105:136]))


def predict(x, t, stats):
    begin, end = t[1]+900, t[3]-900
    if end-begin < 2400:
        stats["short"] += 1
        return
    if not begin <= t[2] <= end:
        stats["outside"] += 1
        return
    if not all(180 <= u < len(x)-180 for u in (t[1], t[3])):
        stats["edge"] += 1
        return
    left, right = [pulse(x, peak(x, z)) for z in (t[1], t[3])]
    if not left.any() or not right.any():
        stats["flat"] += 1
        return
    proposals = []
    for start in range(begin, end+1, 240):
        cut = x[start:min(start+240, end+1)]
        strength = abs(cut-cut.mean())
        loc = int(np.argmax(strength))
        proposals.append((-strength[loc], start+loc))
    selected = {}
    for neg, z in sorted(proposals):
        if all(abs(z-w) > 120 for w in selected):
            selected[z] = -neg
    if len(selected) < 2:
        stats["few"] += 1
        return
    points = sorted(selected)
    amplitude = [selected[z] for z in points]
    a, b = [], []
    for z in points:
        v = pulse(x, z)
        a.append(similarity(v, left))
        b.append(similarity(v, right))
    both = np.minimum(a, b)
    pos = (np.array(points)-t[1])/(t[3]-t[1])
    split = (t[1]-t[0])/(t[1]-t[0]+t[4]-t[3])
    distance = abs(pos-split)

    def hit(z):
        return int(abs(z-t[2]) <= 120)

    choices = [both, a, amplitude, both-distance, both-abs(pos-.5), -distance]
    votes = [hit(points[np.argmax(strategy)]) for strategy in choices]
    grid = range(begin+240, end+1, 480)
    result = [max(map(hit, points)), max(map(hit, grid)), *votes]
    top, second = sorted(both, reverse=True)[:2]
    return begin, end, top-second, top, result


def file_scores(rows, crowded=None):
    groups = {}
    subset = [r for r in rows if crowded is None or rows[r][0] == crowded]
    if not subset:
        return groups
    raw = np.mean([rows[r][3] for r in subset], axis=0)
    for h, idx in enumerate(([0, 1], [2, 3, 4], [5, 2, 6, 7]), 1):
        groups[h] = (len(subset), raw[idx])

    def choose(k):
        ranked = sorted(rows, key=lambda r: (-rows[r][k], r))
        return [rows[r][3][2] for r in ranked[:len(rows)//2] if r in subset]

    margin, maximum = choose(1), choose(2)
    if margin and maximum:
        groups[4] = (len(margin), np.array([np.mean(margin), raw[2], np.mean(maximum)]))
    return groups


def report(data, minimum, crowded=None):
    tables = defaultdict(list)
    for name, rows in data.items():
        if len(rows) >= minimum:
            for h, v in file_scores(rows, crowded).items():
                tables[h].append(v)
    for h, values in sorted(tables.items()):
        n = sum(v[0] for v in values)
        a = np.array([v[1] for v in values])
        m = a.mean(axis=0)
        print("min", minimum, "other", crowded, "H", h, n, "files", len(a), "means", fmt(m))
        if crowded is None and minimum == 4:
            gain = m[0]-m[1:]
            needed = ([.4], [.05, .05], [.05]*3, [.10, .05])[h-1]
            ok = n >= 30 and len(a) >= 4 and m[0] >= (.9, .65, 0, .8)[h-1] and np.all(gain >= needed)
            drop = (a.sum(axis=0)-a)/(len(a)-1)
            diffs = drop[:, :1]-drop[:, 1:]
            print("pass", bool(ok), "omit-file hit range", fmt([drop[:, 0].min(), drop[:, 0].max()]),
                  "gain ranges", fmt(diffs.min(axis=0)), "to", fmt(diffs.max(axis=0)))


def main(root, directory):
    days, stats = defaultdict(dict), defaultdict(Counter)
    for day, name, x, rows in files(root, directory):
        eligible = {}
        stats[day]["all"] += len(rows)
        for r, marks in rows.items():
            if len(marks) < 5:
                continue
            stats[day]["five_plus"] += 1
            v = predict(x, marks, stats[day])
            if v is None:
                continue
            start, end, gap, top, scores = v
            other = any(start <= z <= end for i, t in rows.items() if r != i for z in t)
            eligible[r] = other, gap, top, scores
        days[day][name] = eligible
        stats[day]["eligible"] += len(eligible)
        stats[day]["other"] += sum(v[0] for v in eligible.values())
    for day, data in sorted(days.items()):
        print(day, "counts", dict(stats[day]))
        report(data, 4)
        report(data, 1)
        for flag in (False, True):
            report(data, 4, flag)
        for idx in (0, 2, 5):
            print("miss column", idx, next(((name, r, v[0]) for name, rows in data.items() if len(rows) >= 4
                                             for r, v in rows.items() if not v[3][idx]), None))
        for name, rows in data.items():
            if len(rows) >= 4:
                picked = sorted(rows, key=lambda r: (-rows[r][1], r))[:len(rows)//2]
                if any(not rows[r][3][2] for r in picked):
                    print("miss high margin", name, next(r for r in picked if not rows[r][3][2]))
                    break


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
