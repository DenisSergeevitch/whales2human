"""NEW. Does an ornamented coda predict a change in the other whale's chorusing?

Tests the claim in Sharma et al. (2024), code/5-ornament.ipynb, that
"ornamented codas from the leading whale are disproportionately succeeded by a
change in chorusing behavior from the following whale".
Plan: experiments/ornament-plan.md. Standard library only.

Usage:
  python3 -I experiments/ornament.py DIALOGUES.csv ORNAMENTS.p [--phase1 | --posthoc] [--rows]

ORNAMENTS.p is the authors' 0/1 list. It is never unpickled: the bytes are
walked with pickletools and only a flat list of small integers is accepted.
"""
import csv
import hashlib
import pickletools
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime

SHA_DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHA_ORNAMENTS = "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"
DEV = {"2014-04-16", "2014-04-24", "2014-04-29",
       "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}
DRAWS = 2000
SEED = 20261220


def check(path, sha):
    with open(path, "rb") as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"Checksum mismatch: {path}")
    return data


def read_labels(path):
    """Flat list of ints from a protocol-3 pickle, without executing it."""
    allowed = {"PROTO", "EMPTY_LIST", "BINPUT", "LONG_BINPUT", "MARK",
               "BININT1", "BININT", "BININT2", "APPENDS", "APPEND", "STOP"}
    out = []
    for op, arg, _ in pickletools.genops(check(path, SHA_ORNAMENTS)):
        if op.name not in allowed:
            raise SystemExit(f"Unexpected pickle opcode {op.name}")
        if op.name.startswith("BININT"):
            out.append(int(arg))
    return out


def load(path):
    check(path, SHA_DIALOGUES)
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            tag = r["REC"][2:6]
            year = "14" if tag[:3] in ("106", "114", "119") else "15"
            day = datetime.strptime(year + tag[:3], "%y%j").date().isoformat()
            rows.append(dict(i=i, row=i + 2, rec=r["REC"], book=r["REC"][:6],
                             tag=tag, day=day, whale=int(r["Whale"]),
                             t=float(r["TsTo"]), n=int(r["nClicks"])))
    return rows


# ---- Reproduction of the notebook, in file order (cells "blocks" and "block_interrupt")

def notebook_blocks(rows, gap=12.0):
    blocks, cur = [], []
    prev_book, prev_t = rows[0]["book"], rows[0]["t"]
    for r in rows:
        if r["book"] == prev_book and r["t"] - prev_t < gap:
            cur.append(r["i"])
        else:
            blocks.append(cur)
            cur = [r["i"]]
        prev_book, prev_t = r["book"], r["t"]
    blocks.append(cur)
    return blocks


def interrupt_states(block, t):
    """1 = coda belongs to a pair starting < 2 s apart (pairs taken greedily)."""
    out, j = [], 0
    while j < len(block):
        if j == len(block) - 1:
            out.append(0)
            j += 1
        elif t[block[j + 1]] - t[block[j]] < 2:
            out += [1, 1]
            j += 2
        else:
            out.append(0)
            j += 1
    return out


def notebook_cases(rows, orn, all_controls=False):
    """Every scored coda: (index, ornamented?, changed?, end_credit_only?, pos_from_end)."""
    t = [r["t"] for r in rows]
    cases = []
    for bno, block in enumerate(notebook_blocks(rows)):
        conv = interrupt_states(block, t)
        if not block or t[block[-1]] - t[block[0]] == 0:
            continue
        for j, idx in enumerate(block):
            last = j == len(conv) - 1
            hood = conv[j:min(len(conv) - 1, j + 5)]
            flip = (1 - conv[j]) in hood
            if orn[idx] == 1:
                group = 1
            else:
                near = block[max(0, j - 4):min(len(conv) - 1, j + 4)]
                if not all_controls and (not near or max(orn[k] for k in near) != 0):
                    continue
                group = 0
            other = any(conv[k] != conv[j] and rows[block[k]]["whale"] != rows[idx]["whale"]
                        for k in range(j + 1, min(len(conv) - 1, j + 5)))
            r = rows[idx]
            cases.append(dict(i=idx, row=r["row"], book=r["book"], tag=r["tag"],
                              block=bno, whale=r["whale"],
                              day=r["day"], orn=group, change=int(flip or last),
                              flip=int(flip), last=int(last), other=int(other),
                              from_end=len(block) - 1 - j))
    return cases


def two_by_two(cases):
    c = Counter((x["orn"], x["change"]) for x in cases)
    return (c[1, 1], c[1, 0]), (c[0, 1], c[0, 0])


