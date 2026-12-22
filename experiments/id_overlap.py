"""T-1465. Offline assignment to overlapping worksheet rows on S04."""
from collections import Counter
import hashlib
from itertools import combinations
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf
import xlrd

FS = 60000
SOS = butter(4, [2000, 22500], fs=FS, btype="bandpass", output="sos")
HERE = Path(__file__).resolve().parent


def files(root):
    audio = {}
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            if "S04/" not in line:
                continue
            digest, rel = line.split()
            path = root / rel
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(rel)
            audio.setdefault(path.stem, set()).add(path.suffix)
    assert len(audio) == 27 and all(v == {".xls", ".flac"} for v in audio.values())
    assert not set(audio).intersection({"sw140b_Coda_"+n for n in ("19", "21", "26")})
    return sorted(audio)


class Trial(NamedTuple):
    file: str
    end: int
    i: int
    j: int
    role: str
    db: float
    level: float
    timing: float
    weak: bool
    isolated: bool


def assign(a, b):
    # Prefix predictions and observed endings. Check the equivalent rank rule.
    direct = (a[0]-b[0])**2 + (a[1]-b[1])**2
    swap = (a[0]-b[1])**2 + (a[1]-b[0])**2
    hit = .5 + .5*np.sign(swap-direct)
    assert hit == .5 + .5*np.sign((a[1]-a[0])*(b[1]-b[0]))
    return float(hit)


def extract(root, stem, losses):
    x, rate = sf.read(root / (stem+".flac"))
    assert rate == FS and x.ndim == 1
    amp = abs(sosfiltfilt(SOS, x))
    threshold = 10*np.median(amp)
    sheet = xlrd.open_workbook(str(root / (stem+".xls"))).sheet_by_name("Sheet1")
    rows, marks, roles = {}, {}, {}
    for k in range(1, sheet.nrows):
        row = sheet.row_values(k)
        t = [round(v*FS) for v in row[4:] if isinstance(v, float)]
        marks[k+1] = t
        roles[k+1] = row[1]
        losses["rows"] += 1
        if t and len(t) == row[0] and 0 <= t[0] and t[-1] < len(x) and all(
                a < b for a, b in zip(t, t[1:])):
            rows[k+1] = t
        else:
            losses["incomplete"] += 1
    for i, j in combinations(rows, 2):
        end = min(rows[i][-1], rows[j][-1])
        if max(rows[i][0], rows[j][0]) > end:
            continue
        losses["intersect"] += 1
        prefix = [[v for v in rows[k] if v < end-180][-2:] for k in (i, j)]
        if min(map(len, prefix)) < 2:
            losses["prefix"] += 1
            continue
        t = np.array([a+[rows[k][-1]] for a, k in zip(prefix, (i, j))])
        isolation = min(abs(u-v) for k, train in zip((i, j), t) for u in train
                        for r, seq in marks.items() if r != k for v in seq)
        if isolation < 180:
            losses["collision"] += 1
            continue
        if t.min() < 720 or t.max() > len(x)-720:
            losses["edge"] += 1
            continue
        peaks = [u-120 + np.argmax(amp[u-120:u+121]) for u in t.flat]
        if len(set(peaks)) < 6:
            losses["duplicate"] += 1
            continue
        if any(abs(x[k-30:k+31]).max() >= .999 for k in peaks):
            losses["clipped"] += 1
            continue
        weak = bool(amp[peaks].min() <= threshold)
        losses["weak" if weak else "kept"] += 1
        assert amp[peaks].min() > 0
        level = 20*np.log10(amp[peaks].reshape(2, 3))
        means = level[:, :2].mean(1)
        role = ("missing" if "" in (roles[i], roles[j]) else
                "opposite" if roles[i] != roles[j] else "both"+str(int(roles[i])))
        yield Trial(stem, end, i, j, role, abs(means[1]-means[0]),
                    assign(means, level[:, 2]), assign(2*t[:, 1]-t[:, 0], t[:, 2]),
                    weak, isolation >= 300)


def report(label, trials):
    scores = [sum(getattr(t, k) for t in trials) for k in ("level", "timing")]
    print(label, len(trials), *scores)
    return np.array(scores)/len(trials) if trials else np.full(2, np.nan)


def main(root):
    names = files(root)
    means, primary, all_trials = [], [], []
    for day in ("sw140", "sw143"):
        dateset = [n for n in names if n.startswith(day)]
        losses = Counter()
        loose = [t for n in dateset for t in extract(root/"S04", n, losses)]
        kept = [t for t in loose if not t.weak]
        primary.extend(kept)
        all_trials.extend(loose)
        print(day, losses)
        means.append(report(day, kept))
        for n in dateset:
            report(n, [t for t in kept if t.file == n])
        for r in ("opposite", "both0", "both1", "missing"):
            report(r, [t for t in kept if t.role == r])
        report("close", [t for t in kept if t.db <= 6])
        report("far", [t for t in kept if t.db > 6])
        known = [t for t in kept if t.role != "missing"]
        report("known", known)
        report("undisputed", [t for t in known if t.file not in
                              ("sw140b_Coda_27", "sw143a_Coda_8")])
        report("5 ms", [t for t in kept if t.isolated])
        report("allow weak", loose)
        used, separate = set(), []
        for t in sorted(kept):
            keys = {(t.file, t.i), (t.file, t.j)}
            if not used.intersection(keys):
                used.update(keys)
                separate.append(t)
        report("no reuse", separate)
    report("pooled", primary)
    print("equal dates", np.mean(means, 0) if np.isfinite(means).all() else "undefined")
    gains = [np.mean([t.level-t.timing for t in primary if t.file != n]) for n in names]
    print("omit file", min(gains), max(gains))
    print("ties", sum(t.level == .5 for t in primary), sum(t.timing == .5 for t in primary))
    for t in primary:
        if t.level < 1:
            print("level miss", t.file, t.i, t.j, t.role, round(t.db, 2), t.timing)
    assert all(t.level in (0, .5, 1) for t in all_trials)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
