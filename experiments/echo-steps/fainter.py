#!/usr/bin/env python3
"""Questions asked after the count, so exploratory and without a vote. Is every echo gone where its line is gone, and if not, why? And would the remover take out more if it listened to faint clicks, too?

    python3 fainter.py read FOLDER OUT.csv [PROCESSES]      reads one piece of every clean recording again (about 50 MB each) and cleans it in three ways. FOLDER: new or known, the tables of read_steps.py
    python3 fainter.py count FOLDER OUT.csv                 the sums, with the range over the recordings
    python3 fainter.py why FOLDER WHY.csv [PROCESSES [faint]] reads the same pieces again without cleaning them: which rule of the locked remover leaves the loud echoes in? faint: of the one for faint clicks
    python3 fainter.py sum WHY.csv                          its sums
    python3 fainter.py strange FOLDER DIM.csv [PROCESSES]   reads them once more: is a strange click safe that is as faint as the finder can hear?
    python3 fainter.py safe DIM.csv                         its sums
    python3 fainter.py all > fainter.txt                    all sums of the tables in new and known

**Loud echoes.** A line is what many echoes make together. The loudest of them stand in the list of clicks as clicks of their own. We count the clicks that stand where the echo of another click of that minute has to be:
from FROM to TO ms beside the delay of the line, and not more than OVER dB louder than that click. (The loudest moment of an echo comes a little before the delay that the finder names, because the finder looks for the 2 ms with the most sound. The two ends were read from the known recordings.)
Where many whales click, a click stands there by chance, too. So we count the same at eight wrong delays, 16 to 40 ms aside, and take their mean off. What is left are loud echoes. The same after the cleaning says how many of them are still there.

**Why they stay.** We take the clicks behind which the locked remover cuts in its first round. A click that stands where their echo has to be (as above) goes through its rules: it stays if it stands in the first 9 ms of another click of the whale,
outside the two ends of the echo, or more than 7 dB over the usual echo. Where it could be the echo of several clicks, the rule counts that comes last. The same at the eight wrong delays, the ends moved with them, is taken off.

**Faint clicks.** The locked remover works behind clicks of 22 dB or more over the noise whose echo has twice the energy that stands just before it, in up to three rounds. Here it works behind every click that the finder of lines reads (LOUD),
asks for RISE times the energy, and goes on for up to ROUNDS rounds. Nothing else is changed. beside: the same with every cut 40 ms too late, a control.
These three numbers were chosen among six ways on the recordings of the rehearsal (tried.csv). So the numbers of known/ are no test, and those of new/ are one only in part, as the reason for the change comes from there.
"""
import csv, gzip, os, sys, time
from multiprocessing import get_context
import numpy as np

LOUD, RISE, ROUNDS, FROM, TO, OVER = 18., 1.4, 5, -7., 3., 3.
DIM = 18., 22.                                                   # dB over the noise: strange clicks as faint as the finder can hear. In the test they had 22 to 42
ASIDE = np.array([-40., -32., -24., -16., 16., 24., 32., 40.])       # ms
FEW = .1                                                         # the count once more without recordings where more than this share of all clicks stands there by chance
WAYS = "locked", "faint", "beside"
FIELDS = ["recording", "place", "lines", *(f"gone_{w}" for w in WAYS), "at_echo", "by_chance", *(f"{k}_{w}" for w in WAYS for k in ("at_echo", "by_chance")), "elsewhere", *(f"elsewhere_lost_{w}" for w in WAYS), "in_echo", "in_echo_locked", "in_echo_faint", "anywhere", "anywhere_locked", "anywhere_faint", "clicks", *(f"clicks_{w}" for w in WAYS)]
WHY = dict(own="in the first 9 ms of another click of the whale", outside="outside the two ends of the echo", loud="more than 7 dB over the usual echo of the line", cut="taken out")
table = lambda folder, name: list(csv.DictReader(gzip.open(f"{folder}/{name}.csv.gz", "rt")))


