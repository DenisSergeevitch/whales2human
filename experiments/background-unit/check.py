"""Train-only masking diagnostic and date-held social unit check."""
from collections import defaultdict
import csv
import hashlib
import math
from pathlib import Path
import runpy
import sys
import time
import urllib.request

import numpy as np
from scipy.signal import resample_poly


URL = "https://cian.lis-lab.fr/pub/challenges/DOCC10/"
LABELS = "ADF"


def check_file(root, name, sha):
    path = root / name
    if not path.exists():
        with urllib.request.urlopen(URL+name, timeout=150) as r:
            data = r.read(10_000_000)
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(name)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(name)
    return np.loadtxt(path, delimiter=",", dtype=str, skiprows=1)


def fetch(root, i):
    name = root / f"train-{i}.bin"
    first, size = 128+i*65536, 16*65536
    last = first+size-1
    if not name.exists():
        req = urllib.request.Request(URL+"DOCC10_samples_train.npy",
                                     headers={"Range": f"bytes={first}-{last}"})
        for k in range(4):
            try:
                with urllib.request.urlopen(req, timeout=100) as r:
                    if r.status != 206 or r.headers.get("Content-Range") != (
                            f"bytes {first}-{last}/7413432448"):
                        raise ValueError("range mismatch")
                    b = r.read(size)
                    if len(b) != size:
                        raise OSError("incomplete block")
                    name.write_bytes(b)
                break
            except OSError:
                if k == 3:
                    raise
                time.sleep(2**k)
    return name.read_bytes()


def db(x):
    return 10*np.log10(1e-30 + np.mean(x*x))


def diagnostic(root):
    root.mkdir(exist_ok=True, parents=True)
    y = check_file(root, "DOCC10_train.csv",
                   "d217eaec429008d42f42208fc52c0912587f43640508bd35128beee1e3abf532")
    ids = check_file(root, "DOCC10_Xtrain_IDS.csv",
                     "779fdbcdb7e6bce20151aafc8236af578c008d1b482ef374780ade461e0373fc")
    lookup = ids.astype(float).astype(int)
    np.testing.assert_array_equal(lookup[:, 1], np.arange(113120))
    np.testing.assert_array_equal(lookup[:, 0], np.arange(113120)+20960)
    np.testing.assert_array_equal(y[:, 0].astype(int), lookup[:, 1])
    dig = hashlib.sha256()
    stats = defaultdict(list)
    for label in sorted(set(y[:, 1])):
        indices = np.flatnonzero(y[:, 1] == label)
        assert len(indices) == 11312
        for start in (2828, 8484):
            i = int(indices[start])
            np.testing.assert_array_equal(indices[start:start+16], np.arange(i, i+16))
            b = fetch(root, i)
            dig.update(b)
            for row in np.frombuffer(b, dtype="<f8").reshape(16, 8192):
                assert np.isfinite(row).all()
                peak = int(np.argmax(abs(row)))
                assert row[peak] != 0
                rec = []
                for centre in (peak, peak+4096):
                    keep = abs((np.arange(8192)-centre+4096) % 8192-4096) > 400
                    rec.extend([db(row[keep]), max(abs(row[keep]))/abs(row[peak])])
                stats["PM" if label == "PM" else "other"].append(rec)
    assert dig.hexdigest() == "d6bffec845b49385af42f306263244d7d179e8a4ba3289446b54ae9b8ea27622"
    print("DOCC10 block digest", dig.hexdigest())
    print("group n median-dB median-ratio over-half, then sham")
    for key in ("PM", "other"):
        x = np.asarray(stats[key])
        print(key, len(x), *(f"{np.median(x[:, j]):.5f} {np.median(x[:, j+1]):.5f} "
                             f"{(x[:, j+1] > .5).sum()}" for j in (0, 2)))

def descriptor(parts, rate):
    energy = np.zeros(4)
    edges = np.array([2, 5, 10, 15, 20])*1000
    for x in parts:
        power = np.abs(np.fft.rfft((x - x.mean())*np.hanning(len(x))))**2 / len(x)
        f = np.fft.rfftfreq(len(x), 1/rate)
        for i in range(4):
            energy[i] += power[(f >= edges[i]) & (f < edges[i+1])].sum()
    return np.r_[db(np.concatenate(parts)), energy/(energy.sum()+1e-30)]


def pieces(x, fs, centres):
    frames = []
    residual = []
    m, h, shift = [int(round(t*fs)) for t in (.020, .002, .010)]
    for t in centres:
        i = int(round(t*fs))
        if i < m or i+m > len(x):
            return None
        z = x[i-m:i+m]
        core = z[m-h:m+h]
        back = (z[:m-h], z[m+h:])
        sham = (z[:m+shift-h], z[m+shift+h:])
        frames.append(np.stack((descriptor([core], fs), descriptor(back, fs),
                                descriptor(sham, fs))))
        residual.append(np.max(np.abs(np.concatenate(back))) > .5*np.max(np.abs(core)))
    return np.mean(frames, axis=0), np.sum(residual), len(frames)


