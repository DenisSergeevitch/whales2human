"""Usage: python3 -I experiments/remote_join_check.py DATA_DIR [--gate | --test]

Independent recount of remote-join-plan.md (T-1068): does T-737's joining excess transfer to the 33
CETI 2022-23 remote recordings, with T-1056's pulse-interval listeners as tags and encounters as dates?
Written from the plan and T-737's holdout plan only, without the scorer.

DATA_DIR holds Remote/*.xls and *.WAV (checked against paired-opening.sha256), t1056/remote_shortage.py
(T-1056 at 8dc0d7c4) and t737/wearer_join.py (T-737 at 28335894), both checked by SHA-256 and imported
unchanged. T-1056 supplies the parser, IPI estimator, identity rule, roles and encounters; T-737 supplies the
covariates, the Cox fit and the rotation draws. Case building, censoring at unknown codas, encounter folds,
per-encounter fits, the shared-click screen, the profile interval and the verdict are written here.
Requires numpy, scipy, soundfile and xlrd 2.0.2. Nothing is written.

--test runs the self-tests, --gate prints the outcome-free gate, and no flag prints the gate and then scores.
"""

import argparse
import bisect
import hashlib
import importlib
import math
import random
import sys
from collections import Counter
from pathlib import Path

REMOTE_SHORTAGE = "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"
WEARER_JOIN = "072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804"
GATE = (27, 321, 192)  # T-1056's listeners, silences and events
U = 10**22  # T-737's time unit (1e-22 s); worksheet times are multiples of 1e-12 s
CAP, GAP, ONW, SHARED, EARLY = 60 * U, 30 * U, U, U // 1000, U // 5
PROFILE = 3.8415
ROTATIONS = 499
CAUSES = ("cluster end", "60 s cap", "unknown coda")

rs = wj = None  # T-1056's remote_shortage and T-737's wearer_join, set by load_code


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_code(data):
    global rs, wj
    for name, digest in (("t1056/remote_shortage.py", REMOTE_SHORTAGE), ("t737/wearer_join.py", WEARER_JOIN)):
        if sha256(data / name) != digest:
            raise SystemExit(f"SHA-256 mismatch for {name}")
        sys.path.insert(0, str((data / name).parent))
    rs, wj = importlib.import_module("remote_shortage"), importlib.import_module("wearer_join")
    assert wj.U == U and wj.LAM == 1.0 and wj.FULL == (0, 1, 2, 3, 4) and wj.BASE == (1, 2, 3, 4)


# ---------------------------------------------------------------- listener timelines


def row(c, tag, focal, enc):
    """One coda on a listener's timeline, in T-737's row fields. Every remote row is complete."""
    clicks = [x * U for x in c["times"]]
    assert all(x.denominator == 1 for x in clicks), c["times"]
    clicks = [int(x) for x in clicks]
    return {
        "line": c["line"],
        "tag": tag,
        "n": len(clicks),
        "start": clicks[0],
        "clicks": clicks,
        "last": clicks[-1],
        "complete": True,
        "end": clicks[-1],
        "focal": focal,
        "date": enc,
    }


def timelines(recs, rule):
    """Per listener: rows (own Focal 1, cue Focal 0), encounter, sorted unknown-coda starts, role counts."""
    groups, tdate, unknown, found = {}, {}, {}, []
    for name in sorted(recs):
        for centre, _ in rs.listeners(recs[name], rule):
            tag = f"{name} {centre:.3f}"
            assert tag not in groups
            roles = [rs.role(c, centre, rule[2]) for c in recs[name]]
            tdate[tag] = rs.encounter(name)
            groups[tag] = [
                row(c, tag, int(r == "own"), tdate[tag]) for c, r in zip(recs[name], roles) if r != "unknown"
            ]
            unknown[tag] = sorted(row(c, tag, None, None)["start"] for c, r in zip(recs[name], roles) if r == "unknown")
            found.append((name, tag, Counter(roles)))
    return groups, tdate, unknown, found


# ---------------------------------------------------------------- cases


def clusters(group):
    """(start, end, rows) in start order: a row joins if its first click is <= 30 s after the latest last click."""
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] - out[-1][1] <= GAP:
            out[-1][1] = max(out[-1][1], r["last"])
            out[-1][2].append(r)
        else:
            out.append([r["start"], r["last"], [r]])
    return [tuple(c) for c in out]


