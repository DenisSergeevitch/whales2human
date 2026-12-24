import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

ROOT = Path(sys.argv[1]).resolve()
if ROOT.is_relative_to(Path(__file__).resolve().parents[2]):
    raise ValueError("Use an external data folder")
PAIRS = [("14_119", "ab", 1870.17), ("15_061", "bc", 3833.84),
         ("15_078", "ac", 2466.84), ("15_090", "ab", 1449.72),
         ("15_091", "ab", 2011.47)]
LIMIT = {"119a": 33440, "119b": 31590, "061b": 26800,
         "078a": 35570, "090b": 32455}
US = 1000000


def inputs():
    data = {}
    for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
        pin, name = line.split()
        path = ROOT / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(name)
        if name.endswith(".mat"):
            obj = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch", "head"])
            assert obj["fs"] == 10
            tag = path.stem[:9]
            x = np.array([obj[k] for k in ("p", "pitch", "head")], dtype=float)
            data[tag] = x[:, :10 * LIMIT.get(tag[-4:], x.shape[1])]
            assert np.isfinite(data[tag]).all()
    marks = {f'"{tag}"'.encode(): [] for tag in data}
    with (ROOT / "clall.txt").open("rb") as f:
        next(f)
        for n, line in enumerate(f, 2):
            _, t, tag, depth = line.split()
            if tag in marks:
                marks[tag].append((float(t), n, float(depth)))
    result = {}
    for tag, x in data.items():
        t, lines, z = np.array(sorted(marks[f'"{tag}"'.encode()])).T
        us = np.rint(t * US).astype(int)
        assert np.all(np.diff(us) > 0)
        pos = us // 100000
        ok = (pos >= 0) & (pos < x.shape[1]) & np.isfinite(z)
        err = np.median(abs(x[0, pos[ok]] - z[ok]))
        assert err <= 2
        print(tag, len(t), ok.sum(), round(err, 4))
        result[tag] = x, us, lines.astype(int)
    return result


def shared(a, b):
    ends = []
    gaps = np.diff(b)
    left = b.searchsorted(a[:-4] - 3 * US)
    right = b.searchsorted(a[:-4] + 3 * US, "right").clip(max=len(b)-4)
    windows = np.lib.stride_tricks.sliding_window_view(gaps, 4)
    for i, ga in enumerate(np.lib.stride_tricks.sliding_window_view(np.diff(a), 4)):
        if left[i] >= right[i]:
            continue
        match = np.all(abs(windows[left[i]:right[i]] - ga) <= 3000, axis=1)
        for j in np.flatnonzero(match) + left[i]:
            ends.append(max(a[i+4], b[j+4]))
    return np.unique(ends)


def pace(times, lines, cut):
    i, j, k = times.searchsorted([cut-20*US, cut-10*US, cut], "right")
    medians = []
    for lo, hi in [(max(1, i), j), (max(1, j), k)]:
        if hi-lo < 6:
            return None
        gaps = np.diff(times[lo-1:hi])
        keep = np.flatnonzero((gaps >= 280000) & (gaps <= 1500000))
        end = cut if hi == k else cut-10*US
        if len(keep) < 6 or times[lo+keep[-1]] < end-2*US:
            return None
        medians.append(np.median(gaps[keep])/US)
    return *medians, lines[lo+keep[-1]]


def state(x, i):
    z, pitch, head = x[:, i-9:i+1]
    return z.mean(), np.degrees(pitch.mean()), np.angle(np.exp(1j*head).mean(), deg=True)


def turn(a, b):
    return (b-a+180) % 360-180


