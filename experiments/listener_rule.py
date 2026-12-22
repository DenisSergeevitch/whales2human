"""Usage: python3 -I experiments/listener_rule.py DATA_DIR [--gate | --test]

Does T-1056's pulse-interval listener rule make a shortage, or hide a joining excess, where the caller is known?
Implements listener-rule-plan.md on the 2014-2016 tags (S19A). DATA_DIR holds S19A/ and S01/ (T-465's inputs),
t465/own_cycle.py with own-cycle.sha256, t737/wearer_join.py with wearer-join.sha256 and t1056/remote_shortage.py.
The three modules are checked by SHA-256 and imported unchanged; only T-1056's limits are made exact, because S19A's
intervals are decimals that can tie with them. Requires numpy, scipy, soundfile and xlrd (T-1056's imports).

--gate prints the anchors and the outcome-free counts; no flag prints the gate and then scores; --test runs the
self-tests. Nothing is written.
"""

import argparse
import bisect
import csv
import hashlib
import importlib.util
import math
import statistics
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

MODULES = {
    "own_cycle": ("t465/own_cycle.py", "d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47"),
    "wearer_join": ("t737/wearer_join.py", "072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804"),
    "remote_shortage": ("t1056/remote_shortage.py", "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"),
}
RULE = (F(35, 1000), 8, F(5, 100))  # T-1056's primary rule: listener width, own codas, own window (ms)
GAP, SEP, AGREE, MIN_AGREE = F(4, 100), F(1, 10), F(5, 100), F(6, 10)
SIGNATURE_ROWS = 10  # T-465's near check needs this many wearer intervals on a tag
ANCHORS = {  # published: O, E_own, HR (the plan's table; the last row as #737's replay output records it)
    "A, T-465": (135, "157.54", "0.781"),
    "A', T-465, near removed": (110, "110.97", "0.946"),
    "A, T-737": (262, "135.90", "2.54"),
    "A', T-737, unlike or unknown": (160, "90.5714", "2.1350"),
}
MIN_EVENTS, MIN_E_OWN = 100, 15
# cue: (row B must reach, artefact at or beyond, clean at or beyond, lower limit must exceed)
SHORTAGE = (0.75, 0.61, 0.75, 0.437)
JOINING = (1.50, 1.30, 1.50, 1.114)


def modules(data):
    out = []
    for name, (rel, digest) in MODULES.items():
        path = data / rel
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"SHA-256 mismatch for {rel}")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.append(mod)
    oc, wj, rs = out
    exact = (*RULE, GAP, SEP, AGREE, MIN_AGREE)
    if tuple(map(float, exact)) != (*rs.PRIMARY, rs.GAP, rs.SEP, rs.AGREE, rs.MIN_AGREE):
        raise SystemExit("the exact limits differ from T-1056's")
    rs.GAP, rs.SEP, rs.median = GAP, SEP, statistics.median
    return oc, wj, rs


# ---------------------------------------------------------------- codas, roles and strata


def agreement(strings, ipi):
    """Share of a coda's positive per-click intervals within AGREE of its interval."""
    values = []
    for s in strings:
        try:
            v = F((s or "").strip())
        except ValueError:
            continue
        if 0 < v != 65535:
            values.append(v)
    return F(sum(abs(v - ipi) <= AGREE for v in values), len(values)) if values else F(0)


