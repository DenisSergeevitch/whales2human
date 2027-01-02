"""The history test of pinned_by.py: would it have named the programs that four pull requests had to repair?

    python3 -I tools/pinned_by_history.py > tools/pinned-by-history.csv

Needs the full history of main. Method: tools/pinned-by-plan.md. Takes some minutes."""
import csv
import hashlib
import re
import sys
from pathlib import Path
from runpy import run_path

tool = run_path(str(Path(__file__).resolve().with_name("pinned_by.py")))
REPAIRS = {4047: "3044922522", 4507: "1a2886cbdf", 5469: "0f9f768026", 5581: "92032b4bca"}       # their merges
SHARED = ("tools/known-faults.csv", "tools/s06.py", "experiments/inputs.sha256", "experiments/whale-minutes/days.csv",
          "experiments/whale-minutes/recorders.csv", "experiments/adeon/lander.py")
HEX = re.compile(rb"(?<![0-9a-f])([0-9a-f]{40}(?:[0-9a-f]{24})?)(?![0-9a-f])")
SEEN = {}


def git(*args):
    return tool["git"](".", *args).decode(errors="replace")


def blob(spec):
    if spec not in SEEN:
        SEEN[spec] = tool["read"](".", *spec.split(":", 1))      # None if it is not there, stops if git cannot read it
    return SEEN[spec]


def digests(data):
    return {hashlib.sha256(data).hexdigest(), hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()}


def held_in(ref, path):
    data = blob(f"{ref}:{path}")
    if data is not None and path.endswith(".md"):                       # a page holds a digest only in a checksum row
        data = b" ".join(re.findall(rb"(?m)^[0-9a-f]{64}(?=  )", data))
    return set() if data is None else {m.decode() for m in HEX.findall(data)}


def moves():
    """(merge, file, digests of the version before it) for every change of a shared file on main"""
    for name in SHARED:
        for merge in git("log", "--first-parent", "--min-parents=1", "--format=%H", REPAIRS[5581], "--", name).split():
            old, new = blob(f"{merge}^1:{name}"), blob(f"{merge}:{name}")
            if old is not None and old != new:
                yield merge, name, digests(old)


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["repair", "program", "repaired", "state", "named_planned_rule", "named_with_pages", "first_group",
                  "merge_held_at_the_time"])
    all_moves = list(moves())
    for repair, merge in REPAIRS.items():
        before = f"{merge}^1"
        repaired = [p for p in git("diff", "--name-only", "--diff-filter=M", before, merge).split()
                    if p.endswith(".py") and not re.search(r"(^|/)(test[^/]*|as_published|run_checks)\.py$", p)]
        tree = git("ls-tree", "-r", "--name-only", before).split("\n")
        lists = {p: [p] + [q for q in tree if q.rsplit("/", 1)[0] == p.rsplit("/", 1)[0]
                           and q.endswith((".sha256", ".txt", ".tsv", ".md"))
                           and q.rsplit("/", 1)[1].encode() in blob(f"{before}:{p}")] for p in repaired}
        current = {name: digests(blob(f"{before}:{name}")) for name in SHARED}
        # breaking: by the text of the plan. held_then: also required that the version was held at the merge's first parent
        state, breaking, held_then = {p: "no digest of the file" for p in repaired}, set(), set()
        for p in repaired:
            held = {q: held_in(before, q) for q in lists[p]}
            for moved, name, old in all_moves:
                if old & current[name]:
                    continue
                holders = [q for q in held if held[q] & old]
                if not holders:
                    continue
                if state[p] != "on main":
                    state[p] = "came later"
                breaking.add(moved)
                if any(held_in(f"{moved}^1", q) & old for q in holders):
                    held_then.add(moved)
                    if blob(f"{moved}^1:{p}") is not None:
                        state[p] = "on main"
        named, pages, then = {}, set(), set()
        for moved in sorted(breaking):
            for path, _, _, groups, _, _ in tool["pinners"](".", f"{moved}^1", moved):
                if path not in SHARED:
                    continue
                for group, lines in groups.items():
                    for line in lines:
                        holder, _, readers = line.partition(", named in ")
                        folder = holder.rsplit("/", 1)[0]
                        for program in ([f"{folder}/{r}" for r in readers.split(", ")] if readers else [holder]):
                            if program.endswith(".py"):
                                named.setdefault(program, group.split(" (")[0])
                                if not holder.endswith(".md"):
                                    pages.add(program)
                                if moved in held_then:
                                    then.add(program)
        for p in sorted(set(repaired) | set(named)):
            out.writerow([repair, p, "yes" if p in repaired else "no", state.get(p, ""),
                          "yes" if p in pages else "no", "yes" if p in named else "no", named.get(p, ""),
                          "yes" if p in then else "no" if p in named else ""])
        print(repair, len(repaired), "repaired,", len(breaking), "breaking merges,", len(held_then), "with the version held at the time", file=sys.stderr)


if __name__ == "__main__":
    main()
