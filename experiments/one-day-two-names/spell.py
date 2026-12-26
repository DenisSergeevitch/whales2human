"""Write copies of the two Dominica tables in which only the text of some dates differs. Standard library, no network.

  python3 -I experiments/one-day-two-names/spell.py S19A.csv DominicaCodas.csv FOLDER    writes FOLDER/<copy>/ with both tables
  python3 -I experiments/one-day-two-names/spell.py S19A.csv DominicaCodas.csv           only counts

A date is written in one of two ways: 02-03-2015, or the second way of its table, which is 02-<March in Hebrew>-2015 in S19A and 02/03/2015 in
DominicaCodas.csv. Both tables write the same four days in both ways.

one      every date as 02-03-2015: each day has one name (the right reading)
other    those four days get the second way everywhere: also one name for each day, another spelling
swap     sham: on those four days the two names change places. Each is still written in two ways, and the same rows stay together
split    planted fault: 26 March 2015, written in one way, gets a second name for the later half of its rows
nothing  the same bytes
slash    added after the run, for programs that look for 03/2015: S19A as in `one`, every date of DominicaCodas.csv as 02/03/2015
Every other byte of the files stays as it is.
"""
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHA = {"retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
MONTH = {"מרץ": "03", "מאי": "05"}
DAY = re.compile(r"(?<=,)(\d\d)([-/])(\d\d|מרץ|מאי)\2(20\d\d|19\d\d)(?=,)")
SPLIT = "26-03-2015"
COPIES = ("one", "other", "swap", "split", "nothing", "slash")


def number(text):
    """A date as 02-03-2015."""
    return DAY.sub(lambda m: f"{m[1]}-{MONTH.get(m[3], m[3])}-{m[4]}", f",{text},")[1:-1]


def copies(data):
    """{copy: bytes} and {day: its names} of one table. Each row must hold exactly one date."""
    head, *rows = data.decode("utf-8").split("\n")
    assert "Date" in head.split(",")
    end = [rows.pop()] if rows[-1] == "" else []                   # one of the tables has no last line break
    found = [DAY.findall(r) for r in rows]
    assert all(len(f) == 1 for f in found), "one date in each row"
    old = [DAY.search(r)[0] for r in rows]
    word = {n: w for w, n in MONTH.items()}
    slash = any("/" in d for d in old)
    second = lambda day: day.replace("-", "/") if slash else f"{day[:3]}{word[day[3:5]]}{day[5:]}"
    ways = defaultdict(set)
    for d in old:
        ways[number(d)].add(d)
    two = {day for day, w in ways.items() if len(w) == 2}
    late = [k for k, d in enumerate(old) if number(d) == SPLIT]
    late = set(late[len(late) // 2:])
    turned = lambda d: number(d) if d != number(d) else second(d)

    def new(copy, k, d):
        if copy == "one":
            return number(d)
        if copy == "slash":
            return second(number(d)) if slash else number(d)
        if copy == "other" and number(d) in two:
            return second(number(d))
        if copy == "swap" and number(d) in two or copy == "split" and k in late:
            return turned(d)
        return d

    made = {c: "\n".join([head, *(DAY.sub(lambda m: new(c, k, m[0]), r) for k, r in enumerate(rows)), *end]).encode() for c in COPIES}
    return made, ways


def main():
    for path, (name, sha) in zip(sys.argv[1:3], SHA.items()):
        data = Path(path).read_bytes()
        assert hashlib.sha256(data).hexdigest() == sha, f"another version of {name}"
        made, ways = copies(data)
        assert made["nothing"] == data
        old = data.decode().split("\n")
        old += [""] * (old[-1] != "")
        two = sorted(d for d, w in ways.items() if len(w) == 2)
        days = Counter(number(DAY.search(r)[0]) for r in old[1:-1])
        print(f"{name}: {len(old) - 2} rows, {len(ways)} days, {sum(map(len, ways.values()))} names. Two names: " + ", ".join(f"{d} ({days[d]} rows)" for d in two))
        for copy, new in made.items():
            rows = new.decode().split("\n")
            rows += [""] * (rows[-1] != "")
            names = {DAY.search(r)[0] for r in rows[1:-1]}
            print(f"  {copy:8} {sum(a != b for a, b in zip(old, rows)):5} rows changed, {len(names)} names, sha256 {hashlib.sha256(new).hexdigest()}")
            if len(sys.argv) > 3:
                to = Path(sys.argv[3]) / copy
                to.mkdir(parents=True, exist_ok=True)
                (to / name).write_bytes(new)


if __name__ == "__main__":
    main()
