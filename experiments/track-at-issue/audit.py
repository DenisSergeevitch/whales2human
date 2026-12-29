"""Reapply the T-3234 issue rule after truncating T-2986 detections."""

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
import recount
import score
import tables


def opportunities():
    inventory = score.load_inventory(ROOT)
    recordings = {}
    for site in sorted(s for s in inventory if s.startswith("BLE")):
        rows = score.read_rows(TABLE / "recordings" / (site + ".csv.gz"))
        recordings[site] = score.keyed(rows, lambda r: r["recording"])
    common = {s: inventory[s] & rec.keys() for s, rec in recordings.items()}
    groups = score.coverage_groups(common)
    days = {r["day"]: r["kind"] for r in score.read_rows(TABLE / "days.csv") if r["recorder"] == SITE}
    tracks, minutes = defaultdict(dict), defaultdict(dict)
    for folder, out in (("whales", tracks), ("minutes", minutes)):
        for r in score.read_rows(TABLE / folder / (SITE + ".csv.gz")):
            key = int(r["whale"])
            if folder == "minutes":
                key = key, int(r["minute"])
            out[r["recording"]][key] = r
    rejected = Counter()
    cases = []
    for stamp in sorted(common[SITE]):
        record = recordings[SITE][stamp]
        kind = days.get(stamp[:8]) or "unknown"
        if kind == "other":
            rejected["other"] += 1
            continue
        if not score.value(record, "fit") >= 70:
            rejected["fit"] += 1
            continue
        for continuing in (True, False):
            case = score.extract(record, tracks[stamp], minutes[stamp], continuing, Counter())
            if not case:
                rejected["continuing" if continuing else "new"] += 1
                continue
            short = through(minutes[stamp], case["a"])
            control = score.extract(record, tracks[stamp], short, continuing, Counter())
            original = signature(case, tracks[stamp])
            if signature(control, tracks[stamp]) != original:
                raise ValueError("Minute deletion changed " + stamp)
            cases.append((stamp, record, groups["BLE", stamp[:8]], kind, continuing, case, original))
    print("intersection", len(common[SITE]), "inventory only", len(inventory[SITE] - common[SITE]),
          "table only", len(recordings[SITE].keys() - common[SITE]), "excluded", dict(rejected))
    print("negative control unchanged", len(cases), "files", len({c[0] for c in cases}))
    return cases


def through(rows, a):
    return {k: v for k, v in rows.items() if k[1] <= a}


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


def rebuild(d, stamp, duration, a, *, transformed=True):
    # T-2986 stores the transformed delays, without the original extra precision.
    cal = listen.array(SITE, stamp)
    if transformed:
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
    return tracks, rows, times


def matches(old, new):
    return [k for k, t in new.items() if 2 * len(t & old) > max(len(t), len(old))]


def forecast(case):
    history = case["x"] + score.clip(case["pre"] - case["pre_prev"], math.log(1.10))
    shift = score.clip(case["cue"] - case["x"], math.log(1.25)) / 4
    return history, history + shift, np.sign(shift)


def milliseconds(case):
    return " ".join(f"{1000 * math.exp(v):.3f}" for v in forecast(case)[:2])


def compare(case, d):
    stamp, record, group, kind, continuing, original, sig = case
    a, i, j, first, other = sig[:5]
    cutoff = 60 * (a + 1)
    seconds = int(record["seconds"])
    if len(d) != int(record["clicks"]) or np.any(np.diff(d[:, 0]) < 0):
        raise ValueError("Detection count or order " + stamp)
    full, rows, times = rebuild(d, stamp, seconds, a)
    offline = score.extract(record, full, rows, continuing, Counter())
    replay = signature(offline, full)
    arm = "continuing" if continuing else "new"
    key = f"{arm} {stamp} {group} {kind} {a} {i}/{j} {original['status']}"
    if replay != sig:
        print(key, "unverified", sig, "vs", replay)
        return
    prefix = d[d[:, 0] < cutoff]
    tracks, rows, clicks = rebuild(prefix, stamp, cutoff, a)
    rows = through(rows, a)
    selected = score.extract(record, tracks, rows, continuing, Counter())
    recount.verify(tracks, rows, a, seconds, continuing, selected)
    A, B = matches(times[i], clicks), matches(times[j], clicks)
    p = original["p"]
    history = (len(B) == 1 and score.covered(tracks, rows, B[0], p, a)
               and all(score.value(rows[B[0], m], "loud") >= 15 for m in (p - 1, p, a)))
    if not continuing:
        centres = list(range(first, cutoff - 30 + 1, 30))
        if len(centres) >= 5 or any(tracks[k]["first"] == first for k in A):
            raise ValueError("Unexpected new-track support " + stamp)
    if len(A) != 1 or len(B) != 1:
        reason = f"matches={len(A)}/{len(B)}"
    else:
        reason = recount.failure(tracks, rows, A[0], B[0], a, continuing) or "eligible"
    changes = ""
    if not selected:
        outcome = "lost"
    elif selected["a"] < a:
        outcome = "earlier"
    elif len(A) > 1 or len(B) > 1:
        outcome = "ambiguous"
    elif A != [selected["source"]] or B != [selected["recipient"]]:
        outcome = "different"
    elif not continuing and first != tracks[A[0]]["first"]:
        outcome = "onset"
    else:
        outcome = "retained"
        changes = ",".join(k for k, x, y in zip(("history", "adjusted", "sign"),
                           forecast(original), forecast(selected)) if abs(x - y) > 1e-12) or "equal"
        if changes != "equal":
            print("ms", stamp, milliseconds(original), "->", milliseconds(selected))
    possible = max(first, other) + 150 <= cutoff
    print(key, f"{len(prefix)}/{len(d)}", "slots", int(possible), "history", int(history),
          outcome, reason, changes or "-")
    return dict(arm=arm, day=stamp[:8], encounter=group, outcome=outcome, history=history,
                slots=possible, changes=changes, kind=kind)


def summarize(rows):
    for arm in ("continuing", "new"):
        parts = [r for r in rows if r["arm"] == arm]
        print(arm, "verified", len(parts), dict(Counter(r["outcome"] for r in parts)),
              "history", sum(r["history"] for r in parts), "slots", sum(r["slots"] for r in parts),
              "retained forecasts", dict(Counter(r["changes"] for r in parts if r["changes"])))
        for field in ("day", "encounter"):
            groups = sorted({r[field] for r in parts})
            fractions = []
            for g in groups:
                rest = [r for r in parts if r[field] != g]
                if rest:
                    fractions.append(sum(r["outcome"] == "lost" for r in rest) / len(rest))
            print(field, len(groups), "omit one, loss range",
                  (min(fractions), max(fractions)) if fractions else "unsupported")


if __name__ == "__main__":
    path = Path(sys.argv[1])
    check(path, DIGEST)
    cases = opportunities()
    data = detections(path, {case[0] for case in cases})
    summarize([r for c in cases if (r := compare(c, data[c[0]]))])
