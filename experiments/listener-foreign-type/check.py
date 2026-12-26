#!/usr/bin/env python3
"""Independent recount of the foreign-type take-up study, written from plan.md only.

Primary score and placebo P1.  Standard library only.

Readings chosen where plan.md is silent (also printed at run time):
 A1 Rows with empty `guy_coda_type` or empty/non-numeric TsTo/Duration are dropped from the pools
    (they cannot be cues, decoys or history). A row with missing Focal stays in the REC order
    so that it can block a cue (rule 2: missing Focal => abstain).
 A2 Check order for a target: cue found? -> cue is wearer -> cue Focal missing -> cue overlaps
    -> gap > 10 s -> cue type missing -> history < 2 codas. First failing check is the counted reason.
 A3 History H = the last 5 wearer codas with a non-missing type starting strictly before t.
 A4 "Starting before" is strict (<). Ties in TsTo keep file order.
 A5 Decoys: non-wearer (Focal==0) codas with start < c.start and start >= t.start-60.
 A6 Wearer ID 9999 and 0 = unknown, never links tags. Tags linked by shared date or shared
    known wearer IDN (any Focal==1 row of the tag). Groups built over all tags with a wearer coda.
 A7 Echo screen (S1): drop a target if nClicks equal and all 40 ICI columns differ by <= 0.002 s
    (empty ICI treated as 0).  Condition 4 = p < 0.05 after the screen (and M > E), with
    N informative recomputed after dropping.
 A8 P1 response r = first Focal==0 coda (typed) with start > t.end and start <= t.end+10 and
    type not in H (coda that is wearer or in H is skipped, not blocking).  P1 candidates
    S = {type(r)} u D, D = Focal==0 typed codas with start > r.start, start <= t.end+60,
    type not in H, type != type(r), distinct.  x = 1 if type(r)==type(t).  Same null.
    P1 is run over all targets scored in the primary with a foreign cue (informative or not).
 A9 Leave-top-group-out: remove the group with the largest M-E (over groups with informative targets).
 A10 Dates keyed on the tag's rows' Date column; a tag with several dates keeps each row's own date.
"""
import argparse
import csv
import sys
from collections import defaultdict

MONTHS = {"מרץ": "03", "מאי": "05"}
ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--out", required=True)
args = ap.parse_args()
OUT = open(args.out, "w")


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


def fnum(x):
    try:
        v = float(x)
        return v
    except (TypeError, ValueError):
        return None


def parse_date(s):
    s = (s or "").strip()
    parts = s.split("-")
    if len(parts) != 3:
        return None
    d, m, y = parts
    m = MONTHS.get(m, m)
    try:
        return "%04d-%02d-%02d" % (int(y), int(m), int(d))
    except ValueError:
        return "UNPARSED:" + s


rows = []
with open(args.data, newline="", encoding="utf-8") as f:
    rd = csv.DictReader(f)
    for i, r in enumerate(rd):
        ts = fnum(r["TsTo"])
        du = fnum(r["Duration"])
        fo = fnum(r["Focal"])
        typ = (r["guy_coda_type"] or "").strip()
        idn = r["IDN"].strip()
        try:
            idn = str(int(float(idn)))
        except ValueError:
            idn = ""
        ici = []
        for k in range(1, 41):
            v = fnum(r.get("ICI%d" % k))
            ici.append(0.0 if v is None else v)
        rows.append(dict(i=i, tag=r["Tag"], rec=r["REC"], ts=ts, du=du, typ=typ, focal=fo,
                         idn=idn, date=parse_date(r["Date"]), nc=r["nClicks"].strip(), ici=ici))

bad_dates = sorted({r["date"] for r in rows if r["date"] is None or str(r["date"]).startswith("UNPARSED")}, key=str)
P("rows", len(rows), "unparsed/missing dates:", bad_dates)
usable = [r for r in rows if r["ts"] is not None and r["du"] is not None]
P("rows with usable TsTo+Duration", len(usable))
for r in usable:
    r["end"] = r["ts"] + r["du"]

byrec = defaultdict(list)
for r in usable:
    byrec[r["rec"]].append(r)
for k in byrec:
    byrec[k].sort(key=lambda r: r["ts"])  # stable
