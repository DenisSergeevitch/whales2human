"""After the score, no vote: the runs of codas-plan.md read in other ways. Is the result tied to our way?

python3 -I codas_other.py TABLES FOLDER ENCOUNTER ... [--procs N]

TABLES and FOLDER as for codas.py, FOLDER/cuts comes from its `fetch`, `test` stands for the seven test encounters.
First rule 6 with other bands. A hard edge cuts the band off at once, a soft one over 2 to 4 kHz.
A hard edge at 3 kHz leaves a ripple in the curve, highest every 1/3 ms, at (k + 3/4) / 3 ms. "On the ripple" is the share of
clear readings in the nearer half of its steps, 50% if it did nothing.
Then three ways that another agent wrote from scratch before it joined them to our readings. There a run is clear if front and rear agree.
  envelope   lined up at the strongest pulse and averaged, both sides added, highest bump
  spectrum   ripples of the log spectrum, averaged over clicks and hydrophones
  pairs      in each click the time between its two strongest pulses, commonest value
"""
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import codas  # noqa: E402
from codas_after import cases_of, clear_runs, sign  # noqa: E402

F = np.fft.rfftfreq(4096, 1 / codas.FS)
BANDS = {"rule 6, hard 3 to 15 kHz": (3, 3, 15, 15), "hard 2 to 15": (2, 2, 15, 15), "hard 2.5 to 15": (2.5, 2.5, 15, 15), "hard 3.5 to 15": (3.5, 3.5, 15, 15),
         "hard 4 to 15": (4, 4, 15, 15), "hard 5 to 15": (5, 5, 15, 15), "soft 2-5 to 13-17": (2, 5, 13, 17), "soft 3-6 to 13-17": (3, 6, 13, 17)}
TAU = np.arange(200, 651)                         # 2 to 6.5 ms


def weight(a, b, c, d):
    k = F / 1000
    return ((k >= a) & (k <= d)) * 1. if a == b else .5 - .5 * np.cos(np.pi * np.clip(np.minimum((k - a) / (b - a), (d - k) / (d - c)), 0, 1))


def bump(h):
    """Lag of the highest value over the running median, ms."""
    from scipy.ndimage import median_filter
    g = (h / np.maximum(median_filter(h, 151, mode="reflect"), 1e-9))[TAU]
    k = int(g.argmax())
    w = slice(max(k - 8, 0), k + 9)
    return float((TAU[w] * g[w]).sum() / g[w].sum() / 100)


def envelope(e, _):
    m = e.mean((0, 1))
    return bump(m[700:] + m[700::-1])


