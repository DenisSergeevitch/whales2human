"""T-552. Rebuild #548's intervals, then match events without changing the tracks."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product, takewhile, accumulate
from pathlib import Path
from statistics import median
from typing import NamedTuple

SEC = 10**18
MS = SEC // 1000
S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected file {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def ticks(s):
    x = F(s) * SEC
    if x.denominator != 1:
        raise ValueError(s)
    return int(x)


class Call(NamedTuple):
    row: int
    tag: str
    voice: tuple
    role: str
    count: int
    gaps: tuple
    marks: tuple
    pulse: F | None
    usable: int

    @property
    def start(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1]  # last stored mark even if truncated

    @property
    def complete(self):
        return self.count <= 40 and self.count == len(self.marks)


def load(root):
    dates = {}
    for r in checked(root / "S01/DominicaCodas.csv", S01):
        d, m, y = map(int, r["Date"].replace("/", "-").split("-"))
        dates[r["codaNUM2018"]] = f"{y:04}-{m:02}-{d:02}"
    by_tag, votes = defaultdict(list), defaultdict(Counter)
    source = root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    if not source.exists():
        source = root / "S19A/roles.csv"
    for i, r in enumerate(checked(source, S19), 2):
        tag, k = r["Tag"], int(r["nClicks"])
        day = dates.get(r["codaNUM2018"])
        if day:
            votes[tag][day] += 1
        v = (tag, r["REC"].strip(), r["Whale"].strip())
        g = tuple(ticks(r[f"ICI{j}"]) for j in range(1, min(k, 41)))
        times = tuple(accumulate(takewhile(lambda x: x > 0, g), initial=ticks(r["TsTo"])))
        p = [F(r[f"IPI{j}"].strip() or 0) for j in range(1, 41)]
        p = [x for x in p if x > 0 and x != 65535]
        by_tag[tag].append(Call(i, tag, v, r["Focal"].strip(), k, g, times,
                                median(p) if p else None, len(p)))
    days = {t: votes[t].most_common(1)[0][0] for t in by_tag}
    for rows in by_tag.values():
        rows.sort(key=lambda a: (a.start, a.row))
    return by_tag, days


def duplicates(tags, days):
    bad = set()
    for t, u in combinations(tags, 2):
        if days[t] != days[u]:
            continue
        for a, b in product(tags[t], tags[u]):
            if a.count != b.count or "1.0" not in (a.role, b.role):
                continue
            if all(abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                bad.update((a.row, b.row))
    return bad


class Interval(NamedTuple):
    a: Call
    wait: int
    b: Call | None
    cues: tuple


def cohort(rows, bad, why):
    """Original frozen #548 exclusions, including the future target flag."""
    wear = [x for x in rows if x.role == "1.0"]
    if not wear:
        why["no wearer"] += len(rows)
        return []
    by_voice, cluster, ends = defaultdict(list), {}, []
    for r in rows:
        if not ends or r.start > ends[-1] + 30*SEC:
            ends.append(r.end)
        cluster[r.row] = len(ends)-1
        ends[-1] = max(ends[-1], r.end)
        if r.role == "0.0":
            by_voice[r.voice].append(r)
    flags = [x for x in rows if x.row in bad]
    blocks = [x.end for x in wear if not x.complete]
    cues = [x for x in wear if x.row not in bad]
    out = []
    for stream in by_voice.values():
        for a, nxt in zip(stream, stream[1:] + [None]):
            if not a.complete:
                why["unknown end"] += 1
                continue
            e = a.end
            stop = min(ends[cluster[a.row]], e + 60*SEC)
            stop = min([stop] + [z for z in blocks if e < z]
                       + [x.start for x in flags if e < x.start])
            if (any(x.start <= e and x.end >= e-60*SEC for x in flags)
                    or (nxt and nxt.row in bad and nxt.start <= stop)):
                why["flag"] += 1
            elif nxt and nxt.start <= e:
                why["overlap"] += 1
            elif any(z <= e < z+3*SEC for z in blocks):
                why["blocked"] += 1
            elif stop <= e:
                why["no followup"] += 1
            else:
                b = nxt if nxt and nxt.start <= stop and cluster[nxt.row] == cluster[a.row] else None
                z = tuple(w for w in cues if b and b.start-SEC < w.start <= b.start)
                out.append(Interval(a, (b.start if b else stop)-e, b, z))
    return out


