"""Compare pinned documents. No code from the target branches is executed."""
import csv
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
GUIDE = "experiments/README.md"


def read(sha, path):
    return subprocess.check_output(["git", "show", f"{sha}:{path}"]).decode()


def estimate(text):
    match = re.search(r"`P1` `([^`]+)`, `p = ([0-9.]+)", text)
    assert match, text
    return match.groups()


with (HERE / "resolved.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({r["number"] for r in rows}) == 54
crossings = set()
blocks = 0
for row in rows:
    number, old, new, page = row.values()
    before = read(old, GUIDE).splitlines()
    after = read(new, GUIDE).splitlines()
    if page:
        earlier = estimate(before[-1])
        current = estimate(after[-1])
        assert earlier != current, number
        for sha in (old, new):
            line = next(x for x in read(sha, page).splitlines() if x.startswith("| **`P1`**"))
            assert tuple(x.strip(" `") for x in line.split("|")[4:6]) == current, number
        if (float(earlier[1]) < .01) != (float(current[1]) < .01):
            crossings.add(number)
    else:
        assert before[-5].startswith(f"### T-{number} ")
        assert all(x.startswith("python3 -I experiments/") for x in before[-3:])
        assert after[-7:-2] == ["```bash", *before[-3:], "```"], number
        blocks += 1
assert blocks == 14
assert crossings == {"4112", "4133", "4134", "4143", "4195", "4200"}
print("40 corrected P1 pairs, 6 historical crossings, 14 restored shell blocks")

sha = "be9fa92824cc11422ea003a04762ef2ba9f6d5d9"
source = "theories/failed/pace-separation.md"
target = "theories/failed/return-length.md"
oid = "12fd7b04d732970d3a446376a7b28d9200ff64b2"
assert read(oid, target)
assert not subprocess.check_output(["git", "ls-tree", sha, target])
with tempfile.TemporaryDirectory() as work:
    file = Path(work) / source
    file.parent.mkdir(parents=True)
    file.write_text(read(sha, source), encoding="utf-8")
    for flags in (["--check"], []):
        subprocess.run(["git", "apply", *flags, HERE / "741.patch"], cwd=work, check=True)
    assert f"/blob/{oid}/{target}" in file.read_text(encoding="utf-8")
print("One link patch verified")
