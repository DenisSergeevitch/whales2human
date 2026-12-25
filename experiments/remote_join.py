"""Usage: python3 -I experiments/remote_join.py DATA_DIR [--gate | --test] [--procs N]

Does T-737's joining excess transfer to the 33 CETI 2022-23 remote recordings, with T-1056's
pulse-interval listeners as tags (T-1068)? Implements remote-join-plan.md. DATA_DIR holds Remote/*.xls
and *.WAV, t1056/remote_shortage.py with its paired-opening.sha256 (identical to this directory's),
t465/own_cycle.py (checked by remote_shortage.py), t737/wearer_join.py and t737/may_wearer_join.py.
Every module is checked by SHA-256 and imported unchanged. Requires numpy, scipy, soundfile and
xlrd 2.0.2. Nothing is written.

--test runs the self-tests (T-737's own included), --gate prints the outcome-free gate, and no flag
prints the gate and then scores.
"""

import argparse
import bisect
import hashlib
import importlib.util
import math
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

MODULES = {
    "remote_shortage": ("t1056/remote_shortage.py", "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"),
    "wearer_join": ("t737/wearer_join.py", "072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804"),
    "may_wearer_join": ("t737/may_wearer_join.py", "410b94fa4df1ff2d9afd832079402e4ed6a2e4ef9bca0e7fb16c2d6b06c013ff"),
}
T1056_GATE = (27, 321, 192)  # listeners, silences, events
MIN_EVENTS = 10  # an encounter enters the per-encounter rule with at least this many events


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def module(data, name):
    rel, digest = MODULES[name]
    path = data / rel
    if sha256(path) != digest:
        raise SystemExit(f"SHA-256 mismatch for {rel}")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # rotation workers pickle may_wearer_join functions by module name
    spec.loader.exec_module(mod)
    return mod


def modules(data):
    rs = module(data, "remote_shortage")
    ours = Path(__file__).with_name("paired-opening.sha256").read_bytes()
    if (data / "t1056/paired-opening.sha256").read_bytes() != ours:
        raise SystemExit("t1056/paired-opening.sha256 differs from experiments/paired-opening.sha256")
    return rs, rs.load_t465(data / "t465"), module(data, "wearer_join"), module(data, "may_wearer_join")


# ---------------------------------------------------------------- listeners as T-737 tags


def listener_sheets(rs, recs, rule):
    """Per T-1056 listener: a may_wearer_join sheet (own codas Focal 1, cue codas Focal 0; unknown codas
    are not rows) and the sorted first clicks of its unknown codas."""
    out = []
    for name in sorted(recs):
        for centre, _ in rs.listeners(recs[name], rule):
            tag = f"{name} {centre:.3f}"
            rows, unknown = [], []
            for c in recs[name]:
                r = rs.role(c, centre, rule[2])
                if r == "unknown":
                    unknown.append(c["times"][0])
                else:
                    rows.append(
                        {
                            "line": c["line"],
                            "size": float(c["n"]),
                            "focal": float(r == "own"),
                            "times": list(c["times"]),
                        }
                    )
            out.append(({"stem": tag, "tag": tag, "date": rs.encounter(name), "rows": rows}, sorted(unknown)))
    return out


def cases(mw, sheets):
    """T-737's cases on listener sheets, then T-1056's censoring: a case from E to its stop ends, censored,
    at the first unknown-coda start s with E < s < stop."""
    prep, acc = [], Counter()
    for s, _ in sheets:
        p, a = mw.prepare([s])  # one sheet at a time: no cross-view duplicate rule (plan)
        prep += p
        acc += a
    ivs, why, ctx = mw.build(prep)
    unknown = {s["stem"]: u for s, u in sheets}
    for v in ivs:
        u = unknown[v["stem"]]
        k = bisect.bisect_right(u, v["E"])
        if k < len(u) and u[k] < v["E"] + v["L"]:
            v.update(L=u[k] - v["E"], event=False, target=None, stop="unknown coda")
    return ivs, why, ctx, acc


def distinct(recs):
    """Recordings without rows that repeat an earlier row's complete click sequence (the first is kept)."""
    out, gone = {}, Counter()
    for name, codas in recs.items():
        seen, out[name] = set(), []
        for c in codas:
            key = tuple(c["times"])
            if key in seen:
                gone[name] += 1
            else:
                seen.add(key)
                out[name].append(c)
    return out, gone


