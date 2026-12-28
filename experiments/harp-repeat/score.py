"""T-2872. Emit one row per cycle, with phase controls in seconds."""
import base64
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt


def verify(folder):
    for row in Path(__file__).with_name("files.tsv").read_text().splitlines():
        key, length, digest = row.split()
        path = folder / Path(key).name
        with path.open("rb") as stream:
            md5 = hashlib.file_digest(stream, "md5").digest()
        if path.stat().st_size != int(length) or md5 != base64.b64decode(digest):
            raise ValueError(f"Wrong source version: {path.name}")
        yield path


def cycles(path):
    with sf.SoundFile(path) as audio:
        rate = audio.samplerate
        if (rate != (200000 if "DL68" in path.name else 320000)
                or audio.channels != 1 or len(audio) < 411 * rate):
            raise ValueError(path.name)
        sos = butter(4, [3000, 18000], "bandpass", fs=rate, output="sos")

        def unit(start):
            audio.seek(round(start * rate))
            x = sosfilt(sos, audio.read(round(0.6 * rate)))
            norm = np.linalg.norm(x)
            if not norm:
                raise ValueError("Zero energy")
            return x / norm

        for k in range(5):
            values, contrasts = [], []
            for shift in (0, 10, 20, 30):
                start = 4.15 + 75 * k + shift
                ref = unit(start)
                left, same, right = [ref @ unit(start + lag) for lag in (74, 75, 76)]
                values.extend((left, same, right))
                contrasts.append(same - (left + right) / 2)
            yield k, *values, contrasts[0] - np.mean(contrasts[1:])


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    columns = [f"shift{s}_lag{t}" for s in (0, 10, 20, 30) for t in (74, 75, 76)]
    out.writerow(["file", "cycle", *columns, "net"])
    for file in verify(Path(sys.argv[1])):
        for cycle, *scores in cycles(file):
            out.writerow([file.name, cycle, *(f"{x:.9f}" for x in scores)])
