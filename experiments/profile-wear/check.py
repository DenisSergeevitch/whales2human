"""Recount WHOI profile metadata from a local CORE outputs search, no recordings."""

import hashlib
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def inventory(page):
    rows = page["results"]
    if page["totalHits"] != len(rows) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Incomplete search or repeated output ID")
    profiles = {}
    for row in rows:
        key = re.fullmatch(r"oai:darchive.mblwhoilibrary.org:1912/(\d+)", row["oai"])
        title = re.fullmatch(
            r"Physeter macrocephalus (.+) (\S+) Animal ([a-z]) Depth Profile",
            " ".join(row["title"].split()),
        )
        serial = re.findall(r"DTAG serial number (\d+)", row["abstract"])
        if not key or not title or len(serial) != 1:
            raise ValueError(f"Check metadata for output {row['id']}")
        area, date, letter = title.groups()
        day = datetime.strptime(date, "%m/%d/%Y").date().isoformat()
        profile = (area, day, letter, serial[0])
        handle = key[1]
        if profiles.setdefault(handle, profile) != profile:
            raise ValueError(f"Conflicting outputs for handle 1912/{handle}")
    return profiles


def report(page):
    profiles = inventory(page)
    # Pin only the fields used for matching, independent of mirrors and search ID.
    lines = ["\t".join((h, *profiles[h])) + "\n" for h in sorted(profiles)]
    print("Match fields SHA-256", hashlib.sha256("".join(lines).encode()).hexdigest())
    dates = defaultdict(list)
    for h, (area, day, letter, serial) in profiles.items():
        dates[day, area].append((letter, h, serial))
    count = 0
    for (day, area), group in sorted(dates.items()):
        if len({s for _, _, s in group}) < 2:
            continue
        if len({letter for letter, _, _ in group}) != len(group):
            raise ValueError(f"Ambiguous deployment letters on {day} in {area}")
        count += 1
        print(day, area, *[f"{a}=1912/{h} (tag {s})" for a, h, s in sorted(group)])
    print(page["totalHits"], "outputs,", len(profiles), "handles,", count, "multi-device dates")


if __name__ == "__main__":
    report(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
