"""Usage: python3 -I experiments/listener_rule_addendum.py DATA_DIR [--gate | --marks | --remote-table]

Post hoc addendum of T-1081 (listener-rule-addendum.md): are the listener rule's "another whale's" codas really the
listener's own? On the tags the annotators' labels answer. On the remote recordings a label-free stand-in does: a cue is
"in another voice" if its interval lies near another listener's centre in the same recording, else "scattered". Imports
listener_rule.py unchanged. DATA_DIR is as described there, plus Remote/ (the 33 S62R worksheets and WAVs).

--gate prints the anchors and the counts only. --marks runs the separate check of codas missing on a partner's tag.
--remote-table prints the measured remote codas as the table listener_rule_check.py --addendum reads. No flag prints the
gate and then scores. Nothing is written.
"""

import argparse
import bisect
import csv
import importlib.util
import math
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_rule as lr

MIN_E_OWN = 8
VOICE, SCATTERED = "in another voice", "scattered"
OTHER, SAME = "another label", "the listener's own label"
# (events or None, O, E_own, HR) as recorded: #1056, #1068 and listener-rule-checks.md (D-other)
ANCHORS = {
    ("R0", "end"): (20, "33.03", "0.437"),
    ("R0", "onset"): (26, "25.425056", "1.114375"),
    ("T0", "end"): (36, "50.982360", "0.569745"),
    ("T0", "onset"): (71, "53.764990", "1.706093"),
}
PAIRS = (("sw119a", "sw119b"), ("sw090a", "sw090b"), ("sw091a", "sw091b"), ("sw133a", "sw133b"))
SAME_GAP, FOUND, EDGE, AFTER = 0.001, 0.05, 30.0, 2.0  # seconds: gap match, start match, annotated-time margin, cue


# ---------------------------------------------------------------- listeners


def add_labels(data, oc, codas):
    """Put S19A's Whale number on every coda."""
    with (data / oc.S19A).open(encoding="utf-8-sig", newline="") as f:
        label = {line: r["Whale"] for line, r in enumerate(csv.DictReader(f), 2)}
    for group in codas.values():
        for c in group:
            c["label"] = label[c["row"]["line"]]


def label_of(own):
    """The commonest Whale number among a listener's own codas, ties to the lower number."""
    n = Counter(c["label"] for c in own)
    return min(n, key=lambda k: (-n[k], int(k)))


def kind_of(c, centre, centres, near):
    return VOICE if any(abs(c["ipi"] - o) <= near for o in centres if o != centre) else SCATTERED


def listener(rows, name, date, unit, role, kinds=None):
    """lr.stratum with the class of each cue on its row."""
    s = lr.stratum(name, date, unit, role)
    for r in s["rows"]:
        r["kind"] = kinds.get(r["line"]) if kinds else None
    rows.append(s)


def tag_rows(oc, rs, codas, tdate):
    """T0 with its cue classes by label and by the stand-in, T1 and T2, for listeners that are mostly not the wearer."""
    out = {k: [] for k in ("T0 by label", "T0 by stand-in", "T1", "T2")}
    n, near = Counter(), lr.RULE[2]
    for tag, group in sorted(codas.items()):
        coda = {c["row"]["line"]: c for c in group}
        for k, (_, _, members) in enumerate(oc.clusters([c["row"] for c in group])):
            unit = [coda[r["line"]] for r in members]
            centres = [c for c, _ in rs.listeners(unit, lr.RULE)]
            for centre in centres:
                rule = lr.by_interval(rs, centre)
                own = [c for c in unit if rule(c) == "own"]
                if 2 * sum(c["wearer"] for c in own) >= len(own):
                    continue
                mine = label_of(own)
                cues = [c for c in unit if rule(c) == "cue"]
                by_label = {c["row"]["line"]: SAME if c["label"] == mine else OTHER for c in cues}
                stand_in = {c["row"]["line"]: kind_of(c, centre, centres, near) for c in cues}
                n.update((stand_in[c["row"]["line"]], by_label[c["row"]["line"]]) for c in cues)
                n.update(["wearer" for c in cues if c["wearer"]])

                def labelled(c, mine=mine, rule=rule):
                    if c["label"] == mine:
                        return "own"
                    return "cue" if rule(c) == "cue" else "unknown"

                def voices_only(c, rule=rule, stand_in=stand_in):
                    r = rule(c)
                    return "unknown" if r == "cue" and stand_in[c["row"]["line"]] == SCATTERED else r

                name = f"{tag}/{k} {float(centre):.4f}"
                listener(out["T0 by label"], name, tdate[tag], unit, rule, by_label)
                listener(out["T0 by stand-in"], name, tdate[tag], unit, rule, stand_in)
                listener(out["T1"], name, tdate[tag], unit, labelled)
                listener(out["T2"], name, tdate[tag], unit, voices_only)
    return out, n


