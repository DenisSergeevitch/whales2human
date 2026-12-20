"""T-26 independent check: a second implementation of the frozen plan (commit 3917f88).

A separate checking agent wrote this from the plan text and the raw S01 files, before reading
listener_identity.py. It recomputes the wearer join, clock offsets, turn eligibility, Fork's gains,
T, the pseudo-whale p and the reused-date secondary. Its label shuffle draws differently from the
scorer's, so that p is close to, not identical with, 9647/10000.

  python3 -I experiments/listener_identity_check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" [--oracle]

--oracle adds a power check written AFTER the verdict (exploratory): it gives Fork a self prior
equal to each day's own median (perfect self-knowledge) and asks whether even that could pass.
--no-reply-yet applies Revision 1 of the plan (review, after the outcome was known): a reply must
start strictly after the incoming end, and each forecast's history holds only earlier turns whose
reply had started by then. This path was added by the agent that wrote the revision, so it is a
consistency check on the scorer's --no-reply-yet, not an independent reimplementation.
Standard library only. Prints counts; writes nothing.
"""
import csv, sys, itertools, random, hashlib
from collections import defaultdict, Counter
from statistics import median, mean

DIALOGUES, CODAS = sys.argv[1], sys.argv[2]
for path in (DIALOGUES, CODAS):  # compare with the SHA-256 values in SOURCES.md (S01)
    with open(path, "rb") as f:
        print("sha256", hashlib.sha256(f.read()).hexdigest())
DATES = {"sw106a":"2014-04-16","sw106b":"2014-04-16","sw114a":"2014-04-24","sw114b":"2014-04-24",
 "sw119a":"2014-04-29","sw119b":"2014-04-29","sw061b":"2015-03-02","sw078a":"2015-03-19","sw078b":"2015-03-19",
 "sw078c":"2015-03-19","sw085a":"2015-03-26","sw090a":"2015-03-31","sw090b":"2015-03-31",
 "sw091a":"2015-04-01","sw091b":"2015-04-01","sw097a":"2015-04-07","sw100a":"2015-04-10","sw100b":"2015-04-10",
 "sw115b":"2016-04-24","sw133a":"2016-05-12","sw133b":"2016-05-12","sw134a":"2016-05-13"}
DEV = {"2014-04-16","2014-04-24","2014-04-29","2015-03-02","2015-03-19","2015-03-26","2015-03-31"}
K = 5; H = 10.0
NRY = "--no-reply-yet" in sys.argv
if NRY: print("REVISION 1: no reply yet (replies must start strictly after the incoming end)")

rows = []
with open(DIALOGUES, encoding="utf-8-sig", newline="") as f:
    for i, x in enumerate(csv.DictReader(f)):
        n = int(x["nClicks"])
        rows.append(dict(i=i, rec=x["REC"], tag=x["REC"][:6], n=n, dur=float(x["Duration"]),
                         ici=[float(x[f"ICI{j}"]) for j in range(1, n)], w=int(x["Whale"]), t=float(x["TsTo"])))
print("S01 rows", len(rows), "tags", len({r['tag'] for r in rows}), "dates", len({DATES[r['tag']] for r in rows}))
dev_rows = [r for r in rows if DATES[r['tag']] in DEV]
print("dev rows", len(dev_rows), "tags", len({r['tag'] for r in dev_rows}), "wearer", sum(r['w']==1 for r in dev_rows), "other", sum(r['w']!=1 for r in dev_rows))

def ndate(s):
    s = s.replace("/", "-"); d, m, y = s.split("-"); return f"{y}-{int(m):02d}-{int(d):02d}"
dc = defaultdict(list)
with open(CODAS, encoding="utf-8-sig", newline="") as f:
    for x in csv.DictReader(f):
        dt = ndate(x["Date"])
        if dt[:4] < "2014": continue
        n = int(x["nClicks"])
        dc[(dt, n)].append(([float(x[f"ICI{j}"]) for j in range(1, min(n, 10))], int(x["IDN"])))
idn_votes = defaultdict(Counter); role2_idn = Counter(); matched = 0
for r in rows:
    hits = [idn for ici, idn in dc.get((DATES[r['tag']], r['n']), []) if all(abs(a-b) <= 0.0005 for a, b in zip(r['ici'], ici))]
    if not hits: continue
    matched += 1
    if r['w'] == 1: idn_votes[r['tag']].update(hits)
    else: role2_idn.update(hits)
print("S01 rows matched to DC", matched, "; IDNs seen on roles>=2:", dict(role2_idn))
WEARER = {}
for tag in sorted(DATES):
    v = idn_votes.get(tag)
    WEARER[tag] = v.most_common(1)[0][0] if v else None
    print(" wearer", tag, dict(v) if v else None)

