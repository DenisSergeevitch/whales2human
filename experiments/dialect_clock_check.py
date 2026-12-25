"""Independently compare a T-611 --details listing to both CSV releases and the sensors."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from heapq import nsmallest
from itertools import combinations
from math import log
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

BILLION = 10**9
TOL = 2_000_000
EARLY = "106a 114b 119b 061b 078a 085a 090b".split()
LATE = "091b 097a 100b 115b 133b 134a".split()
END = dict(zip(EARLY, [30625, 23360, 31590, 26800, 35570, 34230, 32455]))


def read(root, key):
    text = [Path(__file__).with_name("inputs.sha256"),
            Path(__file__).parent / "recipient" / "inputs.sha256"]
    sha, = {line.split()[0] for p in text for line in p.read_text().splitlines()
            if line.split()[1] == key}
    file = root/key
    with file.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
            raise ValueError(f"Input mismatch for {key}")
    if key.endswith(".mat"):
        return loadmat(file, variable_names=["fs", "p", "pitch"])
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ns(value):
    return round(Decimal(value or "0") * BILLION)


def dictionaries(root):
    pools = defaultdict(list)
    for path in ("S01/DominicaCodas.csv", "S02/pacific_coda_data.csv"):
        for r in read(root, path):
            if int(r.get("year", r.get("Date", "")[-4:])) > 2012:
                continue
            n = min(10, int(r.get("nclicks", r.get("nClicks"))))
            seq = [ns(r[f"ICI{i}"]) for i in range(1, n)]
            if n >= 3 and min(seq) > 0 and min(seq[:2]) >= 15_000_000:
                pools[r.get("Clan", "Pacific")].append((*seq[:2], sum(seq[2:])))
    return [pools[key] for key in ("EC1", "EC2", "Pacific")]


def lookup(g, pool):
    def distance(row):
        return log(g[0]/row[0])**2 + log(g[1]/row[1])**2
    return median(q[2] for q in nsmallest(31, pool, key=distance))/BILLION


class Mark(NamedTuple):
    line: int
    tag: str
    time: int
    focal: bool
    rec: str
    gaps: tuple
    clicks: list
    valid: bool


def load(root, views, source):
    marks, credit = [], defaultdict(list)
    bad = set()
    for line, r in enumerate(read(root, source), 2):
        tag = r.get("Tag", r["REC"][:6])[2:]
        if not any(tag[:3] == v[:3] for v in views):
            continue
        f = r["Whale"] == "1"
        n = int(r["nClicks"])
        clicks = [ns(r["TsTo"])]
        for j in range(1, n):
            v = ns(r.get(f"ICI{j}"))
            if v <= 0:
                break
            clicks.append(clicks[-1]+v)
        ok = len(clicks) == n and ("Focal" not in r or r["Focal"] == str(float(f)))
        g = tuple(b-a for a, b in zip(clicks, clicks[1:]))
        m = Mark(line, tag, clicks[0], f, r["REC"], g, clicks, ok)
        marks.append(m)
        if ok and f and n >= 4:
            credit[tag[:3], n].append(m)
    for night in credit.values():
        for a, b in combinations(night, 2):
            if a.tag != b.tag and max(abs(t-u) for t, u in zip(a.gaps, b.gaps)) <= TOL:
                bad.update([a.line, b.line])
    return marks, bad


def rebuild(root, views, pools):
    source, double = load(root, views, "S01/sperm-whale-dialogues.csv")
    stream, veto = load(root, views, "retag.csv")
    sessions = defaultdict(list)
    for m in stream:
        if m.tag not in views:
            continue
        corresponding = [p for p in source if m.tag == p.tag and abs(m.time-p.time) <= 100_000]
        if not m.valid or (m.focal and any(p.line in double for p in corresponding)):
            veto.add(m.line)
        rec = m.rec
        if rec == "sw061b00":
            rec, = {p.rec for p in corresponding}
        sessions[m.tag, rec].append(m)

    for tag in views:
        year = "14" if tag in EARLY[:3] else "15" if tag in EARLY[3:]+LATE[:3] else "16"
        suffix = "13" if tag in LATE[-2:] else "10"
        sensor = read(root, f"S06/sw{year}_{tag}prh{suffix}.mat")
        rate = int(2*sensor["fs"].item())
        z = np.hstack([sensor["p"], sensor["pitch"]])
        if tag in END:
            z = z[:END[tag]*rate//2]
        for (key, _), seq in sessions.items():
            if key != tag:
                continue
            # Work backwards from a new wearer onset to the preceding wearer.
            seq.sort(key=lambda c: (c.time, c.line))
            ix = [i for i, m in enumerate(seq) if m.focal]
            for i, j in zip(ix, ix[1:]):
                if j == i+1:
                    continue
                p, a, b = seq[i], seq[i+1], seq[j]
                if len(a.gaps) < 2 or min(a.gaps[:2]) < 15_000_000:
                    continue
                t = a.clicks[2]
                if t-p.time > 20*BILLION or not 100_000_000 < b.time-t <= 6*BILLION:
                    continue
                hist = [c for c in seq if t-20*BILLION <= c.time <= t]
                if any(m.line in veto for m in hist+[b]):
                    continue
                if sum(c.time == p.time for c in seq) != 1 or seq[i+2].time <= t:
                    continue
                if any(c.clicks[-1] >= t-100_000_000 for c in seq[:i+1] if c.focal):
                    continue
                if a.time-p.time <= BILLION and len(p.gaps) >= 2 and all(
                        abs(x-y) <= TOL for x, y in zip(p.gaps[:2], a.gaps)):
                    continue
                if any(abs(x-y) <= TOL for m, test in ((a, a.clicks[:3]), (b, [b.time]))
                       for c in seq if c != m for x in c.clicks for y in test):
                    continue
                l, k, h = (s*rate//(2*BILLION) for s in (t-2*BILLION, t, b.time))
                if l < 0 or h >= len(z) or not np.isfinite(z[l:h+1]).all():
                    continue
                past = [m for m in hist if m.focal]
                interval = p.time-past[-2].time if len(past) > 1 else 0
                x = [(t-p.time)/BILLION, (t-max(m.clicks[-1] for m in past))/BILLION,
                     interval/BILLION, int(len(past) == 1), len(p.clicks),
                     (p.clicks[-1]-p.time)/BILLION, len(past), len(hist)-len(past),
                     *(g/BILLION for g in a.gaps[:2]), *z[k], *(z[k]-z[l])]
                estimates = [lookup(a.gaps, pool) for pool in pools]
                end = (a.clicks[min(9, len(a.gaps))]-t)/BILLION
                yield (tag, p.line, a.line, b.line), (x, (b.time-t)/BILLION, end, estimates)


def verify(data, listed, views):
    keys = list(data)
    tags = np.array([k[0] for k in keys])
    features, delays, actual, lookup_times = map(np.asarray, zip(*data.values()))
    offsets = np.column_stack([np.zeros(len(keys)), lookup_times])
    ridge = np.eye(features.shape[1])
    daily = {}
    worst = 0
    for tag in views:
        train = np.isin(tags, EARLY) & (tags != tag)
        test = np.flatnonzero(tags == tag)
        if not len(test):
            continue
        s = features[train].std(axis=0)
        z = (features-features[train].mean(axis=0))/np.where(s > 1e-12, s, 1.)
        y = delays[:, None]-offsets
        # Center targets, augment by synthetic rows, solve by SVD.
        intercept = y[train].mean(axis=0)
        design = np.vstack([z[train], ridge*np.sqrt(train.sum()/10)])
        labels = np.vstack([y[train]-intercept, np.zeros((len(ridge), 4))])
        slopes = np.linalg.lstsq(design, labels, rcond=None)[0]
        raw = intercept+z[test]@slopes+offsets[test]
        preds = np.clip(raw, .1, 6.)
        losses = abs(preds-delays[test, None])
        remaining = features[test, 2]-features[test, 0]
        cycle = np.where(features[test, 3], median(delays[train]), remaining)
        adjusted = np.column_stack([cycle, cycle+raw[:, 1]-raw[:, 0]]).clip(.1, 6.)
        daily[tag] = np.hstack([losses, abs(adjusted-delays[test, None])]).mean(axis=0)*1000
        values = np.column_stack([delays[test], preds, losses[:, 0]-losses[:, 1],
                                  actual[test], lookup_times[test]])*1000
        errors = abs(values-np.array([listed[keys[i]] for i in test]))
        worst = max(worst, errors.max())
        np.testing.assert_allclose(errors, 0, atol=.000001)
    print("Verified", len(keys), "returns. Largest difference (ms)", f"{worst:.10f}")
    for name, group in (("dev", EARLY), ("spent", LATE), ("EC2", ["103a"])):
        rows = [daily[t] for t in group if t in daily]
        if rows:
            print(name, "B MAE history EC1 EC2 Pacific cycle cycle+EC1 (ms)",
                  np.round(np.mean(rows, axis=0), 5))


def pulse(row):
    # T-403 sample grids. Pulse spacing is stored in ms.
    rate = 125 if row["Tag"][2:] in ("115b", "133b", "134a") else 120
    times = []
    for j in range(1, min(40, int(row["nClicks"]))+1):
        value = Fraction(row[f"IPI{j}"] or "0")
        if value > 0 and value != 65535:
            exact = Fraction(round(rate*value), rate)
            if abs(exact-value) > Fraction(1, 100000):
                raise ValueError("Off sample grid")
            times.append(exact)
    return median(times) if len(times) >= 3 else None


def audit(root, views, listed, data):
    """Only after checking the scores. No source check enters a forecast."""
    raw = read(root, "retag.csv")
    marks, bad = load(root, views, "retag.csv")
    by_line = {m.line: m for m in marks}
    original, _ = load(root, views, "S01/sperm-whale-dialogues.csv")
    by_tag = defaultdict(list)
    for mark in original:
        by_tag[mark.tag].append(mark)
    catalog = {}
    for r in read(root, "S01/DominicaCodas.csv"):
        day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        catalog[r["codaNUM2018"]] = day, r["Clan"]

    def labeled(tag, rows):
        year = 2014 if tag in EARLY[:3] else 2015 if tag in EARLY[3:]+LATE[:3] else 2016
        day = date(year, 1, 1) + timedelta(days=int(tag[:3])-1)
        expected = day, "EC2" if tag == "103a" else "EC1"
        return all(catalog.get(raw[i-2]["codaNUM2018"]) == expected for i in rows)

    def agrees(m):
        matches = [o for o in by_tag[m.tag] if abs(o.time-m.time) <= 100_000]
        if len(matches) == 1:
            other = matches[0]
            if (other.valid and m.focal == other.focal and len(m.gaps) == len(other.gaps)
                    and all(abs(a-b) <= TOL for a, b in zip(m.gaps, other.gaps))):
                return True
        print("Release difference", m.tag, "S19A row, clicks", m.line, len(m.clicks),
              "S01 rows, clicks", [(o.line, len(o.clicks)) for o in matches])
        return False

    used = sorted({line for key in listed for line in key[1:]})
    agreement = {line: agrees(by_line[line]) for line in used}

    def peer(c, q):
        return (len(c.gaps) >= 3 and q.valid and q.tag != c.tag and q.tag[:3] == c.tag[:3]
                and len(q.gaps) == len(c.gaps)
                and max(abs(a-b) for a, b in zip(c.gaps, q.gaps)) <= TOL)

    for split in (EARLY, LATE, ["103a"]):
        outcome, scores, kept = Counter(), defaultdict(list), defaultdict(list)
        checks = {key: defaultdict(list) for key in ("catalogue", "both B >=4", "releases agree")}
        for (tag, prev, cue, target), values in listed.items():
            if tag not in split:
                continue
            scores[tag].append(values[5])
            p, a, b = [by_line[i] for i in (prev, cue, target)]
            wait, hist, local, _, _, saved, actual, *estimates = values
            err = [abs(actual-e) for e in estimates] + [abs(wait-hist), abs(wait-local), saved]
            if labeled(tag, (prev, cue, target)):
                checks["catalogue"][tag].append(err)
            else:
                print("Catalogue exclusion", tag, prev, cue, target, "cue clicks", len(a.clicks),
                      "cue label", labeled(tag, [cue]), "saved (ms)", round(saved, 5))
            if min(len(p.clicks), len(b.clicks)) >= 4:
                checks["both B >=4"][tag].append(err)
            if agreement[prev] and agreement[cue] and agreement[target]:
                checks["releases agree"][tag].append(err)
            ip, ia, ib = [pulse(raw[i-2]) for i in (prev, cue, target)]
            if None in (ip, ia, ib):
                reason = "missing"
            elif abs(ip-ib) > Fraction(1, 10):
                reason = "B differs"
            elif min(abs(ip-ia), abs(ia-ib)) <= Fraction(1, 10):
                reason = "A near B"
            else:
                reason = "separated"
                kept[tag].append(values[5])
            outcome[reason] += 1
            links = [q for q in marks if q.focal and peer(a, q)]
            if len(links) == 1 and links[0].line not in bad:
                link = links[0]
                anchors = [[q.line for q in marks if q.tag == link.tag and q.rec == link.rec
                            and not q.focal and peer(c, q)
                            and abs((q.time-link.time)-(c.time-a.time)) <= BILLION//10]
                           for c in (p, b)]
                print("Cross-check", tag, prev, cue, target, link.tag, anchors[0],
                      link.line, anchors[1], reason)
                x = data[tag, prev, cue, target][0]
                print("  B prior period, elapsed, cycle wait (unclipped, ms)",
                      np.round(np.array([x[2], x[0], x[2]-x[0]])*1000, 4)
                      if not x[3] else "no period")
        if not scores:
            continue
        daily = {t: mean(xs) for t, xs in scores.items()}
        print("Pulse check", split[0], dict(outcome), "days", len(kept),
              "saving (ms)", round(mean(map(mean, kept.values())), 5) if kept else "NA")
        for label, group in checks.items():
            daily_errors = [np.mean(items, axis=0) for items in group.values()]
            print(label, split[0], sum(map(len, group.values())), "days", len(group),
                  "A EC1 EC2 Pacific, B history EC1, saved (ms)",
                  np.mean(daily_errors, axis=0).round(5) if group else "NA")
            print("  n and saving (ms) by tag",
                  {t: (len(group[t]), round(float(v[-1]), 5)) for t, v in zip(group, daily_errors)})
        if len(daily) > 1:
            omit = [mean(v for t, v in daily.items() if t != key) for key in daily]
            print("Fixed omission savings (ms)", round(min(omit), 5), round(max(omit), 5))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("listing", type=Path)
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()
    views = EARLY + (LATE+["103a"] if args.replay else [])
    records = [line.split() for line in args.listing.read_text(encoding="utf-8-sig").splitlines()
               if line.startswith("case ")]
    listed = {(r[1], *map(int, r[2:5])): list(map(float, r[5:15])) for r in records}
    data = dict(rebuild(args.root, views, dictionaries(args.root)))
    if len(records) != len(listed) or set(listed) != set(data):
        raise ValueError(f"Disagreement in return rows {set(listed) ^ set(data)}")
    verify(data, listed, views)
    audit(args.root, views, listed, data)