def phase1(rows, orn):
    print(f"rows {len(rows)} labels {len(orn)} ornamented {sum(orn)}")
    (a, b), (c, d) = two_by_two(notebook_cases(rows, orn))
    print(f"reproduction ornamented change/no {a}/{b}  others {c}/{d}"
          "  (notebook: 93/57 and 1524/1461)")
    by_day = Counter(r["day"] for r, o in zip(rows, orn) if o)
    tags = Counter((r["day"], r["tag"]) for r, o in zip(rows, orn) if o)
    print("ornamented codas by date:", dict(sorted(by_day.items())))
    print("ornamented codas by date and tag:", dict(sorted(tags.items())))
    roles = Counter(r["whale"] for r, o in zip(rows, orn) if o)
    print("ornamented by local role:", dict(sorted(roles.items())))
    order = sum(1 for a_, b_ in zip(rows, rows[1:])
                if a_["book"] == b_["book"] and b_["t"] < a_["t"])
    print("rows out of time order within a recording book:", order)


def stratum(x):
    return (x["book"], min(x["from_end"], 5))


def mh_or(cases, outcome, labels=None, key=stratum):
    tab = defaultdict(lambda: [0, 0, 0, 0])
    for k, x in enumerate(cases):
        g = x["orn"] if labels is None else labels[k]
        tab[key(x)][(0 if g else 2) + (0 if x[outcome] else 1)] += 1
    num = den = 0.0
    for a, b, c, d in tab.values():
        n = a + b + c + d
        num += a * d / n
        den += b * c / n
    return num / den if den else float("inf")


def permute(cases, outcome, observed, rng):
    idx = defaultdict(list)
    for k, x in enumerate(cases):
        idx[stratum(x)].append(k)
    labels = [x["orn"] for x in cases]
    hits = 0
    for _ in range(DRAWS):
        new = labels[:]
        for ks in idx.values():
            vals = [labels[k] for k in ks]
            rng.shuffle(vals)
            for k, v in zip(ks, vals):
                new[k] = v
        if mh_or(cases, outcome, new) >= observed - 1e-12:
            hits += 1
    return (hits + 1) / (DRAWS + 1)


def expected(cases, outcome):
    """Ornamented hits expected from control rates in the same stratum."""
    rate = defaultdict(lambda: [0, 0])
    for x in cases:
        if not x["orn"]:
            rate[stratum(x)][0] += x[outcome]
            rate[stratum(x)][1] += 1
    e = n = 0.0
    for x in cases:
        if x["orn"] and rate[stratum(x)][1]:
            h, m = rate[stratum(x)]
            e += h / m
            n += 1
    return e, n


def views(rows):
    per = Counter((r["day"], r["tag"]) for r in rows)
    best = {}
    for (day, tag), n in sorted(per.items()):
        if day not in best or n > per[(day, best[day])]:
            best[day] = tag
    return best


def odds(a, b, c, d):
    return (a * d) / (b * c) if b * c else float("inf")


