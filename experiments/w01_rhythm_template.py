"""W01 against a rhythm-template rival (plan: w01-rhythm-template-plan.md).

At each W01 forecast, the rival looks up the K nearest codas from other
groups (Pacific years, or Dominica dates) that reached the same click,
passed the same opening screen and had no >=100 ms gap from click nine
up to the click before. Distance: RMS difference of log gaps over every
gap before the trigger gap. The rival's expectation is the fraction of
those peers ending within two more clicks.

python3 -I experiments/w01_rhythm_template.py --pacific S02/pacific_coda_data.csv
python3 -I experiments/w01_rhythm_template.py --dominica S01/sperm-whale-dialogues.csv
"""
import argparse
import csv
import math
import random
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import mean

HERE = Path(__file__).resolve().parent
closing = run_path(str(HERE / "closing.py"))
numbered_calls = closing["numbered_calls"]

TRIG = .100


def trigger(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= TRIG), None)


def load(source, path):
    """Return a list of dicts with group, block label, gaps and trigger."""
    loc = {}
    if source == "pacific":
        with path.open(encoding="utf-8-sig", newline="") as f:
            for n, row in enumerate(csv.DictReader(f), 2):
                loc[n] = row["loc"]
    out = []
    for row, (day, gaps, pace) in numbered_calls(source, path):
        group = day[:4] if source == "pacific" else day
        block = f"{loc.get(row, '')} {day[:4]}"
        out.append(dict(row=row, day=day, group=group, block=block,
                        gaps=gaps, k=trigger(gaps)))
    return out


def peer_ok(h, k):
    """Reached click k+1 and no crossing from click nine to click k."""
    return len(h) >= k and (k - 1 <= 7 or max(h[7:k - 1]) < TRIG)


def template_peers(c, pool, K, shape=False):
    k = c["k"]
    lg = [math.log(x) for x in c["gaps"][:k - 1]]
    if shape:
        m = mean(lg)
        lg = [x - m for x in lg]
    cands = []
    for p in pool:
        if p["group"] == c["group"] or not peer_ok(p["gaps"], k):
            continue
        lh = [math.log(x) for x in p["gaps"][:k - 1]]
        if shape:
            m = mean(lh)
            lh = [x - m for x in lh]
        d = math.sqrt(mean((a - b) ** 2 for a, b in zip(lg, lh)))
        cands.append((d, p["row"], p))  # row breaks ties, never the outcome
    cands.sort(key=lambda x: (x[0], x[1]))
    return [p for _, _, p in cands[:K]]


def left_ok(p, k):
    return len(p["gaps"]) - k <= 2


def score(calls, K=10, minpeers=5, shape=False, drop=()):
    pool = calls
    rows = []
    for c in calls:
        if c["k"] is None or c["block"] in drop:
            continue
        k = c["k"]
        hit = left_ok(c, k)
        peers = template_peers(c, pool, K, shape)
        count_peers = [p for p in pool if p["group"] != c["group"] and peer_ok(p["gaps"], k)]
        r = dict(group=c["group"], block=c["block"], k=k, hit=hit,
                 n_peers=len(peers), len=len(c["gaps"]) + 1)
        r["E_N"] = mean(left_ok(p, k) for p in count_peers) if count_peers else None
        if len(peers) >= minpeers:
            r["E_R"] = mean(left_ok(p, k) for p in peers)
            trig = [left_ok(p, k) for p in peers if p["gaps"][k - 1] >= TRIG]
            untr = [left_ok(p, k) for p in peers if p["gaps"][k - 1] < TRIG]
            r["n_trig"] = len(trig)
            r["C"] = mean(trig) - mean(untr) if trig and untr else None
        else:
            r["E_R"] = None
        rows.append(r)
    return rows


def summarise(rows):
    s = [r for r in rows if r["E_R"] is not None]
    N = len(s)
    O = sum(r["hit"] for r in s)
    E = sum(r["E_R"] for r in s)
    return N, O, E


def boot(rows, stat, B=9999, seed=1):
    groups = defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r)
    keys = sorted(groups)
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        sample = [r for g in (rng.choice(keys) for _ in keys) for r in groups[g]]
        v = stat(sample)
        if v is not None:
            vals.append(v)
    vals.sort()
    return vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1]


def excess(rows):
    N, O, E = summarise(rows)
    return (O - E) / N if N else None


def contrast(rows):
    v = [r["C"] for r in rows if r["E_R"] is not None and r.get("C") is not None]
    return mean(v) if v else None