def remote_rows(oc, rs, data):
    """R0 with its cue classes by the stand-in, and R2, on #1056's listeners. rs keeps T-1056's own float limits."""
    out, n = {"R0": [], "R2": []}, Counter()
    recs = rs.load(data)
    for name in sorted(recs):
        date = rs.encounter(name)
        unit = [dict(c, row=rs.make(oc, c, name, 0, date), wearer=False) for c in recs[name]]
        centres = [c for c, _ in rs.listeners(unit, rs.PRIMARY)]
        for centre in centres:

            def rule(c, centre=centre):
                return rs.role(c, centre, rs.PRIMARY[2])

            stand_in = {c["line"]: kind_of(c, centre, centres, rs.PRIMARY[2]) for c in unit if rule(c) == "cue"}
            n.update(stand_in.values())

            def voices_only(c, rule=rule, stand_in=stand_in):
                r = rule(c)
                return "unknown" if r == "cue" and stand_in[c["line"]] == SCATTERED else r

            listener(out["R0"], f"{name} {centre:.3f}", date, unit, rule, stand_in)
            listener(out["R2"], f"{name} {centre:.3f}", date, unit, voices_only)
        n["recordings with two or more listeners"] += len(centres) > 1
    return out, n


# ---------------------------------------------------------------- fits


def jackknife(fit, D, k):
    """Betas of the first k terms with delete-one-date (or encounter) SEs; for k = 2 also beta 1 minus beta 2."""

    def terms(rows):
        b = fit(rows)[:k]
        return [*b, b[0] - b[1]] if k == 2 else list(b)

    keys = sorted({d[0] for d in D})
    full, left = terms(D), [terms([d for d in D if d[0] != key]) for key in keys]
    out = []
    for j, b in enumerate(full):
        mean = sum(x[j] for x in left) / len(keys)
        se = math.sqrt((len(keys) - 1) / len(keys) * sum((x[j] - mean) ** 2 for x in left))
        out.append((b, se))
    return out


def end_fit(oc, listeners, flagged, classes=None):
    """T-465's end cue, whole or split by class. Returns events and per class (O, E_own, beta, SE)."""
    rows = [r for s in listeners for r in s["rows"]]
    tdate = {s["tag"]: s["date"] for s in listeners}
    ivs, _, D, ctx = lr.shortage(oc, rows, tdate, {s["tag"]: s["unknown"] for s in listeners}, flagged)
    if classes:
        ends = {
            (t, k): sorted(r["end"] for r in c["group"] if r["focal"] == 0 and r["complete"] and r["kind"] == k)
            for t, c in ctx.items()
            for k in classes
        }
        split = []
        for (i, risk, e), (date, X, pos) in zip(oc.risk_sets(ivs), D, strict=True):
            t = ivs[i]["tag"]
            at = [ivs[j]["E"] + e for j in risk]
            z = [[int(oc.count_in(ends[t, k], x - oc.CUE, x) > 0) for k in classes] for x in at]
            split.append((date, [(*a, *x[1:]) for a, x in zip(z, X, strict=True)], pos))
        D = split
    n = len(classes) if classes else 1
    O = [sum(X[pos][j] for _, X, pos in D) for j in range(n)]
    E = [sum(sum(x[j] for x in X) / len(X) for _, X, _ in D) for j in range(n)]
    return len(D), O, E, jackknife(lambda d: oc.fit(d, tuple(range(n + 2))), D, n)


