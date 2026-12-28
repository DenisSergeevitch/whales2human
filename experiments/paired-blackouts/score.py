"""Reproduce the two-receiver calibration of #3739 from T-2986."""

import csv
import hashlib
import itertools
import math
import runpy
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import mean, median

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "ble-missing-middle"
for fn, sha in [
    ("score.py", "31fe5489afe050aeaf349bd58ea73a770e8f976f7651f573cd139b452a06dd69"),
    ("plan.md", "6d31066f8fc6e2daf98c32e504933c3b2bc6d93acf959b2e0a7d540b4f2571ae"),
]:
    if hashlib.sha256((BASE / fn).read_bytes()).hexdigest() != sha:
        raise ValueError(f"T-3326 dependency changed: {fn}")
base = runpy.run_path(str(BASE / "score.py"))
H = base["HZ"]
flow = base["flow"]
RULES = ("gap", "third", "second", "both")
EDITS = ("pause", "blackout", "selective", "correlated", "late")


def apart(a, b):
    return abs(base["angle"](a.b, b.b)) >= 200


def choose(r, w, t):
    """Use only the two prefixes. The underlying labels are retrospective."""
    past = [{k: [m for m in v if m.t < t] for k, v in side.items()} for side in (r, w)]
    eligible = {}
    for k, v in past[0].items():
        a = [m for m in v if t - 5 * H <= m.t]
        if len(a) < 4:
            continue
        gaps = [b.t - x.t for x, b in itertools.pairwise(a[-4:])]
        pace = median(gaps)
        age = t - a[-1].t
        if min(gaps) >= 5600 and max(gaps) <= 24000 and age <= pace:
            eligible[k] = (-len(a), k, pace < 11200, 2 * age < pace)
    order = sorted(eligible, key=eligible.get)
    for x, y in itertools.combinations(order, 2):
        ends = past[0][x][-1], past[0][y][-1]
        if not apart(*ends):
            continue
        ids = tuple(sorted((x, y)))
        cue = other(past[0], ids, ends, t - H, t)
        a, b = [
            {
                k: np.array([m.t for m in v if m.t < t - LINK_GUARD], dtype=np.int64)
                for k, v in tracks.items()
                if len(v) >= 12
            }
            for tracks in past
        ]
        links = [(i, j, lag) for i in a for j in b if (lag := base["clock"](a[i], b[j])) is not None]
        left, right = [Counter(edge[n] for edge in links) for n in (0, 1)]
        paired = {i: (j, lag) for i, j, lag in links if left[i] == right[j] == 1}
        return ids, ends, cue, tuple(eligible[k][2:] for k in ids), tuple(paired.get(k) for k in ids)
    return None


def other(r, pair, ends, lo, hi):
    return any(
        lo <= m.t < hi and all(apart(m, e) for e in ends) for k, v in r.items() if k not in pair for m in v
    )


def readout(r, w, t, decision, edit="natural"):
    pair, ends, _, _, links = decision

    def marks(v, origin, lo, hi, cut=None):
        return any(
            origin + lo * H <= m.t < origin + hi * H
            and (cut is None or not origin + cut * H <= m.t < origin + (cut + 3) * H)
            for m in v
        )

    cut = None if edit == "natural" else 0
    blank = not any(marks(r[i], t, 0, 3, cut) for i in pair)
    back = all(marks(r[i], t, 3, 5, cut) for i in pair)
    third = edit not in ("blackout", "correlated") and other(r, pair, ends, t + 12000, t + 36000)
    shift = {"pause": 0, "late": 0.5, "correlated": 0}.get(edit)
    flank = all(marks(w[j], t + lag, lo, hi, shift) for j, lag in links for lo, hi in ((-3, 0), (3, 5)))
    veto = any(marks(w[j], t + lag, 0.25, 2.75, shift) for j, lag in links)
    bits = "".join(
        str(int(blank and back and ok))
        for ok in (True, third, flank and not veto, third and flank and not veto)
    )
    return bits, blank, back, flank, veto


def forecasts(r, w, **locator):
    rows = []
    for sec in range(30, 51, 5):
        flow["issues"] += 1
        t = sec * H
        dec = choose(r, w, t)
        # Truncate both futures and add a mark at the exact boundary to every track.
        changed = [
            {k: [m for m in v if m.t < t] + [base["Mark"](t, 0, 0)] for k, v in tracks.items()}
            for tracks in (r, w)
        ]
        assert dec == choose(*changed, t)
        if dec is None:
            flow["no steady pair"] += 1
            continue
        pair, _, cue, bins, links = dec
        label = "cue" if cue else "no cue"
        if None in links:
            flow[label + " incomplete links"] += 1
            continue
        flow[label + " linked"] += 1

        def active(start, stop, t=t, pair=pair):
            return sum(any(t + start * H <= m.t < t + stop * H for m in r[k]) for k in pair)

        bits, blank, back, flank, veto = readout(r, w, t, dec)
        row = dict(
            locator,
            sec=sec,
            pair=pair,
            links=links,
            bins=bins,
            cue=int(cue),
            prior=int(active(-10, -7) == 0),
            ongoing=int(active(0, 1) == 2),
            blank=int(blank),
            back=int(back),
            flank=int(flank),
            veto=int(veto),
            natural=bits,
            match="",
        )
        planted = active(0, 3) == 2
        for edit in EDITS:
            row[edit] = readout(r, w, t, dec, edit)[0] if planted else ""
        rows.append(row)
    for a in rows:
        if not a["cue"]:
            continue
        options = [
            b
            for b in rows
            if not b["cue"] and not b["match"] and (b["pair"], b["bins"]) == (a["pair"], a["bins"])
        ]
        if options:
            b = min(options, key=lambda x: (abs(x["sec"] - a["sec"]), x["sec"]))
            a["match"], b["match"] = b["sec"], a["sec"]
    return rows


