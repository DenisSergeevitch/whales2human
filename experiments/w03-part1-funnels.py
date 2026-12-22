#!/usr/bin/env python3
"""Deep single-topic pass: T02/W03 joint rhythm switch on the PUBLIC S01 table.

PLAN. The first version was written before its first run. Review of #1258
then changed two rules, and every number this file prints comes from the
corrected version: the regular-five gate moved from the two new calls to the
previous calls, as W03 states it, and the cue-A comparison became a
co-occurrence check with average ranks for ties, not a T02 forecast. The
outcomes of the first version had been seen when these changes were made.

Recon already seen (structure, not test outcomes): schema
(REC, nClicks, Duration, ICI1..ICI28, Whale, TsTo); 219 RECs; 124 RECs where
two Whale labels each have >=2 codas (3411 codas inside those); TsTo monotonic
per REC; inter-coda lags median 3.46 s, 31.5% within 1.5 s; nClicks=5
dominates (2949/3840). Var `Whale` = REC-local annotator label (no IPI voice
check as on tags) -- stated limit, not hidden.

Definitions copied verbatim in spirit from discoveries/paired-starts.md
(W03) and used UNCHANGED:
  regular opening: >=5 clicks; span of first five clicks (ICI1+ICI2+ICI3+ICI4)
  in [0.360, 0.600] s; longest of first four gaps <= 1.5 x shortest.
  split-five: exactly 5 clicks; ICI1, ICI2 in [0.200, 0.320]; ICI3, ICI4 in
  [0.100, 0.200]; (ICI1+ICI2) >= 1.4*(ICI3+ICI4).
  opportunity (W03 as written): in one REC two consecutive combined-timeline
  starts with different Whale labels no more than 1.5 s apart (nothing
  between them); each label's immediately previous call finished before both
  starts, began within 16 s of its own next start, and opened with five
  regular clicks; each new call has >=2 clicks. NOTE: the regular-five
  opening gate belongs to the PREVIOUS calls (the calls already on the
  clock), NOT the two new calls. The new calls only need >=2 clicks. A coda
  that is split-five is never regular-opening (split-five spans are short),
  so demanding regular-five of the NEW calls would make joint split-five
  switches impossible by construction; that gate is therefore absent here.

STAGES FUNNEL (printed, every gate counted) -- W03's rule plus ONE frozen
relaxation so a small count cannot hide which gate starves it:
  F0 strict = W03 as written (prev calls regular-five; new calls >=2 clicks).
  F2 relax = also drop the "previous call opened regular-five" gate (keep
  cross-label <=1.5 s adjacency and prev-finished/16 s; new calls >=2 clicks).
  For each funnel: opportunities, joint split-five switches (both new calls
  split-five) by lag bucket (<=0.250 s vs farther), share, and the within-REC
  rotation null on the LAG AUC (rotate the joint-change labels cyclically
  across that REC's opportunities, counts per REC fixed, 2000x). The lag AUC
  is computed with AVERAGE RANKS for ties. Direction: a LOW lag AUC means
  joint changes carry SHORTER lags; the one-sided null counts rotated AUCs as
  low as the observed one (a funnel that admits ~nothing is uninformative).

Margins (frozen rule): margin = lag - ICI1 of the earlier start (gap that
ends at that call's click two; direct paths, ~0 travel). Negative = the later
voice began before click two of the earlier could arrive. Report the
negative-margin share on the F2 close pairs (the populated bucket) and on the
F0 strict floor, descriptive.

Co-occurrence check (the repo's T02 question, scored here as co-occurrence,
NOT a forecast). A forecast would need the earlier new call to have finished
before the later start. On F2 that holds for only 24 of the 169 split-five
earlier calls (printed below), so cue A is mostly not known before the
outcome. Those 24 cases are printed separately as a floor.
  outcome = the LATER new call is split-five (joint change).
  cue A = the EARLIER new call opened split-five.
  cue B (named rival in paired-starts.md: "both voices switching at a shared
  bout transition, where calls are also denser") = the two previous calls
  ended within 1.0 s of each other (prev-end proximity).
  Compare AUC(cue A) vs AUC(cue B) over the F2 opportunities (the usable
  sample; F0 is a 14-row floor) with AVERAGE RANKS for ties, plus the
  within-REC rotation null for cue A (2000x, counts fixed, one-sided high:
  p = fraction of shuffles with AUC >= observed). Frozen reading: A>B with
  p<0.05 would be a cue signal; B>=A says the joint change is bout-density,
  not a rhythm dialogue; either is recorded. Not a held forecast.

All of this is development-row exploration (same public table W01 was chosen
on), not a held test, not a transfer, label-level not voice-verified; every
number out of this file is labeled that way. No threshold is chosen after
seeing any outcome.
"""
import csv, random, statistics, sys