def reference(wear, before=None):
    p = [w.pulse for w in wear if w.pulse is not None and
         (before is None or w.complete and w.end < before)]
    return median(p) if len(p) >= 10 else None


def band(call, ref):
    if call.pulse is None or ref is None:
        return "?"
    return "N" if abs(call.pulse-ref) <= F(1, 10) else "F"


def breakdown(groups, refs, valid, wear, days, mode):
    totals = defaultdict(list)
    for tag, intervals in groups.items():
        on = sorted(w.start for w in valid[tag])
        ref = refs[tag]
        pools = defaultdict(list)
        for e in intervals:
            p = band(e.a, ref)
            if mode == "clean" and (p == "?" or e.a.usable < 2 or e.wait <= SEC
                                    or any(w.start <= e.a.end and e.a.start <= w.end
                                           for w in wear[tag])):
                continue
            key = tag if mode == "tag" else e.a.voice
            pools[key, p if mode in ("prior", "clean") else "*"].append(e)
        for group in pools.values():
            for e in group:
                if not e.b:
                    continue
                times = [v.a.end + e.wait for v in group if v.wait >= e.wait]
                exposed = sum(bisect_right(on, t) > bisect_right(on, t-SEC) for t in times)
                p, q = band(e.a, ref), band(e.b, ref)
                for key in ("all", "from "+p, "to "+q, p+q):
                    totals[key].append((days[tag], bool(e.cues), F(exposed, len(times)), len(times)))
    print(mode, "group, events, cued, expected, excess, singleton, other constant, informative")
    for k, values in sorted(totals.items()):
        obs = sum(x for _, x, _, _ in values)
        exp = sum(y for _, _, y, _ in values)
        single = sum(n == 1 for _, _, _, n in values)
        informative = Counter(d for d, _, y, _ in values if 0 < y < 1)
        m = informative.total()
        print(k, len(values), obs, round(float(exp), 5), round(float(obs-exp), 5),
              single, len(values)-single-m, m)
        if mode in ("prior", "clean") and k in ("from F", "from N"):
            local = Counter()
            for d, x, y, _ in values:
                local[d] += x-y
            print("date excess", [(d, round(float(local[d]), 4)) for d in sorted(local)])
            print("informative dates, omission range", len(informative),
                  float(obs-exp-max(local.values())), float(obs-exp-min(local.values())))


def disjoint_panel(groups, refs, valid, wear, days, clean):
    """Every alternative is observed through the same wait and outside this span."""
    omitted, totals, sizes = Counter(), defaultdict(list), defaultdict(list)
    for tag, intervals in groups.items():
        on = sorted(w.start for w in valid[tag])
        pool = [(v, band(v.a, refs[tag])) for v in intervals]
        if clean:
            pool = [(v, p) for v, p in pool if p != "?" and v.wait > SEC and v.a.usable >= 2
                    and all(w.start > v.a.end or v.a.start > w.end for w in wear[tag])]
        for e, p in pool:
            if not e.b:
                continue
            alternatives = [[], [], []]
            for v, q in pool:
                t = v.a.end + e.wait
                if v.wait < e.wait or (t >= e.a.start and v.a.start <= e.b.start):
                    continue
                exposed = bisect_right(on, t) > bisect_right(on, t-SEC)
                alternatives[0].append(exposed)
                if v.a.voice == e.a.voice:
                    alternatives[1].append(exposed)
                    if p == q:
                        alternatives[2].append(exposed)
            if not alternatives[2]:
                omitted[p, bool(e.cues)] += 1
                continue
            rates = tuple(F(sum(z), len(z)) for z in alternatives)
            for k in ("all", p):
                totals[k].append((days[tag], bool(e.cues), *rates))
                sizes[k].append(len(alternatives[2]))
    print("disjoint clean", clean, "omitted by prior and cue", sorted(omitted.items()))
    for k, rows in sorted(totals.items()):
        values = list(zip(*rows))
        o = sum(values[1])
        print(k, "n, observed, tag, voice, prior", len(rows), o,
              *(round(float(sum(x)), 6) for x in values[2:]))
        print("strict donors min, median, max", min(sizes[k]), median(sizes[k]), max(sizes[k]))
        if k in ("F", "N"):
            contrib = defaultdict(lambda: [0, 0])
            for d, z, tag_rate, _, prior_rate in rows:
                contrib[d][0] += z-tag_rate
                contrib[d][1] += z-prior_rate
            print("date excess tag and prior",
                  [(d, *(round(float(x), 5) for x in contrib[d])) for d in sorted(contrib)])
            for label, xs in zip(("prior", "reduction"),
                                 ([y for x, y in contrib.values()],
                                  [x-y for x, y in contrib.values()])):
                omitted_date = [sum(xs)-z for z in xs]
                print(label, "sum, omission range", float(sum(xs)),
                      float(min(omitted_date)), float(max(omitted_date)))


