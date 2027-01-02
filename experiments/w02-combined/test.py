"""Synthetic check of two conditions in T-1576. No holder input or change to its rule."""

import csv
import datetime as dt
import hashlib
import importlib.util
import io
from contextlib import redirect_stdout
from fractions import Fraction
from functools import lru_cache
from itertools import chain
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

RUNNER = Path(__file__).resolve().parents[1] / "w02-steward/w02_steward.py"
SHA = "e14655b0b9788ffb8f9441f2d742786ca6f75b42296ad55b830980ff6a73cf64"


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def load_runner():
    require(hashlib.sha256(RUNNER.read_bytes()).hexdigest() == SHA, "runner changed")
    spec = importlib.util.spec_from_file_location("steward", RUNNER)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    return runner


def exact(n, fast, a, b):
    """a, b are the fast and slow counts away. One distinct date per original trip."""
    slow, away = n - fast, a + b
    correct = a + slow - b
    gap = Fraction(a, fast) - Fraction(b, slow)
    p = Fraction(sum(comb(fast, j) * comb(slow, away - j)
                     for j in range(a, min(away, fast) + 1)), comb(n, away))
    held = (n >= 10 and min(fast, slow) >= 3 and 5 * correct >= 4 * n
            and 2 * gap >= 1 and 20 * p <= 1)
    return held, correct, gap, p


def scan(runner):
    @lru_cache(None)
    def program(n, fast, a, b):
        # Extra numerical check after seeing the witness. Only summary fields
        # and >=3 dates matter here. Linkage is tested separately on files.
        sample = [{"fast": int(i < fast), "away": int(i < a or fast <= i < fast + b), "date": i}
                  for i in range(n)]
        return runner.verdict(sample) == "HELD"

    witness = None
    totals = [0, 0, 0, 0, 0]
    disagreements = 0
    print("Distinct, tables, pass separately, fail together, runner separately, runner fail together")
    for n in range(20, 31):
        total = separate = failed = 0
        runner_pass = runner_fail = 0
        for fast in range(3, n - 2):
            for a in range(1, fast + 1):
                for b in range(n - fast):
                    total += 1
                    tests = [(n + 1, fast + 1, a + 1, b),       # all
                             (n, fast + 1, a + 1, b),           # omit flagged slow return
                             (n + 1, fast + 1, a + 1, b + 1),   # count it wrong
                             (n, fast, a, b)]                   # count shared once
                    runner_separate = all(program(*case) for case in tests)
                    runner_joint_fail = runner_separate and not program(n, fast, a, b + 1)
                    if runner_separate:
                        runner_pass += 1
                        runner_fail += runner_joint_fail
                    passed = all(exact(*case)[0] for case in tests)
                    joint_fail = passed and not exact(n, fast, a, b + 1)[0]
                    disagreements += (passed, joint_fail) != (runner_separate, runner_joint_fail)
                    if not passed:
                        continue
                    separate += 1
                    if joint_fail:
                        failed += 1
                        if witness is None:
                            witness = (n, fast, a, b)
        counts = [total, separate, failed, runner_pass, runner_fail]
        print(n, *counts)
        totals = [x + y for x, y in zip(totals, counts)]
    print("Total", *totals)
    print("Tables with different decisions", disagreements)
    require(witness is not None, "no witness in the planned family")
    print("First witness (distinct, fast, fast away, slow away)", witness)
    return witness


def files(folder, table, mode, second):
    n, fast, a, b = table
    metadata, calls = [], []
    for i in chain(range(n), [0] if second else []):
        partner = i == 0 and len(calls) == n
        key = "B" if partner else f"A{i:02}"
        day = dt.date(2001, 1, 1) + dt.timedelta(days=3 * i)
        metadata.append((key, day, key + ".csv", 1, 0))
        gap = ".11" if partner else ".1" if i < fast else ".2"
        calls.append((key, "call_" + key, 1, 150 if partner else 120, " ".join([gap] * 4)))
        fault = i == fast + b
        away = i < a or fast <= i < fast + b or (fault and mode != "genuine")
        with (folder / (key + ".csv")).open("w") as trace:
            print("depth_m", file=trace)
            for t in range(1801):
                depth = max(0, min(t - 20, 150, 1660 - t))
                if not away:
                    depth = min(depth, max(0, abs(t - 700) - 50))
                if fault and mode == "planted" and 600 <= t <= 604:
                    depth = 0
                print(depth, file=trace)
    for name, header, rows in (
        ("tags", "tag date depth_file fs_hz clock_offset_s", metadata),
        ("codas", "tag coda_id wearer start_s ici_s", calls),
    ):
        with (folder / (name + ".csv")).open("w", newline="") as handle:
            csv.writer(handle).writerows([header.split(), *rows])


def combined(runner, result):
    """Supplement on the scored representatives. No extra vote from any shared descent."""
    scored_once = result["once_scored"]
    return runner.against(scored_once, [])


def consider(runner, table, mode, second=True):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        files(folder, table, mode, second)
        inventory = runner.run(folder, outcomes=False)
        res = runner.run(folder, outcomes=True)
    require(inventory["hashes"] == res["hashes"], "files changed between steps")
    require(runner.request(inventory)[0] and runner.request(res)[0], "request")
    require(not res["undetermined"] and not res["excluded"], "unexpected exclusion")
    require(res["links"]["linked trip pairs"] == int(second), "shared link")
    require(res["faults"]["flagged"] == (mode == "planted"), "flag")
    conditions = runner.proposal(res)
    require(len(conditions) == 8, "proposal changed")
    print(f"\n{mode} second tag {second}, conditions {sum(bool(v) for _, v in conditions)}/8")
    # Extra control. A proposal count and a warning-free inventory are different checks.
    warnings = io.StringIO()
    with redirect_stdout(warnings):
        runner.inventory(inventory)
    count = warnings.getvalue().count("WARNING:")
    print(" inventory warnings", count)
    require(count == (2 if mode == "planted" else 0), "warning count")
    if mode == "planted" and second:
        for condition, met in conditions:
            print(" ", condition, bool(met))
    events = res["events"]
    joint = combined(runner, res)
    cases = {"all": events,
             "omit jump": [e for e in events if not e["jump"]],
             "flag wrong": runner.against(events, []),
             "once": res["once_scored"],
             "once + flag wrong": joint}
    for label, sample in cases.items():
        a, fast, b, slow, right, p, gap = runner.summary(sample)
        n = len(sample)
        held, score, delta, prob = exact(n, fast, a, b)
        verdict = runner.verdict(sample)
        require((held, score) == (verdict == "HELD", right), label)
        require(abs(float(delta) - gap) < 1e-12 and abs(float(prob) - p) < 1e-12, label)
        print(f" {label:18} {right:2}/{n} right  {a}/{fast} vs {b}/{slow} away  "
              f"gap={gap:.6f}  p={p:.7f}  {verdict}")
    return all(v for _, v in conditions), runner.verdict(joint) == "HELD"


if __name__ == "__main__":
    code = load_runner()
    example = scan(code)
    require(consider(code, example, "planted") == (True, False), "not reproduced")
    require(consider(code, example, "genuine") == (True, True), "clean agreement")
    require(consider(code, example, "underlying") == (False, False), "underlying depth")
    require(consider(code, example, "planted", False) == (False, False), "omitting second tag")
    print("\nAll synthetic checks passed")