def collect(d, repo):
    lib = runpy.run_path(str(repo / "experiments/s07-join-audit/common.py"))
    dc = lib["load_dc"](d / "DominicaCodas.csv")
    with (d / "pair-audit.csv").open(encoding="utf8") as f:
        rows = [r for r in csv.DictReader(f) if r["crosswalk"] == "order" and
                r["status5"] == "supported" and r["unit"] in LABELS]
    print("supported order rows A D F", *(sum(r["unit"] == c for r in rows) for c in LABELS))
    samples, seen, parent = [], {}, {}

    def root(day):
        while parent[day] != day:
            day = parent[day]
        return day

    for r in rows:
        file = d / (r["clip"] + ".wav")
        day = r["date"]
        parent.setdefault(day, day)
        pcm, rate = lib["read_pcm"](str(file))
        width = round(.050*rate)
        windows = [pcm] + [pcm[j:j+width] for j in range(0, len(pcm)-width+1, round(.025*rate))]
        for block in windows:
            if np.ptp(block.astype(float)) > 0:
                k = (rate, pcm.shape[1], hashlib.sha256(block.tobytes()).digest())
                other = seen.setdefault(k, day)
                parent[root(day)] = root(other)
        _, _, times, heights, live = lib["clip_detections"](str(file))
        target = .5+np.r_[0., np.cumsum(dc[int(r["line"])]["ici"])]
        candidates = []
        for ch, t in enumerate(times):
            if not live[ch]:
                continue
            ids = []
            for v in target:
                valid = np.flatnonzero((t >= v-.005) & (t <= v+.005))
                if valid.size == 0:
                    break
                ids.append(valid[np.argmax(heights[ch][valid])])
            if len(ids) == len(target) and len(set(ids)) == len(target):
                candidates.append((heights[ch][ids].sum(), -ch, t[ids]))
        if not candidates:
            continue
        _, neg, centres = max(candidates, key=lambda a: a[:2])
        x = pcm[:, -neg].astype(float)/32768.
        gcd = math.gcd(rate, 44100)
        res = resample_poly(x, 44100//gcd, rate//gcd)
        a, b = pieces(x, rate, centres), pieces(res, 44100, centres)
        if a is not None and b is not None:
            samples.append((day, r, a, b, [rate, pcm.shape[1]], -neg, centres))
    return [(root(day), r, a, b, fmt, ch, ts) for day, r, a, b, fmt, ch, ts in samples]


def macro(y, pred):
    score = []
    for c in LABELS:
        actual, picked = y == c, pred == c
        if not actual.any():
            return np.nan
        score.append(2*(actual & picked).sum()/(actual.sum()+picked.sum()))
    return np.mean(score)


def classify(x, y, train, test):
    sd = x[train].std(axis=0)
    sd[sd == 0] = 1.
    mean = np.array([x[train & (y == c)].mean(axis=0) for c in LABELS])
    distance = np.sum(((x[test, None]-mean)/sd)**2, axis=2)
    guessed = np.argmin(distance, axis=1)
    # Algebraic cross-check using linear discrimination.
    score = 2*(x[test]/sd) @ (mean/sd).T - ((mean/sd)**2).sum(axis=1)
    np.testing.assert_allclose(score.max(axis=1), score[np.arange(len(score)), guessed],
                               rtol=1e-10, atol=1e-7)
    return np.array(list(LABELS))[guessed]

def evaluate(samples):
    print("complete clips, dates, linked groups", len(samples), len({s[1]["date"] for s in samples}),
          len({s[0] for s in samples}))
    for j, name in ((2, "native"), (3, "44100")):
        print(name, "residuals pulses", sum(s[j][1] for s in samples), sum(s[j][2] for s in samples))
    for mode in ("all", "clean"):
        data = [s for s in samples if mode == "all" or s[2][1]+s[3][1] == 0]
        print(mode, "clips by unit", *(sum(s[1]["unit"] == c for s in data) for c in LABELS))
        if not data:
            continue
        groups = np.array([s[0] for s in data])
        y = np.array([s[1]["unit"] for s in data])
        features = [np.stack([s[j][0][k] for s in data]) for j in (2, 3) for k in range(3)]
        features += [np.array([s[4] for s in data], float), np.ones((len(data), 1))]
        truth, predictions, blocks = [], [], []
        for group in np.unique(groups):
            test = groups == group
            train = ~test
            eligible = set(y[train]) == set(LABELS)
            print(mode, group, int(test.sum()), "scored" if eligible else "missing training class")
            if not eligible:
                continue
            blocks.extend(groups[test])
            truth.extend(y[test])
            predictions.extend(np.stack([classify(x, y, train, test) for x in features], axis=1))
        print(mode, "eligible test clips", len(truth), "excluded", len(data)-len(truth))
        if set(truth) != set(LABELS):
            print("no three-class score")
            continue
        truth, predictions = np.asarray(truth), np.asarray(predictions)
        print("native core background sham, 44100 core background sham, format, constant, core-bg")
        for omit in ["all"] + list(np.unique(blocks)):
            idx = np.array(blocks) != omit
            scores = [macro(truth[idx], yhat[idx]) for yhat in predictions.T]
            print(mode, omit, *(f"{v:.6f}" for v in scores+[scores[3]-scores[4]]))
        for j in (3, 4):
            for c in LABELS:
                print(j, c, *(sum(predictions[truth == c, j] == x) for x in LABELS))


if __name__ == "__main__":
    diagnostic(Path(sys.argv[1]))
    if len(sys.argv) == 4:
        evaluate(collect(Path(sys.argv[2]), Path(sys.argv[3])))