def eligible(events, wear, valid, refs, mode):
    states, why = {}, Counter()
    for e in events:
        a, b, tag = e.a, e.b, e.a.tag
        ref = reference(valid[tag], a.start) if mode == "past" else refs[tag]
        p, q = band(a, ref), band(b, ref)
        if mode == "omit" and tag == "sw061b":
            reason = "dominant"
        elif "?" in (p, q):
            reason = "unknown"
        elif min(a.usable, b.usable) < 2:
            reason = "few"
        elif any(w.start <= a.end and a.start <= w.end for w in wear[tag]):
            reason = "origin overlap"
        elif e.wait <= SEC:
            reason = "short"
        elif mode == "disjoint" and not b.complete:
            reason = "unknown span"
        elif mode == "unshared" and any(abs(t-u) <= MS for w in valid[tag]
                                        for t in w.marks for u in b.marks):
            reason = "shared"
        else:
            states[b.row] = (e, p, q)
            reason = "eligible"
        why[reason, bool(e.cues)] += 1
    print("exclusions/eligible cued and uncued",
          [(k, why[k, True], why[k, False]) for k in sorted({k for k, z in why})])
    return states


def intersects(x, y):
    return (x.a.tag == y.a.tag and x.a.start <= y.b.end and y.a.start <= x.b.end)


def match(states, disjoint):
    pools = defaultdict(list)
    for event, p, q in states.values():
        pools[event.a.voice, p, bool(event.cues)].append(event)
    edges = []
    for x, p, q in states.values():
        if x.cues:
            for y in pools[x.a.voice, p, False]:
                dt = abs(x.b.start-y.b.start)
                if dt <= 60*SEC and max(x.wait, y.wait) <= 2*min(x.wait, y.wait):
                    edges.append((dt, abs(x.wait-y.wait), x.b.row, y.b.row))
    used, selected, spans = set(), [], []
    for _, _, i, j in sorted(edges):
        if i in used or j in used:
            continue
        x, y = states[i][0], states[j][0]
        if disjoint and (intersects(x, y) or any(intersects(e, f)
                                                 for e in (x, y) for f in spans)):
            continue
        used.update((i, j))
        selected.append((i, j))
        spans.extend((x, y))
    missed = Counter(bool(e.cues) for k, (e, _, _) in states.items() if k not in used)
    print("edges, pairs, unmatched cued, unmatched uncued", len(edges), len(selected),
          missed[True], missed[False])
    return selected


