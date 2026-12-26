"""Recount from file offsets in integer milliseconds and unnormalized products."""
import csv
import math
from pathlib import Path
import statistics
import sys

import soundfile
from scipy.signal import iirfilter, sosfilt

here = Path(__file__).parent
with (here / "results.csv").open() as stream:
    rows = list(csv.reader(stream))[1:]
if len(rows) != 30:
    raise ValueError("Expected 30 cycles")


def read(ms):
    data, rate = soundfile.read(path, start=ms * scale, frames=600 * scale)
    if rate != scale * 1000 or len(data) != 600 * scale:
        raise ValueError(path)
    return sosfilt(sections, data).tolist()


def cosine(a, b):
    return math.sumprod(a, b) / math.sqrt(math.sumprod(a, a) * math.sumprod(b, b))


def compare(actual, saved):
    if abs(actual - float(saved)) > 1e-9 or not math.isfinite(float(saved)):
        raise ValueError((path.name, cycle, actual, saved))


means = {}
for index, line in enumerate((here / "files.tsv").read_text().splitlines()):
    path = Path(sys.argv[1]) / Path(line.split()[0]).name
    scale = soundfile.info(path).samplerate // 1000
    sections = iirfilter(4, [6 / scale, 36 / scale], btype="bandpass",
                         ftype="butter", output="sos")
    scores = []
    for cycle in range(5):
        name, number, *saved = rows[index * 5 + cycle]
        if (name, int(number), len(saved)) != (path.name, cycle, 13):
            raise ValueError("Unexpected row")
        net = 0
        for offset, weight in zip(range(0, 40000, 10000), (1, -1/3, -1/3, -1/3)):
            ms = 4450 + cycle * 75000 + offset - 300
            ref = read(ms)
            for lag, factor in ((74000, -0.5), (75000, 1), (76000, -0.5)):
                value = cosine(ref, read(ms + lag))
                compare(value, saved.pop(0))
                net += weight * factor * value
        compare(net, saved.pop())
        scores.append(net)
    avg = statistics.mean(scores)
    trimmed = statistics.mean(sorted(scores)[:-1])
    means[path.name] = avg
    print(path.name, f"{avg:+.6f} {trimmed:+.6f}", avg >= .05 and trimmed > 0)
for device in ("DL68", "DL77", "DL17"):
    rest = [v for name, v in means.items() if device not in name]
    print("Without", device, f"{statistics.mean(rest):+.6f}")
