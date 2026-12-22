"""T-392. Independent recount and alternative fit against a score.py --rows log."""

import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
from itertools import accumulate, groupby, pairwise
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.optimize import root
from scipy.special import expit

DEV = "106a 114b 119b 061b 078a 085a 090b".split()
LATER = "091a 097a 100a 115b 133b 134a".split()
RELEASE = dict(zip(DEV, [30655, 23390, 31620, 26830, 35600, 34260, 32485]))
D = Decimal
WAIT = D(".4")
TOL = D(".002")
Call = namedtuple("Call", "id tag rec role t gaps clicks")
Event = namedtuple("Event", "p a b cut prior ext y own both hist")


def check_file(folder, name, sha):
    f = folder / name
    if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Bad digest for {name}")
    return f


def read(f):
    def seconds(s):
        return D(s).quantize(D("0.0000001"))

    result = {}
    with f.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            rec, role = row["REC"], int(row["Whale"])
            t = seconds(row["TsTo"])
            gaps = [seconds(row.get(f"ICI{k}") or "0") for k in range(1, int(row["nClicks"]))]
            if row.get("Focal") == "" or min(gaps, default=1) <= 0:
                assert "Focal" in row and rec[2:6] != "103a"
                continue
            result[i] = Call(i, rec[2:6], rec, role, t, gaps, list(accumulate([t, *gaps])))
    return result


def recount(table, flags, log):
    """Use one-based spreadsheet locators, block endpoints included."""
    reported = {int(r[1]): r for r in log["flag"] if r[1] != "|"}
    begin = [2] + [b.id for a, b in pairwise(table.values())
                   if a.tag != b.tag or b.t-a.t >= 12] + [len(table)+2]
    book = defaultdict(list)
    for a in table.values():
        book[a.tag].append(a)
    totals, dates = Counter(), defaultdict(Counter)
    for lo, stop in pairwise(begin):
        last = stop-1
        if table[last].t == table[lo].t:
            continue
        paired = set()
        i = lo
        while i < last:
            if table[i+1].t - table[i].t < 2:
                paired.update((i, i+1))
                i += 2
            else:
                i += 1
        for i in range(lo, stop):
            if i not in flags and any(k in flags for k in range(max(lo, i-4), min(last, i+4))):
                continue
            a = table[i]
            first = next((table[j] for j in range(i+1, min(last, i+5))
                          if (i in paired) != (j in paired)), None)
            kind = ("end" if i == last else "none") if not first else (
                "same" if first.role == a.role else "other")
            totals[i in flags, kind] += 1
            if i not in flags:
                continue
            short = [b for b in book[a.tag] if b.role == a.role and len(b.gaps)+1 == len(a.gaps)]
            past = any(0 < a.t-b.t <= 10 for b in short)
            future = any(0 < b.t-a.t <= 10 for b in short)
            gap = any(b.t < a.t and a.t-b.clicks[-1] <= 10 for b in short)
            row = reported[i]
            assert row[3] == (("P"*past + "F"*future) or "-")
            assert row[7:9] == [kind, str(first.id) if first else "-"]
            after = kind == "other" and first.t > a.clicks[-1]
            wearer = after and first.role == 1
            if wearer and past:
                print("possible wearer change", i, first.id, a.tag, "after", first.t-a.t)
            dates[a.tag].update(dict(flags=1, no_past=int(not past), no_gap=int(not gap),
                                     change=int(kind != "none"), other_after=int(after),
                                     wearer=int(wearer), with_past=int(wearer and past)))
            if kind == "other" and not after:
                clash = min(abs(first.t-t) for t in a.clicks)
                print("early", i, first.id, "ms from final, nearest", (first.t-a.clicks[-1])*1000,
                      clash*1000)
    print("recount", dict(totals), "outside comparison", flags - reported.keys())
    assert totals[True, "none"] == 57 and sum(c["flags"] for c in dates.values()) == 150
    assert totals[False, "none"] == 1461 and sum(totals.values()) == 3135
    for tag in DEV + LATER:
        print("selected", tag, dict(dates[tag]))
    for tags in [list(book), DEV + LATER, [t for t in DEV+LATER if t != "061b"]]:
        print("views", len(tags), dict(sum((dates[t] for t in tags), Counter())))