def exposure(mw, ivs, ctx):
    """(seconds of follow-up with z_on = 1, seconds of follow-up) per case group: z_on(t) = 1 on [o, o + 1)
    for a cue first click o, measured over each case's (E, E + L]."""
    on = {s: mw.lists_for(c)[0] for s, c in ctx.items()}
    hit, tot = Counter(), Counter()
    for v in ivs:
        lo, hi, o = v["E"], v["E"] + v["L"], on[v["stem"]]
        cur = lo
        for x in o[bisect.bisect_right(o, lo - mw.ONW) :]:
            if x >= hi:
                break
            a, b = max(x, cur), min(x + mw.ONW, hi)
            if b > a:
                hit[v["date"]] += b - a
                cur = b
        tot[v["date"]] += hi - lo
    return hit, tot


# ---------------------------------------------------------------- verdict


def verdict(mw, n_ev, eown, beta, p_lower, p_upper, gain, per_enc, beta_screen, ci_hi_hr):
    """may_wearer_join.verdict with the plan's encounter rule: per_enc is {encounter: (events, beta_on
    fitted alone)}, and beta_on > 0 is needed on at least half of the encounters with >= 10 events."""
    if n_ev < 100 or eown < 15:
        return "evidence gap"
    scored = [b for n, b in per_enc.values() if n >= MIN_EVENTS]
    half = bool(scored) and 2 * sum(b > 0 for b in scored) >= len(scored)
    if (
        beta > 0
        and p_upper is not None
        and p_upper <= 0.05
        and gain is not None
        and gain > 0
        and half
        and beta_screen is not None
        and beta_screen > 0
    ):
        return "supported (transferred, exploratory)"
    if (beta <= 0 and ci_hi_hr is not None and ci_hi_hr < mw.HR_REFUTE) or (
        beta < 0 and p_lower is not None and p_lower <= 0.05
    ):
        return "failed transfer"
    return "inconclusive"


# ---------------------------------------------------------------- gate


def gate(rs, oc, mw, data):
    """Counts only. Returns (recs, ivs, ctx), or None after a failed instrument."""
    recs = rs.load(data)
    print(
        f"inputs: the three modules and the 66 Remote files match their SHA-256; worksheets {len(recs)}, "
        f"codas {sum(map(len, recs.values()))}, encounters {len({rs.encounter(n) for n in recs})}"
    )
    _, gone = distinct(recs)
    print(
        f"rows repeating an earlier row's complete click sequence (reported run only): {sum(gone.values())} ("
        + ", ".join(f"{n} {k}" for n, k in sorted(gone.items()))
        + ")"
    )

    rows, tdate, unknown, found = rs.timelines(oc, recs)
    ref, _, _, _ = rs.silences(oc, rows, tdate, unknown)
    got = (len(found), len(ref), sum(v["event"] for v in ref))
    print(
        f"T-1056's pipeline: listeners {got[0]}, silences {got[1]}, events {got[2]}; "
        f"expected {', '.join(map(str, T1056_GATE))}: {'pass' if got == T1056_GATE else 'FAIL'}"
    )

    sheets = listener_sheets(rs, recs, rs.PRIMARY)
    ivs, why, ctx, acc = cases(mw, sheets)
    print(
        f"== Listeners (T-737 tags): {len(sheets)} in {len({s['stem'].split()[0] for s, _ in sheets})} recordings, "
        f"{len({s['date'] for s, _ in sheets})} encounters"
    )
    for s, u in sheets:
        own = sum(r["focal"] == 1 for r in s["rows"])
        print(f"  {s['stem']} ({s['date']}): own {own}, cue {len(s['rows']) - own}, unknown {len(u)}")
    n_own = sum(r["focal"] == 1 for s, _ in sheets for r in s["rows"])
    print(
        "own codas: "
        + ", ".join(f"{k} {why[k]}" for k in mw.REASONS)
        + f"; sum {sum(why[k] for k in mw.REASONS)} of {n_own}"
    )
    events = sum(v["event"] for v in ivs)
    cause = Counter(v["stop"] for v in ivs if not v["event"])
    print(
        f"cases {len(ivs)}, events {events}, censored {len(ivs) - events} ("
        + ", ".join(f"{k} {n}" for k, n in sorted(cause.items()))
        + ")"
    )
    mine = {(v["tag"], v["line"], v["E"] * oc.U, v["L"] * oc.U, v["event"]) for v in ivs}
    theirs = {(v["tag"], v["line"], v["E"], v["L"], v["event"]) for v in ref}
    same = len(sheets) == got[0] and len(mine) == len(ivs) and mine == theirs
    print(f"cases identical to T-1056's silences (listener, coda, start, length, event): {'yes' if same else 'NO'}")
    print("-- by encounter: listeners, cases, events")
    for g in sorted({s["date"] for s, _ in sheets}):
        sub = [v for v in ivs if v["date"] == g]
        print(f"   {g}: {sum(s['date'] == g for s, _ in sheets)}, {len(sub)}, {sum(v['event'] for v in sub)}")
    enc_ev = Counter(v["date"] for v in ivs if v["event"])
    print(f"encounters with >= {MIN_EVENTS} events: {sum(n >= MIN_EVENTS for n in enc_ev.values())}")
    hit, tot = exposure(mw, ivs, ctx)
    print(
        f"onset exposure (share of risk-set time with z_on = 1): {float(sum(hit.values())):.3f} of "
        f"{float(sum(tot.values())):.3f} s = {float(sum(hit.values()) / sum(tot.values())):.6f}; by encounter: "
        + ", ".join(f"{g} {float(hit[g] / tot[g]):.4f}" for g in sorted(tot))
    )
    print(
        f"cue rows removed by the shared-click screen: {acc['other_shared']} of "
        f"{acc['other_shared'] + acc['other_echo'] + acc['other_kept']}"
    )
    if not (got == T1056_GATE and same):
        print("VERDICT: failed instrument")
        return None
    print("GATE: pass")
    return recs, ivs, ctx


