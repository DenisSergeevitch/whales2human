"""Rebuild #979's denominator support from S19A conditional on its F04 gate."""
import argparse
import hashlib
import random
import re
import runpy
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
A, B = "sw091a", "sw091b"
CODE = "e2da9a8e989623066fa0d565e69a99436b5e241609debaa09915e9920a30a359"
REPORT = "a39dc068f7d632e8bc58f81fb32a03bda258bc31e64b474f70b80dfbd0049456"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"unexpected input {path.name}")


def published(text):
    """Read only the aggregate lines of the second #979 implementation."""
    for match in re.finditer(
            r"^(own|single)-tag comparison=(\d)\n  pooled: eligible=(\d+) exchanges=(\d+)"
            r"[^\n]*\n((?:    [^\n]+undefined_draws=\d+\n){3})", text, re.M):
        view, comp, n, m, rows = match.groups()
        yield (view, int(comp), int(n), int(m),
               [int(v) for v in re.findall("undefined_draws=([0-9]+)", rows)])


def count(rows, solver):
    """Each index labels an exchange, in chronological order."""
    m = len(rows)
    sequences = product(range(m), repeat=m)
    good = sum(all(any(rows[i][j] for i in pick) for j in range(len(rows[0])))
               for pick in sequences)
    if good != solver["covered"](rows):
        raise AssertionError("enumeration and recurrence disagree")
    rng = random.Random(20261220)
    bad = [0] * len(rows[0])
    joint = 0
    for _ in range(2000):
        sample = [rows[rng.randrange(m)] for _ in range(m)]
        empty = [not any(col) for col in zip(*sample)]
        bad = [a + b for a, b in zip(bad, empty)]
        joint += any(empty)
    masks = "/".join("".join(str(int(x > 0)) for x in row) for row in rows)
    n = m**m
    clear = solver["all_clear"](good, n, 2000)
    print(f"  {masks}  empty {n-good}/{n}  clear {clear:.6g}"
          f"  seeded {bad}  any {joint}")
    return bad, joint


def replay(data):
    if not __debug__:
        raise RuntimeError("use Python without -O so validation runs")
    code = HERE.parent / "own_tag_reply.py"
    report = HERE.parent / "own-tag-reply-f04.md"
    verify(code, CODE)
    verify(report, REPORT)
    verify(data / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv", S19A)
    old = runpy.run_path(str(code))
    solver = runpy.run_path(str(HERE / "score.py"))
    text = report.read_text(encoding="utf-8")
    panels = list(published(text))
    masks = [int(n) for n in re.findall(r"^masking: .*undefined_draws=(\d+)", text, re.M)]
    assert len(panels) == 8 and len(masks) == 2

    tags = old["load_s19a"](data)
    assert (len(tags[A]), len(tags[B])) == (119, 128)
    pair = old["build_pair"](tags[A], tags[B])
    # The parent reports 49/49 on pressure. This script has no S06 inputs.
    assert pair["failed"] == "depth check" and pair["order_ok"] and not pair["steps"]
    assert [len(pair[k]) for k in ("matches", "anchors", "fixes")] == [57, 23, 49]
    pair.update(A=A, B=B, date="2015-04-01", pair=f"{A}/{B}")
    conflicts = [(a, b) for a, b, lab in pair["matches"] if lab == "conflict"]
    assert len(conflicts) == 6
    print("S19A 091a/b, conditional on #979 depth check. "
          "57 matches, 23 anchors, 49 fixes, 6 double credits.")
    for review in (False, True):
        if review:
            for side, tag in enumerate((A, B)):
                ids = {link[side]["id"] for link in conflicts}
                tags[tag] = [dict(c, focal=0) if c["id"] in ids else c for c in tags[tag]]
        print("Review" if review else "Original")
        for view in ("own", "single"):
            calls = [c for x_is_a in (True, False)
                     for c in old["calls_for"](pair, tags, x_is_a, view)]
            for c in calls:
                c["pair"] = pair["pair"]
            for comp in (2, 1):
                ex = old["exchanges"](calls, comp)
                n = sum(map(len, ex))
                print(view, comp, "eligible", n, "of", len(calls), "exchanges", len(ex))
                rows = [[sum(c["res"][f"e{comp}"][j] for c in block)
                         for j in range(3)] for block in ex]
                bad, _ = count(rows, solver)
                assert (view, comp, n, len(ex), bad) == panels.pop(0)
                if view == "own" and comp == 2:
                    print("masking")
                    strata = [[sum(c["overlapped"] == k for c in block)
                               for k in (True, False)] for block in ex]
                    _, any_bad = count(strata, solver)
                    assert any_bad == masks.pop(0)
    print("All 24 window and 2 masking undefined counts agree with #979.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    replay(cli.parse_args().data)