def log_spectrum(_, y):
    s = (y - y.mean(-1, keepdims=True)) * np.hanning(2160)[1080:]
    f = np.fft.rfftfreq(8192, 1 / codas.FS)
    band, n = (f >= 2500) & (f <= 16000), round(700 / (f[1] - f[0])) | 1
    s = np.log(np.abs(np.fft.rfft(s, 8192)) ** 2 + 1e-9)[..., band].mean((0, 1))
    s = (s - np.convolve(np.pad(s, n // 2, mode="reflect"), np.ones(n) / n, "valid")) * np.hanning(len(s))
    return bump(np.abs(np.exp(-2j * np.pi * np.arange(800)[:, None] / codas.FS * f[band]) @ s))


def pairs(e, _):
    from scipy.ndimage import median_filter
    both, got = np.r_[-TAU[::-1], TAU], []
    for v in e.mean(1):
        r = v / np.maximum(median_filter(v, 151, mode="reflect"), 1e-9)
        got.append(abs(both[r[700 + both].argmax()]) / 100)
    got = np.array(got)
    best = got[int(np.argmax([(abs(got - g) <= .1).sum() for g in got]))]
    return float(got[abs(got - best) <= .1].mean())


WAYS = {"envelope": envelope, "spectrum": log_spectrum, "pairs": pairs}


def read(path):
    """Spacing, quality, front, rear for each run and each way."""
    from scipy.ndimage import gaussian_filter1d
    from scipy.signal import butter, hilbert, sosfiltfilt
    z, out = np.load(path), {}
    for row in np.unique(z["who"]):
        x = z["cuts"][z["who"] == row]
        if len(x) < 3:
            continue
        got, power = {}, np.abs(np.fft.rfft(np.array([codas.recut(c) for c in x]), 4096)) ** 2
        for n, band in BANDS.items():
            a = np.fft.irfft(power * weight(*band), 4096)
            a = a / a[..., :1]
            got[n] = [*codas.spacing(a.mean((0, 1))[:1200]), codas.spacing(a[:, :3].mean((0, 1))[:1200])[0], codas.spacing(a[:, 3:].mean((0, 1))[:1200])[0]]
        y = sosfiltfilt(butter(4, [2500, 18000], "bandpass", fs=codas.FS, output="sos"), x.astype(float), axis=-1)
        e = gaussian_filter1d(np.abs(hilbert(y, axis=-1)), 4, axis=-1)
        p = 320 + e[..., 320:481].argmax(-1)[..., None]
        e = np.take_along_axis(np.pad(e, ((0, 0), (0, 0), (700, 700)), mode="reflect"), p + 700 + np.arange(-700, 701), -1)
        e, y = e / e[..., 700:701], np.take_along_axis(np.pad(y, ((0, 0), (0, 0), (0, 200))), p + np.arange(-80, 1000), -1)
        for n, way in WAYS.items():
            got[n] = [round(way(e[:, k], y[:, k]), 3) for k in (slice(0, 6), slice(0, 3), slice(3, 6))]
            got[n].insert(1, np.inf)
        out[int(row)] = got
    return out


def main():
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1
    tables, folder, *wanted = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
    tables, folder, wanted = Path(tables), Path(folder), codas.TEST if wanted == ["test"] else wanted
    use, mine = codas.needed(codas.runs(tables, wanted)), clear_runs(tables, Path(__file__).parent, wanted)
    ours = cases_of(mine)
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        got = {k: v for x in pool.imap_unordered(read, [folder / "cuts" / f"{f}.npz" for f in sorted({c["file"] for c in use})]) for k, v in x.items()}
    print(f"{' '.join(wanted)}: each way with its own clear runs and cases, then our {len(ours)} cases read this way")
    for n in (*BANDS, *WAYS):
        ok = [c | {"v": v} for c in use if c["row"] in got for v, q, front, rear in [got[c["row"]][n]] if q >= codas.CLEAR and round(abs(front - rear), 3) <= codas.AGREE]
        cases = cases_of(ok)
        same = [sign(*(c | {"v": got[c["row"]][n][0]} for c in three)) for three in ours]
        turned = [sign(*c) for c in cases if c[0]["t"] < c[1]["t"]]
        ripple = np.mean([abs((3 * c["v"] - .75 + .5) % 1 - .5) < .25 for c in ok])
        near = np.mean([round(abs(got[c["row"]][n][0] - c["v"]), 3) <= .1 for c in mine])
        print(f"  {n:24s} clear {len(ok)}, on the ripple {ripple:.0%}, our clear runs within .1 ms {near:.0%}, right {codas.say([sign(*c) for c in cases])}, last readable caller {sum(c[0]['t'] > c[1]['t'] for c in cases)}, "
              f"where the other called last {codas.say(turned)}; our cases {codas.say(same)}")
    if wanted != codas.TEST:
        return
    print("  our cases in which the two earlier calls lie less than .1 ms apart in all seven other bands, and our wrong ones: own / other / coda in each band")
    for three in ours:
        each = [[got[c["row"]][n][0] for c in three] for n in BANDS]
        alike = all(round(abs(own - other), 3) < codas.LEAST for own, other, _ in each[1:])
        if alike or sign(*three) <= 0:
            print(f"    coda {three[2]['row']}, {'right' if sign(*three) > 0 else 'wrong'}{', alike' if alike else ''}: " + ", ".join(" / ".join(f"{v:.2f}" for v in e) for e in each))


if __name__ == "__main__":
    main()
