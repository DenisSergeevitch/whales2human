"""Reconstruct returns from source lines and count training cells directly."""

import csv
from collections import defaultdict
from hashlib import sha256
from math import log2
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def disputed(raw):
    pairs = (ROOT / "tools/coda-pairs.csv").read_bytes()
    if (
        sha256(pairs).hexdigest()
        != "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    ):
        raise ValueError("unexpected paired-view list")
    bad = set()
    for r in csv.DictReader(pairs.decode().splitlines()):
        if r["table"] == "S19A":
            a, b = int(r["line"]), int(r["other_line"])
            assert (raw[a]["Tag"], raw[b]["Tag"]) == (r["tag"], r["other_tag"])
            if raw[a]["Focal"] == raw[b]["Focal"] == "1.0":
                bad.update((a, b))
    return bad


def rebuild(raw):
    bad = disputed(raw)
    with (ROOT / "experiments/behaviour-labels/deployments.csv").open() as f:
        wear = {
            "sw" + r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in csv.DictReader(f)
        }
    lines = defaultdict(list)
    for i, r in raw.items():
        if r["Tag"] in {"sw114a", "sw133b"} or r["Focal"] not in ("0.0", "1.0"):
            continue
        lines[r["Tag"]].append(i)

    def start(i):
        return float(raw[i]["TsTo"])

    def end(i):
        return start(i) + float(raw[i]["Duration"])

    def label(i):
        x = raw[i]["guy_coda_type"]
        return x if x in ("", "1+1+3", "5R1", "4R2", "10i", "5R2") else "other"

    def matches(i, j):
        if raw[i]["nClicks"] != raw[j]["nClicks"]:
            return False
        return all(
            abs(float(raw[i][f"ICI{k}"]) - float(raw[j][f"ICI{k}"])) <= 0.002
            for k in range(1, min(41, int(raw[i]["nClicks"])))
        )

    result, extra = {}, defaultdict(set)
    for tag, indices in lines.items():
        on, off = wear[tag]
        peers = [
            i
            for t in lines
            if t != tag and t[:5] == tag[:5]
            for i in lines[t]
            if raw[i]["Focal"] == "1.0"
        ]
        order = sorted(indices, key=start)
        outside = [i for i in order if raw[i]["Focal"] == "0.0"]
        own = [i for i in order if raw[i]["Focal"] == "1.0"]
        for pos, x in enumerate(own[1:]):
            p = own[pos]
            s = start(x)
            if not (1 <= s - end(p) <= 20 and start(p) >= on and end(x) <= off):
                continue
            prior = [i for i in outside if start(i) < s]
            if any(end(i) > s - 0.5 for i in prior):
                continue
            if not prior or start(prior[-1]) <= end(p):
                continue
            h = prior[-1]
            if not all(map(label, (p, h, x))):
                continue
            if any(matches(i, j) for i in (p, x) for j in peers):
                continue
            if any(abs(start(i) - start(h)) <= 2 and matches(h, i) for i in own):
                continue
            future = next((label(i) for i in outside if s < start(i) <= s + 10), None)
            key = tag, s
            assert key not in result
            result[key] = label(p), label(h), label(x), future or None
            if bad & {p, x}:
                extra["paired"].add(key)
            gap = {"sw091a": 6432, "sw078c": 16346}.get(tag)
            if gap and start(p) <= gap <= end(x):
                extra["clock"].add(key)
    print("extra exclusions", {k: len(extra[k]) for k in ("paired", "clock")})
    return result, set.union(*extra.values())


def closure(raw, omitted):
    # The day-of-year codes are unique across these 14 dates.
    tags = {r["Tag"] for r in raw.values()} - omitted
    owners = defaultdict(set)
    for r in raw.values():
        if r["Focal"] == "1.0" and r["IDN"] not in {"", "0", "9999"}:
            owners[r["Tag"]].add(r["IDN"])
    reach = {t: {s for s in tags if t[:5] == s[:5] or owners[t] & owners[s]} for t in tags}
    for t in sorted(tags):
        for s in tags:
            if t in reach[s]:
                reach[s].update(reach[t])
    return reach


def recalculate(data, reach):
    out = {}
    for key, (p, h, x, _) in data.items():
        same = [v for k, v in data.items() if k[0] not in reach[key[0]] and v[0] == p]
        both = [v for v in same if v[1] == h]
        m0 = (1 + sum(v[2] == x for v in same)) / (6 + len(same))
        out[key] = m0, (5 * m0 + sum(v[2] == x for v in both)) / (5 + len(both))
    return out


def verify(cases, rows, dates, full, old, new, by_day, scenarios):
    raw = dict(enumerate(rows, 2))
    data, excluded = rebuild(raw)
    assert data == {(o["tag"], o["t"]): (o["P"], o["H"], o["X"], o["PL"]) for o in cases}
    original = closure(raw, {"sw114a", "sw133b"})
    all_tags = closure(raw, set())
    day = {t: {s for s in dates if s[:5] == t[:5]} for t in dates}
    assert len({t[:5] for t in dates}) == len(set(dates.values())) == 14
    for t in dates:
        assert all_tags[t] == {s for s in dates if full[t] == full[s]}
    for o in cases:
        for r in cases:
            assert (r["tag"] in original[o["tag"]]) == (r["grp"] == o["grp"])
    names = {r["Tag"]: r["Name"] for r in rows if r["Focal"] == "1.0" and r["Name"] != "UNID"}
    for reach, target in [(original, old), (all_tags, new), (day, by_day)]:
        linked = direct = 0
        for tag, _ in data:
            training = {t for t, _ in data} - reach[tag]
            linked += bool(training & all_tags[tag])
            direct += tag in names and names[tag] in {names.get(t) for t in training}
        print("recount linked and direct by name", linked, direct)
        check = recalculate(data, reach)
        assert all(abs(a - b) < 1e-12 for k in data for a, b in zip(check[k], target[k]))
    print("verified returns, folds and probabilities", len(data))
    strict = {k: v for k, v in data.items() if k not in excluded}
    for name, reach in [("published", original), ("complete", all_tags)]:
        gain = mean(log2(b / a) for a, b in recalculate(strict, reach).values())
        print("extra screen", name, len(strict), f"{gain:+.8f}")
    for fold, expected in scenarios.items():
        merged = {t for t in dates if dates[t] in fold} | {"sw103a"}
        reach = {t: merged if t in merged else all_tags[t] for t in dates}
        gain = mean(log2(b / a) for a, b in recalculate(data, reach).values())
        assert abs(gain - expected) < 1e-12
    print("verified unknown assignments", len(scenarios))
    known = {k: v for k, v in data.items() if k[0] in names}
    observed = recalculate(known, all_tags)
    print(
        "known targets with and without unknown training cases",
        *(
            f"{mean(log2(scores[k][1] / scores[k][0]) for k in known):+.8f}"
            for scores in [new, observed]
        ),
    )
