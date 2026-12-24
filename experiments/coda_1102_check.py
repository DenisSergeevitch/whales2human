"""T-1102. Separate block selection, full complex DFT and detector pass."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys

import numpy as np
import soundfile
import xlrd


def recordings(root, directory):
    expected = {}
    for manifest in ("may-audio.sha256", "inputs.sha256"):
        for line in (directory/manifest).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                expected[Path(name).name] = digest
    keys = sorted(k[:-5] for k in expected if k.endswith(".flac"))
    assert len(keys) == 27
    for file in keys:
        for ext in (".flac", ".xls"):
            with (root/(file+ext)).open("rb") as data:
                if sha256(data.read()).hexdigest() != expected[file+ext]:
                    raise ValueError("Digest mismatch")
        sheet = xlrd.open_workbook(str(root/(file+".xls"))).sheets()[0]
        labels = {}
        for r in range(1, sheet.nrows):
            vals = sheet.row_values(r, start_colx=4)
            if any(t != "" for t in vals):
                labels[r+1] = [int(np.rint(v*60000)) for v in vals if v != ""]
        signal, fs = soundfile.read(root/(file+".flac"), dtype="float64")
        assert fs == 60000 and signal.ndim == 1
        yield file, labels, signal*32768


def focus(x, t):
    v = x[t-120:t+121]
    return t-120+int(np.argmax(abs(v*len(v)-sum(v))))


def pulse_bank(x, ordered):
    for i, mark in enumerate(ordered):
        previous = ordered[i-1] if i else -1
        following = ordered[i+1] if i+1 < len(ordered) else len(x)
        if min(mark-previous, following-mark) <= 1800:
            continue
        if max(abs(x[mark-180:mark+181])) >= 32768*.999:
            continue
        where = focus(x, mark)
        noise = np.std(x[mark-1200:mark-300])
        if not noise or abs(x[where]-fmean(x[mark-120:mark+121]))/noise < 10:
            continue
        data = x[where-120:where+121]
        taper = (.5-.5*np.cos(np.arange(241)*np.pi/120))*(data-fmean(data))
        if np.any(taper):
            return mark, taper/max(abs(taper))


def select(x, marks):
    for i in range(len(x)//4096):
        left = 4096*i
        j = np.searchsorted(marks, left-1200)
        if j < len(marks) and marks[j] < left+4096+1200:
            continue
        v = x[left:left+4096]
        if max(v.max(), -v.min()) >= .999*32768 or v.min() == v.max():
            continue
        if bytes(64) in np.asarray(v != 0, dtype=np.uint8).tobytes():
            continue
        residual = v*4096-v.sum()
        bin_power = np.add.reduceat(residual**2, np.arange(0, 4096, 64))
        if 8*bin_power.max() >= bin_power.sum():
            yield i, residual/np.sqrt((residual@residual)/4096)


def randomize(v, name, i, library):
    key = sha256((name+":"+str(i)).encode()).hexdigest()[:32]
    rng = np.random.Generator(np.random.PCG64(int(key, 16)))
    z = np.fft.fft(v)
    angles = rng.random(2047)*(2*np.pi)
    rotated = abs(z[1:2048])*(np.cos(angles)+1j*np.sin(angles))
    full = np.r_[z[0], rotated, z[2048], np.conj(rotated[::-1])]
    y = np.fft.ifft(full).real
    assert abs(abs(z)-abs(np.fft.fft(y))).max() <= 1e-8
    assert abs((v*v).sum()-(y*y).sum()) <= 1e-10*(v*v).sum()
    pulse = library[rng.integers(0, len(library))]
    sample = int(rng.integers(512, 3584))
    return y, pulse, sample


def evaluate(profile, cutoff):
    false, old, success = 0, 0, 0
    for i, before, after, sample in profile:
        amp, earlier = cutoff
        def triggers(v):
            return (v >= amp) if -i >= earlier else (v > amp)
        plain = triggers(before)
        false += int(np.any(plain))
        prev = np.any(plain[sample-12:sample+13])
        old += int(prev)
        events = np.flatnonzero(triggers(after))
        success += int(not prev and np.any(abs(events-sample) <= 12))
    return np.array([false, old, success])


def run(root, directory):
    bank, output, raw = [], defaultdict(list), defaultdict(Counter)
    for file, labels, x in recordings(root, directory):
        times = np.array(sorted(t for seq in labels.values() for t in seq))
        if file.startswith("sw140a"):
            pulse = pulse_bank(x, times)
            if pulse is not None:
                print("template", file, pulse[0])
                bank.append(pulse[1])
            continue
        assert len(bank) >= 2
        arms = [[], []]
        for i, v in select(x, times):
            y, shape, center = randomize(v, file, i, bank)
            start = int(center-abs(shape).argmax())
            for rows, audio in zip(arms, (v, y)):
                mixed = audio.copy()
                mixed[start:start+241] += 6*shape
                rows.append((i, abs(audio), abs(mixed), center))
        n = len(arms[0])
        if n < 40:
            print("excluded", file, n)
            continue
        thresholds = [sorted((row[1].max(), -row[0]) for row in rows)[-(n//20)] for rows in arms]
        measured = np.array([[evaluate(rows, cut) for rows in arms] for cut in thresholds])
        diagonal = measured[[0, 1], [0, 1]]
        assert np.all(diagonal[:, 0] == n//20)
        print("file", file, n, "hits", *diagonal[:, 2])
        output[file[:5]].append(measured/n)
        raw[file[:5]].update(n=n, false=int(diagonal[0, 0]), before=int(diagonal[0, 1]),
                             after=int(diagonal[1, 1]), real=int(diagonal[0, 2]), random=int(diagonal[1, 2]))
    for day, obs in sorted(output.items()):
        print(day, len(obs), dict(raw[day]))
        print("means grouped by cutoff then arm, columns alarm, pre-existing and recovered")
        print(np.mean(obs, axis=0))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
