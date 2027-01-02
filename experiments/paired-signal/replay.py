"""Run the two reconstructions offline in a fresh directory. Never load R objects."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LOCAL = {"table.py": REPO / "experiments/tagged-course/norway/table.py",
         "coda-pairs.csv": REPO / "tools/coda-pairs.csv"}
STEPS = ("source", "gate", "forecast", "events", "verify", "support", "before", "rows", "figure")


def manifest(filename):
    result = {}
    for line in (HERE / filename).read_text().splitlines():
        digest, name = line.split()
        if Path(name).name != name or name in result:
            raise ValueError(f"Bad manifest entry {name}")
        result[name] = digest
    return result


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def replay(data, external, output):
    inputs = manifest("inputs.sha256")
    if set(inputs) != {"input.RData", "Supplementary_data.Rdata", *LOCAL}:
        raise ValueError("Four pinned inputs required")
    # Copy, then hash the actual bytes to be used, including the project reader.
    for name in sorted(inputs):
        source = external / name
        if name in LOCAL and not source.exists():
            source = LOCAL[name]
        shutil.copyfile(source, data / name)
        if sha(data / name) != inputs[name]:
            raise SystemExit(f"Input checksum mismatch for {name}")
    work = data / "study"
    work.mkdir()
    for step in STEPS:
        shutil.copyfile(HERE / (step + ".py"), work / (step + ".py"))
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", MKL_NUM_THREADS="1")
    for step in STEPS:
        print(f"Running {step}", flush=True)
        run = subprocess.run([sys.executable, "-IB", step + ".py"], cwd=work,
                             env=env, stdout=subprocess.PIPE, check=True)
        if step != "figure":
            name = "inventory" if step == "source" else step
            (work / (name + ".txt")).write_bytes(run.stdout)
        print(run.stdout.decode(), end="", flush=True)
    expected = manifest("expected.sha256")
    if len(expected) != 12:
        raise ValueError("Expected 12 output checks")
    changed = [name for name, digest in expected.items() if sha(work / name) != digest]
    if output is not None:
        output.mkdir(mode=0o700)
        for name in expected:
            shutil.copyfile(work / name, output / name)
    if changed:
        raise SystemExit("Output checksum mismatch for " + ", ".join(changed))
    print("All 4 inputs and 12 replay outputs match SHA-256.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("external", type=Path, help="directory with the two source archives")
    parser.add_argument("--output", type=Path, help="new directory for the twelve derived files")
    args = parser.parse_args()
    if args.output is not None and args.output.exists():
        parser.error("Use a new output directory")
    with tempfile.TemporaryDirectory() as tmp:
        replay(Path(tmp), args.external, args.output)
