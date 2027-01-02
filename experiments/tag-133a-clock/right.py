#!/usr/bin/env python3
"""Writes the dialogue table of S01 with the 52 codas of tag 133a at their right time, 7,446.3355 s earlier.

    python3 -I experiments/tag-133a-clock/right.py sperm-whale-dialogues.csv OUT.csv                 the 52 rows put right
    python3 -I experiments/tag-133a-clock/right.py sperm-whale-dialogues.csv OUT.csv --without       the 52 rows left out
    python3 -I experiments/tag-133a-clock/right.py sperm-whale-dialogues.csv OUT.csv --s19a S19A.csv  also compares the new times with those of S19A

Only `TsTo` changes, and only in rows whose `REC` begins with sw133a. Every other byte stays, the line ends too, and so does the order of the rows.
With --without the rows behind those of 133a stand 52 lines higher than in the published table.
The table is not in this repository. SOURCES.md, entry S01, says where it is. The fault is the row dialogue-133a-clock of tools/known-faults.csv."""
import csv
import hashlib
import sys
from decimal import Decimal
from pathlib import Path

PUBLISHED = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
LATE = Decimal("7446.3355")
MADE = {False: "6a8403fbe4b7095a9a986c9f879feba87a2a5f6510f63fa02e7bab8724098d1d",       # at their right time
        True: "8f8fc595ace363b5289ed0a273a564b79664a68cad6cd7428301f0a819b5e8b1"}        # left out


def main():
    given = sys.argv[1:]
    if "--help" in given or len(given) < 2:
        print(__doc__)
        return 0 if "--help" in given else 2
    data = Path(given[0]).read_bytes()
    if hashlib.sha256(data).hexdigest() != PUBLISHED:
        sys.exit("this is not the published table, its SHA-256 is another")
    lines = data.split(b"\n")
    names = lines[0].rstrip(b"\r").split(b",")
    rec, start, out, new = names.index(b"REC"), names.index(b"TsTo"), [lines[0]], []
    for line in lines[1:]:
        end = b"\r" * line.endswith(b"\r")                         # TsTo is the last field, so the line end stands right behind it
        cells = line.removesuffix(b"\r").split(b",")
        if cells[rec].startswith(b"sw133a"):
            new.append(f"{Decimal(cells[start].decode()) - LATE:f}".rstrip("0").rstrip("."))
            if "--without" in given:
                continue
            cells[start] = new[-1].encode()
        out.append(b",".join(cells) + end)
    if len(new) != 52:
        sys.exit(f"{len(new)} rows of 133a, 52 expected")
    table = b"\n".join(out)
    if hashlib.sha256(table).hexdigest() != MADE["--without" in given]:
        sys.exit("this is not the table of the plan, its SHA-256 is another")
    Path(given[1]).write_bytes(table)
    print(f"{len(lines) - 1 - (not lines[-1])} rows, 52 of 133a {'left out' if '--without' in given else '7,446.3355 s earlier'}. SHA-256 {hashlib.sha256(table).hexdigest()}")
    if "--s19a" in given:
        with open(given[given.index("--s19a") + 1], encoding="utf-8-sig", newline="") as f:
            there = [r["TsTo"] for r in csv.DictReader(f) if r["REC"].startswith("sw133a")]
        print(sum(Decimal(a) == Decimal(b) for a, b in zip(new, there, strict=True)), "of 52 starts are those of S19A, to the last digit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
