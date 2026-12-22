"""T-787 independent recount from source files. Pass the main --details output last."""
import csv
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.io.wavfile import read
from scipy.special import expit


@cache
def basis(n):
    # Direct sums, 125 Hz harmonic spacing.
    return np.exp(-2j*np.pi*np.outer(np.arange(144), np.arange(n))/n)


def centered(x):
    return (x-x.mean()) * np.sin(np.linspace(0, np.pi, x.size))**2


def features(x, u):
    def bands(y):
        power = np.abs(basis(y.size) @ centered(y))**2
        return power[4:20].sum()/power[24:].sum()

    def rms(y):
        return np.linalg.norm(y)/np.sqrt(y.size)

    peak = np.linalg.norm(x, np.inf)
    return [20*np.log10(peak), 20*np.log10(rms(x)), 20*np.log10(rms(u)),
            int(peak >= .999), 10*np.log10(bands(x)), 10*np.log10(bands(u))]


def lag(y):
    a, b = map(centered, y.T)
    dots = [a[max(0, j):len(a)+min(0, j)] @ b[max(0, -j):len(b)-max(0, j)]
            for j in range(-3, 4)]
    i = int(np.argmax(dots))
    if 0 < i < 6:
        p, q, _ = np.polyfit([-1, 0, 1], dots[i-1:i+2], 2)
        return i-3-q/(2*p)
    return i-3


def read_marks(root):
    groups = defaultdict(list)
    with (root/"retag.csv").open(encoding="utf8") as f:
        march = list(enumerate(csv.DictReader(f), 2))[:218]
    # Check the audio assignment via the earlier sequence convention.
    march.sort(key=lambda p: (int(p[1]["REC"].partition("_")[2]), int(p[1]["Whale"])))
    clips = [i for i in range(1204, 1423) if i != 1390]
    for clip, (i, r) in zip(clips, march, strict=True):
        gaps = [float(r["ICI"+str(j)]) for j in range(1, 41)]
        times = [float(r["TsTo"])]
        for gap in gaps:
            if gap > 0:
                times.append(times[-1]+gap)
        groups[r["REC"]].append((times, i, int(float(r["Focal"])), clip, gaps[0]))
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        if "S04/" in line:
            path = root/line.split()[1]
            if path.stem in {"sw143a_Coda_8", "sw140b_Coda_27"}:
                continue
            s = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, s.nrows):
                t = s.row_values(i, 4, 4+int(s.cell_value(i, 0)))
                groups[path.stem].append((t, i+1, s.cell_value(i, 1), 0, t[1]-t[0]))
    return groups


def refit(x, y, test):
    train = x[~test]
    z = (x-train.mean(0))/train.std(0)
    z = np.c_[z, np.ones(len(z))]
    a = z[~test]
    penalty = np.eye(a.shape[1])
    penalty[-1, -1] = 0
    w = np.zeros(len(penalty))
    for _ in range(40):
        p = expit(a@w)
        h = (a.T*(p*(1-p)))@a + penalty
        step = np.linalg.solve(h, a.T@(p-y[~test])+penalty@w)
        w -= step
        if np.max(abs(step)) < 1e-11:
            return z[test]@w
    raise ArithmeticError("Newton iteration")