def behind(z, L, aside=0.):
    """The clicks that stand where the echo of another click has to be by one of the lines L (middle in s, delay in ms, drift, score). aside: ms added to every delay, for the chance."""
    t, s = z["t"], z["s"]; o = np.zeros(len(t), bool)
    for mid, ms, way, _ in L:
        k = np.flatnonzero((t >= mid - 30) & (t < mid + 32)); T, S = t[k], s[k]; e = T + (ms + way * (T - mid) + aside) / 1e3; q = np.argsort(e); e, v = e[q], S[q]; i, j = np.searchsorted(e, T - TO / 1e3), np.searchsorted(e, T - FROM / 1e3, side="right")
        o[k[np.array([b > a and v[a:b].max() >= u - OVER for a, b, u in zip(i, j, S)], bool)]] = True
    return o


def rules(z, L, rm, w, echo_of):
    """For each delay (the true one first, then ASIDE): how many clicks stand where the echo of a click has to be behind which the remover cuts, by the rule that decides about them."""
    t, s = z["t"], z["s"].astype(float); E = 10 ** (z["L"].astype("f8") / 40); best = np.full((1 + len(ASIDE), len(t)), -1)
    for mid, ms, way, _ in L:
        k = np.flatnonzero((t >= mid - 30) & (t < mid + 30) & (s >= rm.SELF)); k = k[echo_of(E, w.FB, t[k], mid, ms, way) >= rm.PULL] if len(k) else k
        if len(k) < rm.LEAST: continue
        T, level, lag = t[k], float(np.median(s[k])), ms + way * (t[k] - mid); a, b, top = rm.ends(rm.behind(z, w.FB, T, level, lag - 45., int(.12 * w.FB), lag), w.FB, 45.)
        for q, d in enumerate(np.r_[0., ASIDE]):
            e = T + (lag + d) / 1e3
            for c, v, i, j in zip(k, e, np.searchsorted(t, e + FROM / 1e3), np.searchsorted(t, e + TO / 1e3, side="right")):
                for x in range(i, j):
                    if x == c or s[x] > s[c] + OVER: continue
                    after = 1e3 * (t[x] - T); o = 1e3 * (t[x] - v); best[q, x] = max(best[q, x], 0 if ((after > -1) & (after < 9)).any() else 1 if not a - 46 <= o <= b - 44 else 2 if s[x] > level + top + rm.OVER else 3)
    return np.array([np.bincount(y[y >= 0], minlength=len(WHY)) for y in best])


def piece_of(j):
    """The piece of a recording that was cleaned."""
    import read_steps as rs, read_hours as rh, whale as w
    from read_islands import runs
    r, piece = j; name = r["file"]
    for go in range(3):
        try: n = w.length(name); a, b = [(s, min(s + rs.PIECE, b, n)) for a, b, _ in runs(name) for s in np.arange(a, min(b, n) - 20, rs.PIECE)][piece]; return rh.cut(name, int(r["bytes"]), a, b)[0]
        except OSError:
            if go == 2: raise
            time.sleep(3)


def reason(j):
    import read_steps as rs, remover as rm, whale as w
    from whales import echo_of
    z = w.clicks(piece_of(j)); L = [f for f in rs.find(z) if f[1] >= rm.EARLY]; C = rules(z, L, rm, w, echo_of); q = dict(recording=j[0]["recording"], place=j[0]["place"], lines=len(L))
    for i, k in enumerate(WHY): q[k], q[k + "_by_chance"] = int(C[0, i]), round(float(C[1:, i].mean()), 1)
    return q


