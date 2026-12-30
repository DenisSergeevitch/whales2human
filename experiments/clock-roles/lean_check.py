"""Lean 4.33.1 checks from a clean directory, with a strengthened-premise rejection."""

from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lean_data import block
from offline import require

SOURCE = "dd89232097fb44c887097e712172fc864ac794612196fc1c0d54e188f4dbd8b9"
NAMES = ["accounting", "coverage", "noDoubleCharge", "upper", "tight", "belowTarget"]


def verify(binaries):
    source = (HERE / "Order.lean").read_text()
    checker = (HERE / "CheckOrder.lean").read_text()
    pin = sha256(source.encode()).hexdigest()
    require(pin == SOURCE, "source digest")
    data = block(json.loads((HERE / "order-certificate.json").read_text()))
    require(
        source.split("-- begin records\n")[1].split("-- end records")[0] == data, "manifest inputs"
    )
    require(
        not re.search(
            r"\b(sorry|admit|unsafe|axiom|native_decide|implemented_by)\b", source + checker
        ),
        "unexpected trust extension",
    )
    with tempfile.TemporaryDirectory(prefix="Lean independent check ") as d:
        dest = Path(d)

        def run(exe, *args, bad=False):
            r = subprocess.run(
                [str(binaries / exe), *args],
                cwd=d,
                env={
                    "PATH": str(binaries) + ":/usr/bin:/bin",
                    "LEAN_PATH": d,
                    "HOME": d,
                    "TMPDIR": d,
                    "LAKE_ARTIFACT_CACHE": "false",
                },
                capture_output=True,
                timeout=200,
                text=True,
            )
            result = r.stdout + r.stderr
            if bad == (r.returncode == 0):
                raise ValueError(result[:800] or "negative control passed")
            return result.strip()

        version = run("lean", "--version")
        require("4.33.1" in version and "819816b2e0a3" in version, "pinned SDK")

        def compile(name, text):
            (dest / (name + ".lean")).write_text(text)
            return run("lean", "-j1", "-o", name + ".olean", name + ".lean")

        require(compile("Order", source) == "", "unexpected diagnostic")
        out = compile("CheckOrder", checker)
        lines = out.splitlines()
        require(len(lines) == len(NAMES), "expected six declaration checks")
        for n, line in zip(NAMES, lines, strict=True):
            name = f"'OrderBudget.{n}'"
            if n == "coverage":
                require(line == name + " does not depend on any axioms", "coverage")
            else:
                prefix = name + " depends on axioms: ["
                require(
                    line.startswith(prefix)
                    and line.endswith("]")
                    and set(line[len(prefix) : -1].split(", ")) == {"propext", "Quot.sound"},
                    n,
                )
        replay = run("leanchecker", "-v", "Order", "CheckOrder")
        require(
            sorted(replay.splitlines()) == ["replaying CheckOrder", "replaying Order"], "replay"
        )
        # Keep the same axiom dependencies while adding a premise, then try the exact type.
        changed = source.replace(
            "theorem belowTarget (x", "theorem belowTarget (_extra : False) (x"
        )
        require(changed != source and compile("Bad", changed) == "", "adversarial source")
        (dest / "Reject.lean").write_text(checker.replace("import Order", "import Bad"))
        fail = run("lean", "-j1", "Reject.lean", bad=True)
        require(
            "type mismatch" in fail.lower() and "belowTarget" in fail and "False" in fail,
            "wrong control failure",
        )
        require(all(line in fail for line in lines), "negative control axiom drift")
        print(version)
        print(out)
        print(replay)
        print("Extra hypothesis rejected. Manifest, source digest and exact signatures checked.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
