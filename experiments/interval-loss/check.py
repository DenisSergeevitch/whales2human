"""Triple recovery on S06 v2 vertical-array backgrounds. See plan.md."""
from hashlib import file_digest, sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

FS = 96000
FILES = (1, 5, 9, 13, 17)
MANIFEST = "a787d2cb39071b5a55dc0c79afe3e72a360d868d4a00fdf89e8cfc7921bef375"
SOS = signal.butter(4, (15000, 35000), fs=FS, btype="bandpass", output="sos")
REF = FS*np.arange(1, 59)[:, None] + np.array([19200, 33600, 52800])
TRUE = REF + [-672, -648, -624]
RIVAL = REF + 576
ARMS = [(0, "-")] + list(product((12, 80), ("I", "IR", "R")))
J = np.arange(-48, 49)
PULSE = np.cos(2*np.pi*22000*J/FS) * np.exp(-.5*(J/8)**2)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def files(folder):
    manifest = Path("experiments/vertical.sha256").read_text(encoding="utf-8")
    require(sha256(manifest.encode()).hexdigest() == MANIFEST, "S06 manifest mismatch")
    for m in FILES:
        pin, name = manifest.splitlines()[m-1].split()
        path = folder / name
        with path.open("rb") as f:
            require(file_digest(f, "sha256").hexdigest() == pin, name)
        fs, data = wavfile.read(path, mmap=True)
        require(fs == 3*FS and data.shape == (60*fs, 5) and data.dtype == np.int16,
                "expected 60 s, 288 kHz, five signed 16-bit channels")
        yield m, data


def power(x):
    return uniform_filter1d(signal.sosfiltfilt(SOS, x)**2, 24)


