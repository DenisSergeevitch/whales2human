#!/usr/bin/env python3
"""Head-to-head plant and live scores for the slowing walk. Audio stays outside the tree.

    python3 -I experiments/slow-caller/bench.py --split develop
    python3 -I experiments/slow-caller/bench.py --split independent
    python3 -I experiments/slow-caller/bench.py --live
"""
import argparse, csv, os, pathlib, sys, time
os.environ.setdefault("NUMBA_CACHE_DIR", "/tmp/numba-cache")
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "experiments" / "own-clicks"), str(HERE)]
import numpy as np
import listen, ear, walk

CACHE = pathlib.Path(os.environ.get("SLOW_CALLER_CACHE", "/tmp/slow-caller-cache"))
SAME, PIECE, START, LOUD, FADE = .0015, 14., 3., 28., .4
OPEN = np.array([.040, .042, .041, .043, .040, .044, .042, .041])
NPLANT, NDONOR_MIN, TAIL = 40, 9, 6
HOSTS = {
    "develop": {
        "gulf": ("dep01_s6", "20180707_135406", [(250., 470.)]),
        "pacific": ("phr_a_04", "20110417_045730", [(1698., 1722.)]),
    },
    "independent": {
        "gulf": ("dep01_s6", "20180524_073255", [(2440., 2670.)]),
        "pacific": ("phr_b_13", "20200612_022345", [(1040., 1100.), (2070., 2100.)]),
    },
}
SEEDS = {("develop", "gulf"): 3250, ("develop", "pacific"): 3251,
         ("independent", "gulf"): 3252, ("independent", "pacific"): 3253}
LIVE = [
    dict(n=5, dep="phr_b_13", file="20200623_143845", start=419.9609,
         further=[45, 94, 150, 212, 287, 386, 502, 616, 770, 949, 1143, 1350, 1537, 1733, 1938, 2133]),
    dict(n=47, dep="phr_b_13", file="20200612_022345", start=2085.3128,
         further=[109, 184, 274, 482, 686, 1038, 1482]),
]
RECORDINGS = ROOT / "experiments" / "own-clicks" / "recordings.csv"


def gaps():
    g = list(OPEN)
    for _ in range(TAIL):
        g.append(g[-1] * 1.25)
    return np.array(g)


def times():
    return START + np.r_[0., np.cumsum(gaps())]


def pieces(ranges):
    o = []
    for a, b in ranges:
        t = a
        while t + PIECE <= b + 1e-9:
            o.append(t); t += PIECE
    return o


def pinned(dep, stem):
    for r in csv.DictReader(open(RECORDINGS)):
        if r["deployment"] == dep and r["start"] == stem: return r
    raise KeyError(dep + " " + stem)


def fetch(dep, stem, a, b):
    CACHE.mkdir(parents=True, exist_ok=True)
    key = f"{dep}_{stem}_{a:.3f}_{b:.3f}.npz"
    path = CACHE / key
    w = listen.sea(dep)
    name, size = listen.files(dep)[stem]
    pin = pinned(dep, stem)
    if int(pin["bytes"]) != int(size):
        raise SystemExit(f"size differs from recordings.csv: {dep} {stem} {size} vs {pin['bytes']}")
    if path.exists():
        z = np.load(path); return w, z["x"], float(z["t0"]), name, size
    x, t0 = w.sound(name, size, a, b)
    np.savez(path, x=np.asarray(x, "f4"), t0=np.float64(t0))
    return w, np.asarray(x, "f4"), float(t0), name, size


def donor_call(s):
    best = None
    for O, D, row in ear.calls(s, ear.PLACE):
        if len(O) < NDONOR_MIN: continue
        if float(np.median(s.db[O[:9]])) < 22: continue
        if best is None or len(O) > len(best[0]): best = (O, D, row)
    return best


def lay(y, f4, t0, noise, cuts, T):
    y = np.array(y, "f4", copy=True)
    n = len(T)
    for i, t in enumerate(T):
        c = np.asarray(cuts[i % len(cuts)], float)
        e = float(np.convolve(c ** 2, np.ones(10) / 10, "same").max())
        level = LOUD - FADE * i
        c = (c * np.sqrt((noise * 10 ** (level / 10)) / max(e, 1e-30))).astype("f4")
        j = int(round((t - t0) * f4)); a = j - ear.PRE
        if a < 0 or a + len(c) > len(y): continue
        y[a:a + len(c)] += c
        for delay, atten in ((.008, -12.), (.180, -8.)):
            q = int(round((t + delay - t0) * f4)) - ear.PRE
            if 0 <= q and q + len(c) <= len(y):
                y[q:q + len(c)] += c * np.float32(10 ** (atten / 20))
    return y