def onset_fit(wj, listeners, flagged, classes=None):
    """T-737's joint model, its onset cue whole or split by class (its own split form)."""
    rows = [r for s in listeners for r in s["rows"]]
    tdate = {s["tag"]: s["date"] for s in listeners}
    like = (lambda group: lambda r: r["kind"] == classes[0]) if classes else None
    _, _, D = lr.joining(wj, rows, tdate, {s["tag"]: s["unknown"] for s in listeners}, flagged, like)
    n = 2 if classes else 1
    O, E = [wj.observed(D, j) for j in range(n)], [wj.e_own(D, j) for j in range(n)]
    return len(D), O, E, jackknife(lambda d: wj.fit(d, tuple(range(n + 4))), D, n)


def show(name, result, classes=None):
    """Print one fit; returns {class: (E_own, HR, lower, upper)}."""
    n, O, E, betas = result
    out = {}
    print(f"  {name}: events {n}")
    for k, o, e, (b, se) in zip(classes or ("cue",), O, E, betas):
        out[k] = (e, *lr.limits(b, se))
        print(
            f"    {k}: O {o}, E_own {e:.6f} (O/E_own {o / e:.6f}); beta {b:.6f}, HR {out[k][1]:.6f} "
            f"({out[k][2]:.6f} to {out[k][3]:.6f})"
        )
    if classes:
        b, se = betas[2]
        z = b / se
        ratio = lr.limits(b, se)
        print(
            f"    HR ratio, {classes[0]} against {classes[1]}: {ratio[0]:.6f} ({ratio[1]:.6f} to {ratio[2]:.6f}); "
            f"z {z:.3f}, two-sided p {math.erfc(abs(z) / math.sqrt(2)):.4f}"
        )
    return out


# ---------------------------------------------------------------- readings


def readings(t1, own_label, remote_end, remote_onset):
    few = "too few cases"
    if min(t1[0], own_label[0]) < MIN_E_OWN:
        one = few
    elif t1[1] >= 0.80 and own_label[1] <= 0.50:
        one = "misread callers make the deeper shortage"
    else:
        one = "misread callers do not make it" if t1[1] <= 0.70 else "undetermined"
    voice, scattered = remote_end[VOICE], remote_end[SCATTERED]
    if voice[0] < MIN_E_OWN:
        two = few
    elif voice[1] <= 0.61:
        two = "it holds after another identified voice"
    elif scattered[0] < MIN_E_OWN:
        two = few
    elif scattered[1] <= 0.50 and voice[1] >= 0.80:
        two = "it sits in cues that may be the listener's own codas"
    else:
        two = "undetermined"
    e, hr, lo, hi = remote_onset[VOICE]
    if e < MIN_E_OWN:
        three = few
    elif hr >= 1.50 and lo > 1:
        three = "an excess appears after another identified voice"
    else:
        three = "no excess" if hi < 1.50 else "undetermined"
    return one, two, three


def remote_module(data):
    """T-1056's scorer with its own float limits, for the remote recordings (lr.modules makes them exact)."""
    spec = importlib.util.spec_from_file_location("remote_shortage_floats", data / lr.MODULES["remote_shortage"][0])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def remote_table(data):
    lr.modules(data)  # checks the SHA-256 values
    print("recording\trow\treliable\tipi_ms\tclick_times_s")
    for name, codas in sorted(remote_module(data).load(data).items()):
        for c in codas:
            ipi = "" if c["ipi"] is None else repr(float(c["ipi"]))
            print(name, c["row"], int(c["reliable"]), ipi, " ".join(map(str, c["times"])), sep="\t")


