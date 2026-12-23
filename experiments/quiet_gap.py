"""Post hoc sensitivity of one S62R return time. No changes to the sheet.

The case and rows were selected after inspection. Pulse spacing is a local
acoustic proxy. The recording does not establish who called or responded.
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import xlrd
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quiet_detect as wav

NAME = "CETI22-027"
FS, MS = wav.FS, wav.MS
BAND = signal.butter(3, [3000, 20000], fs=FS, btype="bandpass", output="sos")


def pulse_spacing(y, times):
    """Estimate within-click repetition lag separately on odd and even clicks."""
    curves = [[], []]
    for i, t in enumerate(times):
        k = round(t*FS)
        z = signal.sosfiltfilt(BAND, y[k-32*MS:k+32*MS])
        power = np.convolve(z*z, np.ones(MS//4), mode="same")
        peak = 30*MS + power[30*MS:34*MS+1].argmax()
        if power[peak] < 16*np.median(power[2*MS:62*MS]):
            continue
        h = signal.hilbert(z[peak-3*MS:peak+10*MS])
        ac = abs(signal.correlate(h, h, method="fft")[len(h)-1:])
        curves[i % 2].append(ac[2*MS:5*MS+1]/ac[0])
    assert min(map(len, curves)) >= 2
    means = np.array([np.mean(v, axis=0) for v in curves])
    lag = 2 + means.argmax(axis=1)/MS
    assert min(means.max(axis=1)) >= .15 and abs(lag[0]-lag[1]) <= .10
    return lag


def replay(root):
    manifest = Path(wav.__file__).with_name("paired-opening.sha256")
    pins = dict(line.split()[::-1] for line in manifest.read_text().splitlines())
    for suffix in (".WAV", ".xls"):
        with (root/(NAME+suffix)).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pins["Remote/"+NAME+suffix]:
                raise ValueError(NAME+suffix)
    y = wav.audio(root/(NAME+".WAV"))
    detected = wav.detect(y)[0]  # Search the whole recording without worksheet marks.
    sheet = xlrd.open_workbook(str(root/(NAME+".xls"))).sheet_by_index(0)
    rows = {i+1: np.array([t for t in sheet.row_values(i) if t not in (None, "", 0)])
            for i in range(sheet.nrows)}
    ordered = sorted(rows, key=lambda i: rows[i][0])

    # Two local reference rows available by the decision time. Require a
    # unique assignment for each intervening marked row.
    refs = np.array([pulse_spacing(y, rows[i]).mean() for i in (42, 41)])
    assert refs[0]-refs[1] >= .25

    def group(times):
        lag = pulse_spacing(y, times)
        matches = np.flatnonzero(abs(refs[:, None]-lag).max(axis=1) <= .10)
        assert len(matches) == 1
        return matches[0]

    history = ordered[ordered.index(47):ordered.index(42)+1]
    prior = [i for i in history if group(rows[i]) == 0]
    assert prior == [47, 46, 44, 42]
    periods = np.diff([rows[i][0] for i in prior])
    due = rows[42][0] + np.median(periods)
    decision = (rows[42][-1]+due)/2
    assert rows[42][0] < rows[41][0] < rows[42][-1]
    assert .25 <= decision-rows[41][-1] < 2
    future = ordered[ordered.index(42)+1:]
    target = next(i for i in future if group(rows[i]) == 0)
    assert future[:future.index(target)+1] == [41, 40, 38]
    assert decision < rows[40][0] < rows[target][0] < rows[42][-1]+10

    # Only one unmarked A train in the gap. Check timing, pulse lag, shape
    # and a simple delayed-copy explanation before considering insertion.
    marks = np.concatenate(list(rows.values()))
    gap = [r for r in detected if rows[42][-1] < r["times"][0] < rows[target][0]]
    extra, = [r for r in gap if abs(r["times"][:, None]-marks).min() > .001]
    marked, = [r for r in gap if len(r["times"]) == len(rows[40])
               and max(abs(r["times"]-rows[40])) <= .001]
    t = extra["times"]
    assert len(t) == len(rows[42]) == len(rows[target]) == 5 and group(t) == 0
    assert decision < t[0] < rows[40][-1] < t[-1] < rows[target][0]
    assert not wav.copies(t, marked["times"])

    def shape(v):
        return np.diff(v)/(v[-1]-v[0])

    distance = sum(abs(shape(t)-shape(rows[42])))
    assert distance <= .25 and sum(abs(shape(rows[target])-shape(rows[42]))) <= .25
    assert round(rows[target][0]-due, 3) == 4.180 and round(t[0]-due, 3) == .285
    print(NAME, "reference lags (ms)", refs.round(3), "prior rows", prior)
    print("periods (s)", periods.round(3), f"decision {decision:.3f} due {due:.3f}")
    print(f"row 40 (other lag) {rows[40][0]-due:+.3f} s")
    print(f"row {target} {rows[target][0]:.3f} s, marked return {rows[target][0]-due:+.3f} s")
    print(f"if assigned {t[0]:.3f} s, return {t[0]-due:+.3f} s, above +250 ms by {t[0]-due-.25:.3f} s")
    print(f"shape L1 {distance:.3f}, overlap {rows[40][-1]-t[0]:.3f} s, "
          f"level relative to row 40 {extra['db']-marked['db']:+.2f} dB")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    replay(cli.parse_args().root)
