"""Check if the planned second-recorder comparison has any eligible triples."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import HERE, positive, proposals, samples, valid

SCENES = ((15, 19, 71400), (16, 21, -1096800))


def read(root, name):
    manifest = (HERE.parent / "sensor-shape.sha256").read_text().splitlines()
    pins = {file: digest for digest, file in (s.split() for s in manifest)}
    audio = root / "S04" / (name + ".flac")
    sheet = audio.with_suffix(".xls")
    for file in (audio, sheet):
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pins[file.name]:
                raise ValueError(f"Check {file.name}")
    table = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    rows = {i+1: [x for x in table.row_values(i)[4:] if x != ""] for i in range(1, table.nrows)}
    return audio, rows


def prefix_map(rows):
    out = {}
    for i, times in rows.items():
        if len(times) >= 5:
            if not valid(times[:5]):
                raise ValueError("Invalid prefix")
            out[i] = samples(times[:5])
    return out


def links(a, b, lag):
    """No suffix or waveform enters the eligibility or uniqueness tests."""
    pairs = {}
    for i, x in a.items():
        for j, y in b.items():
            delta = y - x
            if abs(delta[0] - lag) <= 900 and np.max(np.abs(np.diff(delta))) <= 120:
                pairs[i, j] = delta
    left = Counter(i for i, j in pairs)
    right = Counter(j for i, j in pairs)
    unique = {i: (j, offsets) for (i, j), offsets in pairs.items() if left[i] == right[j] == 1}
    return unique, len(pairs)


def scene(root, left, right, lag):
    file_a, rows_a = read(root, f"sw140a_Coda_{left}")
    file_b, rows_b = read(root, f"sw140b_Coda_{right}")
    aa, bb = prefix_map(rows_a), prefix_map(rows_b)
    linked, candidates = links(aa, bb, lag)
    print("Scene", left, right, "prefixes", len(aa), len(bb), "candidate/unique", candidates, len(linked))
    count = 0
    for i, (j, offsets) in linked.items():
        median = int(np.median(offsets))
        first = proposals(file_a, rows_a[i][:5])
        second = proposals(file_b, rows_b[j][:5])
        print("Rows", i, j, "maximum prefix residual", np.abs(offsets - median).max(),
              "both covered", first is not None and second is not None)
        count += int(positive(rows_a[i]))
    print("Linked a rows with marked triples", count)
    if left == 16:
        for j, times in bb.items():
            offsets = times - aa[9]
            if abs(offsets[0] - lag) <= 900:
                print("a16 row 9 onset candidate, residual, gap errors",
                      j, offsets[0] - lag, np.diff(offsets).tolist())
    # On the pinned release the cohort is empty, before any projected score.
    if count or (left == 16 and 9 in linked):
        raise ValueError("Unexpected eligible row. Check inputs and the fixed plan.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    for pair in SCENES:
        scene(root, *pair)
