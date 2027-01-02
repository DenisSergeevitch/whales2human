"""Separate S19A reader and .30 tails. python3 -I second.py S19A.csv [deployments.csv]"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction
from pathlib import Path
from statistics import NormalDist

import numpy as np


Call = namedtuple("Call", "key tag date focal start end kind clicks gaps")
Case = namedtuple("Case", "group tag p h x")
TYPES = "1+1+3 5R1 4R2 10i 5R2".split() + ["pool"]


def rows(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected input: {path}")
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def select(source, deployments):
    window = {r["tag"][:2] + r["tag"][5:]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
              for r in rows(deployments, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")}
    tags, links, wear = defaultdict(list), defaultdict(set), defaultdict(list)
    for i, r in enumerate(rows(source, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")):
        t = r["Tag"]
        if t in {"sw133b", "sw114a"} or r["Focal"] not in {"1.0", "0.0"}:
            continue
        date = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        f, s, name = r["Focal"] == "1.0", float(r["TsTo"]), r["guy_coda_type"]
        clicks = int(r["nClicks"])
        gaps = tuple(float(r[f"ICI{j}"]) for j in range(1, min(41, clicks)))
        kind = name if name in TYPES else name and "pool"
        c = Call(i, t, date, f, s, s + float(r["Duration"]), kind, clicks, gaps)
        tags[t].append(c)
        links[t].add(("date", date))
        if f:
            wear[date, clicks].append(c)
            if r["IDN"] not in {"", "0", "9999"}:
                links[t].add(("id", r["IDN"]))
    groups = {}
    for t in sorted(tags):
        if t in groups:
            continue
        seen = {t}
        while True:
            keys = set.union(*(links[u] for u in seen))
            more = {u for u in tags if keys & links[u]}
            if more == seen:
                break
            seen = more
        print("component", t, sorted(seen), sorted(d for k, d in keys if k == "date"))
        groups.update(dict.fromkeys(seen, t))

    def alias(c):
        for w in wear[c.date, c.clicks]:
            allowed = w.tag != c.tag if c.focal else w.tag == c.tag and abs(w.start - c.start) <= 2
            if allowed and all(abs(a - b) <= .002 for a, b in zip(c.gaps, w.gaps)):
                return True
        return False

    cases, before = [], 0
    for t, events in sorted(tags.items()):
        ordered = sorted(events, key=lambda c: c.start)
        own = [c for c in ordered if c.focal]
        other = [c for c in ordered if not c.focal]
        for p, x in zip(own, own[1:]):
            if not 1 <= x.start - p.end <= 20:
                continue
            prior = [c for c in other if c.start < x.start]
            if not prior or prior[-1].start <= p.end or max(c.end for c in prior) > x.start - .5:
                continue
            h = prior[-1]
            if p.kind and h.kind and x.kind:
                before += 1
                if t in window and window[t][0] <= p.start and x.end <= window[t][1]:
                    if not any(map(alias, (p, h, x))):
                        cases.append(Case(groups[t], t, p, h, x))
    print("candidates, retained, X reused as P:", before, len(cases),
          len({c.x.key for c in cases} & {c.p.key for c in cases}))
    disagree = [c for c in cases if c.p.kind != c.h.kind]
    print("matches among disagreements", sum(c.x.kind == c.h.kind for c in disagree), len(disagree))
    return cases


def wilson(k, n, comparisons):
    z = NormalDist().inv_cdf(1 - .025 / comparisons)
    radius = z * (k * (1 - k/n) + z*z/4)**.5
    return tuple(round((k + z*z/2 + d) / (n + z*z), 6) for d in (-radius, radius))


def audit(cases, condition, rng, draws=100000):
    strata = defaultdict(list)
    for c in cases:
        strata[c.tag, c.p.kind if condition else None].append(c)
    groups = sorted({c.group for c in cases})
    print("tag + P" if condition else "tag", "group n matched expected all-copy-excess")
    totals, blocks = defaultdict(Counter), []
    for block in strata.values():
        x, h = (np.array([TYPES.index(getattr(c, col).kind) for c in block]) for col in ("x", "h"))
        hist = np.bincount(h, minlength=len(TYPES))
        g = block[0].group
        totals[g].update(n=len(x), matched=int(sum(x == h)),
                         expected=Fraction(int(sum(hist[x])), len(x)),
                         maximum=len(x) - Fraction(int(sum(hist[h])), len(x)))
        blocks.append((x, h, hist / len(h), groups.index(g)))
    for g, t in sorted(totals.items()):
        print(g, t["n"], t["matched"], float(t["expected"]), float(t["maximum"]))
    observed = float(sum(t["matched"] - t["expected"] for t in totals.values()))
    print("observed", observed)
    for mode in ("group", "iid"):
        switch = rng.random((draws, len(groups))) < .30 if mode == "group" else None
        score = np.zeros(draws)
        for x, h, freq, j in blocks:
            heard = rng.permuted(np.broadcast_to(h, (draws, len(h))), axis=1)
            copy = switch[:, j:j+1] if mode == "group" else rng.random(heard.shape) < .30
            reply = np.where(copy, heard, x)
            # Each reply contributes its match less the fraction of heard labels equal to it.
            score += ((reply == heard) - freq[reply]).sum(axis=1)
        hits = int(np.count_nonzero(score <= observed + 1e-9))
        print(mode, hits, draws, hits / draws, "Wilson, 1 and 100:",
              wilson(hits, draws, 1), wilson(hits, draws, 100))


if __name__ == "__main__":
    file = Path(__file__).resolve().parents[1] / "behaviour-labels" / "deployments.csv"
    sample = select(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else file)
    if len(sample) != 145:
        raise ValueError("check selection before scoring")
    generator = np.random.Generator(np.random.PCG64(991307))
    for split in (True, False):
        audit(sample, split, generator)
