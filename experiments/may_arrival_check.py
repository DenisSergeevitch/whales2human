"""Standalone recount from S04 XLS and FFmpeg, without importing the scorer.

Run as python3 -I experiments/may_arrival_check.py DIR [--rows].
"""
import hashlib
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
TICK = 2**64
S = 60000 * TICK  # exact representation of both XLS doubles and sample times
R = S // 100
BANDS = {"prior": (0, S), "future": (-S, 0), "delayed": (S // 5 + 1, S)}


def ticks(x):
    n, d = x.as_integer_ratio()
    assert S % d == 0
    return n * (S // d)


def sample(t):
    return round(Fraction(t, TICK))


@dataclass(frozen=True)
class Call:
    file: str
    line: int
    size: int
    role: int
    times: tuple

    @property
    def first(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]


def load(folder):
    paths, main = {}, set()
    for table in ("inputs", "may-audio", "sensor-shape"):
        for line in (HERE / (table + ".sha256")).read_text().splitlines():
            if table != "sensor-shape" and "  S04/" not in line:
                continue
            sha, name = line.split()
            path = folder / "S04" / Path(name).name
            if table == "sensor-shape" and path.suffix != ".xls":
                continue
            assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
            if table == "inputs":
                main.add(path.stem)
            if path.suffix == ".xls":
                paths[path.stem] = path
    assert len(main) == 27 and len(paths) == 30
    sheets = {}
    for f, path in sorted(paths.items()):
        page = xlrd.open_workbook(str(path)).sheet_by_index(0)
        roles = set(page.col_values(1, 1)) <= {0, 1}
        sheet = []
        for i in range(1, page.nrows):
            n, role, _, _, *times = page.row_values(i)
            t = tuple(sorted(ticks(v) for v in times if isinstance(v, float)))
            if t and n != "":
                sheet.append(Call(f, i + 1, int(n), int(role) if roles else -1, t))
        sheets[f] = sorted(sheet, key=lambda a: (a.first, a.line))
    return sheets, sorted(main)


def intervals(sheets, files, strict=False):
    rows = [r for f in (sheets if strict else files) for r in sheets[f]]
    flags = set()
    for a in rows:
        if a.role != 1:
            continue
        for b in rows:
            if a.file[:5] != b.file[:5] or a.file[:6] == b.file[:6]:
                continue
            if a.size != b.size or len(a.times) != len(b.times):
                continue
            offsets = [x - y for x, y in zip(a.times, b.times)]
            if all(abs(x - y) <= S // 500 for x, y in zip(offsets, offsets[1:])):
                flags.update([a, b])
    for f in files:
        rs = sheets[f]
        bad = {x for x in rs if x.size != len(x.times) or len(x.times) < 2}
        wear = [x for x in rs if x.role == 1]
        for i, w in enumerate(wear):
            t = w.end
            if w in bad or any(x in flags and x.first <= t <= x.end + 60*S for x in rs):
                continue
            if any(x.first <= t <= x.end + 7*S for x in bad):
                continue
            limit = max(x.end for x in rs if x.first <= t)
            for x in rs:
                if x.first > limit + 30*S:
                    break
                limit = max(limit, x.end)
            stop = min(limit, t + 60*S)
            target = wear[i+1] if i+1 < len(wear) and wear[i+1].first <= stop else None
            if target:
                stop = target.first
            for x in rs:
                if (x in bad or x in flags) and t < x.first <= stop:
                    stop, target = x.first, None
            if stop > t:
                assert target is None or stop > t + R
                yield w, stop - t, target


def matches(lags, band, pad):
    lo, hi = BANDS[band]
    return any(lo - pad <= d < hi + pad for d in lags)


def recount(pauses, others, band):
    # Tighten or widen the admissible lags. Recompute denominators separately.
    observed = Counter()
    expected = Counter()
    for a, dt, event in pauses:
        if not event:
            continue
        n, hits = Counter(), Counter()
        for b, length, target in pauses:
            if b.file[:6] != a.file[:6]:
                continue
            lags = [b.end + dt - x.first for x in others[b.file]]
            for side in (-1, 0, 1):
                if a != b and length + side*(R if target else 0) < dt - side*R:
                    continue
                n[side] += 1
                hit = matches(lags, band, 2*side*R)
                hits[side] += hit
                if a == b:
                    observed[side] += hit
        for side in (-1, 0, 1):
            expected[side] += min(1, Fraction(hits[side], n[-side]))
    o, e = observed, expected
    return o[0], float(e[0]), o[-1], o[1], float(o[-1]-e[1]), float(o[1]-e[-1])


def picks(series):
    k = int(series.argmax())
    rival = series.copy()
    rival[max(0, k-120):k+121] = -1
    j = int(rival.argmax())
    return [(x-585, float(series[x])) for x in (k, j)]


def energy(raw, i):
    v = raw[i-600:i+601].astype(np.int64)
    return np.convolve(v*v, np.ones(31, dtype=np.int64), "valid")


def measure(folder, sheet):
    if not sheet or sheet[0].role < 0:
        return
    path = folder / "S04" / (sheet[0].file + ".flac")
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                                   "-f", "s16le", "-"])
    x = np.frombuffer(pcm, dtype="<i2")
    marks = [sample(t) for c in sheet for t in c.times]
    for c in sheet:
        if len(c.times) < 3:
            continue
        a, b, d = map(sample, c.times[:3])
        if a < 2400 or max(a+1800, d) + 600 >= len(x):
            continue
        if any(sum(abs(m-i) <= 1200 for m in marks) != 1 for i in (a, b, d)):
            continue
        u, v, w = (energy(x, i) for i in (a, b, d))
        if min(u.max(), v.max(), w.max()) == 0:
            continue
        later = np.minimum(v/v.max(), w/w.max())
        chosen = picks(np.minimum(u/u.max(), later))
        decoys = [float(np.minimum(energy(x, a+j)/u.max(), later).max())
                  for j in (-1800, 1800)]
        yield c, chosen, decoys


def classes(d):
    return ((d > 0) - (d < 0), 0 <= d < S, S//5 < d < S)


def challenge(day, pairs, audio, floor):
    selected = {c: [k for k, s in p if s > floor] for c, p, _ in audio}
    passed = sum(s > floor for _, _, controls in audio for s in controls)
    print(day, "eligible/best/rival/decoy", len(audio), sum(bool(v) for v in selected.values()),
          sum(len(v) > 1 for v in selected.values()), passed, "of", 2*len(audio))
    scores = {c: p for c, p, _ in audio}
    counts, examples = Counter(), []
    for other, wearer in pairs:
        offsets = [selected.get(c, []) for c in (other, wearer)]
        trial = [sample(wearer.first) + b - sample(other.first) - a for a, b in product(*offsets)]
        if "--rows" in sys.argv:
            print(wearer.file, other.line, wearer.line, offsets, trial)
            if len(trial) > 1:
                for c in (other, wearer):
                    print("  first sample, offsets and scores", sample(c.first), scores[c])
        if len(trial) < 2:
            counts["insufficient"] += 1
            continue
        counts["challenged"] += 1
        ref = classes(wearer.first - other.first)
        tests = [classes(t*TICK) for t in trial]
        for j, name in enumerate(("sign", "prior", "delayed")):
            counts[name+"_changed"] += any(x[j] != ref[j] for x in tests)
            counts[name+"_disagree"] += any(x[j] != tests[0][j] for x in tests)
        examples.append((max(trial)-min(trial), wearer.file, other.line, wearer.line, trial))
    print(day, dict(counts))
    if examples:
        print(day, "widest span in samples", max(examples))


def test():
    assert sample(3*TICK//2) == sample(5*TICK//2) == 2
    assert matches([0], "prior", 0) and not matches([S], "prior", 0)
    assert matches([-S], "future", 0) and not matches([0], "future", 0)
    assert not matches([S//5], "delayed", 0)
    assert matches([2*R], "prior", -2*R) and not matches([S-2*R], "prior", -2*R)
    y = np.zeros(1171)
    y[[0, 120, 121]] = 1
    assert picks(y) == [(-585, 1), (-464, 1)]
    assert set(energy(np.ones(1201), 600)) == {31}


def main(folder):
    test()
    sheets, files = load(folder)
    others = {f: [r for r in sheets[f] if r.role == 0] for f in files}
    groups = {"sw140": [], "sw143": []}
    for strict in (False, True):
        iv = list(intervals(sheets, files, strict))
        gate = recount(iv, others, "prior")
        assert (len(iv), sum(bool(x[2]) for x in iv), gate[0]) == (
            (244, 234, 51) if strict else (258, 248, 53))
        if not strict:
            assert round(gate[1], 2) == 28.14 and recount(iv, others, "future")[0] == 41
        for day in groups:
            rows = [p for p in iv if p[0].file.startswith(day)]
            print("extra views", strict, day, "O, E, O_min, O_max, excess_min, excess_max")
            for band in BANDS:
                print(band, recount(rows, others, band))
            if not strict:
                for w, dt, target in rows:
                    cues = [c for c in others[w.file] if 0 <= w.end + dt - c.first < S]
                    if target and cues:
                        groups[day].append((cues[-1], target))
                    if target and "--rows" in sys.argv:
                        for c in others[w.file]:
                            d = target.first - c.first
                            if any(abs(d-edge) <= 2*R for edge in (0, S//5, S)):
                                print("near edge", w.file, c.line, target.line, d/S)
    for day, pairs in groups.items():
        audio = [result for f in files if f.startswith(day) for result in measure(folder, sheets[f])]
        if day == "sw140":
            controls = sorted(s for _, _, ds in audio for s in ds)
            assert len(controls) >= 40
            floor = max(.05, controls[(95*len(controls)-1)//100])
            print("floor", floor)
        challenge(day, pairs, audio, floor)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
