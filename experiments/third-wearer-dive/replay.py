"""Rebuild ten outputs outside the checkout with Python 3.12 and no network."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HOME = Path(__file__).resolve().parent
REPO = HOME.parents[1]
TABLES = {
    "known-faults.csv": "tools/known-faults.csv",
    "coda-pairs.csv": "tools/coda-pairs.csv",
    "bouts.csv": "experiments/behaviour-labels/bouts.csv",
    "deployments.csv": "experiments/behaviour-labels/deployments.csv",
    "dives.csv": "experiments/labels-use/dives.csv",
    "s06.py.txt": "tools/s06.py",
}
STEPS = [
    ("phase.py", "labels.txt"),
    ("pressure.py", "pressure.txt"),
    ("verify.py", "audit.txt"),
    ("recovery.py", "recovery.txt"),
    ("check_recovery.py", "recovery-check.txt"),
    ("quality.py", "quality.txt"),
    ("figure.py", None),
]


def manifest(name):
    for line in (HOME / name).read_text().splitlines():
        sha, filename = line.split()
        if Path(filename).name != filename:
            raise ValueError(filename)
        yield filename, sha


def main():
    if len(sys.argv) not in (2, 3) or not __debug__:
        raise SystemExit("Pass an input directory and optionally a new SVG filename with assertions enabled")
    external = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="third-tag-") as tmp:
        data, work = Path(tmp) / "inputs", Path(tmp) / "study"
        data.mkdir()
        work.mkdir()
        files = dict(manifest("inputs.sha256"))
        files["s06.py.txt"] = "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225"
        for name, digest in files.items():
            src = external / name
            if not src.exists() and name in TABLES:
                src = REPO / TABLES[name]
            if not src.is_file() or hashlib.sha256(src.read_bytes()).hexdigest() != digest:
                raise SystemExit(f"Stage the pinned {name} as described in README.md")
            shutil.copyfile(src, data / name)
        shutil.copyfile(HOME / "inputs.sha256", work / "inputs.sha256")
        for program, output in STEPS:
            shutil.copyfile(HOME / program, work / program)
            result = subprocess.run([sys.executable, "-IB", program], check=True,
                                    stdout=subprocess.PIPE, cwd=work)
            if output:
                (work / output).write_bytes(result.stdout)
                sys.stdout.buffer.write(result.stdout)
        for name, digest in manifest("expected.sha256"):
            if hashlib.sha256((work / name).read_bytes()).hexdigest() != digest:
                raise SystemExit(f"Reconstruction mismatch in {name}")
            print(name, "verified")
        if len(sys.argv) == 3:
            target = Path(sys.argv[2])
            if target.suffix.lower() != ".svg":
                raise SystemExit("Use an .svg output filename")
            with target.open("xb") as out:
                out.write((work / "timing.svg").read_bytes())


if __name__ == "__main__":
    main()
