"""Independent #283 recount. Print first-eligible decisions and .70 peaks in samples."""

import hashlib
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfiltfilt

FS = 60_000
MS = 60
NS = 1_000_000


def checked_files(root):
    paths = {}
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            pin, rel = line.split()
            if rel.startswith("S04/"):
                paths[root / rel] = pin
    for f in sorted(paths):
        if f.suffix == ".xls":
            if hashlib.sha256(f.read_bytes()).hexdigest() != paths[f]:
                raise ValueError(f.name)
            yield f, paths[f.with_suffix(".flac")]


def decisions(sheet):
    """Select the first k in each series by scanning all other marks on the sheet."""
    if sheet.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
        return
    table = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    role = dict(enumerate(table.col_values(1, 1), 2))
    if any(r not in (0, 1) for r in role.values()):
        return
    times = {r: [round(Decimal(str(t)) * 10**9) for t in table.row_values(r-1, 4)
                 if t != ""] for r in role}
    marks = [(t, r, i) for r in role for i, t in enumerate(times[r])]
    for b, ts in times.items():
        for i in range(2, len(ts)):
            x, l, r = ts[i-2:i+1]
            p, g = sorted((l-x, r-l))
            if p < 30*NS or g > 300*NS or 5*g > 6*p:
                continue
            inside = [(a, j) for t, a, j in marks if a != b and l <= t <= r]
            if len(inside) != 1:
                continue
            a, j = inside[0]
            if role[a] == role[b] or not j:
                continue
            s, t = times[a][j-1:j+1]
            if min(r-t, t-l) <= 2*NS or s >= l or not 30*NS <= t-s <= 300*NS:
                continue
            yield b, i+1, a, j+1, times
            break


def find(audio, pair, start):
    """Use explicit sliding windows and dot products, screening center amplitudes first."""
    lo = start + 15*MS
    hi = start + 600*MS
    if lo-MS < 0 or hi+MS >= len(audio):
        return "X"
    refs, heights = [], []
    for t in pair:
        if t-MS < 0 or t+MS >= len(audio):
            return "X"
        c = t-MS + np.abs(audio[t-MS:t+MS+1]).argmax()
        if c-MS < 0 or c+MS >= len(audio):
            return "X"
        v = audio[c-MS:c+MS+1]
        refs.append(v/(np.linalg.norm(v) or 1.))
        heights.append(abs(audio[c]))
    floor = sum(heights)/10
    ix = np.flatnonzero(np.abs(audio[lo:hi+1]) >= floor)
    windows = np.lib.stride_tricks.sliding_window_view(audio[lo-MS:hi+MS+1], 2*MS+1)[ix]
    norm = np.linalg.norm(windows, axis=1)
    norm[norm == 0] = 1.
    similarity = np.abs(np.einsum("ij,kj->ik", windows, refs)) / norm[:, None]
    score = similarity.min(axis=1)
    hits = []
    for idx in sorted(np.flatnonzero(score >= .70), key=lambda k: -score[k]):
        t = int(lo + ix[idx] - start)
        if all(abs(t-q) >= 15*MS for q in hits):
            hits.append(t)
    return ",".join(str(t) for t in sorted(hits)) or "NA"


def main(root):
    sos = butter(4, (2000, 20000), "bandpass", fs=FS, output="sos")
    for sheet, pin in checked_files(root):
        tasks = list(decisions(sheet))
        if not tasks:
            continue
        f = sheet.with_suffix(".flac")
        if hashlib.sha256(f.read_bytes()).hexdigest() != pin:
            raise ValueError(f.name)
        clip, rate = sf.read(f)
        if clip.ndim != 1 or rate != FS:
            raise ValueError(f.name)
        audio = sosfiltfilt(sos, clip)
        for b, k, a, j, times in tasks:
            ticks = {r: [round(Decimal(t)*FS / 10**9) for t in seq]
                     for r, seq in times.items()}
            bt, at = ticks[b][k-2:k], ticks[a][j-2:j]
            peaks = [find(audio, pair, bt[-1]+shift)
                     for shift in (0, 2*FS) for pair in (bt, at)]
            nxt = ticks[b][k:k+1]
            delay = nxt[0] - bt[-1] if nxt else "NA"
            clean = all(abs(t-u) > 2*MS for owner, subset in ((b, bt+nxt), (a, at))
                        for t in subset for r in ticks if r != owner for u in ticks[r])
            print(sheet.stem, b, k, a, j, delay, *peaks, int(clean), sep="\t")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