def same(a, b, tol):
    return a['n'] == b['n'] and all(abs(x-y) <= tol for x, y in zip(a['ici'], b['ici']))

bytag = defaultdict(list)
for r in rows: bytag[r['tag']].append(r)
# clock offsets
OFF = {}
for d in sorted(set(DATES.values())):
    tags = sorted(t for t in DATES if DATES[t] == d and t in bytag)
    for a, b in itertools.combinations(tags, 2):
        diffs = Counter()
        for x in bytag[a]:
            if x['n'] < 3: continue
            for y in bytag[b]:
                if same(x, y, 0.002): diffs[round(y['t']-x['t'])] += 1
        if diffs:
            o, c = diffs.most_common(1)[0]
            # support within +-3
            sup = sum(v for k, v in diffs.items() if abs(k-o) <= 3)
            OFF[(a, b)] = o; OFF[(b, a)] = -o
            print(f" offset {a}->{b} {o} s mode count {c}, within3 {sup}, total pairs {sum(diffs.values())}")
        else:
            print(f" offset {a}->{b} none")

def matches_other_role1(r, require_role1=True):
    out = []
    for o in bytag:
        if o == r['tag'] or DATES[o] != DATES[r['tag']] or (r['tag'], o) not in OFF: continue
        off = OFF[(r['tag'], o)]
        for y in bytag[o]:
            if (y['w'] == 1 or not require_role1) and abs(y['t'] - r['t'] - off) <= 3 and same(r, y, 0.002):
                out.append(o); break
    return out

segs = defaultdict(list)
for r in rows: segs[r['rec']].append(r)
turns = defaultdict(list); stats = defaultdict(Counter)
for rec, L in segs.items():
    L.sort(key=lambda r: (r['t'], r['i']))
    tag = L[0]['tag']
    for j, inc in enumerate(L):
        if inc['w'] == 1: continue
        stats[tag]['incoming'] += 1
        if j+1 >= len(L) or L[j+1]['w'] != 1: continue
        nxt = L[j+1]
        end = inc['t'] + inc['dur']; delay = nxt['t'] - end
        stats[tag]['other->wearer'] += 1
        if nxt['t'] <= inc['t']: stats[tag]['not_after_start'] += 1; continue
        if NRY and not delay > 0: stats[tag]['already_replied'] += 1; continue
        if any(w['w'] == 1 and inc['t']-1 <= w['t'] < inc['t'] and same(w, inc, 0.002) for w in L):
            stats[tag]['echo'] += 1; continue
        if len(matches_other_role1(inc)) >= 2: stats[tag]['incoming_disputed'] += 1; continue
        if matches_other_role1(nxt): stats[tag]['reply_disputed'] += 1; continue
        if delay > H: stats[tag]['horizon'] += 1; continue
        turns[tag].append((end, delay, rec))
for tag in sorted(stats):
    print(" ", tag, DATES[tag], WEARER.get(tag), dict(stats[tag]), "eligible", len(turns[tag]), "segs", len({x[2] for x in turns[tag]}))
dev_tags = [t for t in DATES if DATES[t] in DEV]
print("DEV totals:", sum((stats[t] for t in dev_tags), Counter()), "eligible", sum(len(turns[t]) for t in dev_tags))

def build(pool_dates):
    el = {t: sorted(turns[t]) for t in turns if DATES[t] in pool_dates and len(turns[t]) >= 5}
    med = {t: median(d for _, d, _ in el[t]) for t in el}
    return el, med

def mae(seq, P):
    errs = []; seen = []
    for i, (e, d, _) in enumerate(seq):
        if NRY:  # history frozen at this turn's decision time (its incoming end)
            seen = [d2 for e2, d2, _ in seq[:i] if e2 + d2 < e]
        m = len(seen)
        f = P if m == 0 else (m*median(seen) + K*P)/(m+K)
        errs.append(abs(d - f))
        if not NRY: seen.append(d)
    return mean(errs)

def gain(t, members, el, med):
    selfp = mean(med[u] for u in members if u != t)
    pool = [med[u] for u in el if u not in members and DATES[u] != DATES[t]]
    P = median(pool)
    mp, ms = mae(el[t], P), mae(el[t], selfp)
    return mp - ms, selfp, P, mp, ms