def half_seconds(y):
    z = np.median(y.reshape(120, FS//2), axis=1)
    require(np.min(z) > 0, "invalid window power")
    return z


def detect(y, z, distance=960):
    floor = np.interp(np.arange(len(y)), np.arange(120)*48000+24000, z)
    peaks = signal.find_peaks(y/floor, height=20, distance=distance)[0]
    phase = peaks % FS
    return peaks[(peaks >= 4800) & (len(y)-peaks >= 4800) &
                 (np.minimum(phase, FS-phase) >= 288)]


def selections(ref, peaks):
    """Check a signed-delay search against an absolute-time enumeration."""
    options = []
    for t in ref:
        left, right = peaks.searchsorted([t-1632, t+1633])
        options.append(peaks[left:right]-t)
    via_delays = {tuple(ref+d) for d in product(*options) if max(d)-min(d) <= 57}
    direct = set()
    for a, b, c in product(*(peaks[abs(peaks-t) <= 1632] for t in ref)):
        if max(abs((b-a)-(ref[1]-ref[0])), abs((c-b)-(ref[2]-ref[1])),
               abs((c-a)-(ref[2]-ref[0]))) <= 57:
            direct.add((a, b, c))
    require(via_delays == direct, "assignment mismatch")
    return direct


def classify(ref, truth, peaks, present):
    found = selections(ref, peaks)
    # n, missing, span, competition, correct, wrong unique, peaks supplied, both supplied
    row = np.zeros(8, dtype=int)
    row[0] = 1
    if not present:
        row[5] = int(len(found) == 1)
        return row
    close = abs(truth[:, None]-peaks) <= 24
    require(np.all(close.sum(axis=1) <= 1), "multiple detections near one centre")
    if not close.any(axis=1).all():
        stage = 1
    elif tuple(peaks[close.argmax(axis=1)]) not in found:
        stage = 2
    elif len(found) > 1:
        stage = 3
    else:
        stage = 4
    row[stage] = 1
    row[5] = int(len(found) == 1 and stage != 4)
    exact = np.sort(np.r_[peaks[~close.any(axis=0)], truth])
    hints = selections(ref, exact)
    row[6] = int(hints == {tuple(truth)})
    row[7] = int(tuple(truth) in hints)
    return row


def score(peaks, present):
    rows = np.array([classify(ref, truth, peaks, present) for ref, truth in zip(REF, TRUE)])
    if present:
        n, missing, span, rivals, correct, wrong, oracle, path = rows.sum(axis=0)
        require(n == missing+span+rivals+correct == path, "loss partition")
        require(missing+span+rivals == n-correct and wrong <= missing+span, "error counts")
    return rows


def trial(raw, scale):
    stream = signal.resample_poly(raw.astype(float)/32768, 1, 3)
    untouched = power(stream)
    z = half_seconds(untouched)
    quiet = np.zeros(len(REF), bool)
    quiet[np.argsort(z[2:118:2], kind="stable")[:29]] = True
    baseline = np.median(z)
    for q, arm in ARMS:
        if q:
            pulse = PULSE*np.sqrt(q*baseline/scale)
            mix = stream.copy()
            for label, times in (("I", TRUE), ("R", RIVAL)):
                if label in arm:
                    mix[times[:, :, None]+J] += pulse
            y = power(mix)
            peaks = detect(y, half_seconds(y))
            del mix, y
        else:
            peaks = detect(untouched, z)
        rows = score(peaks, "I" in arm)
        yield q, arm, np.stack([rows[quiet].sum(axis=0), rows[~quiet].sum(axis=0)])


def suppression(folder):
    """Post hoc check requested in review. Do not tune on the resulting counts."""
    unit = np.zeros(4096)
    unit[2048+J] = PULSE
    scale = power(unit).max()
    print("q80, intended alone. Missing marks can share a trial.")
    print("file ch n misses960 misses96 correct960 correct96 competing96 "
          "missing_marks960 near_stronger restored96 restored_stronger missing_triples_saved new_losses")
    summary = []
    for m, data in files(folder):
        for channel in (4, 5):
            stream = signal.resample_poly(data[:, channel-1].astype(float)/32768, 1, 3)
            baseline = np.median(half_seconds(power(stream)))
            stream[TRUE[:, :, None]+J] += PULSE*np.sqrt(80*baseline/scale)
            y = power(stream)
            z = half_seconds(y)
            old, new = detect(y, z), detect(y, z, 96)
            a, b = score(old, True), score(new, True)
            ratio = y/np.interp(np.arange(len(y)), np.arange(120)*48000+24000, z)
            # All maxima before distance and masking, including below threshold.
            maxima = signal.find_peaks(ratio)[0]
            missing = near = restored = both = 0
            for t in TRUE.ravel():
                if np.any(abs(old-t) <= 24):
                    continue
                missing += 1
                local = maxima[abs(maxima-t) <= 24]
                strongest = ratio[local].max(initial=0)
                stronger = bool(len(local) and np.any(ratio[old[abs(old-t) < 960]] > strongest))
                back = bool(np.any(abs(new-t) <= 24))
                near += stronger
                restored += back
                both += stronger and back
            row = [len(a), a[:,1].sum(), b[:,1].sum(), a[:,4].sum(), b[:,4].sum(),
                   b[:,3].sum(), missing, near, restored, both,
                   (a[:,1] > b[:,1]).sum(), (a[:,1] < b[:,1]).sum()]
            print(m, channel, *row)
            summary.append(row)
    print("total *", *np.sum(summary, axis=0))


def tests():
    t = REF[0]
    truth = TRUE[0]
    require(len(selections(t, t+[1632, 1575, 1632])) == 1, "limits inclusive")
    require(not selections(t, t+[-1633, -1632, -1632]), "outside radius")
    require(not selections(t, t+[-1632, -1574, -1632]), "span 58")
    for i, peaks in enumerate((truth[:2], truth+[0, 0, 10],
                               np.sort(np.r_[truth, RIVAL[0]]), truth), 1):
        require(classify(t, truth, peaks, True)[i] == 1, "failure stage")
    require(classify(t, truth, RIVAL[0], False)[5] == 1, "absent rival")
    print("Synthetic boundaries, stages and false assignments passed.")


def main(folder):
    tests()
    unit = np.zeros(4096)
    unit[2048+J] = PULSE
    scale = power(unit).max()
    results = {}
    for m, data in files(folder):
        for channel in (4, 5):
            for q, arm, pair in trial(data[:, channel-1], scale):
                results[m, channel, q, arm] = pair
    print("S06 v2 Jacobs et al. 2024 CC BY 4.0. Insertions into channel backgrounds.")
    print("I intended, R rival, - untouched. Q quieter, L louder, A all.")
    print("ch q arm file noise n missing span competing correct wrong_unique exact_peaks both_hints")
    print("Absent controls: only n and wrong_unique apply.")
    passed = []
    for channel in (4, 5):
        for q, arm in ARMS:
            x = np.array([results[m, channel, q, arm] for m in FILES])
            for m, pair in zip((*FILES, "all"), [*x, x.sum(axis=0)]):
                for label, row in zip("QLA", [*pair, pair.sum(axis=0)]):
                    print(channel, q, arm, m, label, *row)
            if (q, arm) == (80, "I"):
                n, missing, span, rivals = x.sum(axis=1).T[:4]
                dif = (span+rivals-missing)/n
                drop = (dif.sum()-dif)/(len(dif)-1)
                print("primary", channel, "mean and omissions in file order",
                      *(f"{u:+.6f}" for u in [dif.mean(), *drop]))
                passed.append(dif.mean() > 0 and drop.min() > 0)
    print("delay and competition dominate" if all(passed) else "withhold dominance")
    print("Signed and direct absolute-time triples agreed throughout.")


if __name__ == "__main__":
    if sys.argv[2:] == ["--audit"]:
        suppression(Path(sys.argv[1]))
    else:
        main(Path(sys.argv[1]))
