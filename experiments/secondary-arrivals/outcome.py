"""Score the fixed MBARC forecasts and their matched controls on local pressure."""

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent


sys.path.insert(0, str(HERE))
import at_sea as d
import waveform as w

MS, BASE, TOL = w.MS, w.BASE, w.TOL
SHIFTS = (0, -300, 300, -600, 600, -1600, 1600)
LEGAL = {300: 0, 600: 8 * MS, 1600: 13 * MS}

LOCK = "6d8c73aeb4f1b854941421d5bb3f4bfbcd4c127da030d419f215db55123529dc"


def sealed(path, sha):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("unlocked forecasts")
    index = {}
    for line in data.decode().splitlines()[2:]:
        kind, text = line.split(" ", 1)
        if kind == "segment":
            fields = text.split()
            tag = int(fields[5])
            assert tag not in index
            index[tag] = (" ".join(fields[:-2]), [])
        if kind == "series":
            parts = text.split()
            assert int(parts[0]) == tag
            if len(parts) > 8 and parts[8] == "1" and any(parts[parts.index(z) + 1] != "-" for z in w.BANDS):
                index[tag][1].append((tuple(map(int, parts[1:5])), text))
    return index


@dataclass(frozen=True)
class Claim:
    field: d.Field
    t: tuple
    arm: str
    q: w.Call
    first: w.First
    template: np.ndarray

    @property
    def key(self):
        return self.field.section, self.t[-1], self.arm

    @property
    def near(self):
        return self.field.touches(self.t)

    @property
    def week(self):
        return self.field.file if self.field.week == "-" else self.field.week

    def valid(self, j, late=False):
        delta = self.q.delay
        return delta >= LEGAL[j] and delta - TOL - j >= (15 if late else 4) * MS and delta + TOL + j <= 500 * MS


def template(raw, center):
    left = center - w.PRE - 200
    right = left + w.PACK + 400
    if left < 0 or right > len(raw):
        raise ValueError("missing template")
    return np.convolve(raw[left:right].astype(float), w.FIR, mode="valid")


def forecasts(index, regions):
    claims = []
    visited = set()
    for field, x in regions:
        name, rows = index[field.section]
        assert field.label() == name and name not in visited
        visited.add(name)
        for t, text in rows:
            origin, calls = d.open_prefix(x, t)
            label = " ".join(
                map(str, (field.section, *t, int(field.touches(t)), d.fast(t), w.line(origin, calls)))
            )
            if label != text:
                raise ValueError("forecast mismatch")
            for arm, q in calls.items():
                if q is None:
                    continue
                wave = template(x, t[0] + q.template)
                claims.append(Claim(field, t, arm, q, origin, wave))
    assert len(visited) == len(index)
    return claims


def exchange(claims):
    # The next distinct file in circular stream order, separately by exposure panel.
    batches = defaultdict(list)
    for x in claims:
        batches[x.field.ocean, x.arm, x.near].append(x)
    donors = {}
    for batch in batches.values():
        for j, x in enumerate(batch):
            for delta in range(1, len(batch)):
                test = batch[(j + delta) % len(batch)]
                if test.field.file != x.field.file:
                    donors[x.key] = test
                    break
    return donors


def cosine(source, band, t):
    left = BASE + t - w.PRE - d.LAG
    y = band.sound[left : left + w.PACK + 2 * d.LAG]
    if len(y) != w.PACK + 2 * d.LAG or len(source) != w.PACK:
        raise ValueError("packet length")
    dots = np.correlate(y, source, mode="valid")
    sq = np.sum(source * source) * np.convolve(y * y, np.ones(w.PACK), mode="valid")
    return float(np.max(np.divide(dots, np.sqrt(sq), where=sq > 0, out=np.zeros_like(dots))))


@dataclass(frozen=True)
class Arrival:
    offset: int
    level: float
    error: float
    similarity: float
    primary: float
    rival: float | None

    @property
    def level_ok(self):
        return -20 <= self.level <= 9 and abs(self.error) <= 6

    @property
    def ok(self):
        return self.level_ok and self.similarity >= 0.55

    @property
    def other(self):
        return self.level_ok and self.rival is not None and self.rival >= 0.55

    def code(self):
        head = f"{self.offset}/{self.level:.5f}/{self.error:.5f}/{self.similarity:.5f}/{self.primary:.5f}/"
        return head + (f"{self.rival:.5f}" if self.rival is not None else "-")


