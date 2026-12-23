"""Post hoc, after independent review: diagnostics for the W01 rhythm template.

Everything here was written after the verdict and after an independent
pre-publication review. None of it is part of the pre-declared test in
w01-rhythm-template-plan.md, and none of it can change that verdict.
It reuses the frozen scorer's own functions (load, template_peers,
score) unchanged, so the peers are exactly the scored ones. closing.py,
which the scorer loads, checks S02 against inputs.sha256.

Sections:
  1. how close the template peers are, and the excess by distance third
  2. whole-coda labels of the peers (diagnostic only: the labels were
     assigned from whole codas, outcome included, so they never predict)
  3. length split at the click-11 ceiling
  4. peer reuse, and two-way year intervals for the excess and contrast C
  5. what restricting peers to those that crossed 100 ms at the trigger
     gap measures
  6. the published within-date matched peers (the plan's second reference)
  7. near-identical rows

Lines marked [second review] were added after a second independent
review, which pointed out that (a) the template-versus-matched-peer
comparison in section 6 was not like for like (closing.py drops every
matched peer that crossed 100 ms at the trigger gap; the template keeps
them), (b) the label shares in section 2 counted peers without a label
as "different", and (c) the two-way intervals in section 4 are skewed.
They are post hoc like everything else here. Earlier lines are kept
unchanged, so every number quoted before stays reproducible.

python3 -I experiments/w01_rhythm_template_posthoc.py S02/pacific_coda_data.csv
Saved output: w01-rhythm-template-posthoc-output.txt
"""
import csv
import math
import random
import sys
from collections import Counter
from pathlib import Path
from runpy import run_path
from statistics import mean

HERE = Path(__file__).resolve().parent
frozen = run_path(str(HERE / "w01_rhythm_template.py"))
load, template_peers, score = frozen["load"], frozen["template_peers"], frozen["score"]
left_ok, summarise = frozen["left_ok"], frozen["summarise"]
numbered_calls = frozen["numbered_calls"]
TRIG = frozen["TRIG"]
K = 10


def dist(c, p):
    k = c["k"]
    a = [math.log(x) for x in c["gaps"][:k - 1]]
    b = [math.log(x) for x in p["gaps"][:k - 1]]
    return math.sqrt(mean((x - y) ** 2 for x, y in zip(a, b)))


def oe(recs):
    o = sum(r["hit"] for r in recs)
    e = sum(r["E"] for r in recs)
    return f"{o}/{len(recs)} vs {e:.2f}, excess {(o - e) / len(recs):+.4f}"


def weighted_stats(fc, w, reselect):
    """Excess and contrast C for one draw of year weights w.

    reselect=True: peers are chosen again from the resampled pool (a year
    drawn twice fills two slots, a year not drawn is gone). As in the
    recount's two-way bootstrap, every forecast may enter, including the
    six that abstain on the full pool.
    reselect=False: each forecast keeps its ten scored peers, each weighted
    by its year's count; no peer is replaced by a more distant one.
    """
    num = den = 0.0
    cs = []
    for r in fc:
        wf = w.get(r["c"]["group"], 0)
        if not wf:
            continue
        k = r["c"]["k"]
        if reselect:
            slots = []
            for p in r["ranked"]:
                n = min(w.get(p["group"], 0), K - len(slots))
                slots += [(1, p)] * n
                if len(slots) >= K:
                    break
            if len(slots) < 5:
                continue
        else:
            slots = [(w.get(p["group"], 0), p) for p in r["peers"]]
            if not sum(a for a, _ in slots):
                continue
        tot = sum(a for a, _ in slots)
        e = sum(a * left_ok(p, k) for a, p in slots) / tot
        num += wf * (r["hit"] - e)
        den += wf
        t = [(a, left_ok(p, k)) for a, p in slots if a and p["gaps"][k - 1] >= TRIG]
        u = [(a, left_ok(p, k)) for a, p in slots if a and p["gaps"][k - 1] < TRIG]
        if t and u:
            ct = sum(a * b for a, b in t) / sum(a for a, _ in t)
            cu = sum(a * b for a, b in u) / sum(a for a, _ in u)
            cs.append((wf, ct - cu))
    ex = num / den if den else None
    c = sum(a * b for a, b in cs) / sum(a for a, _ in cs) if cs else None
    return ex, c