def match_row(s, calls, T):
    best, nbest, rivals = None, 0, 0
    for O, D, row in calls:
        t = s.t[np.asarray(O)]
        n = int(sum(np.abs(T - q).min() < SAME for q in t))
        if n >= 5: rivals += 1
        if n > nbest: best, nbest = (O, D, row, t), n
    if best is None or nbest < 5: return None, rivals
    return best, rivals


def score_row(t, T):
    assigned = np.asarray(t)
    hit = np.array([np.abs(T - q).min() < SAME for q in assigned])
    rec_all = float(sum(np.abs(assigned - q).min() < SAME for q in T) / len(T))
    tail = T[-TAIL:]
    rec_tail = float(sum(np.abs(assigned - q).min() < SAME for q in tail) / TAIL)
    prec = float(hit.mean()) if len(assigned) else float("nan")
    strangers = int((~hit).sum())
    exact = int(rec_all == 1. and strangers == 0)
    return dict(found=1, recall=rec_all, tail=rec_tail, precision=prec, strangers=strangers, exact=exact, n=len(assigned))


def miss():
    return dict(found=0, recall=0., tail=0., precision=float("nan"), strangers=0, exact=0, n=0)


def time_calls(fn, s, repeats=3):
    fn(s)
    ts = []
    for _ in range(repeats):
        t0 = time.perf_counter(); fn(s); ts.append(time.perf_counter() - t0)
    return float(np.median(ts))


def run_plants(split):
    rows = []
    Trel = times()
    for sea in ("gulf", "pacific"):
        dep, stem, ranges = HOSTS[split][sea]
        hosts = pieces(ranges)
        rng = np.random.default_rng(SEEDS[split, sea])
        _ = rng.random()  # seed is reserved even though this plant recipe is deterministic
        print(f"{split} {sea} {dep} {stem} hosts {len(hosts)}", flush=True)
        for k in range(NPLANT):
            a = hosts[k % len(hosts)]
            w, x, t0, name, size = fetch(dep, stem, a, a + PIECE)
            y = listen.flat(x, w)
            s0 = ear.Sound(y, w.F4, t0)
            donor = donor_call(s0)
            if donor is None:
                rows.append(dict(split=split, sea=sea, k=k, host=f"{a:.1f}", skip=1, **{f"b_{q}": v for q, v in miss().items()}, **{f"n_{q}": v for q, v in miss().items()}, amb_base=0, amb_new=0, t_base=0., t_new=0.))
                print(f"  {k:02d} skip no donor", flush=True)
                continue
            O, _, _ = donor
            cuts = [s0.C[int(i)].copy() for i in O[:9]]
            T = t0 + Trel  # plant on the thinned sound the reader consumes; clock is the Sound clock
            y2 = lay(y, w.F4, t0, s0.noise, cuts, T)
            s = ear.Sound(y2, w.F4, t0)
            base = ear.calls(s, ear.PLACE)
            new = walk.calls(ear, s, ear.PLACE)
            rb, amb_b = match_row(s, base, T)
            rn, amb_n = match_row(s, new, T)
            sb = score_row(rb[3], T) if rb else miss()
            sn = score_row(rn[3], T) if rn else miss()
            tb = time_calls(lambda z: ear.calls(z, ear.PLACE), s)
            tn = time_calls(lambda z: walk.calls(ear, z, ear.PLACE), s)
            rows.append(dict(split=split, sea=sea, k=k, host=f"{a:.1f}", skip=0,
                             **{f"b_{q}": v for q, v in sb.items()}, **{f"n_{q}": v for q, v in sn.items()},
                             amb_base=int(amb_b >= 2), amb_new=int(amb_n >= 2), t_base=tb, t_new=tn))
            print(f"  {k:02d} host {a:.1f} base tail {sb['tail']:.2f} prec {sb['precision'] if sb['found'] else float('nan'):.2f} | new tail {sn['tail']:.2f} prec {sn['precision'] if sn['found'] else float('nan'):.2f}", flush=True)
    return rows


