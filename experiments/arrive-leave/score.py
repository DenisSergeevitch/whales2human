"""Surface coda type and the wearer's activity, rule chosen on Unit A and scored on the other units.

Usage: python3 -I experiments/arrive-leave/score.py RETAG_CSV S06_DIR [--any] [--halves]

Every rule is in plan.md (rules 1 to 14). --any: codas of all callers (secondary, no vote).
--halves: active/quiet at the tag median instead of terciles (sensitivity, no vote).
"""
import collections
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import s06  # noqa: E402
import windows as wd  # noqa: E402

LONG = 30 * 60.0      # s, long stay
LOOK = 60             # s, activity look-back
VEDBA_WIN = 2.0       # s, running mean removed from A
MAXD = 20.0           # m, eligible depth
MIN_DEV = 10          # own Unit A codas of a type in active + quiet
SHIFT_EDGE = 300      # s
DRAWS = 2000
HALVES = "--halves" in sys.argv
wd.ANY = "--any" in sys.argv
FORCE = sys.argv[sys.argv.index("--type") + 1] if "--type" in sys.argv else None  # post hoc only


def running_mean(x, k):
    c = np.cumsum(np.r_[np.zeros((1,) + x.shape[1:]), x], axis=0)
    h = k // 2
    i = np.arange(len(x))
    lo, hi = np.clip(i - h, 0, len(x)), np.clip(i - h + k, 0, len(x))
    return (c[hi] - c[lo]) / (hi - lo)[:, None] if x.ndim > 1 else (c[hi] - c[lo]) / (hi - lo)


def tag_record(folder, tag):
    import glob
    f = glob.glob(os.path.join(folder, f"sw??_{tag}prh*.mat"))
    if len(f) != 1:
        return None
    m = s06.loadmat(f[0], repair=("faults", "end"), variable_names=["p", "A", "fs"])
    fs = float(np.ravel(m["fs"])[0])
    z = np.nan_to_num(np.ravel(m["p"]).astype(float))
    k = max(1, int(round(wd.SMOOTH * fs)))
    zs = np.convolve(z, np.ones(k) / k, mode="same")  # same smoothing as windows.depth_record
    A = np.nan_to_num(np.asarray(m["A"], float))
    d = np.linalg.norm(A - running_mean(A, max(1, int(round(VEDBA_WIN * fs)))), axis=1)
    C = np.r_[0.0, np.cumsum(d)]
    return fs, zs, C


def build(retag, folder):
    calls = wd.read_codas(retag)
    dup = wd.doubles(calls)
    stays, codas = [], []
    for tag in sorted(calls):
        rec = tag_record(folder, tag)
        if rec is None:
            continue
        fs, zs, C = rec
        n = len(zs)
        dives = wd.cycle(fs, zs)
        tstays = []
        for a, b, oa, ob in wd.stays(fs, zs, dives):
            if b - a < LONG:
                continue
            a0 = int(np.ceil(a))
            L = int(np.floor(b - a0))
            g = a0 + np.arange(L)
            j1 = np.minimum((g * fs).astype(int), n)
            j0 = ((g - LOOK) * fs).astype(int)
            ok = (g - LOOK >= a) & (j1 < n) & (j0 >= 0)
            act = np.full(L, np.nan)
            act[ok] = (C[j1[ok]] - C[j0[ok]]) / np.maximum(j1[ok] - j0[ok], 1)
            ok &= zs[np.minimum(j1, n - 1)] <= MAXD
            act[~ok] = np.nan
            tstays.append(dict(tag=tag, a=a, b=b, a0=a0, L=L, act=act))
        vals = np.concatenate([s["act"][~np.isnan(s["act"])] for s in tstays]) if tstays else np.array([])
        if len(vals) == 0:
            continue
        q1, q2 = (np.quantile(vals, [.5, .5]) if HALVES else np.quantile(vals, [1 / 3, 2 / 3]))
        for s in tstays:
            st = np.full(s["L"], np.nan)
            e = ~np.isnan(s["act"])
            st[e] = 0
            st[e & (s["act"] <= q1)] = -1
            st[e & (s["act"] >= q2) & ~((s["act"] <= q1))] = 1
            if HALVES:
                st[e & (s["act"] > q1)] = 1
            s["state"] = st
            s["id"] = len(stays)
            stays.append(s)
            for i, (t, typ, unit, name, date, nc, ici) in enumerate(calls[tag]):
                if (tag, i) in dup or not (s["a"] <= t < s["b"]):
                    continue
                idx = int(np.floor(t - s["a0"]))
                if not 0 <= idx < s["L"]:
                    continue
                # the Date column mixes spellings (e.g. Hebrew month names); the tag's day number is the date key
                codas.append(dict(tag=tag, unit=unit, name=name, date="day" + tag[:-1], t=t, type=typ, stay=s["id"], idx=idx,
                                  depth=float(zs[min(int(t * fs), n - 1)]), since=t - s["a"]))
    return stays, codas, len(dup)


