"""T-3419. A side bet on the next measured drift. Python 3.11+, standard library."""

import csv
import gzip
import hashlib
import itertools
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"
RANGES = re.findall(r"^(\d{8}) (\d{8})$", (HERE / "plan.md").read_text(), re.MULTILINE)
MODELS = ("motion", "cue", "rotated", "reverse", "own", "coin")
counts = Counter()


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def verify():
    hashes = list(read(HERE / "inputs.csv"))
    assert len(hashes) == 74 and len(RANGES) == 14
    for row in hashes:
        if hashlib.sha256((HERE.parent / row["file"]).read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(row["file"])
    return sorted(
        Path(r["file"]).name.split(".")[0]
        for r in hashes
        if r["file"].startswith("whale-minutes/minutes/")
    )


def site(rec):
    return "NEC" if rec.isdigit() else rec[:3]


def network(rec):
    return "AEON" if site(rec) in {"NEC", "AE2"} or rec == "WIL2020-371" else "ADEON"


def recordings(rec, kinds, omit):
    for r in read(DATA / "recordings" / (rec + ".csv.gz")):
        file = r["recording"]
        length = int(r["seconds"])
        counts["recordings"] += 1
        if site(rec) == "NEC":
            end = datetime.strptime(file, "%Y%m%dT%H%M%SZ") + timedelta(seconds=length - 1)
            if not any(a <= file[:8] and end.strftime("%Y%m%d") <= b for a, b in RANGES):
                counts["outside_dev"] += 1
                continue
        if (rec, file) in omit:
            counts["omitted"] += 1
        elif not float(r["fit"] or 0) >= 70:
            counts["poor_fit"] += 1
        elif kinds.get((rec, file[:8])) == "other":
            counts["other_day"] += 1
        else:
            counts["kept_files"] += 1
            yield file, length


def angle(a, b):
    # Integer tenths, including exact ties across the wrap.
    return (a - b + 1800) % 3600 - 1800


def clip(x):
    return max(-1, min(x, 1))


def sign(x):
    return (x > 0) - (x < 0)


def vote(sides, values):
    return 0.1 * mean(s * c for s, c in zip(sorted(sides), values, strict=True))


def result(probability, y):
    if not isinstance(y, int):
        return "-"
    if probability == 0.5:
        return "tie"
    return "hit" if (probability > 0.5) == y else "miss"


def forecast(rows, m, tally):
    hist = {}
    for w, minutes in rows.items():
        a, b = minutes.get(m - 1), minutes.get(m)
        if not a or not b:
            continue
        tally["consecutive"] += 1
        if any(n < 12 or theta is None or gap <= 0 for n, theta, gap in (a, b)):
            tally["weak_history"] += 1
            continue
        hist[w] = (
            a[1],
            b[1],
            clip(angle(b[1], a[1]) / 20),
            clip(math.log(a[2] / b[2]) / math.log(1.1)),
        )
    out = {}
    for w, (old, now, drift, pace) in hist.items():
        sides = {}
        for j, (prev, cur, _, _) in hist.items():
            d0, d = angle(prev, old), angle(cur, now)
            if 150 <= abs(d) <= 1650 and 150 <= abs(d0) <= 1650 and d * d0 > 0:
                s = sign(d)
                sides[s] = min((abs(d), j), sides.get(s, (1800, 0)))
        if not sides:
            tally["no_side"] += 1
            continue
        flank = [sides[s][1] for s in sorted(sides)]
        projected = [
            hist[j][2] * math.cos(math.radians(sides[s][0] / 10))
            for s, j in zip(sorted(sides), flank)
        ]
        own = 0.5 + 0.2 * drift
        p = own + 0.1 * mean(projected)
        changes = [hist[j][3] for j in flank]

        delta = vote(sides, changes)
        # [B, minus, plus] -> [minus, plus, B], skipping any absent side.
        rotated = vote(sides, changes[1:] + [pace])
        out[w] = {
            "minus": sides[-1][1] if -1 in sides else "",
            "plus": sides[1][1] if 1 in sides else "",
            "prior": sign(drift),
            "vote": sign(delta),
            "motion": p,
            "cue": p + delta,
            "rotated": p + rotated,
            "reverse": p - delta,
            "own": own,
            "coin": 0.5,
        }
    return out


def target(minutes, start, length):
    if (start + 2) * 60 > length:
        return "edge"
    a, b = minutes.get(start), minutes.get(start + 1)
    if not a or not b or a[1] is None or b[1] is None:
        return "missing"
    if min(a[0], b[0]) < 12:
        return "sparse"
    diff = angle(b[1], a[1])
    if diff in (0, -1800):
        return "tie"
    return int(diff > 0)


def issues():
    recs = verify()
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in read(DATA / "days.csv")}
    omit = {
        (r["recorder"], r["recording"]) for r in read(HERE.parent / "silent-neighbour/left-out.csv")
    }
    for rec in recs:
        files = dict(recordings(rec, kinds, omit))
        pulses, tracks = {}, defaultdict(lambda: defaultdict(dict))
        for r in read(DATA / "whales" / (rec + ".csv.gz")):
            if r["recording"] in files:
                counts["tracks"] += 1
                if int(r["steady"]) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10:
                    pulses[r["recording"], int(r["whale"])] = (
                        round(float(r["pulses"]) * 100) if r["pulses"] else None
                    )
        counts["paced"] += len(pulses)
        for r in read(DATA / "minutes" / (rec + ".csv.gz")):
            f, w = r["recording"], int(r["whale"])
            if (f, w) not in pulses:
                continue
            t = int(r["minute"])
            assert t not in tracks[f][w]
            tracks[f][w][t] = (
                int(r["clicks"]),
                round(10 * float(r["bearing"])) if r["bearing"] else None,
                round(1000 * float(r["interval"] or 0)),
            )
        for f, rows in sorted(tracks.items()):
            for m in range(1, files[f] // 60 - 3):
                bets = forecast(rows, m, counts)
                prefix = {
                    w: {t: v for t, v in seq.items() if t <= m}
                    for w, seq in rows.items()
                    if min(seq) <= m
                }
                assert forecast(prefix, m, Counter()) == bets
                # Add a new mark right on the prediction boundary.
                for track in prefix.values():
                    track[m + 1] = (50, 0, 500)
                assert forecast(prefix, m, Counter()) == bets
                for w, bet in bets.items():
                    ps = [pulses[f, j] for j in (w, bet["minus"], bet["plus"]) if j != ""]
                    strict = None not in ps and all(
                        abs(x - y) > 50 for x, y in itertools.combinations(ps, 2)
                    )
                    y = target(rows[w], m + 2, files[f])
                    late = target(rows[w], m + 3, files[f])

                    yield dict(
                        rec=rec,
                        file=f,
                        m=m,
                        B=w,
                        **bet,
                        y=y,
                        late=late,
                        sperm=int(kinds.get((rec, f[:8])) == "sperm"),
                        distinct=int(strict),
                        baseline_call=result(bet["motion"], y),
                        cue_call=result(bet["cue"], y),
                    )


def group_dates(rows):
    blocks = {}
    previous = None
    for d in sorted({r["file"][:8] for r in rows}):
        day = date.fromisoformat(d)
        if previous is None or (day - previous).days > 2:
            block = d
        blocks[d] = block
        previous = day
    for r in rows:
        r["block"] = blocks[r["file"][:8]]
    return blocks


def losses(rows, key="y"):
    days, blocks = defaultdict(list), defaultdict(list)
    for r in rows:
        if isinstance(r[key], int):
            days[r["block"], r["file"][:8]].append([(r[k] - r[key]) ** 2 for k in MODELS])
    for (block, day), scores in sorted(days.items()):
        blocks[block].append([mean(v) for v in zip(*scores)])
    return {b: [mean(v) for v in zip(*scores)] for b, scores in blocks.items()}


def report(name, rows, key="y", flat=False):
    picked = [r for r in rows if isinstance(r[key], int)]
    blocks = losses(picked, key)
    if not blocks:
        print(name, "no scores")
        return
    scores = [[(r[k] - r[key]) ** 2 for k in MODELS] for r in picked] if flat else blocks.values()
    values = [mean(v) for v in zip(*scores)]
    print(
        f"{name:16} {len(picked):5} {len(blocks):4}",
        *(f"{v:.6f}" for v in values),
        f"{values[0] - values[1]:+.6f}",
    )
    return values


def main():
    rows = list(issues())
    blocks = group_dates(rows)
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", newline="") as stream:
            out = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
            out.writeheader()
            for row in rows:
                out.writerow({k: f"{v:.12f}" if k in MODELS else v for k, v in row.items()})
    print("verified 74 files | prefix and cutoff checks passed")
    print(dict(sorted(counts.items())))
    scored = [r for r in rows if isinstance(r["y"], int)]
    for name, group in [("issued", rows), ("scored", scored)]:
        print(
            name,
            len(group),
            "files, dates, blocks, sites, deployments:",
            *(
                len({f(r) for r in group})
                for f in (
                    lambda r: (r["rec"], r["file"]),
                    lambda r: r["file"][:8],
                    lambda r: r["block"],
                    lambda r: site(r["rec"]),
                    lambda r: r["rec"],
                )
            ),
        )
    for s in (-1, 0, 1):
        print("vote", s, dict(Counter(r["y"] for r in rows if r["vote"] == s)))
    for k in ("baseline_call", "cue_call", "late"):
        print(k, dict(Counter(r[k] for r in rows)))
    print("timing (prior, later, n)", end=" ")
    aligned = [r for r in scored if r["prior"] and r["vote"]]
    print(
        sum(r["vote"] == r["prior"] for r in aligned),
        sum(r["vote"] == 2 * r["y"] - 1 for r in aligned),
        len(aligned),
    )
    print("subset               n    k", *(f"{k:>8}" for k in MODELS), "     gain")
    p, q, rotated, _reverse, own, coin = report("all", scored)
    report("equal cases", scored, flat=True)
    by_network = [report(n, [r for r in rows if network(r["rec"]) == n]) for n in ("ADEON", "AEON")]
    nonaligned = report(
        "not aligned", [r for r in rows if r["vote"] and r["prior"] * r["vote"] <= 0]
    )
    report("two sides", [r for r in rows if r["minus"] != "" and r["plus"] != ""])
    report("sperm days", [r for r in rows if r["sperm"]])
    report("pulse check", [r for r in rows if r["distinct"]])
    report("later", rows, "late")
    for s in sorted({site(r["rec"]) for r in rows}):
        report(s, [r for r in rows if site(r["rec"]) == s])
    block_losses = losses(scored)
    gains = [v[0] - v[1] for v in block_losses.values()]
    randomizer = random.Random(2444)
    draws = sorted(
        math.fsum(randomizer.choices(gains, k=len(gains))) / len(gains) for _ in range(9999)
    )
    print("95% interval", f"{draws[249]:+.6f}", f"{draws[9749]:+.6f}")
    delete = [(mean(gains[:i] + gains[i + 1 :]), b) for i, b in enumerate(block_losses)]
    print("delete block", min(delete), max(delete))
    sites = {}
    for s in sorted({site(r["rec"]) for r in scored}):
        reduced = losses([r for r in scored if site(r["rec"]) != s])
        sites[s] = mean(v[0] - v[1] for v in reduced.values())
    print("delete site", {s: round(v, 6) for s, v in sites.items()})
    support = (
        len(scored) >= 60
        and len(gains) >= 10
        and all(sum(r["vote"] == s for r in scored) >= 10 for s in (-1, 1))
    )
    verdict = "inconclusive"
    if support:
        if p - q < 0.010 or q >= min(rotated, own, coin):
            verdict = "retire"
        elif min(draws[249], min(delete)[0], min(sites.values())) > 0 and all(
            v and v[0] > v[1] for v in by_network + [nonaligned]
        ):
            verdict = "lead"
    print("verdict", verdict)
    print("block_start issued scored gain")
    for b in sorted(set(blocks.values())):
        v = block_losses.get(b)
        print(
            b,
            sum(r["block"] == b for r in rows),
            sum(r["block"] == b for r in scored),
            f"{v[0] - v[1]:+.6f}" if v else "-",
        )


if __name__ == "__main__":
    main()
