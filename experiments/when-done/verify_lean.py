"""Verify the stated contracts and kernel replay under Lean 4.33.1."""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import re
import subprocess

ROOT = Path(__file__).resolve().parent
NAMES = ("lower", "gap_nonneg", "split", "floorBound")


def main(sdk, fresh):
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    sdk = sdk.resolve()
    with TemporaryDirectory() as temp:
        cwd = Path(temp)
        env = dict(
            HOME=temp,
            PATH=str(sdk) + os.pathsep + "/usr/bin:/bin",
            LEAN_PATH=temp,
            LC_ALL="en_US.UTF-8",
            TMPDIR=temp,
        )

        def command(tool, *options, negative=False):
            p = subprocess.run(
                [str(sdk / tool), *options],
                cwd=cwd,
                env=env,
                text=True,
                capture_output=True,
                timeout=360,
            )
            text = p.stdout + p.stderr
            if "PANIC" in text or "sorryAx" in text or p.stderr:
                raise RuntimeError(text)
            if negative:
                assert p.returncode == 1 and text.count("error: Type mismatch") == 1
                assert "True →" in text and "but is expected to have type" in text
            elif p.returncode != 0:
                raise RuntimeError(text)
            return text

        version = command("lean", "--version").strip()
        assert "4.33.1" in version and "819816b2e0a3" in version
        theory = (ROOT / "Endpoint.lean").read_text()
        check = (ROOT / "CheckEndpoint.lean").read_text()
        assert not re.search(
            r"\b(sorry|admit|axiom|unsafe|native_decide|implemented_by)\b",
            theory + check,
        )
        for kind in ("check", "print axioms"):
            assert re.findall(r"^#" + kind + r" Endpoint\.(\w+)$", check, re.M) == list(
                NAMES
            )
        (cwd / "Endpoint.lean").write_text(theory)
        (cwd / "CheckEndpoint.lean").write_text(check)

        def compile_module(name):
            return command("lean", "-j1", "-o", name + ".olean", name + ".lean")

        assert compile_module("Endpoint") == ""
        text = compile_module("CheckEndpoint")
        expected = (ROOT / "lean-expected.txt").read_text()
        assert text == expected
        ax = [
            f"'Endpoint.{n}' depends on axioms: [propext, Classical.choice, Quot.sound]"
            for n in NAMES
        ]
        assert [line for line in text.splitlines() if "axioms" in line] == ax
        mods = ["Endpoint", "CheckEndpoint"]
        replay = command("leanchecker", "-v", *mods)
        assert sorted(replay.splitlines()) == sorted("replaying " + m for m in mods)
        if fresh:
            for m in mods:
                assert (
                    command("leanchecker", "-v", "--fresh", m).strip()
                    == "replaying " + m + " with --fresh"
                )
        # A statement requiring even a trivially true extra hypothesis is a different contract.
        stmt = "theorem split (rows : List Cell) :"
        assert theory.count(stmt) == 1
        (cwd / "Negative.lean").write_text(
            theory.replace(stmt, stmt[:-1] + "(_extra : True) :")
        )
        assert compile_module("Negative") == ""
        (cwd / "BadContract.lean").write_text(
            check.replace("import Endpoint", "import Negative")
        )
        rejected = command("lean", "-j1", "BadContract.lean", negative=True)
        assert [
            line for line in rejected.splitlines() if "axioms" in line
        ] == ax and rejected != expected
        return dict(
            lean="4.33.1",
            commit="819816b2e0a3",
            axioms=ax,
            replayed=mods,
            fresh=fresh,
            negative_signature_rejected=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sdk_bin", type=Path)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    print(json.dumps(main(args.sdk_bin, args.fresh), indent=2))
