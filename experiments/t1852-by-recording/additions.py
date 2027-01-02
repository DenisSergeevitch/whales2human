"""Added after the first run and after an audit of the page. Not in the plan.

1. Which days of A are lost in B, which enter, and where the triples of B come from.
2. C again with the same cuts and shuffles, counting cuttings that reach p <= 0.025
   on the A-B-A return, on the order gain, and on both (the bar of T-1852 asks both).
3. A and B with other seeds for the shuffles.
4. D again with shuffles that move calls only inside their own recording.
5. C: the share of triples in the random pieces that touch two recordings or more.
6. D of point 4 with other seeds, and how many triples can change at all.
7. B with longer shuffles (T-1852 proposes 12 swaps per call).

Points 5 to 7 were added after a second audit.

Usage: python3 -I additions.py <path to rsos211737_si_002.xlsx>   (needs numpy)
"""
import sys, random, pathlib, collections
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import by_recording as R  # noqa: E402

T = R.T
_KEPT = None


def _init(kept):
    global _KEPT
    _KEPT = kept


def collapsed(records, mode=R.MODE):
    out = []
    for r in records:
        c = T.collapse_sequence(r["COUNT"], mode)
        if len(c) >= T.MIN_COLLAPSED:
            out.append((r["day"], c))
    return out


def _draw_both(i):
    """Same cuts and shuffle seeds as by_recording._draw, with the p of the order gain as well."""
    rng = random.Random(R.SEED_C * 1000 + i)
    seqs = [c for _, c in collapsed(R.random_cut_records(_KEPT, rng))]
    obs_aba = T.aba_stats(seqs)[0]
    enc, sym2ch = T.encode_sequences(seqs)
    obs_lz = T.lz_entropy_encoded(enc)
    na = nl = 0
    for k in range(R.N_SHUF_C):
        r2 = random.Random((R.SEED_C + i) * 100003 + k)
        sh = [T.constrained_block_shuffle(s, r2, T.BLOCK_PRIMARY, R.MODE) for s in seqs]
        na += T.aba_stats(sh)[0] >= obs_aba - 1e-12
        nl += T.lz_entropy_encoded(["".join(sym2ch[x] for x in s) for s in sh]) <= obs_lz + 1e-12
    return (1 + na) / (R.N_SHUF_C + 1), (1 + nl) / (R.N_SHUF_C + 1)


