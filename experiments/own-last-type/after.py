"""Checks chosen after the score of T-5543. What each one means: plan.md, "Added after the score".

python3 -IB after.py worlds DATA    how often each check notices copies, on made-up worlds only
python3 -IB after.py score DATA     the checks on the real pairs
python3 -IB after.py cases DATA     the single pairs behind check 7"""

import csv
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

SHUFFLES = 9999
SEED = 20270102


def link(folder, rows):
    """For each row of the dialogue table its row of S19A: same tag, clicks and first gap, start within 0.05 s"""
    table = s.table(folder, "retag.csv")
    place = defaultdict(list)
    for i, r in enumerate(table):
        place[r["Tag"], r["nClicks"], r["ICI1"]].append((float(r["TsTo"]), i))
    out = []
    for r in rows:
        tag = r["file"][:6]
        near = [(abs(t - r["t"] + s.LATE.get(tag, 0)), i) for t, i in place[tag, r["raw"]["nClicks"], r["raw"]["ICI1"]]]
        near = min((x for x in near if x[0] < 0.05), default=None)
        out.append(table[near[1]] | {"line": near[1] + 2} if near else None)
    return out


def phases():
    out = defaultdict(list)
    for r in csv.DictReader(open(s.REPO / "experiments/behaviour-labels/bouts.csv")):
        out[r["tag"]].append((int(r["start_s"]), int(r["end_s"]), r["phase"]))
    return out


def doubtful():
    """Lines of S19A credited to the whale with the tag on both tags of a pair are found by link() and coda-pairs.csv"""
    return [(int(r["line"]), int(r["other_line"])) for r in csv.DictReader(open(s.REPO / "tools/coda-pairs.csv")) if r["table"] == "S19A"]


def pairs(rows, talks=None, stage=None):
    """As score.pairs, with more of the history of each pair. talks: another number of the conversation for each row"""
    ps, out, k = s.pairs(rows), [], 0
    planned = talks is None
    talks = [r["talk"] for r in rows] if planned else talks
    for i in range(1, len(rows)):
        a, b = rows[i - 1], rows[i]
        if a["file"] != b["file"] or a["whale"] == b["whale"] or s.OTHER in (a["type"], b["type"]) or not s.GAP[0] <= b["t"] - a["end"] <= s.GAP[1]:
            continue
        if a["line"] in s.copies() and b["line"] in s.copies():
            continue
        before = [j for j in range(i - 2, max(-1, i - 400), -1) if talks[j] == talks[i] and rows[j]["file"] == b["file"] and rows[j]["whale"] == b["whale"]][:2]
        types = [rows[j]["type"] for j in before] + [s.NONE] * 2
        p = dict(ps[k], own=types[0], own2=types[1], talk=talks[i], i=i, j=before[0] if before else None)
        assert not planned or p["own"] == ps[k]["own"]
        if stage:
            t = b["t"] - s.LATE.get(b["file"][:6], 0)
            p["stage"] = next((x for u, v, x in stage[s.dates()[b["file"][:6]][0]] if u <= t < v), "")
        out.append(p)
        k += 1
    assert k == len(ps)
    return out


s.HELD["own two"] = lambda p: (p["file"], p["whale"], p["own"], p["own2"])
s.HELD["own+stage"] = lambda p: (p["file"], p["whale"], p["own"], p["stage"])


def one(ps):
    """5R1 and 5R2 as one type"""
    same = lambda k: 2 if k == 3 else k
    return [dict(p, a=same(p["a"]), b=same(p["b"]), own=same(p["own"])) for p in ps]


CHECKS = {
    "own, as planned": (lambda ps: ps, "own"),
    "second whale wears the tag": (lambda ps: [p for p in ps if p["whale"] == "1"], "own"),
    "second whale is another": (lambda ps: [p for p in ps if p["whale"] != "1"], "own"),
    "5R1 and 5R2 as one type": (one, "own"),
    "own last two calls": (lambda ps: ps, "own two"),
    "own last call and stage": (lambda ps: ps, "own+stage"),
    "own+talk": (lambda ps: ps, "own+talk"),
}


def sides(ps):
    """Own last call and the other's call differ, and the second whale takes the other's. They agree, and it leaves the type"""
    joined = sum(p["own"] < 4 and p["own"] != p["a"] and p["b"] == p["a"] for p in ps)
    left = sum(p["own"] == p["a"] != p["b"] for p in ps)
    return joined, left


def coin(x, n):
    """Exact chance of x or more of n with a fair coin"""
    return sum(comb(n, k) for k in range(x, n + 1)) / 2**n if n else 1.0


def worlds(rows, n=200, shuffled=199):
    stage = phases()
    print(f"share of {n} made-up worlds with p <= .05, {shuffled} shuffles")
    for name, kind in (("nobody minds a call", {}), ("5% copies", {"copy": 0.05}), ("10% copies", {"copy": 0.1})):
        rng, low, turn, gap = np.random.default_rng(SEED), Counter(), 0, []
        for _ in range(n):
            ps = pairs(s.world(rows, rng, **kind), stage=stage)
            for check, (pick, held) in CHECKS.items():
                low[check] += s.chance(pick(ps), held, shuffled, rng)[2] <= 0.05
            joined, left = sides(ps)
            turn += coin(joined, joined + left) <= 0.05
            gap.append(joined - left)
        print(name, "|", " · ".join(f"{c} {low[c] / n:.3f}" for c in CHECKS), f"· joins more often than it leaves {turn / n:.3f}, mean difference {np.mean(gap):+.1f}", flush=True)


