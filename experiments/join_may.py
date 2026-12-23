"""T-1000. Apply the fixed timing rule where all non-wearers share a label."""
import argparse
import hashlib
import random
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from statistics import fmean, median

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from join_pulse import (
    DEV,
    LATER,
    SEED,
    Call,
    S,
    analyze,
    blocks,
    inventory,
    read,
    score,
)
from join_views import counts


def sheets(root):
    inputs, calls, danger = {}, defaultdict(list), defaultdict(set)
    pulses, labels, shapes, keep = {}, defaultdict(set), defaultdict(list), []
    for manifest in ("inputs.sha256", "sensor-shape.sha256"):
        for line in Path(__file__).with_name(manifest).read_text(encoding="utf8").splitlines():
            digest, name = line.split()
            if name.endswith(".xls") and name.startswith(("S04/", "sw14")):
                inputs[Path(name).stem] = digest
    if len(inputs) != 30:
        raise ValueError("Expected 27 launch sheets plus three duplicate views")
    for rec, digest in sorted(inputs.items()):
        data = (root / "S04" / (rec + ".xls")).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected workbook {rec}")
        tag = rec[2:6]
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
        for i in range(2, sheet.nrows+1):
            n, focal, _, ipi, *raw = sheet.row_values(i-1)
            times = [Decimal(str(t)) for t in raw if t != ""]
            clicks = tuple(round(t*S) for t in times)
            gaps = [b-a for a, b in pairwise(times)]
            ok = n == len(times) and n >= 2 and min(gaps) > 0
            labels[rec].add(focal)
            if not ok or focal not in (0, 1):
                danger[rec].add(i)
            if isinstance(ipi, float) and 0 < ipi != 65535:
                pulses[rec, i] = Decimal(str(ipi))
            calls[rec].append(Call(i, tag, rec, str(focal), str(focal), int(n),
                                   clicks, max(clicks), ok))
            for other, j, credit, pattern in shapes[tag[:3], n]:
                if (other[2:6] != tag and 1 in (focal, credit) and
                        all(abs(a-b) <= Decimal(".002") for a, b in zip(gaps, pattern))):
                    danger[rec].add(i)
                    danger[other].add(j)
            shapes[tag[:3], n].append((rec, i, focal, gaps))
        if rec in ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"):
            reason = "alternate"
        elif rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            reason = "disputed"
        elif labels[rec] != {0, 1}:
            reason = "roles"
        else:
            keep.append(rec)
            continue
        print("Omit", rec, reason, len(calls[rec]))
    return {r: calls[r] for r in keep}, danger, pulses


def continuity(calls, danger, pulses):
    by_tag = defaultdict(list)
    for rec, rows in calls.items():
        for c in rows:
            if c.focal == "1.0" and c.line not in danger[rec] and (rec, c.line) in pulses:
                by_tag[c.tag].append(pulses[rec, c.line])
    print("Wearer pulse references by tag (n, ms)",
          {t: (len(v), float(median(v))) for t, v in by_tag.items()})
    far = {(r, i): x for (r, i), x in pulses.items()
           if len(v := by_tag[r[2:6]]) >= 10 and abs(x-median(v)) > Decimal(".10")}

    def stable(rec, p):
        a, b = (rec, p.previous), (rec, p.line)
        return a in far and b in far and abs(far[a]-far[b]) <= Decimal(".05")

    return stable


def selected(rows, unsafe, eligible):
    cases = []
    for _, _, starts, voices in blocks(rows, unsafe, Counter()):
        for group in voices:
            score([p for p in group if eligible(p)], starts, cases=cases)
    return cases


def summarize(name, cases):
    print(name, "n O E win loss", *counts(cases), "gain",
          round(fmean(r[-1] for r in cases), 7) if cases else "NA")


def may(root, show):
    calls, danger, pulses = sheets(root)
    stable = continuity(calls, danger, pulses)
    rng = random.Random(SEED)
    nominal, nulls = [], []
    for day in ("140", "143"):
        results, filtered = {}, []
        for rec, rows in calls.items():
            if rec[2:5] != day:
                continue
            result = analyze(rec, rows, danger[rec], rng, show, named=())
            if result:
                results[rec] = result
                cases = selected(rows, danger[rec], lambda p, r=rec: stable(r, p))
                filtered.extend(cases)
                summarize(rec+" stable", cases)
        scores, shifts, changes, stats = zip(*results.values())
        ns = [s[0] for s in stats]
        metrics = {k: fmean([s[k] for s in scores], weights=ns) for k in scores[0]}
        rotations = [fmean(v, weights=ns) for v in zip(*shifts)]
        print(day, "n O E win loss", *(round(sum(v), 5) for v in zip(*stats)),
              "changed", sum(changes), "shifts >= observed", sum(v >= metrics["gain"] for v in rotations))
        print(day, {k: round(v, 7) for k, v in metrics.items()})
        nominal.append(metrics)
        nulls.append(rotations)
        summarize(day+" stable", filtered)
        for rec, result in results.items():
            n = result[3][0]
            left = sum(ns)-n
            total = sum(ns)*metrics["gain"] - n*result[0]["gain"]
            print(day, "without", rec, "gain", round(total/left, 7) if left else "NA")
    means = {k: fmean(v[k] for v in nominal) for k in nominal[0]}
    print("Equal dates", {k: round(v, 7) for k, v in means.items()})
    print("Shifts at least nominal / 999", sum(fmean(x) >= means["gain"] for x in zip(*nulls)))


def pooled(root):
    calls, unsafe = inventory(read(root))
    for panel in (DEV, LATER):
        gains = []
        for tag in panel:
            rows = [replace(c, role="other") if c.focal == "0.0" else c
                    for c in calls if c.tag == tag]
            cases = selected(rows, unsafe, lambda p: True)
            summarize(tag+" pooled", cases)
            if cases:
                gains.append(fmean(r[-1] for r in cases))
        print("S19A non-wearers pooled, dates and gain", len(gains), round(fmean(gains), 7))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", action="store_true", help="include every May return")
    args = parser.parse_args()
    may(args.root, args.cases)
    pooled(args.root)