def report(calls, label, drops, verbose):
    rows = score(calls)
    issued = [r for r in rows]
    N, O, E = summarise(rows)
    ex = excess(rows)
    lo, hi = boot(rows, excess)
    print(f"{label}: {len(calls)} eligible, {len(issued)} forecasts, "
          f"{sum(r['hit'] for r in issued)} within two")
    print(f"  template-scored {N} (>=5 peers from other groups), "
          f"abstain {len(issued) - N}")
    print(f"  PRIMARY observed {O}/{N} vs rhythm-template expected {E:.2f}; "
          f"excess {ex:+.4f} (95% group bootstrap {lo:+.4f} to {hi:+.4f})")
    en = [r for r in rows if r["E_R"] is not None and r["E_N"] is not None]
    print(f"  reference counting-only expected {sum(r['E_N'] for r in en):.2f} "
          f"on the same {len(en)}")
    cv = [r["C"] for r in rows if r["E_R"] is not None and r.get("C") is not None]
    if cv:
        clo, chi = boot(rows, contrast)
        print(f"  CONTRAST triggered minus untriggered template peers: "
              f"{mean(cv):+.4f} over {len(cv)} forecasts "
              f"(95% group bootstrap {clo:+.4f} to {chi:+.4f})")
    ntr = [r["n_trig"] for r in rows if r["E_R"] is not None]
    print(f"  template peers that also triggered: mean {mean(ntr):.2f} of 10")
    for d in drops:
        sub = [r for r in rows if r["block"] not in d]
        n, o, e = summarise(sub)
        print(f"  without {', '.join(d)}: {o}/{n} vs {e:.2f}, excess {(o - e) / n:+.4f}")
    by = defaultdict(list)
    for r in rows:
        if r["E_R"] is not None:
            by[r["group"]].append(r)
    pos = sum(sum(r["hit"] for r in v) > sum(r["E_R"] for r in v) + 1e-9 for v in by.values())
    neg = sum(sum(r["hit"] for r in v) < sum(r["E_R"] for r in v) - 1e-9 for v in by.values())
    print(f"  groups favouring the slowdown / rival / tied: {pos} / {neg} / {len(by) - pos - neg}")
    if verbose:
        for g, v in sorted(by.items()):
            print(f"    {g}: {sum(r['hit'] for r in v)}/{len(v)} vs "
                  f"{sum(r['E_R'] for r in v):.2f}")
    return rows, ex, (lo, hi)


def verdict(rows, ex, ci, drops):
    drop_ok = True
    for d in drops:
        n, o, e = summarise([r for r in rows if r["block"] not in d])
        drop_ok &= (o - e) / n > 0
    if ex >= .03 and ci[0] > 0 and drop_ok:
        return "SURVIVES"
    if ex <= .01 or (ci[0] <= 0 and ex < .03):
        return "RIVAL EXPLAINS"
    return "INCONCLUSIVE"


def sensitivities(calls):
    for name, kw in [("K=5", dict(K=5)), ("K=20", dict(K=20)),
                     ("shape-only distance", dict(shape=True)),
                     ("min 3 peers", dict(minpeers=3))]:
        rows = score(calls, **kw)
        N, O, E = summarise(rows)
        lo, hi = boot(rows, excess, B=1999)
        print(f"  sensitivity {name}: {O}/{N} vs {E:.2f}, excess {(O - E) / N:+.4f} "
              f"({lo:+.4f} to {hi:+.4f}, 1,999 draws)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path)
    ap.add_argument("--dominica", type=Path)
    ap.add_argument("--groups", action="store_true", help="print every group")
    a = ap.parse_args()
    if a.pacific:
        calls = load("pacific", a.pacific)
        blocks = sorted({c["block"] for c in calls})
        # The plan names Ogasawara 2007-2008 (JPN_Og). The first run also
        # removed JPN_Ku and MNP 2007; that wider drop is kept as an extra line.
        drops = [("GAL 2013",), ("JPN_Og 2007", "JPN_Og 2008")]
        wider = tuple(b for b in blocks if b.split()[1] in ("2007", "2008")
                      and b.split()[0] != "GAL")
        print("blocks with forecasts:", sorted({c["block"] for c in calls if c["k"]}))
        rows, ex, ci = report(calls, "S02 Pacific (peers from other years)",
                              drops + [wider], a.groups)
        print("  VERDICT (pre-declared):", verdict(rows, ex, ci, drops))
        sensitivities(calls)
    if a.dominica:
        calls = load("dominica", a.dominica)
        report(calls, "S01 Dominica development (secondary, peers from other dates)", [], a.groups)
        sensitivities(calls)
