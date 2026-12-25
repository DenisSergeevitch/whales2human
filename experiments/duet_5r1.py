"""T-785 follow-up. Verify 5R1 callers across years, with names allowed to be absent."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import combinations, permutations, product
from math import ceil, dist
from pathlib import Path
from runpy import run_path
from statistics import fmean, median

import numpy as np
from scipy.stats import rankdata

# Reuse the frozen filters, distances and T-166 reciprocal clock check.
duet = run_path(str(Path(__file__).with_name("duet.py")))
remote = run_path(str(Path(__file__).with_name("remote_voice.py")))
S, MS = duet["S"], duet["MS"]
HASH = {"codamd.csv": remote["HASH"]["codamd.csv"],
        "clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}


def rows(root, filename):
    if filename in HASH:
        path = root/filename
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != HASH[filename]:
                raise ValueError(filename)
    else:
        path = duet["checked"](root, filename)
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def vector(g):
    shape, duration = duet["features"](g)
    return np.array(shape+duration)


def distances(a, b):
    return dist(a[:-1], b[:-1]), float(abs(a[-1]-b[-1]))


def enroll(marks, sections, details=False, omit=None):
    by_id = defaultdict(lambda: defaultdict(list))
    paired = set()
    for (day, unit, rec), groups in sections.items():
        if day.year > 2010 or day == omit:
            continue
        if len(groups) > 1:
            paired.update(groups)
        for who, keys in groups.items():
            by_id[unit, who][day].extend(keys)
    lib, calibration = defaultdict(dict), []
    for (unit, who), days in sorted(by_id.items()):
        if sum(map(len, days.values())) < 3:
            if details:
                print("too few historical calls", unit, who)
            continue
        x = np.array([np.mean([vector(marks[k][-1]) for k in keys], axis=0) for keys in days.values()])
        lib[unit][who] = x.mean(axis=0)
        if len(x) > 1:
            for j, a in enumerate(x):
                calibration.append(distances(a, np.delete(x, j, axis=0).mean(axis=0)))
        if details:
            print("enroll", unit, who, {d.isoformat(): ids for d, ids in sorted(days.items())})
    cutoff = np.sort(calibration, axis=0)[ceil(.75*len(calibration))-1]
    if omit is None:
        print("library", {k: len(v) for k, v in lib.items()},
              "calibration days", len(calibration), "radii", cutoff)
    return lib, cutoff, paired


def tags(root, paired):
    meta = duet["grouped"](rows(root, "codamd.csv"), lambda r: r["codanum"])
    data = dict(enumerate(rows(root, "retag.csv"), 2))
    streams, bad = duet["read_tags"](root)
    clean, labels, all_calls = {}, {}, defaultdict(list)
    flow, incoming = Counter(), set()
    release = {**duet["RELEASE"], "106b": 32175}
    for tag, calls in streams.items():
        valid = []
        year, = {int(data[c.row]["Date"][-4:]) for c in calls}
        day = date(year, 1, 1)+timedelta(days=int(tag[:3])-1)
        identities = {(c.who, data[c.row]["Unit"]) for c in calls if c.focal}
        for c in calls:
            r = data[c.row]
            matches = meta[r["codaNUM2018"]]
            m = matches[0] if len(matches) == 1 else {}
            name = r["Name"] if (m.get("focal") == "True" and m["whale"] == r["Name"]
                                 and c.who not in ("", "0", "9999")) else ""
            if c.valid and len(c.gaps) >= 3:
                all_calls[day].append(remote["Call"](c.row, tag, c.start, c.gaps, name, c.focal, None, None))
            if r["guy_coda_type"] != "5R1":
                continue
            if not c.focal:
                if r["Focal"] == "0.0" and any(w in paired for w, _ in identities):
                    incoming.add(day)
                continue
            if len(identities) != 1 or len(c.gaps) != 4 or not c.valid:
                flow["invalid"] += 1
            elif c.row in bad:
                flow["disputed"] += 1
            elif release.get(tag) and c.times[-1] >= (release[tag]-30)*S:
                flow["release"] += 1
            elif not name or m["codatype"] != "5R1" or abs(duet["ns"](m["Duration"])-sum(c.gaps)) > MS:
                flow["catalogue"] += 1
            else:
                valid.append(c)
        if len(valid) >= 3:
            (who, unit), = identities
            labels[tag] = day, unit, who
            clean[tag] = valid
            flow["eligible"] += len(valid)
        else:
            flow["short"] += len(valid)
    print("tag focal fives", sum(flow.values()), dict(flow), "eligible", {t: len(v) for t, v in clean.items()})
    print("dates with old paired wearer and incoming 5R1 before screening", len(incoming))
    return clean, labels, data, all_calls


def choose(ds, radius=float("inf")):
    order = sorted((d, name) for name, d in ds.items())
    if not order or order[0][0] > radius or (len(order) > 1 and order[1][0]-order[0][0] <= 1e-12):
        return "unknown"
    return order[0][1]


def decisions(x, refs, mode):
    return {w: distances(x, y)[mode] for w, y in refs.items()}


def evaluate(probes, radius):
    known, absent, withheld = [], [], []
    for true, ds in probes:
        answer = choose(ds, radius)
        if true in ds:
            known.append(answer == true)
            withheld.append(choose({k: d for k, d in ds.items() if k != true}, radius) != "unknown")
        else:
            absent.append(answer == "unknown")
    balance = (fmean(known)+fmean(absent))/2 if known and absent else None
    return sum(known), sum(absent), sum(withheld), balance


def transfer(clean, labels, lib, cutoff, details):
    by_day = duet["grouped"]([t for t in clean if len(lib.get(labels[t][1], {})) >= 2],
                             lambda t: labels[t][0])
    selected = [min(by_day[d], key=lambda t: (-len(clean[t]), t)) for d in sorted(by_day)]
    for mode, radius in enumerate(cutoff):
        probes = []
        for t in selected:
            day, unit, who = labels[t]
            xs = [vector(c.gaps) for c in clean[t]]
            refs = lib[unit]
            ds = decisions(np.mean(xs, axis=0), refs, mode)
            probes.append((who, ds))
            answers = [choose(decisions(x, refs, mode), radius) for x in xs]
            print("test", mode, day, t, who, "nearest", choose(ds), "accepted", choose(ds, radius),
                  "without true", choose({k: d for k, d in ds.items() if k != who}, radius),
                  "distances", ds, "single calls", dict(Counter(answers)))
            if details:
                print("calls", t, *zip([c.row for c in clean[t]], answers))
        actual = evaluate(probes, radius)
        known = [w in ds for w, ds in probes]
        print("known, absent", sum(known), len(probes)-sum(known),
              "correct, rejected, false after removal, balanced", actual)
        print("omit date", [(t, evaluate(probes[:i]+probes[i+1:], radius)) for i, t in enumerate(selected)])
        votes = defaultdict(list)
        for w, ds in probes:
            if w in ds:
                votes[w].append(choose(ds, radius) == w)
        print("returning ID mean", fmean(map(fmean, votes.values())))
        cuts = {0.0} | {d for _, ds in probes for d in ds.values()}
        options = {evaluate(probes, k) for k in cuts}
        print("attainable (known hits, strangers rejected, false after removal)",
              sorted(o[:3] for o in options))

        # Only permute units that actually supply candidates.
        rosters = sorted({tuple(ds) for w, ds in probes})
        scores = []
        for order in product(*(permutations(r) for r in rosters)):
            rename = {a: b for r, s in zip(rosters, order) for a, b in zip(r, s)}
            shuffled = [(w, {rename[k]: d for k, d in ds.items()}) for w, ds in probes]
            scores.append(evaluate(shuffled, radius)[3])
        print("permutations >= balanced", sum(s >= actual[3] for s in scores), "/", len(scores))
    return selected


def sensitivity(selected, clean, labels, lib, cutoff, marks, sections):
    dates = {day for day, unit, rec in sections}
    deletions = {d: enroll(marks, sections, omit=d)[:2] for d in sorted(dates)}
    for t in selected:
        day, unit, who = labels[t]
        recs = duet["grouped"](clean[t], lambda c: c.rec)
        equal = np.mean([np.mean([vector(c.gaps) for c in cs], axis=0) for cs in recs.values()], axis=0)
        x = np.mean([vector(c.gaps) for c in clean[t]], axis=0)
        answers = {}
        full = choose(decisions(x, lib[unit], 0), cutoff[0])
        for d, (refs, radii) in deletions.items():
            if len(refs[unit]) < 2 or (who in lib[unit] and who not in refs[unit]):
                answers[d] = "no support"
            else:
                answers[d] = choose(decisions(x, refs[unit], 0), radii[0])
        print("omit historical day", t, dict(Counter(answers.values())),
              "changed", {d.isoformat(): a for d, a in answers.items() if a != full}, "equal REC", len(recs),
              choose(decisions(equal, lib[unit], 0), cutoff[0]))


def box(pairs, tolerance, refs, radius):
    # Each coordinate of mean log gaps ranges between its two endpoint means.
    # Centering is linear. Squared distance is convex, and the difference
    # between two squared distances is affine, so checking 16 corners suffices.
    gaps = np.array([a.gaps for a, _ in pairs])
    if tolerance is None:
        widths = np.max(abs(gaps-np.array([b.gaps for _, b in pairs])), axis=1)[:, None]
        label = "observed per call"
    else:
        widths = tolerance
        label = str(tolerance/MS)+" ms"
    corners, margins, nearest = [], [], []
    for signs in product((-1, 1), repeat=4):
        x = np.log((gaps+widths*np.array(signs))/S).mean(axis=0)
        ds = decisions(np.r_[x-x.mean(), 0.0], refs, 0)
        corners.append(choose(ds, radius))
        a, b = sorted(ds.values())[:2]
        nearest.append(a)
        margins.append(b*b-a*a)
    print("box", label, "corner labels", dict(Counter(corners)), "max nearest", max(nearest),
          "min squared margin", min(margins))


def receivers(selected, clean, labels, lib, cutoff, all_calls, details):
    for t in selected:
        day, unit, who = labels[t]
        ids = {c.row for c in clean[t]}
        _, matches = remote["pairs"](all_calls[day], Counter())
        links = [(f, c, tight) for c, f, tight in matches if f.row in ids]
        print("views", t, len(links), "/", len(ids), "tight", sum(z for f, c, z in links))
        if details:
            print("links", t, *[(f.row, c.row, z) for f, c, z in links])
        for strict in (False, True):
            subset = [(f, c) for f, c, tight in links if tight or not strict]
            if len(subset) >= 3:
                box(subset, MS//5 if strict else 2*MS, lib[unit], cutoff[0])
                box(subset, None, lib[unit], cutoff[0])
                for view in (0, 1):
                    x = np.mean([vector(pair[view].gaps) for pair in subset], axis=0)
                    ds = decisions(x, lib[unit], 0)
                    print("strict", strict, "view", view, t, who, choose(ds), choose(ds, cutoff[0]), ds)


def field_checks(selected, clean, labels, marks, sections, lib, cutoff):
    # Nominal systems by season in the S24G supplement. No serial numbers.
    systems = {2005: "Fostex", 2007: "H4", 2008: "LOGGER", 2009: "H4", 2010: "LOGGER"}
    samples = defaultdict(lambda: defaultdict(list))
    for (d, unit, rec), groups in sections.items():
        for w, keys in groups.items():
            samples[unit, w, systems[d.year]][d].extend(vector(marks[k][-1]) for k in keys)
    for t in selected:
        d, unit, w = labels[t]
        xs = [vector(c.gaps) for c in clean[t]]
        samples[unit, w, "tag"][d].extend(xs)
        if unit == "F":
            pooled = {**lib["F"], **lib["U"]}
            # Intersection with Beslin (2018), Table C.1. Season, not encounter.
            seen = {k: pooled[k] for k in ("5560", "5562", "6058")}
            for roster, refs in (("pooled", pooled), ("season", seen)):
                for mode, radius in enumerate(cutoff):
                    ds = decisions(np.mean(xs, axis=0), refs, mode)
                    print(roster, "FU", t, mode, "nearest", choose(ds), "accepted", choose(ds, radius),
                          "without true", choose({k: v for k, v in ds.items() if k != w}, radius),
                          "distances", ds)
    means = defaultdict(dict)
    for (unit, w, system), days in samples.items():
        if sum(map(len, days.values())) >= 3:
            means[unit, w][system] = np.mean([np.mean(x, axis=0) for x in days.values()], axis=0)
    for (u, a), (v, b) in combinations(sorted(means), 2):
        x, y = means[u, a], means[v, b]
        common = sorted(x.keys() & y.keys())
        if u == v and "tag" in common and len(common) >= 3:
            for i, j in combinations(common, 2):
                # Cost of swapping the names minus cost of keeping them.
                margin = 2*(x[i]-y[i])*(x[j]-y[j])
                print("system pair", u, a, b, i, j, "spacing, duration", sum(margin[:-1]), margin[-1])


def channels(root, clean, labels, data):
    spectra = defaultdict(dict)
    for r in rows(root, "clickspec.csv"):
        key, i = r.pop("codanum"), int(r.pop("clicknum"))
        v = np.array([float(x) for hz, x in r.items() if 1000 <= float(hz) < 10000])
        if i in spectra[key]:
            raise ValueError((key, i))
        if np.isfinite(v).all() and min(v) > 0:
            spectra[key][i] = np.log(v)-np.log(v).mean()
    profiles = {}
    for t, cs in clean.items():
        sample = []
        for c in cs:
            r = data[c.row]
            clicks = spectra[r["codaNUM2018"]]
            pulse = [float(r[f"IPI{i}"] or 0) for i in range(1, 6)]
            if all(0 < x < 65535 for x in pulse) and set(clicks) == set(range(1, 6)):
                sample.append((vector(c.gaps)[:-1], [median(pulse)], np.mean(list(clicks.values()), axis=0)))
        if len(sample) >= 3:
            profiles[t] = [np.mean(xs, axis=0) for xs in zip(*sample)]
        print("three channels", t, len(sample), "/", len(cs))
    prior = {}
    for d, group in sorted(duet["grouped"](profiles, lambda t: labels[t][0]).items()):
        for t in group:
            w = labels[t][2]
            if w not in prior or len(prior) < 2:
                continue
            candidates = sorted(prior)
            ds = np.array([[dist(x, y) for x, y in zip(profiles[t], profiles[prior[v]])]
                           for v in candidates])
            ranks = rankdata(ds, axis=0)
            winners = [choose(dict(zip(candidates, x))) for x in (*ds.T, ranks.sum(axis=1))]
            print("tag-only", d, t, w, "reference", prior[w], "candidates", len(prior),
                  "spacing, pulse, spectrum, combined", *winners, "true ranks", ranks[candidates.index(w)])
        for t in group:
            prior[labels[t][2]] = t


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    marks = duet["historical"](args.root)
    sections, flow = duet["historical_sections"](marks, "5R1", 2*MS)
    print("historical", dict(flow))
    library, radii, paired = enroll(marks, sections, args.details)
    sample, credits, table, calls = tags(args.root, paired)
    chosen = transfer(sample, credits, library, radii, args.details)
    sensitivity(chosen, sample, credits, library, radii, marks, sections)
    receivers(chosen, sample, credits, library, radii, calls, args.details)
    field_checks(chosen, sample, credits, marks, sections, library, radii)
    channels(args.root, sample, credits, table)
