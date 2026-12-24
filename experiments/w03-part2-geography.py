#!/usr/bin/env python3
"""W03/T02 deep dive part 2 (development-row exploration, S01 public table).

PLAN written before this run (the corrected part-1 funnel counts were already
seen; every extension below is labeled EXPLORATORY in the output; frozen rules
-- is_regular/is_split5/opportunity definition/margin rule/AUC & rotation rule
-- are the corrected part-1 rules, unchanged).

The funnel is W03's rule as written: the regular-five opening gate belongs to
the PREVIOUS calls (already on the clock), not the two new calls (>=2 clicks
only). The earlier part-1 draft wrongly gated the new calls by regular-five;
since a split-five coda is never regular-opening, that draft's F0/F1 returned
0 joint by construction. Its claims that W03's funnel admits about 1.5% of
the public pairs and that the new-call gate prunes them 64-fold are
withdrawn. Corrected F0 admits 14 opportunities (the 13 S01 rows of
experiments/paired-starts.csv among them): 2/3 close and 0/11 far joint.

1. F2 independence baseline for the "joint close 29/324 vs far 21/583" bucket
   difference (the repo's own named W03 rival: shared bout transition where
   calls are denser): expected joint counts if the two new calls are
   split-five independently with the F2 role-marginal rates; Fisher one-sided
   close>far on the 2x2 (close/far x joint/not), no multiplicity guard.
2. Margin autopsy (frozen rule: margin = lag - ICI1 of the earlier start;
   negative = later voice began before click-two of the earlier could arrive
   on a direct path, W03's own discriminator, its events -115.5/-77.0/-48.7
   ms): F2 close pairs - negative share, share <= -50 ms, and the close/far
   sign tables. Strict funnel numbers are floors (n=14).
3. T02 on the usable sample (F2): outcome = later new call split-five;
   cue A = earlier new call split-five (a co-occurrence check, not a
   forecast: only 24 of the 169 split-five earlier calls finish before the
   later start); cue B = the named rival (previous calls of the two roles
   ended within 1.0 s). AUC each with AVERAGE RANKS for ties (file-order tie
   ranking manufactures a lead on binary cues), plus the within-REC rotation
   null for cue A (2000x, one-sided HIGH: p = fraction of shuffles with AUC
   >= observed). Part-1 frozen reading (A>B with p<0.05 = cue signal; B>=A =
   bout-density reading) applied exploratory.
4. Population base rates: split-five / regular-opening share of all 3840
   codas, split-five share among nClicks=5, two-voice REC counts.

Same S01 rows as W01, development and already scored dates pooled (part 5
splits them by date) (read: `Whale` REC-local annotator labels,
no IPI voice check). Not a held test, not a transfer, no post-outcome
threshold. Stdlib only, deterministic seed.
"""
import csv, math, random, statistics, sys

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

def is_regular(r):
    if ncl(r) < 5: return False
    sp = span5(r)
    if not (0.360 <= sp <= 0.600): return False
    g = ic(r); g4 = g[:4]
    if min(g4) <= 0: return False
    return max(g4) <= 1.5 * min(g4)

def is_split5(r):
    if ncl(r) != 5: return False
    g = ic(r)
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

def funnel(strict_prev):
    opps = []
    for rec in recs.values():
        labs = {}
        for r in rec: labs.setdefault(r["Whale"], []).append(r)
        tl = sorted(rec, key=to)
        for i in range(len(tl) - 1):
            a, b = tl[i], tl[i + 1]
            if a["Whale"] == b["Whale"]: continue
            if abs(to(a) - to(b)) > 1.5 or ncl(a) < 2 or ncl(b) < 2: continue
            pa = max([x for x in labs[a["Whale"]] if end(x) <= min(to(a), to(b))], key=to, default=None)
            pb = max([x for x in labs[b["Whale"]] if end(x) <= min(to(a), to(b))], key=to, default=None)
            if pa is None or pb is None: continue
            if to(a) - to(pa) > 16.0 or to(b) - to(pb) > 16.0: continue
            if strict_prev and not (is_regular(pa) and is_regular(pb)): continue
            opps.append((a, b))
    return opps

