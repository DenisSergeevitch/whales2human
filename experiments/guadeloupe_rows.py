"""Rows and counts behind the Guadeloupe file cuts, as asked in the review of #447.

  guadeloupe_rows.py check                     recompute the page from the committed tables, no audio
  guadeloupe_rows.py pairs                     fetch only the files with separate pairs, print their rows
  guadeloupe_rows.py counts FILES JOINS WRONG  tables from the output of guadeloupe_cuts.py
  guadeloupe_rows.py readings WAV...           counts under other readings of the written rules

Except in readings, the detector and the history rules are those of
guadeloupe_cuts.py, unchanged. pairs and readings compare each WAV with
the SHA-256 in guadeloupe-members.tsv before they decode it. No mode here
checks the ZIP as a whole: guadeloupe_sequence.py and guadeloupe_cuts.py do.
Samples count from zero at 256 kHz, from the start of the named file.
"""

from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from struct import unpack_from
import subprocess
import sys
import time
import zlib

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from guadeloupe import RANGES  # noqa:E402
from guadeloupe_cuts import CUT, FILTER, MS, RATE, REG, SIDE, SIZE, Echo, echoes, filename, histories, lag_separation, pulses, select, similarity  # noqa:E402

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

SUMS = ("retained", "regular_fours", "eligible_fourth_pulses", "recent_pairs", "share_a_mark", "lag_failure", "offset_failure", "passed", "within_10_100_ms", *CONTROLS)
PAGE = {
    "original 25 files": (1159, 74, 74, 27, 27, 0, 0, 0, 0, 0, 0, 0, 0),
    "other 216 files": (10262, 475, 475, 107, 93, 8, 0, 6, 0, 1, 1, 0, 0),
    "all 241 files": (11421, 549, 549, 134, 120, 8, 0, 6, 0, 1, 1, 0, 0),
    "joins outside the original 25": (None, None, 131, 26, 23, 0, 0, 3, 0, 1, 0, 0, 0),
    "joins touching an original file": (None, None, 37, 12, 12, 0, 0, 0, 0, 0, 0, 0, 0),
    "all 240 joins": (11435, 535, 168, 38, 35, 0, 0, 3, 0, 1, 0, 0, 0),
    "the 230 left halves of the control": (None, None, 168, 38, 35, 0, 0, 3, 0, 1, 0, 0, 0),
    "wrong neighbors, i+11": (None, None, 154, 36, 33, 0, 0, 3, 0, 1, 0, 0, 0),
}  # what guadeloupe-remaining.md says, None where it gives no number. The last four are the controls.


