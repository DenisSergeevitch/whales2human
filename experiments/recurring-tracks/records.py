"""Validate the ten local input files and stream the 46 recordings to the tracker."""
from pathlib import Path
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
import numpy as np

HERE = Path(__file__).resolve().parent
LONG = {"2017-07-16": "53", "2017-07-31": "121", "2017-09-18": "287", "2017-10-28": "264"}


def load(root):
    def read(name):
        data = (root / name).read_bytes()
        key = pins[name]
        assert str(len(data)) == key["bytes"]
        assert hashlib.sha256(data).hexdigest() == key["sha256"], name
        return data.decode("ascii").splitlines()

    def table(name, words, expected, count=None):
        numeric = np.fromstring(" ".join(words).replace("/", " "), sep=" ",
                                dtype=np.int64).reshape(-1, 2)
        numeric[:, 0] = np.cumsum(numeric[:, 0])
        if count is not None:
            assert len(numeric) == int(count)
        assert name not in series
        coded = numeric.astype("<i4")
        assert np.array_equal(coded, numeric)
        assert hashlib.sha256(coded.tobytes()).hexdigest() == expected, name
        series[name] = coded

    with (HERE/"pins.tsv").open() as stream:
        pins = {r["file"]: r for r in csv.DictReader(stream, delimiter="\t")}
    series = {}
    large = "experiments/coda-hush/clicks/"
    for day in sorted(LONG):
        lines = [line for f in sorted(pins) if f.startswith(large+day)
                 for line in read(f)]
        name, n, check = lines[0].split()
        assert day == name
        table(day, lines[1:], check, n)
    assert len(series) == 4 and sum(map(len, series.values())) == 371109
    for line in read("experiments/hawaii-coda-effect-clicks.txt"):
        name, check, *steps = line.split()
        table(name, steps, check)
    assert len(series) == 46 and sum(map(len, series.values())) == 472537
    labels = {(r["date"], r["detection"]): r["encounter"] for r in
              csv.DictReader(read("experiments/hawaii-coda-effect-detections.csv"))}
    group = {k: labels[k[:10], LONG.get(k, k[11:])] for k in series}
    events = defaultdict(list)
    check = {}
    for i, row in enumerate(csv.DictReader(read("experiments/coda-hush/codas.csv")), 1):
        t = row["table"]
        assert group[t] == row["encounter"]
        a, b, z = (Decimal(row[k]) for k in ("first_click_s", "last_click_s", "direction_ms"))
        events[t].append((i, int(a*100000), int(b*100000), int(z*10000)))
        check[i] = (int(row["pairs"]), int(row["pauses"]))
    assert len(check) == 844
    return [(k, group[k], series[k], events[k]) for k in series], check


def send(stream, recs):
    """ASCII header and events, then pairs of little-endian int32. No executable objects."""
    stream.write(f"{len(recs)}\n".encode())
    for name, group, clicks, events in recs:
        stream.write(f"{name} {group} {len(clicks)} {len(events)}\n".encode())
        for row in events:
            stream.write(("%d %d %d %d\n" % row).encode())
        stream.write(clicks.tobytes())