recs_multi_tag = sum(1 for k, v in byrec.items() if len({r["tag"] for r in v}) > 1)
P("RECs", len(byrec), "RECs spanning >1 tag:", recs_multi_tag)

# ---- union-find over tags (shared date or known wearer IDN)
parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb


first_by_date = {}
first_by_idn = {}
for r in rows:
    if r["focal"] == 1.0:
        t = r["tag"]
        find(t)
        if r["date"]:
            if r["date"] in first_by_date:
                union(t, first_by_date[r["date"]])
            else:
                first_by_date[r["date"]] = t
        if r["idn"] not in ("", "0", "9999"):
            if r["idn"] in first_by_idn:
                union(t, first_by_idn[r["idn"]])
            else:
                first_by_idn[r["idn"]] = t

# ---- Poisson-binomial
def pb_tail(ps, m_obs):
    dist = [1.0]
    for p in ps:
        nd = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            nd[k] += v * (1 - p)
            nd[k + 1] += v * p
        dist = nd
    m = int(round(m_obs))
    return sum(dist[m:])


# ---- primary
cnt = defaultdict(int)
targets = []  # dicts with t, c, S, x
for rec, lst in byrec.items():
    for idx, t in enumerate(lst):
        if t["focal"] != 1.0:
            continue
        cnt["wearer_codas"] += 1
        if not t["typ"]:
            cnt["abstain_target_type_missing"] += 1
            continue
        # latest start strictly before t's start
        j = idx - 1
        while j >= 0 and not (lst[j]["ts"] < t["ts"]):
            j -= 1
        if j < 0:
            cnt["abstain_no_earlier_coda"] += 1
            continue
        c = lst[j]
        if c["focal"] is None:
            cnt["abstain_cue_focal_missing"] += 1
            continue
        if c["focal"] == 1.0:
            cnt["abstain_cue_is_wearer"] += 1
            continue
        if c["end"] > t["ts"]:
            cnt["abstain_cue_overlaps_target"] += 1
            continue
        if t["ts"] - c["end"] > 10:
            cnt["abstain_cue_gap_gt_10s"] += 1
            continue
        if not c["typ"]:
            cnt["abstain_cue_type_missing"] += 1
            continue
        hist = [r for r in lst[:idx] if r["focal"] == 1.0 and r["ts"] < t["ts"] and r["typ"]][-5:]
        if len(hist) < 2:
            cnt["abstain_history_lt2"] += 1
            continue
        H = {r["typ"] for r in hist}
        if c["typ"] in H:
            cnt["non_foreign_cue"] += 1
            continue
        cnt["foreign_cue_scored"] += 1
        D = {r["typ"] for r in lst if r["focal"] == 0.0 and r["typ"] and r["ts"] < c["ts"]
             and r["ts"] >= t["ts"] - 60 and r["typ"] not in H and r["typ"] != c["typ"]}
        S = {c["typ"]} | D
        targets.append(dict(t=t, c=c, H=H, S=S, lst=lst, idx=idx))
        if len(S) == 1:
            cnt["uninformative"] += 1


def echo(c, t):
    if c["nc"] != t["nc"]:
        return False
    return all(abs(a - b) <= 0.002 for a, b in zip(c["ici"], t["ici"]))


