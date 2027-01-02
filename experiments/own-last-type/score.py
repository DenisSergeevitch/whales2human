"""Does another whale's call tell the type of the next call beyond the caller's own last call?
Gapar 2026 (doi 10.5281/zenodo.24509278) again, with the caller's own last call held fixed. All rules: plan.md.

python3 -IB score.py coverage DATA    counts only, no link between two whales is computed
python3 -IB score.py worlds DATA      made-up worlds on the real timeline, the real pairing is never scored
python3 -IB score.py score DATA       the planned score

DATA holds sperm-whale-dialogues.csv and DominicaCodas.csv of S01 and S19A as retag.csv. Needs numpy and scikit-learn."""

import csv
import datetime
import hashlib
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SHA = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
TYPES = ["1+1+3", "2+3", "5R1", "5R2"]  # the four types of the preprint. 4 = any other coda, 5 = no own call to look at
OTHER, NONE = 4, 5
SURE = 0.95  # smallest probability of a type, as in the preprint
GAP = (-2.0, 5.0)  # s from the end of one coda to the start of the next, as in the preprint
TALK = 20.0  # s. A silence longer than this, from start to start, ends a conversation. A whale's number holds only inside one
LATE = {"sw133a": 7446.3355}  # s. The dialogue table has the codas of this tag this much too late (known fault)
SEED = 20270101
SHUFFLES = 9999


def table(folder, name):
    raw = (Path(folder) / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        raise SystemExit(f"{name} is not the pinned version")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def features(rows):
    g = np.array([[float(r[f"ICI{k}"]) for k in range(1, 5)] for r in rows])
    return np.column_stack([g / g.sum(1, keepdims=True), [float(r["Duration"]) for r in rows]])


def codas(folder):
    """The dialogue table in the order of the preprint, each coda with its type 0 to 4"""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    named = [r for r in table(folder, "DominicaCodas.csv") if r["Clan"] == "EC1" and "NOISE" not in r["CodaType"].upper()]
    train = [r for r in named if r["CodaType"] in TYPES]
    rows = []
    for line, r in enumerate(table(folder, "sperm-whale-dialogues.csv"), 2):
        file = re.match(r"[^_]+", r["REC"]).group(0)
        t = float(r["TsTo"])
        rows.append({"line": line, "file": file, "whale": r["Whale"], "t": t, "end": t + float(r["Duration"]), "raw": r, "type": OTHER})
    fives = [r for r in rows if r["raw"]["nClicks"] == "5"]
    x, y = features(train), np.array([TYPES.index(r["CodaType"]) for r in train])
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)).fit(x, y)
    z = features([r["raw"] for r in fives])
    p = model.predict_proba(z)
    fits = (p.max(1) >= SURE) & ((z >= x.min(0)) & (z <= x.max(0))).all(1)
    for r, k, ok in zip(fives, p.argmax(1), fits):
        if ok:
            r["type"] = int(k)
    rows.sort(key=lambda r: (r["file"], r["t"]))
    return rows, {"named": len(named), "train": len(train), "fives": len(fives), "typed": int(fits.sum())}


def listed(folder, rows):
    """The same rows with the type that people gave, found by way of S19A: same tag, clicks, first gap, start within 0.05 s"""
    name = {r["codaNUM2018"]: r["CodaType"] for r in table(folder, "DominicaCodas.csv")}
    place = defaultdict(list)
    for r in table(folder, "retag.csv"):
        place[r["Tag"], r["nClicks"], r["ICI1"]].append((float(r["TsTo"]), r["codaNUM2018"]))
    out, found = [], 0
    for r in rows:
        tag = r["file"][:6]
        near = [(abs(t - r["t"] + LATE.get(tag, 0)), k) for t, k in place[tag, r["raw"]["nClicks"], r["raw"]["ICI1"]]]
        near = min((x for x in near if x[0] < 0.05), default=None)
        found += near is not None
        kind = name.get(near[1]) if near else None
        out.append(dict(r, type=TYPES.index(kind) if kind in TYPES else OTHER))
    return out, found


@lru_cache
def dates():
    """sw061b -> sw15_061b, 2015-03-02. The name of a tag holds the day of the year"""
    out = {}
    for r in csv.DictReader(open(REPO / "experiments/behaviour-labels/deployments.csv")):
        year, day = 2000 + int(r["tag"][2:4]), int(r["tag"][5:8])
        out["sw" + r["tag"][5:9]] = (r["tag"], str(datetime.date(year, 1, 1) + datetime.timedelta(day - 1)))
    return out


