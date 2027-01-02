"""Matched input controls for the frozen IPI reader."""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeat import FS, calibration, ipi, reading, roster

HALF = 3600
ARMS = ("reference", "spectrum", "noise", "single")


def local(raw):
    return ipi.click(raw, FS, HALF/FS)


def isolated(t, cue):
    # The absolute mark can lie between samples. Retain its integer peak offset.
    impulse = np.zeros(2*HALF)
    impulse[HALF + round((cue["time"] - t)*FS)] = 1.
    impulse *= cue["peak"] / local(impulse)["peak"]
    if np.count_nonzero(impulse) != 1:
        raise ValueError("Expected a single injected sample")
    return impulse, abs(local(impulse)["peak"]/cue["peak"] - 1)


def variants(raw, noise, impulse, seed):
    norm = np.linalg.norm(raw)
    if not 0 < norm < np.inf:
        raise ValueError("Invalid input norm")

    def match(x):
        length = np.linalg.norm(x)
        if not 0 < length < np.inf:
            raise ValueError("Invalid control norm")
        return x * (norm/length)

    rng = np.random.Generator(np.random.PCG64(seed))
    bins = np.fft.rfft(raw)
    mag = abs(bins)
    bins[1:-1] = mag[1:-1]*np.exp(1j*rng.uniform(0, 2*np.pi, len(bins)-2))
    phase = match(np.fft.irfft(bins))
    arms = dict(reference=raw, spectrum=phase, noise=match(noise), single=match(noise+impulse))
    energy_error = max(abs(np.dot(y, y)/(norm*norm)-1) for y in arms.values())
    spectrum_error = np.linalg.norm(abs(np.fft.rfft(phase))-mag)/np.linalg.norm(mag)
    return arms, energy_error, spectrum_error


def trial(view, factor):
    x, fs = sf.read(view["file"], always_2d=True)
    x = x[:, 0]
    clip = int(view["file"].stem)
    marks, size = view["clicks"], view["size"]
    cues, original = ipi.measure(x, fs, marks, size)
    scale = np.median([c["peak"] for c in cues])/factor
    centers = [round(t*fs) for t in marks]
    pulses, errors = zip(*(isolated(t, c) for t, c in zip(marks, cues)))
    maxima = np.array([max(errors), 0., 0.])
    outputs = []
    for k in range(24):
        rng = np.random.Generator(np.random.PCG64([20270103, clip, k]))
        noise = scale*rng.standard_normal(len(x))
        noisy = x+noise
        inputs = {name: [] for name in ARMS}
        for j, center in enumerate(centers):
            sl = slice(center-HALF, center+HALF)
            arms, e, s = variants(noisy[sl], noise[sl], pulses[j], [20270104, clip, k, j])
            maxima = np.maximum(maxima, [0., e, s])
            for name, samples in arms.items():
                inputs[name].append(local(samples))
        if not np.all(maxima <= 1e-10):
            raise ValueError("Peak, energy or spectrum mismatch")
        result = {}
        for name, clicks in inputs.items():
            c = ipi.coda(clicks, fs, size)
            result[name] = dict(reading(c), ok=c["n_ok"], peak=np.median([v["peak"] for v in clicks]))
        full = reading(ipi.measure(noisy, fs, marks, size)[1])
        if any(result["reference"][key] != value for key, value in full.items()):
            raise ValueError("Local replay mismatch")
        outputs.append(result)
    return dict(rec=view["rec"], size=size, abstain=original["ipi"] is None,
                overlaps=int(sum(np.diff(centers) < 2*HALF)), errors=maxima.tolist(), outputs=outputs)


def compare(rows, name):
    pairs = [(r["reference"], r[name]) for v in rows for r in v["outputs"]]
    items = [x for _, x in pairs]
    high_codas = [v for v in rows if any(r[name]["conf"] == "confident" for r in v["outputs"])]
    chunks = {v["rec"] for v in rows}
    omitted = []
    for rec in sorted(chunks):
        rest = [r[name] for v in rows if v["rec"] != rec for r in v["outputs"]]
        if rest:
            omitted.append(sum(x["conf"] == "confident" for x in rest)/len(rest))

    def changes(test):
        return dict(lost=sum(test(ref) and not test(x) for ref, x in pairs),
                    gained=sum(not test(ref) and test(x) for ref, x in pairs))

    return dict(attempts=len(items), high=sum(x["conf"] == "confident" for x in items),
                low=sum(x["conf"] == "low" for x in items),
                abstain=sum(x["conf"] == "abstain" for x in items),
                high_codas=len(high_codas), high_chunks=len({v["rec"] for v in high_codas}),
                high_omit_range=[min(omitted), max(omitted)] if omitted else None,
                high_change=changes(lambda x: x["conf"] == "confident"),
                reading_change=changes(lambda x: x["ipi"] is not None),
                clicks_qualified=sum(x["ok"] for x in items),
                two_qualified=sum(x["ok"] >= 2 for x in items),
                any_clip=sum(x["n_clipped"] > 0 for x in items),
                median_snr_db=float(np.median([x["snr_db"] for x in items])),
                median_peak=float(np.median([x["peak"] for x in items])))


def panel(rows):
    return dict(codas=len(rows), chunks=len({v["rec"] for v in rows}),
                clicks=sum(v["size"] for v in rows)*24,
                arms={name: compare(rows, name) for name in ARMS})


def robustness(rows):
    # Post hoc checks after seeing frequent clipping flags and shared input windows.
    out = {}
    for label, clean, separate in [("unflagged", True, False), ("disjoint", False, True),
                                    ("both", True, True)]:
        pairs = [(v["rec"], r["single"]) for v in rows if not separate or not v["overlaps"]
                 for r in v["outputs"] if not clean or not r["single"]["n_clipped"]]
        hits = [rec for rec, x in pairs if x["conf"] == "confident"]
        out[label] = dict(attempts=len(pairs), high=len(hits), high_chunks=len(set(hits)))
    return out


def summarize(rows):
    missed = [v for v in rows if v["abstain"]]
    if len(rows) != 183 or len(missed) != 12 or any(len(v["outputs"]) != 24 for v in rows):
        raise ValueError("Incomplete control panel")
    full = panel(rows)
    one = full["arms"]["single"]
    recurring = (one["high"] >= .01*one["attempts"] and one["high_chunks"] >= 3
                 and one["high_omit_range"][0] >= .01)
    return dict(all_attempts=full, original_abstentions=panel(missed),
                post_hoc_single=robustness(rows),
                original_valued=panel([v for v in rows if not v["abstain"]]),
                recurring_confident=recurring, common_reading=2*one["abstain"] <= one["attempts"],
                max_errors_peak_energy_spectrum=np.max([v["errors"] for v in rows], axis=0).tolist(),
                overlapping_neighbors=sum(v["overlaps"] for v in rows),
                adjacent_pairs=sum(v["size"]-1 for v in rows))


if __name__ == "__main__":
    views, _ = roster(*map(Path, sys.argv[1:]))
    factor = calibration()
    result = summarize([trial(v, factor) for v in views])
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