def sample(data, pair, shift):
    day, suffix, offset = pair
    tags = ["sw"+day+s for s in suffix]
    clocks = np.array([0, round((offset+shift)*US)])
    x, times, lines = zip(*(data[tag] for tag in tags))
    stamp = [t+c for t, c in zip(times, clocks)]
    echoes = shared(*stamp)
    stop = min(c+v.shape[1]*100000 for c, v in zip(clocks, x))
    count = Counter()
    rows = []
    for t in range(int(np.ceil(clocks[1]/1e7))*10, int(np.ceil(stop/US)), 10):
        i = (t*US-clocks)//100000
        u = (t-5)*US
        if i.min() < 109:
            count["history"] += 2
            continue
        if echoes.searchsorted(u, "right") > echoes.searchsorted(u-50*US):
            count["shared"] += 2
            continue
        rates = [pace(s, l, u) for s, l in zip(stamp, lines)]
        if None in rates:
            count["pace"] += 2
            continue
        history = np.array([[state(v, j-h) for h in (100, 50, 0)] for v, j in zip(x, i)])
        if min(history[:, 2, 0]) < 50 or max(abs(history[:, 2, 1])) > 45:
            count["posture"] += 2
            continue
        for b in range(2):
            a = 1-b
            h, m, now = history[b, :, 2]
            first, last = turn(h, m), turn(m, now)
            if first*last <= 0 or abs(first+last) < 5 or abs(last) < 1:
                count["turn"] += 1
                continue
            if i[b]+100 >= x[b].shape[1]:
                count["missing"] += 1
                continue
            _, tilt, end = state(x[b], i[b]+100)
            future = turn(now, end)
            aa, ab, al = rates[a]
            ba, bb, bl = rates[b]
            features = [first, last, abs(first), abs(last), ba, bb, aa]
            for z, _, current in history[[b, a]]:
                features.extend([current[0], current[1], current[0]-z[0]])
            rows.append((tags[b][-4:], t, al, bl, int(ab < aa),
                         int(np.sign(last)*future <= -5), future, tilt, *features))
    print(day, shift, count, len(rows), len(set(r[1] for r in rows)))
    return rows


def predict(x, y, test):
    mean, sd = x.mean(0), x.std(0)
    design = np.column_stack((np.ones(len(x)), (x-mean)/sd))
    w = np.zeros(design.shape[1])
    penalty = np.diag([0]+[10]*x.shape[1])
    for _ in range(50):
        p = expit(design @ w)
        step = np.linalg.solve((design.T*(p*(1-p))) @ design + penalty,
                               design.T @ (p-y) + penalty @ w)
        w -= step
        if max(abs(step)) < 1e-10:
            return expit(w[0]+((test-mean)/sd) @ w[1:])
    raise ValueError("No convergence")


def score(groups, primary=False):
    rng = np.random.default_rng(527)
    gains, null, output = [], [], []
    for d, rows in enumerate(groups):
        train = np.array([r[4:] for g in groups[:4] if g is not rows for r in g])
        test = np.array([r[4:] for r in rows])
        cue, y, _, tilt = test[:, :4].T
        q, p = [predict(train[:, 4:], train[:, j], test[:, 4:]) for j in (0, 1)]
        r = cue-q
        scale = .4*p*(1-p)
        updated = p+scale*r
        base = (y-p)**2
        gain = base-(y-updated)**2
        gains.append(gain.mean())
        arms = [(int(y[cue == c].sum()), int(sum(cue == c))) for c in (0, 1)]
        print(rows[0][0][:3], arms, base.mean(), (base-gain).mean(), gain.mean(),
              "worse", sum(gain < 0), "steep", sum(abs(tilt)>45), gain[abs(tilt)<=45].mean())
        if primary:
            output.extend((*row, *extra) for row, extra in zip(rows, zip(p, q, updated, gain)))
            blocks = defaultdict(list)
            for i, row in enumerate(rows):
                blocks[row[0], row[1]//1800].append(i)
            shifted = np.empty((999, len(y)))
            for idx in blocks.values():
                k = len(idx)
                shifted[:, idx] = r[idx][(np.arange(k)+rng.integers(k, size=(999, 1))) % k]
            null.append((base-(y-p-scale*shifted)**2).mean(1))
    print("development", np.mean(gains[:4]), "omit", (sum(gains[:4])-np.array(gains[:4]))/3)
    if primary:
        controls = np.mean(null[:4], axis=0)
        print("rotations", sum(controls >= np.mean(gains[:4])), np.quantile(controls, [.025,.95,.975]))
        with (ROOT/"reversal.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow("B t lineA lineB cue y future tilt first last abs1 abs2 B1 B2 A1 zB pitchB dzB zA pitchA dzA p q updated gain".split())
            writer.writerows(output)


data = inputs()
for shift in (0, -1, 1):
    groups = [sample(data, pair, shift) for pair in PAIRS]
    score(groups, shift == 0)
    if shift == 0:
        for delta in (-11.27, 11.27):
            print("Post-plan April relative shift", delta)
            score(groups[:4]+[sample(data, PAIRS[4], delta)])
        print("Stronger last step")
        score([[r for r in g if abs(r[9]) >= 3] for g in groups])
