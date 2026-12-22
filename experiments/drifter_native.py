"""Recount the Pm timing challenge from the two raw recordings and UTC strings."""
import csv
from datetime import datetime
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d
import soundfile as sf


def pulse_scores(path, times, shifts):
    # Work in blocks with margins for all control offsets and background.
    hits = np.zeros((len(times), len(shifts), 2), dtype=bool)
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        assert rate == 288000
        filt = signal.butter(4, [6000, 24000], fs=rate, btype="bandpass", output="sos")
        gate = 3*rate//1000
        for start in range(0, 120, 10):
            lo = max(0, start-7)
            f.seek(lo*rate)
            x = signal.sosfiltfilt(filt, f.read(18*rate), axis=0)
            power = uniform_filter1d(x*x, round(rate/10000), axis=0)
            for i, t in enumerate(times):
                if not start*1000 <= t < (start+10)*1000:
                    continue
                for j, offset in enumerate(shifts):
                    q = (t+offset-1000*lo)*(rate//1000)
                    assert q > gate+rate//4 and q+gate < len(power)
                    base = np.median(power[q-gate-rate//4:q-gate], axis=0)
                    hits[i, j] = power[q-gate:q+gate+1].max(axis=0) >= 8*base
    return hits


def main(folder):
    t0 = datetime(2016, 9, 25, 17, 45)
    marks = {24: [], 25: []}
    with (folder/'AllDetections_wGPS.csv').open() as fp:
        for r in csv.DictReader(fp):
            if r['DriftName'] not in ('PASCAL_024', 'PASCAL_025') or r['species'] != 'Pm':
                continue
            t = round((datetime.fromisoformat(r['UTC'])-t0).total_seconds()*1000)
            if 59000 <= t < 160000:
                marks[int(r['DriftName'][-2:])].append(t)
    for d, name, begin, clocks in [(24, '1678016538.160925174559.flac', 59000, [-2460]),
                                   (25, '1544081436.160925174540.flac', 40000, [-4012, -4152])]:
        times = sorted(t-begin for t in marks[d] if 11000 <= t-begin < 109000)
        for offset in clocks:
            shifts = [0, offset, offset-500, offset-250, offset+250, offset+500]
            result = pulse_scores(folder/name, times, shifts)
            for part in np.split(result, [len(times)//2]):
                print(d, offset, len(part), part.sum(0).T.tolist())
    def reduce(ts):
        keep = []
        for t in sorted(ts):
            if not keep or t-keep[-1] >= 20:
                keep.append(t)
        return keep
    for collapse in (False, True):
        x, y = [reduce(marks[d]) if collapse else sorted(marks[d]) for d in (24, 25)]
        for shift in (0, -500, -250, 250, 500):
            pairs = [(i, j) for i in x for j in y
                     if abs((j-i-shift-3145)*3841+3*(i-90820)) <= 12*3841]
            # Maximum one-to-one assignment via dynamic programming.
            edges = set(pairs)
            score = np.zeros((len(x)+1, len(y)+1), int)
            for i, a in enumerate(x):
                for j, b in enumerate(y):
                    score[i+1, j+1] = max(score[i+1, j], score[i, j+1],
                                          score[i, j]+int((a, b) in edges))
            print("assignment", len(x), len(y), shift, len(edges), score[-1, -1])
            if collapse and shift == 0:
                assert len(edges) == score[-1, -1]
                a, b = np.array(sorted(edges)).T
                found = []
                for n, ts, delta in [('1678016538.160925174559.flac', a-59000, -2460),
                                     ('1544081436.160925174540.flac', b-40000, -4152)]:
                    result = pulse_scores(folder/n, ts, [delta, 0, delta-500, delta-250, delta+250, delta+500])
                    found.append(result.all(2))
                print("all four channels", (found[0] & found[1]).sum(0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
