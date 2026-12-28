"""Withhold the third waveform from a two-input, minute-scale path fit."""
from pathlib import Path
import csv
from hashlib import sha256
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d, maximum_filter
from scipy.signal import butter, sosfiltfilt, find_peaks
import xlrd

FS = 48000
SEC = FS*5
MS = SEC//1000
MANIFEST = "3d532c4a1adbe15a7d8dcc0ac517875b0d00fea67f535d7f16faf7a6b3ccc088"
GEOMETRY = "369ba6f6dcaed05d2f0ab60990815867ab186cd15ab5c9e4910bc699f2f2694e"
Q = np.arange(50, 1501)
D = np.arange(-3000, 3001)


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("input changed: "+path.name)
    return path


def inputs(folder):
    table = checked(folder/"recordings.csv", MANIFEST)
    with table.open(encoding="utf-8", newline="") as fd:
        rows = list(csv.DictReader(fd))
    book = xlrd.open_workbook(str(checked(folder/"geometry.xls", GEOMETRY)))
    sheet = book.sheet_by_index(0)
    positions = {}
    for i in range(1, sheet.nrows):
        name, x, y, z = sheet.row_values(i)
        positions[name] = np.array([x, y, -z])
    return rows, positions


def peaks(folder, row):
    path = checked(folder/row["file"], row["sha256"])
    fs, data = wavfile.read(path)
    assert fs == FS and data.shape == (300*fs,) and data.dtype == np.int16
    sos = butter(4, (2000, 15000), fs=FS, btype="bandpass", output="sos")
    y = sosfiltfilt(sos, data)
    power = uniform_filter1d(y*y, 48)
    noise = np.median(power.reshape(-1, FS), axis=1)
    hits, _ = find_peaks(power, height=np.repeat(noise*20, FS), distance=960)
    base = round((int(row["start_s"])+float(row["add_s"]))*SEC)
    return hits*5+base


def stream(root, rows, receiver, n):
    group = [r for r in rows if r["hydrophone"] == receiver]
    assert len(group)*5 == n
    all_hits = np.concatenate([peaks(root, r) for r in group])
    out = []
    for m in range(n):
        a = all_hits-m*60*SEC
        out.append(a[(a >= 3*SEC) & (a < 57*SEC)])
    print(receiver, "files all kept", len(group), len(all_hits), sum(map(len, out)))
    return out


def support(first, second, centres):
    # Q is strictly positive even with padding, so each within-stream pair counts once.
    delta = np.rint((second[:, None]-first)/MS).astype(int).ravel()
    lo, hi = centres[0]-15, centres[-1]+15
    mask = (lo <= delta) & (delta <= hi)
    histogram = np.bincount(delta[mask]-lo, minlength=hi-lo+1)
    return np.convolve(histogram, np.ones(31, dtype=int), mode="valid")


