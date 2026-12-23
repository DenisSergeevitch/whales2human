"""T-27 independent check. Reimplements the decisive counts from the frozen plan.

Written by the checking agent of the workflow from the frozen plan
(experiments/role-from-voice-plan.md, commit 6bc0b7d) and the raw CSV, before
it read role_from_voice.py. Added to the repository unchanged below this
docstring. Standard library only; it does not check the SHA-256 (the main
script does).

  python3 -I experiments/role_from_voice_check.py "$D/S01/DominicaCodas.csv"

Expected: AUC 0.7111, within-unit perm 62/360, pooled MW 240/2002,
LOUO sens 4/5 spec 7/9 BA 0.7889, guard AUC 0.7778 (5 vs 9), c* 4.337,
B specificity 8/10, drop unit F/J/U 0.667/0.917/0.571.

The last block (pair split) was appended in review on 2026-12-20, after the
outcome was known, by the revising agent, not by the checking agent. It is
descriptive and expects: pooled 32/45, same-unit 12/15 (F 7/8, J 1/3, U 4/4),
cross-unit 20/30.
"""
import csv, collections, itertools, math, sys, statistics
path = sys.argv[1]
rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
def year(d): return int(d[-4:])
def era(d):
    y = year(d); return 'old' if y <= 2010 else ('late' if y >= 2014 else None)
def dkey(d):  # normalised date
    s = d.replace('-', '/'); dd, mm, yy = s.split('/'); return f'{yy}-{mm}-{dd}'
IMM_OLD = {'5703':'Thumb','5727':'Scar','5978':'Oedipus','6035':'Spoon','6058':'Canopener'}
AD_OLD = {'5722':'Fingers','5560':'Pinchy','5561':'Mysterio','5130':'PuzzlePiece','5563':'Quasimodo',
          '5987':'Jocasta','5979':'Sophocles','5981':'Laius','5151':'Fork','5562':'Knife',
          '5586':'Atwood','5720':'FruitSalad','5712':'LadyOracle'}
AD_LATE = {'5586','5151','5560','5759','5979','5987','5981','5720','5726','6052','5712'}
IMM_LATE = {'6070'}
def rare(counts, n):
    N = sum(counts); tot = math.comb(N, n)
    return sum(1 - math.comb(N - c, n) / tot for c in counts)
# collect
codas = collections.defaultdict(list)  # (era, idn) -> list of (type, date, unit)
for x in rows:
    e = era(x['Date'])
    if e is None or x['CodaType'].endswith('-NOISE'): continue
    codas[(e, x['IDN'])].append((x['CodaType'], dkey(x['Date']), x['Unit']))
def R(idn, e, n=20, filt=None):
    L = [c for c in codas[(e, idn)] if filt is None or filt(c)]
    cnt = collections.Counter(t for t, _, _ in L)
    return (rare(list(cnt.values()), n) if len(L) >= n else None), len(L), len({d for _, d, _ in L}), cnt
def auc(pos, neg):
    s = 0
    for p in pos:
        for q in neg: s += 1 if p > q else (0.5 if p == q else 0)
    return s / (len(pos) * len(neg))
# Part A
old = {}
for idn, lab in [(i, 1) for i in IMM_OLD] + [(i, 0) for i in AD_OLD]:
    r, n, nd, cnt = R(idn, 'old')
    units = {u for _, _, u in codas[('old', idn)]}
    print('old', idn, (IMM_OLD | AD_OLD)[idn], 'imm' if lab else 'adult', n, nd, units, None if r is None else round(r, 3))
    if r is not None: old[idn] = (r, lab, units.pop())
pos = [v[0] for v in old.values() if v[1]]; neg = [v[0] for v in old.values() if not v[1]]
A = auc(pos, neg); print('n imm', len(pos), 'n adult', len(neg), 'AUC', round(A, 4))
byunit = collections.defaultdict(list)
for k, v in old.items(): byunit[v[2]].append(k)
nimm = {u: sum(old[k][1] for k in ks) for u, ks in byunit.items()}
ge = tot = 0
for combo in itertools.product(*[itertools.combinations(ks, nimm[u]) for u, ks in sorted(byunit.items())]):
    imm = set(itertools.chain(*combo))
    a = auc([old[k][0] for k in old if k in imm], [old[k][0] for k in old if k not in imm])
    tot += 1; ge += a >= A - 1e-12
print('within-unit perm', ge, '/', tot, round(ge / tot, 4))
ks = list(old); ge = tot = 0
for imm in itertools.combinations(ks, len(pos)):
    a = auc([old[k][0] for k in imm], [old[k][0] for k in ks if k not in imm]); tot += 1; ge += a >= A - 1e-12