@dataclass(frozen=True)
class Result:
    claim: Claim
    hits: dict
    alternate: tuple | None
    foreign: Arrival | None
    quiet: Arrival | None

    def score(self, k=0):
        val = self.hits.get(k)
        return bool(val and val.ok)


def compare(band, p4, db, at, source, rival=None):
    peaks = w.catalog(band, at - TOL, at + TOL, min_db=6)
    if not peaks.items:
        return None
    (pulse,) = peaks.items
    level = pulse.db - db
    return Arrival(
        pulse.t - at,
        level,
        level - source.q.gain,
        cosine(source.template, band, pulse.t),
        w.similarity(band, p4, pulse.t),
        None if rival is None else cosine(rival.template, band, pulse.t),
    )


def assess(raw, x, rival):
    times = x.t
    delta = x.q.delay
    p4 = times[-1] - times[0]
    db = x.first.heard[-1].db
    lo = times[0] - BASE
    # Covers the widest 200 ms claim and controls plus the 4 ms flank and filter.
    band = w.frequency(raw[lo : times[-1] + 215 * MS])
    assert x.first.noise == band.noise
    own = band.sound[BASE + x.q.template - w.PRE : BASE + x.q.template - w.PRE + w.PACK]
    np.testing.assert_allclose(x.template, own, rtol=3e-13, atol=2e-10)
    hits = {}
    for shift in SHIFTS:
        at = p4 + delta + shift
        if at - TOL >= p4 + 4 * MS:
            hits[shift] = compare(band, p4, db, at, x, rival)
    if rival is None:
        key = other = None
    else:
        key = rival.key
        other = compare(band, p4, db, p4 + rival.q.delay, rival)
    quiet = compare(band, p4, db, -500 * MS, x)
    return Result(x, hits, key, other, quiet)


def measure(claims, regions):
    by = defaultdict(list)
    for x in claims:
        by[x.field.section].append(x)
    rivals = exchange(claims)
    output = []
    for field, raw in regions:
        for x in by[field.section]:
            output.append(assess(raw, x, rivals.get(x.key)))
    assert len(output) == len(claims)
    return output


def rates(panel, j, grouped):
    cells = defaultdict(list)
    for i, x in enumerate(panel):
        key = (x.claim.field.ocean, x.claim.week) if grouped else i
        if grouped == "station":
            key = x.claim.field.station
        cells[key].append(x)
    if not cells:
        return []
    return [mean(mean(float(x.score(k)) for x in seq) for seq in cells.values()) for k in (0, -j, j)]


def counts(panel, j):
    return [sum(x.score(shift) for x in panel) for shift in (0, -j, j)]


def gain(panel, j, grouped=False):
    if not panel:
        return None
    center, left, right = rates(panel, j, grouped)
    return center - max(left, right)


def summary(name, panel, j):
    if not panel:
        print(name, j, "empty")
        return
    matches = [x.hits[0] for x in panel if x.score()]
    pairs = [x for x in panel if x.alternate is not None]
    print(
        name,
        j,
        len(panel),
        len({(z.claim.field.ocean, z.claim.week) for z in panel}),
        len({z.claim.field.station for z in panel}),
        *counts(panel, j),
        sum(bool(z.hits[0] and z.hits[0].level_ok) for z in panel),
        sum(bool(z.quiet and z.quiet.ok) for z in panel),
        len(pairs),
        sum(z.score() for z in pairs),
        sum(bool(z.hits[0] and z.hits[0].other) for z in pairs),
        sum(bool(z.foreign and z.foreign.ok) for z in pairs),
        sum(hit.primary >= 0.55 for hit in matches),
        "group",
        w.compact(rates(panel, j, True)),
        "station",
        w.compact(rates(panel, j, "station")),
    )


def detailed(items):
    for j in LEGAL:
        part = [x for x in items if x.claim.valid(j)]
        summary("all", part, j)
        clean = [x for x in part if x.claim.q.delay - j - TOL >= d.WAIT + d.LEFT + d.EDGE]
        summary("no-intersection", clean, j)
        summary("later", [x for x in part if x.claim.valid(j, late=True)], j)
        summary("triples", [x for x in part if len(x.claim.q.train) == 3], j)
        summary("fast", [x for x in part if d.fast(x.claim.t)], j)
        summary("13-28ms", [x for x in part if 13 * MS <= x.claim.q.delay <= 28 * MS], j)
        for ocean in ["Pacific", "Atlantic"]:
            subset = [z for z in part if z.claim.field.ocean == ocean]
            summary(ocean, subset, j)
            summary(ocean + " later", [x for x in subset if x.claim.valid(j, late=True)], j)
            summary(ocean + " three", [x for x in subset if len(x.claim.q.train) == 3], j)


