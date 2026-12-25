"""Could an echo do it? 19 July remade from its own clicks with one made echo in place of the later pulses, and scored by the rule.

python3 -I codas_echo.py TABLES FOLDER [--procs N]        FOLDER as for codas.py, after `fetch 1706-58` and `depth 1706-58`

Of each click only the strongest pulse is kept, on noise of the same colour as the sound round the click. The echo is a copy
at 0.7 of its height. Its delay follows from the direction alone, so that two runs from one direction share it as a voice would be shared.
"""
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import codas  # noqa: E402

N, F = 2000, np.fft.rfftfreq(2000, 1 / codas.FS)


def remake(x, delay_ms, phase, rng):
    """x: clicks, six hydrophones, 2000 samples."""
    e = np.fft.irfft(np.fft.rfft(x) * ((F >= 2000) & (F <= 20000)), N) ** 2
    e = np.array([np.convolve(v, np.ones(30) / 30, "same") for v in e.reshape(-1, N)]).reshape(x.shape)
    t = np.arange(N) - (320 + e[..., 320:481].argmax(-1))[..., None]
    pulse = x * np.clip((t + 90) / 30, 0, 1) * np.clip((140 - t) / 40, 0, 1)
    quiet = np.concatenate([x[..., 20:300], x[..., 1650:1990]], -1)
    window = np.hanning(quiet.shape[-1])
    colour = np.abs(np.fft.rfft(quiet * window, N)) ** 2 / (window ** 2).sum()
    noise = np.fft.irfft(np.sqrt(colour * N) * np.exp(2j * np.pi * rng.random(colour.shape)), N)
    if delay_ms is None:
        return pulse + noise
    turn = rng.uniform(0, 2 * np.pi, (len(x), 1, 1)) if phase == "any" else phase
    late = .7 * np.exp(-2j * np.pi * F * delay_ms[None, :, None] / 1000 + 1j * turn) / (1 + (F / 12000) ** 4)
    return pulse + noise + np.fft.irfft(np.fft.rfft(pulse) * late, N)


def job(a):
    c, x, deep, how, phase = a
    ms = 2.2 + 4.1 * (.5 + .5 * np.sin(c["d"] / 3.1 + 1))
    delay = None if how == "none" else np.where(np.arange(6) < 3, ms, ms * (deep[1] / deep[0] if how == "depths" else 1))
    return codas.voice(c["row"], remake(x.astype(float), delay, phase, np.random.default_rng(c["row"])))


def main():
    tables, folder = Path(sys.argv[1]), Path(sys.argv[2])
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1
    use = codas.needed(codas.runs(tables, ["1706-58"]))
    deep = codas.depths(use, folder)
    cuts = {}
    for file in sorted({c["file"] for c in use}):
        z = np.load(folder / "cuts" / f"{file}.npz")
        cuts |= {int(r): z["cuts"][z["who"] == r] for r in np.unique(z["who"])}
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        for name, how, phase in (("one pulse, no echo", "none", 0), ("echo from the surface above the array, upside down", "depths", np.pi), ("the same, any phase", "depths", "any"),
                                 ("echo with one delay at all hydrophones, upside down", "same", np.pi), ("the same, any phase", "same", "any"), ("the same, upright", "same", 0)):
            print(name)
            got = pool.map(job, [(c, cuts[c["row"]], deep[c["row"]], how, phase) for c in use if len(cuts.get(c["row"], ())) >= 3], 8)
            codas.score(use, {r[0]: np.array(r[2:], float) for r in got}, brief=True)


if __name__ == "__main__":
    main()
