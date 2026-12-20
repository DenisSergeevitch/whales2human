"""T-69. Post-score source checks. Locators come from equal_delay.py --events."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median

import soundfile
import xlrd


def checked(root, name):
    path = root / name
    manifests = ("inputs.sha256", "equal-delay.sha256")
    hashes = [line for m in manifests for line in Path(__file__).with_name(m).read_text().splitlines()]
    if f"{sha256(path.read_bytes()).hexdigest()}  {name}" not in hashes:
        raise ValueError(f"Check input {name}")
    return path


def april(root):
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    with checked(root, "retagged/dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        labels = list(enumerate(csv.DictReader(f), 2))
    print("S01 row, retagged row, deployment, wearer, IDN, focal, click count, gap sum, duration")
    for pair in [(3413, 3508), (3416, 3511), (3417, 3512), (3418, 3513), (3419, 3514)]:
        for n in pair:
            row = source[n]
            tag = row["REC"][:6]
            [(index, label)] = [(i, r) for i, r in labels if r["Tag"] == tag
                                and abs(float(r["TsTo"]) - float(row["TsTo"])) <= .002]
            gaps = sum(float(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"])))
            print(n, index, tag, label["Name"], label["IDN"], label["Focal"],
                  row["nClicks"], f"{gaps:.7f}", row["Duration"])


def levels(root, file, rows):
    name = f"S04/sw140{file}"
    sheet = xlrd.open_workbook(str(checked(root, name + ".xls"))).sheet_by_index(0)
    audio, fs = soundfile.read(checked(root, name + ".flac"))
    if audio.ndim != 1:
        raise ValueError("Expected one channel")
    width = round(.004 * fs)

    def peak(t):
        center = round(t * fs)
        if center < width or center + width >= len(audio):
            raise ValueError("Truncated peak window")
        return max(abs(audio[center-width:center+width+1]))

    values = []
    for n in rows:
        times = sheet.row_values(n - 1)[4:8]
        values.append([median(peak(t - shift) for t in times) for shift in (0, .05)])
    (local, before_local), (other, before_other) = values
    print(name, *rows, "local/other", f"{local/other:.3f}",
          "over decoys", f"{local/before_local:.3f}", f"{other/before_other:.3f}")
    return local >= 2*other and local >= 2*before_local and other >= 2*before_other


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    april(root)
    # On each tag give the local row first. The two views of a call are one event.
    for a, b, first, second in [(15, 19, (12, 13), (10, 11)),
                                (16, 21, (19, 20), (16, 15)),
                                (16, 21, (21, 20), (16, 17))]:
        left = levels(root, f"a_Coda_{a}", first)
        right = levels(root, f"b_Coda_{b}", second)
        print("Clear contrast on both tags:", left and right)
