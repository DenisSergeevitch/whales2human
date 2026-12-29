"""Paired delay search. Use only local verified inputs."""
from collections import Counter
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import sys

import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import hawaii_pace as hp


def classify(rows):
    n = Counter()
    events = {}
    for row in rows:
        n["six"] += 1
        if min(row[3::3]) < .035:
            n["rival"] += 1
            continue
        a, b, c, d, e = map(int, row[1::3])
        failures = dict(front=abs(b-2*a) > 5, rear=abs(e-2*d+c) > 5,
                        disagreement=abs(d-c-a) > 10,
                        bounds=max(abs(a), abs(d-c)) > 74)
        if any(failures.values()):
            n["geometry"] += 1
            n.update(k for k, bad in failures.items() if bad)
            continue
        n["accepted"] += 1
        n["outside"] += int(max(abs(c), abs(d), abs(e)) > 2500)
        events[row[0]] = (row[0], a, d-c, c)
    return +n, events


def calibrate(dist):
    pulse = np.random.default_rng(74).standard_normal(50).astype("f")
    for limit in (2500, 2800):
        counts = Counter()
        for factor in range(-100, 101):
            shifts = np.rint((dist-dist[0])*factor/1.5).astype(int)
            x = np.zeros((6, 7000), "f")
            for channel, lag in enumerate(shifts):
                x[channel, 3500+lag:3550+lag] = pulse
            _, found = classify(hp.match_peaks(x, [35], limit))
            counts["inside" if max(abs(shifts)) <= 2500 else "outside"] += len(found)
        print("copies", limit, dict(counts), "of 201")


def check(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(path.name)


def replay(root, meta):
    check(meta, "ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c")
    book = openpyxl.load_workbook(meta, read_only=True, data_only=True)
    lines = (ROOT / "hawaii-pace.sha256").read_text().splitlines()
    for vessel, row in (("1706", 2), ("1705", 4)):
        sheet = book[vessel+"_Array"]
        dist = np.array([sheet.cell(row, j).value for j in range(7, 18, 2)])
        print(vessel, dist)
        calibrate(dist)
        totals = {label: [] for label in ("old", "wide", "shift")}
        for line in lines:
            digest, name = line.split()
            if not name.startswith(vessel):
                continue
            check(root/name, digest)
            x, peaks = hp.reference_peaks(root/name)
            print(name, len(peaks), flush=True)
            for label in totals:
                if label == "shift":
                    x[3:] = np.roll(x[3:], 25000, axis=1)
                limit = 2500 if label == "old" else 2800
                n, found = classify(hp.match_peaks(x, peaks, limit))
                if label == "old":
                    old = found
                shared = old.keys() & found.keys()
                print(label, dict(n), "gain/loss/changed", len(found)-len(shared),
                      len(old)-len(shared), sum(old[t] != found[t] for t in shared))
                counts = Counter()
                with redirect_stdout(io.StringIO()):
                    pairs = list(hp.pairs(list(found.values()), counts))
                errors = hp.evaluate(pairs)
                totals[label].extend(errors)
                print(dict(counts), "MAE", mean(errors), flush=True)
        for label, errors in totals.items():
            print(vessel, label, len(errors), mean(errors))
    book.close()


def mean(errors):
    return " ".join("%.6f" % v for v in np.mean(errors, axis=0)) if errors else "-"


if __name__ == "__main__":
    replay(*map(Path, sys.argv[1:]))