def score(states, pairs, days, details):
    cells, differences = Counter(), defaultdict(list)
    if details:
        print("pairs (S19A prior, cue(s), return vs prior, return), bands, cued minus control")
    for i, j in pairs:
        x, p, q = states[i]
        y, r, s = states[j]
        assert p == r and x.a.voice == y.a.voice
        d = int(q == "N") - int(s == "N")
        cells[p, q, s] += 1
        day = days[x.a.tag]
        differences[day].append(d)
        if details:
            print(day, x.a.tag, x.a.row, [w.row for w in x.cues], i, y.a.row, j, p+q, r+s, d)
    print("prior, cued, control", sorted(cells.items()))
    effects = []
    for day, ds in sorted(differences.items()):
        effects.append(F(sum(ds), len(ds)))
        print(day, len(ds), "plus", ds.count(1), "minus", ds.count(-1), "effect", effects[-1])
    n = len(effects)
    if n < 2:
        print("insufficient dates")
        return
    delta = sum(effects)/n
    omitted = [(sum(effects)-x)/(n-1) for x in effects]
    tail = sum(sum(x*s for x, s in zip(effects, signs)) >= sum(effects)
               for signs in product((-1, 1), repeat=n))
    print("equal-date, leave-one-date range, inclusive flips", float(delta),
          float(min(omitted)), float(max(omitted)), tail, "of", 2**n)
    if details:
        passed = delta >= F(1, 10) and min(omitted) > 0 and 20*tail <= 2**n
        print("primary", "inconclusive" if len(pairs) < 30 or n < 5
              else "supported" if passed else "failed")


def alone(links):
    counts = Counter(x.row for ab in links for x in ab)
    return [(a, b) for a, b in links if counts[a.row] == counts[b.row] == 1]


