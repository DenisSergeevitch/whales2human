"""POST HOC checks, written after the pre-registered run (see theories/current/overlap-two-tags.md).

Usage: python3 -I experiments/hear-overlap-crossview/posthoc.py S19A.csv --out DIR
Writes DIR/posthoc.txt and DIR/split_rows.tsv.
P1 coverage: an absent row is 'covered' if the reference tag has a row
   starting within 30 s of its first click (after the clock offset).
P2 strict split: >= 2 reference rows each own >= 2 matched clicks.
P3 decoy: reference clicks moved a further +7.0 s; outcomes then measure
   chance matches of the matcher.
P4 block bootstrap (600 s blocks, 2,000 draws, seed 2026) of the
   discordant share among present rows, overlapping minus isolated.
Note, 26 December 2026: P4 puts 078c rows on two clocks (078a and 078b), so 2015-03-19 is
cut into blocks twice. rejudge.py J1 uses one clock per date; quote that range.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R


def detail(rows, a, b, o):
    bt, bown = R.tag_clicks(rows, b)
    bt = bt - o
    res = {}
    for k, r in rows.items():
        if r["tag"] != a:
            continue
        dlt, _ = R.best_lag(r["clicks"], bt)
        idx = [R.nearest(x + dlt, bt) for x in r["clicks"]]
        own = [int(bown[i]) for i in idx if i is not None]
        res[k] = dict(lag=dlt, owners=own)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d, rows, excl = R.load(a.csv)
    L = []
    P = lambda *x: L.append(" ".join(str(v) for v in x))
    pairs = [(p, "dev") for p in R.DEV] + [(p, "held") for p in R.HELD]
    split_lines = []
    agg = {}
    starts = {}
    for k, r in rows.items():
        starts.setdefault(r["tag"], []).append(r["clicks"][0])
    starts = {t: np.sort(v) for t, v in starts.items()}
    P("P1/P2/P3 by role, status: n | absent, absent-covered | split(plan), split(strict) | decoy present, decoy same, decoy split")
    boot = {}
    for (ta, tb), role in pairs:
        o, _, _ = R.offset(rows, ta, tb)
        for v, ref, oo in ((ta, tb, o), (tb, ta, -o)):
            out = R.outcomes(rows, v, ref, oo)
            dec = R.outcomes(rows, v, ref, oo + 7.0)
            det = detail(rows, v, ref, oo)
            st = R.status(rows, v)
            for k in out:
                s = st[k]
                c0 = rows[k]["clicks"][0]
                rs = starts[ref] - oo
                covered = np.any(np.abs(rs - c0) <= 30.0)
                own = det[k]["owners"]
                cnt = {x: own.count(x) for x in set(own)}
                strict = out[k] == "split" and sum(v2 >= 2 for v2 in cnt.values()) >= 2
                e = agg.setdefault((role, s), np.zeros(8, int))
                e += [1, out[k] == "absent", out[k] == "absent" and covered, out[k] == "split", strict,
                      dec[k] != "absent", dec[k] == "same", dec[k] == "split"]
                if out[k] == "split":
                    split_lines.append(f"{role}\t{rows[k]['date']}\t{v}\t{ref}\t{k + 2}\t{s}\t{rows[k]['n']}\t"
                                       f"{det[k]['lag']:.3f}\t{';'.join(f'{x + 2}:{n}' for x, n in sorted(cnt.items()))}\t{int(strict)}")
                if role == "held" and s in ("overlapping", "isolated") and out[k] != "absent":
                    boot.setdefault((rows[k]["date"], int(np.floor((c0 + (0 if v == ta else -o)) / 600))), []).append(
                        (s, out[k] != "same"))
    for (role, s), e in sorted(agg.items()):
        P(role, s, e[0], "|", e[1], e[2], "|", e[3], e[4], "|", e[5], e[6], e[7])
    keys = sorted(boot)
    def diff(sel):
        ov = [x[1] for kk in sel for x in boot[kk] if x[0] == "overlapping"]
        iso = [x[1] for kk in sel for x in boot[kk] if x[0] == "isolated"]
        return (np.mean(ov) if ov else np.nan) - (np.mean(iso) if iso else np.nan)
    obs = diff(keys)
    rng = np.random.default_rng(2026)
    bs = [diff([keys[i] for i in rng.integers(0, len(keys), len(keys))]) for _ in range(2000)]
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    P(f"P4 held discordant share overlapping minus isolated {obs:.4f} 95% [{lo:.4f}, {hi:.4f}] blocks {len(keys)}")
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "posthoc.txt"), "w").write("\n".join(L) + "\n")
    with open(os.path.join(a.out, "split_rows.tsv"), "w") as f:
        f.write("role\tdate\tview\tref\tS19A_line\tstatus\tn_clicks\tlag_s\tref_line:matched_clicks\tstrict\n")
        f.write("\n".join(split_lines) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
