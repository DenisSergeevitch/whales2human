"""Both repairs at once: listed types as kinds and caller numbers that hold inside one conversation only. Plan: plan.md, last section.

Usage: python3 -I experiments/listed-types/both.py sperm-whale-dialogues.csv retag.csv TEST READING [listed | rule] [--draws N]
TEST: setting (T-1560), switch (T-1752), memory (T-1530), arrow (Dominica row of T-1751)
READING: file (as it is), numbers (every number but 1, the wearer, renewed in each conversation), talk (a conversation in place of a file)
--draws N: only for switch and arrow, as many cuts at other places, N times. Both inputs are checked by SHA-256. Needs NumPy."""
import atexit
import contextlib
import hashlib
import io
import pathlib
import re
import sys
import tempfile
from collections import defaultdict

import numpy as np

here = pathlib.Path(__file__).resolve().parents[1]
talk, table, test, reading = sys.argv[1:5]
names = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] in ("listed", "rule") else "listed"
draws = int(sys.argv[sys.argv.index("--draws") + 1]) if "--draws" in sys.argv else 0


def head(path, stop, argv):
    """The first part of an older program, up to a line."""
    text = path.read_text(encoding="utf-8")
    assert text.count(stop) == 1
    keep, sys.argv, space = sys.argv, [str(path), *argv], {"__file__": str(path), "__name__": "head"}
    exec(compile(text.split(stop)[0], str(path), "exec"), space)
    sys.argv = keep
    return space


cuts = head(here / "by-conversation" / "run.py", "\nmany = ", [talk, table])           # finds the conversation of every call
listed = head(here / "listed-types" / "rerun.py", "\natexit.register", ["guy_coda_type", table, "joint_switch.py"])
calls, files = cuts["calls"], cuts["files"]


def moved(rng):
    """The same number of cuts in each file, turned to other calls. Reading as asked for."""
    out = [dict(c) for c in cuts["cut"](rng)]
    if reading == "numbers":
        for c, old in zip(out, calls):
            part = c["REC"].rsplit(":", 1)[1] if ":" in c["REC"] else None
            c["REC"] = old["REC"]
            if part is not None and int(float(old["Whale"])) != 1:
                c["Whale"] = str(1000 * (int(part) + 1) + int(float(old["Whale"])))
    return out


def run(rows):
    """One old program on one table. Only the name of a call and the expected checksum differ."""
    sys.path.insert(0, str(here))
    home = cuts["load"]({"setting": "agreement_scale", "switch": "agreement_scale", "memory": "call_memory", "arrow": "order_arrow"}[test])
    rule = "form" if test == "arrow" else "kind"
    old = getattr(home, rule)
    if names == "listed":
        setattr(home, rule, lambda g, *how: listed["listed"](g, old(g, *how)))
    if test == "arrow":
        home.read = lambda path, which: rows
        a = home.Arrow(blocks := home.dominica(None))
        x, p, q, _ = a.test(1000 if draws else 10000, np.random.default_rng(1))
        print(f"T-1751 Dominica: {len(blocks)} blocks, {sum(k[4].sum() for k in a.parts):.0f} unlike neighbors, {50 + 50 * x:.1f}% right, chance up to {50 + 50 * q:.1f}%, p {p:.4f}")
        return
    with cuts["file"](rows) as path:
        home.SHA = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
        sys.modules["agreement_scale"] = home
        program = cuts["load"]("joint_switch") if test == "switch" else home
        if draws:
            s = program.Steps(r := program.load(path))
            code = np.unique([c["kind"] for c in r], return_inverse=True)[1]
            print(f"joint change: correlation {s.score(code)[0][0]:+.3f}; {s.pairs.shape[1]} pairs")
            return
        sys.argv = [test, "--dialogues", path] + (["--turns", "400"] if test == "memory" else [])
        program.main()


version = {"file": lambda: calls, "numbers": cuts["renamed"], "talk": cuts["cut"]}[reading]
print(f"{test}, reading: {reading}, kinds: {names}" + (f", {draws} draws of cuts elsewhere" if draws else ""))
if draws:
    got = []
    for seed in range(draws):
        with contextlib.redirect_stdout(io.StringIO()) as text:
            run(moved(np.random.default_rng(seed)))
        got.append(float(re.search(r"correlation ([+-][.\d]+)|([.\d]+)% right", text.getvalue()).group(1 if test == "switch" else 2)))
    got.sort()
    print(f"mean {np.mean(got):+.3f}, from {got[0]:+.3f} to {got[-1]:+.3f}, middle nine tenths {got[draws // 20]:+.3f} to {got[-1 - draws // 20]:+.3f}")
else:
    run(version())
if names == "listed":
    print("names:", dict(listed["count"]))