def load(data, oc, rs):
    """T-465's rows, each wrapped with its interval, reliability and wearer label."""
    hashes = oc.manifest()
    rows = oc.load(data, hashes)
    with oc.checked(data, oc.S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    codas = defaultdict(list)
    for row, r in zip(rows, raw, strict=True):
        ipi = row["ipi"]
        ok = ipi is not None and row["n"] >= rs.MIN_CLICKS
        ok = ok and agreement([r[f"IPI{j}"] for j in range(1, 41)], ipi) >= MIN_AGREE
        codas[row["tag"]].append({"row": row, "ipi": ipi, "reliable": ok, "wearer": row["focal"] == 1})
    return rows, {t: v for t, v in codas.items() if any(c["wearer"] for c in v)}


def stratum(tag, date, codas, role):
    """One listener: its rows (own codas focal 1, cues focal 0), the starts of its unknown codas and role counts."""
    rows, unknown, n = [], [], Counter()
    for c in codas:
        r = role(c)
        n[r, "wearer" if c["wearer"] else "other"] += 1
        if r == "unknown":
            unknown.append(c["row"]["start"])
        else:
            rows.append(dict(c["row"], tag=tag, focal=int(r == "own")))
    return {"tag": tag, "date": date, "rows": rows, "unknown": sorted(unknown), "n": n}


def by_label(rs, centre):
    """Row B: the wearer's codas are own; others are cues or unknown by the remote rule."""

    def role(c):
        if c["wearer"]:
            return "own"
        return "cue" if rs.role(c, centre, RULE[2]) == "cue" else "unknown"

    return role


def by_interval(rs, centre):
    """Rows C and D: the remote rule alone."""
    return lambda c: rs.role(c, centre, RULE[2])


def share(s):
    own = s["n"]["own", "wearer"] + s["n"]["own", "other"]
    return F(s["n"]["own", "wearer"], own)


def strata(oc, rs, codas, tdate):
    out = {k: [] for k in ("B", "C", "D-wearer", "D-pure", "D-all", "B on D's clusters")}
    for tag, group in sorted(codas.items()):
        known = [c["ipi"] for c in group if c["wearer"] and c["reliable"]]
        if len(known) >= RULE[1]:
            centre = statistics.median(known)
            out["B"].append(stratum(tag, tdate[tag], group, by_label(rs, centre)))
            out["C"].append(stratum(tag, tdate[tag], group, by_interval(rs, centre)))
        coda = {c["row"]["line"]: c for c in group}
        for k, (_, _, members) in enumerate(oc.clusters([c["row"] for c in group])):
            unit = [coda[r["line"]] for r in members]
            for centre, _ in rs.listeners(unit, RULE):
                name = f"{tag}/{k} {float(centre):.4f}"
                s = stratum(name, tdate[tag], unit, by_interval(rs, centre))
                out["D-all"].append(s)
                if share(s) >= F(1, 2):
                    out["D-wearer"].append(s)
                    out["B on D's clusters"].append(stratum(name, tdate[tag], unit, by_label(rs, centre)))
                if share(s) >= F(9, 10):
                    out["D-pure"].append(s)
    return out


# ---------------------------------------------------------------- the two parent models


def cut(ivs, unknown):
    """T-1056's censoring: a silence from E to its stop ends at the first unknown start s with E < s < stop."""
    for v in ivs:
        s = unknown[v["tag"]]
        k = bisect.bisect_right(s, v["E"])
        if k < len(s) and s[k] < v["E"] + v["L"]:
            v.update(L=s[k] - v["E"], event=False, target=None)
    return ivs


def shortage(oc, rows, tdate, unknown, flagged):
    """T-465's intervals and design. Returns (intervals, exclusion counts, design, context)."""
    ivs, why, ctx = oc.build(rows, tdate, flagged)
    cut(ivs, unknown)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {
        t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
        for t, c in ctx.items()
    }
    return ivs, why, oc.design(ivs, oc.risk_sets(ivs), oth, own), ctx


def joining(wj, rows, tdate, unknown, flagged, like=None):
    """T-737's intervals and joint design; like(tag, group) gives its pulse-interval split."""
    ivs, why, ctx, _ = wj.build(rows, tdate, flagged)
    cut(ivs, unknown)
    lists = {t: wj.tag_lists(c["group"], flagged, like=like and like(c["group"])) for t, c in ctx.items()}
    return ivs, why, wj.design(ivs, wj.risk_sets(ivs), lists, split=like is not None)


def limits(beta, se):
    return math.exp(beta), math.exp(beta - 1.96 * se), math.exp(beta + 1.96 * se)


# ---------------------------------------------------------------- gate


def anchors(oc, wj, data, rows):
    """The published T-465 and T-737 figures, recomputed; False if one differs."""
    none = defaultdict(list)
    tdate = oc.tag_dates(rows)
    flagged = oc.flag_duplicates(rows, tdate)
    ivs, _, D, ctx = shortage(oc, rows, tdate, none, flagged)
    far = {}
    for tag, c in ctx.items():
        sig = sorted(r["ipi"] for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None)
        sig = statistics.median(sig) if len(sig) >= SIGNATURE_ROWS else None
        far[tag] = sorted(
            r["end"]
            for r in c["group"]
            if r["focal"] == 0 and r["complete"] and (sig is None or r["ipi"] is None or abs(r["ipi"] - sig) > SEP)
        )
    D_far = []
    for (i, risk, e), (date, X, pos) in zip(oc.risk_sets(ivs), D, strict=True):
        times = [ivs[j]["E"] + e for j in risk]
        z = [int(oc.count_in(far[ivs[i]["tag"]], t - oc.CUE, t) > 0) for t in times]
        D_far.append((date, [(k, *x[1:]) for k, x in zip(z, X, strict=True)], pos))

    rows_j = wj.load(data, wj.manifest())
    tdate_j = wj.tag_dates(rows_j)
    flagged_j = wj.flag_duplicates(rows_j, tdate_j)
    _, _, J = joining(wj, rows_j, tdate_j, none, flagged_j)

    def like(group):
        ref = wj.wearer_ipi_ref(group, flagged_j)
        return lambda r: None if ref is None or r["ipi"] is None else abs(r["ipi"] - ref) <= wj.IPI_BAND

    _, _, S = joining(wj, rows_j, tdate_j, none, flagged_j, like)
    got = {
        "A, T-465": (oc.observed(D), oc.e_own(D), oc.fit(D, oc.FULL)[0]),
        "A', T-465, near removed": (oc.observed(D_far), oc.e_own(D_far), oc.fit(D_far, oc.FULL)[0]),
        "A, T-737": (wj.observed(J), wj.e_own(J), wj.fit(J, wj.FULL)[0]),
        "A', T-737, unlike or unknown": (wj.observed(S, 1), wj.e_own(S, 1), wj.fit(S, tuple(range(6)))[1]),
    }
    ok = True
    print("== Anchors: published against recomputed")
    for name, (o, e, hr) in ANCHORS.items():
        O, E, beta = got[name]
        shown = [f"{x:.{len(s.split('.')[1])}f}" for x, s in ((E, e), (math.exp(beta), hr))]
        same = [O, *shown] == [o, e, hr]
        ok = ok and same
        print(
            f"  {name}: O {o}, E_own {e}, HR {hr} | O {O}, E_own {E:.6f}, HR {math.exp(beta):.6f}: {'pass' if same else 'FAIL'}"
        )
    return ok, flagged, flagged_j


def prepared(oc, wj, listeners, flagged, flagged_j):
    rows = [r for s in listeners for r in s["rows"]]
    tdate = {s["tag"]: s["date"] for s in listeners}
    unknown = {s["tag"]: s["unknown"] for s in listeners}
    ivs, why, D, _ = shortage(oc, rows, tdate, unknown, flagged)
    ivs_j, _, J = joining(wj, rows, tdate, unknown, flagged_j)
    return {"ivs": ivs, "why": why, "D": D, "ivs_j": ivs_j, "J": J}


def describe(oc, name, listeners, p):
    n = sum((s["n"] for s in listeners), Counter())
    roles = "; ".join(f"{r} {n[r, 'wearer']} wearer + {n[r, 'other']} other" for r in ("own", "cue", "unknown"))
    print(f"  {name}: listeners {len(listeners)} on {len({s['tag'].split('/')[0] for s in listeners})} tags; {roles}")
    print("    own codas: " + ", ".join(f"{k} {p['why'][k]}" for k in oc.REASONS))
    print(f"    silences and events: T-465 {len(p['ivs'])}, {len(p['D'])}; T-737 {len(p['ivs_j'])}, {len(p['J'])}")


# ---------------------------------------------------------------- scoring


def reading(names, kind, rows, void_below, artefact, clean, lower):
    """The plan's reading for one cue. rows maps B, C and D-wearer to (events, E_own, HR, lower limit)."""
    if rows["B"][2] < void_below:
        return "void: row B does not show the known answer"
    scored = [rows["C"], rows["D-wearer"]]
    if any(n < MIN_EVENTS or e < MIN_E_OWN for n, e, _, _ in scored):
        return "evidence gap"
    if any(hr <= artefact for _, _, hr, _ in scored):
        return names[0]
    if all(hr >= clean and lo > lower for _, _, hr, lo in scored):
        return names[1]
    return f"undetermined ({kind})"


def score(oc, wj, prep):
    ends, onsets = {}, {}
    print("== Scores: T-465's end cue (shortage)")
    for name, p in prep.items():
        beta, lo, hi = oc.jack_w(oc.compress(p["D"]))
        O, E = oc.observed(p["D"]), oc.e_own(p["D"])
        ends[name] = (len(p["D"]), E, math.exp(beta), lo)
        print(
            f"  {name}: events {len(p['D'])}, O {O}, E_own {E:.6f} (O/E_own {O / E:.6f}); beta {beta:.6f}, "
            f"HR {math.exp(beta):.6f} (date jackknife {lo:.6f} to {hi:.6f})"
        )
    print("== Scores: T-737's onset cue (joining)")
    for name, p in prep.items():
        beta = wj.fit(p["J"], wj.FULL)
        hr, lo, hi = limits(beta[0], wj.jackknife(p["J"])[0])
        O, E = wj.observed(p["J"]), wj.e_own(p["J"])
        onsets[name] = (len(p["J"]), E, hr, lo)
        print(
            f"  {name}: events {len(p['J'])}, O {O}, E_own {E:.6f} (O/E_own {O / E:.6f}); beta {beta[0]:.6f}, "
            f"HR {hr:.6f} (date jackknife {lo:.6f} to {hi:.6f}); end cue in the same fit {math.exp(beta[1]):.6f}"
        )
    names = ("the rule can make it", "the rule does not make it")
    print(f"READING, shortage: {reading(names, 'shortage', ends, *SHORTAGE)}")
    names = ("the rule hides it", "the rule keeps it")
    print(f"READING, joining: {reading(names, 'joining', onsets, *JOINING)}")


def run(data, gate_only):
    oc, wj, rs = modules(data)
    rows, codas = load(data, oc, rs)
    print(
        f"inputs: S19A, S01 and the three modules match their SHA-256; codas {len(rows)}, tags with wearer labels {len(codas)}"
    )
    ok, flagged, flagged_j = anchors(oc, wj, data, rows)
    if not ok:
        print("GATE: failed instrument")
        return
    listeners = strata(oc, rs, codas, oc.tag_dates(rows))
    prep = {k: prepared(oc, wj, v, flagged, flagged_j) for k, v in listeners.items()}
    print("== Rows (counts only)")
    for name, v in listeners.items():
        describe(oc, name, v, prep[name])
    print("GATE: pass")
    if not gate_only:
        score(oc, wj, prep)


# ---------------------------------------------------------------- self-tests


def self_test(data):
    oc, _, rs = modules(data)

    def coda(ipi, reliable=True):
        return {"ipi": F(ipi), "reliable": reliable, "wearer": False}

    centre = F("2.838")
    roles = [rs.role(coda(x), centre, RULE[2]) for x in ("2.888", "2.8881", "2.9379", "2.938", "2.738")]
    assert roles == ["own", "unknown", "unknown", "cue", "cue"], roles
    assert rs.role(coda("2.838", reliable=False), centre, RULE[2]) == "unknown"
    # a gap of exactly 0.04 ms keeps one voice, and two voices 0.10 ms apart are both listeners
    one = [coda(F("2.500") + F(4, 100) * k) for k in range(2) for _ in range(4)]
    assert len(rs.voices([c["ipi"] for c in one])) == 1
    two = [coda(x) for x in ("2.500", "2.600") for _ in range(8)]
    assert [float(c) for c, _ in rs.listeners(two, RULE)] == [2.5, 2.6]
    assert agreement(["2.50", "2.55", "2.56", "65535", "", "0"], F("2.50")) == F(2, 3)

    ivs = [{"tag": "t", "E": E, "L": 10, "event": True, "target": 1} for E in (0, 100, 200)]
    cut(ivs, {"t": [0, 104, 210]})  # at E and at the stop: no cut; inside: cut
    assert [(v["L"], v["event"]) for v in ivs] == [(10, True), (4, False), (10, True)]

    ok = (200, 20.0)
    r = dict(B=(*ok, 0.9, 0.7), C=(*ok, 0.9, 0.7), **{"D-wearer": (*ok, 0.8, 0.5)})
    names = ("can", "does not")
    assert reading(names, "x", r, *SHORTAGE) == "does not"
    assert reading(names, "x", dict(r, C=(*ok, 0.61, 0.4)), *SHORTAGE) == "can"
    assert reading(names, "x", dict(r, C=(*ok, 0.70, 0.5)), *SHORTAGE).startswith("undetermined")
    assert reading(names, "x", dict(r, C=(*ok, 0.80, 0.43)), *SHORTAGE).startswith("undetermined")
    assert reading(names, "x", dict(r, C=(99, 20.0, 0.5, 0.4)), *SHORTAGE) == "evidence gap"
    assert reading(names, "x", dict(r, B=(*ok, 0.7, 0.5)), *SHORTAGE).startswith("void")

    # A world that ignores other whales: read correctly the cue does nothing; with a quarter of the listener's own
    # codas misread as another whale's, the same codas give a shortage.
    import random

    rng = random.Random(20261222)
    codas, t, line = [], 0, 0
    for _ in range(1200):
        t += round((2.5 + rng.expovariate(0.6)) * oc.U)
        codas.append((t, True))
    codas += [(rng.randrange(t), False) for _ in range(500)]
    hr = []
    for misread in (0, F(1, 4)):
        rng = random.Random(7)
        rows = []
        for line, (start, mine) in enumerate(sorted(codas), 1):
            own = mine and rng.random() >= misread
            rows.append(oc.make_row(line, "s", 3, ["0.2", "0.2"], start, int(own), "2030-01-01"))
        _, _, D, _ = shortage(oc, rows, {"s": "2030-01-01"}, defaultdict(list), set())
        hr.append(math.exp(oc.fit(D, oc.FULL)[0]))
    print(f"synthetic listener that ignores others: HR {hr[0]:.3f}; with a quarter of its codas misread {hr[1]:.3f}")
    assert 0.85 < hr[0] < 1.18 and hr[1] < 0.75
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = ap.parse_args()
    self_test(args.data) if args.test else run(args.data, args.gate)


if __name__ == "__main__":
    main()
