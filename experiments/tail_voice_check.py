#!/usr/bin/env python3
"""Independent recount of the closing-gap voice check (population A and the voice assay).

Written from the frozen plan (tail-voice-plan.md) and its operational definitions
without reading tail_voice.py. Standard library, exact decimal arithmetic on the
file's strings, run with `python3 -I`. See tail-voice-plan.md and the T03 page
theories/current/closing-voice.md.

Usage: python3 -I experiments/tail_voice_check.py <dswp-2014-2016-retagged-maor-2025.csv>
"""
import collections
import csv
import hashlib
import io
import math
import sys
from decimal import Decimal, ROUND_HALF_EVEN
from statistics import median, pstdev

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

# tag = REC characters 3-6; development / transfer / spent dates
DEV_TAGS = {
    "106a": "2014-04-16", "106b": "2014-04-16",
    "114a": "2014-04-24", "114b": "2014-04-24",
    "119a": "2014-04-29", "119b": "2014-04-29",
    "061b": "2015-03-02",
    "078a": "2015-03-19", "078b": "2015-03-19", "078c": "2015-03-19",
    "085a": "2015-03-26",
    "090a": "2015-03-31", "090b": "2015-03-31",
}
TRANSFER_TAGS = {"103a": "2016-04-12"}
SPENT_PREFIX = {"091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10",
                "115": "2016-04-24", "133": "2016-05-12", "134": "2016-05-13"}


def classify(tag):
    if tag in DEV_TAGS:
        return "dev", DEV_TAGS[tag]
    if tag in TRANSFER_TAGS:
        return "transfer", TRANSFER_TAGS[tag]
    if tag[:3] in SPENT_PREFIX:
        return "spent", SPENT_PREFIX[tag[:3]]
    return "unknown", "unknown"


# ---------------------------------------------------------------- numbers
# Two numeric back ends run the same code: exact decimals (primary) and binary
# floats (cross-check, to see whether any decision sits on a float boundary).
class Backend:
    def __init__(self, mode):
        self.mode = mode
        self.N = Decimal if mode == "dec" else float

    def r7(self, x):
        if self.mode == "dec":
            return x.quantize(Decimal("0.0000001"), rounding=ROUND_HALF_EVEN)
        return round(x, 7)

    def pstdev(self, xs):
        if self.mode == "dec":
            mu = sum(xs) / len(xs)
            return (sum((x - mu) ** 2 for x in xs) / len(xs)).sqrt()
        return pstdev(xs)

    def f(self, x, nd=4):
        return format(x, "." + str(nd) + "f")


# ---------------------------------------------------------------- input
def read_rows(path):
    with open(path, "rb") as fh:
        data = fh.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        sys.exit("sha256 mismatch: " + digest)
    rdr = csv.reader(io.StringIO(data.decode("utf-8")))
    header = next(rdr)
    col = {h: i for i, h in enumerate(header)}
    rows = []
    for idx, r in enumerate(rdr):
        assert rdr.line_num == idx + 2, "multi-line record at record %d" % idx
        n = int(r[col["nClicks"]])
        rows.append({
            "line": idx + 2,                       # header = line 1
            "rec": r[col["REC"]],
            "tag": r[col["REC"]][2:6],             # characters 3-6
            "col_tag": r[col["Tag"]],
            "focal_raw": r[col["Focal"]],
            "whale": r[col["Whale"]],
            "name": r[col["Name"]],
            "cid": r[col["codaNUM2018"]],
            "n": n,
            "ici": [r[col["ICI%d" % i]] for i in range(1, 41)],
            "ipi": [r[col["IPI%d" % i]] for i in range(1, 41)],
            "tsto": r[col["TsTo"]],
        })
    return rows


# ---------------------------------------------------------------- population A
def opening(q, B, tol23):
    """closing.py `opening` on the first eight gaps."""
    N = B.N
    if any(g < N("0.015") - N("1e-8") for g in q):
        return False
    if max(q[0], q[1]) > N("0.23") + tol23:
        return False
    k2 = 1 if q[1] > q[0] else 0
    if q[k2] >= N("0.1") - N("1e-10"):
        pace = median(q[k2 + 1:k2 + 7])
    else:
        pace = median(q[0:6])
    return N("0.030") <= pace <= N("0.060")