@lru_cache
def sinking():
    """Seconds in which the whale with the tag goes down in a dive of 200 m or more (experiments/behaviour-labels)"""
    out = defaultdict(list)
    for r in csv.DictReader(open(REPO / "experiments/behaviour-labels/bouts.csv")):
        if r["phase"] == "descent":
            out[r["tag"]].append((int(r["start_s"]), int(r["end_s"])))
    return out


@lru_cache
def copies():
    """Lines of the dialogue table that show a coda which already stands there from another tag"""
    sys.path.insert(0, str(REPO / "tools"))
    import coda_pairs

    return frozenset(coda_pairs.second("dialogues"))


def pairs(rows, gap=GAP, once=True):
    """Calls next to each other by two whales, as in the preprint, each with the second whale's own last call before the first.
    once: leave out a pair if both of its calls already stand in the table from another tag"""
    out, n = [], 0
    for i, r in enumerate(rows):
        n += i > 0 and (r["file"] != rows[i - 1]["file"] or r["t"] - rows[i - 1]["t"] > TALK)
        r["talk"] = n
    for i in range(1, len(rows)):
        a, b = rows[i - 1], rows[i]
        if a["file"] != b["file"] or a["whale"] == b["whale"] or a["type"] == OTHER or b["type"] == OTHER:
            continue
        if not gap[0] <= b["t"] - a["end"] <= gap[1] or once and a["line"] in copies() and b["line"] in copies():
            continue
        own, j = NONE, i - 2
        while j >= 0 and rows[j]["talk"] == a["talk"]:
            if rows[j]["whale"] == b["whale"]:
                own = rows[j]["type"]
                break
            j -= 1
        tag, date = dates()[b["file"][:6]]
        t = b["t"] - LATE.get(b["file"][:6], 0)
        out.append({"a": a["type"], "b": b["type"], "own": own, "file": b["file"], "whale": b["whale"], "talk": b["talk"], "date": date,
                    "down": any(s <= t < e for s, e in sinking()[tag])})  # fmt: skip
    return out


HELD = {  # what a shuffle keeps: second types change places only between pairs that agree in all of this
    "mix": lambda p: (p["file"], p["whale"]),  # the shuffle of the preprint
    "own": lambda p: (p["file"], p["whale"], p["own"]),  # THE PLANNED ONE
    "own+down": lambda p: (p["file"], p["whale"], p["own"], p["down"]),
    "own+talk": lambda p: (p["talk"], p["whale"], p["own"]),
}


def groups(ps, held):
    keys = [HELD[held](p) for p in ps]
    number = {k: i for i, k in enumerate(dict.fromkeys(keys))}
    return np.array([number[k] for k in keys])


def column(ps, k):
    return np.array([p[k] for p in ps])


def information(a, b):
    """Mutual information in nats. b may be many shuffles, one in each row"""
    b = np.atleast_2d(b)
    n = b.shape[1]
    pa = np.bincount(a, minlength=4) / n
    pb = np.stack([(b == j).mean(1) for j in range(4)], 1)
    total = np.zeros(len(b))
    for i in range(4):
        part = b[:, a == i]
        for j in range(4):
            q = (part == j).sum(1) / n
            with np.errstate(divide="ignore", invalid="ignore"):
                total += np.where(q > 0, q * np.log(q / (pa[i] * pb[:, j])), 0)
    return total


def shuffles(b, g, n, rng):
    """n copies of b, each with the values dealt anew inside every group"""
    order = np.argsort(g, kind="stable")
    keys = g[order] + rng.random((n, len(b)))
    out = np.empty((n, len(b)), dtype=np.int8)
    out[:, order] = b[order][np.argsort(keys, axis=1)]
    return out


def chance(ps, held, n, rng):
    """information in the pairs, mean of the shuffles, share of shuffles at least as high"""
    a, b, g = column(ps, "a"), column(ps, "b"), groups(ps, held)
    seen = information(a, b)[0]
    null = np.concatenate([information(a, shuffles(b, g, min(1000, n - k), rng)) for k in range(0, n, 1000)])
    return seen, null.mean(), (1 + (null >= seen - 1e-12).sum()) / (n + 1)


