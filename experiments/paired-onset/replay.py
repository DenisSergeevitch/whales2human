"""Run this study offline in a fresh temporary directory outside the checkout."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

home = Path(__file__).resolve().parent
repo = home.parents[1]
paired = home.name == "paired-onset"


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 2:
        raise SystemExit("Pass one directory holding the external inputs named in README.md")
    external = Path(sys.argv[1]).resolve(strict=True)
    inputs = {"known-faults.csv": repo/"tools/known-faults.csv"}
    if paired:
        inputs.update({"deployments.csv": repo/"experiments/behaviour-labels/deployments.csv",
                       "repairs.csv": repo/"experiments/s19a-rows/rows.csv",
                       "coda-pairs.csv": repo/"tools/coda-pairs.csv"})
        programs = ["case.py", "local.py", "check.py"]
    else:
        for name in ("known", "new"):
            inputs[name+".csv"] = repo/"experiments/group-turns"/name/"encounters.csv"
        programs = ["join.py", "crosscheck.py"]
    with tempfile.TemporaryDirectory(prefix="w2h-replay-") as tmp:
        work = Path(tmp)/"study"
        data = Path(tmp)/"inputs"
        data.mkdir()
        work.mkdir()
        for line in (home/"inputs.sha256").read_text().splitlines():
            digest, name = line.split()
            assert Path(name).name == name
            original = inputs.get(name, external/name)
            if hashlib.sha256(original.read_bytes()).hexdigest() != digest:
                raise SystemExit("Version mismatch for "+name)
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