def population_a(rows, B, notes):
    N = B.N
    flow = collections.Counter()
    flow_by_class = collections.defaultdict(collections.Counter)
    events = []
    for r in rows:
        cls, date = classify(r["tag"])
        r["cls"], r["date"] = cls, date
        r["focal"] = (r["focal_raw"] == "1.0")
        kind = "focal" if r["focal_raw"] == "1.0" else "nonfocal" if r["focal_raw"] == "0.0" else "blank"
        r["group"] = "transfer" if cls == "transfer" else "%s-%s" % (cls, kind)
        flow["codas"] += 1
        flow_by_class[cls]["codas"] += 1
        n = r["n"]
        if n < 9:
            step = "fewer than 9 clicks"
        elif n > 40:
            step = "more than 40 clicks"
        else:
            gaps = [N(s) for s in r["ici"][:n - 1]]          # ICI1..ICI(n-1), raw
            q = gaps[:8]
            ok_raw = opening(q, B, N("1e-7"))
            ok_rnd = opening([B.r7(g) for g in q], B, N("1e-10"))
            notes["raw-vs-rounded"] += (ok_raw != ok_rnd)
            if not (ok_raw and ok_rnd):
                step = "opening not eligible"
            else:
                k = None
                for i in range(7, n - 1):                   # 0-based gap index
                    if gaps[i] >= N("0.100"):
                        k = i + 1
                        break
                k_rnd = None
                for i in range(7, n - 1):
                    if B.r7(gaps[i]) >= N("0.100"):
                        k_rnd = i + 1
                        break
                if k != k_rnd:
                    notes["trigger raw!=rounded"].append((r["line"], k, k_rnd))
                if k is None:
                    step = "no closing gap"
                else:
                    step = "selected"
                    events.append({"r": r, "n": n, "k": k, "m": n - k, "gaps": gaps,
                                   "ipi": [N(s) if s != "" else None for s in r["ipi"][:n]]})
        flow[step] += 1
        flow_by_class[cls][step] += 1
    return flow, flow_by_class, events


def same_coda(a, b, N):
    if a["r"]["date"] != b["r"]["date"] or a["r"]["tag"] == b["r"]["tag"] or a["n"] != b["n"]:
        return None
    worst = max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"]))
    return worst <= N("0.002"), worst


