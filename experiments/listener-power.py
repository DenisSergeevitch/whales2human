#!/usr/bin/env python3
"""Plant each test's own hypothesised effect and rerun it. See planted-following-plan.md.

Usage: python3 -I experiments/listener-power.py DIALOGUES.csv S19A_RETAGGED.csv
Needs NumPy. Planted copies live in a temporary folder that is removed afterwards.
"""
import contextlib
import csv
import hashlib
import importlib.util
import io
import math
import sys
import tempfile
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PINS = ("1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
STEPS = (0, 0.1, 0.25, 0.5, 0.75, 1)
FLOOR = 0.010  # seconds


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*args)


def planted(source, out, changes):
    """Copy the table, replacing {file line: {column: seconds}}."""
    with source.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        fields, rows = reader.fieldnames, list(reader)
    for line, values in changes.items():
        for column, value in values.items():
            rows[line - 2][column] = f"{max(FLOOR, value):.9f}"
    with out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerows(rows)
    return out


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return {line: row for line, row in enumerate(csv.DictReader(stream), 2)}


# --- quarter-step ---
def quarter_step(source, folder):
    m = load("quarter_step")
    original = [x for x in quiet(m.select, m.read(source)) if not x.disputed]
    for w in STEPS:
        path = source
        if w:
            path = planted(source, folder / "q.csv", {
                x.target.row: {"ICI1": (x.target.gap + w * (x.a.gap - x.base)) / 1000} for x in original})
            m.SHA = digest(path)
        trials = [x for x in quiet(m.select, m.read(path)) if not x.disputed]
        daily = m.groups(trials, lambda x: x.date)
        effects = [mean(x.gain() for x in rows) for rows in daily.values()]
        gain = mean(effects)
        tail = sum(sum(a * b for a, b in zip(effects, s)) >= sum(effects) - 1e-9
                   for s in product([-1, 1], repeat=len(effects))) / 2 ** len(effects)
        null, movable = {}, []
        for block in m.groups(trials, lambda x: (x.a.rec, x.a.role)).values():
            if len(block) > 1:
                movable += block
                for x in block:
                    null[x.b.row] = mean(x.loss(m.quarter(x.base, y.a.gap)) for y in block)
        blocks = m.groups(movable, lambda x: x.date).values()
        real = mean(mean(x.loss(m.quarter(x.base, x.a.gap)) for x in rows) for rows in blocks)
        moved = mean(mean(null[x.b.row] for x in rows) for rows in blocks)
        ok = (len(effects) >= 5 and gain >= 2 and tail <= 0.05 and real < moved
              and all((sum(effects) - e) / (len(effects) - 1) > 0 for e in effects))
        yield w, f"{gain:+.3f} ms", ok, f"n={len(trials)} tail={tail:.3f}"


# --- gap-change ---
def run_gap_change(path):
    """gap_change.py is a top-level script: run its text with the checksum of this copy."""
    text = (HERE / "gap_change.py").read_text()
    assert PINS[0] in text
    code = compile(text.replace(PINS[0], digest(path)), "gap_change.py", "exec")
    out, argv = io.StringIO(), sys.argv
    sys.argv = ["gap_change.py", str(path)]
    try:
        with contextlib.redirect_stdout(out):
            exec(code, {"__name__": "gap_change_run"})
    finally:
        sys.argv = argv
    buffer, triples, daily, equal = None, set(), {}, {}
    for line in out.getvalue().splitlines():
        parts = line.split()
        if parts[0].startswith("sw0") and len(parts) == 2:
            tag, buffer = parts[0], float(parts[1])
        elif parts[0].isdigit() and len(parts) == 8:
            triples.add(tuple(map(int, parts[:3])))
        elif parts[0] == "MAE":
            daily[buffer, tag] = list(map(float, parts[1:]))
        elif parts[:2] == ["equal", "dates"]:
            equal[buffer] = list(map(float, parts[2:]))
    return triples, daily, equal


def gap_change(source, folder):
    rows = table(source)

    def change(line):
        return float(rows[line]["ICI2"]) - float(rows[line]["ICI1"])

    triples, _, _ = run_gap_change(source)
    for w in STEPS:
        path = source
        if w:
            path = planted(source, folder / "g.csv", {
                c: {"ICI2": float(rows[c]["ICI2"]) + w * (change(b) - change(a))} for a, b, c in triples})
        now, daily, equal = run_gap_change(path)
        # columns: repeat, halfway, rotated, zero-shrink
        ok = (equal[0][0] - equal[0][1] >= 1 and len(daily) == 4
              and all(v[0] > v[1] for v in daily.values())
              and all(v[1] < v[2] and v[1] < v[3] for v in equal.values()))
        yield w, f"{equal[0][0] - equal[0][1]:+.3f} ms", ok, f"n={len(now)}"