def cases(groups, tdate, unknown):
    """Listener silences: (intervals, exclusion reasons, censoring causes, context for T-737's rotation)."""
    ivs, why, cause, ctx = [], Counter(), Counter(), {}
    for tag in sorted(groups):
        cls = clusters(groups[tag])
        ctx[tag] = {"group": groups[tag], "clusters": cls}
        where = {r["line"]: k for k, (_, _, members) in enumerate(cls) for r in members}
        own = sorted((r for r in groups[tag] if r["focal"] == 1), key=lambda r: (r["start"], r["line"]))
        starts = unknown[tag]
        for k, W in enumerate(own):
            E, nxt, end = W["end"], own[k + 1] if k + 1 < len(own) else None, cls[where[W["line"]]][1]
            if nxt is not None and nxt["start"] <= E:
                why["own overlap"] += 1
                continue
            stop, event = min(E + CAP, end), False
            if nxt is not None and where[nxt["line"]] == where[W["line"]] and nxt["start"] - E <= CAP:
                stop, event = nxt["start"], True
            if stop <= E:
                why["no follow-up"] += 1
                continue
            why["retained"] += 1
            j = bisect.bisect_right(starts, E)
            if j < len(starts) and starts[j] < stop:
                stop, event = starts[j], False
                cause["unknown coda"] += 1
            elif not event:
                cause["cluster end" if stop == end else "60 s cap"] += 1
            ivs.append({"tag": tag, "date": tdate[tag], "line": W["line"], "E": E, "L": stop - E, "event": event})
    return ivs, why, cause, ctx


def exposure(ivs, lists):
    """Share of risk-set time with z_on = 1, i.e. t in [s, s + 1) for some cue first click s."""
    on = total = 0
    for v in ivs:
        a, b, ons = v["E"], v["E"] + v["L"], lists[v["tag"]]["cue"]
        covered = a
        for s in ons[bisect.bisect_right(ons, a - ONW) : bisect.bisect_left(ons, b)]:
            lo, hi = max(s, covered), min(s + ONW, b)
            if hi > lo:
                on, covered = on + hi - lo, hi
        total += b - a
    return on / total


def near(x, sorted_clicks):
    k = bisect.bisect_left(sorted_clicks, x - SHARED)
    return k < len(sorted_clicks) and sorted_clicks[k] <= x + SHARED


def screened(group):
    """Lines of cue rows with >= 2 clicks within 1 ms of one own row's clicks, or a first click within 1 ms
    of any own click."""
    own = [sorted(r["clicks"]) for r in group if r["focal"] == 1]
    every = sorted(x for cl in own for x in cl)
    return {
        r["line"]
        for r in group
        if r["focal"] == 0
        and (near(r["start"], every) or any(sum(near(x, cl) for x in r["clicks"]) >= 2 for cl in own))
    }


# ---------------------------------------------------------------- model pieces not in wearer_join


def moments(P, beta):
    """Gradient and information of the unpenalised log partial likelihood."""
    p = len(beta)
    g, H = [0.0] * p, [[0.0] * p for _ in range(p)]
    for _, items, x in P:
        eta = [sum(b * v for b, v in zip(beta, k)) for k, _ in items]
        m = max(eta)
        wts = [mu * math.exp(h - m) for h, (_, mu) in zip(eta, items)]
        S = sum(wts)
        mean = [sum(w * k[q] for w, (k, _) in zip(wts, items)) / S for q in range(p)]
        for q in range(p):
            g[q] += x[q] - mean[q]
            for r in range(p):
                H[q][r] += sum(w * k[q] * k[r] for w, (k, _) in zip(wts, items)) / S - mean[q] * mean[r]
    return g, H


def penalised(P, beta):
    return wj.loglik(P, beta) - wj.LAM / 2 * sum(b * b for b in beta)