def summarize(rows, split):
    print(f"\n== {split} ==")
    verdicts = []
    for sea in ("gulf", "pacific"):
        R = [r for r in rows if r["sea"] == sea]
        skipped = sum(r["skip"] for r in R)
        used = [r for r in R if not r["skip"]]
        found_b = [r for r in used if r["b_found"]]
        found_n = [r for r in used if r["n_found"]]
        def mean(key, seq):
            v = [r[key] for r in seq if r[key] == r[key]]
            return float(np.mean(v)) if v else float("nan")
        rec_b, rec_n = mean("b_tail", used), mean("n_tail", used)
        # misses count as tail recall 0 because miss() sets tail 0
        prec_b, prec_n = mean("b_precision", found_b), mean("n_precision", found_n)
        print(f"{sea}: plants {len(R)} skipped {skipped} found baseline {len(found_b)} new {len(found_n)}")
        print(f"  tail recall  baseline {rec_b:.3f}  new {rec_n:.3f}  delta {rec_n - rec_b:+.3f}")
        print(f"  precision    baseline {prec_b:.3f}  new {prec_n:.3f}  delta {prec_n - prec_b:+.3f}")
        print(f"  exact        baseline {sum(r['b_exact'] for r in used)}/{len(used)}  new {sum(r['n_exact'] for r in used)}/{len(used)}")
        print(f"  ambiguity    baseline {sum(r['amb_base'] for r in used)}  new {sum(r['amb_new'] for r in used)}")
        print(f"  runtime s    baseline {mean('t_base', used):.3f}  new {mean('t_new', used):.3f}")
        if split == "independent":
            ok_n = len(found_b) >= 25 and skipped <= 8
            hold = ok_n and (rec_n - rec_b) >= .10 and (prec_n - prec_b) >= -.03
            print(f"  independent gate: {'hold' if hold else 'fail' if ok_n else 'inconclusive'}")
            verdicts.append(hold if ok_n else None)
    return verdicts


def run_live():
    print("live diagnostic, exploratory")
    for c in LIVE:
        w, x, t0, name, size = fetch(c["dep"], c["file"], c["start"] - 1., c["start"] + 7.)
        y = listen.flat(x, w)
        s = ear.Sound(y, w.F4, t0)
        def pick(calls):
            for O, D, row in calls:
                if abs(float(s.t[O[0]]) - c["start"]) < .020: return O, D
            return None, None
        Ob, Db = pick(ear.calls(s, ear.PLACE))
        On, Dn = pick(walk.calls(ear, s, ear.PLACE))
        if Ob is None:
            print(f"call {c['n']}: abstain, baseline found no call at the published start"); continue
        tb, tn = s.t[Ob], s.t[On]
        nine = tb[8]
        print(f"call {c['n']}: baseline n={len(Ob)} last_after9_ms={1e3 * (tb[-1] - nine):.0f}  new n={len(On)} last_after9_ms={1e3 * (tn[-1] - nine):.0f}")
        print("  baseline after9", " ".join(f"{1e3 * (u - nine):.0f}" for u in tb[9:]))
        print("  new after9     ", " ".join(f"{1e3 * (u - nine):.0f}" for u in tn[9:]))
        print("  eye further    ", " ".join(str(v) for v in c["further"]))
        later = [v for v in c["further"] if v > 1e3 * (tb[-1] - nine) + 1.5]
        recovered = [v for v in later if np.abs(tn - (nine + v / 1e3)).min() < SAME]
        print(f"  eye clicks after baseline end {len(later)}; recovered by new walk {len(recovered)}")


def write_csv(rows, path):
    if not rows: return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=("develop", "independent"))
    p.add_argument("--live", action="store_true")
    p.add_argument("--out", default="")
    a = p.parse_args()
    if a.split:
        rows = run_plants(a.split)
        summarize(rows, a.split)
        out = pathlib.Path(a.out) if a.out else HERE / f"{a.split}.csv"
        write_csv(rows, out)
        print("wrote", out)
    if a.live:
        run_live()
    if not a.split and not a.live:
        p.error("need --split or --live")


if __name__ == "__main__":
    main()
