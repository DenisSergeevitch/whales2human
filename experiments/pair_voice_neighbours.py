"""Neighbour-substitution control for the T-297 voice check (#747), post hoc.

Read the section "Neighbour control after #768" of pair-voice-plan.md. Open
#768 found that a pulse decision survives when a linked coda is replaced by
another linked coda from the same excerpts. Here each credited link keeps its
credit and the same-day signatures, and its link IPI is replaced by the link
IPI of the other links in the same T-297 bout. If agreement with the credited
wearer stays as high, it shows which wearer dominated the bout, not that each
credited coda carries its wearer's IPI. Standard library only.

    python3 -I experiments/pair_voice_neighbours.py "$D"

Imports pair_range.py (links, bouts) and pair_voice.py (join, signatures)
unchanged. Everything printed here was chosen after the frozen verdicts.
"""
import argparse
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_range as pr  # noqa: E402
import pair_voice as pv  # noqa: E402

N_PERM = 20000
KEYS = [("090a", "090b"), ("091a", "091b"), ("119a", "119b")]
DECIDE = {("090a", "090b"), ("091a", "091b")}
MIN_INF, MIN_INF_EACH = 10, 3   # informative links for a decision
CODA_GAIN, BOUT_GAIN = 0.20, 0.05


def agrees(v, own, other):
    """Strictly nearer the credited wearer; midpoint ties count as disagreement."""
    return abs(v - other) - abs(v - own) > pv.TIE


def build(key, ls, by_tag, ipi, rowmap, pairs):
    ta_, tb_ = key
    excl = pv.any_candidate(by_tag, ta_, tb_)
    sig = {}
    for t in key:
        own = [ipi[r["row"]] for r in by_tag[t] if r["wearer"] and r["row"] not in excl and ipi[r["row"]] is not None]
        sig[t] = pv.med(own)
    centre = (sig[ta_] + sig[tb_]) / 2
    bid = {l["ra"]: k for k, b in enumerate(pr.bouts(ls)) for l in b}
    recs = []
    for l in ls:
        xa, xb = ipi[l["ra"]], ipi[l["rb"]]
        if xa is None or xb is None:
            continue
        views = [x for x in (xa, xb) if abs(x - centre) <= 0.25 * centre]
        recs.append(dict(s=l["s"], t=l["ta"], row=l["ra"], bout=bid[l["ra"]], xa=xa, xb=xb,
                         L=(xa + xb) / 2, R=sum(views) / len(views) if views else None,
                         rec=(rowmap[l["ra"]]["rec"], rowmap[l["rb"]]["rec"])))
    # third voices as in pair_voice.py: role 1 on neither tag, each row in one candidate only
    _, kept, _ = pairs[key]
    mult = Counter(r["row"] for xy in kept for r in xy)
    third = [dict(s=0, t=x["t"], xa=ipi[x["row"]], xb=ipi[y["row"]], L=(ipi[x["row"]] + ipi[y["row"]]) / 2)
             for x, y in kept
             if not x["wearer"] and not y["wearer"] and mult[x["row"]] == 1 and mult[y["row"]] == 1
             and ipi[x["row"]] is not None and ipi[y["row"]] is not None]
    return sig, recs, third


def pools(recs, third):
    """Substitute pools per tested link (index into recs, or third-voice dicts)."""
    bouts = defaultdict(list)
    for i, r in enumerate(recs):
        bouts[r["bout"]].append(i)
    span = {k: (min(recs[i]["t"] for i in v), max(recs[i]["t"] for i in v)) for k, v in bouts.items()}
    out = {"bout": {}, "adjacent": {}, "same REC pair": {}, "bout + third voices": {}}
    for k, idx in bouts.items():
        for p, i in enumerate(idx):
            out["bout"][i] = [recs[j] for j in idx if j != i]
            out["adjacent"][i] = [recs[idx[q]] for q in (p - 1, p + 1) if 0 <= q < len(idx)]
            lo, hi = span[k]
            out["bout + third voices"][i] = out["bout"][i] + [x for x in third if lo <= x["t"] <= hi]
    for i, r in enumerate(recs):
        out["same REC pair"][i] = [x for j, x in enumerate(recs) if j != i and x["rec"] == r["rec"]]
    return out


