"""Rows and counts behind the Guadeloupe file cuts, as asked in the review of #447.

  guadeloupe_rows.py check                     recompute the page from the committed tables, no audio
  guadeloupe_rows.py pairs                     fetch only the files with separate pairs, print their rows
  guadeloupe_rows.py counts FILES JOINS WRONG  tables from the output of guadeloupe_cuts.py

The detector and the history rules are those of guadeloupe_cuts.py, unchanged.
Samples count from zero at 256 kHz, from the start of the named file.
"""

import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from struct import unpack_from
import subprocess
import sys
import zlib

import soundfile as sf
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from guadeloupe import RANGES  # noqa:E402
from guadeloupe_cuts import FILTER, MS, RATE, SIZE, echoes, filename, histories, lag_separation, pulses, select  # noqa:E402

URL = "https://www.seanoe.org/data/00965/107662/data/121020.zip"
MARKS = [f"{who}{n}_{what}" for who in "ab" for n in range(1, 5) for what in ("start", "lag")]
PAIRS = ["file", *MARKS, "a_period", "b_period", "lag_separation", "offset_spread", "age", "projected_gap", "projected_gap_ms", "result", "within_10_100_ms"]
COUNTS = {
    "candidate_peaks": "peaks", "inverted_matches": "matches", "several_later_peaks": "duplicate_start",
    "shared_later_peak": "shared_end", "earlier_peak_is_reflection": "earlier_reflection", "retained": "kept",
    "regular_fours": "regular4", "eligible_fourth_pulses": "anchors", "recent_pairs": "recent", "share_a_mark": "shared",
    "lag_failure": "similar_lag", "offset_failure": "parallel", "passed": "eligible_links", "within_10_100_ms": "near",
}  # fmt: skip
CONTROLS = {"positive_regular_fours": ("positive", "regular4"), "positive_fourth_pulses": ("positive", "anchors"), "long_regular_fours": ("long", "regular4"), "long_fourth_pulses": ("long", "anchors")}