def one_view_per_coda(events, N, notes):
    """Union-find over cross-tag views; keep focal, else first in file order."""
    parent = list(range(len(events)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    by_date = collections.defaultdict(list)
    for i, e in enumerate(events):
        by_date[e["r"]["date"]].append(i)
    for idxs in by_date.values():
        for a in range(len(idxs)):
            for b in range(a + 1, len(idxs)):
                res = same_coda(events[idxs[a]], events[idxs[b]], N)
                if res is None:
                    continue
                same, worst = res
                if N("0.0019") <= worst <= N("0.0021"):
                    notes["dup-near-2ms"].append((events[idxs[a]]["r"]["line"], events[idxs[b]]["r"]["line"], worst))
                if same:
                    parent[find(idxs[a])] = find(idxs[b])
    comps = collections.defaultdict(list)
    for i in range(len(events)):
        comps[find(i)].append(i)
    kept, dropped, multi = [], [], 0
    for members in comps.values():
        members.sort(key=lambda i: events[i]["r"]["line"])
        if len(members) > 1:
            multi += 1
            if not all(same_coda(events[x], events[y], N)[0] for x in members for y in members if x < y):
                notes["dup-chained"] += 1
            if sum(events[i]["r"]["focal"] for i in members) > 1:
                notes["dup-two-focal"] += 1
        focal = [i for i in members if events[i]["r"]["focal"]]
        keep = focal[0] if focal else members[0]
        kept.append(keep)
        dropped.extend(i for i in members if i != keep)
    kept.sort(key=lambda i: events[i]["r"]["line"])
    return kept, sorted(dropped, key=lambda i: events[i]["r"]["line"]), multi


# ---------------------------------------------------------------- voice assay
def assay(e, B):
    N = B.N
    ipi, n, k = e["ipi"], e["n"], e["k"]
    bad = [j + 1 for j in range(n) if ipi[j] is None or not (0 < ipi[j] < N(20))]
    if bad:
        return "ipi-not-in-(0,20)", bad
    reg = ipi[:k]
    med = median(reg)
    out = [j + 1 for j, x in enumerate(reg) if abs(x - med) > N("0.15") * med]
    if out:
        return "regular-click-outside-15pct", out
    sd = B.pstdev(reg)
    lim = N("0.10") if e["r"]["focal"] else N("0.05")
    if sd > lim:
        return "sd-regular-above-limit", sd
    m = n - k
    mp = min(m, 3)
    core, last, tail = ipi[:k - mp], ipi[k - mp:k], ipi[k:n]
    mc, ml, mt = median(core), median(last), median(tail)
    d1, d0 = abs(mt - mc), abs(ml - mc)
    T = max(N("0.10"), 3 * max(sd, N("0.02")))
    return None, {"sd": sd, "mc": mc, "ml": ml, "mt": mt, "d0": d0, "d1": d1, "T": T, "mp": mp,
                  "far": d1 > T, "far0": d0 > T, "plaus": abs(mt / med - 1) <= N("0.25")}  # regular median, as the plan states


def binom_two_sided(up, down):
    n = up + down
    if n == 0:
        return 1.0
    lo = min(up, down)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(lo + 1)) / 2 ** n)


def partner_self(e, inf, rows):
    """Plan, last bullet of the voice assay. Interpretation (mine): 'another role' = different Whale label in the
    same REC; a coda's click times = TsTo plus its gaps; a coda's 'median IPI' = median of its IPIs in (0, 20)."""
    N = Decimal
    r = e["r"]
    t_tail = N(r["tsto"]) + sum(e["gaps"][:e["k"]])          # first tail click = click k+1
    partner, selfm = [], []
    for o in rows:
        if o["rec"] != r["rec"] or o["line"] == r["line"]:
            continue
        ipis = [N(s) for s in o["ipi"][:min(o["n"], 40)] if s != "" and 0 < N(s) < 20]
        if not ipis:
            continue
        near = abs(median(ipis) - inf["mt"]) <= N("0.05")
        if not near:
            continue
        if o["whale"] == r["whale"]:
            selfm.append(o["line"])
        else:
            t = N(o["tsto"])
            times = [t]
            for s in o["ici"][:min(o["n"] - 1, 40)]:
                t += N(s)
                times.append(t)
            if any(abs(x - t_tail) <= N("0.5") for x in times):
                partner.append(o["line"])
    return t_tail, partner, selfm


def pct(a, b):
    return "n/a (0 events)" if b == 0 else "%d/%d = %.1f%%" % (a, b, 100.0 * a / b)


# ---------------------------------------------------------------- whole run
def run(rows, B, notes):
    flow, flow_by_class, events = population_a(rows, B, notes)
    kept, dropped, multi = one_view_per_coda(events, B.N, notes)
    res = []                                   # one record per kept event
    for i in kept:
        e = events[i]
        reason, info = assay(e, B)
        res.append({"e": e, "reason": reason, "info": info})
    return {"flow": flow, "flow_by_class": flow_by_class, "events": events, "kept": kept,
            "dropped": dropped, "multi": multi, "res": res}


GROUPS = ["dev-focal", "dev-nonfocal", "spent-focal", "spent-nonfocal", "spent-blank", "transfer"]