def verdict(ps, n, rng):
    """The rule of the plan"""
    p = chance(ps, "own", n, rng)[2]
    if p > 0.05:
        return "explained", p
    if p > 0.01:
        return "undecided", p
    for d in sorted(set(column(ps, "date"))):
        if chance([x for x in ps if x["date"] != d], "own", n, rng)[2] > 0.05:
            return "undecided", p
    return "more", p


def coverage(folder, rows, info):
    print("named codas of clan EC1 without noise", info["named"], "· of the four types", info["train"])
    print("dialogue rows", len(rows), "· with five clicks", info["fives"], "· typed for sure", info["typed"], "· files", len({r["file"] for r in rows}))
    other, found = listed(folder, rows)
    both = [(r["type"], q["type"]) for r, q in zip(rows, other) if r["type"] != OTHER and q["type"] != OTHER]
    print("rows found in S19A", found, "· typed both ways", len(both), "· alike", sum(x == y for x, y in both))
    for once in (False, True):
        ps = pairs(rows, once=once)
        print("\nEVERY CALL ONCE" if once else "\nAS IN THE PREPRINT")
        print("pairs", len(ps), "· files", len(set(column(ps, "file"))), "· dates", len(set(column(ps, "date"))), "· file and second whale", len(set(groups(ps, "mix"))))
        print("by date", dict(sorted(Counter(p["date"] for p in ps).items())))
        print("own last call: of the four types", sum(p["own"] < 4 for p in ps), "· another coda", sum(p["own"] == OTHER for p in ps), "· none in this conversation", sum(p["own"] == NONE for p in ps))
        print("while the whale with the tag goes down", sum(p["down"] for p in ps))
        for held in HELD:
            g, a, b = groups(ps, held), column(ps, "a"), column(ps, "b")
            can = {k for k in set(g) if len(set(a[g == k])) > 1 and len(set(b[g == k])) > 1}
            by = Counter(p["date"] for p, k in zip(ps, g) if k in can)
            print(f"held {held}: groups {len(set(g))} · pairs in groups with two types or more on both sides {sum(by.values())} · dates with ten such pairs {sum(v >= 10 for v in by.values())}")


def world(rows, rng, copy=0.0, mood=False):
    """A made-up table on the real timeline. Each whale's own row of types is turned round inside its file, so that it keeps
    its habits and runs and minds nobody. copy: this share of calls right after another whale's call takes its type.
    mood: types come from a state of a few minutes that all whales of a file share, and nobody minds a call"""
    out = [dict(r) for r in rows]
    if mood:
        quick, until, file = False, 0.0, None
        for r in out:
            if r["file"] != file:
                file, quick, until = r["file"], rng.random() < 0.2, r["t"] + rng.exponential(200)
            while r["t"] >= until:
                quick = not quick
                until += rng.exponential(200 if quick else 800)
            r["type"] = int(rng.choice(5, p=[0.15, 0.0, 0.70, 0.10, 0.05] if quick else [0.88, 0.02, 0.04, 0.01, 0.05]))
    else:
        line = defaultdict(list)
        for i, r in enumerate(out):
            line[r["file"], r["whale"]].append(i)
        for where in line.values():
            old, k = [out[i]["type"] for i in where], rng.integers(len(where))
            for i, v in zip(where, old[k:] + old[:k]):
                out[i]["type"] = v
    for a, b in zip(out, out[1:]):
        if copy and a["file"] == b["file"] and a["whale"] != b["whale"] and a["type"] != OTHER and GAP[0] <= b["t"] - a["end"] <= GAP[1] and rng.random() < copy:
            b["type"] = a["type"]
    return out


def worlds(rows, n=300, shuffled=499):
    print(f"{n} made-up worlds each, {shuffled} shuffles. Share with p <= .05 for every shuffle, then the three readings of the plan")
    kinds = {"nobody minds a call": {}, "nobody, shared mood": {"mood": True}} | {f"{q}% copies": {"copy": q / 100} for q in (3, 5, 10, 15)}
    for name, kind in kinds.items():
        rng = np.random.default_rng(SEED)
        low, read = Counter(), Counter()
        for _ in range(n):
            ps = pairs(world(rows, rng, **kind))
            read[verdict(ps, shuffled, rng)[0]] += 1
            for held in HELD:
                low[held] += chance(ps, held, shuffled, rng)[2] <= 0.05
        print(f"{name:22}", " ".join(f"{h} {low[h] / n:.3f}" for h in HELD), "|", " ".join(f"{k} {read[k] / n:.3f}" for k in ("explained", "undecided", "more")), flush=True)


