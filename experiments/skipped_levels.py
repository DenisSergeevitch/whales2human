"""Compare the two S04 windows with nearby labelled clicks. Relative digital levels only."""
from math import ceil, floor
from pathlib import Path
import csv
import subprocess
import sys
import numpy as np
from scipy import ndimage, signal
import xlrd

sys.path.insert(0, str(Path(__file__).parent.resolve()))
import skipped as core

m, out = map(Path, sys.argv[1:])
manifest = Path(__file__).with_name("skipped-may.sha256")
for line in manifest.read_text().splitlines():
    digest, filename = line.split()
    core.verify(m / filename, digest)

fs = 60000
sos = signal.butter(4, [3000, 20000], btype="bandpass", fs=fs, output="sos")
results = []
with (out / "cases.csv").open() as f:
    cases = [r for r in csv.DictReader(f) if r["source"] == "S04"]
for r in cases:
    stem = r["rec"]
    sheet = xlrd.open_workbook(str(m / (stem + ".xls"))).sheet_by_index(0)
    def clicks(row):
        return [round(t*fs) for t in sheet.row_values(row-1)[4:] if t != ""]
    history = [t for row in r["ah"].split() for t in clicks(int(row))]
    groups = {"three preceding A series": history}
    if stem == "sw143a_Coda_7":
        groups["wearer from 95 s"] = [t for i in range(1, sheet.nrows)
                                      if sheet.cell_value(i, 1) == 1
                                      for t in clicks(i+1) if t >= 95*fs]

    audio = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(m / (stem+".flac")),
                                     "-f", "s16le", "-"])
    raw = np.frombuffer(audio, "<i2").astype(float) / 32768
    x = signal.sosfiltfilt(sos, raw)
    rms = np.sqrt(np.maximum(ndimage.uniform_filter1d(x*x, 15), 1e-20))
    lo, hi = ceil(fs*float(r["start_slot"])), floor(fs*float(r["end_slot"]))
    assert 0 < lo <= hi < len(raw)
    peak = lo + int(np.argmax(rms[lo:hi+1]))
    for group, marks in groups.items():
        ref = min(max(rms[t-120:t+121]) for t in marks)
        clipped = sum(max(abs(raw[t-120:t+121])) >= .999 for t in marks)
        results.append(dict(rec=stem, reference=group, n=len(marks), near_clip=clipped,
                            first=lo/fs, last=hi/fs, peak_time=peak/fs, peak_rms=rms[peak],
                            weakest=ref, relative_db=20*np.log10(rms[peak]/ref)))
core.save(out / "levels.csv", results)