def states_for(stays, codas, shifts=None):
    out = np.empty(len(codas))
    for k, c in enumerate(codas):
        s = stays[c["stay"]]
        i = c["idx"] if shifts is None else (c["idx"] + shifts[c["stay"]]) % s["L"]
        out[k] = s["state"][i]
    return out


def logor(aT, qT, aN, qN):
    return np.log((aT + .5) * (qN + .5) / ((aN + .5) * (qT + .5)))


def pick(state, types, mask):
    """Rule 10: type with the largest |log OR| among types with >= MIN_DEV codas in active + quiet."""
    use = mask & (np.abs(state) == 1)
    best = (None, 0.0, 0.0)
    for T in sorted(set(types[use])):
        isT = types == T
        if (use & isT).sum() < MIN_DEV:
            continue
        aT, qT = (use & isT & (state == 1)).sum(), (use & isT & (state == -1)).sum()
        aN, qN = (use & ~isT & (state == 1)).sum(), (use & ~isT & (state == -1)).sum()
        v = logor(aT, qT, aN, qN)
        if abs(v) > abs(best[1]):
            best = (T, v, abs(v))
    return best


def mh(state, types, strata, mask, T):
    R = S = 0.0
    for g in sorted(set(strata[mask])):
        u = mask & (strata == g) & (np.abs(state) == 1)
        isT = types == T
        a, b = (u & isT & (state == 1)).sum(), (u & isT & (state == -1)).sum()
        c, d = (u & ~isT & (state == 1)).sum(), (u & ~isT & (state == -1)).sum()
        n = a + b + c + d
        if n == 0 or (a + b) == 0 or (c + d) == 0 or (a + c) == 0 or (b + d) == 0:
            continue
        R += a * d / n
        S += b * c / n
    if R == 0 or S == 0:
        return np.nan
    return np.log(R / S)


def draw_shifts(stays, rng):
    return {s["id"]: int(rng.integers(SHIFT_EDGE, s["L"] - SHIFT_EDGE + 1)) for s in stays}


