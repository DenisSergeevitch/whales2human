"""T03, #283. Two templates per competing row, then reveal the next mark."""
import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfiltfilt

FS = 60000
MS = FS // 1000
NS = 10**6
FILTER = butter(4, [2000, 20000], fs=FS, btype="bandpass", output="sos")
LEVELS = (.60, .70, .80)


def input_map(root, manifest):
    for line in Path(__file__).with_name(manifest).read_text().splitlines():
        digest, name = line.split()
        if name.startswith("S04/"):
            yield root / name, digest


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input mismatch {path.name}")
    return str(path)


def sheets(root):
    # #242. Preserve every mark through the decision in the exact sheet.
    for f, digest in input_map(root, "inputs.sha256"):
        sh = xlrd.open_workbook(checked(f, digest)).sheet_by_index(0)
        if f.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        if any(v not in (0, 1) for v in sh.col_values(1)[1:]):
            continue
        rows = {}
        for r in range(1, sh.nrows):
            row = sh.row_values(r)
            times = [round(Decimal(str(t))*10**9) for t in row[4:] if t != ""]
            rows[r+1] = int(row[1]), times
        yield f, rows


def eligible(rows):
    events = [(t, r, i) for r, (_, seq) in rows.items() for i, t in enumerate(seq)]
    for b, (role, times) in rows.items():
        for i in range(2, len(times)):
            first, left, right = times[i-2:i+1]
            p, g = left-first, right-left
            if min(p, g) < 30*NS or max(p, g) > 300*NS or 5*max(p, g) > 6*min(p, g):
                continue
            others = [(t, r, j) for t, r, j in events if r != b and left <= t <= right]
            if len(others) != 1:
                continue
            t, a, j = others[0]
            if not j or rows[a][0] == role or min(t-left, right-t) <= 2*NS:
                continue
            prev = rows[a][1][j-1]
            if prev < left and 30*NS <= t-prev <= 300*NS:
                yield b, i+1, a, j+1
                break


def scan(x, times, start):
    # Neither the next mark nor the outcome comes into this function.
    lo, hi = start+15*MS, start+600*MS
    if hi+MS >= len(x) or min(times) < 2*MS or max(times)+2*MS >= len(x):
        return {level: None for level in LEVELS}
    centers = [t-MS+np.argmax(np.abs(x[t-MS:t+MS+1])) for t in times]
    floor = .2*np.median(np.abs(x[centers]))
    w = x[lo-MS:hi+MS+1]
    energy = np.sqrt(np.convolve(w*w, np.ones(2*MS+1), mode="valid"))
    score = np.ones(len(energy))
    for i in centers:
        ref = x[i-MS:i+MS+1]
        scale = np.linalg.norm(ref)*energy
        raw = np.abs(np.correlate(w, ref, mode="valid"))
        score = np.minimum(score, np.divide(raw, scale, where=scale > 0, out=np.zeros_like(raw)))
    valid = np.flatnonzero((score >= min(LEVELS)) & (np.abs(x[lo:hi+1]) >= floor))
    # Greedy suppression runs in decreasing score order. Lower peaks never
    # affect a higher threshold, so the three decisions share a single pass.
    peaks = []
    for index in valid[np.argsort(-score[valid], kind="stable")]:
        if all(abs(index-q) >= 15*MS for q in peaks):
            peaks.append(int(index))
    return {v: sorted(i+15*MS for i in peaks if score[i] >= v) for v in LEVELS}


def close(t, seq):
    return any(abs(t-p) <= 2*MS for p in seq)


def encode(peaks):
    if peaks is None:
        return "X"
    return ",".join(map(str, peaks)) or "NA"


def recount(root):
    audios = dict(input_map(root, "may-audio.sha256"))
    counts = {v: defaultdict(Counter) for v in LEVELS}
    for f, rows in sheets(root):
        jobs = list(eligible(rows))
        if not jobs:
            continue
        path = f.with_suffix(".flac")
        wave, rate = sf.read(checked(path, audios[path]))
        if rate != FS or wave.ndim != 1:
            raise ValueError(f"Expected mono 60 kHz {f.stem}")
        x = sosfiltfilt(FILTER, wave)
        ticks = {r: [round(Decimal(t)*FS/10**9) for t in seq] for r, (_, seq) in rows.items()}
        for b, k, a, j in jobs:
            bt, at = ticks[b][k-2:k], ticks[a][j-2:j]
            anchor = bt[-1]
            found = [scan(x, pair, anchor+shift) for shift in (0, 2*FS) for pair in (bt, at)]
            later = ticks[b][k:k+1]
            delay = later[0]-anchor if later else None
            clean = all(not close(t, seq) for owner, used in ((b, bt+later), (a, at))
                        for t in used for r, seq in ticks.items() if r != owner)
            others = [t-anchor for r, seq in ticks.items() if r != b for t in seq]
            key = f.stem, b, k, a, j
            print(*key, delay if later else "NA", *(encode(z[.70]) for z in found),
                  int(clean), sep="\t")
            for v in LEVELS:
                c = counts[v][f.stem]
                c["rows"] += 1
                c["clean"] += clean
                pb, pa, sb, sa = [z[v] for z in found]
                if pb is None or pa is None:
                    c["incomplete"] += 1
                    continue
                if not later:
                    c["end"] += 1
                    c["Bcandidate"] += bool(pb)
                    c["common"] += any(close(p, pa) for p in pb)
                    free = [p for p in pb if not close(p, pa) and not close(p, others)]
                    c["unassigned"] += bool(free)
                    if free and v == .70:
                        print("free and nearest other (samples)", *key,
                              [(p, min(others, key=lambda t: abs(t-p))) for p in free],
                              file=sys.stderr)
                    continue
                if not 15*MS <= delay <= 600*MS:
                    c["outside"] += 1
                    continue
                c["positive"] += 1
                hit = close(delay, pb), close(delay, pa)
                c[{(True, False): "B", (False, True): "A",
                   (True, True): "both", (False, False): "neither"}[hit]] += 1
                if sb is not None and sa is not None:
                    c["paired"] += 1
                    c["shiftB"] += close(delay, sb)
                    c["shiftA"] += close(delay, sa)
                else:
                    c["shiftMissing"] += 1
    return counts


def report(counts):
    keys = "rows clean incomplete outside positive B A both neither paired shiftB shiftA shiftMissing end Bcandidate common unassigned".split()
    print("level set", *keys, file=sys.stderr)
    for v, items in counts.items():
        for day in ("sw140", "sw143"):
            subset = {s: c for s, c in items.items() if s.startswith(day)}
            total = sum(subset.values(), Counter())
            for s, c in [(day, total), *subset.items()]:
                print(v, s, *(c[t] for t in keys), file=sys.stderr)
            if len(subset) > 1:
                for s, c in subset.items():
                    rest = total-c
                    print(v, "omit-"+s, *(rest[t] for t in keys), file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    report(recount(parser.parse_args().root))