# ---------------------------------------------------------------- scoring (may_wearer_join's run)


def reported(mw, rs, name, recs, rule):
    """A reported-only rerun from the listeners on: counts, beta_on, HR and its profile interval."""
    sheets = listener_sheets(rs, recs, rule)
    ivs, _, ctx, _ = cases(mw, sheets)
    D = mw.make_design(ivs, ctx)
    b = mw.fit(D, mw.FULL)
    ci = mw.profile_ci(D, b)
    print(
        f"  {name}: listeners {len(sheets)} in {len({s['date'] for s, _ in sheets})} encounters, cases {len(ivs)}, "
        f"events {len(D)}, O {mw.observed(D)}, E_own {mw.e_own(D):.8f}, beta_on {b[0]:.8f} "
        f"(HR {math.exp(b[0]):.8f}, profile 95% "
        + (f"{math.exp(ci[0]):.8f} to {math.exp(ci[1]):.8f})" if ci else "none)")
    )


def score(rs, mw, recs, ivs, ctx, R, procs):
    print("== Primary")
    D = mw.make_design(ivs, ctx, lags=True)
    n_ev, O, Eo = len(D), mw.observed(D), mw.e_own(D)
    print(f"cases {len(ivs)}, events {n_ev}, O {O}, E_own {Eo:.8f}, O/E_own {O / Eo:.8f}")
    for key, label in (("date", "encounter"), ("tag", "listener")):
        for k, (ni, ne, o, eo) in sorted(mw.strat(D, ivs, key).items()):
            print(f"  {label} {k}: cases {ni}, events {ne}, O {o}, E_own {eo:.8f}")
    b_full, b_base = mw.fit(D, mw.FULL), mw.fit(D, mw.BASE)
    print(f"full beta (z_on, z_end, a, b, w) = {mw.fmt(b_full)}; HR {math.exp(b_full[0]):.8f}")
    print(f"base beta (z_end, a, b, w) = {mw.fmt(b_base)}")
    gain, per = mw.heldout(D)
    print(
        f"held-out gain {gain:.8f} nats/event; "
        + "; ".join(f"{d}: n {n}, {g:.8f}" for d, (n, g) in sorted(per.items()))
    )
    per_enc = {}
    for g in sorted({d["date"] for d in D}):
        Dd = [d for d in D if d["date"] == g]
        per_enc[g] = (len(Dd), mw.fit(Dd, mw.FULL)[0])
        print(
            f"  beta_on on {g} alone {per_enc[g][1]:.8f} (HR {math.exp(per_enc[g][1]):.8f}); events {len(Dd)}"
            f"{'' if len(Dd) >= MIN_EVENTS else ' (not in the rule)'}, O {mw.observed(Dd)}, E_own {mw.e_own(Dd):.8f}"
        )
    scored = [b for n, b in per_enc.values() if n >= MIN_EVENTS]
    print(f"encounters with >= {MIN_EVENTS} events: {len(scored)}, beta_on > 0 on {sum(b > 0 for b in scored)}")
    ev_tag = Counter(d["tag"] for d in D)
    dom = ev_tag.most_common(1)[0][0]
    D_nodom = [d for d in D if d["tag"] != dom]
    b_nodom = mw.fit(D_nodom, mw.FULL)[0]
    print(
        f"dominant listener {dom}: {ev_tag[dom]} of {n_ev} events, "
        f"{sum(d['xe'][0] for d in D if d['tag'] == dom)} of {O} cue events; "
        f"beta_on without it {b_nodom:.8f} (HR {math.exp(b_nodom):.8f}), events {len(D_nodom)}, "
        f"O {mw.observed(D_nodom)}, E_own {mw.e_own(D_nodom):.8f}"
    )
    ci = mw.profile_ci(D, b_full)
    ci_hr = (math.exp(ci[0]), math.exp(ci[1])) if ci else None
    print(f"profile 95% interval for HR: {ci_hr[0]:.8f} to {ci_hr[1]:.8f}" if ci_hr else "profile CI: none")
    se, pw = mw.approx_power(D, b_full)
    print(f"approx SE(beta_on) {se:.8f}; approx power at HR {mw.POWER_HR}: {pw:.8f}")
    Ds = mw.make_design(ivs, ctx, screen="shared")
    b_s = mw.fit(Ds, mw.FULL)
    print(
        f"shared-click screen (gate): O {mw.observed(Ds)}, E_own {mw.e_own(Ds):.8f}, "
        f"beta_on {b_s[0]:.8f} (HR {math.exp(b_s[0]):.8f})"
    )
    bs, Os = mw.run_rotations(ivs, ctx, R, procs)
    Erot = sum(Os) / R
    p_lower = (1 + sum(b <= b_full[0] for b in bs)) / (R + 1)
    p_upper = (1 + sum(b >= b_full[0] for b in bs)) / (R + 1)
    print(
        f"rotations {R}: E_rot {Erot:.8f}, O/E_rot {O / Erot if Erot else float('nan'):.8f}, "
        f"mean beta_r {sum(bs) / R:.8f}, p_upper {p_upper:.6f}, p_lower {p_lower:.6f}"
    )
    v = verdict(mw, n_ev, Eo, b_full[0], p_lower, p_upper, gain, per_enc, b_s[0], ci_hr[1] if ci_hr else None)
    print(
        f"VERDICT: {v}"
        + (" (approximate power < 0.5: underpowered)" if pw < 0.5 and not v.startswith("supported") else "")
    )

    print("-- reported, never in the verdict")
    for name, bins in (("[0, 0.2]", (0,)), ("(0.2, 1]", (1, 2))):
        og = sum(d["lage"] in bins for d in D)
        eg = sum(d["lagm"][g] for d in D for g in bins)
        print(
            f"  lag split, listener start {name} s after the latest onset: O {og}, E_own {eg:.8f}, O/E_own {og / eg if eg else float('nan'):.8f}"
        )
    uniq, gone = distinct(recs)
    reported(mw, rs, f"without {sum(gone.values())} exact duplicate rows", uniq, rs.PRIMARY)
    reported(
        mw,
        rs,
        f"strict identity (width <= {rs.STRICT[0]}, >= {rs.STRICT[1]} own, own within {rs.STRICT[2]} ms)",
        recs,
        rs.STRICT,
    )


