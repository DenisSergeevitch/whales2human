"""Draw the replay sample from experiments/README.md at a pinned commit.

Usage: python3 -I experiments/replay-sample/sample.py README_AT_COMMIT COMMIT [N]
Standard library only. Prints rank, section number and heading as CSV.
"""
import csv
import hashlib
import re
import sys

FENCE = re.compile(r"```\w*\n(.*?)```", re.S)
RUNS_PYTHON = re.compile(r"python[\d.]* .*\S+\.py")
EXPECT = re.compile(r"[^.\n]*\b[Ee]xpect(?:ed|s)?\b[^\n]*(?:\n(?!\n)[^\n]*)*")


def frame(text):
    """Sections with a fenced Python command and a passage stating expected numbers."""
    for number, body in enumerate(re.split(r"(?m)^## ", text)[1:], 1):
        code = "\n".join(FENCE.findall(body))
        passages = EXPECT.findall(FENCE.sub("", body))
        stated = any(re.search(r"\d", re.sub(r"\(.*?\)", "", p)) for p in passages)
        if RUNS_PYTHON.search(code) and stated:
            yield number, body.split("\n", 1)[0]


def main():
    path, commit = sys.argv[1:3]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    with open(path, encoding="utf-8") as handle:
        rows = list(frame(handle.read()))
    rows.sort(key=lambda r: hashlib.sha256(f"{commit}\n{r[1]}".encode()).hexdigest())
    print(f"{len(rows)} eligible sections", file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["rank", "section", "heading"])
    for rank, row in enumerate(rows[:size], 1):
        out.writerow([rank, *row])


if __name__ == "__main__":
    main()