def fit_fixed(P, c):
    """Penalised fit with beta[0] fixed at c (Newton from 0, max |step| < 1e-10, at most 100 iterations)."""
    rest = [0.0] * (len(P[0][2]) - 1)
    if not rest:
        return [c]
    for _ in range(100):
        g, H = moments(P, [c, *rest])
        step = wj.solve(
            [[H[q][r] + (wj.LAM if q == r else 0.0) for r in range(1, len(H))] for q in range(1, len(H))],
            [g[q] - wj.LAM * rest[q - 1] for q in range(1, len(g))],
        )
        rest = [b + s for b, s in zip(rest, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return [c, *rest]


def profile(P, beta):
    """95% profile interval for beta[0]: 2 x drop in the penalised objective <= 3.8415, bisection to 1e-6."""
    top = penalised(P, beta)

    def inside(c):
        return 2 * (top - penalised(P, fit_fixed(P, c))) <= PROFILE

    out = []
    for sign in (-1, 1):
        step = 1.0
        while inside(beta[0] + sign * step):
            step *= 2
        a, b = beta[0] + sign * step / 2 if step > 1 else beta[0], beta[0] + sign * step
        while abs(b - a) > 1e-6:
            m = (a + b) / 2
            a, b = (m, b) if inside(m) else (a, m)
        out.append((a + b) / 2)
    return out


def se_on(P, beta):
    _, H = moments(P, beta)
    H = [[v + (wj.LAM if q == r else 0.0) for r, v in enumerate(h)] for q, h in enumerate(H)]
    return math.sqrt(wj.solve(H, [1.0] + [0.0] * (len(beta) - 1))[0])


def heldout(D):
    """Leave one encounter out: mean held-out (full - base) log partial likelihood per event, and per encounter."""
    per, every = {}, []
    for d in sorted({x[0] for x in D}):
        train, test = [x for x in D if x[0] != d], [x for x in D if x[0] == d]
        full, base = wj.fit(train, wj.FULL), wj.fit(train, wj.BASE)
        g = [f - b for (_, f), (_, b) in zip(wj.logp(test, wj.FULL, full), wj.logp(test, wj.BASE, base))]
        per[d] = (len(g), sum(g) / len(g))
        every += g
    return sum(every) / len(every), per


def lag_split(ivs, rsets, lists):
    """O and E_own of z_on split by the age of the latest cue first click: [0, 0.2] s and (0.2, 1) s."""
    out = {"0-0.2 s": [0, 0.0], "0.2-1 s": [0, 0.0]}

    def bin_of(t, ons):
        k = bisect.bisect_right(ons, t) - 1
        if k < 0 or ons[k] <= t - ONW:
            return None
        return "0-0.2 s" if t - ons[k] <= EARLY else "0.2-1 s"

    for i, R, e in rsets:
        ons = lists[ivs[i]["tag"]]["cue"]
        b = bin_of(ivs[i]["E"] + e, ons)
        if b:
            out[b][0] += 1
        for key, counts in out.items():
            counts[1] += sum(bin_of(ivs[j]["E"] + e, ons) == key for j in R) / len(R)
    return out


def verdict(n_ev, e_own, beta, p_lower, p_upper, gain, per_enc, beta_screen, hr_upper):
    if n_ev < 100 or e_own < 15:
        return "evidence gap"
    scored = [b for n, b in per_enc.values() if n >= 10]
    if (
        beta > 0
        and p_upper is not None
        and p_upper <= 0.05
        and gain > 0
        and scored
        and 2 * sum(b > 0 for b in scored) >= len(scored)
        and beta_screen > 0
    ):
        return "supported (transferred, exploratory)"
    if (beta <= 0 and hr_upper < 1.5) or (beta < 0 and p_lower is not None and p_lower <= 0.05):
        return "failed transfer"
    return "inconclusive"


# ---------------------------------------------------------------- gate and score


def gate(groups, tdate, unknown, found, out=print):
    ivs, why, cause, ctx = cases(groups, tdate, unknown)
    n_ev = sum(v["event"] for v in ivs)
    lists = {t: wj.tag_lists(c["group"], set()) for t, c in ctx.items()}
    bad = {t: screened(c["group"]) for t, c in ctx.items()}
    n_own = sum(r["focal"] == 1 for g in groups.values() for r in g)
    out(
        f"listeners {len(groups)} in {len({n for n, _, _ in found})} recordings, "
        f"{len(set(tdate.values()))} encounters; own {sum(n['own'] for *_, n in found)}, "
        f"cue {sum(n['cue'] for *_, n in found)}, unknown {sum(n['unknown'] for *_, n in found)}"
    )
    out(
        f"own codas {n_own}: "
        + ", ".join(f"{k} {why[k]}" for k in ("own overlap", "no follow-up", "retained"))
        + f"; sum {sum(why.values())}"
    )
    assert sum(why.values()) == n_own
    out(
        f"cases {len(ivs)}, events {n_ev}, censored {len(ivs) - n_ev} ("
        + ", ".join(f"{k} {cause[k]}" for k in CAUSES)
        + f"); activity clusters {sum(len(c['clusters']) for c in ctx.values())}"
    )
    out(f"onset exposure: share of risk-set time with z_on = 1: {exposure(ivs, lists):.6f}")
    out(
        f"shared-click screen: cue rows removed {sum(map(len, bad.values()))} of "
        f"{sum(r['focal'] == 0 for g in groups.values() for r in g)}"
    )
    for key in ("date", "tag"):
        out(f"-- by {'encounter' if key == 'date' else 'listener'}: cases, events")
        for g in sorted({v[key] for v in ivs}):
            out(f"   {g}: {sum(v[key] == g for v in ivs)}, {sum(v[key] == g and v['event'] for v in ivs)}")
    return (len(groups), len(ivs), n_ev) == GATE


def fit_summary(groups, tdate, unknown):
    """(cases, events, O, E_own, beta_on) of the full model on one set of timelines."""
    ivs, _, _, ctx = cases(groups, tdate, unknown)
    D = wj.design(ivs, wj.risk_sets(ivs), {t: wj.tag_lists(c["group"], set()) for t, c in ctx.items()})
    return len(ivs), len(D), wj.observed(D), wj.e_own(D), wj.fit(D, wj.FULL)[0]


def score(groups, tdate, unknown, R=ROTATIONS, out=print):
    ivs, _, _, ctx = cases(groups, tdate, unknown)
    rsets = wj.risk_sets(ivs)
    lists = {t: wj.tag_lists(c["group"], set()) for t, c in ctx.items()}
    D = wj.design(ivs, rsets, lists)
    P = wj.proj(D, wj.FULL)
    beta = wj.fit(D, wj.FULL)
    lo, hi = profile(P, beta)
    se = se_on(P, beta)
    power = wj.phi(math.log(2) / se - 1.6449)
    O, E_own = wj.observed(D), wj.e_own(D)
    gain, per_gain = heldout(D)
    per_enc = {}
    for g in sorted({x[0] for x in D}):
        sub = [x for x in D if x[0] == g]
        per_enc[g] = (len(sub), wj.fit(sub, wj.FULL)[0])
    bad = {t: screened(c["group"]) for t, c in ctx.items()}
    lists_s = {t: wj.tag_lists([r for r in c["group"] if r["line"] not in bad[t]], set()) for t, c in ctx.items()}
    D_s = wj.design(ivs, rsets, lists_s)
    beta_s = wj.fit(D_s, wj.FULL)[0]
    p_lower = p_upper = E_rot = None
    if R:
        betas, Os = wj.run_rotations(ivs, rsets, ctx, set(), R)
        p_lower = (1 + sum(b <= beta[0] for b in betas)) / (1 + R)
        p_upper = (1 + sum(b >= beta[0] for b in betas)) / (1 + R)
        E_rot = sum(Os) / R
    v = verdict(len(D), E_own, beta[0], p_lower, p_upper, gain, per_enc, beta_s, math.exp(hi))
    out(f"events {len(D)}; full fit beta ({', '.join(wj.NAMES)}) = " + ", ".join(f"{b:.6f}" for b in beta))
    out(
        f"beta_on {beta[0]:.6f}, HR {math.exp(beta[0]):.6f}; profile 95% interval for HR {math.exp(lo):.6f} to "
        f"{math.exp(hi):.6f} (beta {lo:.6f} to {hi:.6f}); SE {se:.6f}, approximate power at HR 2.0 {power:.3f}"
    )
    out(f"O {O}; E_own {E_own:.6f}; O/E_own {O / E_own:.6f}")
    if R:
        out(
            f"rotations {R}: E_rot {E_rot:.6f}, median rotated beta {sorted(betas)[R // 2]:.6f}, "
            f"p_upper {p_upper:.4f}, p_lower {p_lower:.4f}"
        )
    else:
        out("rotations 0: p unknown")
    out(f"held-out gain {gain:.8f} nats/event")
    out("per encounter: events, held-out gain, beta_on fitted alone")
    for g, (n, b) in per_enc.items():
        out(f"   {g}: {n}, {per_gain[g][1]:.8f}, {b:.6f}{'' if n >= 10 else ' (not scored)'}")
    out(
        f"shared-click screen applied and refitted: beta_on {beta_s:.6f}, HR {math.exp(beta_s):.6f}, "
        f"O {wj.observed(D_s)}, E_own {wj.e_own(D_s):.6f}"
    )
    out(f"VERDICT: {v}" + (" (approximate power < 0.5: underpowered)" if power < 0.5 and v == "inconclusive" else ""))
    return {"verdict": v, "beta": beta, "p_upper": p_upper, "n_ev": len(D), "ivs": ivs, "rsets": rsets, "lists": lists}


def run(data, gate_only):
    def remote(path):
        e = path.read_text().split()
        return {k: v for k, v in zip(e[1::2], e[0::2]) if k.startswith("Remote/")}

    if remote(Path(rs.__file__).with_name("paired-opening.sha256")) != remote(
        Path(__file__).with_name("paired-opening.sha256")
    ):
        raise SystemExit("t1056/paired-opening.sha256 differs from experiments/paired-opening.sha256")
    recs = rs.load(data)  # SHA-256 checks every Remote file
    print(
        f"inputs: remote_shortage.py, wearer_join.py and the 66 Remote files match; worksheets {len(recs)}, "
        f"codas {sum(map(len, recs.values()))}"
    )
    groups, tdate, unknown, found = timelines(recs, rs.PRIMARY)
    print("== Gate (counts only)")
    ok = gate(groups, tdate, unknown, found)
    print(f"GATE: T-1056's listeners, silences and events {GATE}: {'reproduced' if ok else 'NOT reproduced'}")
    if not ok:
        print("VERDICT: failed instrument")
        return
    if gate_only:
        return
    print("== Primary")
    res = score(groups, tdate, unknown)
    print("-- reported, never in the verdict")
    for key, (o, e) in lag_split(res["ivs"], res["rsets"], res["lists"]).items():
        print(f"lag {key}: O {o}, E_own {e:.6f}")
    dedup = {}
    for name, codas in recs.items():
        seen = set()
        dedup[name] = [c for c in codas if not (tuple(c["times"]) in seen or seen.add(tuple(c["times"])))]
    for label, timeline in (
        (
            f"exact duplicate rows removed ({sum(map(len, recs.values())) - sum(map(len, dedup.values()))} rows)",
            timelines(dedup, rs.PRIMARY),
        ),
        ("strict identity", timelines(recs, rs.STRICT)),
    ):
        g, t, u, _ = timeline
        n_iv, n_ev, O, E_own, b = fit_summary(g, t, u)
        print(
            f"{label}: listeners {len(g)}, cases {n_iv}, events {n_ev}, O {O}, E_own {E_own:.6f}, "
            f"beta_on {b:.6f}, HR {math.exp(b):.6f}"
        )


# ---------------------------------------------------------------- self-tests


def synth(tag, start, gaps, focal, line, enc="E1"):
    clicks = [round(start * 10**4) * U // 10**4]
    for g in gaps:
        clicks.append(clicks[-1] + round(g * 10**4) * U // 10**4)
    return {
        "line": line,
        "tag": tag,
        "n": len(clicks),
        "start": clicks[0],
        "clicks": clicks,
        "last": clicks[-1],
        "complete": True,
        "end": clicks[-1],
        "focal": focal,
        "date": enc,
    }


def synth_listener(tag, enc, mode, seed, line, n=160):
    """Cue codas at random; own codas every ~4 s. 'join': most own starts 0.1-0.9 s after a cue onset;
    'reverse': no own start within 1 s after a cue onset."""
    rng = random.Random(seed)
    rows, t, others = [], 10.0, []
    for _ in range(n):
        t += rng.uniform(0.5, 8.0)
        others.append(round(t, 4))
    for s in others:
        rows.append(synth(tag, s, [0.2] * 3, 0, line, enc))
        line += 1
    t = 10.0
    while t < others[-1]:
        if mode == "join" and rng.random() < 0.7:
            k = bisect.bisect_right(others, t + 1.0)
            if k >= len(others):
                break
            s = others[k] + rng.uniform(0.1, 0.9)
        else:
            s = t + 1.0 + rng.expovariate(1 / 3.0)
        if mode == "reverse":
            k = bisect.bisect_right(others, s) - 1
            while k >= 0 and s - others[k] < 1.0:
                s = others[k] + 1.0 + rng.uniform(0.01, 0.5)
                k = bisect.bisect_right(others, s) - 1
        rows.append(synth(tag, round(s, 4), [0.25] * 4, 1, line, enc))
        line += 1
        t = s + 1.0
    return rows, line


def self_test():
    # T-1056 times (Fractions rounded to 1e-12 s) become exact ticks
    from fractions import Fraction

    r = row({"line": 1, "times": [round(Fraction("1.234567890123456"), 12), Fraction(2)]}, "T", 1, "E")
    assert r["start"] == 1234567890123 * 10**10 and r["end"] == 2 * U and r["complete"]
    # cases: event, own overlap, no follow-up, censoring by cluster end, 60 s cap and unknown coda
    T = "T"
    g = [
        synth(T, 0, [0.2], 1, 1),  # event at 5 (next own)
        synth(T, 5, [0.2], 1, 2),  # next own 50 s later in another cluster: censored at the cluster end 5.3
        synth(T, 5.1, [0.2], 0, 3),
        synth(T, 55, [0.2], 1, 4),  # next own starts at 55.1 <= its end 55.2: own overlap
        synth(T, 55.1, [0.2], 1, 5),  # next own 60.7 s later, same cluster: censored at 60 s
        synth(T, 80, [5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5], 0, 6),  # cluster runs to 170
        synth(T, 116, [0.2], 1, 7),  # censored at the unknown start 120
        synth(T, 125, [0.2], 1, 8),  # unknown exactly at the event 130: event kept
        synth(T, 130, [0.2], 1, 9),  # unknown exactly at E: not censored; event at 140
        synth(T, 140, [0.2], 1, 10),  # next own in another cluster: censored at the cluster end 170
        synth(T, 300, [0.2], 1, 11),  # alone in its cluster: no follow-up
    ]
    unk = [round(x * U) for x in (120, 130)] + [g[8]["end"]]
    ivs, why, cause, _ = cases({T: g}, {T: "E"}, {T: sorted(unk)})
    got = {v["line"]: (v["L"] / U, v["event"]) for v in ivs}
    assert why == Counter({"retained": 7, "own overlap": 1, "no follow-up": 1}), why
    want = {1: (4.8, True), 2: (0.1, False), 5: (60, False), 7: (3.8, False), 8: (4.8, True), 9: (9.8, True)}
    want[10] = (29.8, False)
    assert got.keys() == want.keys() and all(
        abs(got[k][0] - L) < 1e-9 and got[k][1] is e for k, (L, e) in want.items()
    ), got
    assert cause == Counter({"cluster end": 2, "60 s cap": 1, "unknown coda": 1}), cause
    # exposure against a fine grid
    rng = random.Random(7)
    ons = sorted(int(round(rng.uniform(0, 20), 3) * 1000) * U // 1000 for _ in range(12))
    iv = [{"tag": T, "E": 2 * U, "L": 15 * U}]
    grid = sum(any(s <= 2 * U + k * U // 1000 < s + ONW for s in ons) for k in range(1, 15001)) / 15000
    assert abs(exposure(iv, {T: {"cue": ons}}) - grid) < 2e-3, (exposure(iv, {T: {"cue": ons}}), grid)
    # shared-click screen
    own = [synth(T, 10, [0.1, 0.1, 0.1], 1, 1), synth(T, 20, [0.1, 0.1], 1, 2)]
    two = synth(T, 9.9, [0.1005, 0.1], 0, 3)  # clicks 10.0005 and 10.1005 within 1 ms of row 1
    split = synth(T, 9.0, [1.0005, 9.9997], 0, 4)  # one click near each own row
    first = synth(T, 20.1009, [0.5], 0, 5)  # first click 0.9 ms from an own click
    far = synth(T, 20.1011, [0.5], 0, 6)  # 1.1 ms
    assert screened(own + [two, split, first, far]) == {3, 5}
    # profile interval: one covariate, against a grid of the penalised objective
    Dx = [
        ("d", Counter({(1,): 1, (0,): 2}), (1,)),
        ("d", Counter({(1,): 2, (0,): 1}), (0,)),
        ("d", Counter({(1,): 1, (0,): 1}), (1,)),
    ]
    Px = wj.proj(Dx, (0,))
    bx = wj.fit(Dx, (0,))
    lo, hi = profile(Px, bx)
    top = penalised(Px, bx)
    inside = [c / 1000 for c in range(-6000, 6001) if 2 * (top - penalised(Px, [c / 1000])) <= PROFILE]
    assert abs(inside[0] - lo) < 1.1e-3 and abs(inside[-1] - hi) < 1.1e-3, (lo, hi, inside[0], inside[-1])
    assert fit_fixed(Px, bx[0]) == [bx[0]]
    # planted join and reverse effect; zero rotations never support
    for mode in ("join", "reverse"):
        groups, tdate, unknown, line = {}, {}, {}, 1
        for k in range(6):
            tag = f"L{k}"
            groups[tag], line = synth_listener(tag, f"E{k}", mode, 100 + k, line)
            tdate[tag], unknown[tag] = f"E{k}", []
        res = score(groups, tdate, unknown, R=19, out=lambda s: None)
        print(f"  synthetic {mode}: events {res['n_ev']}, beta_on {res['beta'][0]:.3f}, {res['verdict']}")
        if mode == "join":
            assert res["beta"][0] > 0 and res["verdict"] == "supported (transferred, exploratory)", res["verdict"]
            lag = lag_split(res["ivs"], res["rsets"], res["lists"])
            D = wj.design(res["ivs"], res["rsets"], res["lists"])
            assert sum(o for o, _ in lag.values()) == wj.observed(D) > 0, lag
            assert abs(sum(e for _, e in lag.values()) - wj.e_own(D)) < 1e-9, lag
            assert fit_summary(groups, tdate, unknown)[1:] == (res["n_ev"], wj.observed(D), wj.e_own(D), res["beta"][0])
            res0 = score(groups, tdate, unknown, R=0, out=lambda s: None)
            assert res0["p_upper"] is None and res0["verdict"] != "supported (transferred, exploratory)"
        else:
            assert res["beta"][0] < 0 and not res["verdict"].startswith("supported"), res["verdict"]
    # verdict table
    ok = {
        "n_ev": 500,
        "e_own": 50,
        "beta": 0.5,
        "p_lower": 0.99,
        "p_upper": 0.01,
        "gain": 0.1,
        "per_enc": {"a": (20, 0.3), "b": (20, -0.1), "c": (5, -1)},
        "beta_screen": 0.4,
        "hr_upper": 3.0,
    }
    assert verdict(**ok).startswith("supported")
    for change in (
        {"beta_screen": -0.1},
        {"p_upper": 0.06},
        {"p_upper": None},
        {"gain": -0.01},
        {"per_enc": {"a": (20, -0.3), "b": (20, -0.1), "c": (5, 1)}},
        {"per_enc": {"c": (5, 1)}},
    ):
        assert verdict(**(ok | change)) == "inconclusive", change
    assert verdict(**(ok | {"n_ev": 99})) == verdict(**(ok | {"e_own": 14.9})) == "evidence gap"
    assert verdict(**(ok | {"beta": 0.0, "hr_upper": 1.49})) == "failed transfer"
    assert verdict(**(ok | {"beta": -0.2, "hr_upper": 1.6, "p_lower": 0.05})) == "failed transfer"
    assert verdict(**(ok | {"beta": -0.2, "hr_upper": 1.6, "p_lower": 0.2})) == "inconclusive"
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    load_code(args.data_dir)
    if args.test:
        return self_test()
    run(args.data_dir, args.gate)


if __name__ == "__main__":
    main()
