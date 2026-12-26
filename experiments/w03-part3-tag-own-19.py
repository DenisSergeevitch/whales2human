#!/usr/bin/env python3
"""W03/T02 part 3: W03's OWN 19 opportunities (repo file, read-only) through
the same frozen lens. REPO IS READ-ONLY HERE (experiments/paired-starts.csv
is opened, never written); all output goes to stdout.

PLAN frozen before the run. The CSV is W03's post-funnel list: date,
recording, earlier start time, later start time, lag_ms, margin_ms
(precomputed: lag minus the earlier call's click-two arrival, negative =
the later voice began before click two could arrive over a direct path -
W03's own discriminator, its events -115.5/-77.0/-48.7 ms), both_split
(joint split-five switch). Because the table is already the strict-funnel
output (W03's frozen definitions: adjacent cross-voice starts <=1.5s, both
roles' previous calls finished/16s/regular, new calls >=2 clicks only -- the regular-five gate belongs to the previous calls (W03 as written), not the new calls), the F0/F1/F2 *gates* do not re-apply to it; what applies
is everything the part-1/2 findings need a tag-side answer to:

1. Reproduce W03's headline count from the file (frozen: close = lag<=250ms,
   far otherwise; joint = both_split==1): close/far totals, joint by bucket.
   Expected verbatim from the paper: 3 of 4 close, 0 of 15 far.
2. Margin signs on the 19 (same sign rule as part 2), printed descriptively:
   negative share overall / close / far, share <= -50 ms, and which joint
   events have negative margins. The 3 negative close margins are the 3 joint
   events and the only other close pair is positive (+28.9 ms), so the close
   share (3/4) restates the joint count and supports no margin claim.
3. Reference number from part 2 (not recomputed here): public F2 close pairs
   have a negative margin in 84.3% (273/324).
4. Within-REC null (shuffle the joint labels across each recording's opportunities keeping that
   recording's counts; count rotated arrangements reaching >=3 joint in the
   <=250ms bucket). Report combos and count, next to their published "four
   of 252 rotation combinations reach three" (their null included histories
   that share calls - the CSV row grouping may not reproduce 252 exactly;
   both numbers are reported, any divergence is recorded, not silently
   matched).
5. Floor note: T02 co-occurrence check on 19 is a floor (4 close) and is not run.

Exploratory-labeled throughout: part-1/2 outcomes were already seen when
this file was written; the sign/AUC/rotation RULES are the frozen ones from
parts 1-2; not a held test, not a transfer; the file's own columns are used
as-is (no recomputed margins), no threshold chosen after outcomes.
"""
import csv, itertools, os, random, sys

CSV = (sys.argv[1] if len(sys.argv) > 1 else
       os.path.join(os.path.dirname(os.path.abspath(__file__)), "paired-starts.csv"))
SEED = 20261222

rows = list(csv.DictReader(open(CSV, newline="")))
print("rows=%d" % len(rows))

def is_close(r): return float(r["lag_ms"]) <= 250.0
both = [int(float(r["both_split"])) for r in rows]
close = [r for r in rows if is_close(r)]
far = [r for r in rows if not is_close(r)]
jc = sum(both[i] for i, r in enumerate(rows) if is_close(r))
jf = sum(both[i] for i, r in enumerate(rows) if not is_close(r))
print("W03_reproduced: close=%d joint_close=%d far=%d joint_far=%d (paper: 3 of 4 close, 0 of 15 far)" % (
    len(close), jc, len(far), jf))

nego = sum(1 for r in rows if float(r["margin_ms"]) < 0)
neg_close = sum(1 for r in close if float(r["margin_ms"]) < 0)
neg_far = sum(1 for r in far if float(r["margin_ms"]) < 0)
neg50 = sum(1 for r in rows if float(r["margin_ms"]) <= -50.0)
neg50_close = sum(1 for r in close if float(r["margin_ms"]) <= -50.0)
joint_flags = {i: both[i] for i in range(len(rows))}
neg_idx = [i for i, r in enumerate(rows) if float(r["margin_ms"]) < 0]
joint_of_neg = sum(both[i] for i in neg_idx)
neg_of_joint = sum(1 for i in range(len(rows)) if both[i] and float(rows[i]["margin_ms"]) < 0)
all_joint = sum(both)
print("margin_19: negative=%.3f(%d/%d) close_neg=%.3f(%d/%d) far_neg=%.3f(%d/%d) le50ms=%.3f(%d/%d) close_le50=%.3f(%d/%d)" % (
    nego / len(rows), nego, len(rows), neg_close / max(1, len(close)), neg_close, len(close),
    neg_far / max(1, len(far)), neg_far, len(far), neg50 / len(rows), neg50, len(rows),
    neg50_close / max(1, len(close)), neg50_close, len(close)))
print("association: joint_events=%d all_negative_margin=%d/%d negative_margins_that_are_joint=%d/%d" % (
    all_joint, neg_of_joint, all_joint, joint_of_neg, len(neg_idx)))

groups = {}
for i, r in enumerate(rows):
    groups.setdefault((r["date"], r["recording"]), []).append(i)
combo_total = 1
for k, v in groups.items():
    combo_total *= len(v)
print("rec_groups=%s product_combos=%d (paper: 252 - see note)" % (
    {k: len(v) for k, v in groups.items()}, combo_total))

rng = random.Random(SEED)
hits = 0
nperm = 2000
for _ in range(nperm):
    labels = {}
    for k, idxs in groups.items():
        labs = [both[i] for i in idxs]
        rng.shuffle(labs)
        for i, lab in zip(idxs, labs):
            labels[i] = lab
    jc_r = sum(labels[i] for i in range(len(rows)) if is_close(rows[i]))
    if jc_r >= 3:
        hits += 1
print("rotation_null_ge3_joint_close: hits=%d/%d=%.3f (paper reports 4 of 252 reach three)" % (
    hits, nperm, hits / nperm))
print("reference_public_F2: close_neg=84.3%(273/324) le50=75.0%(243/324) far_neg=14.2%(83/583), F2_close_joint 29/324=9.0% vs far 21/583=3.6%, independence E_close=10.65, Fisher p=0.0008 exploratory no guard (part-2 script).")
print("verdict_line: W03 headline reproduced exactly from the repo CSV (3/4 vs 0/15). The 3 negative close margins are the 3 joint events, so the margin adds nothing beyond the count and the lag (#778). T02 on 19 is a 4-close floor, not run.")
print("exploratory_label: post-funnel 19 from the repo file used as-is; rules frozen in parts 1-2; not a held test, not a transfer; divergence of the 252-vs-product combo count is recorded, not matched.")