CSV = sys.argv[1] if len(sys.argv) > 1 else ""
if not CSV:
    raise SystemExit("pass the pinned public S01 dialogue CSV path as argv[1] (experiments/README.md Start with one file)")
SEED, NPERM = 20261222, 2000

def f(row, k):
    try: return float(row.get("ICI%d" % k, "") or 0)
    except Exception: return 0.0
def ic(row, n=6): return [f(row, i) for i in range(1, n + 1)]
def ncl(row):
    try: return int(float(row["nClicks"]))
    except Exception: return 0
def span5(row): return sum(ic(row)[:4])
def to(row): return float(row["TsTo"])
def end(row): return to(row) + float(row["Duration"])

def is_regular(row):
    if ncl(row) < 5: return False
    sp = span5(row)
    if not (0.360 <= sp <= 0.600): return False
    g = ic(row)
    g4 = g[:4]
    if min(g4) <= 0: return False
    return max(g4) <= 1.5 * min(g4)

def is_split5(row):
    if ncl(row) != 5: return False
    g = ic(row)
    if len(g) < 4: return False
    if not (0.200 <= g[0] <= 0.320): return False
    if not (0.200 <= g[1] <= 0.320): return False
    if not (0.100 <= g[2] <= 0.200): return False
    if not (0.100 <= g[3] <= 0.200): return False
    return (g[0] + g[1]) >= 1.4 * (g[2] + g[3])

rows = list(csv.DictReader(open(CSV, newline="")))
recs = {}
for r in rows: recs.setdefault(r["REC"], []).append(r)
for k in recs: recs[k].sort(key=to)

def prev_of(label_list, start):
    mine = [x for x in label_list if end(x) <= start]
    return max(mine, key=to) if mine else None

# ---- funnels: W03's rule (prev calls regular-five; new calls >=2 clicks) ----
def funnel(strict_prev):
    opps = []
    for rec in recs.values():
        bylab = {}
        for r in rec: bylab.setdefault(r["Whale"], []).append(r)
        timeline = sorted(rec, key=to)
        for i in range(len(timeline) - 1):
            a, b = timeline[i], timeline[i + 1]
            if a["Whale"] == b["Whale"]: continue
            if abs(to(a) - to(b)) > 1.5 or ncl(a) < 2 or ncl(b) < 2: continue
            pa = prev_of(bylab[a["Whale"]], min(to(a), to(b)))
            pb = prev_of(bylab[b["Whale"]], min(to(a), to(b)))
            if pa is None or pb is None: continue
            if to(a) - to(pa) > 16.0 or to(b) - to(pb) > 16.0: continue
            if strict_prev and not (is_regular(pa) and is_regular(pb)): continue
            opps.append((a, b))
    return opps

def midrank_auc(pairs):
    """AUC with average (mid) ranks for tied cue values -- file-order tie
    ranking would manufacture a lead on binary cues."""
    n = len(pairs)
    if n == 0: return 0.0
    order = sorted(range(n), key=lambda i: pairs[i][0])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and pairs[order[j + 1]][0] == pairs[order[i]][0]:
            j += 1
        avg = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    n1 = sum(1 for _, y in pairs if y == 1)
    n0 = n - n1
    if not n1 or not n0: return 0.0
    s = sum(r for (_, y), r in zip(pairs, ranks) if y == 1)
    return (s - n1 * (n1 + 1) / 2) / (n1 * n0)