def table(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def show(head, lines, out=sys.stdout):
    for line in [head, *lines]:
        print(*line, sep="\t", file=out)


def separate(name, x):
    """Every recent pair of regular histories without a common mark, in one file."""
    y = sosfilt(FILTER, x)
    runs, _ = histories(select(echoes(y, pulses(y))[1]["short"])[0])
    for j, b in enumerate(runs):
        for a in runs[:j][::-1]:
            age = b.end - a.end
            if age >= 1500 * MS:
                break
            if age >= a.period or a.footprint & b.footprint:
                continue
            yield row(name, [(e.start, e.lag) for e in a.marks], [(e.start, e.lag) for e in b.marks], a.period, b.period, lag_separation(a, b))


def row(name, a, b, a_period, b_period, separation):
    offsets = [p[0] - q[0] for p, q in zip(a, b)]
    age = b[3][0] - a[3][0]
    gap = b_period + age - a_period
    spread = max(offsets) - min(offsets)
    result = "lag" if separation < 4 * MS else "offset" if spread <= 3 * MS else "pass"
    near = "yes" if 10 * MS <= abs(gap) <= 100 * MS else "no"
    marks = [v for mark in a + b for v in mark]
    return [name, *marks, a_period, b_period, separation, spread, age, gap, round(gap / MS, 3), result, near]


def fetch(r):
    a, b = int(r["first_byte"]), int(r["last_byte"])
    data = subprocess.check_output(["curl", "--proto", "=https", "-fsS", "--retry", "2", "--range", f"{a}-{b}", URL])
    if len(data) != b - a + 1 or data[:4] != b"PK\x03\x04":
        raise ValueError("Wrong byte range")
    wav = zlib.decompress(data[30 + sum(unpack_from("<HH", data, 26)) :], -15)
    if sha256(wav).hexdigest() != r["sha256"]:
        raise ValueError("SHA-256 mismatch")
    return sf.read(io.BytesIO(wav), dtype="float64")[0]


def counts(paths):
    for path, name, step in zip(paths, ("file", "join", "join"), (0, 1, 11)):
        with open(path) as f:
            for r in map(json.loads, f):
                assert r["step"] == step
                i = r["index"]
                names = [filename(i)] if step == 0 else [filename(i), filename(i + step)]
                v = [r["peaks"] if k == "peaks" else r["short"].get(k, 0) for k in COUNTS.values()]
                yield name, [*names, *v, *(r[m].get(k, 0) for m, k in CONTROLS.values())]


def period(starts):
    gaps = sorted(q - p for p, q in zip(starts, starts[1:]))
    return gaps[1]


def total(rows, key):
    return sum(int(r[key]) for r in rows)


def check():
    files, joins, pairs, members = (table(f"guadeloupe-{x}.tsv") for x in ("file-counts", "join-counts", "pairs", "members"))
    names = [filename(i) for i in range(241)]
    pins = dict(reversed(n.split()) for n in (HERE / "guadeloupe.sha256").read_text().splitlines())
    first = list(pins)
    assert [r["file"] for r in files] == [r["file"] for r in members] == names and names[::10] == first
    ends = [(int(r["first_byte"]), int(r["last_byte"])) for r in members]
    assert ends[0][0] == 0 and all(q[0] == p[1] + 1 for p, q in zip(ends, ends[1:])) and ends[-1][1] < SIZE
    assert ends[::10] == RANGES and all(r["sha256"] == pins[r["file"]] for r in members[::10])
    steps = [int(q["sequence"]) - int(p["sequence"]) for p, q in zip(members, members[1:])]
    print("members", len(members), "outside #188", len(members) - len(first), "counter steps of 15,360,000:", steps.count(60 * RATE), "of", len(steps))
    real = [r for r in joins if names.index(r["second_file"]) - names.index(r["first_file"]) == 1]
    wrong = [r for r in joins if names.index(r["second_file"]) - names.index(r["first_file"]) == 11]
    assert (len(real), len(wrong), len(joins)) == (240, 230, 470)
    touch = [r for r in real if {r["first_file"], r["second_file"]} & set(first)]
    for label, rows in (
        ("original 25 files", [r for r in files if r["file"] in first]),
        ("other 216 files", [r for r in files if r["file"] not in first]),
        ("all 241 files", files),
        ("joins outside the original 25", [r for r in real if r not in touch]),
        ("joins touching an original file", touch),
        ("all 240 joins", real),
        ("the 230 left halves of the control", real[:230]),
        ("wrong neighbors, i+11", wrong),
    ):
        print(label, len(rows), {k: total(rows, k) for k in (*COUNTS, *CONTROLS)})
    for r in files + joins:
        v = {k: int(r[k]) for k in COUNTS}
        assert v["inverted_matches"] - v["several_later_peaks"] - v["shared_later_peak"] - v["earlier_peak_is_reflection"] == v["retained"]
        assert v["share_a_mark"] + v["lag_failure"] + v["offset_failure"] + v["passed"] == v["recent_pairs"]
    for r in pairs:
        a, b = ([(int(r[f"{w}{n}_start"]), int(r[f"{w}{n}_lag"])) for n in range(1, 5)] for w in "ab")
        assert len({p for p, _ in a + b}) == 8
        la, lb = [x[1] for x in a], [x[1] for x in b]
        again = row(r["file"], a, b, period([x[0] for x in a]), period([x[0] for x in b]), max(min(la) - max(lb), min(lb) - max(la)))
        assert list(map(str, again)) == [r[k] for k in PAIRS], r["file"]
    for key, col in (("lag", "lag_failure"), ("offset", "offset_failure"), ("pass", "passed")):
        n = {f: sum(r["file"] == f and r["result"] == key for r in pairs) for f in names}
        assert all(int(r[col]) == n[r["file"]] for r in files)
        print("pairs without a common mark,", key, sum(n.values()), "within 10-100 ms", sum(r["result"] == key and r["within_10_100_ms"] == "yes" for r in pairs))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "check":
        check()
    elif mode == "pairs":
        manifest = {r["file"]: r for r in table("guadeloupe-members.tsv")}
        wanted = [r["file"] for r in table("guadeloupe-file-counts.tsv") if int(r["recent_pairs"]) > int(r["share_a_mark"])]
        show(PAIRS, (line for name in wanted for line in separate(name, fetch(manifest[name]))))
    elif mode == "counts" and len(sys.argv) == 5:
        rows = list(counts(sys.argv[2:]))
        for kind, head in (("file", ["file"]), ("join", ["first_file", "second_file"])):
            with open(f"guadeloupe-{kind}-counts.tsv", "x") as f:
                show([*head, *COUNTS, *CONTROLS], [r for k, r in rows if k == kind], f)
    else:
        raise SystemExit(__doc__)
