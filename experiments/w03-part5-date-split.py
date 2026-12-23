#!/usr/bin/env python3
"""W03 part 5: the public F2 pairs split by recording date, with two-tag copies
removed. Written after review of #1258; exploratory. Development and already
scored dates are reported separately.

Usage (stdlib only, Python 3.9+):
  python3 -I experiments/w03-part5-date-split.py \
      "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"

Inputs: the two S01 files pinned in experiments/inputs.sha256. Both SHA-256
values are checked before parsing.

Dating. The dialogue table has no date column. Every dialogue coda is matched
to the public coda table on nClicks and its first gaps (ICI1..ICI9, rounded to
1 ms). A coda that matches rows of exactly one date votes for that date. Each
tag (`swNNNx`, the REC prefix) takes the date of its votes; the script stops if
any tag has votes for two dates. The derived map must equal the committed
experiments/s01-recording-dates.tsv, which this script reads and checks.

Groups. Development dates are before 2015-04-01; the six dates from 2015-04-01
on are already scored (experiments/README.md, "Which recordings count").

F2 population. The part-1/part-2 F2 rule, unchanged: two consecutive starts in
one REC from different Whale labels, at most 1.5 s apart, each new call >= 2
clicks; each label's previous call finished before both starts and began
within 16 s of its own next start (no regular-opening gate). Close = lag <=
250 ms. Joint = both new calls split-five.

Two-tag copies. One exchange can be annotated on two tags of the same date
with different clocks, so start times cannot be compared. A pair duplicates an
earlier-kept pair when both are on the same date but on different tags, and
the earlier new calls and the later new calls each have equal nClicks and all
click gaps within 3 ms. Pairs are visited in (tag, REC, start) order and the
first view is kept. A 2 ms tolerance (W01's rule) is printed as a
sensitivity. Every removed pair is listed.

Fisher p is one-sided (close joint share greater than far).
"""
import csv, hashlib, math, os, re, sys
from collections import Counter, defaultdict

SHA = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
DEV_BOUNDARY = "2015-04-01"
TOL, TOL_SENS = 0.003, 0.002
MAP_TSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "s01-recording-dates.tsv")

if len(sys.argv) != 3:
    raise SystemExit("usage: w03-part5-date-split.py DIALOGUES_CSV DOMINICA_CODAS_CSV")
for path in sys.argv[1:]:
    name = os.path.basename(path)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    if SHA.get(name) != digest:
        raise SystemExit("SHA-256 mismatch for %s: %s" % (name, digest))

# ---- dialogue rows and the F2 rule (same as parts 1-2) ----
def gap(r, k):
    try: return float(r.get("ICI%d" % k, "") or 0)
    except ValueError: return 0.0
def ncl(r): return int(float(r["nClicks"]))
def to(r): return float(r["TsTo"])
def end(r): return to(r) + float(r["Duration"])
def tag(r): return re.match(r"sw\d+[a-z]", r["REC"]).group(0)
def is_split5(r):
    if ncl(r) != 5: return False
    g = [gap(r, i) for i in range(1, 5)]
    return (0.200 <= g[0] <= 0.320 and 0.200 <= g[1] <= 0.320 and
            0.100 <= g[2] <= 0.200 and 0.100 <= g[3] <= 0.200 and
            g[0] + g[1] >= 1.4 * (g[2] + g[3]))

rows = list(csv.DictReader(open(sys.argv[1], newline="")))
recs = defaultdict(list)
for r in rows: recs[r["REC"]].append(r)
for k in recs: recs[k].sort(key=to)

def prev_of(calls, t):
    return max((x for x in calls if end(x) <= t), key=to, default=None)

f2 = []
for rec in recs.values():
    by_label = defaultdict(list)
    for r in rec: by_label[r["Whale"]].append(r)
    for a, b in zip(rec, rec[1:]):
        if a["Whale"] == b["Whale"] or abs(to(a) - to(b)) > 1.5 or ncl(a) < 2 or ncl(b) < 2:
            continue
        t0 = min(to(a), to(b))
        pa, pb = prev_of(by_label[a["Whale"]], t0), prev_of(by_label[b["Whale"]], t0)
        if pa is None or pb is None or to(a) - to(pa) > 16.0 or to(b) - to(pb) > 16.0:
            continue
        f2.append((a, b))

def close(o): return abs(to(o[0]) - to(o[1])) <= 0.250
def joint(o): return is_split5(o[0]) and is_split5(o[1])

# ---- date map from the public coda table ----
def norm_date(s):
    d, m, y = re.split(r"[/-]", s.strip())
    return "%s-%02d-%02d" % (y, int(m), int(d))
def key(n, gaps): return (n, tuple(round(x, 3) for x in gaps[:min(n - 1, 9)]))

dates_of = defaultdict(set)
for c in csv.DictReader(open(sys.argv[2], newline="", encoding="utf-8-sig")):
    n = int(c["nClicks"])
    dates_of[key(n, [float(c["ICI%d" % i]) for i in range(1, 10)])].add(norm_date(c["Date"]))

votes = defaultdict(Counter)
for r in rows:
    ds = dates_of.get(key(ncl(r), [gap(r, i) for i in range(1, 10)]), set())
    votes[tag(r)][next(iter(ds)) if len(ds) == 1 else ("ambiguous" if ds else "unmatched")] += 1