def run(data, gate_only):
    oc, wj, rs = lr.modules(data)
    rs_remote = remote_module(data)
    rows, codas = lr.load(data, oc, rs)
    add_labels(data, oc, codas)
    tdate = oc.tag_dates(rows)
    flags = {"end": oc.flag_duplicates(rows, tdate), "onset": wj.flag_duplicates(rows, tdate)}
    tags, n = tag_rows(oc, rs, codas, tdate)
    remote, m = remote_rows(oc, rs_remote, data)
    listeners = {**tags, **remote}
    fit = {"end": lambda k, c=None: end_fit(oc, listeners[k], flags["end"] if k[0] == "T" else set(), c)}
    fit["onset"] = lambda k, c=None: onset_fit(wj, listeners[k], flags["onset"] if k[0] == "T" else set(), c)

    print(f"tags, listeners mostly not the wearer: {len(tags['T1'])}; cues that are the wearer's: {n['wearer']}")
    for kind in (VOICE, SCATTERED):
        a, b = n[kind, SAME], n[kind, OTHER]
        print(f"  cues {kind}: {a + b}, of which {a} carry the listener's own label ({a / (a + b):.3f})")
    print(
        f"remote recordings, listeners {len(remote['R0'])}: cues {VOICE} {m[VOICE]}, {SCATTERED} {m[SCATTERED]}; "
        f"recordings with two or more listeners {m['recordings with two or more listeners']}"
    )
    print("== Anchors: recorded against recomputed")
    whole, ok = {}, True
    for (row, cue), (o, e, hr) in ANCHORS.items():
        whole[row, cue] = result = fit[cue]("T0 by label" if row == "T0" else row)
        shown = [f"{x:.{len(s.split('.')[1])}f}" for x, s in ((result[2][0], e), (math.exp(result[3][0][0]), hr))]
        same = [result[1][0], *shown] == [o, e, hr]
        ok = ok and same
        print(f"  {row}, {cue} cue: O {o}, E_own {e}, HR {hr}: {'pass' if same else f'FAIL {result[1][0]} {shown}'}")
    if not ok:
        print("GATE: failed instrument")
        return
    print("GATE: pass")
    if gate_only:
        return

    print("== Tags, listeners that are mostly not the wearer (date jackknife)")
    got = {}
    for cue, title in (("end", "after a cue ends (shortage)"), ("onset", "after a cue begins (joining)")):
        print(f"-- {title}")
        show("T0, the rule", whole["T0", cue])
        got["T1", cue] = show("T1, callers from the labels", fit[cue]("T1"))["cue"]
        show("T2, cues in another voice only", fit[cue]("T2"))
        got["label", cue] = show("T0 split by label", fit[cue]("T0 by label", (OTHER, SAME)), (OTHER, SAME))
        show("T0 split by the stand-in", fit[cue]("T0 by stand-in", (VOICE, SCATTERED)), (VOICE, SCATTERED))
    print("== Remote recordings (encounter jackknife)")
    for cue, title in (("end", "after a cue ends (shortage)"), ("onset", "after a cue begins (joining)")):
        print(f"-- {title}")
        show("R0, the rule", whole["R0", cue])
        show("R2, cues in another voice only", fit[cue]("R2"))
        got["R0", cue] = show("R0 split by the stand-in", fit[cue]("R0", (VOICE, SCATTERED)), (VOICE, SCATTERED))
    one, two, three = readings(got["T1", "end"], got["label", "end"][SAME], got["R0", "end"], got["R0", "onset"])
    print(f"READING 1, tags, shortage: {one}")
    print(f"READING 2, remote, shortage: {two}")
    print(f"READING 3, remote, joining: {three}")


