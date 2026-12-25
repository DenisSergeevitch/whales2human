"""T02 #530. Forecast a marked wearer opening after two received clicks."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


@dataclass
class Call:
    row: int
    role: int
    t: np.ndarray

    @property
    def gap(self):
        return (self.t[1] - self.t[0]) / 60


def read(root):
    sheets, audio = {}, {}
    for manifest in ("inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, path = line.split()
            name = Path(path).name
            if not (path.startswith("S04/") or (name.startswith("sw140b") and name.endswith(".xls"))):
                continue
            file = root / name
            with file.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(name)
            if file.suffix == ".flac":
                x, rate = sf.read(file)
                assert rate == 60000 and x.ndim == 1
                audio[file.stem] = x
                continue
            sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
            calls = []
            for i in range(1, sheet.nrows):
                n, role, _, _, *marks = sheet.row_values(i)
                t = np.array([round(v*60000) for v in marks if v != ""])
                assert len(t) == n and n >= 2 and np.all(np.diff(t) > 0)
                calls.append(Call(i+1, role, t))
            sheets[file.stem] = sorted(calls, key=lambda c: c.t[0])
    assert len(audio) == 27 and len(sheets) == 30
    return sheets, audio


def conflict(name, b, sheets):
    return len(b.t) >= 4 and any(
        c.role == 1 and len(c.t) == len(b.t) and max(abs(np.diff(c.t-b.t))) <= 120
        for key, calls in sheets.items() if key[:5] == name[:5] and key[5] != name[5]
        for c in calls)


def level(x, t):
    if t < 1260 or t+60 > len(x):
        return -np.inf
    rms = np.sqrt(np.mean(x[t-1260:t+60].reshape(11, 120)**2, axis=1))
    return 20*np.log10(max(rms[-1], 1e-12)/max(np.median(rms[:-1]), 1e-12))


def clean(c, marks, end):
    return all(np.count_nonzero((abs(marks-t) <= 120) & (marks <= end)) == 1
               for t in c.t[:2])


def trials(sheets, audio):
    counts = defaultdict(Counter)
    for name, x in sorted(audio.items()):
        calls = sheets[name]
        n = counts[name[:5]]
        if name == "sw140b_Coda_27" or any(c.role not in (0, 1) for c in calls):
            n["excluded_calls"] += len(calls)
            continue
        marks = np.concatenate([c.t for c in calls])
        bs = [c for c in calls if c.role == 1]
        n.update(calls=len(calls), clicks=len(marks), B=len(bs))
        used = set()
        for a in sorted((c for c in calls if c.role == 0), key=lambda c: c.t[1]):
            n["A"] += 1
            now = a.t[1]+60
            past = [b for b in bs if now-600000 <= b.t[0] <= now]
            if not past or past[-1].t[1] >= a.t[0]:
                n["history_or_started"] += 1
                continue
            b = past[-1]
            if b.row in used:
                n["pending"] += 1
                continue
            if not all(clean(c, marks, now) for c in (a, b)):
                n["competing"] += 1
                continue
            snr = min(level(x, t) for t in a.t[:2])
            n["audio_checks"] += 1
            n["actual"] += int(snr >= 6)
            n["early"] += int(min(level(x, t-1800) for t in a.t[:2]) >= 6)
            if snr < 6 or min(level(x, t) for t in b.t[:2]) < 6:
                n["weak"] += 1
                continue
            used.add(b.row)
            n["issued"] += 1
            target = next((c for c in bs if c.t[0] > now), None)
            if target is None or target.t[0]-now > 300000:
                n["no_return"] += 1
                continue
            if any(conflict(name, c, sheets) for c in (b, target)):
                n["credit"] += 1
                continue
            if not clean(target, marks, len(x)) or min(level(x, t) for t in target.t[:2]) < 6:
                n["target_audio"] += 1
                continue
            clip = any(max(abs(x[t-60:t+60])) >= .999 for t in a.t[:2])
            lag = (target.t[0]-now)/60
            guard = not clip and lag > 100 and abs(a.gap-b.gap) > 2
            n["scored"] += 1
            yield name, b.row, a.row, target.row, b.gap, a.gap, target.gap, snr, lag, clip, guard
    for day, n in counts.items():
        print(day, dict(n))


def report(rows):
    names = np.array([r[0] for r in rows])
    days = np.array([s[:5] for s in names])
    b, a, y, snr, lag, clip, guard = np.array([r[4:] for r in rows]).T
    high = snr >= 15
    base = abs(y-b)
    fixed = abs(y-b-.06*(a-b))

    def loss(flag):
        return abs(y-b-(.02+.08*flag)*(a-b))

    new = loss(high)
    gain = base-new
    dates = sorted(set(days))
    print("date n high last fixed new gain helped tied hurt guard-n guard-gain")
    for day in dates:
        ix = days == day
        ok = ix & (guard == 1)
        print(day, ix.sum(), high[ix].sum(), *(v[ix].mean() for v in (base, fixed, new, gain)),
              *(v[ix].sum() for v in (gain > 0, gain == 0, gain < 0)),
              ok.sum(), gain[ok].mean() if ok.any() else None)

    def avg(v, mask=True):
        return np.mean([v[(days == d) & mask].mean() for d in dates])

    if len(dates) == 2 and min(Counter(days).values()) >= 5 and len(set(high)) == 2:
        print("means", *(avg(v) for v in (base, fixed, new, gain)))
        groups = [np.where(names == name)[0] for name in sorted(set(names))]
        omit = [avg(gain, names != name) for name in set(names)
                if len(set(days[names != name])) == 2]
        print("omit", len(omit), min(omit), max(omit))
        rng = np.random.default_rng(528)
        draws = []
        for _ in range(999):
            shuffled = high.copy()
            for ix in groups:
                shuffled[ix] = np.roll(high[ix], rng.integers(len(ix)))
            draws.append(avg(base-loss(shuffled)))
        print("mixed rows", sum(len(ix) for ix in groups if len(set(high[ix])) == 2),
              "tail", sum(draws >= avg(gain)-1e-12), "95th", np.percentile(draws, 95))
    else:
        print("insufficient support")
    print("clip B A target B_ms A_ms target_ms dB lead_ms clipped guard gain_ms")
    for r, g in zip(rows, gain):
        print(*r, g)


if __name__ == "__main__":
    report(list(trials(*read(Path(sys.argv[1])))))
