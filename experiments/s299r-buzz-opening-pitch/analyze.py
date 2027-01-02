"""Split a matched pitch difference at the first mark of the next train."""

import csv
import hashlib
import io
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
NUMERIC = "sfromtot duration ClickN depth_last vspeed_mean pitch_first pitch_mean".split()
FIELDS = NUMERIC + ["ExposureType", "label", "nextLabel"]
SCALE = 1_000_000


def read(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        sys.exit("S299R SHA-256 mismatch")
    by_tag = defaultdict(lambda: defaultdict(list))
    for i, row in enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), 1):
        event = {k: row[k].strip() for k in FIELDS}
        for k in NUMERIC:
            x = Decimal(event[k]) if event[k] not in ("", "NA") else None
            event[k] = x if x is not None and x.is_finite() else None
        tag, start = row["ind"].strip(), event["sfromtot"]
        if not tag or start is None:
            sys.exit("Missing tag or clock")
        by_tag[tag][start].append((i, event))
    return by_tag


def transitions(groups, clean, counts):
    seq = []
    cut = Decimal("Infinity")
    for t, rows in sorted(groups.items()):
        i, first = rows[0]
        counts["extra_rows"] += len(rows) - 1
        if any(r["ExposureType"] in ("CAS", "HPS", "MPS")
               for _, r in (rows if clean else rows[:1])):
            cut = min(cut, t)
        if clean and any(r != first for _, r in rows):
            counts["conflicting_starts"] += 1
            seq.append(None)
            continue
        r = first.copy()
        if not clean:
            for k in NUMERIC:
                if r[k] is not None:
                    r[k] = float(r[k])
        r["id"] = i
        seq.append(r)
    if not clean:
        cut = float(cut)

    def reliable(row):
        n = row["ClickN"]
        return (row["label"] == "RC" and n is not None and n >= 5
                and (n <= 5 * row["duration"] if clean else n / row["duration"] <= 5))

    for a, b in itertools.pairwise(seq):
        counts["adjacent"] += 1
        if a is None or b is None:
            counts["barrier"] += 1
        elif any(r["ExposureType"] != "BP" or r["sfromtot"] >= cut for r in (a, b)):
            counts["exposure"] += 1
        elif any(not r["duration"] or r["duration"] < 0 for r in (a, b)):
            counts["duration"] += 1
        elif clean and any(r["sfromtot"] + r["duration"] >= cut for r in (a, b)):
            counts["end"] += 1
        elif not reliable(a) or not (reliable(b) or a["nextLabel"] == b["label"] == "BUZZ"):
            counts["labels_or_rate"] += 1
        elif a["depth_last"] is None or any(r[k] is None for r in (a, b)
                                             for k in ("pitch_mean", "vspeed_mean")):
            counts["motion"] += 1
        else:
            gap = b["sfromtot"] - (a["sfromtot"] + a["duration"])
            if gap > 60 or (clean and gap < 0):
                counts["gap"] += 1
                if gap < 0:
                    counts["negative_" + b["label"]] += 1
                    if gap > Decimal("-1e-9"):
                        counts["sub_ns_" + b["label"]] += 1
            elif a["pitch_first"] is None or b["pitch_first"] is None:
                counts["opening"] += 1
            else:
                counts[b["label"]] += 1
                yield a, b, gap


def matches(case, ctrl, level):
    a, b, gap = case
    c, d, pause = ctrl
    if abs(a["vspeed_mean"] - c["vspeed_mean"]) >= (Decimal("0.2") if level else 0.2):
        return False
    if abs(a["depth_last"] - c["depth_last"]) >= 100:
        return False
    if level and {a["id"], b["id"]} & {c["id"], d["id"]}:
        return False
    if level >= 2:
        x, y = b["duration"], d["duration"]
        return x <= 2 * y and y <= 2 * x and abs(gap - pause) <= 10
    return True


def components(pair):
    a, b, _ = pair
    # T, E, W, P and vertical speed change use integer micro-units.
    af, am, bf, bm = (round(math.degrees(float(r["pitch_" + k])) * SCALE)
                      for r in (a, b) for k in ("first", "mean"))
    speed = [round(float(r["vspeed_mean"]) * SCALE) for r in (a, b)]
    return bm - am, bf - am, bm - bf, am - af, speed[1] - speed[0]