# ---------------------------------------------------------------- codas missing on a partner's tag


def clock(oc, a, b):
    """(offset, drift, matches) of tag b's clock against tag a's, from codas with the same clicks and gaps."""
    pairs = [
        (float(F(x["start"], oc.U)), float(F(y["start"] - x["start"], oc.U)))
        for x in a
        for y in b
        if x["n"] == y["n"] >= 4
        and x["complete"]
        and y["complete"]
        and all(abs(p - q) < SAME_GAP * oc.U for p, q in zip(x["gaps"], y["gaps"], strict=True))
    ]
    n = Counter(round(o) for _, o in pairs)
    best = max(n, key=lambda k: n[k - 1] + n[k] + n[k + 1])
    pairs = [(t, o) for t, o in pairs if abs(o - best) <= 1.5]
    slopes = [(o2 - o1) / (t2 - t1) for i, (t1, o1) in enumerate(pairs) for t2, o2 in pairs[i + 1 :] if t2 - t1 > 60]
    drift = statistics.median(slopes)
    return statistics.median(o - drift * t for t, o in pairs), drift, len(pairs)


def marks(data):
    oc, _, _ = lr.modules(data)
    by_tag = defaultdict(list)
    for r in oc.load(data, oc.manifest()):
        by_tag[r["tag"]].append(r)
    total = Counter()
    for a, b in PAIRS:
        offset, drift, matched = clock(oc, by_tag[a], by_tag[b])
        print(f"{a}/{b}: {matched} codas with the same gaps; clock offset {offset:.3f} s, drift {drift * 1e6:.1f} ppm")
        for x, y in ((a, b), (b, a)):
            there = sorted((float(F(r["start"], oc.U)), float(F(r["last"], oc.U)), r["focal"]) for r in by_tag[y])
            starts = [s for s, _, _ in there]
            on = [(float(F(s, oc.U)) - EDGE, float(F(e, oc.U)) + EDGE) for s, e, _ in oc.clusters(by_tag[y])]
            n = Counter()
            for r in by_tag[x]:
                t = float(F(r["start"], oc.U))
                p = t + offset + drift * t if x == a else (t - offset) / (1 + drift)
                if not any(lo <= p <= hi for lo, hi in on):
                    continue
                k = bisect.bisect_left(starts, p)
                near = min((j for j in (k - 1, k) if 0 <= j < len(starts)), key=lambda j: abs(starts[j] - p))
                found = abs(starts[near] - p) <= FOUND
                close = any(s <= p <= e + AFTER for j, (s, e, _) in enumerate(there) if not (found and j == near))
                who = {1: "wearer", 0: "non-wearer", None: "unlabelled"}[r["focal"]]
                n[who, close, found] += 1
                n[who, close, "partner's wearer"] += found and there[near][2] == 1
            total += n
            for who in ("wearer", "non-wearer", "unlabelled"):
                got = sum(n[who, c, True] for c in (True, False))
                if got or n[who, True, False] or n[who, False, False]:
                    lost = n[who, True, False] + n[who, False, False]
                    print(f"  {who} codas of {x} while {y} is annotated: {got + lost}, found on {y} {got}")
    print("all pairs: found on the partner's tag, by whether another coda was running there or had ended within 2 s")
    for who in ("wearer", "non-wearer"):
        for close, name in ((True, "close to another coda"), (False, "not close")):
            f, m = total[who, close, True], total[who, close, False]
            k = total[who, close, "partner's wearer"]
            print(f"  {who}, {name}: {f} of {f + m} ({f / (f + m):.3f}); {k} of them are the partner's own wearer's")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--marks", action="store_true")
    mode.add_argument("--remote-table", action="store_true")
    args = ap.parse_args()
    if args.remote_table:
        remote_table(args.data)
    elif args.marks:
        marks(args.data)
    else:
        run(args.data, args.gate)


if __name__ == "__main__":
    main()