el, med = build(DEV)
print("eligible dev tag-dates", len(el), "turns", sum(len(v) for v in el.values()), "whales", len({WEARER[t] for t in el}), "dates", len({DATES[t] for t in el}))
for t in sorted(el): print(f"  {t} {WEARER[t]} n={len(el[t])} median={med[t]:.3f}")
fork = [t for t in el if WEARER[t] == 5151]
print("Fork tag-dates", fork)
g = [gain(t, fork, el, med) for t in fork]
for t, x in zip(fork, g): print(f"  {t} n={len(el[t])} self={x[1]:.3f} pooled={x[2]:.3f} MAEpool={x[3]:.3f} MAEself={x[4]:.3f} gain={x[0]:.4f}")
T = mean(x[0] for x in g); thr = 0.05*mean(x[3] for x in g)
print(f"T = {T:.4f} threshold {thr:.4f}")
nulls = []
for tri in itertools.combinations(sorted(el), 3):
    if len({DATES[u] for u in tri}) < 3: continue
    nulls.append(mean(gain(t, tri, el, med)[0] for t in tri))
ge = sum(v >= T - 1e-12 for v in nulls)
print(f"pseudo-whale sets {len(nulls)}, >=T {ge}, p={ge/len(nulls):.4f}, range {min(nulls):.3f}..{max(nulls):.3f} median {median(nulls):.3f}")

# secondary: all dates
ALL = set(DATES.values())
ela, meda = build(ALL)
byw = defaultdict(list)
for t in ela: byw[WEARER[t]].append(t)
rep = {w: ts for w, ts in byw.items() if w and len(ts) >= 2}
print("ALL-date eligible tag-dates", len(ela), "repeat whales", {w: sorted(ts) for w, ts in rep.items()})
def S_of(lab):
    groups = defaultdict(list)
    for t, w in lab.items(): groups[w].append(t)
    gs = []
    for w, ts in groups.items():
        if w is None or len(ts) < 2: continue
        for t in ts: gs.append((t, w, gain(t, ts, ela, meda)[0]))
    return gs
obs = S_of({t: WEARER[t] for t in ela})
for t, w, gg in sorted(obs): print(f"  {w} {t} gain {gg:+.3f}")
Sobs = mean(x[2] for x in obs); print(f"S = {Sobs:.4f}, positive {sum(x[2]>0 for x in obs)}/{len(obs)}")
rng = random.Random(26); keys = sorted(ela); labs = [WEARER[t] for t in keys]
acc = rej = ge = 0
while acc < 10000:
    p = labs[:]; rng.shuffle(p)
    lab = dict(zip(keys, p))
    seen = set(); ok = True
    for t, w in lab.items():
        if w is None: continue
        if (w, DATES[t]) in seen: ok = False; break
        seen.add((w, DATES[t]))
    if not ok: rej += 1; continue
    acc += 1
    s = S_of(lab)
    if mean(x[2] for x in s) >= Sobs - 1e-12: ge += 1
print(f"label shuffle: accepted {acc}, rejected {rej}, >=S {ge}, p={ge/acc:.4f}")
if "sw078c" in turns:
    tw = turns["sw078c"]; m = median(d for _, d, _ in tw)
    print(f"Tweak n={len(tw)} median={m:.3f} pct of dev medians <= : {sum(v <= m for v in med.values())}/{len(med)}")

if "--oracle" in sys.argv:
    print("\n== ORACLE POWER CHECK (written after the verdict; exploratory)")
    fork = [t for t in el if WEARER[t] == 5151]
    def T_with(selfp):
        out = []
        for t in fork:
            P = median(med[u] for u in el if u not in fork and DATES[u] != DATES[t])
            out.append(mae(el[t], P) - mae(el[t], selfp[t]))
        return out
    orc = T_with({t: med[t] for t in fork})
    print("oracle gains", [round(x, 3) for x in orc], "T", round(mean(orc), 4), "threshold", round(0.05*mean(mae(el[t], median(med[u] for u in el if u not in fork and DATES[u] != DATES[t])) for t in fork), 4))
    print("oracle rank: null sets >= oracle T:", sum(v >= mean(orc) for v in nulls), "/", len(nulls))
    # a whale whose three days share one median m (perfect stable tempo): best case is m=its true median on each day
    # same oracle with prior only (k -> infinity): constant forecast
    def mae_c(seq, c): return mean(abs(d - c) for _, d, _ in seq)
    def gain_c(t, members, selfp=None):
        sp = mean(med[u] for u in members if u != t) if selfp is None else selfp
        P = median(med[u] for u in el if u not in members and DATES[u] != DATES[t])
        return mae_c(el[t], P) - mae_c(el[t], sp)
    nullc = [mean(gain_c(t, tri) for t in tri) for tri in itertools.combinations(sorted(el), 3) if len({DATES[u] for u in tri}) == 3]
    To = mean(gain_c(t, fork, med[t]) for t in fork); Tf = mean(gain_c(t, fork) for t in fork)
    print(f"k=inf: Fork T {Tf:.4f} rank>= {sum(v>=Tf-1e-12 for v in nullc)}/{len(nullc)}; oracle T {To:.4f} rank>= {sum(v>=To-1e-12 for v in nullc)}/{len(nullc)}")
