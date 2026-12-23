"""Recovery control (development audio only; synthetic trains, no real outcome).

Injects NTR synthetic 12-click trains into a four-channel group: each click is a copy of a
real strong four-channel click (per-channel waveforms cut at that click's matched arrivals),
scaled log-uniform in [SMIN_A, 1], with a train delay vector = template vector + a random
offset (new source position), pace U(32, 58) ms with 5% gap jitter. Then runs the v4
separator (sep.separate4) and the first gate's tracker (tracker_v1.py, RMIN 0.5, K 20) on the
same injected audio and scores, for clicks 1-9 of each injected train:
  det9    all nine detected on the reference channel (+-1.5 ms)
  one     all nine carry one source label
  intact  that source's train (0.6 s same-source silence split) starts at injected click 1
          and its first nine clicks are exactly the injected ones
  elig    intact and the W01 opening holds on its first nine clicks
  clean   elig and no other-source click inside the opening span
Usage: inject.py out.json seed chA chB chC chD
"""
import sys, os, json, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import sep as S
import tracker_v1 as G1

NTR = 40; SMIN_A = 0.25; NCL = 12
for kv in filter(None, os.environ.get('PARAMS', '').split(',')):
    k, v = kv.split('='); setattr(S, k, int(float(v)) if isinstance(getattr(S, k), int) else float(v))
out, seed = sys.argv[1], int(sys.argv[2]); paths = sys.argv[3:7]
rng = np.random.default_rng(seed)
X, fs = S.load(paths); n = len(X[0])
B0 = [S.band(x) for x in X]
R0 = S.separate4(B0); ref = R0['ref']; others = [c for c in range(4) if c != ref]

# templates: strong reference detections with all three channels' top GCC peak >= 0.3
cand = []
for i, p in enumerate(R0['per']):
    if p is None or R0['lab'][i] < 0 or any(not x for x in p):
        continue
    if min(x[0][1] for x in p) >= 0.3:
        cand.append((R0['amp'][i], i))
cand.sort(reverse=True); tpls = []
pre, post = int(0.002 * fs), int(0.006 * fs)
for _, i in cand[:30]:
    t = R0['times'][i]; d = [x[0][0] for x in R0['per'][i]]
    pos = {ref: int(round(t * fs))}
    for k, c in enumerate(others):
        pos[c] = int(round((t + d[k]) * fs))
    if all(pre <= pos[c] and pos[c] + post < n for c in range(4)):
        w = {c: X[c][pos[c] - pre:pos[c] + post].copy() * np.hanning(pre + post) for c in range(4)}
        tpls.append((w, np.array(d)))
    if len(tpls) >= 6:
        break

# injection schedule: trains >= 4 s apart, inside [1, dur-2] s
Xi = [x.copy() for x in X]; trains = []
starts = np.sort(rng.choice(np.arange(1.0, n / fs - 2.5, 0.05), size=NTR, replace=False))
keep = [starts[0]]
for s in starts[1:]:
    if s - keep[-1] >= 4.0:
        keep.append(s)
for s in keep:
    w, d0 = tpls[rng.integers(len(tpls))]
    off = rng.uniform(-0.015, 0.015, 3); d = np.clip(d0 + off, -0.065, 0.065)
    pace = rng.uniform(0.032, 0.058); g = np.maximum(0.016, pace * (1 + 0.05 * rng.standard_normal(NCL - 1)))
    ts = s + np.concatenate([[0], np.cumsum(g)]); a = np.exp(rng.uniform(np.log(SMIN_A), 0))
    for t in ts:
        for c in range(4):
            tc = t if c == ref else t + d[others.index(c)]
            p0 = int(round(tc * fs)) - pre
            if 0 <= p0 and p0 + pre + post < n:
                Xi[c][p0:p0 + pre + post] += a * w[c]
    trains.append(dict(t=ts.tolist(), d=d.tolist(), a=float(a), pace=float(pace)))

Bi = [S.band(x) for x in Xi]


def score(times, et, lab, refc):
    lab = np.asarray(lab); idx = np.where(lab >= 0)[0]; o = idx[np.argsort(et[idx])]
    tr = S.trains_first9(et[o], lab[o])
    res = dict(n=len(trains), det9=0, one=0, intact=0, elig=0, clean=0)
    for T in trains:
        sh = 0.0 if refc == ref else T['d'][others.index(refc)]
        ti = np.array(T['t'][:9]) + sh; hits = []
        for t in ti:
            j = np.argmin(np.abs(times - t)) if len(times) else -1
            hits.append(j if j >= 0 and abs(times[j] - t) <= 0.0015 else -1)
        if min(hits) < 0:
            continue
        res['det9'] += 1
        ls = set(int(lab[j]) for j in hits)
        if len(ls) != 1 or min(ls) < 0:
            continue
        res['one'] += 1; l = ls.pop()
        f9 = sorted(et[j] for j in hits)
        m = [f for ll, f, r9 in tr if ll == l and abs(f[0] - f9[0]) < 1e-9]
        if not m or len(m[0]) < 9 or any(abs(a - b) > 1e-9 for a, b in zip(m[0], f9)):
            continue
        res['intact'] += 1
        if S.opening(list(np.diff(f9))) is None:
            continue
        res['elig'] += 1
        sp = (f9[0] - 0.005, f9[-1] + 0.005)
        oth = (et >= sp[0]) & (et <= sp[1]) & (lab != l) & (lab >= 0)
        res['clean'] += int(not oth.any())
    return res


R = (S.separate4 if os.environ.get("SEPV", "4") == "4" else S.separate3)(Bi)
r2 = score(R['times'], R['et'], R['lab'], R['ref'])
# first gate's tracker on the same injected audio (its frozen settings)
G1.RMIN = 0.5
DK = [G1.detect(b, fs, 20) for b in Bi]
snr = [float(np.median(e[p]) / np.median(e)) if len(p) else 0 for p, e in DK]
rf = int(np.argmax(snr)); pk = DK[rf][0]; tt = pk / fs
E = [G1.envelope(b, fs) for b in Bi]
lab1 = G1.track(tt, G1.delays(E, rf, pk, fs))
r1 = score(tt, tt.copy(), lab1, rf)
res = dict(params=os.environ.get('PARAMS', ''), files=[os.path.basename(p) for p in paths], seed=seed, ref=ref, ref_after=R['ref'], ref_gate1=rf, ntemplates=len(tpls), injected=len(trains), gate2=r2, gate1=r1)
json.dump(res, open(out, 'w'), indent=1); print(json.dumps(res))
