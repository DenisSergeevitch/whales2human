"""Validate the selected NOAA recordings and export stereo candidates externally."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

from .drift_stereo import R, detect, filtered, tracks, regular


def catalog():
    for line in Path(__file__).with_name('paired-drifters.sha256').read_text().splitlines():
        station, name, generation, size, digest = line.split()
        yield int(station), name, int(size), digest


def extract(folder, name, size, digest):
    f = folder/name
    assert f.stat().st_size == size and hashlib.sha256(f.read_bytes()).hexdigest() == digest
    raw, rate = sf.read(f)
    assert raw.ndim == 2 and raw.shape[1] == 2
    x, y = filtered(raw, rate)
    del raw
    n, pulses = detect(x, y)
    counts = Counter(peaks=n, verified=len(pulses))
    seq = list(tracks(pulses, counts))
    counts.update(retained=len(seq), regular=sum(map(regular, seq)))
    print(name, rate, len(x)/R, dict(counts), flush=True)
    with (folder/(name+'.txt')).open('w') as stream:
        print(len(x), file=stream)
        for p in pulses:
            print(p.i, p.lag, p.corr, p.witness, file=stream)


if __name__ == '__main__':
    for station, file, size, pin in catalog():
        if ('160928' in file) == ('--later' in sys.argv):
            extract(Path(sys.argv[1]), file, size, pin)