def partners(tags, days):
    """#513 rule on S19A. No pulse, role or fifth click in the linkage."""
    conflict, locked, candidates = set(), set(), defaultdict(set)
    pool = {s: [] for s in (0, -30, 30)}
    for rows in tags.values():
        marks = sorted((t, a.row) for a in rows for t in a.marks[:4])
        for i, (t, r) in enumerate(marks):
            for u, k in marks[i+1:]:
                if u-t > 2*MS:
                    break
                if r != k:
                    conflict.update((r, k))
    for i, j in combinations(sorted(tags), 2):
        if days[i] != days[j]:
            continue
        links = [(a, b) for a, b in product(tags[i], tags[j])
                 if min(len(a.marks), len(b.marks)) >= 4
                 and all(abs(x-y) < 2*MS for x, y in zip(a.gaps[:3], b.gaps[:3]))]
        modes = Counter(round(F(b.start-a.start, SEC)) for a, b in links).most_common(2)
        if not modes or modes[0][1] < 5 or len(modes) == 2 and modes[0][1] == modes[1][1]:
            continue
        locked.update((i, j))
        for s in pool:
            center = (modes[0][0]+s)*SEC
            window = [(a, b) for a, b in links if abs(b.start-a.start-center) <= 1500*MS]
            distinct = alone(window)
            clean = [(a, b) for a, b in distinct if not {a.row, b.row} & conflict]
            pool[s].extend(clean)
            if s == 0:
                for pairs, label in ((window, "window"), (distinct, "unique"), (clean, "clean")):
                    candidates[label].update(x.row for pair in pairs for x in pair)
    for s in pool:
        peers = {a.row: b for pair in alone(pool[s]) for a, b in (pair, pair[::-1])}
        print("shift, links", s, len(peers)//2)
        yield s, peers, locked, candidates


def coverage(events, tags, days):
    cued = [e for e in events if e.cues]
    print("candidate cue multiplicities", Counter(len(e.cues) for e in cued))
    print("cue onset vs previous end, tie at return, cue status at return",
          Counter(("after" if w.start > e.a.end else "at/before", w.start == e.b.start,
                   "unknown" if not w.complete else "ended" if w.end < e.b.start else "ongoing")
                  for e in cued for w in e.cues))
    print("distinct cues", len({w.row for e in cued for w in e.cues}))
    print("ties", [(w.row, e.b.row) for e in cued for w in e.cues if w.start == e.b.start])
    counts = Counter(days.values())
    for s, peers, locked, candidates in partners(tags, days):
        def status(r):
            if counts[days[r.tag]] == 1:
                return "one tag"
            if r.tag not in locked:
                return "no lock"
            if len(r.marks) < 4:
                return "short"
            if r.row not in candidates["window"]:
                return "unlinked"
            if r.row not in candidates["unique"]:
                return "ambiguous"
            if r.row not in candidates["clean"]:
                return "collision"
            return "linked" if r.row in peers else "multiple tags"

        if not s:
            print("prior coverage", Counter(status(e.a) for e in cued))
            print("target coverage", Counter(status(e.b) for e in cued))
            print("cue coverage", Counter(status(w) for e in cued for w in e.cues))
        outcomes = Counter()
        for e in cued:
            target = peers.get(e.b.row)
            for w in e.cues:
                cue = peers.get(w.row)
                if not target or not cue:
                    outcomes["target only" if target else "cue only" if cue else "neither"] += 1
                elif cue.tag != target.tag:
                    outcomes["different recorders"] += 1
                else:
                    lag = target.start-cue.start
                    order = "reversed" if lag < 0 else "tie" if not lag else "within" if lag < SEC else "later"
                    prior = peers.get(e.a.row)
                    outcomes[order, bool(prior and prior.tag == target.tag)] += 1
                    print("common view", w.row, e.b.row, cue.row, target.row, float(F(lag, SEC)))
        print("cue-return coverage", outcomes)


def review_context(events, wear, refs):
    """Descriptive review check before overlap, wait and matching exclusions."""
    table = Counter()
    for e in events:
        ref = refs[e.a.tag]
        p, q = band(e.a, ref), band(e.b, ref)
        if "?" in (p, q) or min(e.a.usable, e.b.usable) < 2:
            continue
        overlap = any(w.start <= e.a.end and e.a.start <= w.end for w in wear[e.a.tag])
        table[bool(e.cues), overlap, p+q] += 1
    counts = {}
    for cue in (True, False):
        for no_overlap in (False, True):
            cells = [table[cue, False, k] + (0 if no_overlap else table[cue, True, k])
                     for k in ("NN", "NF", "FN", "FF")]
            print("cue, exclude prior overlap, NN NF FN FF", cue, no_overlap, *cells)
            if not no_overlap:
                counts[cue] = cells
    a, b, c, d = counts[True]
    e, f, g, h = counts[False]
    initial = F((a+b+c+d)*(e+g), e+f+g+h)
    adjusted = (a+b)*F(e, e+f) + (c+d)*F(g, g+h)
    print("near returns, raw expectation, standardized, mix, residual", a+c,
          *[round(float(x), 5) for x in (initial, adjusted, adjusted-initial, a+c-adjusted)])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--cases", action="store_true", help="print interval locators for replay")
    opt = p.parse_args()
    tags, days = load(opt.data)
    bad, why = duplicates(tags, days), Counter()
    groups = {t: cohort(rows, bad, why) for t, rows in tags.items()}
    intervals = [e for group in groups.values() for e in group]
    events = [e for e in intervals if e.b]
    print("flags, exclusions, intervals, events, cued", len(bad), why, len(intervals),
          len(events), sum(bool(e.cues) for e in events))
    if opt.cases:
        for e in intervals:
            print("case", e.a.row, F(e.a.end, SEC), F(e.wait, SEC),
                  e.b.row if e.b else "-", int(bool(e.cues)) if e.b else "-")
    wear = {t: [r for r in rows if r.role == "1.0"] for t, rows in tags.items()}
    valid = {t: [r for r in rows if r.row not in bad] for t, rows in wear.items()}
    refs = {t: reference(ws) for t, ws in valid.items()}
    for mode in ("tag", "voice", "prior", "clean"):
        breakdown(groups, refs, valid, wear, days, mode)
    for mode in ("primary", "unshared", "past", "disjoint", "omit"):
        print(mode)
        states = eligible(events, wear, valid, refs, mode)
        score(states, match(states, mode == "disjoint"), days, mode == "primary")
    coverage(events, tags, days)
    for clean in (False, True):
        disjoint_panel(groups, refs, valid, wear, days, clean)
    review_context(events, wear, refs)


if __name__ == "__main__":
    main()