def main(root, report):
    groups = read_marks(root)
    rows, turns, expected = {}, {}, {}
    for rec, events in groups.items():
        events.sort()
        marks = sorted(t for ts, *_ in events for t in ts)
        isolated = {v for u, v, w in zip([-1]+marks, marks, marks[1:]+[np.inf])
                    if min(v-u, w-v) > .0080000001}
        if "Coda" in rec:
            raw, rate = sf.read(root/"S04"/(rec+".flac"), dtype="int16", always_2d=True)
        for k, (ts, i, role, clip, gap) in enumerate(events):
            if role not in (0, 1) or ts[0] not in isolated:
                continue
            if clip:
                rate, raw = read(root/"S07"/f"{clip}.wav")
            key = f"{rec}/{i}"
            p = round((.5 if clip else ts[0])*rate)
            ix = np.arange(-rate//250, rate//250)+p
            y = raw[ix, 0]/32768.
            u = raw[ix-round(.03*rate), 0]/32768.
            sd = None
            if clip and len(ts) >= 5 and set(ts[:5]) <= isolated:
                ys = [raw[ix+round(rate*(v-ts[0]))]/32768. for v in ts[:5]]
                if np.max(np.abs(ys)) < .999:
                    sd = np.std(list(map(lag, ys[1:])))
            rows[key] = (role, features(y, u), sd, clip)
            if role == 0 and 0 < k < len(events)-1:
                (b, j, rb, _, prev), (n, nxt, rn, _, target) = events[k-1], events[k+1]
                if rb == rn == 1 and min(prev, gap, target) > 0 and b[1] < ts[0] <= b[0]+10:
                    if ts[1]+.1 < n[0] <= ts[0]+10:
                        turns[key] = (j, nxt, 1000*np.abs(target-np.array([prev, (3*prev+gap)/4])))

    keys = sorted(rows)
    x = np.array([rows[k][1] for k in keys])
    y = np.array([rows[k][0] for k in keys])
    for day in ("sw061", "sw140", "sw143"):
        test = np.array([k.startswith(day) for k in keys])
        s = np.stack([refit(x[:, :j], y, test) for j in (4, 5)], axis=1)
        losses = np.logaddexp(0, s*(1-2*y[test, None]))/np.log(2)
        preds = dict(zip(np.array(keys)[test], s))
        expected.update(preds)
        d = sorted((preds[k][1], *v[2]) for k, v in turns.items() if k.startswith(day))
        score, hold, move = np.array(d).T
        cuts = np.r_[True, score[:-1] != score[1:], True]
        best = max(np.cumsum(np.r_[0, hold-move])[cuts])/len(d)
        print(day, sum(test), "bits", losses.mean(0), "returns", len(d), "ms",
              np.where(score < 0, move, hold).mean(), hold.mean(), "threshold bound", best,
              "unrestricted", np.maximum(0, hold-move).mean())

    # Iteratively remove both endpoints of the smallest admissible matrix entry.
    pairs = {}
    for rec in groups:
        block = sorted((k for k in rows if k.startswith(rec+"/")),
                       key=lambda k: int(k.split("/")[1]))
        for mode in ("label", "delay"):
            data = [k for k in block if mode == "label" or rows[k][2] is not None]
            if not data:
                continue
            rms = np.array([rows[k][1][1] for k in data])
            truth = np.array([rows[k][0] if mode == "label" else -rows[k][2] for k in data])
            dist = abs(np.subtract.outer(rms, rms))
            dist[np.tril_indices(len(data))] = np.inf
            if mode == "label":
                dist[np.equal.outer(truth, truth)] = np.inf
            while dist.min() <= 3:
                i, j = np.unravel_index(dist.argmin(), dist.shape)
                a, b = data[i], data[j]
                direction = truth[i]-truth[j]
                pairs[mode, a, b] = [direction, .5+.5*np.sign(
                    direction*(rows[a][1][4]-rows[b][1][4]))]
                dist[[i, j], :] = np.inf
                dist[:, [i, j]] = np.inf

    print("checking", len(rows), "clicks,", len(pairs), "pairs,", len(turns), "returns")
    for line in report.read_text(encoding="utf8").splitlines():
        fields = line.split()
        if len(fields) < 2 or fields[1] == "columns:":
            continue
        if fields[0] == "click":
            key = fields[1]
            role, vec, _, clip = rows.pop(key)
            np.testing.assert_allclose(np.array(fields[2:12], float),
                                       [clip, role, *vec, *expit(expected[key])], atol=2e-6, rtol=0)
        elif fields[0] == "return":
            rec, j, i, after, band, level = fields[1:7]
            key = f"{rec}/{i}"
            prev, nxt, errors = turns.pop(key)
            use = expected[key] < 0
            np.testing.assert_equal([int(v) for v in (j, after, level, band)],
                                    [prev, nxt, int(use[0]), int(use[1])])
            np.testing.assert_allclose(np.array(fields[7:11], float),
                                       [errors[int(use[1])], *errors, errors[int(use[0])]],
                                       atol=1e-6, rtol=0)
        elif fields[0] in ("label", "delay") and "/" in fields[1]:
            np.testing.assert_allclose(np.array(fields[3:5], float),
                                       pairs.pop(tuple(fields[:3])), atol=1e-8, rtol=0)
    if rows or turns or pairs:
        raise ValueError("Missing output")
    print("recount agrees")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