def score(items, label, keyfn_cue=lambda it: it["c"]["typ"]):
    inf = [it for it in items if len(it["S"]) >= 2]
    ps, ms = [], 0
    bydate = defaultdict(lambda: [0, 0.0, 0])
    bygrp = defaultdict(lambda: [0, 0.0, 0])
    for it in inf:
        t = it["t"]
        p = (1.0 / len(it["S"])) if t["typ"] in it["S"] else 0.0
        x = 1 if t["typ"] == it["lead_type"] else 0
        ps.append(p)
        ms += x
        for d, key in ((bydate, t["date"]), (bygrp, find(t["tag"]))):
            d[key][0] += x
            d[key][1] += p
            d[key][2] += 1
    E = sum(ps)
    pval = pb_tail(ps, ms) if inf else float("nan")
    P("[%s] N informative %d, dates %d, M %d, E %.3f, M-E %.3f, p(one-sided exact) %.4f"
      % (label, len(inf), len(bydate), ms, E, ms - E, pval))
    P("[%s] per date (date: M E N):" % label)
    for d in sorted(bydate, key=str):
        P("   %s  M=%d E=%.3f N=%d" % (d, bydate[d][0], bydate[d][1], bydate[d][2]))
    P("[%s] per connected group (members: M-E, M, E, N):" % label)
    members = defaultdict(set)
    for it in inf:
        members[find(it["t"]["tag"])].add(it["t"]["tag"])
    gdiff = {}
    for g in bygrp:
        gdiff[g] = bygrp[g][0] - bygrp[g][1]
        P("   {%s}  M-E=%.3f M=%d E=%.3f N=%d" % (",".join(sorted(members[g])), gdiff[g],
                                                   bygrp[g][0], bygrp[g][1], bygrp[g][2]))
    loo = None
    if gdiff:
        top = max(gdiff, key=lambda g: gdiff[g])
        loo = (ms - E) - gdiff[top]
        P("[%s] top group {%s} M-E=%.3f; M-E without it = %.3f" % (label, ",".join(sorted(members[top])), gdiff[top], loo))
    return dict(N=len(inf), ndates=len(bydate), M=ms, E=E, p=pval, loo=loo)


for it in targets:
    it["lead_type"] = it["c"]["typ"]

P("")
P("=== STAGE COUNTS (primary) ===")
for k in ["wearer_codas", "abstain_target_type_missing", "abstain_no_earlier_coda", "abstain_cue_focal_missing",
          "abstain_cue_is_wearer", "abstain_cue_overlaps_target", "abstain_cue_gap_gt_10s",
          "abstain_cue_type_missing", "abstain_history_lt2", "non_foreign_cue", "foreign_cue_scored",
          "uninformative"]:
    P("  %-32s %d" % (k, cnt[k]))
P("  %-32s %d" % ("informative", sum(1 for it in targets if len(it["S"]) >= 2)))
P("")
P("=== PRIMARY ===")
prim = score(targets, "primary")

kept = [it for it in targets if not echo(it["c"], it["t"])]
P("echo screen (S1) dropped %d of %d scored targets" % (len(targets) - len(kept), len(targets)))
echo_res = score(kept, "primary+echo")

# ---- P1 placebo
P("")
P("=== P1 PLACEBO ===")
p1 = []
pc = defaultdict(int)
for it in targets:
    t, lst, H = it["t"], it["lst"], it["H"]
    r = None
    for q in lst[it["idx"] + 1:]:
        if q["ts"] > t["end"] + 10:
            break
        if q["ts"] > t["end"] and q["focal"] == 0.0 and q["typ"] and q["typ"] not in H:
            r = q
            break
    if r is None:
        pc["no_response"] += 1
        continue
    pc["response_found"] += 1
    D = {q["typ"] for q in lst if q["focal"] == 0.0 and q["typ"] and q["ts"] > r["ts"]
         and q["ts"] <= t["end"] + 60 and q["typ"] not in H and q["typ"] != r["typ"]}
    S = {r["typ"]} | D
    if len(S) == 1:
        pc["uninformative"] += 1
    p1.append(dict(t=t, c=r, S=S, lead_type=r["typ"]))
# x for P1: response type == wearer target type (type(r)==type(t)); same as lead_type==t type
P("  targets entering P1 (primary scored foreign-cue):", len(targets))
for k in ("no_response", "response_found", "uninformative"):
    P("  %-20s %d" % (k, pc[k]))
p1res = score(p1, "P1")

# ---- verdict
P("")
P("=== VERDICT ===")
c1 = prim["N"] >= 20 and prim["ndates"] >= 3
c2 = c1 and prim["M"] > prim["E"] and prim["p"] < 0.05
c3 = prim["loo"] is not None and prim["loo"] > 0
c4 = echo_res["N"] > 0 and echo_res["M"] > echo_res["E"] and echo_res["p"] < 0.05
P("  cond1 (>=20 informative, >=3 dates):", c1)
P("  cond2 (M>E and p<0.05):", c2)
P("  cond3 (M-E>0 after dropping top group):", c3)
P("  cond4 (cond 2 after echo screen):", c4)
if not c1:
    P("FOUND: NOT PASSED (evidence gap)")
elif c2 and c3 and c4:
    P("FOUND: PASS")
else:
    P("FOUND: NOT PASSED")
OUT.close()