date_of_tag = {}
print("== tag -> date map from DominicaCodas.csv (gap matching) ==")
print("tag\tdate\tmatched\tunmatched\tambiguous")
for t in sorted(votes):
    v = votes[t]
    ds = [d for d in v if d not in ("ambiguous", "unmatched")]
    if len(ds) != 1:
        raise SystemExit("tag %s has votes for %s" % (t, ds))
    date_of_tag[t] = ds[0]
    print("%s\t%s\t%d\t%d\t%d" % (t, ds[0], v[ds[0]], v["unmatched"], v["ambiguous"]))
committed = {}
for line in open(MAP_TSV, newline=""):
    p = line.rstrip("\n").split("\t")
    if p[0] != "tag" and len(p) >= 2: committed[p[0]] = p[1]
print("tags=%d dates=%d dialogue_rows=%d; committed map %s" % (
    len(date_of_tag), len(set(date_of_tag.values())), len(rows),
    "matches (%d/%d tags)" % (len(committed), len(date_of_tag)) if committed == date_of_tag else "DIFFERS"))
if committed != date_of_tag:
    raise SystemExit("experiments/s01-recording-dates.tsv differs from the derived map")

def date(o): return date_of_tag[tag(o[0])]
def group(d): return "development" if d < DEV_BOUNDARY else "already_scored"

# ---- two-tag copies ----
def same_coda(x, y, tol):
    return ncl(x) == ncl(y) and all(abs(gap(x, i) - gap(y, i)) < tol for i in range(1, ncl(x)))
def dedup(pairs, tol):
    kept, dropped = [], []
    for o in sorted(pairs, key=lambda o: (tag(o[0]), o[0]["REC"], to(o[0]))):
        hit = next((k for k in kept if date(k) == date(o) and tag(k[0]) != tag(o[0])
                    and same_coda(k[0], o[0], tol) and same_coda(k[1], o[1], tol)), None)
        if hit: dropped.append((o, hit))
        else: kept.append(o)
    return kept, dropped

def fisher_gt(cj, cn, fj, fn):
    def lc(n, k): return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    K, N = cj + fj, cn + fn
    lo, hi = max(0, K - fn), min(K, cn)
    p = [math.exp(lc(cn, k) + lc(fn, K - k) - lc(N, K)) for k in range(lo, hi + 1)]
    return sum(p[cj - lo:]) / sum(p)

def summary(pairs):
    c = [o for o in pairs if close(o)]; f = [o for o in pairs if not close(o)]
    cj, fj = sum(map(joint, c)), sum(map(joint, f))
    return len(pairs), cj, len(c), fj, len(f), fisher_gt(cj, len(c), fj, len(f))

def report(label, pairs):
    print("== %s ==" % label)
    print("%-16s %5s %14s %14s %8s" % ("group", "pairs", "close joint", "far joint", "Fisher"))
    for g in ("development", "already_scored"):
        n, cj, cn, fj, fn, p = summary([o for o in pairs if group(date(o)) == g])
        print("%-16s %5d %8d/%-5d %8d/%-5d %8.4f" % (g, n, cj, cn, fj, fn, p))
    n, cj, cn, fj, fn, p = summary(pairs)
    print("%-16s %5d %8d/%-5d %8d/%-5d %8.4f  (pooled, reference only)" % ("all", n, cj, cn, fj, fn, p))

report("F2 pairs, every tag view counted", f2)
kept, dropped = dedup(f2, TOL)
report("F2 pairs, two-tag copies removed (gaps within 3 ms)", kept)
kept2, dropped2 = dedup(f2, TOL_SENS)
print("sensitivity at 2 ms: removed %d pairs (%d joint); development %d/%d close vs %d/%d far; already scored %d/%d vs %d/%d" % (
    (len(dropped2), sum(joint(o) for o, _ in dropped2)) +
    summary([o for o in kept2 if group(date(o)) == "development"])[1:5] +
    summary([o for o in kept2 if group(date(o)) == "already_scored"])[1:5]))

print("== counts by date (all views | copies removed at 3 ms) ==")
print("%-10s %-14s %-6s %-12s %-12s | %-6s %-12s %-12s" % (
    "date", "group", "pairs", "close joint", "far joint", "pairs", "close joint", "far joint"))
for d in sorted(set(map(date, f2))):
    a = summary([o for o in f2 if date(o) == d]); b = summary([o for o in kept if date(o) == d])
    print("%-10s %-14s %-6d %-12s %-12s | %-6d %-12s %-12s" % (
        d, group(d), a[0], "%d/%d" % a[1:3], "%d/%d" % a[3:5], b[0], "%d/%d" % b[1:3], "%d/%d" % b[3:5]))
print("joint changes on 2015-03-02 (one tag, sw061b): %d of %d" % (
    sum(joint(o) for o in f2 if date(o) == "2015-03-02"), sum(map(joint, f2))))
n, cj, cn, fj, fn, p = summary([o for o in kept if group(date(o)) == "development" and date(o) != "2015-03-02"])
print("development without 2015-03-02, copies removed: %d pairs, close joint %d/%d vs far %d/%d, Fisher %.4f" % (n, cj, cn, fj, fn, p))

print("== two-tag copies removed at 3 ms: %d pairs, %d joint ==" % (len(dropped), sum(joint(o) for o, _ in dropped)))
for o, k in dropped:
    print("  %s %s %.3f/%.3f  copy of  %s %.3f/%.3f" % (
        date(o), o[0]["REC"], to(o[0]), to(o[1]), k[0]["REC"], to(k[0]), to(k[1])))
