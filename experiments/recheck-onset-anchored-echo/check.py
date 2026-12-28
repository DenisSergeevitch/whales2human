"""Independently count the historical cases and enumerate echo maps exactly."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = set("061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b 119a 133a 134a".split())
BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
MODE = {
    "constant": (F(0), 2, 0, False),
    "constant_skip": (F(0), 2, 1, False),
    "moving_no_skip": (F(3, 100), 2, 0, False),
    "moving": (F(3, 100), 2, 1, False),
    "error0": (F(3, 100), 0, 1, False),
    "error1": (F(3, 100), 1, 1, False),
    "error4": (F(3, 100), 4, 1, False),
    "slope015": (F(3, 200), 2, 1, False),
    "slope06": (F(3, 50), 2, 1, False),
    "unbounded": (None, 2, 1, False),
    "missing_origin": (F(3, 100), 2, 1, True),
}


def parse(path):
    assert sha256(path.read_bytes()).hexdigest() == PIN
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as data:
        for line, row in enumerate(csv.DictReader(data), 2):
            tag = row["Tag"][2:]
            if tag not in TAGS or row["Focal"].strip() == "":
                continue
            count = int(F(row["nClicks"]))
            onset = F(row["TsTo"]) * 1000
            times = [onset]
            for idx in range(1, min(count, 41)):
                gap = F(row[f"ICI{idx}"] or "0") * 1000
                if gap <= 0:
                    break
                times.append(times[-1] + gap)
            tags[tag].append((onset, line, int(F(row["Focal"])), count,
                              tuple(times), row["REC"]))
    return tags


def deltas(row):
    clicks = row[4]
    return tuple(v - u for u, v in zip(clicks, clicks[1:]))


def select(tags):
    groups, retained, found = 0, 0, {}
    for tag, rows in tags.items():
        wearers = [r for r in rows if r[2] == 1]
        other_rows = [r for r in rows if r[2] == 0]
        discard = set()
        for o in other_rows:
            for w in wearers:
                spans_near = min(o[4][-1], w[4][-1]) + 1 >= max(o[0], w[0])
                if spans_near and any(abs(x - y) <= 1 for x in o[4] for y in w[4]):
                    discard.add(o[1])
                    break
                if (abs(o[0] - w[0]) <= 2000 and o[3] == w[3]
                    and len(o[4]) == len(w[4])
                    and all(abs(x - y) <= 10 for x, y in zip(deltas(o), deltas(w)))):
                    discard.add(o[1])
                    break
        blocks = []
        for row in sorted(r for r in rows if r[1] not in discard):
            if not blocks or row[0] > blocks[-1][1] + 30000:
                blocks.append(([row], row[4][-1]))
            else:
                seq, last = blocks.pop()
                blocks.append((seq + [row], max(last, row[4][-1])))
        for block, end in blocks:
            if end - block[0][0] < 25000 or not 2 <= sum(r[2] for r in block) <= len(block) - 2:
                continue
            groups += 1
            retained += len(block)
            for a, b in combinations(block, 2):
                if a[2] == b[2] or b[0] - a[0] >= 150:
                    continue
                has_mark = any(1 <= min(abs(x - y) for x in a[4]) < 20 for y in b[4])
                key = (tag, a[1], b[1]) if a[2] else (tag, b[1], a[1])
                found[key] = (a, b, has_mark)
    assert (groups, retained, len(found), sum(row[2] for row in found.values())) == (65, 2559, 116, 46)
    return found


def published():
    raw = subprocess.check_output(["git", "show", BASE + ":experiments/near-start-bound/results.txt"])
    section = raw.decode("utf-8").split("audit: tag wearer_line other_line mark stereo shift_mass review_priority\n")[-1]
    cases = {}
    for line in section.splitlines():
        tag, wearer, other, flag, *_ = line.split()
        cases[(tag, int(wearer), int(other))] = flag == "1"
    assert len(cases) == 116
    return cases


def valid_map(a, b, mapping, slope, uncertainty):
    intervals = []
    for origin, reflected in mapping:
        source, echo = a[origin], b[reflected]
        if source > echo + 2 * uncertainty:
            return False
        delay = echo - source
        width = (2 + (slope or 0)) * uncertainty
        lower, upper = max(0, delay - width), delay + width
        if lower > upper:
            return False
        intervals.append((source, lower, upper))
    if slope is None:
        return True
    # Interval-valued Lipschitz interpolation on a line. All the lower
    # cones must fit under every upper bound, which is also sufficient.
    return all(lo - hi <= slope * abs(x - y)
               for x, lo, _ in intervals for y, _, hi in intervals)


def prefix_possible(a, b, slope, uncertainty, allowed_skips, missing):
    # Deleting a B ordinal leaves the anchor and all observed A indices.
    lost_options = [None, *range(1, len(b))] if missing else [None]
    for lost in lost_options:
        echoes = [i for i in range(len(b)) if i != lost]
        remaining = len(echoes) - 1
        limit = min(len(a), len(echoes) + allowed_skips)
        for origins in combinations(range(1, limit), remaining):
            if valid_map(a, b, zip((0, *origins), echoes), slope, uncertainty):
                return True
    return False


def first_failure(a, b, mode):
    option = MODE[mode]
    return next((i for i in range(1, min(len(b), 5) + 1)
                 if not prefix_possible(a, b[:i], *option)), None)


def invariance(a, b):
    trials = 0
    for mode, option in MODE.items():
        for prefix in range(1, min(5, len(b)) + 1):
            partial = b[:prefix]
            cutoff = partial[-1] + 2 * option[1]
            earlier_a = tuple(x for x in a if x <= cutoff)
            late = tuple(cutoff + k for k in (1, 2, 700))
            before = prefix_possible(earlier_a, partial, *option)
            assert prefix_possible((*earlier_a, *late),
                                   (*partial, partial[-1] + 800)[:prefix], *option) == before
            assert prefix_possible(a, partial, *option) == before
            trials += 1
    return trials


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("retag_csv", type=Path)
    args = parser.parse_args()
    tags = parse(args.retag_csv)
    known = select(tags)
    assert {key: data[2] for key, data in known.items()} == published()
    checker = Path(__file__).with_name("score.py")
    with TemporaryDirectory() as work:
        output = Path(work) / "cases.json"
        subprocess.run([sys.executable, "-I", str(checker), str(args.retag_csv),
                        "--cases", str(output)], check=True, stdout=subprocess.PIPE)
        scored = json.loads(output.read_text(encoding="utf-8"))
    verified, trials = 0, 0
    observed_keys = set()
    for r in scored:
        wearer, other = (r["a"], r["b"]) if r["a_wearer"] else (r["b"], r["a"])
        key = (r["tag"], wearer, other)
        a, b, short = known[key]
        assert key not in observed_keys
        observed_keys.add(key)
        assert short == r["short"] and (a[1], b[1]) == (r["a"], r["b"])
        issue = ("cross_rec" if a[5] != b[5] else
                 "tied_start" if a[0] == b[0] else
                 "incomplete_a" if a[3] != len(a[4]) else
                 "too_short_b" if len(b[4]) < 2 else "")
        if issue:
            assert r["coverage"] == issue and "failures" not in r
            continue
        found = {mode: first_failure(a[4], b[4], mode) for mode in MODE}
        assert found == r["failures"], (key, found, r["failures"])
        failure = found["moving"]
        assert r["coverage"] == ("contradiction" if failure else
                                 "incomplete_b" if len(b[4]) < min(5, b[3]) else
                                 "compatible")
        aa, bb = a[4], b[4]
        if failure:
            assert F(r["failure_at_ms"]) == bb[failure - 1] + 4 - aa[0]
        else:
            mapping = [(origin, reflected) for reflected, origin in enumerate(r["prefix_map"])]
            assert valid_map(aa, bb, mapping, *MODE["moving"][:2])
        trials += invariance(aa, bb)
        verified += len(MODE)
    assert observed_keys == set(known)
    print(f"Matched 116 published pairs, including their 46 short-gap flags.")
    print(f"Agreed on {verified} scored pair-by-rule decisions and checked {trials} prefix invariances.")


if __name__ == "__main__":
    main()
