"""The Eastern Caribbean test of T-1852 with each recording as its own sequence.

Follows plan.md in this folder. The shuffle and the measures are those of T-1852
(experiments/coda_order_reversibility.py), imported and not changed. Only the
definition of a sequence changes.

Usage: python3 -I by_recording.py <path to rsos211737_si_002.xlsx>   (needs numpy)
"""
import sys, math, random, hashlib, collections, pathlib
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import coda_order_reversibility as T  # noqa: E402

SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
# The seven groups that T-1852 set aside with its screen (its table in section 2).
DROPPED = {("DOM", "2020-03-10"), ("STV", "2020-03-13"), ("GUA", "2020-01-18"), ("MNT", "2020-01-17"),
           ("STV", "2019-02-27"), ("MAR", "2020-02-26"), ("DOM", "2019-04-16")}
MODE = "strict_no_pm1"
SEED_A = T.SEED + 101          # the seed T-1852 used for this collection
SEED_C = 20270102
N_DRAWS = 200
N_SHUF_C = 200


def load(path):
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == SHA, "SHA-256 differs"
    groups = collections.defaultdict(list)
    nvalid = 0
    for r in T._read_xlsx_sheet(pathlib.Path(path), "FULL"):
        y, m, d, n = (r.get(k, "").strip() for k in ("Year", "Month", "Day", "NumClicks"))
        if not (y and m and d and n):
            continue
        try:
            y, m, d, n = int(float(y)), int(float(m)), int(float(d)), int(float(n))
        except ValueError:
            continue
        if not 2018 <= y <= 2020 or n < 3 or T._extract_ici_gaps(r, n, prefix="ICI") is None:
            continue
        nvalid += 1
        key = (r.get("LocName", "").strip() or "no_place", f"{y:04d}-{m:02d}-{d:02d}")
        groups[key].append((n, r.get("REC", "").strip()))
    cand = {k: v for k, v in groups.items() if len(v) >= T.MIN_RAW}
    kept = {k: v for k, v in cand.items() if k not in DROPPED}
    return nvalid, len(cand), kept


def day_records(kept):
    return [dict(seq_id=k, day=k, COUNT=[n for n, _ in kept[k]]) for k in sorted(kept)]


def runs_of(v):
    """Unbroken runs of rows with the same recording name."""
    out = [[v[0]]]
    for x in v[1:]:
        if x[1] == out[-1][-1][1]:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def recording_records(kept, min_raw=1):
    recs = []
    for k in sorted(kept):
        for i, run in enumerate(runs_of(kept[k])):
            if len(run) >= min_raw:
                recs.append(dict(seq_id=(k, i, run[0][1]), day=k, COUNT=[n for n, _ in run]))
    return recs


def random_cut_records(kept, rng):
    recs = []
    for k in sorted(kept):
        v = kept[k]
        n_cuts = len(runs_of(v)) - 1
        cuts = sorted(rng.sample(range(1, len(v)), n_cuts)) if n_cuts else []
        for i, (a, b) in enumerate(zip([0] + cuts, cuts + [len(v)])):
            recs.append(dict(seq_id=(k, i), day=k, COUNT=[n for n, _ in v[a:b]]))
    return recs


def light_score(records, mode, n_shuf, seed):
    """A-B-A excess and order gain with the shuffle and measures of T-1852, no leave-one-out."""
    seqs = [c for c in (T.collapse_sequence(r["COUNT"], mode) for r in records) if len(c) >= T.MIN_COLLAPSED]
    obs_aba, _, n_aba, n_tri = T.aba_stats(seqs)
    if not seqs or n_tri == 0:
        return dict(n_seqs=len(seqs), n_tri=n_tri, excess=math.nan, lz_gain=math.nan)
    enc, sym2ch = T.encode_sequences(seqs)
    obs_lz = T.lz_entropy_encoded(enc)
    null_aba, null_lz = [], []
    for k in range(n_shuf):
        rng = random.Random(seed * 100003 + k)
        sh = [T.constrained_block_shuffle(s, rng, T.BLOCK_PRIMARY, mode) for s in seqs]
        null_aba.append(T.aba_stats(sh)[0])
        null_lz.append(T.lz_entropy_encoded(["".join(sym2ch[x] for x in s) for s in sh]))
    return dict(n_seqs=len(seqs), n_sym=sum(len(s) for s in seqs), n_tri=n_tri, obs=obs_aba,
                excess=obs_aba - float(np.mean(null_aba)), lz_gain=float(np.mean(null_lz)) - obs_lz,
                p_aba=(1 + sum(1 for x in null_aba if x >= obs_aba - 1e-12)) / (n_shuf + 1))


_KEPT = None


def _draw(i):
    rng = random.Random(SEED_C * 1000 + i)
    return light_score(random_cut_records(_KEPT, rng), MODE, N_SHUF_C, SEED_C + i)


def _init(kept):
    global _KEPT
    _KEPT = kept