def shuffle_inside_recording(syms, recs, rng, block, per_call=12):
    """The strict shuffle of T-1852 with one more condition: two calls swap only if they are in one recording.
    With one name for all calls it is the shuffle of T-1852; per_call is its number of proposed swaps per call."""
    x = list(syms)
    n = len(x)
    for _ in range(per_call * n):
        i = rng.randrange(n)
        b = (i // block) * block
        j = rng.randrange(b, min(b + block, n))
        if i == j or x[i] == x[j] or recs[i] != recs[j]:
            continue
        x[i], x[j] = x[j], x[i]
        if any(0 <= a < n - 1 and abs(x[a] - x[a + 1]) <= 1 for a in (i - 1, i, j - 1, j)):
            x[i], x[j] = x[j], x[i]
    return x


def _share_touching(i):
    """For cutting i of C: the share of triples in its scored pieces that touch two recordings or more."""
    rng = random.Random(R.SEED_C * 1000 + i)
    tot = touch = 0
    for k in sorted(_KEPT):
        v = _KEPT[k]
        n_cuts = len(R.runs_of(v)) - 1
        cuts = sorted(rng.sample(range(1, len(v)), n_cuts)) if n_cuts else []
        for a, b in zip([0] + cuts, cuts + [len(v)]):
            piece = v[a:b]
            out = [piece[0]]
            for x in piece[1:]:
                if abs(x[0] - out[-1][0]) > 1:
                    out.append(x)
            if len(out) >= T.MIN_COLLAPSED:
                for x, y, z in zip(out, out[1:], out[2:]):
                    tot += 1
                    touch += not (x[1] == y[1] == z[1])
    return touch / tot


def _long_shuffle(args):
    """B with per_call proposed swaps per call: A-B-A excess and p over 1,000 shuffles."""
    per_call, seed = args
    seqs = [c for _, c in collapsed(R.recording_records(_KEPT))]
    obs = T.aba_stats(seqs)[0]
    null = []
    for k in range(T.N_SHUF):
        rng = random.Random(seed * 100003 + k)
        null.append(T.aba_stats([shuffle_inside_recording(s, [0] * len(s), rng, T.BLOCK_PRIMARY, per_call) for s in seqs])[0])
    return per_call, obs - float(np.mean(null)), (1 + sum(1 for x in null if x >= obs - 1e-12)) / (T.N_SHUF + 1)


def main():
    _, _, kept = R.load(sys.argv[1])

    print("==== 1. Days of A and of B ====")
    a_days = {d for d, _ in collapsed(R.day_records(kept))}
    b_seqs = collapsed(R.recording_records(kept))
    b_days = {d for d, _ in b_seqs}
    print(f"days of A: {len(a_days)}; days of B: {len(b_days)}; days of A without a sequence in B: {len(a_days - b_days)}; days of B that A does not have: {sorted(b_days - a_days)}")
    print(f"triples of B on days that A does not have: {sum(len(c) - 2 for d, c in b_seqs if d not in a_days)}")
    by_place = collections.Counter()
    for d, c in b_seqs:
        by_place[d[0]] += len(c) - 2
    print(f"triples of B by place: {dict(by_place)}")

    print("\n==== 2. C, the same 200 cuttings: how many reach p <= 0.025 ====")
    with Pool(8, initializer=_init, initargs=(kept,)) as pool:
        ps = pool.map(_draw_both, range(R.N_DRAWS))
    print(f"on the A-B-A return: {sum(1 for a, l in ps if a <= 0.025)} of {len(ps)}; on the order gain: {sum(1 for a, l in ps if l <= 0.025)}; on both: {sum(1 for a, l in ps if a <= 0.025 and l <= 0.025)}")

    print("\n==== 3. Other seeds for the shuffles (1,000 shuffles each) ====")
    for name, recs, n in (("A", R.day_records(kept), 8), ("B", R.recording_records(kept), 30)):
        res = [T.evaluate_order(recs, "COUNT", R.MODE, block=T.BLOCK_PRIMARY, n_shuf=T.N_SHUF, seed=20270102 + s) for s in range(n)]
        pa = sorted(r["p_aba"] for r in res); pl = sorted(r["p_lz"] for r in res); ex = sorted(r["aba_excess"] for r in res)
        print(f"{name}, {n} seeds: A-B-A excess {ex[0]:+.4f} to {ex[-1]:+.4f}, p {pa[0]:.4f} to {pa[-1]:.4f}, seeds with p <= 0.025: {sum(1 for p in pa if p <= 0.025)}; "
              f"order gain p {pl[0]:.4f} to {pl[-1]:.4f}, seeds with p <= 0.025: {sum(1 for p in pl if p <= 0.025)}")

    print("\n==== 4. D with shuffles that stay inside one recording ====")
    seqs = []
    for k in sorted(kept):
        v = kept[k]
        out = [v[0]]
        for x in v[1:]:
            if abs(x[0] - out[-1][0]) > 1:
                out.append(x)
        if len(out) >= T.MIN_COLLAPSED:
            seqs.append(out)
    syms = [[x[0] for x in s] for s in seqs]
    recs = [[x[1] for x in s] for s in seqs]
    inside = [[a == b == c for a, b, c in zip(r, r[1:], r[2:])] for r in recs]

    def count(ss):
        hi = ti = hc = tc = 0
        for s, fl in zip(ss, inside):
            for i, f in enumerate(fl):
                hit = s[i] == s[i + 2]
                if f:
                    ti += 1; hi += hit
                else:
                    tc += 1; hc += hit
        return hi, ti, hc, tc

    hi, ti, hc, tc = count(syms)
    ni, nc = [], []
    for k in range(T.N_SHUF):
        rng = random.Random(20270102 * 100003 + k)
        a, _, c, _ = count([shuffle_inside_recording(s, r, rng, T.BLOCK_PRIMARY) for s, r in zip(syms, recs)])
        ni.append(a / ti); nc.append(c / tc)
    print(f"  triples inside one recording : {hi}/{ti} = {hi / ti:.4f}; in shuffles {np.mean(ni):.4f}; excess {hi / ti - np.mean(ni):+.4f}; shuffles at or above: {sum(1 for x in ni if x >= hi / ti - 1e-12)} of {T.N_SHUF}")
    print(f"  triples that touch two       : {hc}/{tc} = {hc / tc:.4f}; in shuffles {np.mean(nc):.4f}; excess {hc / tc - np.mean(nc):+.4f}; shuffles at or above: {sum(1 for x in nc if x >= hc / tc - 1e-12)} of {T.N_SHUF}")

    print("\n==== 5. C: share of triples in the random pieces that touch two recordings or more ====")
    with Pool(8, initializer=_init, initargs=(kept,)) as pool:
        sh = sorted(pool.map(_share_touching, range(R.N_DRAWS)))
    q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]
    print(f"median {100 * q(sh, .5):.1f}%, 2.5% {100 * q(sh, .025):.1f}%, 97.5% {100 * q(sh, .975):.1f}%   (A: {100 * tc / (ti + tc):.1f}%, B: 0)")

    print("\n==== 6. D inside one recording: 20 other seeds, and triples that can change ====")
    ci, cc = [], []
    for sd in range(20):
        ni, nc = [], []
        for k in range(T.N_SHUF):
            rng = random.Random((20270200 + sd) * 100003 + k)
            a, _, c, _ = count([shuffle_inside_recording(s, r, rng, T.BLOCK_PRIMARY) for s, r in zip(syms, recs)])
            ni.append(a / ti); nc.append(c / tc)
        ci.append(sum(1 for x in ni if x >= hi / ti - 1e-12)); cc.append(sum(1 for x in nc if x >= hc / tc - 1e-12))
    print(f"shuffles at or above, of 1,000: inside one recording {min(ci)} to {max(ci)} (median {sorted(ci)[10]}); touching two {min(cc)} to {max(cc)} (median {sorted(cc)[10]})")
    for name, same in (("shuffle of T-1852", True), ("shuffle inside one recording", False)):
        fixed_i = fixed_c = 0
        moved = [[False] * len(fl) for fl in inside]
        for k in range(300):
            rng = random.Random(20270300 * 100003 + k)
            for si, (s, r) in enumerate(zip(syms, recs)):
                x = shuffle_inside_recording(s, [0] * len(s) if same else r, rng, T.BLOCK_PRIMARY)
                for i in range(len(s) - 2):
                    if x[i] != s[i] or x[i + 2] != s[i + 2]:
                        moved[si][i] = True
        for fl, mv in zip(inside, moved):
            for f, m in zip(fl, mv):
                if not m:
                    if f: fixed_i += 1
                    else: fixed_c += 1
        print(f"{name}: triples whose first and third call never changed in 300 shuffles: inside one recording {fixed_i} of {ti}, touching two {fixed_c} of {tc}")

    print("\n==== 7. B with longer shuffles (proposed swaps per call; 6 seeds each, 1,000 shuffles) ====")
    jobs = [(pc, 20270400 + sd) for pc in (12, 60, 240) for sd in range(6)]
    with Pool(8, initializer=_init, initargs=(kept,)) as pool:
        res = pool.map(_long_shuffle, jobs)
    for pc in (12, 60, 240):
        ex = sorted(e for c, e, p in res if c == pc); pp = sorted(p for c, e, p in res if c == pc)
        print(f"{pc:>3} per call: A-B-A excess {ex[0]:+.4f} to {ex[-1]:+.4f}; p {pp[0]:.4f} to {pp[-1]:.4f}; runs with p <= 0.025: {sum(1 for p in pp if p <= 0.025)} of {len(pp)}")


if __name__ == "__main__":
    main()