def group_stats(run_):
    g = collections.OrderedDict((name, {"valid": [], "reasons": collections.Counter(), "dates": collections.Counter()})
                                for name in GROUPS)
    for rec in run_["res"]:
        name = rec["e"]["r"]["group"]
        g[name]["events"] = g.get(name, {}).get("events", 0) + 1
        if rec["reason"]:
            g[name]["reasons"][rec["reason"]] += 1
        else:
            g[name]["valid"].append(rec)
            g[name]["dates"][rec["e"]["r"]["date"]] += 1
    return g


def main():
    path = sys.argv[1]
    rows = read_rows(path)
    out = []

    def say(s=""):
        out.append(s)
        print(s)

    say("tail-voice recount (independent, stdlib, python3 -I); primary arithmetic = exact decimal on the file's strings")
    say("input sha256 ok: " + SHA256)
    say("codas read: %d  (REC[3:6] != Tag column without 'sw': %d; tags not in any date list: %d)"
        % (len(rows), sum(r["tag"] != r["col_tag"][2:] for r in rows), sum(classify(r["tag"])[0] == "unknown" for r in rows)))
    say()

    notes = {"raw-vs-rounded": 0, "trigger raw!=rounded": [], "dup-near-2ms": [], "dup-chained": 0, "dup-two-focal": 0}
    B = Backend("dec")
    R = run(rows, B, notes)

    say("FLOW all codas")
    for step in ["codas", "fewer than 9 clicks", "more than 40 clicks", "opening not eligible", "no closing gap", "selected"]:
        say("  %-24s %5d" % (step, R["flow"][step]))
    for cls in ["dev", "spent", "transfer"]:
        say("FLOW %s dates" % cls)
        for step in ["codas", "fewer than 9 clicks", "more than 40 clicks", "opening not eligible", "no closing gap", "selected"]:
            say("  %-24s %5d" % (step, R["flow_by_class"][cls][step]))
    say()

    drp = collections.Counter(R["events"][i]["r"]["group"] for i in R["dropped"])
    say("DUPLICATE VIEWS (same date, different tags, equal n, every gap within 2 ms; keep focal, else first in file order)")
    say("  cross-tag groups with more than one view: %d" % R["multi"])
    say("  triggered events: %d | kept views: %d | dropped duplicate views: %d (%s)"
        % (len(R["events"]), len(R["kept"]), len(R["dropped"]),
           ", ".join("%s=%d" % (n, drp[n]) for n in GROUPS)))
    keptset = set(R["kept"])
    seen = set()
    for i in R["kept"] + R["dropped"]:
        e = R["events"][i]
        if e["r"]["line"] in seen:
            continue
        mates = [j for j in R["kept"] + R["dropped"]
                 if j != i and (same_coda(e, R["events"][j], B.N) or (False, None))[0]]
        if mates:
            seen.add(e["r"]["line"])
            seen.update(R["events"][j]["r"]["line"] for j in mates)
            for j in [i] + mates:
                x = R["events"][j]
                say("    group: line %d %s Focal=%s n=%d k=%d m=%d -> %s"
                    % (x["r"]["line"], x["r"]["rec"], x["r"]["focal_raw"] or "blank", x["n"], x["k"], x["m"],
                       "kept" if j in keptset else "dropped"))
    say()

    G = group_stats(R)
    say("GROUP SUMMARY (far = d1 > T; far-plausible = far and |median tail / regular median - 1| <= 0.25; placebo far = d0 > T)")
    for name in GROUPS:
        st = G[name]
        valid = st["valid"]
        far = sum(v["info"]["far"] for v in valid)
        fp = sum(v["info"]["far"] and v["info"]["plaus"] for v in valid)
        p0 = sum(v["info"]["far0"] for v in valid)
        up = sum(v["info"]["d1"] > v["info"]["d0"] for v in valid)
        dn = sum(v["info"]["d1"] < v["info"]["d0"] for v in valid)
        reasons = ", ".join("%s=%d" % (k, st["reasons"][k]) for k in
                            ["ipi-not-in-(0,20)", "regular-click-outside-15pct", "sd-regular-above-limit"])
        say("GROUP %s" % name)
        say("  events=%d valid=%d excluded: %s" % (st.get("events", 0), len(valid), reasons))
        say("  valid per date: %s" % (", ".join("%s=%d" % kv for kv in sorted(st["dates"].items())) if valid else "none"))
        say("  far=%d far-plausible=%d placebo-far=%d | paired up=%d down=%d ties=%d p=%s"
            % (far, fp, p0, up, dn, len(valid) - up - dn, repr(binom_two_sided(up, dn))))
        say("  far-plausible share: %s | placebo flag rate: %s" % (pct(fp, len(valid)), pct(p0, len(valid))))
    spent_valid = G["spent-focal"]["valid"] + G["spent-nonfocal"]["valid"]
    spent_fp = sum(v["info"]["far"] and v["info"]["plaus"] for v in spent_valid)
    say("  spent focal+nonfocal pooled: valid=%d far-plausible=%d share=%s"
        % (len(spent_valid), spent_fp, pct(spent_fp, len(spent_valid))))
    say()

    # decision checks (plan section "Decision")
    df = G["dev-focal"]["valid"]
    dnf = G["dev-nonfocal"]["valid"]

    def share(valid):
        return None if not valid else sum(v["info"]["far"] and v["info"]["plaus"] for v in valid) / len(valid)

    s_df, s_dnf, s_sp = share(df), share(dnf), share(spent_valid)
    p_df = binom_two_sided(sum(v["info"]["d1"] > v["info"]["d0"] for v in df),
                           sum(v["info"]["d1"] < v["info"]["d0"] for v in df))
    plac = None if not df else sum(v["info"]["far0"] for v in df) / len(df)

    def pc(s):
        return "n/a (0 events)" if s is None else "%.1f%%" % (100 * s)

    floor_ok = len(df) >= 30
    supported = (floor_ok and s_df is not None and s_df >= 0.20 and plac <= 0.05 and p_df <= 0.05
                 and s_dnf is not None and s_dnf >= 0.10 and s_sp is not None and s_sp >= 0.10)
    refuted = (s_df is not None and s_df <= 0.10 and p_df > 0.05 and s_dnf is not None and s_dnf <= 0.10)
    if not floor_ok or (s_df is not None and 0.10 < s_df < 0.20):
        verdict = "inconclusive"
    elif supported:
        verdict = "partner reading supported"
    elif refuted:
        verdict = "partner reading refuted"
    else:
        verdict = "no rule satisfied (neither supported nor refuted nor inconclusive by the letter of the plan)"
    say("DECISION CHECKS (plan section Decision; shares and p recomputed from the lines above)")
    say("  valid dev-focal events: %d (support floor 30: %s)" % (len(df), "met" if floor_ok else "NOT met"))
    say("  dev-focal far-plausible share: %s | dev-nonfocal: %s | spent pooled: %s" % (pc(s_df), pc(s_dnf), pc(s_sp)))
    say("  dev-focal placebo flag rate: %s | dev-focal paired p: %s" % (pc(plac), repr(p_df)))
    say("  verdict under the plan's rules: " + verdict)
    say()

    say("PARTNER / SELF MATCH for far-plausible valid tails (plan, last bullet of the voice assay; interpretation mine, see script)")
    anyfp = False
    for name in GROUPS:
        for v in G[name]["valid"]:
            if v["info"]["far"] and v["info"]["plaus"]:
                anyfp = True
                t_tail, partner, selfm = partner_self(v["e"], v["info"], rows)
                say("  line %d %s group=%s Whale=%s Name=%s: tail first click at %.4f s, tail median %s ms -> partner matches (lines) %s; self matches (lines) %s"
                    % (v["e"]["r"]["line"], v["e"]["r"]["rec"], name, v["e"]["r"]["whale"], v["e"]["r"]["name"],
                       float(t_tail), B.f(v["info"]["mt"]), partner or "none", selfm or "none"))
    if not anyfp:
        say("  no far-plausible valid tails in any group")
    say()

    say("VALID EVENTS (group date REC line codaNUM2018 focal/other n k m sd-regular median-core median-tail d0 d1 T far plausible)")
    for name in GROUPS:
        for v in G[name]["valid"]:
            e, inf = v["e"], v["info"]
            fr = e["r"]["focal_raw"]
            say("  %s %s %s %d %s %s %d %d %d %s %s %s %s %s %s %d %d"
                % (name, e["r"]["date"], e["r"]["rec"], e["r"]["line"], e["r"]["cid"],
                   "focal" if fr == "1.0" else ("other" if fr == "0.0" else "other(blank)"),
                   e["n"], e["k"], e["m"], B.f(inf["sd"]), B.f(inf["mc"]), B.f(inf["mt"]),
                   B.f(inf["d0"]), B.f(inf["d1"]), B.f(inf["T"]), inf["far"], inf["plaus"]))
    say()
    say("VALID EVENTS COMPACT (REC line n k m d1 far)")
    for name in GROUPS:
        for v in G[name]["valid"]:
            e, inf = v["e"], v["info"]
            say("  %s %d %d %d %d %s %d" % (e["r"]["rec"], e["r"]["line"], e["n"], e["k"], e["m"], B.f(inf["d1"]), inf["far"]))
    say()

    # ---- float cross-check and boundary diagnostics
    notes_f = {"raw-vs-rounded": 0, "trigger raw!=rounded": [], "dup-near-2ms": [], "dup-chained": 0, "dup-two-focal": 0}
    Rf = run(rows, Backend("flt"), notes_f)

    def signature(run_):
        return (dict(run_["flow"]), run_["kept"], run_["dropped"],
                {r["e"]["r"]["line"]: (r["reason"], None if r["reason"] else
                  (r["info"]["far"], r["info"]["far0"], r["info"]["plaus"])) for r in run_["res"]})

    say("NUMERIC CROSS-CHECK: same pipeline with binary floats instead of exact decimals")
    sd, sf = signature(R), signature(Rf)
    same = sd == sf
    say("  flow, kept/dropped views, validity, far / placebo / plausible flags identical: %s" % same)
    if not same:
        for a, b in zip(sd, sf):
            if a != b and not isinstance(a, dict):
                say("    decimal: %r" % (a,))
                say("    float:   %r" % (b,))
        for line in sd[3]:
            if sd[3][line] != sf[3][line]:
                rd = next(r for r in R["res"] if r["e"]["r"]["line"] == line)
                rf = next(r for r in Rf["res"] if r["e"]["r"]["line"] == line)

                def vals(r):
                    if r["reason"]:
                        return r["reason"]
                    i = r["info"]
                    return "median core=%r median tail=%r d0=%r d1=%r T=%r far=%r far0=%r" % (
                        i["mc"], i["mt"], i["d0"], i["d1"], i["T"], i["far"], i["far0"])

                say("    line %d %s (%s) differs:" % (line, rd["e"]["r"]["rec"], rd["e"]["r"]["group"]))
                say("      decimal: " + vals(rd))
                say("      float:   " + vals(rf))
    say()

    say("BOUNDARY DIAGNOSTICS (exact decimals)")
    say("  opening check raw vs rounded-to-7-decimals disagree: %d codas" % notes["raw-vs-rounded"])
    say("  trigger index differs between raw and rounded gaps: %s" % (notes["trigger raw!=rounded"] or "none"))
    say("  duplicate pairs with max gap difference in [1.9, 2.1] ms: %s" % (notes["dup-near-2ms"] or "none"))
    say("  duplicate groups not all-pairs-matching (chained): %d; groups with two focal views: %d"
        % (notes["dup-chained"], notes["dup-two-focal"]))
    near = []
    for r in rows:
        n = r["n"]
        if n < 9 or n > 40:
            continue
        g = [Decimal(s) for s in r["ici"][:n - 1]]
        q = g[:8]
        msgs = []
        for j, x in enumerate(q):
            if abs(x - Decimal("0.015")) <= Decimal("1e-6"):
                msgs.append("gap%d=%s near 15ms" % (j + 1, x))
        for j in (0, 1):
            if abs(q[j] - Decimal("0.23")) <= Decimal("1e-6"):
                msgs.append("gap%d=%s near 230ms" % (j + 1, q[j]))
        k2 = 1 if q[1] > q[0] else 0
        pace = median(q[k2 + 1:k2 + 7]) if q[k2] >= Decimal("0.1") - Decimal("1e-10") else median(q[0:6])
        if abs(pace - Decimal("0.030")) <= Decimal("1e-6") or abs(pace - Decimal("0.060")) <= Decimal("1e-6"):
            msgs.append("pace=%s near 30/60ms" % pace)
        if abs(q[k2] - Decimal("0.1")) <= Decimal("1e-6"):
            msgs.append("gap%d=%s near 100ms (pace selector)" % (k2 + 1, q[k2]))
        for i in range(7, n - 1):
            if abs(g[i] - Decimal("0.1")) <= Decimal("1e-6"):
                msgs.append("gap%d=%s near 100ms trigger" % (i + 1, g[i]))
        if msgs:
            near.append("line %d %s: %s" % (r["line"], r["rec"], "; ".join(msgs)))
    say("  codas (9..40 clicks) with a first-eight-gap, pace or trigger gap within 1e-6 s of a threshold: %d" % len(near))
    for s in near:
        say("    " + s)
    zero = [e["r"]["line"] for e in R["events"] if any(x == 0 for x in e["gaps"])]
    say("  selected events with a 0.0 gap inside the coda: %s" % (zero or "none"))
    trig_lines = set(e["r"]["line"] for e in R["events"])
    twins = []
    for e in R["events"]:
        for o in rows:
            if (o["line"] not in trig_lines and o["date"] == e["r"]["date"] and o["tag"] != e["r"]["tag"] and o["n"] == e["n"]
                    and all(abs(x - Decimal(y)) <= Decimal("0.002") for x, y in zip(e["gaps"], o["ici"][:e["n"] - 1]))):
                twins.append((e["r"]["line"], o["line"]))
    say("  triggered events with a cross-tag twin (equal n, gaps within 2 ms) that did NOT trigger on its own tag: %s"
        % (twins or "none"))
    nb = []
    for rec in R["res"]:
        if rec["reason"]:
            continue
        e, inf = rec["e"], rec["info"]
        reg = e["ipi"][:e["k"]]
        med = median(reg)
        lim = Decimal("0.10") if e["r"]["focal"] else Decimal("0.05")
        msgs = []
        if abs(inf["sd"] - lim) <= Decimal("1e-4"):
            msgs.append("sd near limit")
        if any(abs(abs(x - med) - Decimal("0.15") * med) <= Decimal("1e-6") for x in reg):
            msgs.append("regular click near 15%")
        for key in ("d0", "d1"):
            if abs(inf[key] - inf["T"]) <= Decimal("1e-4"):
                msgs.append("%s near T" % key)
        if abs(abs(inf["mt"] / inf["mc"] - 1) - Decimal("0.25")) <= Decimal("1e-4"):
            msgs.append("ratio near 25%")
        if msgs:
            nb.append("line %d %s: %s" % (e["r"]["line"], e["r"]["rec"], "; ".join(msgs)))
    say("  valid events with sd / 15%% / d0 / d1 / ratio within 1e-4 of a threshold: %d" % len(nb))
    for s in nb:
        say("    " + s)
    say("  excluded events (reason, first offending click):")
    for rec in R["res"]:
        if rec["reason"]:
            say("    line %d %s group=%s n=%d k=%d m=%d Focal=%s: %s %s"
                % (rec["e"]["r"]["line"], rec["e"]["r"]["rec"], rec["e"]["r"]["group"], rec["e"]["n"], rec["e"]["k"],
                   rec["e"]["m"], rec["e"]["r"]["focal_raw"] or "blank", rec["reason"], rec["info"]))
    say()
    return out


if __name__ == "__main__":
    main()
