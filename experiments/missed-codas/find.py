"""Search the S04 tag sound for codas of 4 to 10 clicks that the S04 sheets do not list.

find.py DATA OUT [WORKERS]
DATA holds S04/ (30 .xls and 30 .flac), DominicaCodas.csv (S01) and s19a.csv (S19A). OUT must lie outside the checkout:
it receives times taken from S04 sound, which has no stated licence. Prints counts only."""
import csv, glob, json, os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
from multiprocessing import Pool
import numpy as np, soundfile, xlrd
from scipy.ndimage import maximum_filter1d, percentile_filter, uniform_filter1d
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
FS, NMIN, NMAX = 60000, 4, 10
BANDS = [2000, 3500, 5000, 7000, 9000, 12000, 15000, 19000, 24000]
SOS = butter(4, [2000, 24000], "band", fs=FS, output="sos")


def marks(path):
    """Listed codas: click times and the wearer flag."""
    s = xlrd.open_workbook(path).sheet_by_index(0)
    out = []
    for r in range(1, s.nrows):
        t = np.array([v for v in s.row_values(r)[4:] if isinstance(v, float) and v > 0])
        if len(t) >= 2:
            out.append(np.sort(t))
    return sorted(out, key=lambda t: t[0])


def two_slow_two_fast(d):
    """The common 1+1+3 rhythm, from the gaps. It does not survive reversal."""
    return len(d) == 4 and max(d[2:]) < .75 * min(d[:2])


