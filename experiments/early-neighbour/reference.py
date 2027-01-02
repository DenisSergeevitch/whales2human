"""Reference inputs adapted from @ormeilu, T-3700 (eabe1a24)."""

from collections import Counter, defaultdict
from hashlib import file_digest
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLE = HERE.parent / "whale-minutes"
SITE = "BLE2018-384"
DIGEST = "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4"


def check(path, expected):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Digest mismatch: {path.name}")


for line in (HERE / "inputs.sha256").read_text().splitlines():
    digest, name = line.split("  ")
    check(ROOT / name, digest)

sys.path[:0] = [str(HERE), str(TABLE), str(HERE.parent / "recheck-adeon-new-track-directional-pace")]
import listen
import numpy as np
import pyarrow.parquet as pq
import score
import tables


def signature(case, tracks):
    if not case:
        return None
    return (case["a"], case["source"], case["recipient"],
            *(int(tracks[case[k]]["first"]) for k in ("source", "recipient")),
            *(round(1000 * math.exp(case[k])) for k in ("cue", "x", "pre", "pre_prev")))


def detections(path, stamps):
    fields = {0: "second", 1: "loud", 2: "x", 3: "y", 4: "up", 7: "alike", 8: "khz"}
    tab = pq.read_table(path, columns=["recording", *fields.values()],
                        filters=[("recording", "in", sorted(stamps))], use_threads=False)
    stamps = tab["recording"].to_numpy()
    d = np.zeros((len(tab), 10), dtype="f4")
    for col, field in fields.items():
        d[:, col] = tab[field].to_numpy()
    return {s: d[stamps == s] for s in sorted(set(stamps))}


def rebuild(d, stamp, duration, a):
    # T-2986 stores the transformed delays, without the original extra precision.
    cal = listen.array(SITE, stamp)
    # Released directions are already calibrated.
    cal = cal | {"T": np.eye(3)}
    kept = tables.alone(listen.whales(d, cal, duration))
    tracks, rows, times = {}, {}, {}
    for n, (s, g, t) in enumerate(kept):
        # The parent also returns unused quality and depth diagnostics. Leave them missing.
        tracks[n] = dict(first=int(s[0]), last=int(s[-1]), uneven="", steady=0)
        times[n] = set(t[(t >= 60 * a) & (t < 60 * (a + 1))])
        bearing = np.unwrap(listen.lander.azel(g, cal["up"])[0], period=360)
        level = d[np.searchsorted(d[:, 0], t.astype("f4")), 1]
        gaps, ends = tables.pace.pace(t)
        for m in range(int((s[0] - 30) // 60), int((s[-1] + 30) // 60)):
            own = (t >= m * 60) & (t < m * 60 + 60)
            steady = gaps[(ends >= m * 60) & (ends < m * 60 + 60)]
            angle = tables.compass(np.interp(60 * m + 30, s, bearing))
            rows[n, m] = dict(clicks=int(own.sum()), bearing=tables.cell(angle, 1),
                              loud=tables.cell(tables.middle(level[own]), 1), depth="", range="",
                              interval=tables.cell(np.median(steady), 3) if len(steady) >= 5 else "")
    return tracks, rows, times, kept


def inputs(path):
    check(path, DIGEST)
    cases = []
    for line in (HERE / "plan.md").read_text().splitlines():
        if line.startswith("| 20"):
            _, group, new, control, _ = line.split("|")
            for continuing, arm in enumerate([new, control]):
                for item in arm.strip().split(", "):
                    if item != "—":
                        stamp, a, pair = item.split()
                        i, j = map(int, pair.split("/"))
                        cases.append((stamp, group.strip(), bool(continuing), int(a), i, j))
    stamps = {c[0] for c in cases}
    assert len(cases) == 18 and len(stamps) == 17
    data = detections(path, stamps)
    tracks, minutes, records = defaultdict(dict), defaultdict(dict), {}
    for folder in ("recordings", "whales", "minutes"):
        for r in score.read_rows(TABLE / folder / (SITE + ".csv.gz")):
            s = r["recording"]
            if s not in stamps:
                continue
            if folder == "recordings":
                records[s] = r
            elif folder == "whales":
                tracks[s][int(r["whale"])] = r
            else:
                minutes[s][int(r["whale"]), int(r["minute"])] = r

    for s, group, cont, a, i, j in cases:
        rec, d = records[s], data[s]
        assert len(d) == int(rec["clicks"]) and np.all(np.diff(d[:, 0]) >= 0)
        ref = score.extract(rec, tracks[s], minutes[s], cont, Counter())
        full, rows, times, kept = rebuild(d, s, int(rec["seconds"]), a)
        replay = score.extract(rec, full, rows, cont, Counter())
        assert signature(ref, tracks[s]) == signature(replay, full)
        assert signature(ref, tracks[s])[:3] == (a, i, j)
        yield s, group, cont, a, rec, d, ref, full[i]["first"], times[i], times[j], kept[j][2]
