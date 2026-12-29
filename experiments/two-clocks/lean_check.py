"""Clean-room signature checks and kernel replay on the pinned Lean toolchain."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
HASH = "ce7e9882c3147863724d7c8254de6a3743949f0693e2a27a5f38a75f059c968c"
NAMES = ["projection", "budget", "two", "distance", "excluded"]


def verify(binaries, mod="TwinArrival", checker="CheckTwin", sha=HASH, names=NAMES):
    with TemporaryDirectory() as work:
        dest = Path(work)

        def run(cmd, *args, negative=False):
            task = subprocess.run(
                [str(binaries / cmd), *args],
                cwd=dest,
                capture_output=True,
                text=True,
                timeout=600,
                env={
                    "PATH": f"{binaries}:/usr/bin:/bin",
                    "LEAN_PATH": work,
                    "HOME": work,
                    "TMPDIR": work,
                    "LC_ALL": "en_US.UTF-8",
                },
            )
            text = task.stdout + task.stderr
            if bool(task.returncode) != negative or "PANIC" in text:
                raise ValueError(text)
            return text

        version = run("lean", "--version")
        assert "4.33.1" in version and "819816b2e0a3" in version
        for name in (mod, checker):
            src = (HERE / (name + ".lean")).read_bytes()
            assert not re.search(
                rb"\b(sorry|admit|unsafe|axiom|native_decide|implemented_by)\b", src
            )
            if name == mod:
                assert sha256(src).hexdigest() == sha
            (dest / (name + ".lean")).write_bytes(src)
            out = run("lean", "-j1", "-o", name + ".olean", name + ".lean")
            if name == mod:
                assert not out
            else:
                messages = out.strip().splitlines()
                assert len(messages) == len(names)
                for expected, result in zip(names, messages, strict=True):
                    prefix = f"'{mod}.{expected}' depends on axioms: ["
                    assert result.startswith(prefix) and result.endswith("]")
                    assert set(result[len(prefix) : -1].split(", ")) == {
                        "propext",
                        "Classical.choice",
                        "Quot.sound",
                    }
        assert sorted(run("leanchecker", "-v", mod, checker).splitlines()) == sorted(
            ["replaying " + mod, "replaying " + checker]
        )
        # Negative control: the exact typed statement must reject a reversed strict comparison.
        m = src.decode().replace(
            "→ h < l := TwinArrival.excluded", "→ l < h := TwinArrival.excluded"
        )
        if mod == "LayerArrival":
            m = m.replace("≤ U+m*b-s := LayerArrival.lower", "≥ U+m*b-s := LayerArrival.lower")
        assert m != src.decode()
        (dest / "Bad.lean").write_text(m)
        bad = run("lean", "-j1", "Bad.lean", negative=True)
        assert (
            bad.count("error:") == 1
            and "type mismatch" in bad.lower()
            and (mod + "." + names[-1]) in bad
        )
        print(version.strip())
        print(
            sha,
            len(names),
            "signatures, standard axiom sets, kernel replay and reversed-inequality rejection passed",
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(Path(sys.argv[1]).resolve())
    verify(
        Path(sys.argv[1]).resolve(),
        "LayerArrival",
        "CheckLayers",
        "5fc0db1fbc48183f73946e24e969739d5d292e17e4abeb2d14b83b12fbf71240",
        ["saving", "shift", "lower"],
    )