def main():
    stays, codas, nd = build(sys.argv[1], sys.argv[2])
    label = ("ALL CALLERS (secondary, no vote)" if wd.ANY else "own codas") + (", halves at the median (sensitivity)" if HALVES else ", terciles (planned)")
    print(f"== {label}")
    print(f"{nd} codas credited by two tags left out; {len(stays)} long stays; {len(codas)} codas in long stays")
    st = states_for(stays, codas)
    types = np.array([c["type"] for c in codas])
    unit = np.array([c["unit"] for c in codas])
    tag = np.array([c["tag"] for c in codas])
    name = np.array([c["name"] for c in codas])
    date = np.array([c["date"] for c in codas])
    depth = np.array([c["depth"] for c in codas])
    since = np.array([c["since"] for c in codas])
    dev = unit == wd.DEV_UNIT
    test = ~dev
    print("\nper tag: codas quiet / middle / active / not eligible")
    for t in sorted(set(tag)):
        u = tag == t
        print(f"  {unit[u][0]:4} {t:5} {name[u][0]:8} {np.sum(u & (st == -1)):4} {np.sum(u & (st == 0)):4} {np.sum(u & (st == 1)):4} {np.sum(u & np.isnan(st)):4}")
    print("\nDEVELOPMENT (Unit A): types with active + quiet counts")
    use = dev & (np.abs(st) == 1)
    for T, n in collections.Counter(types[use]).most_common():
        isT = types == T
        print(f"  {T:7} active {np.sum(use & isT & (st == 1)):4} quiet {np.sum(use & isT & (st == -1)):4}"
              + (f"  log OR {logor(np.sum(use & isT & (st == 1)), np.sum(use & isT & (st == -1)), np.sum(use & ~isT & (st == 1)), np.sum(use & ~isT & (st == -1))):+.3f}" if n >= MIN_DEV else "  (fewer than 10)"))
    T, v, av = pick(st, types, dev)
    if FORCE:  # POST HOC, added after the planned run: carry a named type instead of the rule-10 pick
        use = dev & (np.abs(st) == 1)
        isT = types == FORCE
        T = FORCE
        v = logor(np.sum(use & isT & (st == 1)), np.sum(use & isT & (st == -1)), np.sum(use & ~isT & (st == 1)), np.sum(use & ~isT & (st == -1)))
        av = abs(v)
        print(f"\nPOST HOC: type forced to {FORCE}; the gate p below still compares with the max over types (rule 11)")
    if T is None:
        print("no type qualifies on Unit A: not testable")
        return
    sign = np.sign(v)
    rng = np.random.default_rng(0)
    devstays = [s for s in stays if any(c["stay"] == s["id"] and c["unit"] == wd.DEV_UNIT for c in codas)]
    null = []
    for _ in range(DRAWS):
        sh = draw_shifts(devstays, rng)
        sh.update({s["id"]: 0 for s in stays if s["id"] not in sh})
        null.append(pick(states_for(stays, codas, sh), types, dev)[2])
    pg = (1 + np.sum(np.array(null) >= av - 1e-12)) / (DRAWS + 1)
    gate = pg < .05
    print(f"\nRULE: T* = {T}, direction {'commoner when ACTIVE' if sign > 0 else 'commoner when QUIET'}, log OR {v:+.3f}; gate p = {pg:.4f} -> {'PASSED (found)' if gate else 'FAILED (not found)'}")

    obs = mh(st, types, tag, test, T) * sign
    rng = np.random.default_rng(1)
    teststays = [s for s in stays if any(c["stay"] == s["id"] and c["unit"] != wd.DEV_UNIT for c in codas)]
    tn = []
    for _ in range(DRAWS):
        sh = draw_shifts(teststays, rng)
        sh.update({s["id"]: 0 for s in stays if s["id"] not in sh})
        x = mh(states_for(stays, codas, sh), types, tag, test, T)
        tn.append(np.nan if np.isnan(x) else x * sign)
    tn = np.array(tn)
    valid = ~np.isnan(tn)
    pt = (1 + np.sum(tn[valid] >= obs - 1e-12)) / (valid.sum() + 1) if not np.isnan(obs) else np.nan
    print(f"\nTEST (units other than A): MH log OR of {T}, in the development direction = {obs:+.3f}; one-sided p = {pt:.4f} ({valid.sum()} valid draws)")
    print("units: active codas, quiet codas, T* active/quiet, pooled log OR (dev direction), qualifies")
    qual = []
    for u_ in sorted(set(unit[test])):
        u = test & (unit == u_) & (np.abs(st) == 1)
        isT = types == T
        a, q = np.sum(u & (st == 1)), np.sum(u & (st == -1))
        aT, qT = np.sum(u & isT & (st == 1)), np.sum(u & isT & (st == -1))
        lo = logor(aT, qT, a - aT, q - qT) * sign
        ok = a >= 5 and q >= 5 and aT + qT >= 3
        if ok:
            qual.append(lo)
        print(f"  {u_:4} {a:4} {q:4}   {aT:3}/{qT:<3}  {lo:+.3f}  {'yes' if ok else 'no'}")
    nq, same = len(qual), int(np.sum(np.array(qual) > 0))
    if not gate:
        verdict = "NOT FOUND: the gate failed, no rule carried (test numbers above are for the record only)"
    elif nq < 3:
        verdict = f"NOT TESTABLE: {nq} qualifying units"
    elif obs > 0 and pt < .05 and same >= 2 * nq / 3:
        verdict = f"HELD: {same} of {nq} qualifying units in the development direction"
    else:
        verdict = f"FAILED: MH {obs:+.3f}, p {pt:.4f}, {same} of {nq} qualifying units in the development direction"
    print(f"\nVERDICT: {verdict}")

    print("\nREPORTED WHATEVER COMES OUT (no vote)")
    print("per tag, log OR of T* (dev direction), active/quiet counts of T* and of all:")
    for t in sorted(set(tag)):
        u = (tag == t) & (np.abs(st) == 1)
        isT = types == T
        aT, qT, a, q = np.sum(u & isT & (st == 1)), np.sum(u & isT & (st == -1)), np.sum(u & (st == 1)), np.sum(u & (st == -1))
        print(f"  {unit[tag == t][0]:4} {t:5} {name[tag == t][0]:8} {date[tag == t][0]:11} T* {aT:3}/{qT:<3} all {a:3}/{q:<3} log OR {logor(aT, qT, a - aT, q - qT) * sign:+.3f}")
    for lab, m in (("development", dev), ("test", test)):
        print(f"median depth at codas, {lab}: quiet {np.median(depth[m & (st == -1)]) if np.any(m & (st == -1)) else np.nan:.1f} m, active {np.median(depth[m & (st == 1)]) if np.any(m & (st == 1)) else np.nan:.1f} m;"
              f" median time since stay start: quiet {np.median(since[m & (st == -1)]) / 60 if np.any(m & (st == -1)) else np.nan:.0f} min, active {np.median(since[m & (st == 1)]) / 60 if np.any(m & (st == 1)) else np.nan:.0f} min")
    band = np.digitize(depth, [2, 5])
    print(f"test MH log OR stratified by tag x depth band (0-2, 2-5, 5-20 m): {mh(st, types, np.char.add(tag, band.astype(str)), test, T) * sign:+.3f}")
    for lab, key in (("whale", name), ("date", date)):
        print(f"test MH leaving one {lab} out: " + ", ".join(f"{k} {mh(st, types, tag, test & (key != k), T) * sign:+.3f}" for k in sorted(set(key[test]))))


if __name__ == "__main__":
    main()
