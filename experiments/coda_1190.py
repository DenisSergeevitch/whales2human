"""T-1190. Predict a later sample window from earlier fragments of one click."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def inventory(source, directory):
    pins = {}
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in (directory / manifest).read_text().splitlines():
            digest, key = line.split()
            if key.startswith("S04/"):
                pins[Path(key).name] = digest
    names = sorted(k[:-5] for k in pins if k.endswith(".flac"))
    assert len(names) == 27
    rows = defaultdict(dict)
    by = defaultdict(list)
    shared = set()
    for name in names:
        for ext in (".xls", ".flac"):
            path = source / (name + ext)
            if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError("Wrong version of " + path.name)
        sheet = xlrd.open_workbook(str(source / (name + ".xls"))).sheet_by_index(0)
        assert sheet.cell_value(0, 3) == "IPI [ms]"
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = np.array([round(v*60000) for v in r[4:] if v != ""])
            if not len(t):
                continue
            assert len(t) == r[0] and np.all(np.diff(t) > 0)
            rows[name][i+1] = t, r[3]
            key = name, i+1
            peers = by[name[:5], len(t)]
            for other, gaps in peers:
                if other[0][5] != name[5] and np.all(abs(gaps-np.diff(t)) <= 120):
                    shared.update([key, other])
            peers.append((key, np.diff(t)))
    return rows, shared


def windows(source, name, records, shared, count):
    x, rate = sf.read(source / (name + ".flac"), dtype="int16")
    assert rate == 60000 and x.ndim == 1
    x = x.astype(float)
    times = np.concatenate([t for t, _ in records.values()])
    for row, (t, ipi) in records.items():
        count["total"] += 1
        if len(t) < 4:
            count["short"] += 1
        elif (name, row) in shared:
            count["copy"] += 1
        elif t[0] < 150 or t[-1]+870 >= len(x):
            count["edge"] += 1
        elif any(np.sum(abs(times-p) <= 1800) > 1 for p in t):
            count["close"] += 1
        elif any(abs(x[p-150:p+871]).max() >= 32735 for p in t):
            count["rail"] += 1
        else:
            z = x[t[:, None] + np.arange(-60, 61)]
            peaks = t-60+abs(center(z)).argmax(axis=1)
            yield row, ipi, x[peaks[:, None]+np.arange(-48, 792)]


def center(x):
    return x-x.mean(axis=-1, keepdims=True)


def search(train):
    a = center(train[:, :96])
    b = center(np.lib.stride_tricks.sliding_window_view(train[:, 180:360], 96, axis=1))
    num = (a[:, None, :]*b).sum(axis=-1)
    den = np.linalg.norm(a, axis=1)[:, None]*np.linalg.norm(b, axis=-1)
    scores = abs(np.divide(num, den, out=np.zeros_like(num), where=den>0).mean(axis=0))
    return int(180+scores.argmax()), scores.max()


def design(v):
    padded = np.pad(v, ((0, 0), (4, 4)))
    return np.lib.stride_tricks.sliding_window_view(padded, 9, axis=1)[:, :, ::-1]


def predict(a, b):
    x = design(a[:-1]).reshape(-1, 9)
    y = b[:-1].ravel()
    energy = x[:, 4] @ x[:, 4]
    h = np.linalg.solve(x.T@x + .01*energy*np.eye(9), x.T@y)
    scale = x[:, 4]@y/energy
    first = center(design(a[-1:])@h)
    return np.vstack((design(b[-1:])@h, design(first)@h, scale*b[-1], np.zeros(96)))


def compare(pred, candidates):
    energy = (candidates**2).sum(axis=1)
    j = 1 + abs(energy[1:]-energy[0]).argmin()
    # Post hoc diagnostic. This rescaling uses the outcome and is never a predictor.
    equal = candidates[j]*np.sqrt(energy[0]/energy[j])
    return np.array([((pred-y)**2).sum(axis=1) for y in (candidates[0], candidates[j], equal)])


def trials(source, directory, counts, search, predict, compare):
    records, shared = inventory(source, directory)
    for name, rows in records.items():
        day = int(name[3:5])-20
        count = counts[day]
        for row, ipi, v in windows(source, name, rows, shared, count):
            k, corr = search(v[:-1])
            if corr < .25:
                count["low"] += 1
                continue
            a, b = center(v[:, :96]), center(v[:, k:k+96])
            indices = 2*k+np.arange(3)[:, None]*108+np.arange(96)
            candidates = center(v[-1, indices])
            if not (a[:-1].any() and a[-1].any() and b[-1].any()
                    and candidates.any(axis=1).all()):
                count["flat"] += 1
                continue
            loss = compare(predict(a, b), candidates)
            count["eligible"] += 1
            yield day, name, row, k, ipi, loss


def summary(files):
    # Column 4 is zero prediction, so its residual sum is the target energy.
    means = []
    for losses in files.values():
        total = np.sum(losses, axis=0)
        means.append(total / total[:, -1:])
    return np.array(means)


def run(search, predict, compare):
    source = Path(sys.argv[1])
    directory = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    toy = np.zeros((5, 840))
    a = center(np.random.default_rng(20).standard_normal((5, 96)))
    for j in range(3):
        toy[:, j*200:j*200+96] = a*(.5**j)
    k, score = search(toy[:-1])
    p = predict(a, a*.5)
    test = np.linalg.norm(p-a[-1]/4, axis=1) / np.linalg.norm(a[-1]/4)
    assert k == 200 and score > .9999 and test[0] < .02 and test[2] < 1e-10
    print("scale check", k, np.round(test, 6))
    counts = defaultdict(Counter)
    output = defaultdict(list)
    for day, name, row, k, ipi, loss in trials(source, directory, counts, search, predict, compare):
        output[day].append((name, row, k, ipi, loss))
    for day, records in output.items():
        print("May", day, dict(counts[day]))
        groups = {key: defaultdict(list) for key in ("all", "near", "away")}
        for name, row, k, ipi, loss in records:
            groups["all"][name].append(loss)
            groups["near" if abs(k-60*ipi) <= 15 else "away"][name].append(loss)
        print("lag edges", *[sum(r[2]==edge for r in records) for edge in (180,264)])
        for key, files in groups.items():
            if files:
                print(key, sum(map(len, files.values())), "files", len(files),
                      "actual then shifted", np.round(summary(files).mean(axis=0)[:2].ravel(), 7))
        files = groups["all"]
        table = summary(files)
        for name, v in zip(files, table):
            print(name, len(files[name]), np.round(v[:2].ravel(), 6))
        print("post hoc shifted at target energy", np.round(table[:,2].mean(axis=0), 7))
        margins = np.column_stack((table[:,0,1:]-table[:,0,:1], table[:,1,0]-table[:,0,0]))
        omit = (margins.sum(axis=0)-margins)/(len(files)-1)
        print("gains", np.round(margins.mean(axis=0), 7), "omit",
              np.round(omit.min(axis=0), 7), np.round(omit.max(axis=0), 7))
        ratio = [loss[1,3]/loss[0,3] for *_, loss in records]
        print("control energy ratio quartiles", np.round(np.quantile(ratio, [.25,.5,.75]), 5))
        for op in (min, max):
            name, row, k, ipi, z = op(records, key=lambda r: r[-1][0,0]/r[-1][0,3])
            print("example", name, row, k, ipi, np.round(z[0]/z[0,3], 6))


if __name__ == "__main__":
    run(search, predict, compare)
