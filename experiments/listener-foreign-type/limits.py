"""POST HOC, added 26 December 2026 after the score and two reviews. Not part of plan.md and changes no verdict.

Usage: python3 -I limits.py --data PATH/TO/dswp-2014-2016-retagged-maor-2025.csv --out limits.txt
1. Input faults: tag off the whale, codas credited to two wearers (the rules of heard-type-audit, #2709).
2. Which take-up rates the counts exclude, for several assumptions on how long a decision lasts.
3. Power of the frozen rule under the same assumptions. Power is not a limit.
4. Other labels, another null, another decoy window. 5. Cases shared with T-1443.
Standard library only.
"""
import argparse
import collections
import csv
import hashlib
import importlib.util
import itertools
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEP = HERE.parent / "behaviour-labels" / "deployments.csv"
DEP_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
SEED = 20261227
NPOWER = 2000


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = module("foreign_score", HERE / "score.py")
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.append(s)


def same(a, b):
    return a["n"] == b["n"] and all(abs(x - y) <= .002 for x, y in zip(a["icis"], b["icis"]))


def cases(rows, key="type", window_from="target"):
    """The frozen selection of score.py, keeping the coda rows. key: label column. window_from: decoy window anchor."""
    byrec = collections.defaultdict(list)
    for r in rows:
        byrec[r["rec"]].append(r)
    out = []
    for lst in byrec.values():
        lst.sort(key=lambda r: (r["t0"], r["t1"]))
        for i, t in enumerate(lst):
            if t["focal"] != 1 or not t[key] or i == 0:
                continue
            cue = lst[i - 1]
            hist = [r for r in lst[:i] if r["focal"] == 1 and r[key]][-S.HIST_K:]
            if cue["focal"] != 0 or not cue[key] or cue["t1"] > t["t0"] or t["t0"] - cue["t1"] > S.CUE_MAX:
                continue
            H = {r[key] for r in hist}
            if len(hist) < S.HIST_MIN or cue[key] in H:
                continue
            start = (t if window_from == "target" else cue)["t0"] - S.DECOY_WIN
            pool = [r[key] for r in lst[:i - 1] if r["focal"] == 0 and r[key] and start <= r["t0"] < cue["t0"]
                    and r[key] not in H] + [cue[key]]
            cand = set(pool)
            out.append(dict(t=t, cue=cue, hist=hist, size=len(cand), info=len(cand) > 1, x=int(t[key] == cue[key]),
                            inS=t[key] in cand, new=t[key] not in H, p=1 / len(cand) if t[key] in cand else 0.0,
                            pw=pool.count(t[key]) / len(pool), echo=same(t, cue)))
    return out


def rule(inf, grp):
    """Conditions 1 to 4 of plan.md."""
    def tail(rr):
        return S.pbinom_tail([r["p"] for r in rr], sum(r["x"] for r in rr))

    def over(rr):
        return sum(r["x"] - r["p"] for r in rr)
    by = collections.defaultdict(list)
    for r in inf:
        by[grp[r["t"]["tag"]]].append(r)
    clean = [r for r in inf if not r["echo"]]
    top = max(over(rr) for rr in by.values())
    return (len(inf) >= 20 and len({r["t"]["date"] for r in inf}) >= 3, over(inf) > 0 and tail(inf) < .05,
            over(inf) - top > 0, over(clean) > 0 and tail(clean) < .05)


def row(label, cs, grp):
    inf = [r for r in cs if r["info"]]
    M, E = sum(r["x"] for r in inf), sum(r["p"] for r in inf)
    new = [r for r in cs if r["new"]]
    say(f"{label}: foreign cues {len(cs)}, taken up {sum(r['x'] for r in cs)}; wearer moved to a type outside its last "
        f"five {len(new)} (informative {sum(r['info'] for r in new)}), stayed {len(cs) - len(new)}; informative N={len(inf)} on {len({r['t']['date'] for r in inf})} dates, "
        f"M={M}, E={E:.3f}, p={S.pbinom_tail([r['p'] for r in inf], M):.4f}, type in the set {sum(r['inS'] for r in inf)}; "
        f"conditions {rule(inf, grp)}; FOUND: {'PASS' if all(rule(inf, grp)) else 'NOT PASSED'}")