def limit(rows, excess, n=200, shuffled=199):
    """Largest share of copies that still gives no more than the excess that we saw, in more than 2.5% of worlds"""
    rng, top = np.random.default_rng(SEED + 1), None
    for q in range(0, 41, 2):
        got = []
        for _ in range(n):
            seen, mean, _ = chance(pairs(world(rows, rng, copy=q / 100)), "own", shuffled, rng)
            got.append(seen - mean)
        share = np.mean(np.array(got) <= excess)
        print(f"  {q}% copies: {share:.3f} of worlds lie at or below it", flush=True)
        if share > 0.025:
            top = q
        elif q >= 10 and share == 0:
            break
    print("largest share of copies not ruled out (steps of 2 points)", top)


def line(name, ps, rng, n=SHUFFLES):
    seen, mix, p0 = chance(ps, "mix", n, rng)
    _, own, p1 = chance(ps, "own", n, rng)
    print(f"{name:34} pairs {len(ps):5} · seen {seen:.4f} · mix {mix:.4f} p {p0:.4f} · own {own:.4f} p {p1:.4f} · left of the excess {(seen - own) / (seen - mix):+.2f}", flush=True)
    return seen, mix, own


def score(folder, rows):
    rng = np.random.default_rng(SEED)
    print("STEP 0. The numbers of the preprint: 1,224 pairs, 0.195 against 0.120, p about .0002")
    everything = pairs(rows, once=False)
    _, mix, _ = line("as in the preprint", everything, rng)
    seen = information(column(everything, "a"), column(everything, "b"))[0]
    print("\nSTEP 1. Every call once, the planned score")
    ps = pairs(rows)
    got = line("every call once", ps, rng)
    print("READING", *verdict(ps, SHUFFLES, rng))
    print("\nSTEP 2. The moment held fixed too, read only if step 1 says more")
    for held in ("own+down", "own+talk"):
        s, m, p = chance(ps, held, SHUFFLES, rng)
        print(f"{held}: seen {s:.4f} · shuffled {m:.4f} · p {p:.4f}")
    print("\nSTEP 3. How many calls can be copies?")
    limit(rows, got[0] - got[2])
    print("\nNO VOTE")
    for d in sorted(set(column(ps, "date"))):
        line(f"without {d}", [p for p in ps if p["date"] != d], rng, 1999)
    line("second starts after first ends", pairs(rows, gap=(0.0, GAP[1])), rng)
    line("types as listed by people", pairs(listed(folder, rows)[0]), rng)
    a, b, own = column(ps, "a"), column(ps, "b"), column(ps, "own")
    apart = (own < 4) & (own != a)
    print("own last call and the other's call differ in", apart.sum(), "· repeats its own", (apart & (b == own)).sum(), "· takes the other's", (apart & (b == a)).sum(), "· a third type", (apart & (b != a) & (b != own)).sum())
    same = own == a
    print("they agree in", same.sum(), "· keeps it", (same & (b == a)).sum())
    a, b = column(everything, "a"), column(everything, "b")
    free = {h: shuffles(b, groups(everything, h), 2000, rng) for h in ("mix", "own")}
    for i in range(4):
        for j in range(4):
            n = ((a == i) & (b == j)).sum()
            if n:
                print(f"{TYPES[i]:>5} then {TYPES[j]:5} {n:4} · expected {((a == i) & (free['mix'] == j)).sum(1).mean():6.1f} by the mix, {((a == i) & (free['own'] == j)).sum(1).mean():6.1f} with the own last call")
    rng, high = np.random.default_rng(SEED + 2), []
    for _ in range(500):
        s, m, _ = chance(pairs(world(rows, rng), once=False), "mix", 199, rng)
        high.append(s - m >= seen - mix)
    print("made-up worlds in which nobody minds a call and the excess of the preprint is as large", np.mean(high))


if __name__ == "__main__":
    what, folder = sys.argv[1:3]
    rows, info = codas(folder)
    if what == "coverage":
        coverage(folder, rows, info)
    elif what == "worlds":
        worlds(rows)
    elif what == "score":
        score(folder, rows)