def score(recs, pool, sig, key, value):
    """Actual and expected substituted agreement per credit, all and informative links."""
    ta_, tb_ = key
    mixed = {r["bout"] for r in recs if r["s"] == 1} & {r["bout"] for r in recs if r["s"] == -1}
    acc = {(s, inf): [0, 0.0, 0] for s in (1, -1) for inf in (False, True)}
    alone = []
    for i, r in enumerate(recs):
        own, oth = (sig[ta_], sig[tb_]) if r["s"] == 1 else (sig[tb_], sig[ta_])
        v = value(r, r)
        sub = [value(x, r) for x in pool[i]]
        sub = [x for x in sub if x is not None]
        if v is None:
            continue
        if not sub:
            alone.append(r["row"])
            continue
        for inf in ((False, True) if r["bout"] in mixed else (False,)):
            a = acc[(r["s"], inf)]
            a[0] += agrees(v, own, oth)
            a[1] += sum(agrees(x, own, oth) for x in sub) / len(sub)
            a[2] += 1
    return acc, alone


def fmt(acc, inf):
    parts = []
    tot = [0, 0.0, 0]
    for s in (1, -1):
        a, e, n = acc[(s, inf)]
        tot = [tot[0] + a, tot[1] + e, tot[2] + n]
        parts.append(f"{'a' if s == 1 else 'b'} {a}/{n} vs {e:.2f}" if n else f"{'a' if s == 1 else 'b'} -")
    a, e, n = tot
    gain = (a - e) / n if n else float("nan")
    return f"{'; '.join(parts)}; pooled {a}/{n} vs {e:.2f}, gain {100 * gain:+.1f} points", tot


def permute(recs, sig, key):
    """Shuffle link IPIs within bouts, credits fixed. Pooled agreement and two-voice conditions."""
    ta_, tb_ = key
    E = sig[ta_] - sig[tb_]
    sgn = 1 if E > 0 else -1
    own = {1: (sig[ta_], sig[tb_]), -1: (sig[tb_], sig[ta_])}
    groups = defaultdict(list)
    for i, r in enumerate(recs):
        groups[r["bout"]].append(i)
    na = sum(r["s"] == 1 for r in recs)
    nb = len(recs) - na

    def stats(vals):
        k = {1: 0, -1: 0}
        for r, v in zip(recs, vals):
            k[r["s"]] += agrees(v, *own[r["s"]])
        d = pv.med([v for r, v in zip(recs, vals) if r["s"] == 1]) - pv.med([v for r, v in zip(recs, vals) if r["s"] == -1])
        two = k[1] >= 2 * na / 3 and k[-1] >= 2 * nb / 3 and d * sgn >= 0.5 * abs(E)
        return k[1] + k[-1], two
    obs, obs_two = stats([r["L"] for r in recs])
    rng, ge, two = random.Random(0), 0, 0
    vals = [r["L"] for r in recs]
    for _ in range(N_PERM):
        new = list(vals)
        for idx in groups.values():
            v = [vals[i] for i in idx]
            rng.shuffle(v)
            for i, x in zip(idx, v):
                new[i] = x
        k, t = stats(new)
        ge += k >= obs
        two += t
    return obs, obs_two, (ge + 1) / (N_PERM + 1), two / N_PERM


