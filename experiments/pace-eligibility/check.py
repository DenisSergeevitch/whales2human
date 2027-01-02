"""Run with the two public Python sources in one directory. No field data."""
import ast
from collections import defaultdict
import hashlib
from pathlib import Path
import sys
from types import SimpleNamespace
import numpy as np


def functions(path, expected, names, context):
    src = path.read_bytes()
    if hashlib.sha256(src).hexdigest() != expected:
        raise ValueError(f"Incorrect {path.name} revision")
    defs = [node for node in ast.parse(src).body
            if isinstance(node, ast.FunctionDef) and node.name in names]
    if sorted(x.name for x in defs) != sorted(names):
        raise ValueError("unexpected function list")
    exec(compile(ast.Module(defs, type_ignores=[]), path.name, "exec"), context)
    return SimpleNamespace(**{key: context[key] for key in names})


def main(folder):
    # All source dependencies are synthetic. Supply 30 minutes on either side
    # to put the artificial call at k=360. Keep the 20-minute support rule.
    holes = np.zeros(720, bool)
    arrays = (np.zeros(len(holes)), None, None)
    column = 5
    k = 360
    file = "SYNTHETIC000001"
    times = {f"{100 + 150*i:09.4f}": 100 + 150*i + .2*np.arange(4)
             for i in range(20)}
    labels = [file + "@" + t for t in times]
    call = dict(clock=100, deployment="simulation", kind="fast")
    f = SimpleNamespace(listeners=lambda *args: [1], values=lambda *args: 0,
                        after=lambda *args: dict(delay=1.25))
    listeners = functions(
        folder / "listeners.py",
        "19c16b59cc16d26ee7f745ad15f334cfce81eed896a1a263b2ba696d5f5af362",
        ["around", "job"],
        dict(SIDE=1200, AROUND=k*column, l=SimpleNamespace(COLUMN=column),
             f=f, scaled=lambda *args: (0, 0), readable=lambda c: False,
             moments=lambda cs: ([(cs[0]["clock"], 150, cs[0])], []),
             kept=lambda *args: (arrays, holes), key=lambda r: labels[0],
             QUIET=120, LONG_QUIET=600, SAME=6.))
    rows, selected = [], []
    tables = {"after-a-call/looks.csv": [],
              "gulf-fast-start/recordings.csv": [
                  dict(deployment="simulation", file=file+".dummy", bytes=0, md5="")],
              "gulf-mended/after-a-call/listeners.csv": rows}
    selector = functions(
        folder / "pace.py",
        "eac97025a093afebc37531c7726fe8f0a3b2179fc038c32c4e8d3711dc6bf2b6",
        ["choose"],
        dict(SEED=3198, MOST=5, np=np, defaultdict=defaultdict,
             known=lambda: {("simulation", file): times}, table=tables.__getitem__,
             write=lambda name, data: selected.extend(data), print=lambda *args: None))

    def choose(cases):
        rows[:] = cases
        selected.clear()
        selector.choose()
        return [labels.index(r["call"]) + 1 for r in selected]

    def probe(offset):
        holes[:] = False
        if offset is not None:
            holes[k + offset] = True
        past = listeners.around(arrays, holes, k, before=True)
        result = listeners.job((1, False, [call], False))
        anchor = [r for r in result if r["moment"] == 100]
        if len(anchor) != 1:
            raise AssertionError("one row expected")
        return anchor[0]["what"], bool(choose(anchor)), bool(past)

    base = probe(None)
    late = probe(120)
    print("what selected past-only-available")
    print("complete", *base)
    print("gap +600s", *late)
    assert base == ("bout", True, True) and late == ("hole", False, True)
    offsets = range(-40, 191)
    actual = [probe(i)[1:] for i in offsets]
    expected = [(not (-36 <= i < 180), not (-36 <= i < 0)) for i in offsets]
    assert actual == expected
    print("placements", len(actual), "excluded full and past-only",
          *(len(actual)-sum(col) for col in zip(*actual)))
    eligible = [dict(call, what="bout", delay="1.25", encounter=1, call=x)
                for x in labels]
    changed = 0
    print("total retained-of-first-five selected-ordinals")
    for size in range(5, 21):
        ids = choose(eligible[:size])
        retained = len(set(range(1, 6)).intersection(ids))
        assert len(ids) == len(set(ids)) == 5
        assert [r["call"] for r in eligible[:size][:5]] == labels[:5]
        print(size, retained, *ids)
        changed += retained < 5
    print("extensions changing membership", changed, "of 15, first-five control 0")
    assert changed > 0


if __name__ == "__main__":
    main(Path(sys.argv[1]))
