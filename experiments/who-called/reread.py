#!/usr/bin/env python3
"""The sound read a second time, by other means, from the words of plan.md. Shares no line with rows.py and pieces.py: one Fourier transform does all the filtering, without a shift in time.

    python3 reread.py FOLDER PROCESSES second-near.csv second-far.csv       395 minutes, 71 GB, keeps no sound (FOLDER: room for one minute per process. What lies there stays as it is)

Then `python3 recount.py second-near.csv` counts the rules on it. The two files are written as those of rows.py.
"""
import collections, csv, hashlib, pathlib, shutil, sys, tempfile, urllib.request
import numpy as np
import recount

ARCHIVE = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/"
STEP = 2e-5                                                    # s between two samples after the filter
UP = pathlib.Path(__file__).resolve().parent.parent


def click(x, t):
    """20 ms around the click near second t, 2.5 to 20.5 kHz, the strongest moment within 1.5 ms at sample 200."""
    k = round((t - .012) * 500000)
    if k < 0 or k + 20000 > len(x): return None
    spectrum = np.fft.rfft(x[k:k + 20000].astype(float)); f = np.arange(len(spectrum)) * 25.; gate = np.clip((f - 2250) / 500, 0, 1) * np.clip((20750 - f) / 500, 0, 1); y = np.fft.irfft((spectrum * gate)[:1001], 2000); power = np.convolve(y ** 2, np.ones(10), "same"); p = 525 + int(np.argmax(power[525:676])); top = p - 24 + int(np.argmax(np.abs(y[p - 24:p + 48])))
    return y[top - 200:top + 800] / np.abs(y[top])


def call(clicks):
    """Row of pulses from 1.60 to 6.78 ms and tone of the call, both means over its clicks."""
    rows, tones = [], []
    for y in clicks:
        own = y[180:260] * np.interp(np.arange(80), (0, 12, 67, 79), (0, 1, 1, 0)); like = np.correlate(y[180:260 + 400], own, "valid"); rows.append(like / like[0]); s = np.abs(np.fft.rfft(y[188:252] * np.hanning(64), 256)) ** 2; tones.append(s / s.sum())
    tone = np.log(np.mean(tones, 0)[13:113] + 1e-4); return np.mean(rows, 0)[80:340], tone - tone.mean()


def text(row, tone): m = np.abs(row).max(); a = np.rint(row / m * 31).astype(int) + 32; b = np.clip(np.rint(tone / .005), -2047, 2047).astype(int) + 2048; return "".join(recount.ABC[i] for i in a), f"{m:.4f}", "".join(recount.ABC[i // 64] + recount.ABC[i % 64] for i in b)


def work():
    """{file: its calls}: encounter, name, seconds of the clicks in the file, near and far hydrophone, delay of the far one in s."""
    ends = {r["encounter"]: (int(r["pair"].split()[0]), int(r["far"])) for r in csv.DictReader(open(UP / "hawaii-codas-encounters.csv"))}; begins = collections.defaultdict(list); jobs = collections.defaultdict(list)
    for r in csv.DictReader(open(UP / "hawaii-codas-minutes.csv")): begins[r["encounter"]].append((float(r["start"]), r["file"]))
    for c in recount.usable(recount.table()): zero, file = max(b for b in begins[c["night"]] if b[0] <= c["begin"]); jobs[file].append((c["night"], c["name"], [t - zero for t in c["clicks"]], *ends[c["night"]], c["way"] / 1000))
    return jobs


def strings(x, calls):
    """Lines of both files for the calls of one minute, x: samples of all hydrophones."""
    out = []
    for night, name, times, near, far, late in calls:
        for end, ear, more in (("near", near, 0.), ("far", far, late)):
            cut = [click(x[:, ear], t + more) for t in times]
            if all(c is not None and np.isfinite(c).all() for c in cut): out.append((end, night, name, len(cut), *text(*call(cut))))
    return out


def minute(job):
    """One minute. It goes into a new file under a name that nobody had, and only this file is removed again."""
    import soundfile
    address, digest, calls, folder = job
    with tempfile.NamedTemporaryFile(prefix="again-", suffix=".flac", dir=folder) as own:
        with urllib.request.urlopen(ARCHIVE + address) as far: shutil.copyfileobj(far, own, 1 << 20)
        own.seek(0)
        if hashlib.sha256(own.read()).hexdigest() != digest: raise ValueError(f"{address} is not the file of recordings.csv")
        own.seek(0); x, rate = soundfile.read(own, dtype="int16", always_2d=True)
    assert rate == 500000; return strings(x, calls)


def write(lines, near, far):
    for end, path in (("near", near), ("far", far)):
        with open(path, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["encounter", "start", "clicks", "row", "height", "tone"]); w.writerows(sorted(o[1:] for o in lines if o[0] == end))


if __name__ == "__main__":
    import multiprocessing
    folder, processes, near, far = sys.argv[1:5]; jobs = work(); pathlib.Path(folder).mkdir(parents=True, exist_ok=True); sums = {pathlib.Path(r["file"]).stem: (r["file"], r["sha256"]) for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent / "recordings.csv"))}
    with multiprocessing.Pool(int(processes)) as pool: write([line for lines in pool.imap_unordered(minute, [(*sums[f], c, folder) for f, c in sorted(jobs.items())]) for line in lines], near, far)