def main():
    path = Path(sys.argv[1])
    calls = load("pacific", path)
    labels = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), 2):
            labels[n] = (row["coda_type"], row["clan_name"], row["coda_number"])
    byrow = {c["row"]: c for c in calls}

    fc = []
    for c in calls:
        if c["k"] is None:
            continue
        peers = template_peers(c, calls, K)
        if len(peers) < 5:
            continue
        fc.append(dict(c=c, peers=peers, hit=left_ok(c, c["k"]),
                       E=mean(left_ok(p, c["k"]) for p in peers),
                       d=mean(dist(c, p) for p in peers), clicks=len(c["gaps"]) + 1))
    n = len(fc)
    print(f"scored forecasts {n}: {oe(fc)} (same as the frozen scorer)")

    # 1. Distance thirds. Ties in mean distance broken by CSV row.
    print("\n1. Excess by mean log-gap distance to the ten peers (thirds of the scored forecasts)")
    fc.sort(key=lambda r: (r["d"], r["c"]["row"]))
    thirds = [fc[i * n // 3:(i + 1) * n // 3] for i in range(3)]
    for name, s in zip(("closest", "middle", "farthest"), thirds):
        nlong = sum(r["clicks"] >= 12 for r in s)
        print(f"  {name} third: distance {s[0]['d']:.3f} to {s[-1]['d']:.3f}; {oe(s)}; "
              f"{nlong} of {len(s)} have 12 or more clicks")
    for name, s in zip(("closest", "middle", "farthest"), thirds):
        sh = [r for r in s if r["clicks"] <= 11]
        lo = [r for r in s if r["clicks"] >= 12]
        print(f"  {name} third by length: 11 clicks or fewer {oe(sh)}"
              + (f"; 12 or more {oe(lo)}" if lo else ""))
    for y in ("2000", "2013"):
        parts = []
        for name, s in zip(("closest", "middle", "farthest"), thirds):
            sub = [r for r in s if r["c"]["group"] == y]
            parts.append(f"{name} {oe(sub)}" if sub else f"{name} none")
        print(f"  inside {y}: " + "; ".join(parts))

    # 2. Labels of the peers (diagnostic only).
    print("\n2. Whole-coda labels of the peers (diagnostic only, never used to predict)")
    typed = [r for r in fc if labels[r["c"]["row"]][0] != "#N/A"]
    for r in fc:
        t, cl, _ = labels[r["c"]["row"]]
        r["same_type"] = mean(labels[p["row"]][0] == t for p in r["peers"]) if t != "#N/A" else None
        r["same_clan"] = mean(labels[p["row"]][1] == cl for p in r["peers"]) if cl != "#N/A" else None
    print(f"  forecasts with a coda_type: {len(typed)}; mean share of their peers with the same "
          f"coda_type {mean(r['same_type'] for r in typed):.3f}")
    clan = [r for r in fc if r["same_clan"] is not None]
    print(f"  forecasts with a clan_name: {len(clan)}; mean share of their peers in the same clan "
          f"{mean(r['same_clan'] for r in clan):.3f}")
    most = [r for r in clan if r["same_clan"] > .5]
    most_rows = {r["c"]["row"] for r in most}
    rest = [r for r in fc if r["c"]["row"] not in most_rows]
    print(f"  more than half of the peers in the same clan: {oe(most)}")
    print(f"  all other scored forecasts (incl. {n - len(clan)} without a clan_name): {oe(rest)}")
    for name, s in zip(("closest", "middle", "farthest"), thirds):
        st = [r["same_type"] for r in s if r["same_type"] is not None]
        sc = [r["same_clan"] for r in s if r["same_clan"] is not None]
        print(f"  {name} third: same coda_type {mean(st):.3f} (n {len(st)}), "
              f"same clan {mean(sc):.3f} (n {len(sc)})")
    # [second review] The shares above count a peer labelled #N/A as
    # "different". Here peers without the label are left out of the share.
    print("  [second review] the shares above count peers labelled #N/A as different:")
    for i, name in ((0, "coda_type"), (1, "clan_name")):
        own = [r for r in fc if labels[r["c"]["row"]][i] != "#N/A"]
        pslots = [(labels[r["c"]["row"]][i], labels[p["row"]][i]) for r in own for p in r["peers"]]
        lab = [(a, b) for a, b in pslots if b != "#N/A"]
        print(f"    {name}: {len(own)} forecasts with the label, {len(pslots)} peer slots, "
              f"{1 - len(lab) / len(pslots):.1%} of them #N/A; of the {len(lab)} labelled "
              f"peer slots {mean(a == b for a, b in lab):.1%} share the forecast's label")
        for tname, s in zip(("closest", "middle", "farthest"), thirds):
            sl = [(labels[r["c"]["row"]][i], labels[p["row"]][i]) for r in s
                  if labels[r["c"]["row"]][i] != "#N/A" for p in r["peers"]]
            sl = [(a, b) for a, b in sl if b != "#N/A"]
            print(f"      {tname} third: {mean(a == b for a, b in sl):.1%} of {len(sl)} labelled peer slots")
    for i, name in ((0, "coda_type"), (1, "clan_name")):
        for how in ("of all its peers", "of its labelled peers"):
            most = []
            for r in fc:
                t = labels[r["c"]["row"]][i]
                if t == "#N/A":
                    continue
                pl = [labels[p["row"]][i] for p in r["peers"]]
                if how == "of its labelled peers":
                    pl = [x for x in pl if x != "#N/A"]
                if pl and mean(x == t for x in pl) > .5:
                    most.append(r)
            ids = {r["c"]["row"] for r in most}
            rest = [r for r in fc if r["c"]["row"] not in ids]
            print(f"    more than half {how} share the forecast's {name}: {oe(most)}; "
                  f"all other scored forecasts: {oe(rest)}")

    # 3. Length split. A forecast in a coda of at most 11 clicks cannot miss.
    print("\n3. Length split at the click-11 ceiling (#184, #93)")
    short = [r for r in fc if r["clicks"] <= 11]
    long_ = [r for r in fc if r["clicks"] >= 12]
    xs, xl = sum(r["hit"] - r["E"] for r in short), sum(r["hit"] - r["E"] for r in long_)
    print(f"  11 clicks or fewer: {oe(short)}; excess hits {xs:.2f}")
    print(f"  12 clicks or more: {oe(long_)}; excess hits {xl:.2f}")
    print(f"  share of the excess hits from 11 clicks or fewer: {xs / (xs + xl):.1%}")

    # 4. Peer reuse and two-way year intervals.
    print("\n4. Peer reuse and two-way year intervals")
    use = Counter(p["row"] for r in fc for p in r["peers"])
    slots = sum(use.values())
    ys = Counter(byrow[row]["group"] for row in use.elements())
    top_row, top_n = use.most_common(1)[0]
    print(f"  {len(use)} distinct peer codas fill {slots} slots; most reused: row {top_row} "
          f"({byrow[top_row]['group']}) {top_n} times; slots from 2000 and 2013: "
          f"{(ys['2000'] + ys['2013']) / slots:.1%}")
    years = sorted({c["group"] for c in calls})
    every = []
    for c in calls:
        if c["k"] is None:
            continue
        cand = [p for p in calls if p["group"] != c["group"] and frozen["peer_ok"](p["gaps"], c["k"])]
        cand.sort(key=lambda p: (dist(c, p), p["row"]))
        every.append(dict(c=c, ranked=cand, hit=left_ok(c, c["k"])))
    ones = {y: 1 for y in years}
    for reselect, seed, label in ((True, 11, "peers re-selected from the resampled pool"),
                                  (False, 17, "each forecast keeps its ten peers, reweighted")):
        use_fc = every if reselect else fc
        e0, c0 = weighted_stats(use_fc, ones, reselect)
        rng = random.Random(seed)
        ex, cs = [], []
        for _ in range(1999):
            w = Counter(rng.choice(years) for _ in years)
            e, c = weighted_stats(use_fc, w, reselect)
            if e is not None:
                ex.append(e)
            if c is not None:
                cs.append(c)
        ex.sort()
        cs.sort()
        q = lambda v, p: v[int(p * len(v))]
        print(f"  two-way, {label} (1,999 draws of {len(years)} years): point excess {e0:+.4f}, "
              f"{q(ex, .025):+.4f} to {q(ex, .975):+.4f}; point C {c0:+.4f}, "
              f"{q(cs, .025):+.4f} to {q(cs, .975):+.4f}")
        # [second review] How far the draws sit above the point estimate.
        print(f"    [second review] excess draws: median {q(ex, .5):+.4f}, "
              f"{mean(v <= e0 for v in ex):.1%} at or below the point {e0:+.4f}; "
              f"C draws: median {q(cs, .5):+.4f}, {mean(v <= c0 for v in cs):.1%} at or below {c0:+.4f}")

    # 5. Peers restricted to those that crossed 100 ms at the trigger gap.
    print("\n5. Peers restricted to those that crossed 100 ms at the trigger gap")
    so = se = sn = same_click = total = 0
    for c in calls:
        if c["k"] is None:
            continue
        k = c["k"]
        cand = [p for p in calls if p["group"] != c["group"] and frozen["peer_ok"](p["gaps"], k)
                and p["gaps"][k - 1] >= TRIG]
        cand.sort(key=lambda p: (dist(c, p), p["row"]))
        tp = cand[:K]
        if len(tp) < 5:
            continue
        same_click += sum(p["k"] == k for p in tp)
        total += len(tp)
        so += left_ok(c, k)
        se += mean(left_ok(p, k) for p in tp)
        sn += 1
    print(f"  {so}/{sn} vs {se:.2f} ({so / sn:.1%} against {se / sn:.1%}); "
          f"restricted peers whose own W01 trigger is at the same click: {same_click}/{total}")
    print("  So this compares W01 forecasts with W01 forecasts at the same click in other years.")

    # 6. The published within-date matched peers (closing.py rule, rewritten here).
    print("\n6. Published within-date matched peers (the plan's second reference)")
    by_day = {}
    for row, (day, gaps, pace) in numbered_calls("pacific", path):
        by_day.setdefault(day, []).append((row, gaps, pace))
    scored = {r["c"]["row"]: r for r in fc}
    mo = me = mn = 0
    sub = []
    for day, group in by_day.items():
        for row, g, pace in group:
            k = frozen["trigger"](g)
            if k is None:
                continue
            el = sum(g[:k])
            peers = []
            for _, h, op in group:
                if len(h) < k or max(h[7:k]) >= TRIG:
                    continue
                dt, dp = abs(sum(h[:k]) - el), abs(op - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if not peers:
                continue
            near = sorted(peers, key=lambda x: x[0])[:3]
            mo += len(g) - k <= 2
            me += mean(left <= 2 for _, left in near)
            mn += 1
            if row in scored:
                sub.append(dict(scored[row], M=mean(left <= 2 for _, left in near)))
    print(f"  matched {mo}/{mn} vs {me:.2f}, excess {(mo - me) / mn:+.4f} (as closing.py prints)")
    o = sum(r["hit"] for r in sub)
    print(f"  of these, template-scored {len(sub)}: observed {o}, matched peers expect "
          f"{sum(r['M'] for r in sub):.2f} (excess {(o - sum(r['M'] for r in sub)) / len(sub):+.4f}), "
          f"rhythm template expects {sum(r['E'] for r in sub):.2f} "
          f"(excess {(o - sum(r['E'] for r in sub)) / len(sub):+.4f})")
    # [second review] closing.py skips every matched peer with
    # max(h[7:k]) >= .100, i.e. any that crossed 100 ms up to and including
    # the trigger gap. Template peers may cross at the trigger gap. Apply the
    # same exclusion to the template: keep only its peers whose gap k is
    # below 100 ms, on forecasts that have at least one such peer.
    ntr = mean(sum(p["gaps"][r["c"]["k"] - 1] >= TRIG for p in r["peers"]) for r in sub)
    like = []
    for r in sub:
        k = r["c"]["k"]
        un = [p for p in r["peers"] if p["gaps"][k - 1] < TRIG]
        if un:
            like.append(dict(r, U=mean(left_ok(p, k) for p in un), nu=len(un)))
    o, nl = sum(r["hit"] for r in like), len(like)
    eu, em, ee = (sum(r[x] for r in like) for x in ("U", "M", "E"))
    print(f"  [second review] on those {len(sub)}, template peers that crossed 100 ms at the "
          f"trigger gap: {ntr:.2f} per forecast on average; closing.py's rule excludes such peers")
    print(f"  [second review] same exclusion for the template: {nl} of {len(sub)} forecasts "
          f"keep at least one template peer (mean {mean(r['nu'] for r in like):.2f}); observed {o}/{nl}; "
          f"template from those peers expects {eu:.2f} (excess {(o - eu) / nl:+.4f}), matched peers "
          f"{em:.2f} (excess {(o - em) / nl:+.4f}), full template (all its peers) {ee:.2f} "
          f"(excess {(o - ee) / nl:+.4f})")

    # 7. Near-identical eligible rows (same length, every gap within 0.1 ms).
    print("\n7. Near-identical eligible rows (same click count, every gap within 0.1 ms)")
    pairs = []
    by_len = {}
    for c in calls:
        by_len.setdefault(len(c["gaps"]), []).append(c)
    for group in by_len.values():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                diff = max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"]))
                if diff < 1e-4:
                    pairs.append((a, b, diff))
    for a, b, diff in pairs:
        both = a["k"] is not None and b["k"] is not None
        among = [sum(1 for r in fc if any(p["row"] == x["row"] for p in r["peers"])) for x in (a, b)]
        either = sum(1 for r in fc if any(p["row"] in (a["row"], b["row"]) for p in r["peers"]))
        print(f"  rows {a['row']} and {b['row']} ({labels[a['row']][2]}, {labels[b['row']][2]}, "
              f"{a['day']}): max gap difference {diff * 1000:.3f} ms; both forecasts: {both}; "
              f"peers of {among[0]} and {among[1]} forecasts ({either} with either)")
        for drop in (a["row"], b["row"]):
            rows = score([c for c in calls if c["row"] != drop])
            N, O, E = summarise(rows)
            ex = (O - E) / N
            ci = frozen["boot"](rows, frozen["excess"])
            v = frozen["verdict"](rows, ex, ci, [("GAL 2013",), ("JPN_Og 2007", "JPN_Og 2008")])
            print(f"    without row {drop} (forecast and peer): {O}/{N} vs {E:.2f}, "
                  f"excess {ex:+.4f} (frozen year bootstrap {ci[0]:+.4f} to {ci[1]:+.4f}); "
                  f"frozen rule: {v}")
    if not pairs:
        print("  none")


if __name__ == "__main__":
    main()
