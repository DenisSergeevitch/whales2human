"""Trace the #506 single extra intervals into Gero's earlier AllCodas sheet."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import file_digest
from itertools import pairwise
from pathlib import Path
import sys

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rhythm_return import cal, load, SECOND

SHA = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"


def unique(calls):
    groups = defaultdict(list)
    for c in calls:
        groups[c.rec[:6], c.t].append(c)
    return {key: group[0] for key, group in groups.items() if len(group) == 1}


def cases(root):
    """Repeat the exact single-deletion diagnostic and include two neighbours."""
    dates = cal.DEV | cal.LATER
    a = unique(c for c in load(root) if c.rec[2:6] in dates)
    b = unique(load(root, alternate=True))
    for key, x in a.items():
        y = b.get(key)
        if not y or min(len(x.gaps), len(y.gaps)) < 2 or min(x.gaps + y.gaps) <= 0:
            continue
        if x.row in (892, 894):
            if x.gaps != y.gaps:
                raise ValueError("Neighbour changed")
            yield x, y, None
        elif len(y.gaps) == len(x.gaps)+1:
            hits = [j for j in range(len(y.gaps)) if y.gaps[:j]+y.gaps[j+1:] == x.gaps]
            if len(hits) == 1:
                yield x, y, hits[0]


def workbook(path):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected workbook")
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book["AllCodas"].iter_rows(values_only=True)
        fields = next(rows)
        by_id = defaultdict(list)
        for i, values in enumerate(rows, 2):
            by_id[str(values[0])].append((i, dict(zip(fields, values, strict=True))))
        return by_id
    finally:
        book.close()


def main(root):
    panel = list(cases(root))
    with (root / "S19A/roles.csv").open(newline="") as stream:
        retag = dict(enumerate(csv.DictReader(stream), 2))
    records = workbook(root / "S04/Shane_Annotations.xlsx")
    pulse_counts = Counter()
    gaps, failed = [], []
    print("S01 S19A workbook id ICI-position extra-us S01-residual-us")
    for x, y, j in panel:
        r = retag[y.row]
        code = r["codaNUM2018"]
        if len(records[code]) != 1:
            failed.append((x.row, "ID count", len(records[code])))
            continue
        i, w = records[code][0]
        n = len(y.gaps)+1
        # CSV seconds, workbook IPI values in milliseconds. Compare the same units.
        seconds = ["Duration"] + [f"ICI{k}" for k in range(1, n)]
        pulse = [f"IPI{k}" for k in range(1, n+1)]
        if (w["Tag"] != r["Tag"] or w["REC"] != y.rec or w["nClicks"] != n
                or w["TsTo"] != float(r["TsTo"])
                or any(abs(w[k]-float(r[k])) > 1e-7 for k in seconds)
                or any(abs(w[k]-float(r[k])) > 1e-4 for k in pulse)):
            failed.append((x.row, "metadata, time or pulse discrepancy"))
            continue
        if j is None:
            print(x.row, y.row, i, code, "control", n, "marks")
            continue
        gap = Decimal(str(w[f"ICI{j+1}"])) * 10**6
        residual = (x.duration - sum(x.gaps)) / 1000
        if abs(gap-residual) > Decimal(".1"):
            failed.append((x.row, "duration residual"))
            continue
        gaps.append(gap)
        print(x.row, y.row, i, code, j+1, float(gap), residual)
        for k, (a, b) in enumerate(pairwise(w[f] for f in pulse)):
            label = "extra" if j == k else "other"
            if min(a, b) <= 0:
                raise ValueError("Nonpositive pulse measurement")
            pulse_counts[label, a == b] += 1
        if x.row == 893:
            print("local start", w["TsTo"], "position 2 vs 3, us", y.gaps[1]/1000)
            print("position 1 to 3, ms S01 S19A", x.span/10**6, y.span/10**6)
            for hz in (120000, 125000):
                print("rate, samples apart", hz, y.gaps[1]*hz/SECOND)
    print("joins including controls", len(panel), "failed", failed)
    print("equal adjacent pulse values by gap", dict(pulse_counts))
    if len(panel) != 23 or failed or len(gaps) != 21:
        raise ValueError("Check the single-insertion panel")
    print("range us", float(min(gaps)), float(max(gaps)))
    for hz in (120000, 125000):
        print("sub-sample gaps", hz, sum(0 < g*hz < 10**6 for g in gaps))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