def decide(acc_inf, p):
    a_n, b_n = acc_inf[(1, True)][2], acc_inf[(-1, True)][2]
    n = a_n + b_n
    if n < MIN_INF or min(a_n, b_n) < MIN_INF_EACH:
        return "bout-level only (too few informative links)"
    gain = (acc_inf[(1, True)][0] + acc_inf[(-1, True)][0] - acc_inf[(1, True)][1] - acc_inf[(-1, True)][1]) / n
    if gain >= CODA_GAIN and p <= 0.01:
        return "coda-specific"
    if gain < BOUT_GAIN:
        return "bout-level only"
    return "weak coda-specific evidence"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    a = ap.parse_args()
    rows = pr.read(a.root)
    rowmap = {r["row"]: r for r in rows}
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ipi, _ = pv.join(rows, pv.load_s19a(a.root))
    pairs, _, marks = pr.link(rows)
    pr.PAIRS.update(pairs)
    links, _ = pr.direct(pairs, marks)
    print("POST HOC neighbour substitution (plan: pair-voice-plan.md, 'Neighbour control after #768')")
    print("agreement = link IPI strictly nearer the credited wearer's same-day signature; "
          "'x/n vs e' = actual count vs expected count after substitution")
    for key in KEYS:
        ta_, tb_ = key
        sig, recs, third = build(key, links[key], by_tag, ipi, rowmap, pairs)
        print(f"\n## {ta_}-{tb_} ({pv.WEARER[ta_]} / {pv.WEARER[tb_]}); signatures {sig[ta_]:.4f} / {sig[tb_]:.4f} ms; "
              f"valid links {len(recs)}; third-voice links {len(third)}")
        by_bout = defaultdict(list)
        for r in recs:
            by_bout[r["bout"]].append(r)
        print("  bouts (valid links): " + "; ".join(
            f"{v[0]['row']}-{v[-1]['row']} a{sum(r['s'] == 1 for r in v)}/b{sum(r['s'] == -1 for r in v)}"
            for v in by_bout.values()))
        pl = pools(recs, third)
        link_v = lambda x, r: x["L"]  # noqa: E731
        near_v = lambda x, r: x["xa"] if r["s"] == 1 else x["xb"]  # noqa: E731
        rob_v = lambda x, r: x.get("R")  # noqa: E731
        res = {}
        for name, pool, value in (("bout (primary)", pl["bout"], link_v),
                                  ("adjacent links", pl["adjacent"], link_v),
                                  ("same REC pair", pl["same REC pair"], link_v),
                                  ("near views only", pl["bout"], near_v),
                                  ("views beyond +-25% dropped", pl["bout"], rob_v),
                                  ("bout + third voices", pl["bout + third voices"], link_v)):
            acc, alone = score(recs, pool, sig, key, value)
            res[name] = acc
            s_all, _ = fmt(acc, False)
            s_inf, _ = fmt(acc, True)
            print(f"  {name}: all substitutable links: {s_all}")
            print(f"    informative links (bout holds both credits): {s_inf}"
                  + (f"; no substitute: rows {', '.join(map(str, alone))}" if alone else ""))
        print("  per bout (primary): " + "; ".join(
            f"{v[0]['row']}-{v[-1]['row']} "
            + ", ".join(f"{'a' if s == 1 else 'b'} {sum(agrees(r['L'], *((sig[ta_], sig[tb_]) if s == 1 else (sig[tb_], sig[ta_]))) for r in v if r['s'] == s)}"
                        f"/{sum(r['s'] == s for r in v)}" for s in (1, -1) if any(r['s'] == s for r in v))
            for v in by_bout.values() if len({r['s'] for r in v}) == 2))
        obs, obs_two, p, two = permute(recs, sig, key)
        print(f"  within-bout permutation of link IPIs (credits fixed, {N_PERM}, seed 0): pooled agreement "
              f"{obs}/{len(recs)}, one-sided p {p:.5f}; frozen two-voice conditions other than p "
              f"(both agreements >= 2/3, delta >= E/2) met in {100 * two:.2f}% of draws (observed: {'yes' if obs_two else 'no'})")
        if key in DECIDE:
            print(f"  decision by the plan note: {decide(res['bout (primary)'], p)}")
        else:
            print("  descriptive only (no frozen contrast on this pair)")


if __name__ == "__main__":
    sys.exit(main())
