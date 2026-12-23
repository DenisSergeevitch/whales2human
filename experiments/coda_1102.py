"""T-1102. Fixed-power, fixed-periodogram background pairs for inserted pulses."""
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


WIDTH = 4096


def donor(x, marks):
    for t in marks:
        if not 1800 <= t < len(x)-1800 or np.count_nonzero(abs(marks-t) <= 1800) != 1:
            continue
        if np.max(abs(x[t-180:t+181])) >= .999*32768:
            continue
        j = peak(x, t)
        sd = x[t-1200:t-300].std()
        if not sd > 0 or abs(x[j]-x[t-120:t+121].mean()) < 10*sd:
            continue
        v = x[j-120:j+121]
        w = (v-v.mean())*np.hanning(241)
        if w.any():
            return t, w/np.max(abs(w))


def backgrounds(x, marks, flow):
    n, tail = divmod(len(x), WIDTH)
    flow.update(complete=n, tail=tail)
    for index, window in enumerate(x[:n*WIDTH].reshape(n, WIDTH)):
        start = index*WIDTH
        if np.any((marks >= start-1200) & (marks <= start+WIDTH-1+1200)):
            flow["marked"] += 1
            continue
        if np.max(abs(window)) >= .999*32768:
            flow["near_rail"] += 1
            continue
        nonzero = np.flatnonzero(window)
        if np.diff(np.r_[-1, nonzero, WIDTH]).max() > 64 or not np.ptp(window):
            flow["flat"] += 1
            continue
        y = window-window.mean()
        energy = (y*y).reshape(64, 64).sum(axis=1)
        if energy.max() < 8*energy.mean():
            flow["not_bursty"] += 1
            continue
        flow["eligible"] += 1
        yield index, y/np.sqrt(np.mean(y*y))


def pair(name, index, y, donors, errors):
    seed = sha256(f"{name}:{index}".encode("ascii")).digest()[:16]
    rng = np.random.Generator(np.random.PCG64(int.from_bytes(seed, "big")))
    coeff = np.fft.rfft(y)
    phase = rng.uniform(0, 2*np.pi, 2047)
    coeff[1:-1] = abs(coeff[1:-1])*np.exp(1j*phase)
    control = np.fft.irfft(coeff)
    magnitude = np.max(abs(abs(np.fft.rfft(control))-abs(coeff)))
    power = abs((control@control)/(y@y)-1)
    if magnitude > 1e-8 or power > 1e-10:
        raise ValueError("Failed spectral check")
    errors["magnitude"] = max(errors["magnitude"], float(magnitude))
    errors["power"] = max(errors["power"], float(power))
    k = int(rng.integers(len(donors)))
    t = int(rng.integers(512, 3584))
    pulse = donors[k]
    start = t-int(np.argmax(abs(pulse)))
    signal = np.zeros(WIDTH)
    signal[start:start+241] = pulse
    arm = np.stack([y, control])
    # For a pointwise detector the local maximum is the sufficient score for
    # any crossing in the tolerance interval. No location informs the cutoff.
    window = slice(t-12, t+13)
    values = [np.max(abs(arm), axis=1)]
    for amplitude in (0, 4, 6, 8):
        measured = abs(arm + amplitude*signal)
        values.append(np.max(measured[:, window], axis=1))
    return t, k, np.array(values)


def evaluate(records, alternate=False):
    indices = np.array([row[0] for row in records])
    scores = np.stack([row[-1] for row in records])
    n = len(records)
    alarm = np.zeros((n, 5, 2), dtype=bool)
    thresholds = []
    for fold in range(2 if alternate else 1):
        test = np.arange(n)%2 == fold if alternate else np.ones(n, dtype=bool)
        train = ~test if alternate else test
        levels = []
        for arm in (0, 1):
            cutoff = sorted(((a, -i) for a, i in zip(scores[train, 0, arm], indices[train])),
                            reverse=True)[int(train.sum())//20-1]
            levels.append(cutoff[0])
            target = scores[test, :, arm]
            alarm[test, :, arm] = ((target > cutoff[0]) |
                                   ((target == cutoff[0]) & (indices[test, None] <= -cutoff[1])))
            if not alternate:
                assert alarm[:, 0, arm].sum() == n//20
        thresholds.append(levels)
    alarm[:, 2:] &= ~alarm[:, 1:2]
    return alarm, np.mean(thresholds, axis=0)


def summary(day, tables):
    if not tables:
        print(day, "insufficient")
        return
    primary = np.array([v[0].mean(axis=0) for v in tables.values()])
    mean = primary.mean(axis=0)
    counts = np.concatenate([v[0] for v in tables.values()])
    held = np.array([v[1].mean(axis=0) for v in tables.values()]).mean(axis=0)
    print("May", day, "files", len(tables), "paired windows", len(counts))
    for i, label in enumerate(("alarms", "pre-existing", "4", "6", "8")):
        print(label, "raw", *counts[:, i].sum(axis=0), "file means", fmt(mean[i]),
              "gain", round(float(mean[i, 1]-mean[i, 0]), 8), "held", fmt(held[i]))
    if len(tables) < 4 or len(counts) < 160:
        print("insufficient")
        return
    gains = primary[:, 3, 1]-primary[:, 3, 0]
    omitted = (gains.sum()-gains)/(len(tables)-1)
    print("gain range across files", fmt([gains.min(), gains.max()]), "omit file",
          fmt([omitted.min(), omitted.max()]), "pass", bool(gains.mean() >= .1 and omitted.min() > 0))
    print("paired recovery counts", dict(Counter(tuple(map(int, v)) for v in counts[:, 3])))


def run(root, directory):
    donors = []
    dates, stats, errors, examples = defaultdict(dict), defaultdict(Counter), Counter(), {}
    for day, name, x, rows in files(root, directory):
        marks = np.sort(np.array(sum(rows.values(), [])))
        if name.startswith("sw140a"):
            record = donor(x, marks)
            if record is not None:
                t, v = record
                print("donor", name, t)
                donors.append(v)
            continue
        assert len(donors) >= 2
        records = [(index, *pair(name, index, y, donors, errors))
                   for index, y in backgrounds(x, marks, stats[day])]
        if len(records) < 40:
            print("exclude", name, len(records))
            continue
        primary, thresholds = evaluate(records)
        alt, _ = evaluate(records, alternate=True)
        dates[day][name] = primary, alt
        print("file", name, len(records), "thresholds", fmt(thresholds),
              "6 hits", *primary[:, 3].sum(axis=0))
        for row, outcome in zip(records, primary[:, 3]):
            key = day, tuple(map(int, outcome))
            examples.setdefault(key, (name, *row[:3]))
    print("max errors", dict(errors))
    for day in (20, 23):
        print("selection", day, dict(stats[day]))
        summary(day, dates[day])
    print("examples by day and hit flags (file, block, sample, donor)", examples)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
