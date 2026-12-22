"""Count coda bout onsets in the S05 birth annotations (T-64 feasibility only).

Revised rule (review of #64, before any scoring): an onset is an annotated
coda that starts at least 10 s after the previous annotated coda in the same
recording. The first annotated coda of a recording is never an onset,
because no earlier annotated coda bounds the interval before it.

Original rule (plan commit d41ffea): also counted a recording's first coda
when TfS >= 10, measuring the gap from file start. Its counts are printed
for comparison. Only CETI23-278 and CETI23-288 differ.

An annotated gap is a gap in the automated annotation, not proven silence.
The script reads only Recording and TfS and prints counts, never coda rows.

    python3 -I experiments/birth_onsets.py "$D/S05/Haifa_annotations.csv"
"""
import collections
import csv
import hashlib
import sys

SHA256 = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
GAP_S = 10.0
VIDEO_OVERLAP = {f"CETI23-{n}" for n in range(277, 284)}  # approximate, see plan


def main(path):
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != SHA256:
        sys.exit(f"unexpected SHA-256 {digest}")
    starts = collections.defaultdict(list)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            starts[row["Recording"]].append(float(row["TfS"]))
    codas = 0
    revised = collections.Counter()
    original = collections.Counter()
    print("recording  codas  onsets  original_rule")
    for rec in sorted(starts):
        t = sorted(starts[rec])
        n = sum(1 for i in range(1, len(t)) if t[i] - t[i - 1] >= GAP_S)
        m = n + (1 if t[0] >= GAP_S else 0)
        print(f"{rec}  {len(t):5d}  {n:6d}  {m:13d}")
        codas += len(t)
        for c, k in ((revised, n), (original, m)):
            c["all"] += k
            c["video"] += k if rec in VIDEO_OVERLAP else 0
    print(f"{codas} codas in {len(starts)} recordings; "
          f"{revised['all']} onsets, {revised['video']} in CETI23-277..283; "
          f"original rule {original['all']} and {original['video']}")


if __name__ == "__main__":
    main(sys.argv[1])
