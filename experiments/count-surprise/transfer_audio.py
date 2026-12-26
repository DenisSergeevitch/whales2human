"""T-1741 post hoc checks on the two 2018 dates. No S19A input needed."""
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transfer_check import examples, predict, sound


def support(wave, seconds, shift):
    center = round(60000*seconds)+shift
    if not 1200 <= center < len(wave)-60:
        return False, False
    peak = np.max(abs(wave[center-60:center+61]))
    noise = np.sqrt(np.mean(wave[center-1200:center-300]**2))
    return peak > 0 and peak >= 5*noise, peak >= .99


def recount(ids, truth, counts, probs):
    """Check all placements by summing changes to the all-zero loss."""
    sizes = Counter(key[0] for key in ids)
    weights = np.array([1/(len(sizes)*sizes[key[0]]) for key in ids])
    baseline, full = probs.T
    penalty = 2*weights*(full-baseline)
    start = weights @ (baseline**2-full**2)
    observed = start + penalty @ truth
    strata = defaultdict(list)
    for i, (_, rec, *_) in enumerate(ids):
        strata[rec, counts[i]].append(i)
    choices = [[sum(penalty[j] for j in indices)
                for indices in combinations(rows, int(sum(truth[rows])))]
               for rows in strata.values()]
    values = np.array([start+sum(v) for v in product(*choices)])
    print("placements", np.sum(values >= observed-1e-12), len(values), values.min(), values.max())


def main(s01, sensors, folder):
    _, _, changes, x = zip(*examples(s01, sensors))
    train = np.delete(np.array(x, dtype=float), np.s_[7:11], axis=1)
    ids, repeats, rows = zip(*sound(folder))
    test, y = np.array(rows, dtype=float), np.array(repeats)
    probs = np.column_stack([predict(train[:, :n], 1-np.array(changes), test[:, :n])
                             for n in (-1, None)])
    pins = Path(__file__).parents[1] / "may-audio.sha256"
    hashes = {Path(f).stem: h for h, f in map(str.split, pins.read_text().splitlines())}
    clean, supported, counts = [], [], []
    dates = np.array([key[0] for key in ids])
    for rec in sorted({key[1] for key in ids}):
        f = folder/(rec+".flac")
        if hashlib.sha256(f.read_bytes()).hexdigest() != hashes[rec]:
            raise ValueError(f.name)
    waveforms, sheets = {}, {}
    for _, rec, b, a, r in ids:
        if rec not in waveforms:
            wave, rate = sf.read(folder/(rec+".flac"))
            assert rate == 60000 and wave.ndim == 1
            waveforms[rec] = wave
            sheets[rec] = xlrd.open_workbook(str(folder/(rec+".xls"))).sheet_by_index(0)
        first, cue, target = [sheets[rec].row_values(i-1) for i in (b, a, r)]
        counts.append(int(first[0]))
        gaps = [round(row[5]*1e7)-round(row[4]*1e7) for row in (first, cue)]
        clean.append(min(gaps) >= 300000)
        times = first[4:6]+cue[4:6]+target[4:5]
        supported.append([[support(waveforms[rec], t, shift) for t in times]
                          for shift in (0, 1800)])
        if not clean[-1] or not all(v[0] for v in supported[-1][0]):
            print("excluded", rec, a, "opening ms", np.array(gaps)/10000,
                  "supported", sum(v[0] for v in supported[-1][0]))
    recount(ids, y, counts, probs)
    flags = np.asarray(supported)
    for i in (0, 1):
        print("shift", i*30, "supported marks", flags[:, i, :, 0].sum(),
              "near limit", flags[:, i, :, 1].sum(), "complete", flags[:, i, :, 0].all(axis=1).sum())
    passed = flags[:, 0, :, 0].all(axis=1)
    for label, keep in [("30ms", clean), ("wave", passed), ("both", passed & clean)]:
        losses = []
        for date in sorted(set(dates)):
            mask = (dates == date) & keep
            if mask.any():
                loss = ((probs[mask]-y[mask, None])**2).mean(axis=0)
                print(label, date, int(y[mask].sum()), int(mask.sum()), *loss)
                losses.append(loss)
        if losses:
            print(label, "gain", np.mean([b-a for b, a in losses]))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
