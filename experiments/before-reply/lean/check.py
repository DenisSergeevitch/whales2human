"""Replay exactly eight rational implications. Adapted from the T-3814 checks."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

MODULES = {
    "Sweep": (
        "caller slants contract timeLimit",
        "(prior : U+m*b-s ≤ 1450*dt+e)",
        "d3d70ceb7de5bfd263007aa0063d2225882256cc532b94cfaf39820bf27a5774",
    ),
    "Transfer": (
        "order displacement range budget",
        "(limit : (floors.filter (fun r => !r.2)).length ≤ f)",
        "ea8027c298ce2f98dbdee90b733aae47a8552891e96a241c4b79da840cdf0845",
    ),
}


def check(sdk, prefix, fresh):
    root = Path(__file__).resolve().parent
    name = prefix + "Guard"
    test = "Check" + name
    targets, needle, digest = MODULES[prefix]
    goals = [name + "." + k for k in targets.split()]
    ax = [f"'{g}' depends on axioms: [propext, Classical.choice, Quot.sound]" for g in goals]
    src = (root / (name + ".lean")).read_text()
    chk = (root / (test + ".lean")).read_text()
    expected = (root / (prefix.lower() + "-expected.txt")).read_text()
    assert sha256(src.encode()).hexdigest() == digest
    assert not re.search(
        r"\b(sorry|admit|axiom|unsafe|native_decide|implemented_by)\b", src + chk
    )
    for op in ("check", "print axioms"):
        assert re.findall("^#" + op + r" ([.\w]+)$", chk, re.M) == goals

    def accepted(text):
        return (
            text == expected
            and [r for r in text.splitlines() if "depends on axioms" in r] == ax
        )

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
            p = subprocess.run(
                [str(sdk / tool), *args],
                cwd=folder,
                env=env,
                capture_output=True,
                text=True,
                timeout=900,
            )
            text = p.stdout + p.stderr
            if "PANIC at" in text or (p.returncode != 0) != negative:
                raise RuntimeError(f"{tool} exited {p.returncode}\n{text}")
            return text

        def build(module, body):
            (folder / (module + ".lean")).write_text(body)
            return run("lean", "-j1", "-o", module + ".olean", module + ".lean")

        version = run("lean", "--version")
        assert "4.33.1" in version and "819816b2e0a3" in version
        assert build(name, src) == ""
        result = build(test, chk)
        assert accepted(result)
        assert sorted(run("leanchecker", "-v", name, test).splitlines()) == sorted(
            ["replaying " + s for s in (name, test)]
        )
        if fresh:
            for m in (name, test):
                assert (
                    run("leanchecker", "-v", "--fresh", m).strip()
                    == "replaying " + m + " with --fresh"
                )
        assert src.count(needle) == 1
        assert build("Mutant", src.replace(needle, needle + " (_extra : True)")) == ""
        (folder / "Bad.lean").write_text(chk.replace("import " + name, "import Mutant"))
        failure = run("lean", "-j1", "Bad.lean", negative=True)
        assert "type mismatch" in failure.lower() and goals[-1] in failure
        assert "True →" in failure and failure.count("error:") == 1
        assert [r for r in failure.splitlines() if "depends on axioms" in r] == ax
        for bad in (
            failure,
            result.replace(ax[-1], ax[-2]),
            result.replace(ax[-1] + "\n", ""),
            result.replace("1450", "1451"),
        ):
            assert not accepted(bad)
    print(name, "4 signatures, kernel replay, negative controls passed.", digest, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bin", type=Path)
    cli.add_argument("--fresh", action="store_true")
    opts = cli.parse_args()
    for module in MODULES:
        check(opts.bin.resolve(), module, opts.fresh)