def table(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def show(head, lines, out=sys.stdout):
    for line in [head, *lines]:
        print(*line, sep="\t", file=out)


def separate(name, x):
    """Every recent pair of regular histories without a common mark, in one file."""
    y = sosfilt(FILTER, x)
    yield from disjoint(name, histories(select(echoes(y, pulses(y))[1]["short"])[0])[0])


def disjoint(name, runs):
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


def decode(r, wav):
    """The samples of a recording, only if its bytes are those of the list."""
    if sha256(wav).hexdigest() != r["sha256"]:
        raise ValueError(f"SHA-256 mismatch: {r['file']}")
    return sf.read(io.BytesIO(wav), dtype="float64")[0]


def fetch(r):
    a, b = int(r["first_byte"]), int(r["last_byte"])
    data = b""
    for _ in range(20):  # the server often stops early, then ask for the rest
        rest = ["--range", f"{a + len(data)}-{b}", "--max-filesize", str(b - a + 1 - len(data))]
        data += subprocess.run(["curl", "--proto", "=https", "--http1.1", "-fsS", "--speed-limit", "500", "--speed-time", "400", *rest, URL], stdout=subprocess.PIPE).stdout
        if len(data) >= b - a + 1:
            break
        time.sleep(5)
    else:
        raise ValueError(f"The transfer of {r['file']} did not finish")
    if len(data) != b - a + 1 or data[:4] != b"PK\x03\x04":
        raise ValueError("Wrong byte range")
    return decode(r, zlib.decompress(data[30 + sum(unpack_from("<HH", data, 26)) :], -15))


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
    schedule = [(names[i], names[i + step]) for step in (1, 11) for i in range(241 - step)]
    assert [(r["first_file"], r["second_file"]) for r in joins] == schedule, "schedule of the joins"
    real, wrong = joins[:240], joins[240:]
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
        assert all(n in (None, total(rows, k)) for k, n in zip(SUMS, PAGE[label], strict=True)), label
    assert [total(files, k) for k in list(COUNTS)[:5]] == [204005, 12783, 719, 343, 300] and total(real, "inverted_matches") == 12797
    assert steps == [60 * RATE] * 240 and int(members[0]["sequence"]) == 11702272000
    for r in files + joins:
        v = {k: int(r[k]) for k in COUNTS}
        assert v["inverted_matches"] - v["several_later_peaks"] - v["shared_later_peak"] - v["earlier_peak_is_reflection"] == v["retained"]
        assert v["share_a_mark"] + v["lag_failure"] + v["offset_failure"] + v["passed"] == v["recent_pairs"]
    for r in files:  # without a central interval every regular history counts
        assert all(r[k] == r[k.replace("regular_fours", "fourth_pulses")] for k in CONTROLS) and r["regular_fours"] == r["eligible_fourth_pulses"]
    assert len({(r["file"], r["a4_start"], r["b4_start"]) for r in pairs}) == len(pairs) == 14, "a pair is missing or doubled"
    assert len({(r["file"], r[start], r[lag]) for r in pairs for start, lag in zip(MARKS[::2], MARKS[1::2])}) == 60, "different marks in the pairs"
    passed = [r for r in pairs if r["result"] == "pass"]
    for rows, minutes, least in ((pairs, 6, 138), (passed, 4, 236.5)):
        assert (len({r["file"] for r in rows}), min(abs(float(r["projected_gap_ms"])) for r in rows)) == (minutes, least)
    three = [filename(127), filename(127), filename(131)]  # 14:37 twice and 14:41, also with the wrong second half
    assert all([r["first_file"] for r in rows for _ in range(int(r["passed"]))] == three for rows in (real, wrong)), "the three pairs in the joins"
    for r in pairs:
        a, b = ([(int(r[f"{w}{n}_start"]), int(r[f"{w}{n}_lag"])) for n in range(1, 5)] for w in "ab")
        mine, other = ([t for p, lag in w for t in (p, p + lag)] for w in (a, b))
        assert min(abs(p - q) for p in mine for q in other) > 2 * REG  # neither starts nor returns in common
        for w in (a, b):  # each history regular, A recent enough
            lags = [lag for _, lag in w]
            gaps = [q[0] - p[0] for p, q in zip(w, w[1:])]
            mid = sorted(gaps)[1]
            assert 12 * MS <= min(lags) and max(lags) <= min(54 * MS, min(lags) + MS)
            assert 350 * MS <= min(gaps) and max(gaps) <= 1500 * MS and 100 * max(abs(g - mid) for g in gaps) <= 15 * mid
        assert 0 <= b[3][0] - a[3][0] < min(1500 * MS, int(r["a_period"]))
        la, lb = [x[1] for x in a], [x[1] for x in b]
        again = row(r["file"], a, b, period([x[0] for x in a]), period([x[0] for x in b]), max(min(la) - max(lb), min(lb) - max(la)))
        assert list(map(str, again)) == [r[k] for k in PAIRS], r["file"]
    for key, col in (("lag", "lag_failure"), ("offset", "offset_failure"), ("pass", "passed")):
        n = {f: sum(r["file"] == f and r["result"] == key for r in pairs) for f in names}
        assert all(int(r[col]) == n[r["file"]] for r in files)
        print("pairs without a common mark,", key, sum(n.values()), "within 10-100 ms", sum(r["result"] == key and r["within_10_100_ms"] == "yes" for r in pairs))
    print("all totals are those of the page")


def tally(edges, kept, joined=False):
    runs, _ = histories(kept)
    ends = [b for b in runs if not joined or 20 * RATE <= b.end < 40 * RATE]
    recent = [(a, b) for b in ends for a in runs[: runs.index(b)] if b.end - a.end < min(a.period, 1500 * MS)]
    apart = [v[-4:] for v in disjoint("", runs) if not joined or 20 * RATE <= v[15] < 40 * RATE]
    out = Counter(matches=len(edges), retained=len(kept), regular_fours=len(runs), eligible_fourth_pulses=len(ends), recent_pairs=len(recent))
    out.update(share_a_mark=len(recent) - len(apart), **{f"{k}_result": sum(v[2] == k for v in apart) for k in ("lag", "offset", "pass")})
    out.update(passed_10_100_ms=sum(v[2:] == ["pass", "yes"] for v in apart), failed_10_100_ms=sum(v[3] == "yes" and v[2] != "pass" for v in apart))
    return out


def readings(paths):
    """Rules that the plans leave open, each decided the other way with all else as in the program.
    The exclusions one after another are not in the plan. They show what its full list changes."""
    narrow = butter(2, (4000, 30000), "bandpass", fs=RATE, output="sos")
    sums = {k: Counter() for k in ("as in the program", "filter of fourth order in all", "12-54 ms between block centers", "exclusions one after another", "last 4 ms kept", "joins as in the program", "joins, filter of fourth order in all")}

    def short(y, pk):
        return echoes(y, pk)[1]["short"]

    before, joins, names = None, 0, [filename(i) for i in range(241)]
    manifest = {r["file"]: r for r in table("guadeloupe-members.tsv")}
    for path in paths:
        x = decode(manifest[Path(path).name], Path(path).read_bytes())
        y, z = sosfilt(FILTER, x), sosfilt(narrow, x)
        pk, wide = pulses(y), pulses(z)
        late = pulses(np.append(y, np.zeros(RATE)))
        late = late[late < len(y)]
        near = [(int(p), int(q)) for p in pk for q in pk if 12 * MS <= q - p <= 54 * MS]
        near = [Echo(p, q, q - p + s, c) for p, q in near for s, c, ratio in [similarity(y, p, q)] if c <= -0.65 and 0.07**2 <= ratio <= 1]
        edges = short(y, pk)
        n = Counter(e.start for e in edges)
        turns = [e for e in edges if n[e.start] == 1]
        n = Counter(e.other for e in turns)
        turns = [e for e in turns if n[e.other] == 1]
        returns = {e.other for e in turns}
        found = [(pk, edges, select(edges)[0]), (wide, short(z, wide), None), (pk, near, None), (pk, edges, [e for e in turns if e.start not in returns])]
        found.append((late, short(y, late[late <= len(y) - SIDE - REG]), None))
        for total_, (peaks, e, kept) in zip(sums.values(), found):
            total_.update(candidate_peaks=len(peaks), **tally(e, select(e)[0] if kept is None else kept))
        minute = names.index(Path(path).name)
        if before and before[0] == minute - 1:  # real neighbors only
            w = np.concatenate([before[1][CUT:], x[:CUT]])
            joins += 1
            for total_, f in zip(list(sums.values())[-2:], (FILTER, narrow)):
                y = sosfilt(f, w)
                pk = pulses(y)
                total_.update(candidate_peaks=len(pk), **tally(short(y, pk), select(short(y, pk))[0], True))
        before = minute, x
    head = ["candidate_peaks", *tally([], [])]
    show(["reading", "windows", *head], [[k, joins if k.startswith("joins") else len(paths), *(v[h] for h in head)] for k, v in sums.items()])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Run with assertions enabled")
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
    elif mode == "readings" and len(sys.argv) > 2:
        readings(sorted(sys.argv[2:], key=lambda p: Path(p).name))
    else:
        raise SystemExit(__doc__)