def score(rows, orn, show_rows):
    cases = notebook_cases(rows, orn)
    rng = random.Random(SEED)
    (a, b), (c, d) = two_by_two(cases)
    print(f"Reproduction: ornamented {a}/{a + b} changed, others {c}/{c + d}, OR {odds(a, b, c, d):.3f}")

    orn_c = [x for x in cases if x["orn"]]
    end_only = sum(1 for x in orn_c if x["last"] and not x["flip"])
    print(f"S1 end credit only: {end_only} of {a} ornamented changes; "
          f"ornamented codas last in block {sum(x['last'] for x in orn_c)}/{len(orn_c)}, "
          f"others {sum(x['last'] for x in cases if not x['orn'])}/{c + d}")

    f = Counter((x["orn"], x["flip"]) for x in cases)
    print(f"S2 flip only, unstratified: ornamented {f[1, 1]}/{f[1, 1] + f[1, 0]}, "
          f"others {f[0, 1]}/{f[0, 1] + f[0, 0]}, OR {odds(f[1, 1], f[1, 0], f[0, 1], f[0, 0]):.3f}")

    obs = mh_or(cases, "flip")
    p = permute(cases, "flip", obs, rng)
    e, n = expected(cases, "flip")
    hit = sum(x["flip"] for x in orn_c)
    drop = [x for x in cases if x["day"] != "2015-03-02"]
    no_big = mh_or(drop, "flip")
    print(f"PRIMARY flip, MH by book x remaining: OR {obs:.3f}, permutation p {p:.4f}; "
          f"ornamented {hit}/{len(orn_c)} vs {e:.2f} expected over {n:.0f} matched; "
          f"without 2015-03-02 OR {no_big:.3f}")
    if obs >= 1.30 and p < 0.05 and no_big > 1:
        verdict = "SURVIVES position"
    elif obs < 1.15 or p >= 0.10:
        verdict = "FAILS"
    else:
        verdict = "INCONCLUSIVE"
    print("Decision:", verdict)

    best = views(rows)
    one = [x for x in cases if best[x["day"]] == x["tag"]]
    o1 = mh_or(one, "flip")
    print(f"S3 one view per date: ornamented {sum(x['orn'] for x in one)}, OR {o1:.3f}, "
          f"p {permute(one, 'flip', o1, rng):.4f}")

    o4 = mh_or(cases, "other")
    e4, _ = expected(cases, "other")
    print(f"S4 other-whale flip: ornamented {sum(x['other'] for x in orn_c)}/{len(orn_c)} vs "
          f"{e4:.2f} expected, OR {o4:.3f}, p {permute(cases, 'other', o4, rng):.4f}")

    print("S5 date | ornamented | flips | expected | leave-date-out MH OR")
    for day in sorted({x["day"] for x in orn_c}):
        sub = [x for x in cases if x["day"] == day]
        ed, nd = expected(sub, "flip")
        hd = sum(x["flip"] for x in sub if x["orn"])
        rest = mh_or([x for x in cases if x["day"] != day], "flip")
        print(f"  {day} | {sum(x['orn'] for x in sub)} | {hd} | {ed:.2f} | {rest:.3f}")

    misses = [x for x in orn_c if not x["flip"]]
    print(f"S6 ornamented without flip: {len(misses)}; first five CSV rows:",
          [x["row"] for x in misses[:5]])
    if show_rows:
        for x in orn_c:
            print("row", x["row"], x["day"], x["tag"], "remaining", x["from_end"],
                  "flip", x["flip"], "other", x["other"], "last", x["last"])


def posthoc(rows, orn):
    """Amendment 1 checks, run after the primary score (post hoc)."""
    cases = notebook_cases(rows, orn)
    rng = random.Random(SEED + 1)
    days = sorted({x["day"] for x in cases})
    by_day = defaultdict(list)
    for x in cases:
        by_day[x["day"]].append(x)
    boot = []
    for _ in range(DRAWS):
        pick = [x for d in (rng.choice(days) for _ in days) for x in by_day[d]]
        boot.append(mh_or(pick, "flip"))
    boot.sort()
    lo, hi = boot[int(0.025 * DRAWS)], boot[int(0.975 * DRAWS) - 1]
    print(f"PH1 date bootstrap of primary MH OR: {lo:.3f} to {hi:.3f}")

    ph2 = mh_or(cases, "flip", key=lambda x: (x["block"], min(x["from_end"], 5)))
    allc = notebook_cases(rows, orn, all_controls=True)
    ph3 = mh_or(allc, "flip")
    ph4 = mh_or(cases, "flip", key=lambda x: (x["book"], x["whale"], min(x["from_end"], 5)))
    print(f"PH2 within-block strata OR {ph2:.3f}")
    print(f"PH3 all other codas as controls: {sum(1 - x['orn'] for x in allc)} controls, OR {ph3:.3f}")
    print(f"PH4 same caller strata OR {ph4:.3f}")

    t = [r["t"] for r in rows]
    same = diff = 0
    for block in notebook_blocks(rows):
        j = 0
        while j < len(block) - 1:
            if t[block[j + 1]] - t[block[j]] < 2:
                if rows[block[j]]["whale"] == rows[block[j + 1]]["whale"]:
                    same += 1
                else:
                    diff += 1
                j += 2
            else:
                j += 1
    print(f"PH5 greedy pairs: {diff} between different roles, {same} within one role")

    up = down = 0
    for d in days:
        e, n = expected(by_day[d], "flip")
        h = sum(x["flip"] for x in by_day[d] if x["orn"])
        if n and h > e + 1e-9:
            up += 1
        elif n and h < e - 1e-9:
            down += 1
    print(f"PH6 dates above expected {up}, below {down}")
    fragile = lo <= 1 or sum(v < 1.15 for v in (ph2, ph3, ph4)) >= 2
    print("Interpretation:", "fragile" if fragile else "robust to these checks")


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    rows, orn = load(argv[1]), read_labels(argv[2])
    if len(orn) != len(rows):
        raise SystemExit(f"{len(orn)} labels for {len(rows)} codas")
    if "--phase1" in argv:
        phase1(rows, orn)
        return
    if "--posthoc" in argv:
        posthoc(rows, orn)
        return
    score(rows, orn, "--rows" in argv)


if __name__ == "__main__":
    main(sys.argv)