def marker(h):
    peak = h.max()
    lo = hi = int(np.argmax(h))
    while hi+1 < len(h) and h[hi+1] == peak:
        hi += 1
    m = int(Q[(lo+hi)//2])
    runner = h[abs(Q-m) > 30].max()
    return m, bool(peak >= 6 and 10*peak >= 11*runner), peak > 0


def triangle(positions, names):
    a, b, t = [positions[k] for k in names]
    v = (b-a)[:2]
    length = np.linalg.norm(v)
    u = v/length
    w = (t-(a+b)/2)[:2]
    hidden = (w@u, w@np.array([-u[1], u[0]]), t[2])
    return (-length/2, 0., a[2]), (length/2, 0., b[2]), hidden


def arrival(receiver, x, y, z):
    a, b, depth = receiver
    r2 = (x-a)**2+(y-b)**2
    direct = np.sqrt(r2+(z-depth)**2)/1.5
    image = np.sqrt(r2+(z+depth)**2)/1.5
    return direct, image-direct


def grid(a, b):
    xyz = np.mgrid[-6000:6001:100, 0:6001:100, 100:1501:50]
    ra, qa = arrival(a, *xyz)
    rb, qb = arrival(b, *xyz)
    ix = [np.rint(lag).astype(int)-domain[0]
          for lag, domain in zip([qa, qb, rb-ra], [Q, Q, D])]
    assert ix[2].min() >= 0 and ix[2].max() < len(D)
    ok = (ix[0] >= 0) & (ix[0] < len(Q)) & (ix[1] >= 0) & (ix[1] < len(Q))
    assert ok.any()
    return xyz, [x[ok] for x in ix], ok


def fit(one, two, receivers):
    a, b, target = receivers
    xyz, ix, ok = grid(a, b)
    totals = np.where(ok, 0., -np.inf)
    forecasts = []
    good = 0
    for p, q in zip(one, two):
        hist = support(p, p, Q), support(q, q, Q), support(p, q, D)
        current = [h[k] for h, k in zip(hist, ix)]
        score = sum(x/max(1, h.max()) for x, h in zip(current, hist))
        previous = maximum_filter(totals, size=7, mode="constant", cval=-np.inf)
        totals[ok] = previous[ok]+score
        k = np.argmax(totals[ok])
        good += int(all(x[k] >= 6 for x in current))
        x, y, z = xyz.reshape(3, -1)[:, np.argmax(totals)]
        forecasts.append([arrival(target, x, v, z)[1] for v in (y, -y)])
    return np.array(forecasts), good


def crps(pred, truth):
    a, b = pred.T
    return (abs(a-truth)+abs(b-truth))/2-abs(a-b)/4


def compare(pred, hidden):
    targets = [marker(support(s, s, Q)) for s in hidden]
    t = np.array([e[0] for e in targets])
    n = len(t)
    for col, rule in [(1, "primary"), (2, "loose")]:
        usable = np.array([e[col] for e in targets], dtype=bool)
        idx = np.where(usable[1:] & usable[:-1])[0]+1
        groups = np.unique(idx//5)
        print(rule, "markers scored blocks", usable.sum(), len(idx), len(groups))
        if not len(idx):
            print("abstain")
            continue
        errors = np.array([crps(np.roll(pred, k, axis=0)[idx], t[idx])
                           for k in range(n)])
        # Recompute with scalar scores and direct indexing on the original order.
        for k in range(n):
            for j, i in enumerate(idx):
                a, b = sorted(pred[(i-k) % n])
                x = (b-a)/4 + max(0., a-t[i], t[i]-b)
                assert abs(errors[k, j]-x) < 1e-9
        history = abs(t[idx]-t[idx-1])
        shifts = errors[1:].mean(axis=1)
        gap = history-errors[0]
        print("model history gain best_shift shifts_beaten total_shifts")
        print(f"{errors[0].mean():.3f} {history.mean():.3f} {gap.mean():.3f} "
              f"{shifts.min():.3f} {(shifts > errors[0].mean()).sum()} {len(shifts)}")
        print("block n model history gain_omit")
        omit = []
        for g in range(n//5):
            mask = (idx//5 == g)
            if not mask.any():
                print(g, 0, "- - -")
                continue
            left = gap[~mask].mean() if not mask.all() else np.nan
            omit.append(left)
            print(g, mask.sum(), f"{errors[0, mask].mean():.3f} "
                  f"{history[mask].mean():.3f} {left:.3f}")
        if len(idx) < 5 or len(groups) < 2:
            print("abstain")
        else:
            print("pass", bool(gap.mean() >= 15 and shifts.min() > errors[0].mean()
                               and min(omit) > 0))


def synthetic(receivers):
    traces = []
    for sensor in receivers:
        direct, lag = arrival(sensor, 0., 0., 500.)
        events = np.arange(4, 49, 4)*SEC+np.rint(direct*MS)
        both = np.sort(np.r_[events, events+round((direct+lag)*MS)-round(direct*MS)])
        assert len(both) == 24 and both.min() >= 3*SEC and both.max() < 57*SEC
        traces.append(both.astype(int))
    for i, j, grid_ms in [(0, 1, D), (2, 2, Q)]:
        slow = np.zeros(len(grid_ms), dtype=int)
        for x in traces[i]:
            for y in traces[j]:
                slow += abs(grid_ms-round((y-x)/MS)) <= 15
        assert np.array_equal(slow, support(traces[i], traces[j], grid_ms))
    for sensor in receivers[:2]:
        assert arrival(sensor, 100., -800., 500.) == arrival(sensor, 100., 800., 500.)
    m, quality, _ = marker(support(traces[2], traces[2], Q))
    assert abs(m-lag) <= 1 and quality
    p, good = fit([traces[0]], [traces[1]], receivers)
    print("synthetic marker_ms model_CRPS_ms supported", m, f"{crps(p, m)[0]:.3f}", good)


def main(root):
    rows, positions = inputs(root)
    for names, n in [("BCE", 20), ("GHI", 25)]:
        print(names, "minutes", n)
        receivers = triangle(positions, names)
        synthetic(receivers)
        a, b = [stream(root, rows, channel, n) for channel in names[:2]]
        pred, good = fit(a, b, receivers)
        pred.setflags(write=False)
        print("all three inputs have >=6 supporting pairs", good)
        held = stream(root, rows, names[2], n)
        compare(pred, held)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("use Python with assertions enabled")
    main(Path(sys.argv[1]))