def tools():
    """What the jobs share: the programs of the test, the three ways to clean, and which moments of a list still stand in another one."""
    import read_steps as rs, remover as rm, whale as w
    from whales import echo_of, lines
    locked = rm.SELF, rm.PULL
    def clean(x, way):
        rm.SELF, rm.PULL = locked if way == "locked" else (LOUD, RISE)
        try: return rm.out_of_hunting(x, w, lines, echo_of, rs.find, rm.ends, rm.ROUNDS if way == "locked" else ROUNDS, rs.BESIDE if way == "beside" else 0.)
        finally: rm.SELF, rm.PULL = locked
    return rs, rm, w, clean, lambda q, t: np.array([len(q["t"]) > 0 and np.abs(q["t"] - v).min() < .0015 for v in t], bool)


def strangers(x, cuts, least, loudness, seed, ways):
    """Strange clicks, laid as in read_steps.cleaned: into the echoes that are cut (cuts, behind clicks of at least so many dB) and anywhere. How many are listed, and how many still are after each way of cleaning?"""
    rs, rm, w, clean, there = tools(); z = w.clicks(x); g = np.random.default_rng(seed); W = []; T = [(u, 0) for u in g.uniform(1, len(x) / w.FS - 1, rs.LAID)]
    for d in cuts:
        if d["round"]: continue
        c = z["t"][(z["t"] >= d["mid"] - 30) & (z["t"] < d["mid"] + 30) & (z["s"] >= least)]; lag = d["ms"] + d["way"] * (c - d["mid"]); W += list(zip(c + (lag + d["begins"]) / 1e3, c + (lag + d["ends"]) / 1e3))
    if W: T += [(g.uniform(*W[i]), 1) for i in g.choice(len(W), min(rs.LAID, len(W)), replace=False)]
    keep = []
    for u in sorted(T):
        if 1 < u[0] < len(x) / w.FS - 1 and (not keep or u[0] - keep[-1][0] > .03): keep.append(u)
    T, inside = (np.array(v) for v in zip(*keep)); x2 = rs.lay(x, T, g.uniform(*loudness, len(T)), g); h = there(w.clicks(x2), T); left = {k: there(clean(x2, k)[1], T) for k in ways}
    return {k + e: int((h & v)[inside == i].sum()) for k, i in (("in_echo", 1), ("anywhere", 0)) for e, v in (("", True), *((f"_{n}", v) for n, v in left.items()))}


def one(j):
    rs, rm, w, clean, there = tools(); r, x = j[0], piece_of(j)
    z = w.clicks(x); L = [f for f in rs.find(z) if f[1] >= rm.EARLY]; o = {k: clean(x, k) for k in WAYS}; chance = lambda z: round(float(np.mean([behind(z, L, d).sum() for d in ASIDE])), 1); at = behind(z, L); q = dict(recording=r["recording"], place=r["place"], lines=len(L), at_echo=int(at.sum()), by_chance=chance(z), elsewhere=int((~at).sum()), clicks=len(z["t"]))
    for k in WAYS: a = o[k][1]; q.update({f"gone_{k}": sum(not rs.near(f, o[k][2]) for f in L), f"at_echo_{k}": int(behind(a, L).sum()), f"by_chance_{k}": chance(a), f"elsewhere_lost_{k}": int((~at & ~there(a, z["t"])).sum()), f"clicks_{k}": len(a["t"])})
    return {**q, **strangers(x, o["locked"][3], rm.SELF, rs.LOUDNESS, int(w.clock(r["file"])), ("locked", "faint"))}


def dim(j):
    """Is a stranger safe from the remover for faint clicks? Laid into the echoes which that one cuts itself, as loud as in the test and as faint as the finder can hear."""
    rs, rm, w, clean, _ = tools(); r, x = j[0], piece_of(j); cuts = clean(x, "faint")[3]; q = dict(recording=r["recording"], place=r["place"])
    for i, (k, v) in enumerate((("", rs.LOUDNESS), ("dim_", DIM)), 1): q.update({k + a: b for a, b in strangers(x, cuts, LOUD, v, int(w.clock(r["file"])) + i, ("faint",)).items()})
    return q


def pieces(folder): C = {r["recording"]: int(r["piece"]) for r in table(folder, "cleaned")}; return [(r, C[r["recording"]]) for r in table(folder, "recordings") if r["recording"] in C]


