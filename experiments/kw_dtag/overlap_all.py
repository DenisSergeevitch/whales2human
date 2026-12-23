"""POST HOC (added after review): clock-interval overlap for EVERY pair of the 25 released deployments.

Usage:
    python3 -I experiments/kw_dtag/overlap_all.py DATA_DIR

The first audit (check.py) paired only deployments sharing a file-name day and never
applied plan rule 2 (>= 10 min overlap from the clocks). This script fetches (or reuses)
the 4 KB header of the first and last .dtg file of every deployment in
DATA_DIR/13308835/foraging_data.csv, and builds a conservative recording interval

    [start of first file, start of last file + D]

where D is the longest mean per-file span seen in any multi-file deployment
((last start - first start) / (files - 1)), so a short last file is never cut off.
Every pair of deployments with different tags is checked for overlap, by population,
under three clock readings: (1) as read; (2) every header whose date differs from its
file-name day shifted -24 h (oo09_245b, oo10_261m, oo10_264m, oo10_265m, oo11_224b);
(3) only tag 244 in 2010 shifted -24 h, an inconsistent reading kept for transparency.
Same-tag pairs cannot overlap and are skipped.
Header layout is inferred (see check.py). Standard library only (plus heads.py).
"""
import csv
import datetime as dt
import json
import os
import sys
import urllib.request
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heads import head  # noqa: E402

RECORDS = ("13333019", "13328931")


def parse(b):
    assert b[:8] == b"DTAG 2.0"
    t = dt.datetime(int.from_bytes(b[9:11], "big"), b[11], b[12])
    return b[8], t + dt.timedelta(seconds=int.from_bytes(b[13:16], "big"))


def main(data):
    with open(os.path.join(data, "13308835", "foraging_data.csv"), newline="") as fh:
        meta = {}
        for r in csv.DictReader(fh):
            meta.setdefault(r["deployment"], (int(r["tagID"]), r["population"]))
    files = {}
    for rec in RECORDS:
        with urllib.request.urlopen("https://zenodo.org/api/records/" + rec) as resp:
            for f in json.load(resp)["files"]:
                if f["key"].endswith(".dtg"):
                    files.setdefault(f["key"][:9], []).append((rec, f["key"]))
    span = {}
    for dep in sorted(meta):
        lst = sorted(files[dep], key=lambda x: x[1])
        (r1, f1), (r2, f2) = lst[0], lst[-1]
        tag1, t1 = parse(head(os.path.join(data, "heads"), r1, f1))
        tag2, t2 = parse(head(os.path.join(data, "heads"), r2, f2))
        assert tag1 == tag2 == meta[dep][0], dep
        span[dep] = (t1, t2, len(lst))
    per_file = max((t2 - t1) / (n - 1) for t1, t2, n in span.values() if n > 1)
    print("deployments", len(span), "longest mean per-file span D =", per_file)
    for dep, (t1, t2, n) in sorted(span.items()):
        print(f"  {dep} tag {meta[dep][0]} {meta[dep][1]} files {n} "
              f"{t1:%Y-%m-%d %H:%M} .. {t2 + per_file:%Y-%m-%d %H:%M}")

    def name_day(dep):
        return dt.date(2000 + int(dep[2:4]), 1, 1) + dt.timedelta(days=int(dep[5:8]) - 1)

    off = sorted(d for d, (t1, _, _) in span.items() if t1.date() != name_day(d))
    print("header date differs from file-name day:", off)

    def interval(dep, shift):
        t1, t2, _ = span[dep]
        hit = (shift == "tag244" and meta[dep][0] == 244 and dep.startswith("oo10")) or \
              (shift == "namefix" and dep in off)
        if hit:
            t1, t2 = t1 - dt.timedelta(days=1), t2 - dt.timedelta(days=1)
        return t1, t2 + per_file

    for label, shift in (("as read", None),
                         ("every header that disagrees with its file-name day shifted -24 h", "namefix"),
                         ("only tag 244 (2010) shifted -24 h (inconsistent, for transparency)", "tag244")):
        hits = []
        for a, b in combinations(sorted(span), 2):
            if meta[a][0] == meta[b][0]:
                continue
            (a1, a2), (b1, b2) = interval(a, shift), interval(b, shift)
            ov = (min(a2, b2) - max(a1, b1)).total_seconds() / 60
            if ov > 0:
                hits.append((a, b, meta[a][1], meta[b][1], round(ov)))
        same_pop = [h for h in hits if h[2] == h[3] and h[4] >= 10]
        print(f"clock {label}: overlapping different-tag pairs {len(hits)}; "
              f"same population with >= 10 min: {len(same_pop)}")
        for h in hits:
            print("   ", *h, "min (upper bound)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