def lower_tail(sizes, k, q):
    """P(copied cases <= k) when each unit copies all its cases with chance q. Exact. Uncopied cases count as no take-up."""
    dist = [1.0] + [0.0] * k
    for n in sizes:
        dist = [dist[j] * (1 - q) + (dist[j - n] * q if j >= n else 0.0) for j in range(k + 1)]
    return sum(dist)


def limit(sizes, k):
    """Largest rate not excluded at one-sided 5%."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lower_tail(sizes, k, mid) > .05 else (lo, mid)
    return hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    raw = pathlib.Path(a.data).read_bytes()
    if hashlib.sha256(raw).hexdigest() != S.SHA or hashlib.sha256(DEP.read_bytes()).hexdigest() != DEP_SHA:
        sys.exit("input checksum mismatch")
    say("POST HOC, added 26 December 2026 after the score and two reviews. The frozen score is in results.txt.")
    rows = S.load(a.data)
    for r, src in zip(rows, csv.DictReader(raw.decode("utf-8").splitlines())):
        r["tree"] = src["decision_tree_coda_type"].strip() or None
    grp = S.groups(rows)
    cs = cases(rows)

    say("\n1. INPUT FAULTS")
    worn = {}
    for d in csv.DictReader(DEP.read_text().splitlines()):
        yy, tag = d["tag"][2:].split("_")
        worn["20" + yy, "sw" + tag] = float(d["on_whale_s"]), float(d["off_whale_s"])

    def off(r):
        on, end = worn[r["date"][:4], r["tag"]]
        return r["t0"] < on or r["t1"] > end

    def two(r):
        return any(w["focal"] == 1 and w["tag"] != r["tag"] and w["date"] == r["date"] and same(r, w) for w in rows)
    for r in cs:
        r["off"] = off(r["t"]) or off(r["cue"]) or any(map(off, r["hist"]))
        r["two"] = two(r["t"])
        r["faulty"] = r["off"] or r["two"] or any(map(two, r["hist"])) or any(
            w["focal"] == 1 and w["tag"] == r["cue"]["tag"] and w["date"] == r["cue"]["date"]
            and abs(w["t0"] - r["cue"]["t0"]) <= 2 and same(w, r["cue"]) for w in rows)
    for name in ("off", "two"):
        say({"off": "target, cue or history outside the time the tag was on the whale:",
             "two": "target also credited to the wearer of another tag that day (same count, every gap within 2 ms):"}[name],
            sum(r[name] for r in cs))
        for r in cs:
            if r[name]:
                say(f"  {r['t']['date']} {r['t']['tag']} t={r['t']['t0']:.2f} informative={r['info']} "
                    f"taken up={r['x']} new type={r['new']}")
    targets = [r["t"] for r in cs]
    for i, u in enumerate(targets):
        for v in targets[i + 1:]:
            if u["tag"] != v["tag"] and u["date"] == v["date"] and same(u, v):
                say(f"  one event is two targets: {u['tag']} t={u['t0']:.2f} and {v['tag']} t={v['t0']:.2f}")
    row("as scored", cs, grp)
    row("without tag-off cases", [r for r in cs if not r["off"]], grp)
    row("without tag-off cases and targets credited twice", [r for r in cs if not (r["off"] or r["two"])], grp)
    kept = [r for r in cs if not r["faulty"]]
    row("also without a history coda credited twice or a cue that copies a wearer row", kept, grp)

    units = {"case": lambda r: id(r), "excerpt (REC)": lambda r: r["t"]["rec"], "tag": lambda r: r["t"]["tag"],
             "connected group": lambda r: grp[r["t"]["tag"]]}
    say("\n2. WHICH TAKE-UP RATES ARE EXCLUDED (exact; one decision per unit; an uncopied case counts as no take-up)")
    say("Copying the latest cue cannot exceed take-up of its type, so a limit on take-up also limits copying.")
    for name, base in (("as scored", cs), ("tag-off cases and double credits removed", kept)):
        for what, part in (("informative cases", [r for r in base if r["info"]]), ("all foreign cues", base)):
            k = sum(r["x"] for r in part)
            say(f"{name}, {what}: {k} of {len(part)}")
            for u, f in units.items():
                sizes = list(collections.Counter(map(f, part)).values())
                say(f"  one decision per {u} ({len(sizes)}): chance of so few at a rate of 10% {lower_tail(sizes, k, .1):.4f}, "
                    f"at 20% {lower_tail(sizes, k, .2):.4f}, at 30% {lower_tail(sizes, k, .3):.4f}; "
                    f"one-sided 95% upper limit {100 * limit(sizes, k):.1f}%")
            drop = {}
            for g in {grp[r["t"]["tag"]] for r in part}:
                rest = [r for r in part if grp[r["t"]["tag"]] != g]
                drop[g] = 100 * limit([1] * len(rest), sum(r["x"] for r in rest))
            say(f"  one decision per case, any one group left out: limit {min(drop.values()):.1f}% to {max(drop.values()):.1f}%")
    any_type = sum(r["inS"] for r in cs)
    say(f"wearer took any foreign type of the last minute, the latest or an earlier one: {any_type} of {len(cs)}; "
        f"limit with one decision per case {100 * limit([1] * len(cs), any_type):.1f}%")

    say("\n3. POWER OF THE FROZEN RULE, all four conditions (copies planted among the informative cases)")
    inf = [r for r in cs if r["info"]]
    on_off = {id(r): (dict(r, x=1, p=1 / r["size"]), r) for r in inf}
    for u, f in units.items():
        names = list(dict.fromkeys(map(f, inf)))
        exact = len(names) <= 13
        hits = {}
        if exact:  # every way the units can copy or not
            wins = [sum(way) for way in itertools.product((0, 1), repeat=len(names))
                    if all(rule([on_off[id(r)][0 if way[names.index(f(r))] else 1] for r in inf], grp))]
        for q in (0, .05, .10, .20, .30):
            if exact:
                hits[q] = sum(q ** k * (1 - q) ** (len(names) - k) for k in wins)
                continue
            rng = random.Random(SEED)
            n = 0
            for _ in range(NPOWER):
                on = {k: rng.random() < q for k in names}
                n += all(rule([on_off[id(r)][0 if on[f(r)] else 1] for r in inf], grp))
            hits[q] = n / NPOWER
        say(f"  one decision per {u} ({len(names)}, {'exact' if exact else f'{NPOWER} made-up data sets'}): found at a planted rate of",
            ", ".join(f"{100 * q:.0f}%: {100 * v:.1f}%" for q, v in hits.items()))

    say("\n4. OTHER CHOICES")
    say(f"rows where the two label columns differ: {sum(r['type'] != r['tree'] for r in rows)} of {len(rows)}")
    row("labels of decision_tree_coda_type", cases(rows, key="tree"), grp)
    row("decoys from the 60 s before the cue, not before the wearer's coda", cases(rows, window_from="cue"), grp)
    say(f"null in which each foreign coda of the minute, not each type, is equally likely to come last: "
        f"E={sum(r['pw'] for r in inf):.3f}, p={S.pbinom_tail([r['pw'] for r in inf], sum(r['x'] for r in inf)):.4f}")

    say("\n5. CASES SHARED WITH T-1443")
    audit = module("heard_type_audit", HERE.parent / "heard-type-audit" / "audit.py")
    opp = audit.opportunities(audit.T.load(a.data))
    old = {(o["tag"], o["t"]) for o in opp}
    fixed = {(o["tag"], o["t"]) for o in opp if not o["why"]}
    mine = {(r["t"]["tag"], r["t"]["t0"]): r for r in cs}
    say(f"T-1443 cases {len(old)}, corrected {len(fixed)}; wearer codas scored in both: {len(old & set(mine))} of {len(mine)} "
        f"foreign-cue cases, {sum(mine[k]['info'] for k in old & set(mine))} of {len(inf)} informative; "
        f"with the corrected T-1443 cases {len(fixed & set(mine))}")
    pathlib.Path(a.out).write_text("\n".join(OUT) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