def over(job, fields, say, folder, out, processes):
    """One job for every clean recording. Rows are written as they come, and a run that was cut off (one piece may need 4 GB of memory) goes on where it stopped."""
    import read_steps as rs
    rs.load(); there = list(csv.DictReader(open(out))) if os.path.exists(out) else []; done = {r["recording"] for r in there}; J = [j for j in pieces(folder) if j[0]["recording"] not in done]; t = time.time()
    with open(out, "a", newline="") as f, get_context("fork").Pool(processes, maxtasksperchild=8) as pool:
        q = csv.DictWriter(f, fields, lineterminator="\n"); q.writeheader() if not there else None
        for i, r in enumerate(pool.imap_unordered(job, J), 1): q.writerow(r); f.flush(); print(i, "of", len(J), r["recording"], say(r), f"{time.time() - t:.0f} s", flush=True)
    R = sorted(csv.DictReader(open(out)), key=lambda r: r["recording"])
    with open(out, "w", newline="") as f: q = csv.DictWriter(f, fields, lineterminator="\n"); q.writeheader(); q.writerows(R)


def read(folder, out, processes=4): over(one, FIELDS, lambda r: f"{r['lines']} lines, gone {r['gone_locked']} {r['gone_faint']} {r['gone_beside']};", folder, out, processes)


def why(folder, out, processes=4, way="locked"):
    import read_steps, remover as rm
    if way == "faint": rm.SELF, rm.PULL = LOUD, RISE
    over(reason, ["recording", "place", "lines", *(f"{k}{e}" for k in WHY for e in ("", "_by_chance"))], lambda r: "", folder, out, processes)


def strange(folder, out, processes=4): over(dim, ["recording", "place", *(a + b + c for a in ("", "dim_") for b in ("in_echo", "anywhere") for c in ("", "_faint"))], lambda r: f"{r['dim_in_echo_faint']} of {r['dim_in_echo']}", folder, out, processes)


def sums(out):
    R = list(csv.DictReader(open(out))); D = np.random.default_rng(9).integers(len(R), size=(10000, len(R))); v = {k: np.array([float(r[k]) - float(r[k + "_by_chance"]) for r in R]) for k in WHY}; n = sum(v.values()); print(f"{out}: {len(R)} clean recordings. Loud echoes behind the clicks where the remover cuts: {n.sum():.0f}, less than by chance counts as a minus")
    for k, name in WHY.items(): q = np.percentile(100 * v[k][D].sum(1) / n[D].sum(1), (2.5, 97.5)); print(f"   {name:47s} {v[k].sum():6.0f} = {100 * v[k].sum() / n.sum():5.1f} of 100 ({q[0]:.0f} to {q[1]:.0f})")


def safe(out):
    R = list(csv.DictReader(open(out))); D = np.random.default_rng(9).integers(len(R), size=(10000, len(R))); print(f"{out}: {len(R)} clean recordings. Strange clicks, laid in and listed, that the remover for faint clicks leaves in the list")
    for a, v in (("", "22 to 42 dB, as in the test"), ("dim_", f"{DIM[0]:.0f} to {DIM[1]:.0f} dB")):
        for b, w in (("in_echo", "into the echoes that it cuts"), ("anywhere", "anywhere")): n, k = (np.array([float(r[a + b + c]) for r in R]) for c in ("", "_faint")); q = np.percentile(100 * k[D].sum(1) / n[D].sum(1), (2.5, 97.5)); print(f"   {v:28s} {w:30s} {k.sum():.0f} of {n.sum():.0f} = {100 * k.sum() / n.sum():.1f} ({q[0]:.1f} to {q[1]:.1f})")


