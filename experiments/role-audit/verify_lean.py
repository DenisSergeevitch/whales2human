"""Lean 4.33.1 signature and replay checks adapted from the T-3814 harness."""

import os
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

NAMES = "budget fivePercent".split()
AX = "'RoleAudit.{}' depends on axioms: [propext, Classical.choice, Quot.sound]"
SHA = "c640bd633fe10d61bf1c6a857a7087e884857ddc121fdd52688a2d2efd9f6417"


def check_text(actual, expected):
    if actual != expected or [r for r in actual.splitlines() if "depends on axioms" in r] != [
        AX.format(n) for n in NAMES
    ]:
        raise ValueError("incorrect contract transcript")


def main(sdk):
    if not __debug__:
        raise RuntimeError("run without -O")
    root = Path(__file__).resolve().parent
    sdk = sdk.resolve()
    src = (root / "RoleAudit.lean").read_text()
    chk = (root / "CheckRoleAudit.lean").read_text()
    expected = (root / "lean-expected.txt").read_text()
    assert sha256(src.encode()).hexdigest() == SHA
    assert not re.search(
        r"\b(sorry|admit|axiom|unsafe|native_decide|implemented_by)\b", src + chk
    )
    for op in ("check", "print axioms"):
        assert re.findall("^#" + op + r" RoleAudit\.(\w+)$", chk, re.M) == NAMES
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        env = dict(
            PATH=str(sdk) + os.pathsep + "/usr/bin:/bin",
            HOME=tmp,
            LEAN_PATH=tmp,
            TMPDIR=tmp,
            LC_ALL="en_US.UTF-8",
        )

        def run(tool, *args, negative=False):
            r = subprocess.run(
                [str(sdk / tool), *args],
                capture_output=True,
                text=True,
                env=env,
                cwd=folder,
                timeout=480,
            )
            output = r.stdout + r.stderr
            if "PANIC at" in output or (r.returncode != 0) != negative:
                raise RuntimeError(str(r.returncode) + "\n" + output)
            return output

        version = run("lean", "--version")
        assert "4.33.1" in version and "819816b2e0a3" in version

        def compile(name, body):
            (folder / (name + ".lean")).write_text(body)
            return run("lean", "-j1", "-o", name + ".olean", name + ".lean")

        assert compile("RoleAudit", src) == ""
        output = compile("CheckRoleAudit", chk)
        check_text(output, expected)
        replay = run("leanchecker", "-v", "RoleAudit", "CheckRoleAudit")
        assert sorted(replay.splitlines()) == [
            "replaying CheckRoleAudit",
            "replaying RoleAudit",
        ]
        if "--fresh" in sys.argv:
            for name in ("RoleAudit", "CheckRoleAudit"):
                assert (
                    run("leanchecker", "-v", "--fresh", name).strip()
                    == "replaying " + name + " with --fresh"
                )
        statement = "(mass : total panels w = 1)"
        assert src.count(statement) == 1
        negative = src.replace(statement, statement + " (_extra : True)")
        assert compile("Mutant", negative) == ""
        (folder / "Bad.lean").write_text(chk.replace("import RoleAudit", "import Mutant"))
        rejected = run("lean", "-j1", "Bad.lean", negative=True)
        assert "type mismatch" in rejected.lower() and "RoleAudit.budget" in rejected
        assert "True →" in rejected and rejected.count("error:") == 1
        assert [r for r in rejected.splitlines() if "depends on axioms" in r] == [
            AX.format(n) for n in NAMES
        ]
        for bad in (
            rejected,
            output.replace(AX.format("budget"), AX.format("fivePercent")),
            output.replace(AX.format("budget") + "\n", ""),
            output.replace("panels w = 1", "panels w = 0"),
        ):
            try:
                check_text(bad, expected)
            except ValueError:
                continue
            raise AssertionError("bad proof log accepted")
    print(
        "Lean 4.33.1, 2 contracts, kernel replay, extra assumption and duplicate axiom line rejected"
    )
    print("source", SHA)
    print("axioms: propext, Classical.choice, Quot.sound")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