def average(vectors):
    return tuple(mean(Fraction(x) for x in col) for col in zip(*vectors))


def show(vector):
    return [round(float(v / SCALE), 6) for v in vector]


def block_stats(values):
    blocks = defaultdict(list)
    for day, vector in values.items():
        group = "sw16_134" if day in ("sw16_135", "sw16_136") else day
        blocks[group].append(vector)
    means = {g: average(rows) for g, rows in blocks.items()}
    ds = [v[-1] for v in means.values()]
    tail = sum(abs(sum(x * s for x, s in zip(ds, signs))) >= abs(sum(ds))
               for signs in itertools.product((-1, 1), repeat=len(ds)))
    loo = {g: show([(sum(ds) - v[-1]) / (len(ds) - 1)])[0]
           for g, v in means.items() if len(ds) > 1}
    return {"blocks": len(ds), "block_mean": show(average(means.values())),
            "tail": [tail, 2 ** len(ds)], "omit": loo}


def analyze(data, level):
    counts, use, wins = Counter(), Counter(), Counter()
    all_buzz, selected = defaultdict(list), defaultdict(list)
    cases = Counter()
    edges, exact = [], []
    for tag, rows in sorted(data.items()):
        if level == 3 and (tag.startswith("sw16") or tag == "sw17_184a"):
            continue
        day = tag[:-1]
        pairs = list(transitions(rows, level > 0, counts))
        buzz = [p for p in pairs if p[1]["label"] == "BUZZ"]
        rc = [p for p in pairs if p[1]["label"] == "RC"]
        if len(buzz) >= 5:
            all_buzz[day].append(average([components(p) for p in buzz]))
            counts["raw_n"] += len(buzz)
        matched = []
        for p in buzz:
            pool = [q for q in rc if matches(p, q, level)]
            if pool:
                matched.append((p, pool))
            else:
                counts["unmatched"] += 1
        if len(matched) < 5:
            counts["below_floor"] += len(matched)
            continue
        counts["tags"] += 1
        scores = []
        for p, pool in matched:
            cases[day] += 1
            for q in pool:
                use[q[0]["id"]] += 1
                edges.append((p[0]["id"], p[1]["id"], q[0]["id"], q[1]["id"]))
            raw = components(p)
            ref = average([components(q) for q in pool])
            # Also verify all case values before any rounding of output means.
            exact.append((p[0]["id"], *raw, *(int(v * len(pool)) for v in ref)))
            delta = tuple(x - y for x, y in zip(raw, ref))
            t, e, w = delta[:3]
            assert t == e + w
            wins["positive" if w > 0 else "negative" if w < 0 else "tie"] += 1
            scores.append(raw + ref + delta + (w - e,))
        selected[day].append(average(scores))
    daily = {day: average(rows) for day, rows in selected.items()}
    digest = hashlib.sha256("".join("%d,%d,%d,%d\n" % edge for edge in sorted(edges)).encode())
    score_hash = hashlib.sha256()
    for record in sorted(exact):
        score_hash.update((",".join(map(str, record)) + "\n").encode())
    result = {"flow": {k: v for k, v in counts.items() if v},
              "scores_sha256": score_hash.hexdigest(),
              "raw": show(average([average(v) for v in all_buzz.values()])),
              "W_signs": dict(wins),
              "control_use": [len(use), sum(use.values()), max(use.values(), default=0)],
              "matches_sha256": digest.hexdigest(), "day_mean": show(average(daily.values())),
              "daily": {k: [cases[k], len(selected[k]), *show(v[10:])] for k, v in daily.items()}}
    return result | block_stats(daily)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: analyze.py Supplement_data.csv")
    source = read(sys.argv[1])
    out = {name: analyze(source, i) for i, name in enumerate(("parent", "clean", "windows", "heading"))}
    parent = out["parent"]
    if (len(parent["daily"]) != 12 or sum(r[0] for r in parent["daily"].values()) != 834
            or round(parent["day_mean"][10], 2) != 5.96):
        sys.exit("Parent result did not reproduce")
    print(json.dumps(out, indent=2, sort_keys=True))