def movement(folder, tag):
    files = []
    for manifest in ["inputs.sha256", "recipient-pace.sha256"]:
        for line in (Path(__file__).resolve().parents[1] / manifest).read_text().splitlines():
            if f"_{tag}prh" in line:
                sha, name = line.split()
                files.append(check_file(folder, name, sha))
    f, = files
    s = loadmat(f, squeeze_me=True, variable_names=["A", "fs", "p", "pitch"])
    hz = D(str(s["fs"]))
    end = min(len(s["p"]), int((RELEASE.get(tag, 999999)-30)*hz))

    def at(t):
        lo, hi = int((t-6)*hz), int((t-1)*hz)
        width = int(hz/2)
        if lo < width or hi >= end:
            return []
        idx = slice(lo-width+1, hi+1)
        if any(not np.isfinite(s[k][idx]).all() for k in ("A", "p", "pitch")):
            return []
        vals = []
        for field in ("pitch", "p"):
            v = s[field]
            now = median(map(float, v[hi-width+1:hi+1]))
            vals.extend([now, now - median(map(float, v[lo-width+1:lo+1]))])
        steps = [math.dist(u, v)**2 for u, v in pairwise(s["A"][lo:hi+1])]
        return [*vals, math.log(max(1e-8, math.sqrt(math.fsum(steps)/len(steps))))]

    return at


def rebuild(data, tag, motion, keep, withheld):
    """Truncate the observations to what has arrived at each of the two decisions."""
    all_calls = data.values()
    focal = [x for x in all_calls if x.role == 1 and x.tag[:3] == tag[:3]]
    disputed = {a.id for a in focal if a.tag == tag and any(
        b.tag != tag and len(b.gaps) == len(a.gaps)
        and max([abs(u-v) for u, v in zip(a.gaps, b.gaps)] or [0]) <= TOL for b in focal)}
    ordered = sorted((x for x in all_calls if x.tag == tag), key=lambda x: (x.rec, x.t))
    result = []
    early = Counter()
    for _, recording in groupby(ordered, key=lambda x: x.rec):
        calls = list(recording)
        free = D(-1)
        for a in calls:
            if a.role == 1 or a.t < free:
                continue
            h = [x for x in calls if 0 < a.t-x.t <= 10]
            refs, bs = ([x for x in h if x.role == r] for r in (a.role, 1))
            if not refs or not bs or a.t-refs[-1].t < 2:
                continue
            p = refs[-1]
            ref = [v for v in p.clicks if v < a.t]
            n = len(ref)
            if n < 3 or ref[-1]+WAIT > a.t:
                continue
            landmark = next((v for i, v in enumerate(a.clicks, 1) if i == n), None)
            if landmark is None or landmark > a.t + D("1.35"):
                continue
            cut = landmark + WAIT
            visible = [v for v in a.clicks if v <= cut]
            rivals = [x for x in calls if x.id != a.id and x.t <= cut]
            starts = [x.t for x in rivals if x.role == 1 and x.t >= a.t]
            if starts:
                early["by_n" if min(starts) <= landmark else "wait"] += 1
                continue
            if any(x.t >= a.t and x.role == a.role for x in rivals):
                continue
            if any(abs(v-u) <= TOL for x in rivals for u in x.clicks
                   if a.t-TOL <= u <= cut for v in visible):
                continue
            sensors = motion(a.t)
            if not sensors:
                continue
            prior = int(any(0 <= x.t-p.t < 2 for x in bs))
            ext = int(len(visible) > n)
            gap = bs[-1].t-bs[-2].t if len(bs) > 1 else 10
            own = [prior, len(bs) == 1, gap, len(bs), a.t-bs[-1].t, landmark-a.t, *sensors]
            both = own + [landmark-a.t-ref[-1]+p.t, n, visible[1]-a.t, landmark-visible[n-2],
                          len(refs), a.t-p.t, len(h)-len(bs)]
            # Open the suffix only for locking, source veto and outcome.
            b = min((x for x in calls if x.role == 1 and cut < x.t <= a.t+10),
                    key=lambda x: x.t, default=None)
            free = b.t if b else a.t+10
            if b is None or disputed.intersection(x.id for x in [*bs, b]):
                row = withheld.pop((tag, a.id))
                assert row[2:7] == [str(p.id), str(a.id), str(b.id) if b else "-", str(ext),
                                     "disputed" if b else "unknown"]
                continue
            y = int(prior != (b.t-a.t < 2))
            r = keep[tag, a.id]
            assert [int(r[j]) for j in (2, 4, 7, 8, 9)] == [p.id, b.id, prior, ext, y]
            assert (D(r[5]), D(r[6])) == (cut, b.t-a.t)
            result.append(Event(p, a, b, cut, prior, ext, y, own, both, bs))
    print("early B", tag, early["by_n"], early["wait"])
    return sorted(result, key=lambda e: e.a.t)