def where_returns_fall(kept):
    """D: in the sequences of A, A-B-A among triples inside one recording and among triples that touch two."""
    seqs = []
    for k in sorted(kept):
        v = kept[k]
        out = [v[0]]
        for x in v[1:]:
            if abs(x[0] - out[-1][0]) > 1:
                out.append(x)
        if len(out) >= T.MIN_COLLAPSED:
            seqs.append(out)
    inside = [[a[1] == b[1] == c[1] for a, b, c in zip(s, s[1:], s[2:])] for s in seqs]
    syms = [[x[0] for x in s] for s in seqs]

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
        rng = random.Random(SEED_A * 100003 + k)
        sh = [T.constrained_block_shuffle(s, rng, T.BLOCK_PRIMARY, MODE) for s in syms]
        a, _, c, _ = count(sh)
        ni.append(a / ti); nc.append(c / tc)
    print(f"  triples inside one recording : {hi}/{ti} = {hi / ti:.4f}; in shuffles {np.mean(ni):.4f}; "
          f"excess {hi / ti - np.mean(ni):+.4f}; shuffles at or above: {sum(1 for x in ni if x >= hi / ti - 1e-12)} of {T.N_SHUF}")
    print(f"  triples that touch two       : {hc}/{tc} = {hc / tc:.4f}; in shuffles {np.mean(nc):.4f}; "
          f"excess {hc / tc - np.mean(nc):+.4f}; shuffles at or above: {sum(1 for x in nc if x >= hc / tc - 1e-12)} of {T.N_SHUF}")


def main():
    nvalid, ncand, kept = load(sys.argv[1])
    print(f"valid calls of 2018 to 2020: {nvalid}; groups of 20 or more: {ncand}; kept: {len(kept)} with {sum(len(v) for v in kept.values())} calls")
    print("T-1852 gives: 7,395 valid, 66 groups, 59 kept with 6,346 calls")
    n_runs = sum(len(runs_of(v)) for v in kept.values())
    print(f"runs of one recording in the kept groups: {n_runs}; cuts: {n_runs - len(kept)}")

    print("\n==== A. Replication: one sequence per place and date, as T-1852 ====")
    print("T-1852 gives: 30 seqs, 704 symbols, 644 triples; A-B-A 0.4938 vs 0.4602, excess +0.0336, p=0.0010; LZ gain +0.0379, p=0.0250")
    a = T.evaluate_order(day_records(kept), "COUNT", MODE, block=T.BLOCK_PRIMARY, n_shuf=T.N_SHUF, seed=SEED_A)
    T.print_order_block("A", a)

    print("\n==== B. The test: one sequence per unbroken run of one recording ====")
    recs_b = recording_records(kept)
    b = T.evaluate_order(recs_b, "COUNT", MODE, block=T.BLOCK_PRIMARY, n_shuf=T.N_SHUF, seed=SEED_A)
    T.print_order_block("B", b)

    print("\n==== Sensitivity of B ====")
    T.print_order_block("B, runs of 20 raw calls or more",
                        T.evaluate_order(recording_records(kept, 20), "COUNT", MODE, block=T.BLOCK_PRIMARY, n_shuf=T.N_SHUF, seed=SEED_A))
    T.print_order_block("A with no_repeat (for comparison)",
                        T.evaluate_order(day_records(kept), "COUNT", "no_repeat", block=T.BLOCK_PRIMARY, n_shuf=T.N_SHUF, seed=SEED_A))
    T.print_order_block("B with no_repeat",
                        T.evaluate_order(recs_b, "COUNT", "no_repeat", block=T.BLOCK_PRIMARY, n_shuf=T.N_SHUF, seed=SEED_A))

    print(f"\n==== C. The same number of cuts at random places: {N_DRAWS} draws, {N_SHUF_C} shuffles each ====")
    with Pool(8, initializer=_init, initargs=(kept,)) as pool:
        draws = pool.map(_draw, range(N_DRAWS))
    ex = sorted(d["excess"] for d in draws if not math.isnan(d["excess"]))
    lz = sorted(d["lz_gain"] for d in draws if not math.isnan(d["lz_gain"]))
    tri = sorted(d["n_tri"] for d in draws)
    q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]
    print(f"  draws scored: {len(ex)}")
    print(f"  triples per draw   : median {q(tri, .5)}, 2.5% {q(tri, .025)}, 97.5% {q(tri, .975)}   (B: {b.get('n_triples')})")
    print(f"  A-B-A excess       : median {q(ex, .5):+.4f}, 2.5% {q(ex, .025):+.4f}, 97.5% {q(ex, .975):+.4f}")
    print(f"  order gain (LZ)    : median {q(lz, .5):+.4f}, 2.5% {q(lz, .025):+.4f}, 97.5% {q(lz, .975):+.4f}")
    if b.get("supported") is not None and "aba_excess" in b:
        below = sum(1 for x in ex if x <= b["aba_excess"])
        print(f"  draws with an A-B-A excess at or below that of B ({b['aba_excess']:+.4f}): {below} of {len(ex)}")
        below = sum(1 for x in lz if x <= b["lz_gain"])
        print(f"  draws with an order gain at or below that of B ({b['lz_gain']:+.4f}): {below} of {len(lz)}")
        pd = sum(1 for d in draws if d.get("p_aba", 1) <= 0.025)
        print(f"  draws whose own A-B-A p is 0.025 or less: {pd} of {len(draws)}")

    print("\n==== D. Where the returns fall, in the sequences of A (descriptive) ====")
    where_returns_fall(kept)


if __name__ == "__main__":
    main()
