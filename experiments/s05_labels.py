"""Check what the S05 `SegmentWhale` label means before using it as a voice.

The birth-encounter codas come from an automated annotator that works on 7 s buffers
(Gubnitsky et al. 2025, S04). If the label were a whale or track identity, some codas
with label k > 1 would occur with no label k-1 coda shortly before them.
Usage: python3 -I experiments/s05_labels.py path/to/Haifa_annotations.csv
"""
import bisect
import csv
import hashlib
import sys
from collections import defaultdict

SHA = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"


def main(path):
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA:
            raise SystemExit("Checksum mismatch for S05")
    starts = defaultdict(lambda: defaultdict(list))
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            starts[r["Recording"]][int(r["SegmentWhale"])].append(float(r["TfS"]))
    labels = sorted({k for rec in starts.values() for k in rec})
    print(f"{sum(len(v) for rec in starts.values() for v in rec.values())} codas, "
          f"{len(starts)} recordings, labels {labels[0]}-{labels[-1]}")
    for k in labels[1:]:
        n = hit = 0
        for rec in starts.values():
            prev = sorted(rec.get(k - 1, []))
            for t in rec.get(k, []):
                n += 1
                j = bisect.bisect_right(prev, t)
                hit += j > 0 and t - prev[j - 1] <= 7
        print(f"label {k}: {hit}/{n} have a label {k - 1} coda in the preceding 7 s")


if __name__ == "__main__":
    main(sys.argv[1])