def joint_stats(opps):
    if not opps: return 0, 0, 0, 0, 0, 0.0, [], []
    close, far = [], []
    for a, b in opps:
        lag = abs(to(a) - to(b))
        joint = is_split5(a) and is_split5(b)
        (close if lag <= 0.250 else far).append((lag, joint))
    jc = sum(1 for _, j in close if j)
    jf = sum(1 for _, j in far if j)
    pairs = [(l, 1) for l, j in close if j] + [(l, 0) for l, j in close if not j] + \
            [(l, 1) for l, j in far if j] + [(l, 0) for l, j in far if not j]
    auc = midrank_auc(pairs)
    joint_lags = [l for l, j in close if j] + [l for l, j in far if j]
    non_lags = [l for l, j in close if not j] + [l for l, j in far if not j]
    return len(opps), len(close), len(far), jc, jf, auc, joint_lags, non_lags

def lag_rot_p(opps, auc0):
    """REC-preserved cyclic rotation of the joint label over each REC's opps;
    one-sided LOW: p = fraction of shuffles with lag AUC <= observed (joint
    changes with shorter lags)."""
    rng = random.Random(SEED)
    byrec = {}
    for a, b in opps:
        byrec.setdefault(a["REC"], []).append((abs(to(a) - to(b)), is_split5(a) and is_split5(b)))
    if not byrec: return 1.0
    hits = 0
    for _ in range(NPERM):
        ranked = []
        for rec, lst in byrec.items():
            labs = [1 if j else 0 for _, j in lst]
            rng.shuffle(labs)
            for (lag, _), lab in zip(lst, labs):
                ranked.append((lag, lab))
        auc = midrank_auc(ranked)
        if auc <= auc0: hits += 1
    return hits / NPERM

print("== funnel (W03 rule: prev calls regular-five; new calls >=2 clicks) ==")
for name, fh in (("F0 strict (W03 as written)", funnel(True)),
                 ("F2 relax prev-regular gate", funnel(False))):
    nopp, nc, nf, jc, jf, auc, jl, nl = joint_stats(fh)
    prow = lag_rot_p(fh, auc)
    medj = statistics.median(jl) * 1000 if jl else 0.0
    medn = statistics.median(nl) * 1000 if nl else 0.0
    print("%-32s opps=%4d close=%3d far=%3d joint_close=%d joint_far=%d AUC=%.3f p_rot=%.3f med_joint_lag=%d ms med_non_lag=%d ms %s" % (
        name, nopp, nc, nf, jc, jf, auc, prow, int(medj), int(medn),
        "FAIL_frozen_rule(p>=.05_or_AUC<.75)" if prow >= 0.05 or auc < 0.75 else "AUC_above_floor_counts_only"))

# ---- margins (frozen rule) on F2 close pairs (populated bucket) and F0 floor ----
f2 = funnel(False)
f2_close = [(a, b) for a, b in f2 if abs(to(a) - to(b)) <= 0.250]
f2_far = [(a, b) for a, b in f2 if abs(to(a) - to(b)) > 0.250]
f0 = funnel(True)
f0_close = [(a, b) for a, b in f0 if abs(to(a) - to(b)) <= 0.250]
def neg_margin_pairs(pairs):
    return sum(1 for a, b in pairs if (abs(to(a) - to(b)) - ic(a)[0]) < 0)
print("== margins (frozen): did the later voice start before click two could arrive ==")
print("F2_close_pairs=%d negative_margin=%d/%d(%.3f) le_minus50ms=%d/%d(%.3f) | F2_far negative=%d/%d(%.3f)" % (
    len(f2_close), neg_margin_pairs(f2_close), len(f2_close), neg_margin_pairs(f2_close) / max(1, len(f2_close)),
    sum(1 for a, b in f2_close if (abs(to(a) - to(b)) - ic(a)[0]) <= -0.050), len(f2_close),
    sum(1 for a, b in f2_close if (abs(to(a) - to(b)) - ic(a)[0]) <= -0.050) / max(1, len(f2_close)),
    neg_margin_pairs(f2_far), len(f2_far), neg_margin_pairs(f2_far) / max(1, len(f2_far))))
