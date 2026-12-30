"""T-4223 synthetic null. No files with observations are accepted.

python -I -B check.py                           exact calculation
python -I -B check.py /path/to/caller-hunts     also replay pinned functions
"""
import ast
import hashlib
import math
import sys
from fractions import Fraction as F
from pathlib import Path

STARTS = tuple(range(45, 50))
END = 95
HUNT = tuple(F(341, 4)+i for i in range(7))
PIN = {"steady.py": "c2843777cd1ec77f7b5eb8e5f522ac86679130f7ed2bd5a13abd69efa35edcf7",
       "callers.py": "45b6288a39948630d3a5523262dfde5ce48e0ad5286f993767ccdadf4ddaa5be"}


def require(ok):
    if not ok:
        raise ValueError("synthetic replay mismatch")


def flags(a):
    # The five clicks of the one row are removed. Seven unit-spaced
    # clicks remain. Any window containing all seven qualifies. Otherwise
    # it has fewer than six gaps. The two 3 s guards contain no click.
    z = a+1
    room = a >= 45 and z+45 <= END
    if not room:
        return (False,)*5
    require(all(t < a-3 or t >= z+3 for t in HUNT))
    windows = [s for s in range(END-15+1)
               if all(s <= t < s+15 for t in HUNT)]
    fore = not any(a-45 <= s and s+15 <= z+3 for s in windows)
    back = not any(a-3 <= s and s+15 <= z+45 for s in windows)
    return (room, fore, fore and any(z+3 <= s <= z+30 for s in windows),
            back, back and any(a-45 <= s and s+15 <= a-3 for s in windows))


def exact():
    ok = [a for a in range(END) if flags(a)[1]]
    require(ok == list(STARTS))
    print("start room fore fore_hit reverse reverse_hit")
    for a in STARTS:
        print(a, *map(int, flags(a)))
    hits = [a for a in ok if flags(a)[2]]
    require(hits and all(not flags(a)[3] for a in hits))
    p = F(len(hits), len(ok))
    require(p == F(4, 5))
    # On the all-hit event each of the 40 files contributes 1-p. They
    # all have pulses and none has a reverse control. Every encounter
    # contributes the same positive turn. Removing any one preserves
    # the mean, as does each bootstrap sample of encounters.
    q_file, q_turn = p**40, F(1, 2**10)
    effect = 1-p
    require(q_file <= F(1,20) and q_turn <= F(1,20) and effect > 0)
    print("All-hit excess, pulse excess, omitted-encounter minimum, lower bootstrap:",
          *([effect]*4))
    print(f"All-hit independent-file tail {float(q_file):.10f}, turn {float(q_turn):.10f}")
    print("r | lower bound from 40 hits")
    for r in (F(0), F(1,2), F(9,10), F(1)):
        bound = (r*p+(1-r)*p**4)**10
        print(r, f"{float(bound):.10f}")
    require(bound > F(1,20))
    print(f"All-hit shared-phase tail at r=1: {float(p**10):.10f}")


def pinned(directory, filename):
    src = (Path(directory)/filename).read_bytes()
    if hashlib.sha256(src).hexdigest() != PIN[filename]:
        raise ValueError("Use the pinned " + filename + " verbatim")
    return ast.parse(src)


def replay(directory):
    """Only vetted functions from two digest-locked files, no caller CLI or data."""
    import numpy as np
    # steady.py contains constants and pure geometry and time helpers.
    ns = {"np": np, "math": math}
    steady_src = pinned(directory, "steady.py")
    exec(compile(steady_src, "pinned-steady", "exec"), ns)
    nodes = []
    for node in pinned(directory, "callers.py").body:
        if isinstance(node, ast.FunctionDef) and node.name in {
                "seen", "judge", "reading", "most", "apart", "put"}:
            nodes.append(node)
        if isinstance(node, ast.Assign) and set(
                x.id for x in ast.walk(node.targets[0]) if isinstance(x, ast.Name)
        ) & {"MOVES", "FEW", "DOMINICA"}:
            nodes.append(node)
    exec(compile(ast.Module(nodes, []), "pinned-judge", "exec"), ns)
    u = ns["unit"](0., 0.)
    hit_tables = []
    for a in STARTS:
        row = dict(a=a, z=a+1, u=u, gap=.25)
        t, v, over, begun = ns["put"](np.asarray(HUNT, float),
                                     np.tile(u, (len(HUNT), 1)), [row])
        windows = ns["steady"](t, v, u, END, over, begun)
        table = ns["moved"](windows, a, 1, END)
        want = np.array([flags((a+k) % END) for k in range(END)])
        np.testing.assert_array_equal(table, want)
        require(ns["asked"]([(a, a+1, u)]).all())
        if table[0, 2]:
            hit_tables.append(table[None])
    print("Parent shifted positions checked", END*len(STARTS))
    # All starts that hit give the same input to judge after sorting.
    # No reverse record contributes in these files. Each encounter is
    # represented by four files with the same phase.
    samples = []
    for encounter in range(10):
        row = dict(fore=True, back=True, pulses=True, encounter=encounter)
        for table in hit_tables:
            _, f, m = ns["seen"]([row], table)
            require(m is None and f[0] == f[1] == f[3] == f[4] == 1)
            require(f[2].tolist() == f[5].tolist() == [0, 1, 1, 1, 1])
        samples.extend([ns["seen"]([row], hit_tables[0])]*4)
    for question in (0, 1):
        answer = ns["judge"](samples, np.random.default_rng([2152, question]))
        reading = ns["reading"](answer, question)
        require(reading == "holds" and answer["encounters"] == 10 and answer["silent"] == 40)
        values = " ".join(f"{key}={answer[key]:.4f}" for key in
                          ("more", "p", "turned", "alone", "pulses", "low"))
        print("Parent question", question+1, reading, values)

    longer_recording(ns)


def longer_recording(ns):
    """Exploratory length check added after the 95-second test."""
    import numpy as np
    length = 495
    u = ns["unit"](0., 0.)
    times, starts = [], []
    for d in range(0, 500, 100):
        starts.extend(d+a for a in STARTS)
        times.extend(d+53.25+2.5*i for i in range(13))
        times.extend(d+85.25+i for i in range(7))
        if d:
            times.extend(d-.75+i for i in range(7))
    hits = [a for a in starts if a % 100 > 45]
    for a in starts:
        row = dict(a=a, z=a+1, u=u, gap=.25)
        t, v, over, begun = ns["put"](np.array(sorted(times), float),
                                     np.tile(u, (len(times), 1)), [row])
        windows = ns["steady"](t, v, u, length, over, begun)
        table = ns["moved"](windows, a, 1, length)
        by_start = np.roll(table, a, axis=0)
        np.testing.assert_array_equal(np.flatnonzero(by_start[:, 1]), starts)
        np.testing.assert_array_equal(np.flatnonzero(by_start[:, 2]), hits)
        require(not by_start[hits, 3].any())
    print("Exploratory 495 s recording | starts, hits, reverse among hits:",
          len(starts), len(hits), 0)


if __name__ == "__main__":
    exact()
    if len(sys.argv) > 1:
        replay(sys.argv[1])
