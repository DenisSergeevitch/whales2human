"""Reproduce the two reports and exercise both external submission formats."""
import difflib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def invoke(*args, reject=False):
    run = subprocess.run([sys.executable, "-I", "-B", *args], cwd=ROOT, text=True,
                         env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"),
                         capture_output=True)
    if run.returncode != (2 if reject else 0):
        raise RuntimeError(f"Unexpected exit {run.returncode} for {args}\n{run.stderr}")
    return run.stdout


def require_same(expected, actual):
    if expected != actual:
        raise RuntimeError("".join(difflib.unified_diff(
            expected.splitlines(True), actual.splitlines(True), "expected", "actual")))


def interface():
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        audio, peaks = root / "inputs", root / "peaks.json"
        report, full = root / "summary.json", root / "full.json"
        cmd = ("run.py", "--n", "1")
        invoke(*cmd, "--export", audio)
        invoke("example.py", audio, peaks)
        expected = invoke(*cmd, "--method", "reference")
        external = invoke(*cmd, "--score", peaks, "--json", report)
        require_same(expected.replace("\nreference\n", "\nexternal\n"), external)
        raw = json.loads(report.read_text())
        rows = {r["audio_id"]: raw["example"][r["scene"]]["external"] for r in raw["trials"]}
        if len(rows) != 6:
            raise RuntimeError("Expected 6 distinct waveforms for 8 labels")
        full.write_text(json.dumps(rows))
        require_same(external, invoke(*cmd, "--score", full))
        rows.popitem()
        full.write_text(json.dumps(rows))
        invoke(*cmd, "--score", full, reject=True)
        full.write_text('{"repeated":[],"repeated":[]}')
        invoke(*cmd, "--score", full, reject=True)
    print("External round trip, deduplication and invalid submissions OK", flush=True)


if __name__ == "__main__":
    interface()
    for entry, output in [("run.py", "result.txt"), ("outage.py", "outage.txt")]:
        require_same((ROOT / output).read_text(), invoke(entry))
        print(output, "reproduced, including failures", flush=True)