# --- partner shape ---
def partner_shape(source, folder):
    m = load("partner_shape")

    def analyse(path):
        marks = m.read(path)
        rows, _ = m.select(marks, m.disputed(marks))
        return rows

    original, values = analyse(source), table(source)
    for w in STEPS:
        path = source
        if w:
            path = planted(source, folder / "p.csv", {
                r["b"]: {k: float(values[r["b"]][k]) * math.exp(w * r["f"][-1]) for k in ("ICI3", "ICI4")}
                for r in original})
            m.SHA = digest(path)
        rows = analyse(path)
        scores = m.forecast(rows)
        largest = min(m.Counter(r["day"] for r in rows).items(), key=lambda a: (-a[1], a[0]))[0]
        refit = m.summarize(m.forecast([r for r in rows if r["day"] != largest]))
        rotation = m.summarize(m.forecast(m.rotate(rows), True))
        full = m.summarize(scores)
        controls = [m.summarize([r for r in scores if r[k]]) for k in ("two", "lag", "ended", "disjoint")]
        avg, turned = full["dates_mean"], rotation["dates_mean"]
        gain = avg["gain"]
        ok = (full["n"] >= 40 and gain > 0 and full["relative"] >= 0.05
              and full["tail"][0] / full["tail"][1] <= 0.05 and min(full["omit"].values()) > 0
              and refit["dates_mean"]["gain"] > 0 and avg["F"] < avg["H"] and avg["F"] < avg["repeat"]
              and all(c and c["dates_mean"]["gain"] > 0 for c in controls)
              and rotation["n"] >= 20 and rotation["days"] >= 3
              and turned["F"] < turned["C"] and turned["F"] < turned["R"])
        yield w, f"{gain:+.6f}", ok, f"n={full['n']} relative={full['relative']:+.3f}"


# --- third gap ---
def third_gap(source, folder):
    m = load("third_gap")

    def analyse(path):
        pool, tests = quiet(m.screen, m.read(path))
        return pool, tests, m.baseline(pool, tests)

    _, tests, base = analyse(source)
    values = table(source)
    pulls = {}
    for r in tests:
        if r.ratio is not None and r.lead >= 20 * m.MS:
            cue = sum(r.b.gaps[:2]) / (2 * m.MS) * r.ratio
            pulls[r.b.key] = (cue - base[r.b.key]) / 1000
    for w in STEPS:
        path = source
        if w:
            path = planted(source, folder / "t.csv", {
                key: {"ICI3": float(values[key]["ICI3"]) + w * pull} for key, pull in pulls.items()})
            m.SHA = digest(path)
        pool, tests, base = analyse(path)
        n, usable, dates, b, cue, turned, repeat = m.evaluate(tests, base)
        by_tag = [m.evaluate([r for r in tests if r.b.tag == t], base) for t in {r.b.tag for r in tests}]
        checks = [m.evaluate(tests, base, g) for g in (0, 50, 100, 200)]
        checks.append(m.evaluate([r for r in tests if not r.clash], base))
        for tag in m.TAGS:
            subset = [r for r in tests if r.b.tag != tag]
            checks += [m.evaluate(subset, base), m.evaluate(subset, m.baseline(pool, subset, tag))]
        ok = (usable >= 30 and dates >= 3 and b - cue >= 1 and turned - cue >= 1 and repeat > cue
              and 2 * sum(x[3] > x[4] for x in by_tag) >= len(by_tag)
              and all(x[3] > x[4] for x in checks))
        yield w, f"{b - cue:+.3f} ms", ok, f"updates={usable} base={b:.3f} cue={cue:.3f}"


def main(dialogues, retagged):
    paths = Path(dialogues).resolve(), Path(retagged).resolve()
    for path, pin in zip(paths, PINS):
        if digest(path) != pin:
            raise SystemExit(f"input checksum differs: {path.name}")
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        for label, test, source in (("quarter-step", quarter_step, paths[0]),
                                    ("gap-change", gap_change, paths[0]),
                                    ("partner-shape", partner_shape, paths[0]),
                                    ("third-gap", third_gap, paths[1])):
            print(f"\n{label}")
            for w, gain, ok, note in test(source, folder):
                print(f"  w={w:<4} gain={gain:>12}  all conditions={'PASS' if ok else 'fail'}  {note}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
