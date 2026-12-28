"""Cross-tag a/i ordering. See plan.md. Pass the external data directory."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations
from math import ceil
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

WEAR = {
    "061b": (0, 26738),
    "119a": (697, 33363),
    "119b": (0, 31572),
    "090a": (0, 36851),
    "090b": (0, 26886),
    "091a": (0, 31504),
    "091b": (5373, 29500),
}
TIMES = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
LABELS = "S58B/codasp.csv"
POWER = "S182C/clickspec.csv"
LINKS = "tools/coda-pairs.csv"
HASH = {
    TIMES: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    LABELS: "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    POWER: "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
    LINKS: "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
for line in (ROOT / "experiments/inputs.sha256").read_text().splitlines():
    digest, filename = line.split()
    if filename.startswith("S06/"):
        HASH[filename] = digest


def checked(name):
    path = (ROOT if name == LINKS else data) / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError(f"Wrong version of {name}")
    return path


def rows(name):
    with checked(name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def read():
    labels = {int(r["codanum"]): r for r in rows(LABELS)}
    spectra = defaultdict(dict)
    with checked(POWER).open() as f:
        reader = csv.reader(f)
        hz = np.array(next(reader)[2:], float)
        for key, index, *values in reader:
            clicks = spectra[int(key)]
            assert int(index) not in clicks
            bins = np.array(values, float)[(1000 <= hz) & (hz < 10000)]
            clicks[int(index)] = bins
    calls, tagged = {}, defaultdict(list)
    unknown = defaultdict(list)
    for line, r in enumerate(rows(TIMES), 2):
        tag = r["REC"][2:6]
        if tag not in WEAR:
            continue
        n = int(r["nClicks"])
        gaps = np.array([float(r[f"ICI{k}"]) for k in range(1, min(n, 41))])
        ts = float(r["TsTo"])
        marks = ts + np.cumsum(np.r_[0.0, gaps])
        if n > 41:
            unknown[tag].append((ts - 0.002, ts + float(r["Duration"]) + 0.002))
        code = r["codaNUM2018"]
        key = int(code) if code.isdigit() else None
        tagged[tag].append((line, marks))
        if key in labels and key in spectra:
            assert key not in calls
            calls[key] = dict(
                line=line,
                tag=tag,
                rec=r["REC"],
                ts=ts,
                gaps=gaps,
                n=n,
                marks=marks,
                credit=float(r["Focal"]),
                **labels[key],
            )
    for key, c in calls.items():
        marks = c["marks"]
        other = [x for j, x in tagged[c["tag"]] if j != c["line"]]
        c["overlap"] = any(x[0] <= marks[-1] and x[-1] >= marks[0] for x in other)
        low, high = WEAR[c["tag"]]
        spec = spectra[key]
        if any(marks[0] <= b and marks[-1] >= a for a, b in unknown[c["tag"]]):
            reason = "incomplete train"
        elif marks[0] < low or marks[-1] > high:
            reason = "wear"
        elif c["tag"] == "091a" and marks[0] <= 6450 and marks[-1] >= 6414:
            reason = "skip"
        elif np.any(c["gaps"] < 0.015):
            reason = "gap"
        elif sorted(spec) != list(range(1, c["n"] + 1)) or c["n"] < 3:
            reason = "coverage"
        elif np.min(abs(marks[:, None] - np.concatenate(other))) <= 0.002:
            reason = "collision"
        else:
            x = np.stack([spec[k] for k in (1, 2, 3)])
            if not np.all(np.isfinite(x) & (x > 0)):
                reason = "power"
            else:
                log = np.log(x)
                c["shape"] = log - log.mean(axis=1, keepdims=True)
                if c["n"] >= 5:
                    late = np.stack([spec[k] for k in (4, 5)])
                    if np.all(np.isfinite(late) & (late > 0)):
                        log = np.log(late)
                        c["later"] = log - log.mean(axis=1, keepdims=True)
                reason = ""
        c["loss"] = reason
    return calls


def fit():
    train = [
        c
        for c in calls.values()
        if c["tag"] == "061b"
        and c["n"] == 5
        and c["credit"] == 1
        and c["focal"] == "True"
        and c["codatype"] == "1+1+3"
        and c["handv"] == c["autovbycoda"]
        and c["handv"] in ("a", "i")
    ]
    print("061b", len(train), Counter(c["loss"] or c["handv"] for c in train))
    for field, score in (("shape", "score"), ("later", "late")):
        a, i = [np.mean([c[field] for c in train if not c["loss"] and c["handv"] == v], axis=0) for v in "ai"]
        for c in calls.values():
            if field in c:
                c[score] = float(np.sum((c[field] - (a + i) / 2) * (i - a)) / np.sum((i - a) ** 2))


def similar(x, y, limit):
    return x["n"] == y["n"] and max(abs(x["gaps"] - y["gaps"])) <= limit


def events(day):
    left, right = [[k for k, c in calls.items() if c["tag"] == day + s] for s in "ab"]
    if day == "091":
        candidates = [(k, k + 91) for k in range(7564, 7570) if k in left and k + 91 in right]
        print(day, "both tables out of 6", len(candidates))
    else:

        def find(offset):
            links = [
                (j, k) for j in left for k in right if abs(calls[j]["ts"] - calls[k]["ts"] - offset) < 0.5
            ]
            ca, cb = (Counter(e[z] for e in links) for z in range(2))
            one = [(j, k) for j, k in links if ca[j] == cb[k] == 1]
            return len(links), one

        offset = 1870 if day == "119" else 1450
        total, candidates = find(offset)
        shifts = [
            sum(calls[j]["n"] >= 5 and similar(calls[j], calls[k], 0.002) for j, k in find(offset + d)[1])
            for d in range(-10, 11)
            if d
        ]
        print(
            day,
            "sides, links, unique, decoy sum/max",
            len(left),
            len(right),
            total,
            len(candidates),
            sum(shifts),
            max(shifts),
        )
    passed, loss = [], Counter()
    for j, k in sorted(candidates):
        a, b = calls[j], calls[k]
        if a["n"] < 5 or not similar(a, b, 0.002):
            loss["timing"] += 1
        elif frozenset((a["line"], b["line"])) not in listed:
            loss["unlisted"] += 1
        elif a["loss"] or b["loss"]:
            loss[a["loss"] or b["loss"]] += 1
            print("excluded", j, k, a["loss"], b["loss"])
        else:
            passed.append((j, k))
    print(
        "loss",
        loss,
        "kept",
        len(passed),
        "clicks/side",
        sum(calls[j]["n"] for j, k in passed),
        "double credits",
        sum(calls[j]["credit"] == calls[k]["credit"] == 1 for j, k in passed),
    )
    return passed


def posture(tag, keys, blame):
    year = "14" if tag.startswith("119") else "15"
    name = f"sw{year}_{tag}"
    m = s06.loadmat(
        checked(f"S06/{name}prh10.mat"),
        repair=s06.KNOWN,
        blame=blame,
        squeeze_me=True,
        variable_names=["Aw", "Mw", "fs", "p"],
    )
    assert m["fs"] == 10
    for k in keys:
        c = calls[k]
        end = ceil(10 * c["ts"]) + np.arange(-20, 21)
        ix = end[:, None] + np.arange(-5, 0)
        assert ix.min() >= 0 and ix.max() < len(m["p"])

        def unit(v):
            return v / np.linalg.norm(v, axis=-1, keepdims=True)

        up = unit(m["Aw"][ix])
        east = unit(np.cross(up, m["Mw"][ix]))
        frames = np.stack((np.cross(east, up), east, up), axis=-2)
        assert np.isfinite(frames).all() and np.isfinite(m["p"][ix]).all()
        u, _, vt = np.linalg.svd(frames.mean(axis=1))
        u[:, :, -1] *= np.sign(np.linalg.det(u @ vt))[:, None]
        c["rot"] = u @ vt
        c["depth"] = m["p"][ix].mean(axis=1)
        jumps = np.array(s06.jumps(name))
        c["first"] = np.searchsorted(jumps, ix[:, 0] / 10, side="right")
        c["last"] = np.searchsorted(jumps, ix[:, -1] / 10, side="right")


def match(x, y):
    same = (x["first"] == y["last"]) & (x["last"] == y["first"])
    angle = np.degrees(np.arccos(np.clip(((x["rot"] * y["rot"]).sum(axis=(1, 2)) - 1) / 2, -1, 1)))
    depth = abs(x["depth"] - y["depth"])
    return same & (angle <= 15) & (depth <= 5), angle[20], depth[20]


def label(k, field="score"):
    s = calls[k][field]
    return "i" if s > 0 else "a" if s < 0 else "?"


def report(name, edges):
    wins, crossings = [], []
    for (j, k), (l, m) in edges:
        delta = (calls[j]["score"] - calls[l]["score"]) * (calls[k]["score"] - calls[m]["score"])
        if delta:
            wins.append((j, l, delta > 0))
        if {label(j), label(l)} == set("ai"):
            crossings.append((label(j), label(l)) == (label(k), label(m)))
    nodes = sorted({i for j, l, _ in wins for i in (j, l)})
    delete = [float(np.mean(w)) for i in nodes if (w := [v for j, l, v in wins if i not in (j, l)])]
    disjoint = any(not {j, l} & {p, q} for (j, l, _), (p, q, _) in combinations(wins, 2))
    print(
        name,
        "correct/total/ties",
        sum(v for _, _, v in wins),
        len(wins),
        len(edges) - len(wins),
        "cross",
        sum(crossings),
        len(crossings),
        "two disjoint",
        disjoint,
        "events",
        len(nodes),
        "deletions",
        len(delete),
        (round(min(delete), 4), round(max(delete), 4)) if delete else "-",
    )


def compare(pairs, blame):
    for side in range(2):
        keys = [e[side] for e in pairs]
        posture(calls[keys[0]]["tag"], keys, blame)
    rhythm, pose, robust = [], [], []
    for x, y in combinations(pairs, 2):
        views = [(calls[j], calls[k]) for j, k in zip(x, y)]
        types = {calls[k]["codatype"] for k in x + y}
        if len(types) != 1 or not (t := types.pop()) or "NOISE" in t:
            continue
        if not all(
            a["rec"] == b["rec"] and abs(a["ts"] - b["ts"]) <= 120 and similar(a, b, 0.020) for a, b in views
        ):
            continue
        rhythm.append((x, y))
        checks = [match(a, b) for a, b in views]
        if all(ok[20] for ok, _, _ in checks):
            pose.append((x, y))
            if all(ok.all() for ok, _, _ in checks):
                robust.append((x, y))
            diffs = [b["score"] - a["score"] for a, b in views]
            print(
                "contrast",
                x[0],
                y[0],
                f"deltas {diffs[0]:.5f} {diffs[1]:.5f}",
                "stable",
                all(ok.all() for ok, _, _ in checks),
                "angle/depth",
                [(round(float(r), 3), round(float(d), 3)) for _, r, d in checks],
            )
    for x, y in pose:
        changes = [calls[k]["late"] - calls[j]["late"] for j, k in zip(x, y)]
        print(
            "late",
            x[0],
            y[0],
            "signs",
            "".join(label(k) for k in x + y),
            "".join(label(k, "late") for k in x + y),
            f"deltas {changes[0]:.5f} {changes[1]:.5f}",
        )
    print("repair", blame)
    report("rhythm", rhythm)
    report("pose", pose)
    report("clock", robust)
    report("isolated", [(x, y) for x, y in pose if not any(calls[k]["overlap"] for k in x + y)])
    report(
        "without S10",
        [(x, y) for x, y in pose if not any(8516 <= j <= 8532 and k - j == 94 for j, k in (x, y))],
    )


def main():
    fit()
    for day in ("119", "090", "091"):
        pairs = events(day)
        if not pairs:
            continue
        for j, k in pairs:
            print(
                "event",
                j,
                k,
                f"{calls[j]['score']:.5f} {calls[k]['score']:.5f}",
                "overlap" if calls[j]["overlap"] or calls[k]["overlap"] else "",
            )
        print("classes", Counter(label(j) + label(k) for j, k in pairs))
        print(
            "isolated classes",
            Counter(
                label(j) + label(k) for j, k in pairs if not calls[j]["overlap"] and not calls[k]["overlap"]
            ),
        )
        for field in ("handv", "autovbycoda"):
            for side in range(2):
                use = [e[side] for e in pairs if calls[e[side]][field] in ("a", "i")]
                print(field, side, sum(label(k) == calls[k][field] for k in use), len(use))
        if day == "119":
            for field in ("score", "late"):
                for side in range(2):
                    order = sorted(pairs, key=lambda e: -calls[e[side]][field])
                    assert calls[order[1][side]][field] > calls[order[2][side]][field]
                    print(field, side, "two highest", [e[side] for e in order[:2]])
        compare(pairs, "acc")
        if day == "119":
            compare(pairs, "mag")


if __name__ == "__main__":
    data = Path(sys.argv[1])
    listed = {frozenset((int(r["line"]), int(r["other_line"]))) for r in rows(LINKS) if r["table"] == "S19A"}
    calls = read()
    main()
