"""T-1741. Keep both forecasts fixed and vary the acoustic baseline."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from transfer_check import examples, predict, sound


def require(condition, message):
    if not condition:
        raise ValueError(message)


def forecast(root):
    _, _, changes, features = zip(*examples(root / "S01/sperm-whale-dialogues.csv", root / "S06"))
    require(len(changes) == 116 and sum(changes) == 16, "Training inventory")
    train = np.delete(np.array(features, dtype=float), np.s_[7:11], axis=1)
    ids, repeats, test = zip(*sound(root / "S04"))
    test = np.array(test, dtype=float)
    probs = np.column_stack([predict(train[:, :n], 1-np.array(changes), test[:, :n])
                             for n in (-1, None)])
    require(len(set(ids)) == len(ids) == 42 and np.isfinite(probs).all(), "May inventory")
    return ids, np.array(repeats), probs


def screen(x, j):
    """Raw, centered, near-limit, and background mean-square share above .99."""
    if not 1200 <= j < len(x)-60:
        return False, False, False, False
    bg = x[j-1200:j-300]
    window = x[j-60:j+61]
    c = bg.mean()
    peak = np.max(abs(window))
    centered = np.max(abs(window-c))
    power = np.mean(bg**2)
    return (peak > 0 and peak >= 5*np.sqrt(power),
            centered > 0 and centered >= 5*np.sqrt(np.mean((bg-c)**2)),
            peak >= .99, c*c > .99*power)


def positions(sheet, rows):
    times = []
    gaps = []
    for row, size in zip(rows, (2, 2, 1), strict=True):
        cells = sheet.row_values(row-1, 4, 4+size)
        require(len(cells) == size and all(type(t) is float and np.isfinite(t) for t in cells),
                "Missing original time")
        times.extend(round(t*60000) for t in cells)
        if size == 2:
            gaps.append(round(cells[1]*1e7)-round(cells[0]*1e7))
    return times, min(gaps) >= 300000


def shifted(wave, centers):
    flags = np.empty((3, len(centers), 4), dtype=bool)
    covered = np.empty(3, dtype=int)
    for k, delta in enumerate((0, 1800, -1800)):
        covered[k] = sum(1200 <= j+delta < len(wave)-60 for j in centers)
        flags[k] = [screen(wave, j+delta) for j in centers]
    return flags, covered


def measure(folder, ids):
    pins = {Path(f).stem: h for h, f in map(str.split, (HERE.parent/"may-audio.sha256").read_text().splitlines())}
    recordings = sorted({key[1] for key in ids})
    require(len(recordings) == 9, "Scoring clips")
    flags = np.empty((len(ids), 3, 5, 4), dtype=bool)
    gap = np.empty(len(ids), dtype=bool)
    uses = Counter()
    covered = np.zeros(3, dtype=int)
    for rec in recordings:
        path = folder / (rec+".flac")
        require(sha256(path.read_bytes()).hexdigest() == pins[rec], rec)
        wave, rate = sf.read(path, dtype="float64")
        require(rate == 60000 and wave.ndim == 1 and np.isfinite(wave).all(), "Audio format")
        sheet = xlrd.open_workbook(str(folder / (rec+".xls"))).sheet_by_index(0)
        for i, (_, name, *rows) in enumerate(ids):
            if name != rec:
                continue
            centers, gap[i] = positions(sheet, rows)
            uses.update((rec, j) for j in centers)
            flags[i], coverage = shifted(wave, centers)
            covered += coverage
    return flags, gap, uses, covered


def results(dates, y, probs, keep):
    summary = []
    for date in ("2018-05-20", "2018-05-23"):
        mask = (dates == date) & keep
        if not mask.any():
            return None
        loss = ((probs[mask]-y[mask, None])**2).mean(axis=0)
        summary.append((int(mask.sum()), int(y[mask].sum()), *loss))
    return summary, np.mean([a-b for _, _, a, b in summary])


def limits(gains, k):
    """Extrema over every way of retaining k turns on a single date."""
    require(0 < k <= len(gains), "No comparison")
    ordered = np.sort(gains)
    return np.array([ordered[:k].mean(), ordered[-k:].mean()])


def main(root, details=False):
    ids, y, probs = forecast(root)
    dates, recordings = (np.array([key[i] for key in ids]) for i in (0, 1))
    flags, gap, uses, covered = measure(root/"S04", ids)
    raw, near = flags[:, :, :, 0], flags[:, :, :, 2]
    require((raw[:, 0].sum(), raw[:, 1].sum(), near[:, 0].sum()) == (170, 0, 81), "Raw counts")
    complete = flags[:, 0, :, :2].all(axis=1)
    before, after = complete.T
    all_turns = np.ones(len(ids), bool)

    def score(mask):
        return results(dates, y, probs, mask)

    for mask, counts, expected in [(all_turns, [19, 23], .014950),
                                    (before, [2, 18], -.002640),
                                    (before & gap, None, -.000054)]:
        reference = score(mask)
        require(reference is not None, "Original date missing")
        rows, gain = reference
        require(f"{gain:.6f}" == f"{expected:.6f}", "Parent gain")
        if counts:
            require([r[0] for r in rows] == counts, "Parent subset")
        else:
            require(mask.sum() == 19, "Both guards")
        if mask is all_turns:
            require([r[1] for r in rows] == [13, 18], "Parent repeats")

    print("Appearances / distinct / near-limit", 5*len(ids), len(uses), near[:, 0].sum())
    if details:
        for (recording, sample), count in sorted(uses.items()):
            if count > 1:
                print("reused", recording, sample, count)
        for key, truth, p, clean, bits in zip(ids, y, probs, gap, flags):
            print("case", *key, truth, *p, int(clean),
                  *("".join("1" if z else "0" for z in col) for frame in bits for col in frame[:, :2].T))
    for k, ms in enumerate((0, 30, -30)):
        a, b = flags[:, k, :, :2].transpose(2, 0, 1)
        print(ms, "ms covered", covered[k], "marks raw/centered", a.sum(), b.sum(), "complete", a.all(1).sum(), b.all(1).sum(),
              "near-limit", near[:, k].sum())
    added = ~raw[:, 0] & flags[:, 0, :, 1]
    print("Positions added/lost, added with large mean", added.sum(),
          (raw[:, 0] & ~flags[:, 0, :, 1]).sum(), (added & flags[:, 0, :, 3]).sum())
    print("Turns added/lost", (~before & after).sum(), (before & ~after).sum())

    def by_date(rows, prefix):
        for date, (count, repeats, a, b) in zip((20, 23), rows, strict=True):
            print(prefix, date, "N", count, "repeats", repeats,
                  f"separate {a:.9f} mismatch {b:.9f} gain {a-b:+.9f}")

    for label, selected in [("all", all_turns), ("raw", before), ("centered", after)]:
        for limit in (False, True):
            mask = selected & gap if limit else selected
            print(label, "30ms gap" if limit else "no gap minimum")
            total = score(mask)
            if total is None:
                print("unavailable")
                continue
            rows, gain = total
            by_date(rows, "May")
            print(f"equal-date {gain:+.9f}", "positive", bool(gain > 0))
            for clip in sorted(set(recordings)):
                omit = score(mask & (recordings != clip))
                print("omit", clip, f"{omit[1]:+.9f}" if omit else "unavailable")
                if clip == "sw140b_Coda_25" and omit:
                    by_date(omit[0], "Without pilot, May")

    # After seeing the scores. Are their signs forced by the retained sizes?
    loss = (probs-y[:, None])**2
    gains = loss[:, 0]-loss[:, 1]
    for k, l in ((2, 18), (18, 23), (19, 22)):
        a = limits(gains[dates == "2018-05-20"], k)
        b = limits(gains[dates == "2018-05-23"], l)
        print("limits", k, l, "20 / 23 / equal-date", *(f"{v:+.9f}" for v in [*a, *b, *((a+b)/2)]))


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--details" in sys.argv[2:])