def count(folder, out):
    R = list(csv.DictReader(open(out))); g = np.random.default_rng(9); D = g.integers(len(R), size=(10000, len(R))); v = {k: np.array([float(r[k]) for r in R]) for k in FIELDS[2:]}; C = {}
    for r in table(folder, "cleaned"): C.setdefault(r["recording"], []).append(int(r["new"]))
    assert len(C) == len(R) and all(len(C[r["recording"]]) == int(r["lines"]) and sum(C[r["recording"]]) == int(r["gone_locked"]) for r in R)          # the locked remover gives what stands in the table of the count
    def say(a, b): q = np.percentile(100 * a[D].sum(1) / np.maximum(1e-9, b[D].sum(1)), (2.5, 97.5)); return f"{a.sum():.0f} of {b.sum():.0f} = {100 * a.sum() / b.sum():.1f} ({q[0]:.1f} to {q[1]:.1f})"
    more = lambda k="": v["at_echo" + k] - v["by_chance" + k]; NAME = dict(locked="the locked remover", faint="faint clicks, too", beside="the same 40 ms too late")
    print(f"{folder}: {len(R)} clean recordings, one piece of each, {v['clicks'].sum():.0f} clicks")
    print(f"1. Loud echoes in the list of clicks\n   clicks where the echo of another one has to be {v['at_echo'].sum():.0f}, by chance {v['by_chance'].sum():.0f}, so loud echoes {more().sum():.0f}, {100 * more().sum() / v['clicks'].sum():.1f} of 100 clicks")
    for k in WAYS: print(f"   after {NAME[k]:24s} {v['at_echo_' + k].sum():.0f}, by chance {v['by_chance_' + k].sum():.0f}, so loud echoes left {say(more('_' + k), more())} of 100")
    few = v["by_chance"] <= FEW * v["clicks"]; print(f"   only the {few.sum()} recordings where at most {100 * FEW:.0f} of 100 clicks stand there by chance: loud echoes {more()[few].sum():.0f}, left " + ", ".join(f"{NAME[k]} {100 * more('_' + k)[few].sum() / more()[few].sum():.0f}" for k in WAYS) + " of 100")
    print("2. Lines gone, of 100")
    for k in WAYS: print(f"   {NAME[k]:24s} {say(v['gone_' + k], v['lines'])}")
    d = 100 * (v["gone_faint"] - v["gone_locked"])[D].sum(1) / v["lines"][D].sum(1); print(f"   faint clicks, too, less locked {100 * (v['gone_faint'] - v['gone_locked']).sum() / v['lines'].sum():+.1f} ({np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f})")
    print("3. What is no echo"); [print(f"   strange clicks laid {n:16s} still found: locked {say(v[k + '_locked'], v[k])}, faint clicks, too {say(v[k + '_faint'], v[k])}") for k, n in (("in_echo", "into the echoes"), ("anywhere", "anywhere"))]
    print("   listed clicks elsewhere, lost: " + ", ".join(f"{NAME[k]} {say(v['elsewhere_lost_' + k], v['elsewhere'])}" for k in WAYS))
    print("4. By place: recordings; lines gone, locked and with faint clicks; loud echoes, left by the locked remover, left with faint clicks")
    for p in dict.fromkeys(r["place"] for r in R): k = np.array([r["place"] == p for r in R]); print(f"   {p:12s} {k.sum():3d}; {v['gone_locked'][k].sum():4.0f} and {v['gone_faint'][k].sum():4.0f} of {v['lines'][k].sum():4.0f}; {more()[k].sum():5.0f}, {more('_locked')[k].sum():5.0f}, {more('_faint')[k].sum():5.0f}")


def every():
    F = "new", "known"; [count(f, f"{f}/fainter.csv") for f in F]; [sums(f"{f}/{n}.csv") for n in ("why", "why_faint") for f in F]; [safe(f"{f}/strange.csv") for f in F]


if __name__ == "__main__": dict(all=every, read=lambda f, o, p=4: read(f, o, int(p)), why=lambda f, o, p=4, way="locked": why(f, o, int(p), way), strange=lambda f, o, p=4: strange(f, o, int(p)), count=count, sum=sums, safe=safe)[sys.argv[1]](*sys.argv[2:])