def panel(folder):
    for line in (BASE / "plan.md").read_text().split("SHA-256\n\n")[1].splitlines()[1:-1]:
        pin, name = line.split()
        path = (folder if name.endswith(".parquet") else HERE.parents[1]) / name
        if name.endswith("days.csv"):
            old = subprocess.check_output(
                ["git", "show", "a2aac97bdf342700b94b5f4587fc325d2dbad2a6:" + name]
            )

            def blake(blob):
                return [r for r in blob.splitlines() if r.startswith((b"BLE2018-384,", b"BLE2019-705,"))]

            if hashlib.sha256(old).hexdigest() != pin or blake(old) != blake(path.read_bytes()):
                raise ValueError("Blake rows changed")
            pin = "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308"
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(name)
    (ra, da), (rb, db) = [base["load"](folder, name) for name in base["IDS"]]
    for a, (start, length) in sorted(ra.items()):
        for m in range(int(length // 60)):
            t = start + m * 60
            flow["full minutes"] += 1
            targets = [k for k, (u, n) in rb.items() if u <= t and u + n >= t + 60]
            if len(targets) != 1:
                continue
            b = targets[0]
            day = datetime.fromtimestamp(t, UTC).date()
            assert day == datetime.fromtimestamp(t + 59, UTC).date()
            flow[f"minutes {day}"] += 1
            r = base["minute"](da[a], m * 60 * H)[0]
            w = base["minute"](db[b], (t - rb[b][0]) * H)[0]
            yield from forecasts(r, w, day=day, R=a, W=b, minute=m)


def groups(rows, block=1):
    out = defaultdict(list)
    for row in rows:
        day = row["day"]
        out[day - timedelta(days=(day - base["START"]).days % block)].append(row)
    return out


def counts(rows, key):
    return [sum(int(r[key][i]) for r in rows) for i in range(4)]


def rates(rows):
    a, b = (counts(rows, e) for e in ("pause", "selective"))
    return [(a[2] - b[2] - a[1] + b[1]) / len(rows), a[2] / len(rows), b[2] / len(rows)]


def report(rows):
    for k in sorted(flow):
        print(k, flow[k])
    print("order:", *RULES)
    for label, subset in [("all", rows), ("matched", [r for r in rows if r["match"]])]:
        for cue in [0, 1]:
            x = [r for r in subset if r["cue"] == cue]
            print(
                label,
                "cue",
                cue,
                len(x),
                "prior ongoing blank blank-no-return blank-veto",
                *(sum(r[k] for r in x) for k in ("prior", "ongoing", "blank")),
                sum(r["blank"] and not r["back"] for r in x),
                sum(r["blank"] and r["veto"] for r in x),
                "natural",
                *counts(x, "natural"),
            )
    print("day linked matched-pairs paired-excess(gap second prior) plants pause selective")
    for day, x in groups(rows).items():
        m = [r for r in x if r["match"]]
        z = [r for r in x if r["pause"]]
        diff = [
            sum((2 * r["cue"] - 1) * int(f(r)) for r in m)
            for f in (lambda r: r["natural"][0], lambda r: r["natural"][2], lambda r: r["prior"])
        ]
        print(day, len(x), len(m) // 2, *diff, len(z), *counts(z, "pause"), *counts(z, "selective"))
    z = [r for r in rows if r["pause"]]
    days = groups(z)
    print(
        "positive controls",
        len(z),
        "both back",
        sum(r["back"] for r in z),
        "W flanks",
        sum(r["flank"] for r in z),
        "W veto",
        sum(r["veto"] for r in z),
    )
    print(
        "planted minutes / file pairs",
        len({(r["R"], r["minute"]) for r in z}),
        len({(r["R"], r["W"]) for r in z}),
    )
    for cue in [0, 1]:
        subset = [r for r in z if r["cue"] == cue]
        print(
            "post hoc cue",
            cue,
            "plants",
            len(subset),
            "pause",
            *counts(subset, "pause"),
            "selective",
            *counts(subset, "selective"),
        )
    for edit in EDITS:
        print(edit, *counts(z, edit), "first per day", *counts([v[0] for v in days.values()], edit))
    if not days:
        return
    print("separation gain / recovery / false credit")
    for block in (1, 3):
        v = list(map(rates, groups(z, block).values()))
        print("block days", block, len(v), "groups")
        for col in zip(*v):
            print("mean range", mean(col), min(col), max(col))
            if len(col) > 1:
                omit = [(sum(col) - x) / (len(col) - 1) for x in col]
                print("omit range", min(omit), max(omit))
    vals = [rates(v)[0] for v in days.values()]
    n, wins = sum(x != 0 for x in vals), sum(x > 0 for x in vals)
    print("sign", wins, n, sum(math.comb(n, k) for k in range(wins, n + 1)) / 2**n)
    for k in (1, 2):
        for p in (0, 0.2, 1):
            print("daily chance", k, p, 1 - math.prod(1 - p * rates(v)[k] for v in days.values()))


if __name__ == "__main__":
    LINK_GUARD = 2 * H if sys.argv[3:] == ["--guard"] else 0
    rows = list(panel(Path(sys.argv[1])))
    report(rows)
    if len(sys.argv) > 2 and rows:
        with open(sys.argv[2], "w") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