def verdict(items):
    by = defaultdict(list)
    for x in items:
        by[x.claim.field.ocean].append(x)
    both = True
    for ocean in ("Atlantic", "Pacific"):
        seq = by[ocean]
        normal = [x for x in seq if x.claim.valid(300)]
        wide = [x for x in seq if x.claim.valid(1600)]
        a1 = len(normal) >= 20 and min(gain(normal, 300, g) for g in [True, False]) >= 0.2 - 1e-12
        a2 = len(wide) >= 10 and gain(wide, 1600) > 0
        print("ocean", ocean, "support and gain narrow wide", a1, a2)
        both = both and a1 and a2
    normal = [x for x in items if x.claim.valid(300)]
    sites = sorted({x.claim.field.station for x in normal})
    omit = True
    for k in sites:
        group = [x for x in normal if x.claim.field.station == k]
        rest = [x for x in normal if x.claim.field.station != k]
        summary("deployment " + k, group, 300)
        summary("omit " + k, rest, 300)
        if not rest or gain(rest, 300) <= 0:
            omit = False
    group_ok = bool(normal) and gain(normal, 300, True) >= 0.2 - 1e-12
    print(
        "both multiplicity deletion weighted pass",
        both,
        len(sites) >= 3,
        omit,
        group_ok,
        both and len(sites) >= 3 and omit and group_ok,
    )
    for week in sorted({(x.claim.field.ocean, x.claim.week) for x in normal}):
        rows = [z for z in normal if (z.claim.field.ocean, z.claim.week) == week]
        summary("unit " + " ".join(week), rows, 300)


def text(hit):
    return "-" if hit is None else hit.code()


def report(items):
    print(
        "panel shift n units deployments, hits earlier later level-only background rival-supported real wrong-template wrong-triple hits-like-primary, group rates"
    )
    for near in (False, True):
        for arm in w.BANDS:
            subset = [q for q in items if q.claim.near == near and q.claim.arm == arm]
            print(
                "panel",
                near,
                arm,
                len(subset),
                "n training peaks",
                sorted(Counter(len(x.claim.q.train) for x in subset).items()),
            )
            detailed(subset)
            if not near and arm == "short":
                verdict(subset)
    print(
        "section fourth arm near, hit, alternate section/fourth, per shift arrival offsets in ticks / level / level error / similarity / primary / wrong-template, foreign and background"
    )
    print("order", *SHIFTS)
    for x in items:
        fk = "-" if x.alternate is None else "/".join(map(str, x.alternate[:2]))
        print(
            "trial",
            *x.claim.key,
            int(x.claim.near),
            int(x.score()),
            fk,
            *(text(x.hits[j]) if j in x.hits else "x" for j in SHIFTS),
            text(x.foreign),
            text(x.quiet),
        )


def run(dirs, source, path, lock):
    idx = sealed(path, lock)
    queries = forecasts(idx, source(dirs))
    fields = [desc.split() for desc, rows in idx.values()]
    (archive,) = {x[0] for x in fields}
    for scope in ["Atlantic", "Pacific", "both"]:
        strata = [x for x in fields if scope == "both" or x[1] == scope]
        for band in w.BANDS:
            kept = [
                q for q in queries if q.arm == band and not q.near and (scope == "both" or q.field.ocean == scope)
            ]
            print(
                "exposure",
                archive,
                scope,
                band,
                "of total regions files deployments",
                len(strata),
                len({x[3] for x in strata}),
                len({x[2] for x in strata}),
                "represented",
                len({q.field.section for q in kept}),
                len({q.field.file for q in kept}),
                len({q.field.station for q in kept}),
            )
    outcomes = measure(queries, source(dirs))
    report(outcomes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tables", type=Path)
    parser.add_argument("ranges", type=Path)
    parser.add_argument("forecasts", type=Path)
    args = parser.parse_args()
    run((args.tables, args.ranges), d.sources, args.forecasts, LOCK)