def buckets(opps):
    close, far = [], []
    for a, b in opps:
        joint = is_split5(a) and is_split5(b)
        (close if abs(to(a) - to(b)) <= 0.250 else far).append((a, b, joint))
    return close, far

def split5_rates(opps):
    a_s = sum(1 for a, b in opps if is_split5(a))
    b_s = sum(1 for a, b in opps if is_split5(b))
    n = len(opps)
    return a_s / max(1, n), b_s / max(1, n)

def fisher(c_j, c_nj, f_j, f_nj):
    def lc(nn, kk):
        if kk < 0 or kk > nn: return -1e300
        return math.lgamma(nn + 1) - math.lgamma(kk + 1) - math.lgamma(nn - kk + 1)
    n_c, n_f = c_j + c_nj, f_j + f_nj
    K = c_j + f_j
    N = n_c + n_f
    ps = [math.exp(lc(n_c, k) + lc(n_f, K - k) - lc(N, K)) for k in range(max(0, K - n_f), min(K, n_c) + 1)]
    po = sum(ps) or 1e-300
    obs_keys = range(c_j, min(K, n_c) + 1)
    k0 = max(0, K - n_f)
    tail = sum(ps[k - k0] for k in obs_keys)
    return tail / po

def midrank_auc(pairs):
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

def margin(a, b):
    if to(a) <= to(b):
        e, l = a, b
    else:
        e, l = b, a
    return abs(to(a) - to(b)) - ic(e)[0]

f0, f1 = funnel(True), funnel(False)
c2, f2b = buckets(f1)
o_jc = sum(1 for a, b, j in c2 if j)
o_jf = sum(1 for a, b, j in f2b if j)
ra, rb = split5_rates(f1)
n_c, n_f = len(c2), len(f2b)
ea = n_c * ra * rb
ef = n_f * ra * rb
print("== part-2: F2 geography, margins, base rates, T02 co-occurrence on n=%d (EXPLORATORY) ==" % (n_c + n_f))
print("F2: n=%d close=%d far=%d obs_joint_close=%d/%d(%.3f) obs_joint_far=%d/%d(%.3f)" % (
    len(f1), n_c, n_f, o_jc, n_c, o_jc / max(1, n_c), o_jf, n_f, o_jf / max(1, n_f)))
print("F2_independence: rate_a_split5=%.3f rate_b_split5=%.3f E_joint_close=%.2f E_joint_far=%.2f (obs %d / %d)" % (
    ra, rb, ea, ef, o_jc, o_jf))
print("F2_2x2_fisher_close_gt_far=%.4f (exploratory, no multiplicity guard)" % fisher(o_jc, n_c - o_jc, o_jf, n_f - o_jf))
neg = sum(1 for a, b, _ in c2 if margin(a, b) < 0)
neg50 = sum(1 for a, b, _ in c2 if margin(a, b) <= -0.050)
negf = sum(1 for a, b, _ in f2b if margin(a, b) < 0)
print("F2_margins: close_pairs=%d negative=%.3f(%d/%d) le_minus50ms=%.3f(%d/%d) | far_pairs=%d negative=%.3f(%d/%d)" % (
    n_c, neg / max(1, n_c), neg, n_c, neg50 / max(1, n_c), neg50, n_c,
    n_f, negf / max(1, n_f), negf, n_f))
print("F0_strict: n=%d close=%d far=%d joint_close=%d joint_far=%d (W03 as written: prev regular-five; new >=2 clicks)" % (
    len(f0), sum(1 for a, b in f0 if abs(to(a) - to(b)) <= 0.250), len(f0) - sum(1 for a, b in f0 if abs(to(a) - to(b)) <= 0.250),
    sum(1 for a, b in f0 if abs(to(a) - to(b)) <= 0.250 and is_split5(a) and is_split5(b)),
    sum(1 for a, b in f0 if abs(to(a) - to(b)) > 0.250 and is_split5(a) and is_split5(b))))