def clicks(path):
    """Peaks of the 1 ms envelope, 1.7 x the local background, 15 ms apart: time, level in dB, ratio to background, spectrum."""
    x, fs = soundfile.read(path, always_2d=True, dtype="float32")
    assert fs == FS, path
    y = sosfiltfilt(SOS, x[:, 0]).astype("float32")
    env = np.sqrt(np.maximum(uniform_filter1d(y * y, int(.001 * FS)), 0))
    k = int(.01 * FS)
    tens = env[:len(env) // k * k].reshape(-1, k).max(1)
    floor = percentile_filter(tens, 30, size=201, mode="nearest")
    w = int(.015 * FS)
    i = np.flatnonzero((env == maximum_filter1d(env, 2 * w + 1)) & (env > 0))
    b = floor[np.minimum(i // k, len(floor) - 1)]
    keep = env[i] > 1.7 * b
    i, b = i[keep], b[keep]
    keep = np.r_[True, np.diff(i) > w // 2]
    i, b = i[keep], b[keep]
    h = int(.0015 * FS)
    peak = np.array([np.abs(y[max(0, j - h):j + h]).max() for j in i])
    n = int(.002 * FS)
    a = np.clip(i - n // 2, 0, len(y) - n)
    power = abs(np.fft.rfft(y[a[:, None] + np.arange(n)] * np.hanning(n), axis=1)) ** 2
    f = np.fft.rfftfreq(n, 1 / FS)
    sp = 10 * np.log10(np.stack([power[:, (f >= p) & (f < q)].sum(1) for p, q in zip(BANDS, BANDS[1:])], 1) + 1e-14)
    return i / FS, 20 * np.log10(peak + 1e-9), env[i] / b, (sp - sp.mean(1, keepdims=True)).astype("float32"), len(y) / FS


def rhythms(data):
    """Common rhythms on other recordings: S19A without sw061b, DominicaCodas to 2012. Greedy groups of radius .10 in log gaps."""
    bank = []
    for r in csv.DictReader(open(data + "/s19a.csv", encoding="utf-8-sig")):
        if r["Tag"] != "sw061b":
            t = float(r["TsTo"]) + np.r_[0, np.cumsum([float(r[f"ICI{k}"] or 0) for k in range(1, min(int(float(r["nClicks"])), 41))])]
            bank.append(np.diff(t))
    for r in csv.DictReader(open(data + "/DominicaCodas.csv", encoding="utf-8-sig")):
        if "/" in r["Date"] and int(r["Date"][-4:]) <= 2012:
            bank.append(np.array([float(r[f"ICI{k}"]) for k in range(1, min(10, int(r["nClicks"])))]))
    by = {}
    for d in bank:
        if NMIN <= len(d) + 1 <= NMAX and d.min() >= .04 and d.sum() <= 2.6:
            by.setdefault(len(d) + 1, []).append(d)
    out = []
    for n, v in sorted(by.items()):
        l = np.log(np.array(v))
        left = np.ones(len(l), bool)
        dist = np.sqrt(((l[:, None] - l[None]) ** 2).mean(2))
        while left.any():
            j = ((dist < .10) & left[None]).sum(1).argmax()
            m = (dist[j] < .10) & left
            left &= ~m
            if m.sum() >= 2:
                out.append((np.exp(l[m].mean(0)), m.sum() / len(v)))
    return out


def chains(t, lv, q, sp, book):
    """Every way a known rhythm fits the clicks: tuples of click numbers and 14 features."""
    best = {}
    for ici, w in book:
        n = len(ici) + 1
        idx = np.full((len(t), n), -1)
        idx[:, 0] = np.arange(len(t))
        ok = np.ones(len(t), bool)
        lref, sref, tp = lv.copy(), sp.copy(), t.copy()
        for k, g in enumerate(ici):
            tol = max(.012, .13 * g)
            a, b = np.searchsorted(t, tp + g - tol), np.searchsorted(t, tp + g + tol)
            cost, pick = np.full(len(t), 1e9), np.full(len(t), -1)
            for o in range(int(min(12, (b - a).max(initial=0)))):
                j = np.minimum(a + o, len(t) - 1)
                c = (np.abs(lv[j] - lref) / 4) ** 2 + (np.abs(t[j] - tp - g) / (tol / 2)) ** 2 + ((sp[j] - sref) ** 2).mean(1) / 16
                c[~(ok & (a + o < b))] = 1e9
                m = c < cost
                cost[m], pick[m] = c[m], j[m]
            p = np.maximum(pick, 0)
            ok &= pick >= 0
            ok &= np.abs(lv[p] - lref) < 12
            if not ok.any():
                break
            idx[:, k + 1] = pick
            tp, lref, sref = t[p], .5 * lref + .5 * lv[p], .5 * sref + .5 * sp[p]
        else:
            for i in np.flatnonzero(ok):
                c = tuple(idx[i])
                r = float(np.sqrt(np.mean((np.log(np.diff(t[list(c)])) - np.log(ici)) ** 2)))
                if len(set(c)) == n and (c not in best or r < best[c][0]):
                    best[c] = (r, w)
    X = np.zeros((len(best), 14))
    for i, (c, (r, w)) in enumerate(best.items()):
        c = np.array(c)
        tt, L, d = t[c], lv[c], np.diff(t[c])
        med, g = np.median(L), np.median(d)
        a, b = np.searchsorted(t, [tt[0] - 1.2, tt[-1] + 1.2])
        o = np.setdiff1d(np.arange(a, b), c)
        near = t[o[np.abs(lv[o] - med) < 5]]
        inside = ((near > tt[0]) & (near < tt[-1])).sum()
        on = sum(bool(len(near) and np.min(np.abs(near - x)) < .12 * g)
                 for x in (tt[0] - d[0], tt[0] - 2 * d[0], tt[-1] + d[-1], tt[-1] + 2 * d[-1]))
        spread = np.sqrt(((sp[c] - sp[c].mean(0)) ** 2).mean())
        X[i] = [r, L.std(), np.abs(np.diff(L)).max(), spread, np.log(q[c].min()), np.log(np.median(q[c])), len(c), np.log(w),
                med - np.percentile(lv[a:b], 90), inside / len(c), on, np.log(g), np.log(d.max()), np.log1p(b - a)]
    return list(best), X


def score(X, m):
    n = X[:, 6:7]
    X = np.hstack([X, X[:, [0, 1, 2, 3, 11, 12]] ** 2, n == 4, n >= 7, X[:, [0]] * n])
    return m["b"][0] + ((X - np.array(m["mean"])) / np.array(m["sd"])) @ np.array(m["b"][1:])


def search(job):
    """One recording, sound forward or clicks reversed in time. Finds that share under a quarter of their clicks with listed codas."""
    path, back, book, model = job
    name = os.path.basename(path)[:-5]
    t, lv, q, sp, dur = clicks(path)
    listed = marks(path[:-5] + ".xls")
    lab = np.zeros(len(t), bool)
    for m in listed:
        for u in m:
            j = np.argmin(np.abs(t - u - .0002))
            lab[j] |= abs(t[j] - u - .0002) < .004
    loud = [float(20 * np.log10(np.median(q[[np.argmin(abs(t - a)) for a in m]]))) for m in listed]
    size = [(m[0], m[-1], len(m), l, two_slow_two_fast(np.diff(m))) for m, l in zip(listed, loud) if NMIN <= len(m) <= NMAX]
    if back:
        t, lv, q, sp, lab, listed = dur - t[::-1], lv[::-1], q[::-1], sp[::-1], lab[::-1], [np.sort(dur - m) for m in listed]
    C, X = chains(t, lv, q, sp, book)
    s, used, top = score(X, model), set(), []
    for i in np.argsort(-s):                      # best first, no click used twice
        if s[i] < -3:
            break
        if used.isdisjoint(C[i]):
            top.append(i)
            used.update(C[i])
    every = np.sort(np.concatenate(listed))
    sets = [(m, None) for m in listed] + [(t[list(C[i])], float(np.median(lv[list(C[i])]))) for i in top]
    out = []
    for i in top:
        c = list(C[i])
        if lab[c].mean() > .25:                   # this one is listed
            continue
        tt, med = t[c], float(np.median(lv[c]))
        d, g = np.diff(tt), np.median(np.diff(tt))
        shadow = (np.abs(tt[:, None] - every[None]).min(1) < .03).mean() >= .6
        echo = any(len(a) == len(tt) and .005 < tt[0] - a[0] < 4 and np.abs(np.diff(a) - d).max() < .003 and (l is None or l > med)
                   for a, l in sets)
        o = t[np.setdiff1d(np.flatnonzero((t > tt[0] - 2.5) & (t < tt[-1] + 2.5) & (np.abs(lv - med) < 6)), c)]
        run = sum(bool(len(o) and np.min(np.abs(o - x)) < .1 * g) for x in (tt[0] - g, tt[0] - 2 * g, tt[-1] + g, tt[-1] + 2 * g))
        out.append(dict(rec=name, t0=float(tt[0]), t1=float(tt[-1]), n=len(c), snr=float(20 * np.log10(np.median(q[c]))), score=float(s[i]), r113=bool(two_slow_two_fast(d)),
                        clicks=[len(t) - 1 - j for j in c] if back else c, screened=bool(shadow or echo or (d.max() / d.min() < 1.35 and run >= 3))))
    return name, back, dur, size, out


def delayed_copy(t, lv, c, sign):
    """Do three quarters of the clicks have a click at least 3 dB louder at one common delay of 15 to 600 ms before them (sign 1) or after (-1)?"""
    return any(np.mean([((np.abs(t - t[i] + sign * lag) < .0015) & (lv > lv[i] + 3)).any() for i in c]) >= .75
               for lag in np.arange(.015, .6, .0005))


def two_tags(data):
    """No finder, no judge: codas listed on one tag of 20 May, with their clicks picked on the other tag, and no row there."""
    heard = gone = 0
    for a, b in (("sw140a_Coda_15", "sw140b_Coda_19"), ("sw140a_Coda_16", "sw140b_Coda_21")):
        A, B = (marks(f"{data}/S04/{n}.xls") for n in (a, b))
        d = np.array([y[0] - x[0] for x in A for y in B if len(x) == len(y) >= 4 and np.abs(np.diff(x) - np.diff(y)).max() < .003])
        d = np.median(d[np.abs(d - np.median(d)) < .05])
        for X, Y, n, s in ((A, B, b, d), (B, A, a, -d)):
            t, _, _, _, dur = clicks(f"{data}/S04/{n}.flac")
            for x in X:
                u = x + s
                if len(u) < 3 or u[0] < .5 or u[-1] > dur - .5:
                    continue
                row = any(sum(np.abs(y - v).min() < .012 for v in u) >= .6 * len(u) for y in Y)
                heard += row or np.mean([np.abs(t - v).min() < .005 for v in u]) >= .75
                gone += not row and np.mean([np.abs(t - v).min() < .005 for v in u]) >= .75
    return heard, gone


def main():
    data, dest = sys.argv[1:3]
    book, W = rhythms(data), json.load(open(HERE + "/weights.json"))
    files = sorted(glob.glob(data + "/S04/*.flac"))
    assert len(files) == 30 and len(book) == 270, (len(files), len(book))
    jobs = [(f, b, book, W[os.path.basename(f)[2:5]]) for f in files for b in (False, True)]
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as p:
        R = p.map(search, jobs, chunksize=1)
    new = {n: sorted([x for x in o if x["score"] >= 0], key=lambda x: (x["t0"], x["t1"])) for n, b, _, _, o in R if not b}
    listed = [(n, *z) for n, b, _, s, _ in R if not b for z in s]
    ans = {r["recording"]: r for r in csv.DictReader(open(HERE + "/answers.csv"))}
    yes = []
    for n, L in new.items():
        a = ans[n]["second_judge"]
        L = [x for x in L if not x["screened"]]
        assert len(L) == len(a), (n, len(L), len(a))
        yes += [dict(x, answer=k) for x, k in zip(L, a) if k in "yp"]
    minutes = sum(r[2] for r in R if not r[1]) / 60
    print(f"minutes {minutes:.1f}, listed codas of 4 to 10 clicks {len(listed)}")
    for d in ("140", "143"):
        F = [x for n, L in new.items() if n[2:5] == d for x in L]
        B = [x for n, b, _, _, o in R if b and n[2:5] == d for x in o if x["score"] >= 0]
        on = sum(any(y["rec"] == x["rec"] and 2 * len(set(x["clicks"]) & set(y["clicks"])) >= len(x["clicks"]) for y in yes) for x in B)
        print(f"day {d}: finds {len(F)}, after the screens {sum(not x['screened'] for x in F)}, accepted {sum(y['rec'][2:5] == d for y in yes)}; "
              f"finds in reversed time {len(B)}, of these on accepted codas {on}")
    # Chance without a judge: finds after the screens against reversed ones. A find on the edges of a listed coda (s) is a real coda too.
    real = {n: [set(x["clicks"]) for x, k in zip([x for x in L if not x["screened"]], ans[n]["second_judge"]) if k != "n"] for n, L in new.items()}
    B = [x for _, b, _, _, o in R if b for x in o if x["score"] >= 0 and not x["screened"]]
    T = [x for L in new.values() for x in L if not x["screened"]]
    clean = [x for x in B if not any(2 * len(c & set(x["clicks"])) >= len(x["clicks"]) for c in real[x["rec"]])]
    for name, up, down in (("all rhythms", len(T), len(clean)), ("1+1+3 only", sum(x["r113"] for x in T), sum(x["r113"] for x in B))):
        print(f"no judge, {name}: finds {up}, reversed {down}, share {100 * (up - down) / (len(listed) + up - down):.1f}%")
    late = [0, 0]
    for n in {y["rec"] for y in yes}:
        t, lv = clicks(f"{data}/S04/{n}.flac")[:2]
        for y in yes:
            if y["rec"] == n:
                late[0] += delayed_copy(t, lv, y["clicks"], 1)
                late[1] += delayed_copy(t, lv, y["clicks"], -1)
    print("accepted finds that trail a louder copy: %d, that lead one (chance): %d" % tuple(late))
    print("listed on one tag of 20 May and heard on the other: %d, with no row there: %d" % two_tags(data))
    # A blind sheet for a person: accepted finds at 40 dB or louder, each with a listed coda of the nearest loudness, shuffled.
    pick = sorted((y for y in yes if y["snr"] >= 40), key=lambda x: -x["snr"])
    pool, rows = list(listed), []
    for x in pick:
        j = min(range(len(pool)), key=lambda k: abs(pool[k][4] - x["snr"]))
        n, a, b, m, l, r = pool.pop(j)
        rows += [("find", x["rec"], x["t0"], x["t1"], x["n"], x["snr"], x["r113"]), ("listed", n, a, b, m, l, r)]
    rows = [rows[i] for i in np.random.default_rng(20261222).permutation(len(rows))]
    os.makedirs(dest, exist_ok=True)
    with open(dest + "/sheet.csv", "w") as f, open(dest + "/key.csv", "w") as k:
        f.write("item,recording,first_click_s,last_click_s,your_answer\n")
        k.write("item,kind,recording,clicks,loudness_db,rhythm_1_1_3\n")
        for i, (kind, n, a, b, m, l, r) in enumerate(rows, 1):
            f.write(f"{i},{n},{a:.3f},{b:.3f},\n")
            k.write(f"{i},{kind},{n},{m},{l:.1f},{int(r)}\n")
    print(f"sheet for a listener: {len(pick)} accepted finds at 40 dB or louder and {len(rows) - len(pick)} listed codas")


if __name__ == "__main__":
    main()