def fit(train, test, field, target):
    """Solve the penalized score equations independently, with reordered columns."""
    x = np.array([getattr(e, field) for e in train + test], dtype=float)
    y = np.array([getattr(e, target) for e in train])
    center, sd = x[:len(y)].mean(0), x[:len(y)].std(0)
    sd[sd <= 1e-10] = np.inf
    z = np.column_stack(((x-center)/sd, np.ones(len(x))))
    design = z[:len(y)]

    def gradient(w):
        return design.T @ (expit(design @ w)-y) + np.append(w[:-1], 0.)

    sol = root(gradient, np.zeros(z.shape[1]), method="lm", options={"ftol": 1e-13})
    assert sol.success and max(abs(gradient(sol.x))) < 1e-7
    return z[len(y):] @ sol.x


def loss(y, logit):
    return np.logaddexp(0., (1-2*y)*logit)


def predict(days, train_tags, tests, keep=None):
    out = {}
    for tag in tests:
        test = days[tag]
        if not test:
            continue
        train = [e for k in train_tags if k != tag for e in days[k]]
        y = np.array([e.y for e in test])
        cue = np.array([e.ext for e in test])
        own = fit(train, test, "own", "y")
        base = fit(train, test, "both", "y")
        q = expit(fit(train, test, "both", "ext"))
        updated = base + np.log(1.56)*(cue-q)
        gain = loss(y, base) - loss(y, updated)
        slope = (y-expit(base))*(cue-q)
        out[tag] = (base, q, cue, y, gain, slope)
        if keep is not None:
            prob = np.array([expit(own), expit(base), q, expit(updated), gain]).T
            saved = np.array([keep.pop((tag, e.a.id))[10:15] for e in test], dtype=float)
            diff = abs(prob-saved).max()
            assert diff < 1e-7
            print("verified", tag, len(test), f"max error {diff:.2g}", "gain", gain.mean())
    combined = np.mean([[g.mean(), s.mean()] for *_, g, s in out.values()], axis=0)
    print("gain and origin slope", *combined)
    return out


def checks(days, pred, alt, flags):
    retag = defaultdict(list)
    for x in alt.values():
        retag[x.tag, x.role].append(x)

    def match(a, limit=D("Infinity"), same_rec=True):
        def seen(c):
            return [d for d, v in zip(c.gaps, c.clicks[1:]) if v <= limit]
        return sum(abs(x.t-a.t) <= D(".0001") and len(seen(x)) == len(seen(a)) and
                   all(abs(i-j) <= D(".0001") for i, j in zip(seen(x), seen(a)))
                   for x in retag[a.tag, a.role] if not same_rec or x.rec == a.rec) == 1

    rng = np.random.default_rng(392)
    rotated, no_cue = [], []
    check = defaultdict(list)
    for tag, (base, q, cue, y, gain, _) in pred.items():
        events = days[tag]
        groups = defaultdict(list)
        counts = Counter()
        for i, e in enumerate(events):
            groups[e.a.rec, e.a.role].append(i)
            n = sum(t < e.a.t for t in e.p.clicks)
            single = sum(t <= e.cut for t in e.a.clicks) == n+1
            similar = all(abs(d-g)*5 <= g for d, g in zip(e.a.gaps, e.p.gaps[:n-1]))
            counts["exactly_one"] += single
            counts["similar_single"] += single and similar
            if single and similar:
                print("one similar extension", e.p.id, e.a.id, e.b.id, "flip", e.y)
            counts["flag"] += e.a.id in flags
            counts["both"] += e.a.id in flags and e.ext
        print("overlap", tag, dict(counts))
        w = np.log(1.56)
        no_cue.append((loss(y, base)-loss(y, base-w*q)).mean())
        shifted = np.empty((999, len(cue)))
        for ids in groups.values():
            k = rng.integers(len(ids), size=(999, 1))
            shifted[:, ids] = cue[ids][(np.arange(len(ids))-k) % len(ids)]
        rotated.append((loss(y, base) - loss(y, base+w*(shifted-q))).mean(1))

        def agreed(e, by_rec, partial=True):
            limits = (e.a.t-D(".0000001"), e.cut) if partial else (D("Infinity"),)*2
            return (match(e.p, limits[0], by_rec) and match(e.a, limits[1], by_rec)
                    and all(match(x, same_rec=by_rec) for x in [*e.hist, e.b]))

        for key, include in {
            "all": [True]*len(y),
            "without_3514": [e.a.id != 3514 for e in events],
            "away_from_2": [abs(e.b.t-e.a.t-2) > D(".1") for e in events],
            "prefix_agreement": [agreed(e, True) for e in events],
            "tag_prefix": [agreed(e, False) for e in events],
            "tag_full": [agreed(e, False, False) for e in events],
        }.items():
            if any(include):
                check[key].append((sum(include), cue[include].sum(), gain[include].mean()))
    for key, triples in check.items():
        n, m, value = np.asarray(triples).T
        print(key, len(value), int(n.sum()), int(m.sum()), value.mean())
    actual = np.mean([g.mean() for *_, g, _ in pred.values()])
    null = np.mean(rotated, axis=0)
    print("gain with no cue", np.mean(no_cue), "actual minus no cue", actual-np.mean(no_cue))
    print("cue rotations >= gain", sum(null >= actual-1e-13), "/999 mean", null.mean())


