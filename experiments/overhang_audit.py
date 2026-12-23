"""T-533. Check the printed forecast ledger against the archives and stress-test gains."""
import csv
import hashlib
import sys
from collections import defaultdict
from itertools import groupby
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfiltfilt


def checked(root, key):
    path = root / key
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASH[key]:
            raise ValueError(key)
    return path


def contrasts(clip, probes):
    """Diagnostic only. At each mark compare RMS with the louder of two nearby windows."""
    band = butter(4, [2000, 20000], fs=60000, btype="bandpass", output="sos")
    hits, clipped = [], []
    with sf.SoundFile(clip) as src:
        if src.samplerate != 60000 or src.channels != 1:
            raise ValueError(clip.name)
        # 100 ms on either side keeps filter transients far from all three windows.
        for time in np.ravel(probes):
            src.seek(round(time * 60000)-6000)
            audio = src.read(12000)
            assert len(audio) == 12000
            wave = sosfiltfilt(band, audio)
            left, mark, right = (np.mean(wave[k-120:k+121]**2) for k in (4500, 6000, 7500))
            hits.append(mark > 4*max(left, right))
            clipped.append(max(abs(audio[5880:6121])) >= .999)
    return np.reshape(hits, (-1, 3)), np.reshape(clipped, (-1, 3))


