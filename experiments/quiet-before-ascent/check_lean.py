"""Clean SDK-only check of the declared types, axioms, kernel replay, and negative control."""

import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
# SDK harness adapted from our earlier two-parallaxes check (T-4953).
SHA = {
    "RiseWarning": "dc82a3401967b51a451d4dfddeb5e3224e4ebc0636931d7a913d24b9e46cd076",
    "Terminal": "9791e7d80ea72bfcfe1691cb694789b7094d300c787f4d9db42617b7163a7f01",
    "CheckRise": "aa572cec29c0fbd48c86c27355566a300447d5b37a0e3834a854b23b011a92a4",
}
NAMES = tuple(
    "RiseWarning." + n
    for n in ["charge", "split", "attained", "ceiling", "noGain", "positive", "one", "limit"]
)
NAMES += tuple(
    "Terminal." + q
    for q in [
        "discount",
        "values",
        "underBudget",
        "losses",
        "seven",
        "dateLoss",
        "dateBudget",
        "disjoint",
        "point",
        "chain",
    ]
)
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def audit(text):
    reports = []
    rx = r"'([A-Za-z0-9_.]+)' (?:depends on axioms:\s*\[([^\]]+)\]|does not depend on any axioms)"
    for m in re.finditer(rx, text):
        names = [a.strip() for a in m[2].split(",")] if m[2] else []
        if len(names) != len(set(names)) or not set(names) <= ALLOWED:
            raise ValueError("Unexpected set of axioms")
        reports.append(m[1])
    if re.sub(rx, "", text).strip() or tuple(reports) != NAMES:
        raise ValueError("Malformed or missing Lean report")


def verify(path):
    sdk = path.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="RiseWarning timing ") as work:
        temp = Path(work)
        env = dict(
            PATH=str(sdk) + os.pathsep + "/usr/bin:/bin",
            HOME=work,
            TMPDIR=work,
            LEAN_PATH=work,
            LEAN_SYSROOT=str(sdk.parent),
            LC_ALL="C",
        )

        def run(*args, bad=False):
            job = subprocess.run(
                [str(sdk / args[0]), *args[1:]],
                cwd=temp,
                env=env,
                capture_output=True,
                timeout=180,
                text=True,
            )
            out = job.stdout + job.stderr
            if (job.returncode != 0) != bad or re.search(
                "panic|sorryAx|warning:|uncaught exception", out, re.I
            ):
                raise ValueError(out)
            return out

        version = run("lean", "--version")
        if "4.33.1" not in version or "819816b2e0a3bf405af45ae5c7af2491d8f5bee6" not in version:
            raise ValueError(version)
        print(version.strip())
        for mod, pin in SHA.items():
            name = mod + ".lean"
            s = (HERE / name).read_bytes()
            assert hashlib.sha256(s).hexdigest() == pin
            assert not re.search(rb"\b(?:sorry|admit|unsafe|axiom|native_decide)\b", s)
            (temp / name).write_bytes(s)
            for x in run("lean", "--deps", name).splitlines():
                y = Path(x).resolve()
                assert y.is_relative_to(sdk.parent / "lib/lean") or y in (
                    temp / "RiseWarning.olean",
                    temp / "Terminal.olean",
                )
            output = run("lean", "-j1", "-o", mod + ".olean", name)
            if mod != "CheckRise":
                assert not output.strip()
            else:
                audit(output)
                print(output.strip())
        lines = run("leanchecker", "-v", *SHA).splitlines()
        assert sorted(lines) == sorted("replaying " + s for s in SHA)
        print(*lines, sep="\n")
        # The type probe above is independent of the proof body. Test one
        # deliberately stronger conclusion, leaving all axiom queries intact.
        check = (temp / "CheckRise.lean").read_text()
        needle = "11*H ≤ 5*N := RiseWarning.ceiling"
        assert check.count(needle) == 1
        (temp / "FalseThreshold.lean").write_text(
            check.replace(needle, needle.replace("11*H", "12*H"))
        )
        output = run("lean", "-j1", "FalseThreshold.lean", bad=True)
        assert output.count("error:") == 1 and "error: Type mismatch" in output, output
        assert (
            "11 * H ≤ 5 * N" in output
            and "12 * H ≤ 5 * N" in output
            and "RiseWarning.ceiling" in output
        ), output
        print("Strong false claim 5/12 rejected at the expected type.")
        change = "(Terminal.fees.take 28).sum = 296 := Terminal.values"
        assert check.count(change) == 1
        (temp / "FalseBudget.lean").write_text(check.replace(change, change.replace("296", "295")))
        output = run("lean", "-j1", "FalseBudget.lean", bad=True)
        assert (
            output.count("error:") == 1
            and "error: Type mismatch" in output
            and "295" in output
            and "296" in output
        ), output
        print("Wrong price 295 rejected at the expected type.")
        bound = "35 ≤ n ∧ 210 ≤ cost :="
        assert check.count(bound) == 1
        (temp / "TooManyChecks.lean").write_text(check.replace(bound, bound.replace("210", "211")))
        output = run("lean", "-j1", "TooManyChecks.lean", bad=True)
        assert (
            output.count("error:") == 1
            and "error: Type mismatch" in output
            and "210" in output
            and "211" in output
            and "Terminal.dateBudget" in output
        ), output
        print("Overstated minimum 211 rejected at the expected type.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify(Path(sys.argv[1]))