print("F0_strict_floor: opps=%d close=%d far=%d joint_close=%d joint_far=%d (floor, n=%d)" % (
    len(f0), len(f0_close), len(f0) - len(f0_close),
    sum(1 for a, b in f0_close if is_split5(a) and is_split5(b)),
    sum(1 for a, b in f0 if abs(to(a) - to(b)) > 0.250 and is_split5(a) and is_split5(b)), len(f0)))

# ---- co-occurrence check on F2 (usable sample) with average ranks (NOT a T02 forecast) ----
# A cue-A forecast would need the earlier call finished before the later start;
# over F2 that holds for only 24 of the 169 split-five earlier calls, so cue A
# is a co-occurrence count here, not a forecast (restricted floor printed too).
n_sp5_earlier = sum(1 for a, b in f2 if is_split5(a))
n_finished = sum(1 for a, b in f2 if is_split5(a) and end(a) <= to(b))
print("== co-occurrence check (frozen), not a T02 forecast: earlier call's split-five shape carries no pre-later-start info for %d of %d split-five earlier calls (only %d finished by the later start) ==" % (n_sp5_earlier - n_finished, n_sp5_earlier, n_finished))
def cue_rows(opps):
    data = []
    for a, b in opps:
        pa = prev_of([x for x in recs[a["REC"]] if x["Whale"] == a["Whale"]], min(to(a), to(b)))
        pb = prev_of([x for x in recs[a["REC"]] if x["Whale"] == b["Whale"]], min(to(a), to(b)))
        prox = (pa is not None and pb is not None and abs(end(pa) - end(pb)) <= 1.0)
        data.append((1 if is_split5(a) else 0, 1 if prox else 0, 1 if is_split5(b) else 0))
    return data
data = cue_rows(f2)
auc_a = midrank_auc([(d[0], d[2]) for d in data])
auc_b = midrank_auc([(d[1], d[2]) for d in data])
# restricted to the cases where the earlier call had finished before the later start
restrict_rows = cue_rows([(a, b) for a, b in f2 if is_split5(a) and end(a) <= to(b)])
if len(restrict_rows) >= 2 and sum(1 for d in restrict_rows if d[2]) >= 1 and sum(1 for d in restrict_rows if not d[2]) >= 1:
    ra = midrank_auc([(d[0], d[2]) for d in restrict_rows])
    print("restricted-to-already-heard n=%d cueA AUC=%.3f (floor, n too small to rank)" % (len(restrict_rows), ra))
else:
    print("restricted-to-already-heard n=%d (floor, cannot rank)" % len(restrict_rows))
byrec = {}
for (a, b), d in zip(f2, data): byrec.setdefault(a["REC"], []).append(d)
def cue_rot_ge(cue_idx, obs):
    rng = random.Random(SEED + 2 + cue_idx)
    hs = 0
    for _ in range(NPERM):
        ranked = []
        for ds in byrec.values():
            cs = [d[cue_idx] for d in ds]
            rng.shuffle(cs)
            ranked.extend((cs[i], ds[i][2]) for i in range(len(ds)))
        a = midrank_auc(ranked)
        if a >= obs: hs += 1
    return hs / NPERM
pa = cue_rot_ge(0, auc_a)
pb = cue_rot_ge(1, auc_b)
print("n=%d cueA_earlier_split5 AUC=%.3f p_rot=%.3f (co-occurrence, not a forecast) | cueB_prev_ends_within_1s AUC=%.3f p_rot=%.3f | reading=%s" % (
    len(data), auc_a, pa, auc_b, pb,
    "cueA_ranks_above_rival" if auc_a > auc_b and pa < 0.05 else
    ("cueB_rival_ge_cueA_shared_bout_density" if auc_b >= auc_a else "no_signal")))
print("cueA_forecast_note: cue A would only be a forecast where the earlier call finished by the later start (%d of %d split-five earlier calls on F2). Over all F2 it is a co-occurrence count, deliberately NOT labelled a T02 forecast." % (n_finished, n_sp5_earlier))
print("frozen_note: exploratory, development and already scored S01 dates pooled here (see w03-part5-date-split.py for the split); `Whale` is a REC-local annotator label, no IPI voice check; not a held test, not a transfer. Rules corrected after review of #1258: regular-five gate on the previous calls (W03 as written), cue A scored as co-occurrence with average ranks.")
