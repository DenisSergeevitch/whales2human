"""Prints the counts of README.md from the tables of this folder: rows.csv, programs.csv, commands.csv, commands-late.csv, sentences.csv
and not-read.csv.

  python3 -I experiments/s19a-rows/check.py"""
import collections, csv, sys
from pathlib import Path


def rows(name):
    with open(Path(__file__).with_name(name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    count, faults = collections.Counter, rows("rows.csv")
    twice, joined = {r["line"] for r in faults if r["twice"] != "0"}, {r["line"] for r in faults if " " in r["clicks"]}
    print(f"rows: {len(faults)}, a click twice in {len(twice)}, codas joined in {len(joined)}, both in {len(twice & joined)}")
    programs = rows("programs.csv")
    print(f"programs: {len(programs)}, in the groups of the plan {sum(r['group'] not in ('another route', 'no such command') for r in programs)}")
    for result, n in count(r["result"] for r in programs).most_common():
        print(f"  {n:5} {result}")
    opened = [r for r in programs if r["result"] in ("another output", "the same output", "stops on a repaired table")]
    print(f"open the table and end: {len(opened)}, a result with the codas cut apart: {sum(bool(r['both'] or r['exact']) and (r['both'] + r['exact']).strip('*') not in ('stops', 'slow') for r in opened)}")
    print("past their own checks only:", sum("*" in r["clicks"] + r["both"] + r["exact"] and not {r["clicks"], r["both"], r["exact"]} & {"other", "same"} for r in opened))
    commands = rows("commands.csv")
    print(f"commands: {len(commands)} of {len({c['program'] for c in commands})} programs,", ", ".join(f"{n} {k}" for k, n in count(c["how"] for c in commands).most_common()))
    entries = rows("sentences.csv")
    print(f"sentences.csv: {len(entries)} places on {len({r['page'] for r in entries})} pages,", ", ".join(f"{n} {k}" for k, n in count(r["kind"] for r in entries).most_common()))
    print("rows without a column on the table without the changed rows:", sum(not r["without"] for r in entries))
    new = [r for r in entries if r["found"] != "December"]
    print(f"  added in January: {len(new)} on {len({r['page'] for r in new})} pages, found by", ", ".join(f"{k} {n}" for k, n in count(r["found"] for r in new).most_common()) + "; our output of December:", ", ".join(f"{k} {n}" for k, n in count(r["december"] for r in new).most_common()))
    late, known = rows("commands-late.csv"), {r["program"] for r in opened}
    words = collections.defaultdict(set)
    for c in late:
        words[c["program"]] |= {c[t].rstrip("*") for t in ("clicks", "both")}
    state = {p: next((s for w, s in (("other", "another output"), ("same", "the same output"), ("stops", "stops")) if w in v), "does not run here") for p, v in words.items() if p not in known}
    listed = {r["program"] for r in programs}
    print(f"commands-late.csv: {len(late)} commands, {len(state)} programs without a result before, {len(set(state) & listed)} of them in programs.csv:", ", ".join(f"{k} {n}" for k, n in count(state.values()).most_common()))
    unread = rows("not-read.csv")
    print(f"not-read.csv: {len(unread)} numbers on {len({r['page'] for r in unread})} pages")


if __name__ == "__main__":
    main()
