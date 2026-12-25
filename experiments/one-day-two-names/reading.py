"""For the programs that could not be tested: how do they read the date? Added after the run, no table needed.

  python3 -I experiments/one-day-two-names/reading.py PROGRAMS.csv READING.csv      PROGRAMS.csv is made by sort.py

A line that reads the field Date is put into a kind by its text. I looked at every line. BY_HAND holds those that the text alone does not
settle. A program without such a line is listed with the programs that it follows and that are not tested either.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

FIELD = re.compile(r"""["']Date["']|\.Date\b""")
KINDS = (
    ("brings the names together", r"""replace\(|\.map\(\w*\.?day_of|\.split\(["']-["']\)|canonical_date|\biso\w*\(|parse\w*\(|\bday\w*\(|\bdate\(|re\.(split|fullmatch|findall)|norm\w*\("""),
    ("uses only the year", r"""\.str\[-4:\]|\[["']Date["']\]\)?\[-[24]:\]"""),
    ("a real date of another table", r"""\.date\(\)|\.year|str\(r\[|1899|isinstance|float\(|parse_dates|%m/%d/%y"""),
    ("stops at a second way", r"""strptime\([^)]*["']%d/%m/%Y"""),
    ("checks one fixed date", r"""(==|!=)\s*["']\d\d[-/]\d\d[-/]\d{4}"""),
    ("a heading, not the field", r""":10s|metadata=|assert |required = |columns = |if not v\[|if r\[.codaNUM2018|for frame|cells\[0\]|c\[0\]|names:=|setups|names = |tables = |^\(|date_key|fields in"""),
)
BY_HAND = {
    "experiments/called-over/check.py": "carries the date along, groups by tag",
    "experiments/caller_dive_inventory.py": "carries the date along, groups by tag",
    "experiments/caller_dive_recount.py": "brings the names together",
    "experiments/fast-call-deeper/develop.py": "carries the date along, groups by tag",
    "experiments/fast-call-surface/check.py": "groups by the text, only on days up to 2010, which have one name",
    "experiments/prefix-order/verify.py": "groups by the text, only on days up to 2012, which have one name",
    "experiments/quietjoin_rival.py": "groups by the text, only on days up to 2012, which have one name",
    "experiments/s07-join-audit/typepool.py": "groups by the text, only for clips of days up to 2010, which have one name",
    "experiments/lead-runs/catalog.py": "prints the date, does not group by it",
    "experiments/longer_faster_check.py": "brings the names together",
    "experiments/bit-rate/check.py": "brings the names together",
    "experiments/bit-rate/score.py": "brings the names together",
    "experiments/call-entropy/score.py": "brings the names together",
    "experiments/call-entropy/seeds.py": "brings the names together",
    "experiments/id_pairjlabels.py": "brings the names together",
    "experiments/may_wearer_join_check.py": "brings the names together",
    "experiments/scale_overlap.py": "brings the names together",
    "experiments/wearer_join_check.py": "brings the names together",
    "experiments/second-voice/check.py": "brings the names together",
    "experiments/clan_coverage.py": "brings the names together",
    "experiments/discovery-numbers/recount.py": "counts the ways of writing on purpose",
    "experiments/caller_history.py": "a real date of another table",
    "experiments/afternoon-gathering/after.py": "a real date of another table",
    "experiments/afternoon-gathering/afternoon.py": "a real date of another table",
    "experiments/afternoon-gathering/check.py": "a real date of another table",
    "experiments/day-talk/checks.py": "a real date of another table",
    "experiments/day-talk/day_talk.py": "a real date of another table",
    "experiments/line-robbing-spread/killer_whales.py": "a real date of another table",
    "experiments/coda_order.py": "a real date of another table",
    "experiments/noise_gaps.py": "a real date of another table",
    "experiments/remote_shortage_posthoc.py": "a real date of another table",
    "experiments/session-trend/blocks.py": "groups by the text, only on days up to 2010, which have one name",
    "experiments/stereo-tail-steering/run.py": "checks one fixed date",
    "experiments/wearer_physics.py": "stops at a second way",
    "experiments/near_join.py": "GROUPS BY THE TEXT",
    "experiments/near_join_size.py": "GROUPS BY THE TEXT",
    "experiments/vowel_length.py": "GROUPS BY THE TEXT",
}


def kind(program):
    text = Path(program).read_text(errors="replace")
    lines = [x.strip() for x in text.splitlines() if FIELD.search(x)]
    if program in BY_HAND:
        return BY_HAND[program], lines
    if not lines:
        return "does not read the field itself", []
    found = [next((k for k, sign in KINDS if re.search(sign, x)), "LOOK") for x in lines]
    return "; ".join(sorted(set(found))), lines


def main():
    rows = [r for r in csv.DictReader(open(sys.argv[1])) if r["class"] == "not tested"]
    out, count = [], Counter()
    for r in rows:
        k, lines = kind(r["program"])
        count[k] += 1
        out.append((r["program"], k, lines[0][:120] if lines else ""))
        if "LOOK" in k:
            print("LOOK", r["program"], *lines, sep="\n    ")
    with open(sys.argv[2], "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([("program", "how it reads the date", "line"), *out])
    print(len(rows), "programs not tested")
    for k, n in count.most_common():
        print(f"{n:5} {k}")


if __name__ == "__main__":
    main()