def two_tags(days, table):
    """Seek one mirror of both A prefixes and the entire B return on a second tag."""
    for tag in DEV:
        others = [x for x in table.values() if x.tag[:3] == tag[:3] and x.tag != tag]
        if not others:
            continue

        def candidates(call, limit=None):
            n = len(call.gaps) if limit is None else sum(t <= limit for t in call.clicks[1:])
            return [x for x in others if (x.role == 1) == (limit is not None)
                    and (len(x.gaps) >= n if limit is not None else len(x.gaps) == n)
                    and n >= 2 and all(abs(x.gaps[j]-call.gaps[j]) <= TOL for j in range(n))]

        counts = Counter()
        for e in days[tag]:
            matches = defaultdict(list)
            for p in candidates(e.p, e.a.t-D(".0000001")):
                for a in candidates(e.a, e.cut):
                    if p.rec != a.rec or p.t >= a.t:
                        continue
                    for b in candidates(e.b):
                        if b.rec != p.rec or b.t <= a.t:
                            continue
                        for shift in range(-5, 6):
                            delta = [p.t-e.p.t, a.t-e.a.t, b.t-e.b.t+shift]
                            spread = max(delta)-min(delta)
                            if spread <= D(".01"):
                                matches[shift].append((p.id, a.id, b.id, spread*1000))
            counts.update(k for k, v in matches.items() if len(v) == 1)
            if matches[0]:
                print("reciprocal", tag, e.p.id, e.a.id, e.b.id, e.ext, e.y, matches[0])
        print("unique by offset", tag, len(days[tag]), "shifts -5 to 5",
              *(counts[j] for j in range(-5, 6)))


def main(folder, transcript):
    log = defaultdict(list)
    for line in transcript.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            parts = line.split()
            log[parts[0]].append(parts)
    primary = read(check_file(folder, "S01/sperm-whale-dialogues.csv",
                    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"))
    other = read(check_file(folder, "S14/dswp-2014-2016-retagged-maor-2025.csv",
                 "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    raw = check_file(folder, "S01/ornaments.p",
                     "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d").read_bytes()
    # Read each single-byte value by position, skipping the pair of batch markers.
    flags = {i+2 for i in range(len(primary)) if raw[7+2*i+2*(i//1000)] == 1}
    recount(primary, flags, log)
    keep = {(r[1], int(r[3])): r for r in log["trial"]}
    withheld = {(r[1], int(r[3])): r for r in log["withhold"]}
    assert len(keep) == len(log["trial"]) and len(withheld) == len(log["withhold"])
    days = {t: rebuild(other if t == "103a" else primary, t, movement(folder, t), keep, withheld)
            for t in DEV+LATER+["103a"]}
    checks(days, predict(days, DEV, DEV, keep), other, flags)
    two_tags(days, primary)
    for omit in DEV:
        tags = [t for t in DEV if t != omit]
        print("omit", omit, end=" ")
        predict(days, tags, tags)
    predict(days, DEV, LATER, keep)
    predict(days, DEV, ["103a"], keep)
    assert not keep and not withheld
    print("verified", len(log["trial"]), "scored and", len(log["withhold"]), "withheld")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the independent check")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