def check_rows(root, keys, values):
    table = defaultdict(dict)
    wanted = {key[0] for key in keys}
    with checked(root, "retag.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["REC"] not in wanted:
                continue
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{j}"]) for j in range(1, min(41, n))]
            times = np.cumsum([float(r["TsTo"])] + gaps)
            ipi = [float(r[f"IPI{j}"] or 0) for j in range(1, min(41, n+1))]
            valid = [x for x in ipi if 0 < x < 65535]
            table[r["REC"]][i] = int(r["Whale"]) == 1, times, np.median(valid) if len(valid) >= 3 else np.nan
    complete, different, grid, same_pattern, strong, clipped = [], [], [], [], [], []
    n_audio = 0
    disjoint = []
    for rec, ids in groupby(range(len(keys)), key=lambda i: keys[i][0]):
        may = "_Coda_" in rec
        records = table[rec]
        if may:
            path = checked(root, f"S04/{rec}.xls")
            sh = xlrd.open_workbook(path).sheet_by_index(0)
            for i in range(1, sh.nrows):
                size, focal, _, ipi, *arrivals = sh.row_values(i)
                times = np.array([t for t in arrivals if t != ""])
                assert len(times) == size and np.all(np.diff(times) > 0)
                records[i+1] = bool(focal), times, float(ipi)
        probes, rows = [], list(ids)
        # Greedy, by onset rather than row. A return may itself be the next anchor.
        used = set()
        for j in sorted(rows, key=lambda i: records[keys[i][1]][1][0]):
            _, b, a, q = keys[j]
            if not used.intersection((b, a, q)):
                disjoint.append(j)
                used.update((b, a, q))
        for j in rows:
            _, b, a, q = keys[j]
            fb, bt, ib = records[b]
            fa, at, ia = records[a]
            fq, qt, iq = records[q]
            assert fb and not fa and fq and np.any((at > bt[0]) & (at < bt[-1]))
            assert qt[0] == min(t[0] for flag, t, _ in records.values() if flag and t[0] > bt[0])
            last = max(t for t in at if t <= bt[-1]+1)
            np.testing.assert_allclose([max(0, last-bt[-1]), qt[0]-bt[-1]], values[j, :2],
                                       rtol=0, atol=1e-7)
            probes.append([bt[-1], last, qt[0]])
            if last == at[-1]:
                complete.append(j)
            if any(len(at) == len(t) and max(abs(np.diff(at)-np.diff(t))) <= .002 for t in (bt, qt)):
                same_pattern.append(j)
                continue
            if abs(ib-iq) <= .10000001 and min(abs(ia-ib), abs(ia-iq)) > .10000001:
                different.append(j)
            # T-403. A median can lie halfway between 1/120 ms ticks.
            u, v, w = np.rint(np.array([ib, ia, iq]) * (100 if may else 240))
            limit = 10 if may else 24
            if abs(u-w) <= limit and min(abs(v-u), abs(v-w)) > limit:
                grid.append(j)
            if rec == "sw140b_Coda_25" and b == 41:
                check_reference(root, rec, records, (b, a, q))
        if may:
            n_audio += 1
            hits, peaks = contrasts(checked(root, f"S04/{rec}.flac"), probes)
            print("clip", rec, len(rows), "B A return", *hits.sum(axis=0),
                  "triples", hits.all(axis=1).sum(), "near full scale", peaks.any(axis=1).sum())
            strong.extend(np.array(rows)[hits.all(axis=1)])
            clipped.extend(np.array(rows)[peaks.any(axis=1)])
    print("verified", len(keys), "audio files", n_audio, "same pattern", len(same_pattern))
    return {"disjoint": disjoint, "lead250ms": np.flatnonzero(values[:, 1] >= 1.25),
            "complete": complete, "IPI": different, "grid": grid, "pulses": strong,
            "pulses_below_limit": sorted(set(strong)-set(clipped))}


def check_reference(root, rec, records, indices):
    """Largest later saving. Compare other labelled launch sheets on this tag."""
    reference = []
    for key in sorted(HASH):
        if key.startswith("S04/sw140b_") and key.endswith(".xls") and rec not in key:
            sh = xlrd.open_workbook(checked(root, key)).sheet_by_index(0)
            if set(sh.col_values(1)[1:]) <= {0, 1}:
                reference.extend(sh.cell_value(i, 3) for i in range(1, sh.nrows) if sh.cell_value(i, 1))
    print("other focal rows", len(reference), "range", min(reference), max(reference),
          "median", np.median(reference))
    with sf.SoundFile(checked(root, f"S04/{rec}.flac")) as src:
        for i in indices:
            _, t, ipi = records[i]
            peaks = []
            for time in t:
                src.seek(round(time*src.samplerate)-120)
                peaks.append(max(abs(src.read(241))))
            print(rec, i, "IPI", ipi, "near full scale", sum(p >= .999 for p in peaks), "of", len(t))


def summarize(keys, values, screens):
    rec = np.array([k[0] for k in keys])
    day = np.array([r[2:5] for r in rec])
    x, y, own, base, reset, gain = values.T
    expected = x - (reset-base)
    bounded = np.clip(base+x-np.clip(expected, 0, 1), 1, 10)
    delta = (y-np.clip(base, 1, 10))**2-(y-bounded)**2
    later = np.isin(day, ("103", "140", "143"))
    for panel, use in (("dev", ~later), ("later", later)):
        def mean(v, subset=use):
            return np.mean([v[subset & (day == d)].mean() for d in np.unique(day[subset])])

        fixed = [mean(gain, use & (day != d)) for d in np.unique(day[use])]
        print(panel, "omit day without refit", min(fixed), max(fixed))
        print(panel, "pooled", gain[use].mean(), "MAE", *(mean(abs(y-t)) for t in (own, base, reset)))
        print(panel, "bounded", mean(delta), "Y after X positive / zero",
              y[use & (x > 0)].mean(), y[use & (x == 0)].mean())
        for d in np.unique(day[use]):
            m = day == d
            print("date", d, m.sum(), "expected below / above", (expected[m]<0).sum(), (expected[m]>1).sum(),
                  "bounded", delta[m].mean(), "omit one range",
                  *[f((gain[m].sum()-gain[m])/(m.sum()-1)) for f in (min, max)])
        for label, ids in screens.items():
            m = use & np.isin(np.arange(len(y)), ids)
            if m.any():
                print(panel, label, m.sum(), "gain", mean(gain, m), "bounded", mean(delta, m),
                      "against B alone", mean((y-own)**2-(y-reset)**2, m),
                      "by date", [(d.item(), int(sum(m & (day == d))), round(float(gain[m & (day == d)].mean()), 6))
                                  for d in np.unique(day[m])])
        for subset in (rec, np.arange(len(y))):
            results = [mean(gain, use & (subset != s)) for s in np.unique(subset[use])]
            print(panel, "omit", "excerpt" if subset is rec else "one", min(results), max(results))


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    HASH = {k: h for name in ("inputs.sha256", "may-audio.sha256")
            for line in (folder/name).read_text().splitlines() for h, k in [line.split()]}
    data, movement = {}, set()
    for line in Path(sys.argv[2]).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith(("case dev ", "case later ", "case motion ")):
            _, _, rec, b, a, q, *v = line.split()
            key = (rec, int(b), int(a), int(q))
            if line.startswith("case motion "):
                movement.add(key)
                continue
            assert key not in data
            data[key] = list(map(float, v))
    keys = sorted(data)
    assert len(keys) == 401, "Need the complete --later --cases output"
    values = np.array([data[k] for k in keys])
    screens = check_rows(Path(sys.argv[1]), keys, values)
    screens["motion_subset"] = [i for i, key in enumerate(keys) if key in movement]
    summarize(keys, values, screens)
