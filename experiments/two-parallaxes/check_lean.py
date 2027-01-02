"""Clean SDK-only check of the declared types, axioms, kernel replay, and negative control."""

import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SHA = {
    "Blake": "4ebff98661b3f24c0c72743fb0ecdbb9a6e1ef53035904c9211163c73648b52e",
    "CheckBlake": "11ab9757aa3ba60acc5237733274c0b2186483b91b3d00da7fb5a6c86dd1829f",
}
NAMES = tuple(
    "Blake." + s
    for s in (
        "contraction",
        "direct",
        "coupling",
        "finite",
        "both",
        "forward",
        "reverse",
        "delayPair",
    )
)
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def audit(text):
    reports = []
    rx = r"'([A-Za-z0-9_.]+)' (?:depends on axioms:\s*\[([^\]]+)\]|does not depend on any axioms)"
    for m in re.finditer(rx, text):
        names = [a.strip() for a in m[2].split(",")] if m[2] else []
        if len(names) != len(set(names)) or set(names) != ALLOWED:
            raise ValueError("Unexpected set of axioms")
        reports.append(m[1])
    if re.sub(rx, "", text).strip() or tuple(reports) != NAMES:
        raise ValueError("Malformed or missing Lean report")


def verify(path):
    sdk = path.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="Blake timing ") as work:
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
                assert y.is_relative_to(sdk.parent / "lib/lean") or y == temp / "Blake.olean"
            output = run("lean", "-j1", "-o", mod + ".olean", name)
            if mod == "Blake":
                assert not output.strip()
            else:
                audit(output)
                print(output.strip())
        lines = run("leanchecker", "-v", *SHA).splitlines()
        assert sorted(lines) == sorted("replaying " + s for s in SHA)
        print(*lines, sep="\n")
        # The type probe above is independent of the proof body. Test one
        # deliberately stronger conclusion, leaving all axiom queries intact.
        check = (temp / "CheckBlake.lean").read_text()
        needle = "41 ≤ 100*(t+b-a) := Blake.both"
        assert check.count(needle) == 1
        (temp / "FalseThreshold.lean").write_text(check.replace(needle, needle.replace("41", "42")))
        output = run("lean", "-j1", "FalseThreshold.lean", bad=True)
        assert output.count("error:") == 1 and "error: Type mismatch" in output
        got, wanted = output.split("but is expected to have type")
        assert "Blake.both" in got and "41 ≤ 100 * (U + b - a)" in got
        assert "42 ≤ 100 * (t + b - a)" in wanted
        print("Negative signature control (42 instead of 41) rejected by type mismatch.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify(Path(sys.argv[1]))