print('pooled MW', ge, '/', tot, round(ge / tot, 4))
def fit(items):
    vals = sorted({r for r, _ in items})
    cands = [vals[0] - 1] + [(a + b) / 2 for a, b in zip(vals, vals[1:])] + [vals[-1] + 1]
    def ba(c):
        P = [r for r, l in items if l]; N = [r for r, l in items if not l]
        return (sum(r > c for r in P) / len(P) + sum(r <= c for r in N) / len(N)) / 2
    best = max(ba(c) for c in cands); tied = [c for c in cands if abs(ba(c) - best) < 1e-12]
    return tied[(len(tied) - 1) // 2], best, tied
tp = fn = tn = fp = 0
for u in sorted(byunit):
    tr = [(old[k][0], old[k][1]) for k in old if old[k][2] != u]
    c, b, tied = fit(tr)
    for k in byunit[u]:
        pred = old[k][0] > c; lab = old[k][1]
        tp += pred and lab; fn += (not pred) and lab; tn += (not pred) and (not lab); fp += pred and (not lab)
        print('LOUO', u, k, round(old[k][0], 3), 'cut', round(c, 3), 'pred imm' if pred else 'pred adult', 'OK' if pred == bool(lab) else 'MISS')
ba = (tp / (tp + fn) + tn / (tn + fp)) / 2
print('LOUO sens', tp, '/', tp + fn, 'spec', tn, '/', tn + fp, 'BA', round(ba, 4))
# Day guard
dg = {}
for k in old:
    L = codas[('old', k)]; days = collections.defaultdict(list)
    for t, d, _ in L: days[d].append(t)
    vals = [rare(list(collections.Counter(ts).values()), 10) for ts in days.values() if len(ts) >= 10]
    if vals: dg[k] = (statistics.mean(vals), old[k][1], len(vals))
print('guard', {k: (round(v[0], 3), v[2]) for k, v in dg.items()})
print('guard AUC', round(auc([v[0] for v in dg.values() if v[1]], [v[0] for v in dg.values() if not v[1]]), 4),
      sum(v[1] for v in dg.values()), 'vs', sum(not v[1] for v in dg.values()))
# Part B
cstar, b, tied = fit([(v[0], v[1]) for v in old.values()])
print('c*', round(cstar, 4), 'train BA', round(b, 4), 'tied', [round(t, 3) for t in tied])
late = {}
for idn in sorted(AD_LATE | IMM_LATE):
    r, n, nd, _ = R(idn, 'late')
    print('late', idn, n, nd, None if r is None else round(r, 3), '' if r is None else ('imm' if r > cstar else 'adult'))
    if r is not None: late[idn] = r
ad = [k for k in late if k in AD_LATE]
print('B specificity', sum(late[k] <= cstar for k in ad), '/', len(ad))
rank = sorted(late, key=lambda k: -late[k]); print('rank desc', [(k, round(late[k], 2)) for k in rank])
# Sensitivity
for u in sorted(byunit):
    s = {k: v for k, v in old.items() if v[2] != u}
    print('drop unit', u, round(auc([v[0] for v in s.values() if v[1]], [v[0] for v in s.values() if not v[1]]), 3))
dw = []
for k in old:
    s = {j: v for j, v in old.items() if j != k}
    dw.append((round(auc([v[0] for v in s.values() if v[1]], [v[0] for v in s.values() if not v[1]]), 3), k))
print('drop whale range', min(dw), max(dw))
# strict age: Scar 2005 only, Oedipus 2007-2008
for idn, yrs in [('5727', {'2005'}), ('5978', {'2007', '2008'})]:
    r, n, nd, _ = R(idn, 'old', filt=lambda c: c[1][:4] in yrs); print('strict', idn, n, round(r, 3))
print('4R1 users', {k: R(k, 'old')[3].get('4R1', 0) for k in old})
print('mean R20 imm', round(statistics.mean(pos), 3), 'adult', round(statistics.mean(neg), 3))
# --- Appended in review (2026-12-20), after the outcome was known. Descriptive only. ---
def won(P, N): return sum(1 if p > q else (0.5 if p == q else 0) for p in P for q in N)
tot_w = won(pos, neg); same = {}
for u in sorted(byunit):
    P = [old[k][0] for k in byunit[u] if old[k][1]]; N = [old[k][0] for k in byunit[u] if not old[k][1]]
    same[u] = (won(P, N), len(P) * len(N))
sw = sum(v[0] for v in same.values()); st = sum(v[1] for v in same.values())
print('pair split: pooled', tot_w, '/', len(pos) * len(neg), '| same-unit', sw, '/', st,
      {u: f'{v[0]}/{v[1]}' for u, v in same.items()}, '| cross-unit', tot_w - sw, '/', len(pos) * len(neg) - st)
