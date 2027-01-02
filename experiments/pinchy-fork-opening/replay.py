"""Run this study offline in a fresh temporary directory outside the checkout."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

home = Path(__file__).resolve().parent
repo = home.parents[1]


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 2:
        raise SystemExit("Pass one directory holding the external inputs named in README.md")
    external = Path(sys.argv[1]).resolve(strict=True)
    inputs = {
        "deployments.csv": repo/"experiments/behaviour-labels/deployments.csv",
        "repairs.csv": repo/"experiments/s19a-rows/rows.csv",
        "coda-pairs.csv": repo/"tools/coda-pairs.csv",
    }
    programs = ["case.py", "local.py", "check.py"]
    with tempfile.TemporaryDirectory(prefix="w2h-replay-") as tmp:
        work = Path(tmp)/"study"
        data = Path(tmp)/"inputs"
        data.mkdir()
        work.mkdir()
        for line in (home/"inputs.sha256").read_text().splitlines():
            digest, name = line.split()
            assert Path(name).name == name
            # A staged historical copy takes precedence over a changing checkout.
            original = external / name
            if not original.exists():
                original = inputs.get(name, original)
            if not original.is_file():
                raise SystemExit(f"Stage {name} as described in README.md")
            if hashlib.sha256(original.read_bytes()).hexdigest() != digest:
                raise SystemExit(f"Version mismatch for {name}. Stage the pinned input in {external}")
            shutil.copyfile(original, data/name)
        shutil.copyfile(home/"inputs.sha256", work/"inputs.sha256")
        for program in programs:
            shutil.copyfile(home/program, work/program)
            subprocess.run([sys.executable,"-IB",program],cwd=work,check=True)
        for line in (home/"expected.sha256").read_text().splitlines():
            digest, name = line.split()
            assert Path(name).name == name
            if hashlib.sha256((work/name).read_bytes()).hexdigest() != digest:
                raise SystemExit("Reconstruction mismatch in "+name)
            print(name, "verified")


if __name__ == "__main__":
    main()