# ---------------------------------------------------------------- self-tests


def synth_join(rs, name, mode, seed, first_line, n=160):
    """One recording: other voices (IPIs 3.5-5.0 ms, no listener) at random onsets and a listener at 3.0 ms.
    'join': 80% of listener starts fall 0.1-0.9 s after the next other onset; 'reverse': no listener start
    falls within 1 s after another onset."""
    import random

    rng = random.Random(seed)
    others, t = [], 10.0
    for _ in range(n):
        t += rng.uniform(1.0, 8.0)
        others.append(round(t, 4))
    codas = [rs.synth_coda(0, name, s, (4, 0.15), 3.5 + 1.5 * j / n) for j, s in enumerate(others)]
    t = 10.0
    while t < others[-1]:
        s = t + 1.0 + rng.expovariate(1 / 3.0)
        k = bisect.bisect_right(others, t + 1.0)
        if mode == "join" and k < len(others) and rng.random() < 0.8:
            s = others[k] + rng.uniform(0.1, 0.9)
        if mode == "reverse":
            k = bisect.bisect_right(others, s) - 1
            while k >= 0 and s - others[k] < 1.0:
                s = others[k] + 1.0 + rng.uniform(0.01, 0.5)
                k = bisect.bisect_right(others, s) - 1
        s = round(s, 4)
        codas.append(rs.synth_coda(0, name, s, (5, 0.2), 3.0 + rng.uniform(-0.005, 0.005)))
        t = s + 1.0
    codas.sort(key=lambda c: c["times"][0])
    for k, c in enumerate(codas):
        c["line"] = c["row"] = first_line + k
    return codas


