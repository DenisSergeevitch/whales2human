"""T-202. Compare switching receivers with switching click sources."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import combinations, product
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bottom_pressure as bottom


def manifest(name):
    return {f: h for h, f in (line.split() for line in (HERE/name).read_text().splitlines())}


@dataclass
class Call:
    file: str
    row: int
    role: int
    marks: np.ndarray

    @property
    def key(self):
        return self.file, self.row


def may_inputs(root):
    calls, audio = defaultdict(list), {}
    for filename, digest in manifest("sensor-shape.sha256").items():
        path = root/filename
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(filename)
        name = path.stem
        if path.suffix == ".flac":
            data, rate = sf.read(path)
            if rate != 60000 or data.ndim != 1:
                raise ValueError(filename)
            audio[name] = data
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = np.array([round(v*60000) for v in r[4:] if v != ""])
            if len(t) == r[0] and np.all(np.diff(t) > 0) and r[1] in (0, 1):
                calls[name].append(Call(name, i+1, int(r[1]), t))
        print("input", name, "rows", sheet.nrows-1, "valid", len(calls[name]),
              "4+", sum(len(c.marks) >= 4 for c in calls[name]),
              "clicks", sum(len(c.marks) for c in calls[name]))
    return calls, audio


def links(calls, details):
    source = [c for k, seq in calls.items() if k.startswith("sw140a") for c in seq]
    other = [c for k, seq in calls.items() if k.startswith("sw140b") for c in seq]
    hits, degree = defaultdict(list), Counter()
    for a, b in product(source, other):
        if len(a.marks) >= 4 and len(a.marks) == len(b.marks):
            err = max(abs(np.diff(b.marks-a.marks)))
            if err <= 120:
                hits[a.file, b.file].append((a, b, err))
                degree.update([a.key, b.key])
    for key, pairs in hits.items():
        one = [(a, b, err) for a, b, err in pairs if degree[a.key] == degree[b.key] == 1]
        offsets = [int(b.marks[0]-a.marks[0]) for a, b, _ in one]
        print("timing", key, "candidates", len(pairs), "unique", len(one))
        if len(one) < 4:
            continue
        residuals = [x-median(offsets[:i]+offsets[i+1:]) for i, x in enumerate(offsets)]
        kept = [pair for pair, r in zip(one, residuals) if abs(r) <= 900]
        if details:
            for (a, b, error), residual in zip(one, residuals):
                print("link", a.file, b.file, a.row, b.row, a.role, b.role,
                      len(a.marks), int(error), float(residual))
        print("clock (-1,0,+1 s)", [sum(abs(r+s*60000) <= 900 for r in residuals)
                                     for s in (-1, 0, 1)], "roles",
              dict(Counter((a.role, b.role) for a, b, _ in kept)))
        yield key, kept


def pairings(group, blind):
    choices = []
    for i, j in combinations(range(len(group)), 2):
        a, b, _ = group[i]
        c, d, _ = group[j]
        if not blind and (a.role == b.role or c.role == d.role or a.role == c.role):
            continue
        choices.append((abs(a.marks[0]-c.marks[0]), a.row, c.row, i, j))
    used = set()
    for _, _, _, i, j in sorted(choices):
        if not used.intersection((i, j)):
            used.update((i, j))
            yield group[i], group[j]


def cut(data, t, rate):
    ms = rate//1000
    return data[t-20*ms:t+5*ms]


def measure(x, rate):
    ms = rate//1000
    if len(x) != 25*ms:
        raise ValueError("Incomplete audio window")
    noise = np.std(x[:15*ms])
    y = x[18*ms:22*ms+1]
    strength = abs(y-y.mean())
    center = 18*ms + int(strength.argmax())
    ratio = strength.max()/noise if noise else 0
    shapes = []
    for width in (3.5, 2):
        half = round(width*ms/2)
        z = x[center-half:center+half]
        power = abs(np.fft.rfft((z-z.mean())*np.hanning(len(z)), 4*ms))**2
        log = np.log(np.maximum(power[4:40], 1e-20))
        shapes.append(log-log.mean())
        if width == 3.5:
            clipped = max(abs(z)) >= .999
    return ratio, clipped, shapes


def metrics(values):
    """Two clicks by receivers by frequency. Return one R,C,X row per baseline."""
    def rms(x, y):
        return np.sqrt(np.mean((x-y)**2))
    a, b = values
    return np.array([[(rms(a[i], a[j])+rms(b[i], b[j]))/2,
                      (rms(a[i], b[i])+rms(a[j], b[j]))/2,
                      (rms(a[i], b[j])+rms(a[j], b[i]))/2]
                     for i, j in combinations(range(len(a)), 2)])


def compare(indices, rate, count, details, label, tight=True):
    full, strict, short = [], [], []
    for index, views in enumerate(indices, 1):
        count["indices"] += 1
        if views is None:
            count["near mark"] += 1
            continue
        measurements = [measure(x, rate) for x, _ in views]
        snr = min(v[0] for v in measurements)
        clip = any(v[1] for v in measurements)
        shifted = min(measure(y, rate)[0] for _, y in views)
        count["shift support"] += int(shifted >= 3)
        if details:
            print("index", label, index, "min peak/bg", round(float(snr), 2),
                  "clip", int(clip), "shift", round(float(shifted), 2))
        if snr < 3:
            count["weak"] += 1
            continue
        count["support"] += 1
        count["clipped"] += int(clip)
        spec = np.stack([m[2] for m in measurements]).reshape(2, -1, 2, 36)
        full.append(metrics(spec[:, :, 0]))
        short.append(metrics(spec[:, :, 1]))
        if tight and snr >= 5 and not clip:
            strict.append(full[-1])
    need = 2 if len(indices) == 3 else 1
    for variant, data in (("primary", full), ("strict", strict), ("short", short)):
        if len(data) >= need:
            scores = np.mean(data, axis=0)
            r, c, x = scores.mean(axis=0)
            if details:
                print("case", label, variant, len(data), "R C X R/C R/X",
                      *(f"{v:.6f}" for v in (r, c, x, r/c, r/x)))
            yield variant, scores


def describe(label, rows):
    if not rows:
        print(label, "no pairs")
        return
    r, c, x = np.array(rows).T
    rc, rx = r/c, r/x
    loo = [median(np.delete(rc, i)) for i in range(len(rc))] if len(rc) > 1 else []
    print(label, "n", len(rows), "wins", int(sum(r < c)), int(sum(r < x)),
          "median R/C R/X", f"{median(rc):.6f} {median(rx):.6f}",
          "drop one R/C", f"{min(loo):.6f} {max(loo):.6f}" if loo else "-")


def summarize(panels, north):
    for variant in ("primary", "strict", "short"):
        medians, pooled = [], []
        for label, panel in panels.items():
            entries = panel[variant]
            values = [scores.mean(axis=0) for scores in entries]
            describe(label+" "+variant, values)
            if variant == "primary" and north:
                for j, ij in enumerate(("12", "13", "23")):
                    describe(label+" "+ij, [v[j] for v in entries])
            if values:
                medians.append(median(r/c for r, c, _ in values))
                pooled.extend(values)
        if not north:
            describe("both "+variant, pooled)
        elif len(medians) == 2:
            print("equal dates", variant, "R/C", f"{np.mean(medians):.6f}")


def dominica(root, details):
    calls, audio = may_inputs(root)
    windows = list(links(calls, details))
    for blind in (False, True):
        panels = {}
        for (f, g), group in windows:
            label = ("blind" if blind else "roles")+" "+f+"/"+g
            panel = panels[label] = defaultdict(list)
            count = Counter()
            for left, right in pairings(group, blind):
                count["pairs"] += 1
                a, b, e = left
                c, d, h = right
                key = f"{label} {a.row}/{b.row} {c.row}/{d.row}"
                indices = []
                for i in range(3):
                    views = []
                    for q in (a, b, c, d):
                        mark = q.marks[i]
                        if any(u.row != q.row and min(abs(u.marks-mark)) <= 300
                               for u in calls[q.file]):
                            break
                        views.append([cut(audio[q.file], mark+s, 60000) for s in (0, 1800)])
                    indices.append(views if len(views) == 4 else None)
                for mode, scores in compare(indices, 60000, count, details, key, max(e, h) <= 60):
                    panel[mode].append(scores)
            print(label, dict(count))
        summarize(panels, False)


def norway(root, details):
    panels = {}
    hashes = manifest("bottom-pressure.sha256")
    for day, start in (("2023-12-19", 300), ("2023-12-21", 0)):
        path = root/(day+"--22-00-00.flac")
        channels = bottom.peaks(path, hashes[path.name], start)
        count = Counter()
        rows = bottom.issue(channels, day, count)
        print(day, "peaks", list(map(len, channels)), "issued", len(rows), dict(count))
        panel = panels[day] = defaultdict(list)
        count, used = Counter(), set()
        with sf.SoundFile(path) as stream:
            def view(channel, time):
                # Native 200 kHz samples. Detector times are in 50 kHz ticks.
                stream.seek(4*time-4000)
                data = stream.read(11000)[:, channel]
                return data[:5000], data[6000:]

            for row in rows:
                a, b = row.a.times, row.b.times
                keys = set(enumerate(a)) | set(enumerate(b))
                if used.intersection(keys):
                    count["reuse"] += 1
                    continue
                if min(abs(t-u) for t, u in zip(a, b)) <= 5*bottom.MS:
                    count["collision"] += 1
                    continue
                used.update(keys)
                key = f"{day} {row.aid}/{row.bid} {a} {b}"
                views = [view(i, t) for pulse in (a, b) for i, t in enumerate(pulse)]
                for mode, scores in compare([views], 200000, count, details, key):
                    panel[mode].append(scores)
        print(day, dict(count))
    summarize(panels, True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--north", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    (norway if args.north else dominica)(args.directory, args.details)