def limit(rows, excess, held, n=200, shuffled=199):
    rng, top = np.random.default_rng(SEED + 1), None
    for q in range(0, 41, 2):
        got = []
        for _ in range(n):
            seen, mean, _ = s.chance(s.pairs(s.world(rows, rng, copy=q / 100)), held, shuffled, rng)
            got.append(seen - mean)
        share = np.mean(np.array(got) <= excess)
        top = q if share > 0.025 else top
        print(f"  {q}% copies: {share:.3f}", flush=True)
        if share == 0:
            break
    print(f"largest share of copies not ruled out by {held}", top)


def pulse(r):
    """Middle of the pulse intervals of a call in S19A, ms"""
    v = [float(r[f"IPI{k}"] or 0) for k in range(1, 41)] if r else []
    v = [x for x in v if 0 < x < 12]
    return float(np.median(v)) if v else None


def show(name, ps, held, rng):
    seen, mean, p = s.chance(ps, held, SHUFFLES, rng)
    print(f"{name:42} pairs {len(ps):5} · seen {seen:.4f} · shuffled {mean:.4f} · p {p:.4f}", flush=True)


def score(folder, rows):
    rng, known = np.random.default_rng(SEED), link(folder, rows)
    ps = pairs(rows, stage=phases())
    print("CHECK 1. Conversations by the numbers of S19A (Bout) instead of a silence of 20 s")
    talks = [(r["file"][:6], q["Bout"]) if q else None for r, q in zip(rows, known)]
    bout = [p for p in pairs(rows, talks=talks) if p["talk"]]
    for held in ("own", "own+talk"):
        show(held, bout, held, rng)
    print("\nCHECK 2 TO 5")
    for check, (pick, held) in CHECKS.items():
        show(check, pick(ps), held, rng)
    print("stages", dict(Counter(p["stage"] for p in ps)))
    print("\nCHECK 6. Without calls credited to the whale with the tag on both tags of a pair")
    focal = {q["line"]: q["Focal"] for q in known if q}
    bad = {x for two in doubtful() if all(float(focal.get(x) or 0) == 1 for x in two) for x in two}
    line = lambda j: known[j]["line"] if j is not None and known[j] else None
    clean = [p for p in ps if not {line(p["i"] - 1), line(p["i"]), line(p["j"])} & bad]
    print("such rows", len(bad))
    for held in ("own", "own+talk"):
        show(held, clean, held, rng)
    print("\nCHECK 7. Joining and leaving")
    joined, left = sides(ps)
    print("takes the other's type against its own last", joined, "· leaves the type that both had", left, f"· one-sided coin {coin(joined, joined + left):.3f}")
    print("by date, joined and left", {d: sides([p for p in ps if p["date"] == d]) for d in sorted({p["date"] for p in ps})})
    print("\nCHECK 8. Whose pulses does a call have that takes the other's type?")
    own = defaultdict(list)
    for j, (r, q) in enumerate(zip(rows, known)):
        if q and pulse(q):
            own[r["file"][:6], q["Bout"], r["whale"]].append((j, pulse(q)))
    for name, take in (("takes the other's type", lambda p: p["own"] < 4 and p["own"] != p["a"] == p["b"]), ("repeats its own, the other's differs", lambda p: p["own"] < 4 and p["own"] != p["a"] and p["b"] == p["own"])):
        told = Counter()
        for p in filter(take, ps):
            i, q = p["i"], known[p["i"]]
            if not q or not pulse(q) or not known[i - 1]:
                told["no reading"] += 1
                continue
            key = rows[i]["file"][:6], q["Bout"]
            mine = [v for j, v in own[*key, rows[i]["whale"]] if j != i]
            theirs = [v for j, v in own[*key, rows[i - 1]["whale"]]]
            if min(len(mine), len(theirs)) < 3 or abs(np.median(mine) - np.median(theirs)) < 0.2:
                told["too alike or too few"] += 1
            else:
                told["like the other whale" if abs(pulse(q) - np.median(theirs)) < abs(pulse(q) - np.median(mine)) else "like its own calls"] += 1
        print(f"{name}: {dict(told)}")
    print("\nCHECK 9. Pairs of one type, seen and expected, by date")
    a, b = s.column(ps, "a"), s.column(ps, "b")
    day = s.column(ps, "date")
    free = {h: s.shuffles(b, s.groups(ps, h), 4000, rng) for h in ("mix", "own", "own+talk")}
    for d in [*sorted(set(day)), None]:
        m = day == d if d else np.ones(len(ps), bool)
        print(d or "all", "pairs", m.sum(), "· alike", (a == b)[m].sum(), "· expected", " · ".join(f"{h} {(a == x)[:, m].sum(1).mean():.1f}" for h, x in free.items()))
    print("\nCHECK 10. Largest share of copies by the strictest shuffle")
    seen, mean, _ = s.chance(ps, "own+talk", SHUFFLES, rng)
    limit(rows, seen - mean, "own+talk")


def cases(rows):
    """Lines of sperm-whale-dialogues.csv, the header is line 1"""
    print("date,second_whale,own_last,first,second,took_or_left,own_type,first_type,second_type,gap_s")
    for p in pairs(rows):
        if p["own"] < 4 and (p["own"] != p["a"] == p["b"] or p["own"] == p["a"] != p["b"]):
            a, b = rows[p["i"] - 1], rows[p["i"]]
            names = ",".join(s.TYPES[p[k]] for k in ("own", "a", "b"))
            print(f"{p['date']},{p['whale']},{rows[p['j']]['line']},{a['line']},{b['line']},{'took' if p['a'] == p['b'] else 'left'},{names},{b['t'] - a['end']:.2f}")


if __name__ == "__main__":
    what, folder = sys.argv[1:3]
    rows, _ = s.codas(folder)
    {"worlds": lambda: worlds(rows), "score": lambda: score(folder, rows), "cases": lambda: cases(rows)}[what]()
