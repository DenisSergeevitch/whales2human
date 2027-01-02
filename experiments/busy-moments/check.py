"""Second count for experiments/busy-moments/plan.md, written from the plan's text and the two
plans of T-737 that it links. It shares no code with score.py, lead_placebo.py or wearer_join.py.

    python3 -s -E experiments/busy-moments/check.py DIR [--tables 2000]

Turning inside blocks is not drawn here but worked out exactly. If the starts of one block turn
together by an even random time, a window of length q inside the block meets at least one of them
with probability sum(min(q, gap)) / W over the gaps between neighbours round the circle.
"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

G = 10 ** 9                                     # nanoseconds
HERE = Path(__file__).resolve().parent
BINS = [(0, .2), (.2, .5), (.5, 1), (1, 2), (2, 3), (-.2, 0), (-.5, -.2), (-1, -.5)]
OFFSETS = {2: [0, 1], 4: [0, 1, 2, 3], 8: [0, 2, 4, 6]}


def read(path):
    want = {}
    for name in ("inputs.sha256", "wearer-join.sha256"):
        for line in (HERE.parent / name).read_text().split("\n"):
            if line.strip():
                h, f = line.split()
                want[f] = h
    key = "/".join(path.parts[-2:])
    if hashlib.sha256(path.read_bytes()).hexdigest() != want[key]:
        raise SystemExit(f"wrong file: {key}")
    return path


def coda(place, stratum, date, role, size, clicks, whole):
    return dict(place=place, stratum=stratum, date=date, role=role, size=size, t=clicks, whole=whole,
                gaps=[b - a for a, b in zip(clicks, clicks[1:])], twice=False)


def tags(folder):
    day, votes = {}, defaultdict(Counter)
    with read(folder / "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            day[r["codaNUM2018"]] = r["Date"].replace("/", "-")
    with read(folder / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    for r in table:
        if r["codaNUM2018"] in day:
            votes[r["Tag"]][day[r["codaNUM2018"]]] += 1
    out = []
    for r in table:
        size, clicks = int(r["nClicks"]), [Fraction(r["TsTo"])]
        for k in range(1, min(size, 41)):
            gap = Fraction(r[f"ICI{k}"] or 0)
            if gap <= 0:
                break
            clicks.append(clicks[-1] + gap)
        role = {"1.0": 1, "0.0": 0}.get(r["Focal"])
        out.append(coda(r["Tag"], r["Tag"], votes[r["Tag"]].most_common(1)[0][0], role, size, clicks,
                        size <= 40 and len(clicks) == size))
    return out


def sheets(folder):
    import xlrd
    out = []
    for line in (HERE.parent / "inputs.sha256").read_text().split("\n"):
        if "  S04/" not in line:
            continue
        path = read(folder / line.split()[1])
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = [sheet.row_values(k) for k in range(1, sheet.nrows)]
        rows = [v for v in rows if v[0] != "" and any(x != "" for x in v[4:])]
        known = all(v[1] in (0, 1) for v in rows)
        for v in rows:
            clicks = [Fraction(x) for x in v[4:] if x != ""]
            tag = path.stem[:6]
            out.append(coda(path.stem, tag, tag[:5], int(v[1]) if known else None, int(v[0]), clicks,
                            len(clicks) >= 2 and len(clicks) == v[0]))
    return out


def prepare(codas, may):
    """Silences of T-737: (place, stratum, beginning, length, ends in a start). And the stretches."""
    close = Fraction(2, 1000)
    kin = defaultdict(list)
    for c in codas:
        kin[c["date"], c["size"], len(c["t"])].append(c)
    for group in kin.values():
        for a in group:
            for b in group if a["role"] == 1 else ():
                if a["stratum"] != b["stratum"] and all(abs(x - y) <= close for x, y in zip(a["gaps"], b["gaps"])):
                    a["twice"] = b["twice"] = True
    place = defaultdict(list)
    for c in codas:
        place[c["place"]].append(c)
    silences, stretches = [], []
    for name, rows in place.items():
        rows.sort(key=lambda c: c["t"][0])      # stable: rows of one start stay in file order
        if not any(c["role"] == 1 for c in rows):
            continue
        groups = []
        for c in rows:
            if groups and c["t"][0] <= groups[-1]["end"] + 30:
                groups[-1]["rows"].append(c)
                groups[-1]["end"] = max(groups[-1]["end"], c["t"][-1])
            else:
                groups.append(dict(rows=[c], end=c["t"][-1]))
        blocked = [(c["t"][0] if may else c["t"][-1], c["t"][-1] + 7) for c in rows
                   if not c["whole"] and (may or c["role"] == 0)]
        twice = [(c["t"][0], c["t"][-1]) for c in rows if c["twice"]]
        before = len(silences)
        for g in groups:
            mine = [c for c in g["rows"] if c["role"] == 1]
            for c, nxt in zip(mine, mine[1:] + [None]):
                end = c["t"][-1]
                if (not c["whole"] or c["twice"] or (nxt and nxt["t"][0] <= end)
                        or any(a <= end and b >= end - 60 for a, b in twice)
                        or any(a <= end <= b for a, b in blocked)):
                    continue
                stop = min([end + 60, g["end"]] + [a for a, _ in blocked if a > end] + [a for a, _ in twice if a > end])
                hit = nxt is not None and not nxt["twice"] and nxt["t"][0] <= stop
                stop = nxt["t"][0] if hit else stop
                if stop > end:
                    silences.append((name, c["stratum"], end, stop - end, hit))
        if len(silences) > before:
            stretches += [(name, g) for g in groups]
    return silences, stretches


class Sea:
    def __init__(self, codas, may=False):
        silences, stretches = prepare(codas, may)
        names = sorted({s[0] for s in silences})
        base = {n: k * 400_000 * G for k, n in enumerate(names)}
        here = lambda n, t: base[n] + round(t * G)
        strata = defaultdict(list)
        for s in silences:
            strata[s[1]].append(s)
        self.silences, self.starts = len(silences), sum(s[4] for s in silences)
        when, weight, first = [], [], []
        for group in strata.values():
            for s in group:
                if s[4]:
                    risk = [r for r in group if r[3] >= s[3]]
                    when += [here(s[0], s[2] + s[3])] + [here(r[0], r[2] + s[3]) for r in risk]
                    weight += [1.0] + [-1 / len(risk)] * len(risk)
                    first += [True] + [False] * len(risk)
        self.when, self.first = np.array(when), np.array(first)
        self.weight = 100 * np.array(weight) / self.starts
        self.calling = []
        for n, g in stretches:
            a = here(n, g["rows"][0]["t"][0])
            self.calling.append((a, max(here(n, g["end"]) - a, 1),
                                 [here(n, c["t"][0]) - a for c in g["rows"] if c["role"] == 0],
                                 sorted(here(n, c["t"][0]) - a for c in g["rows"] if c["role"] == 1)))
        self.x = np.sort([a + o for a, _, other, _ in self.calling for o in other])

    def near(self, x, young, old):
        """Is there a start of this age? For every moment."""
        return (np.searchsorted(x, self.when - round(young * G), "right")
                > np.searchsorted(x, self.when - round(old * G), "right"))

    def excess(self, x, young=.2, old=1):
        return float(self.weight @ self.near(x, young, old))

    def turned(self, x, width, offset):
        """Mean excess over all turns inside blocks, exact."""
        size, offset = width * G, offset * G
        block, place = np.divmod(x - offset, size)
        ids, begin, count = np.unique(block, return_index=True, return_counts=True)
        gap = np.zeros((len(ids) + 1, count.max()))
        for k, (i, c) in enumerate(zip(begin, count)):
            p = place[i:i + c]
            gap[k, :c] = np.diff(np.r_[p, p[0] + size])
        lo = self.when - G
        b = (lo - offset) // size
        part = np.minimum((b + 1) * size + offset - lo, round(.8 * G))
        miss = np.ones(len(lo))
        for which, length in ((b, part), (b + 1, round(.8 * G) - part)):
            at = np.searchsorted(ids, which)
            at[at == len(ids)] = 0
            at = np.where(ids[at] == which, at, len(ids))
            miss *= 1 - np.minimum(length[:, None], gap[at]).sum(1) / size
        return float(self.weight @ (1 - miss))

    def kept(self, x, width=2):
        return np.mean([self.turned(x, width, o) for o in OFFSETS[width]]) / self.excess(x)

    def made_up(self, chance, series, rnd):
        out = []
        for a, span, other, mine in self.calling:
            turn = rnd.randrange(span)
            loose = sorted((o + turn) % span for o in other)
            fixed = []
            for w in mine:
                u = rnd.random()
                for p, (young, old) in zip(chance, BINS):
                    if p > 0:
                        if u < p:
                            goal = w - round(rnd.uniform(young, old) * G)
                            if loose and 0 <= goal < span:
                                k = min(range(len(loose)), key=lambda i: abs(loose[i] - goal))
                                was = loose.pop(k)
                                if series:
                                    loose = sorted([o for o in loose if o <= was]
                                                   + [(o + goal - was) % span for o in loose if o > was])
                                fixed.append(goal)
                            break
                        u -= p
            for o in loose:
                later = [w - o for w in mine if w >= o][:1]
                last = [w - o for w in mine if w < o][-1:]
                leave = max([-p for p, (young, old) in zip(chance, BINS) for age in later + last
                             if p < 0 and young * G <= age < old * G] + [0])
                fixed.append(rnd.randrange(span) if rnd.random() < leave else o)
            out += [a + o for o in fixed]
        return np.sort(np.array(out))

    def set_chances(self, series, rnd, n=200):
        want = np.array([self.excess(self.x, *b) for b in BINS])
        due = np.array([-float(self.weight[~self.first] @ self.near(self.x, *b)[~self.first]) for b in BINS])
        chance = [0.0] * len(BINS)
        for k in range(11):
            pile = [self.made_up(chance, series, rnd) for _ in range(n)]
            got = np.array([[self.excess(x, *b) for b in BINS] for x in pile]).mean(0)
            miss = want - got
            if abs(miss).max() < .2 or k == 10:
                return chance, want, got
            for i, m in enumerate(miss):
                level = max(due[i] + got[i], 1)
                points = chance[i] * (90 if chance[i] > 0 else level) + m
                chance[i] = max(points / (90 if points > 0 else level), -1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--tables", type=int, default=2000)
    a = ap.parse_args()
    for label, sea in (("2014-16", Sea(tags(a.folder))), ("May 2018", Sea(sheets(a.folder), True))):
        on = [f"{100 * sea.near(sea.x, *b)[sea.first].mean() * sea.starts / 100:.0f}" for b in BINS]
        print(f"{label}: {sea.silences} silences, {sea.starts} starts, {len(sea.x)} other starts, "
              f"{sum(len(c[3]) for c in sea.calling)} wearer starts, {len(sea.calling)} stretches, "
              f"seen by age {' '.join(on)}\n  excess {sea.excess(sea.x):.4f}")
        for w in OFFSETS:
            part = [sea.turned(sea.x, w, o) for o in OFFSETS[w]]
            print(f"  blocks of {w} s: " + " ".join(f"{p:.4f}" for p in part) + f", kept {sea.kept(sea.x, w):.4f}")
        real = sea.kept(sea.x)
        for series in (False, True):
            rnd = random.Random(f"busy {label} {series}")
            chance, want, got = sea.set_chances(series, rnd)
            v = np.array([sea.kept(sea.made_up(chance, series, rnd)) for _ in range(a.tables)])
            lo, mid, hi = np.quantile(v, (.025, .5, .975))
            print(f"  joining alone, {'rest of the series' if series else 'one start'}: largest miss by age "
                  f"{abs(want - got).max():.2f}; kept {mid:.3f} ({lo:.3f} to {hi:.3f}), as high "
                  f"{(1 + (v >= real).sum()) / (1 + len(v)):.4f}, as low {(1 + (v <= real).sum()) / (1 + len(v)):.4f}",
                  flush=True)


if __name__ == "__main__":
    main()
