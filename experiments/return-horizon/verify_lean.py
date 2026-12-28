"""Exact Lean 4.33.1 theorem contracts, axioms and two mutation controls."""

import os
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

NAMES = "brier flip square point rowBound summed ceiling safeFactor".split()
AX = "'Horizon.{}' depends on axioms: [propext, Classical.choice, Quot.sound]"
SHA = "f3a670847b92dabea77b24fe32fdb8320ee4bc05cfbc4ab1cda835d8a5bd6ad2"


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
    src = (root / "Horizon.lean").read_text()
    chk = (root / "CheckHorizon.lean").read_text()
    expected = (root / "lean-expected.txt").read_text()
    assert sha256(src.encode()).hexdigest() == SHA
    assert not re.search(r"\b(sorry|admit|axiom|unsafe|native_decide|implemented_by)\b", src + chk)
    for op in ("check", "print axioms"):
        assert re.findall("^#" + op + r" Horizon\.(\w+)$", chk, re.M) == NAMES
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

        assert compile("Horizon", src) == ""
        output = compile("CheckHorizon", chk)
        check_text(output, expected)
        replay = run("leanchecker", "-v", "Horizon", "CheckHorizon")
        assert sorted(replay.splitlines()) == ["replaying CheckHorizon", "replaying Horizon"]
        if "--fresh" in sys.argv:
            for name in ("Horizon", "CheckHorizon"):
                assert (
                    run("leanchecker", "-v", "--fresh", name).strip()
                    == "replaying " + name + " with --fresh"
                )
        statement = "(mass : total (fun _ => 1) xs = 1) :"
        assert src.count(statement) == 1
        negative = src.replace(statement, statement[:-1] + "(_extra : True) :")
        assert compile("Mutant", negative) == ""
        (folder / "Bad.lean").write_text(chk.replace("import Horizon", "import Mutant"))
        rejected = run("lean", "-j1", "Bad.lean", negative=True)
        assert "type mismatch" in rejected.lower() and "Horizon.ceiling" in rejected
        assert "True →" in rejected and rejected.count("error:") == 1
        assert [r for r in rejected.splitlines() if "depends on axioms" in r] == [
            AX.format(n) for n in NAMES
        ]
        for bad in (rejected, output.replace(AX.format("flip"), AX.format("square"))):
            try:
                check_text(bad, expected)
            except ValueError:
                continue
            raise AssertionError("bad proof log accepted")
    print(
        "Lean 4.33.1, 8 contracts, kernel replay, extra assumption and duplicate axiom line rejected"
    )
    print("source", SHA)
    print("axioms: propext, Classical.choice, Quot.sound")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
