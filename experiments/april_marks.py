"""Trace the two April openings in the workbook and in published spectra."""

import argparse
import sys
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spectral_change as spectra  # noqa: E402
import two_tag_order as order  # noqa: E402

# S01 row -> codaNUM2018
IDS = {2720: 7622, 2721: 7634, 2790: 7704, 2791: 7693}
SHA = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"


def check_annotations(root, calls):
    path = root / "S04/Shane_Annotations.xlsx"
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected workbook")
    book = load_workbook(path, read_only=True, data_only=True)
    sheet = book["AllCodas"].iter_rows(values_only=True)
    fields = next(sheet)
    found = {}
    for i, values in enumerate(sheet, 2):
        if values[0] in IDS.values():
            found[values[0]] = i, dict(zip(fields, values, strict=True))
    book.close()
    times = {}
    for group in order.load(root / "S01/sperm-whale-dialogues.csv").values():
        for row in group:
            if row["row"] not in IDS:
                continue
            key = IDS[row["row"]]
            i, r = found[key]
            t = calls[str(key)]
            marks = [r["TsTo"]] + [r[f"ICI{k}"] for k in range(1, 5)]
            if marks != [row["t"], *row["gaps"]] or r["REC"] != t["REC"] or r["nClicks"] != 5:
                raise ValueError(key)
            for k in [
                "TsTo",
                "nClicks",
                *(f"ICI{i}" for i in range(1, 5)),
                *(f"IPI{i}" for i in range(1, 6)),
            ]:
                if abs(float(t[k]) - r[k]) > 1e-7:
                    raise ValueError((key, k))
            times[key] = np.cumsum(marks)
            print("S01", row["row"], "AllCodas", i, "id", key, "IPI1", r["IPI1"])
    x, y = (1000 * (times[b] - times[a]) for a, b in [(7622, 7704), (7634, 7693)])
    for name, own, other in (("X", x, y), ("Y", y, x)):
        print(
            name,
            "first minus own/swapped tail offsets (ms)",
            *(round(float(own[0] - np.median(v[1:])), 6) for v in (own, other)),
        )


def first_shapes(root, calls):
    focal = {r["codanum"] for r in spectra.rows(root, "codamd.csv") if r["focal"] == "True"}
    shapes = defaultdict(dict)
    for r in spectra.rows(root, "clickspec.csv"):
        key, i = r.pop("codanum"), int(r.pop("clicknum"))
        if key in calls and key in focal and int(calls[key]["nClicks"]) == 5:
            values = np.array([float(v) for hz, v in r.items() if 1000 <= float(hz) < 10000])
            if i in shapes[key] or not np.all(np.isfinite(values) & (values > 0)):
                raise ValueError((key, i))
            log = np.log(values)
            shapes[key][i] = log - log.mean()
    tails = {
        k: np.mean([v[i] for i in range(2, 6)], axis=0)
        for k, v in shapes.items()
        if set(v) == set(range(1, 6))
    }
    for key in map(str, IDS.values()):
        if key not in tails:
            print(key, "no complete focal spectrum")
            continue
        first = shapes[key][1]
        own = np.linalg.norm(first - tails[key])
        others = np.array(
            [
                np.linalg.norm(first - tail)
                for k, tail in tails.items()
                if k != key and calls[k]["Tag"] == calls[key]["Tag"]
            ]
        )
        print(
            key,
            "own",
            round(float(own), 4),
            "others at least as close",
            np.count_nonzero(others <= own),
            "of",
            len(others),
            "median other",
            round(float(np.median(others)), 4),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    data = parser.parse_args().root
    table = {r["codaNUM2018"]: r for r in spectra.rows(data / "S19A", spectra.CALLS)}
    check_annotations(data, table)
    first_shapes(data / "S2B", table)
