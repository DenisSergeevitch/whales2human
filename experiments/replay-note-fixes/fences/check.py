"""Check each correction against its own PR head without running target code."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
from check_replays import guide_errors

guide = Path("experiments/README.md")
with (HERE / "heads.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({row["number"] for row in rows}) == 11
for row in rows:
    number, sha = row["number"], row["head"]
    original = subprocess.check_output(["git", "show", f"{sha}:{guide}"])
    files = set(subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", sha], text=True
    ).splitlines())
    with tempfile.TemporaryDirectory() as work:
        target = Path(work) / guide
        target.parent.mkdir()
        target.write_bytes(original)
        patch = HERE / f"{number}.patch"
        subprocess.run(["git", "apply", "--check", patch], cwd=work, check=True)
        subprocess.run(["git", "apply", patch], cwd=work, check=True)
        updated = target.read_bytes()
    before = original.splitlines(keepends=True)
    assert before[-5].startswith(f"### T-{number} ".encode())
    assert all(line.startswith(b"python3 -I experiments/") for line in before[-3:])
    expected = before[:-5] + [b"\n"] + before[-5:-3] + [b"\n", b"```bash\n"]
    expected += before[-3:] + [b"```\n"]
    assert updated == b"".join(expected)
    # Keep the same guide prefix and file inventory for both calls.
    old = guide_errors(original.decode(), files)
    new = guide_errors(updated.decode(), files)
    scripts = {line.decode().split()[2].removeprefix("experiments/") for line in before[-3:]}
    assert len(scripts) == 2
    assert new <= old and old - new == {
        "Unfenced or missing command: " + script for script in scripts
    }, (number, old - new, new - old)
print("11 patches, 33 commands unchanged, 22 guide errors removed, 0 added")
