"""Do past merges over again by the rules of `ledger_pilot.py resolve` and compare the outcomes with the recorded ones.

    python3 -I tools/replay_merges.py main      merges of a PR into main
    python3 -I tools/replay_merges.py branches  merges of main into a PR branch, only pages that are no shared ledger
    python3 -I tools/replay_merges.py open      the 39 open PRs of replay-open-prs.csv, each with main as it was then

For every file on which git stops it applies two rules: added_lines is what `resolve` does, edits is `resolve --edits`. The
outcome of a merge is that of its worst file: "same" for the lines that were committed, blank lines aside, "order" for the
same lines in another order, "other" for other lines, "refused". An open PR has no committed result, so its outcome is
"clean" (git does not stop), "settled" or "refused".

Then it lists the merges whose outcome is not the one in replay-merges.csv or replay-open-prs.csv. The column tool_of_3499
there holds the outcomes of the tool before #4196. They were recorded once and are not computed again.

It reads git objects of the current folder and runs no code from them. Only --write changes a file, the table. If the head
of an open PR is not there, it prints the command that fetches it. Python 3.11+, standard library only.
"""
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ledger_pilot import SHARED_LEDGERS, combine_changes, split_conflicts  # noqa: E402

RULES = ("added_lines", "edits")
BEST_TO_WORST = ("clean", "same", "settled", "order", "other", "refused")


def git(*args: str) -> str:
    res = subprocess.run(["git", *args], capture_output=True, check=True)
    return res.stdout.decode("utf-8", "replace")


def show(ref: str, rel: str) -> str:
    """Return the file at that commit, or nothing if it is not there."""
    return git("show", f"{ref}:{rel}") if git("ls-tree", "--full-tree", "--name-only", ref, "--", rel) else ""


def lines(text: str) -> list[str]:
    return [ln for ln in text.split("\n") if ln.strip()]


def stops(texts: list[str]) -> bool:
    """Tell whether git stops on a file with these texts in the merge base, on main and on the branch."""
    if texts[1] == texts[2]:
        return False
    try:
        return not all(texts) or any(not isinstance(part, str) for part in split_conflicts(*(t.rstrip("\n") + "\n" for t in texts)))
    except ValueError:  # Not a text file.
        return True


def replay(kind: str, name: str, main: str, branch: str) -> tuple[str, list[tuple[str, str, str, list[str]]]]:
    """Return (rule, file, outcome, reason or differing lines) for both rules and every file on which this merge stops."""
    base = git("merge-base", main, branch).strip()
    changed = [set(git("diff", "--name-only", "--no-renames", base, side).splitlines()) for side in (main, branch)]
    found = []
    for rel in sorted(changed[0] & changed[1]):
        if kind == "branches" and (rel in SHARED_LEDGERS or not rel.endswith(".md")):
            continue
        texts = [show(ref, rel) for ref in (base, main, branch)]
        if not stops(texts):
            continue
        for rule in RULES:
            try:
                if not all(texts):
                    raise ValueError("added or deleted on one side")
                if not rel.endswith(".md"):
                    raise ValueError("not a Markdown file")
                combined = lines(combine_changes(rel, *texts, edits=rule == "edits"))
            except ValueError as exc:
                found.append((rule, rel, "refused", [str(exc)]))
                continue
            committed = combined if kind == "open" else lines(show(name, rel))
            more, less = Counter(combined) - Counter(committed), Counter(committed) - Counter(combined)
            outcome = "settled" if kind == "open" else "same" if combined == committed else "other" if more or less else "order"
            found.append((rule, rel, outcome, [f"+ {ln}" for ln in more] + [f"- {ln}" for ln in less]))
    return name, found


def past_merges(kind: str, since: str, ref: str) -> list[tuple[str, str, str, str]]:
    """Return (kind, merge, commit of main, commit of the branch) for each merge of that kind since that day, UTC."""
    trunk = set(git("rev-list", "--first-parent", ref).split())
    found = []
    for line in git("log", "--merges", f"--since={since}T00:00:00Z", "--format=%H %P", ref).splitlines():
        merge, *parents = line.split()
        if len(parents) == 2 and kind == "main" and merge in trunk:
            found.append((kind, merge, *parents))
        elif len(parents) == 2 and kind == "branches" and merge not in trunk and parents[1] in trunk:
            found.append((kind, merge, parents[1], parents[0]))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=("main", "branches", "open"))
    parser.add_argument("--since", default="2026-12-26", help="First day of the past merges, UTC.")
    parser.add_argument("--ref", default="9890120f50", help="Newest commit of main for the past merges.")
    parser.add_argument("--refused", action="store_true", help="List what --edits refuses, with the reason.")
    parser.add_argument("--jobs", type=int, default=2, help="Processes.")
    parser.add_argument("--write", action="store_true", help="Record the outcomes in the table instead of comparing them.")
    args = parser.parse_args()

    table, key = ("replay-open-prs.csv", "pr") if args.kind == "open" else ("replay-merges.csv", "merge")
    with (HERE / table).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if args.kind == "open":
        cases = [("open", row["pr"], row["main"], row["head"]) for row in rows]
        missing = [c[3] for c in cases if subprocess.run(["git", "cat-file", "-e", c[3]], capture_output=True, check=False).returncode]
        if missing:
            print("Fetch these heads first:\ngit fetch https://github.com/DenisSergeevitch/whales2human", *missing)
            return 1
    else:
        cases = past_merges(args.kind, args.since, args.ref)
    os.environ["MallocLargeCache"] = "0"  # Without it macOS keeps up to half a gigabyte of freed memory for each process.
    with ProcessPoolExecutor(args.jobs) as pool:
        found = dict(pool.map(replay, *zip(*cases), chunksize=4)) if cases else {}
    now = {
        name: {r: max((x[2] for x in files if x[0] == r), key=BEST_TO_WORST.index, default="clean") for r in RULES}
        for name, files in found.items() if files or args.kind == "open"
    }

    print(f"{len(cases)} merges, git stops in {sum(bool(files) for files in found.values())}")
    recorded = {row[key]: row for row in rows if row[key] in now}
    columns = {rule: now.values() for rule in RULES} | {"tool_of_3499": recorded.values()}
    for rule, some in columns.items():
        print(f"{rule}: " + ", ".join(f"{n} {word}" for word, n in sorted(Counter(x[rule] for x in some).items())))
    for name, files in found.items():
        for rule, rel, outcome, why in files:
            if rule == "edits" and (outcome == "other" or (outcome == "refused" and args.refused)):
                print(f"\n{name[:12]} {rel}: {outcome}\n" + "\n".join(f"    {ln[:150]}" for ln in why[:6]))
    if args.write:
        new = [{"into": args.kind, key: name, "tool_of_3499": ""} for name in now if name not in recorded]
        for row in rows + new:
            row.update(now.get(row[key], {}))
        with (HERE / table).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, (rows + new)[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows + new)
        return 0
    differ = [name for name, row in recorded.items() if any(row[rule] != now[name][rule] for rule in RULES)]
    print(f"\n{len(recorded)} of these merges are recorded in {table}, {len(differ)} of them with another outcome", *differ)
    return bool(differ)


if __name__ == "__main__":
    raise SystemExit(main())