print("== population base rates ==")
tot = len(rows)
sp_tot = sum(1 for r in rows if is_split5(r))
reg_tot = sum(1 for r in rows if is_regular(r))
print("codas=%d split5=%d(%.4f) regular_opening=%d(%.4f)" % (tot, sp_tot, sp_tot / tot, reg_tot, reg_tot / tot))
n5 = sum(1 for r in rows if ncl(r) == 5)
sp5_n5 = sum(1 for r in rows if ncl(r) == 5 and is_split5(r))
print("nClicks=5: %d/%d (%.3f) of which split5 %.4f" % (n5, tot, n5 / tot, sp5_n5 / max(1, n5)))
rec2 = sum(1 for rec in recs.values() if len({r["Whale"] for r in rec}) >= 2 and all(len([x for x in rec if x["Whale"] == w]) >= 2 for w in {r["Whale"] for r in rec}) and sum(1 for w in {r["Whale"] for r in rec}) >= 2)
print("RECs_two_labels_each_ge2_codas=%d" % rec2)

print("== T02 co-occurrence check on F2 (EXPLORATORY, not a forecast: frozen rules; midrank ties; one-sided HIGH cue rotation) ==")
cue_rows = []
for a, b in f1:
    pa = max([x for x in recs[a["REC"]] if x["Whale"] == a["Whale"] and end(x) <= min(to(a), to(b))], key=to, default=None)
    pb = max([x for x in recs[a["REC"]] if x["Whale"] == b["Whale"] and end(x) <= min(to(a), to(b))], key=to, default=None)
    prox = (pa is not None and pb is not None and abs(end(pa) - end(pb)) <= 1.0)
    cue_rows.append((1 if is_split5(a) else 0, 1 if prox else 0, 1 if is_split5(b) else 0))
print("cue_rows=%d" % len(cue_rows))
auc_a = midrank_auc([(d[0], d[2]) for d in cue_rows])
auc_b = midrank_auc([(d[1], d[2]) for d in cue_rows])
by_rec = {}
for (a, b), row in zip(f1, cue_rows):
    by_rec.setdefault(a["REC"], []).append(row)
def cue_rot_ge(cue_idx, obs, nperm=NPERM):
    rng = random.Random(SEED + 7 + cue_idx)
    hs = 0
    for _ in range(nperm):
        flat = []
        for rs in by_rec.values():
            cs = [r[cue_idx] for r in rs]
            rng.shuffle(cs)
            flat.extend((cs[i], rs[i][2]) for i in range(len(rs)))
        a = midrank_auc(flat)
        if a >= obs: hs += 1
    return hs / nperm
pa = cue_rot_ge(0, auc_a)
pb = cue_rot_ge(1, auc_b)
print("n=%d cueA_earlier_split5 AUC=%.3f p_rot=%.3f | cueB_prev_ends_1s AUC=%.3f p_rot=%.3f | reading=%s" % (
    len(cue_rows), auc_a, pa, auc_b, pb,
    "cueA_signal" if auc_a > auc_b and pa < 0.05 else ("cueB_rival_ge_cueA_shared_bout_density" if auc_b >= auc_a else "no_clear_order")))
print("lag_rank_note: part 1 prints the lag AUC (0.358, one-sided LOW, none of 2000 within-REC shuffles as low; joint changes have shorter lags). A negative margin follows from a short lag plus the split-five first gap, so the margin adds no evidence beyond the lag (#778).")
print("EXPLORATORY_LABEL: computed after the corrected part-1 funnel was seen; rules are the corrected part-1 rules; not a held test, not a transfer; `Whale` = REC-local annotator label, no IPI voice check; development and already scored dates pooled here, split with two-tag copies removed in w03-part5-date-split.py.")
