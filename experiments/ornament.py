"""NEW. Does an ornamented coda predict a change in the other whale's chorusing?

Tests the claim in Sharma et al. (2024), code/5-ornament.ipynb, that
"ornamented codas from the leading whale are disproportionately succeeded by a
change in chorusing behavior from the following whale".
Plan: experiments/ornament-plan.md. Standard library only.

Usage:
  python3 -I experiments/ornament.py DIALOGUES.csv ORNAMENTS.p [--phase1] [--rows]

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


def notebook_cases(rows, orn):
    """Every scored coda: (index, ornamented?, changed?, end_credit_only?, pos_from_end)."""
    t = [r["t"] for r in rows]
    cases = []
    for block in notebook_blocks(rows):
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
                if not near or max(orn[k] for k in near) != 0:
                    continue
                group = 0
            cases.append(dict(i=idx, orn=group, change=int(flip or last),
                              flip=int(flip), last=int(last),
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


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    rows, orn = load(argv[1]), read_labels(argv[2])
    if len(orn) != len(rows):
        raise SystemExit(f"{len(orn)} labels for {len(rows)} codas")
    if "--phase1" in argv:
        phase1(rows, orn)
        return
    raise SystemExit("Scoring is added after the plan is frozen.")


if __name__ == "__main__":
    main(sys.argv)
