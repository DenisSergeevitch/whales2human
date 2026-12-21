"""Listener-forecast analysis (W05).

Recomputes the two listener-side findings reported in
discoveries/listener-follow.md from the paired CSVs committed in this repo.

Run from the repo root:
    python experiments/listener-forecast.py
"""
import csv, pathlib, statistics, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

def load(rel):
    with open(ROOT / rel) as f:
        return list(csv.DictReader(f))

def mean(xs): return statistics.mean(xs)

print("=" * 70)
print("PAIRED-STARTS: caller (earlier) vs listener (later)")
print("=" * 70)
rows = load("experiments/paired-starts.csv")
lags, margins, split = [], [], 0
for r in rows:
    lags = float(r["lag_ms"]); margins.append(float(r["margin_ms"])); lags = lags
    split += 1 if r["both_split"] == "1" else 0
    lags = float(r["lag_ms"])
    margins.append(float(r["margin_ms"]))
# dedupe fix: lags var reassigned incorrectly; recompute cleanly below
lags, margins, split = [], [], 0
for r in rows:
    lags.append(float(r["lag_ms"]))
    margins.append(float(r["margin_ms"]))
    split += 1 if r["both_split"] == "1" else 0
n = len(lags)
print(f"pairs: {n}")
print(f"lag_ms (earlier->later): mean={mean(lags):.1f} median={statistics.median(lags):.1f} min={min(lags):.1f} max={max(lags):.1f}")
print(f"margin_ms (later - earlier arrival margin): mean={mean(margins):.1f} median={statistics.median(margins):.1f}")
print(f"both_split: 0 = {n-split}/{n} ({100*(n-split)/n:.1f}%), 1 = {split}/{n} ({100*split/n:.1f}%)")

print()
print("=" * 70)
print("SAME-PAIR TAGS: interval-start gap + arrival-class")
print("=" * 70)
rows = load("experiments/two-tag-starts.csv")
first_gaps = [float(r["first_gap_ms"]) for r in rows]
d_diff = [float(r["d_diff_ms"]) for r in rows]
classes = {}
for r in rows:
    classes[r["class"]] = classes.get(r["class"], 0) + 1
n = len(first_gaps)
print(f"pairs: {n}")
print(f"first_gap_ms: mean={mean(first_gaps):.1f} median={statistics.median(first_gaps):.1f} min={min(first_gaps):.1f} max={max(first_gaps):.1f}")
print(f"d_diff_ms: mean={mean(d_diff):.2f} max={max(d_diff):.2f}")
print(f"class counts: {dict(sorted(classes.items()))}")

print()
print("=" * 70)
print("FAST vs SLOW opening (dive-events)")
print("=" * 70)
rows = load("experiments/dive-events.csv")
fast = [r for r in rows if r["fast"] == "1"]
slow = [r for r in rows if r["fast"] == "0"]

def pct(sub):
    n = len(sub)
    d = sum(1 for r in sub if r["descending"] == "1")
    a = sum(1 for r in sub if r["away"] == "1")
    return n, d, a

print(f"total events: {len(rows)}")
for label, sub in [("FAST", fast), ("SLOW", slow)]:
    n, d, a = pct(sub)
    print(f"{label} openings: n={n}  descending={d}/{n} ({100*d/n:.1f}%)  away={a}/{n} ({100*a/n:.1f}%)")

print()
print("Interpretation (honest): these describe the event row's own movement/departure,")
print("not a strictly independent listener reply. See discoveries/listener-follow.md.")