def same_as_t1056(rs, oc, mw, recs):
    rows, tdate, unknown, _ = rs.timelines(oc, recs)
    ref, _, _, _ = rs.silences(oc, rows, tdate, unknown)
    ivs, _, ctx, _ = cases(mw, listener_sheets(rs, recs, rs.PRIMARY))
    mine = sorted((v["tag"], v["line"], v["E"] * oc.U, v["L"] * oc.U, v["event"]) for v in ivs)
    return mine == sorted((v["tag"], v["line"], v["E"], v["L"], v["event"]) for v in ref), ivs, ctx


def self_test(rs, oc, wj, mw):
    wj.self_test()
    if not mw.self_test():
        raise SystemExit("may_wearer_join self-tests failed")
    sc = rs.synth_coda
    # roles: own -> Focal 1, cue -> Focal 0, unknown -> not a row, its first click listed
    cs = [sc(k, "T", 10 * k, (4, 0.2), 3.0) for k in range(1, 9)]
    cs += [sc(20, "T", 5, (3, 0.1), 3.07), sc(21, "T", 6, (3, 0.1), 3.5), sc(22, "T", 7, (3, 0.1), None, False)]
    ((s, u),) = listener_sheets(rs, {"T": cs}, rs.PRIMARY)
    assert sorted((r["line"], r["focal"]) for r in s["rows"]) == [(k, 1.0) for k in range(1, 9)] + [(21, 0.0)], s
    assert u == [F(5), F(7)] and s["date"] == "T", u
    # censoring at an unknown coda start, only for E < s < stop, and identical to T-1056's (its own test case)
    for start, L, event in ((5, "4.4", False), (0.6, "9.4", True), (0.3, "9.4", True), (10, "9.4", True)):
        cs = [sc(1, "T", 0, (4, 0.2), 3.0), sc(2, "T", 10, (4, 0.2), 3.0), sc(3, "T", start, (3, 0.1), 3.07)]
        cs += [sc(4 + k, "T", 20 + k, (4, 0.2), 3.0) for k in range(6)]
        ok, ivs, _ = same_as_t1056(rs, oc, mw, {"T": cs})
        v = ivs[0]
        assert ok and v["E"] == F("0.6") and v["L"] == F(L) and v["event"] is event, (start, v)
        assert (v["stop"] == "unknown coda") is (not event), v
    # two listeners in one recording: one's own codas are the other's cues, and nothing is flagged; 3.0 ms keeps
    # 8 cases (the last censored at the cluster end), 3.5 ms 7 (its last own coda closes the cluster)
    cs = [sc(k, "T", 10 * k, (4, 0.2), 3.0) for k in range(1, 9)]
    cs += [sc(10 + k, "T", 10 * k + 3, (4, 0.2), 3.5) for k in range(1, 9)]
    sheets = listener_sheets(rs, {"T": cs}, rs.PRIMARY)
    ivs, why, _, acc = cases(mw, sheets)
    assert len(sheets) == 2 and why["duplicate flag"] == 0 and acc["flagged_rows"] == 0 and len(ivs) == 15, why
    # exact duplicate rows: later copies go, the first stays
    cs = [sc(1, "T", 0, (4, 0.2), 3.0), sc(2, "T", 0, (4, 0.2), 3.0), sc(3, "T", 0, (4, 0.25), 3.0)]
    out, gone = distinct({"T": cs, "U": cs[:1]})
    assert [c["line"] for c in out["T"]] == [1, 3] and gone == Counter(T=1), gone
    # onset exposure: [10, 11) and [10.5, 11.5) over (9.8, 11.8] cover 1.5 s
    rows = [
        {
            "line": 1,
            "focal": 0,
            "times": [F(10), F("10.1")],
            "first": F(10),
            "last": F("10.1"),
            "unknown": False,
            "screen": "",
        },
        {
            "line": 2,
            "focal": 0,
            "times": [F("10.5"), F("10.6")],
            "first": F("10.5"),
            "last": F("10.6"),
            "unknown": False,
            "screen": "",
        },
    ]
    ctx = {"S": {"sheet": {"rows": rows}, "clusters": [(F(10), F("10.6"), rows)]}}
    hit, tot = exposure(mw, [{"stem": "S", "date": "d", "E": F("9.8"), "L": F(2)}], ctx)
    assert hit["d"] == F("1.5") and tot["d"] == F(2), (hit, tot)
    # planted join and reverse effects through the whole path; cases match T-1056's on both
    for mode in ("join", "reverse"):
        recs, line = {}, 1
        for k in range(6):
            name = f"SYN-{100 + 10 * k}"
            recs[name] = synth_join(rs, name, mode, 1068 + k, line)
            line += len(recs[name])
        ok, ivs, ctx = same_as_t1056(rs, oc, mw, recs)
        assert ok, mode
        D = mw.make_design(ivs, ctx)
        b = mw.fit(D, mw.FULL)[0]
        print(f"  synthetic {mode}: events {len(D)}, O {mw.observed(D)}, E_own {mw.e_own(D):.2f}, beta_on {b:.3f}")
        assert b > 0.5 if mode == "join" else b < -0.5, (mode, b)
    # verdict: the encounter rule counts encounters with >= 10 events only
    good = {"a": (50, 0.3), "b": (40, -0.1), "c": (5, -2.0)}
    assert verdict(mw, 500, 50, 0.5, 0.99, 0.01, 0.1, good, 0.5, 3).startswith("supported")
    bad = {"a": (50, 0.3), "b": (40, -0.1), "c": (12, -2.0)}
    assert verdict(mw, 500, 50, 0.5, 0.99, 0.01, 0.1, bad, 0.5, 3) == "inconclusive"
    assert verdict(mw, 500, 50, 0.5, 0.99, 0.01, 0.1, {"a": (9, 0.3)}, 0.5, 3) == "inconclusive"
    assert verdict(mw, 500, 50, 0.5, 0.99, 0.01, 0.1, good, -0.1, 3) == "inconclusive"
    assert verdict(mw, 500, 50, 0.5, 0.99, 0.01, -0.01, good, 0.5, 3) == "inconclusive"
    assert verdict(mw, 500, 50, 0.5, None, None, 0.1, good, 0.5, 3) == "inconclusive"
    assert verdict(mw, 500, 50, 0.5, 0.94, 0.06, 0.1, good, 0.5, 3) == "inconclusive"
    assert verdict(mw, 500, 50, -0.1, 0.4, 0.6, -0.01, good, -0.1, 1.4) == "failed transfer"
    assert verdict(mw, 500, 50, -0.1, 0.05, 0.95, -0.01, good, -0.1, 2.0) == "failed transfer"
    assert verdict(mw, 500, 50, 0.0, 0.5, 0.5, -0.01, good, 0.0, 1.6) == "inconclusive"
    assert verdict(mw, 99, 50, 0.5, 0.99, 0.01, 0.1, good, 0.5, 3) == "evidence gap"
    assert verdict(mw, 500, 14.9, 0.5, 0.99, 0.01, 0.1, good, 0.5, 3) == "evidence gap"
    print("remote_join self-tests passed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    parser.add_argument("--procs", type=int, default=1)
    args = parser.parse_args()
    rs, oc, wj, mw = modules(args.data_dir)
    if args.test:
        return self_test(rs, oc, wj, mw)
    got = gate(rs, oc, mw, args.data_dir)
    if got is None or args.gate:
        return
    score(rs, mw, *got, mw.ROTATIONS, args.procs)


if __name__ == "__main__":
    main()
