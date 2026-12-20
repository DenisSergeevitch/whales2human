"""T-204. Regional prevalence and the next marked coda on a wearer's tag."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, islice, pairwise, product
from pathlib import Path
from statistics import fmean, median

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

S, MS = 10**9, 10**6
DAYS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
RELEASE = dict(zip(DAYS, [30655, 23390, 31620, 26830, 35600, 34260, 32485]))
EXTRA = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {name: sha for manifest in ("inputs.sha256", "early-audio.sha256")
        for sha, name in (s.split() for s in Path(__file__).with_name(manifest).read_text().splitlines())}
HASH[EXTRA] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASH[name]:
            raise ValueError(f"Check version of {name}")
    return path


def rows(root, name):
    with checked(root, name).open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def ns(t):
    return round(float(t)*S)


def intervals(r, n):
    gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, n))
    if min(gaps, default=1) <= 0:
        raise ValueError("Nonpositive interval")
    return gaps


def flag(g):
    return (len(g) >= 4 and min(g[:2]) > max(g[2:4])
            and 5*sum(g[:2]) >= 7*sum(g[2:4]))


def regions(root):
    for site, name in (("Dominica", "S01/DominicaCodas.csv"),
                       ("Pacific", "S02/pacific_coda_data.csv")):
        source = rows(root, name)
        groups = defaultdict(list)
        calls = clicks = 0
        if site == "Dominica":
            source = islice(source, 4930)
        for i, r in source:
            if site == "Dominica":
                assert int(r["codaNUM2018"]) == i-1 and int(r["Date"][-4:]) <= 2012
                date, n = r["Date"], int(r["nClicks"])
            else:
                date, n = r["date"], int(r["nclicks"])
            calls += 1
            clicks += n
            if n >= 5:
                hit = flag(intervals(r, 5))
                groups[site].append((date, n, hit))
                if site == "Pacific":
                    groups[r["clan_name"]].append((date, n, hit))
        print(site, "calls, clicks", calls, clicks)
        for key, sample in groups.items():
            for exact in (True, False):
                days = defaultdict(list)
                hits = []
                for date, n, hit in sample:
                    if not exact or n == 5:
                        hits.append(hit)
                        if len(date) == 10:
                            days[date].append(hit)
                rates = list(map(fmean, days.values()))
                print(key, "=5" if exact else "5+", f"{sum(hits)}/{len(hits)}",
                      f"{fmean(hits):.6f}", "dated", sum(map(len, days.values())),
                      "dates", len(days), f"mean {fmean(rates):.6f}",
                      "drop one", *(f"{(sum(rates)-v)/(len(rates)-1):.6f}"
                                    for v in [max(rates), min(rates)]))


@dataclass(frozen=True)
class Call:
    row: int
    b: bool
    t: tuple
    ipi: float | None = None

    @property
    def g(self):
        return tuple(v-u for u, v in pairwise(self.t))


def near(a, b, tol):
    return len(a) == len(b) and all(abs(i-j) <= tol for i, j in zip(a, b))


def recordings(root, transfer):
    records, peers, recoded = defaultdict(list), defaultdict(list), defaultdict(list)
    disputes = set()
    incomplete = []
    days = {k[:3] for k in DAYS}
    for name in ("S01/sperm-whale-dialogues.csv", EXTRA):
        for i, r in rows(root, name):
            tag = r["REC"][2:6]
            if tag[:3] not in days and not (
                    transfer and name == EXTRA and tag == "103a"):
                continue
            n = int(float(r["nClicks"]))
            if name == EXTRA and tag != "103a" and any(
                    float(r.get(f"ICI{k}") or 0) <= 0 for k in range(1, n)):
                incomplete.append(i)
                continue
            b = float(r["Focal"] if name == EXTRA else r["Whale"]) == 1
            c = Call(i, b, tuple(accumulate(intervals(r, n), initial=ns(r["TsTo"]))))
            if tag == "103a":
                records["20160412", r["REC"]].append(c)
            elif name == EXTRA:
                values = [float(r.get(f"IPI{k}") or 0) for k in range(1, n+1)]
                good = [v for v in values if 2 <= v <= 7]
                recoded[tag, n].append(Call(i, b, c.t, median(good) if len(good) >= 3 else None))
            else:
                if b and n >= 4:
                    group = peers[tag[:3], n]
                    for other, d in group:
                        if tag != other and near(c.g, d.g, 2*MS):
                            disputes.update((i, d.row))
                    group.append((tag, c))
                if tag in DAYS:
                    records[DAYS[tag], r["REC"]].append(c)
    print("double credit rows before tag selection", len(disputes))
    print("incomplete S19A audit rows", incomplete)
    if transfer:
        import xlrd
        for name in sorted(HASH):
            if not name.startswith("S04/") or not name.endswith(".xls"):
                continue
            path = checked(root, name)
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if (path.stem in ("sw140b_Coda_27", "sw143a_Coda_8") or
                    not set(sheet.col_values(1)[1:]) <= {0, 1}):
                print("omit", path.stem, sheet.nrows-1)
                continue
            day = "20180523" if path.stem.startswith("sw143") else "20180520"
            for i in range(1, sheet.nrows):
                r = sheet.row_values(i)
                ts = tuple(ns(t) for t in r[4:] if t != "")
                assert all(a < b for a, b in pairwise(ts))
                records[day, path.stem].append(Call(i+1, r[1] == 1, ts))
        # May 20 has two tags. Check for overlap even after the launch omissions.
        def may(tag):
            return [c.g for (_, rec), calls in records.items() if rec.startswith(tag)
                    for c in calls if len(c.t) >= 4]
        for left, right in product(may("sw140a"), may("sw140b")):
            if near(left, right, 2*MS):
                raise ValueError("Possible duplicate across May tags")
    return records, disputes, recoded


def sensors(root, tag):
    path = f"S06/sw{DAYS[tag][2:4]}_{tag}prh10.mat"
    m = loadmat(checked(root, path), variable_names=["fs", "p", "pitch"], squeeze_me=True)
    assert m["fs"] == 10
    return np.column_stack((m["p"], m["pitch"]))[:10*(RELEASE[tag]-30)]


@dataclass
class Case:
    day: str
    rec: str
    prior: Call
    cue: Call
    target: Call
    x: list
    motion: list
    audit: str

    @property
    def lead(self):
        return (self.target.t[0]-self.cue.t[4])/S


def opportunities(root, transfer):
    records, disputes, recoded = recordings(root, transfer)
    motion = {tag: sensors(root, tag) for tag in DAYS}
    totals = defaultdict(Counter)
    for (day, rec), calls in sorted(records.items()):
        tag = rec[2:6]
        dev = day in DAYS.values()
        counts = totals[day]
        bs = sorted((c for c in calls if c.b), key=lambda c: c.t[0])
        cues = sorted((c for c in calls if not c.b and len(c.t) >= 5), key=lambda c: c.t[4])
        counts.update(recs=1, calls=len(calls), clicks=sum(len(c.t) for c in calls),
                      B=len(bs), A5=len(cues))
        # Retrospective audit only. Test each used mark against all other rows.
        marks = sorted((t, c.row) for c in calls for t in c.t)
        bad = {}
        for j, (t, row) in enumerate(marks):
            for i in range(j+1, len(marks)):
                u, other = marks[i]
                if u-t > 2*MS:
                    break
                if other != row:
                    bad.setdefault(row, t)
                    bad.setdefault(other, u)

        def audit(triple):
            if not dev:
                return "-"
            pulses = []
            for c in triple:
                match = [d for d in recoded[tag, len(c.t)] if abs(d.t[0]-c.t[0]) <= MS
                         and near(d.g, c.g, MS)]
                if len(match) != 1 or match[0].b != c.b:
                    return "unmatched"
                pulses.append(match[0].ipi)
            if None in pulses:
                return "sparse"
            for k, alone in enumerate(("prior", "cue", "target")):
                u, v, w = pulses[k], pulses[k-1], pulses[k-2]
                if abs(v-w) <= .10+1e-9 and min(abs(u-v), abs(u-w)) >= .20-1e-9:
                    return alone
            return "unclear"

        for j, p in enumerate(bs):
            # Anchor on B. A blocked first fifth cannot be replaced by a later cue.
            b = bs[j+1] if j+1 < len(bs) else None
            a = next((c for c in cues if c.t[4] > p.t[0]), None)
            if not a or (b and b.t[0] <= a.t[4]):
                counts["no_intervening_A5"] += 1
                continue
            t = a.t[4]
            history = [c for c in calls if t-20*S <= c.t[0] <= t]
            if a.t[0] <= p.t[0] or p not in history:
                counts["order_or_age"] += 1
            elif any(t-300*MS <= u <= t for c in bs for u in c.t):
                counts["B_recent"] += 1
            elif any(c.t[-1] > t for c in bs[:j+1]):
                counts["B_active"] += 1
            elif any((dev and c.row in disputes) or bad.get(c.row, t+1) <= t for c in history):
                counts["history_audit"] += 1
            elif not b or b.t[0] > t+10*S:
                counts["no_followup"] += 1
            elif b.t[0] < t+100*MS:
                counts["too_soon"] += 1
            elif b.row in bad or (dev and b.row in disputes):
                counts["target_audit"] += 1
            else:
                counts["scored"] += 1
                n = bisect_right(p.t, t)
                x = [flag(p.g[:n-1]), n, (p.t[min(n, 5)-1]-p.t[0])/S,
                     (t-p.t[0])/S, (t-a.t[0])/S]
                for role in (True, False):
                    past = [c for c in history if c.b == role and c != a]
                    flags = [flag(c.g) for c in past if len(c.t) >= 5 and c.t[4] <= t]
                    x.extend([len(past), (1+sum(flags))/(2+len(flags))])
                z = []
                if dev:
                    k = (a.t[0]-1)//(S//10)
                    data = motion[tag]
                    if 20 <= k < len(data) and np.isfinite(data[k-20:k+1]).all():
                        z = [*data[k], *(data[k]-data[k-20])]
                yield Case(day, rec, p, a, b, x, z, audit((p, a, b)))
    for day, counts in sorted(totals.items()):
        print(day, dict(counts))


def predict(x, y, train):
    """Ridge logistic prediction. Center and scale on training encounters only."""
    scale = x[train].std(axis=0)
    z = (x-x[train].mean(axis=0))/np.where(scale > 1e-10, scale, 1)
    z = np.column_stack([np.ones(len(y)), z])
    u, v = z[train], y[train]

    w = np.zeros(z.shape[1])
    penalty = np.eye(len(w))*10
    penalty[0, 0] = 0
    for _ in range(50):
        p = expit(u @ w)
        gradient = u.T @ (p-v) + penalty @ w
        if np.max(np.abs(gradient)) < 1e-9:
            return expit(z @ w), w[-1]
        hessian = (u.T*(p*(1-p))) @ u + penalty
        w -= np.linalg.solve(hessian, gradient)
    raise RuntimeError("Fit did not converge")


def evaluate(cases, label, details=False):
    dates = np.array([c.day for c in cases])
    x = np.array([c.x+(c.motion if label == "motion" else []) for c in cases])
    cue = np.array([flag(c.cue.g) for c in cases])
    y = np.array([flag(c.target.g) for c in cases], int)
    dev = np.isin(dates, list(DAYS.values()))
    baseline, fitted = np.zeros((2, len(cases)))
    print(label, "training slopes for fitted cue")
    for day in sorted(set(dates[dev])) + (["transfer"] if not dev.all() else []):
        test = dates == day if day != "transfer" else ~dev
        train = dev & ~test
        baseline[test] = predict(x, y, train)[0][test]
        probs, slope = predict(np.column_stack([x, cue]), y, train)
        fitted[test] = probs[test]
        print(day, f"{slope:.6f}")
    updated = np.where(cue, 2*baseline/(1+baseline), baseline)
    errors = (np.column_stack([baseline, updated, fitted, .25+.5*x[:, 0]])-y[:, None])**2
    saving = errors[:, 0]-errors[:, 1]
    if details:
        print("day file prior cue target priorFlag cueFlag outcome lead isolated base update fitted saving")
        for j, c in enumerate(cases):
            print(c.day, c.rec, c.prior.row, c.cue.row, c.target.row, int(x[j, 0]),
                  int(cue[j]), y[j], f"{c.lead:.6f}", c.audit,
                  *(f"{v:.9f}" for v in (baseline[j], updated[j], fitted[j], saving[j])))

    def report(name, mask):
        groups = [mask & (dates == d) for d in sorted(set(dates[mask]))]
        if not groups:
            print(name, "no scores")
            return
        e = np.array([errors[g].mean(axis=0) for g in groups])
        gain = e[:, 0]-e[:, 1]
        hits = [f"{y[mask & k].sum()}/{(mask & k).sum()}" for k in (cue, ~cue)]
        print(name, *hits, *(f"{v:.7f}" for v in e.mean(axis=0)), f"{gain.mean():+.7f}")
        return gain

    print("sample B|flag B|other history doubled fitted repeat saved")
    for d in sorted(set(dates)):
        report(d, dates == d)
    for name, mask in (("dev", dev), ("transfer", ~dev)):
        if not mask.any():
            continue
        gain = report(name, mask)
        if len(gain) > 1 and label in ("primary", "covered", "motion"):
            deleted = (gain.sum()-gain)/(len(gain)-1)
            print("drop date", f"{deleted.min():+.7f}", f"{deleted.max():+.7f}")
        if label != "primary":
            continue
        used = [c for c, keep in zip(cases, mask) if keep]
        unique = {(c.rec, k.row): len(k.t) for c in used for k in (c.prior, c.cue, c.target)}
        print("records, unique triple rows, marks", len({c.rec for c in used}),
              len(unique), sum(unique.values()))
        report("on flags", mask & cue)
        report("previous flag", mask & (x[:, 0] == 1))
        report("no previous flag", mask & (x[:, 0] == 0))
        report("lead >=.5", mask & [c.lead >= .5 for c in cases])
        report("at least five", mask & [len(c.target.t) >= 5 for c in cases])
        report("distinct", mask & [not near(c.cue.g[:4], c.target.g[:4], 2*MS) for c in cases])
        if name == "dev":
            report("recode agrees", mask & [c.audit != "unmatched" for c in cases])
            report("pulse support", mask & [c.audit == "cue" for c in cases])
        else:
            omit = [c.rec == "sw143a_Coda_4" and c.cue.row == 5 for c in cases]
            report("without May switch", mask & ~np.array(omit))
        print("pooled", *np.round(errors[mask].mean(axis=0), 7))
        conflicts = mask & (x[:, 0] != cue)
        first = {}
        for j in np.flatnonzero(conflicts):
            first.setdefault(cases[j].rec, j)
        separate = [c.prior.t[-1] < c.cue.t[0] and c.cue.t[-1] < c.target.t[0] for c in cases]
        for subset, use in (("all", mask), ("conflict", conflicts),
                            ("first conflict", np.isin(np.arange(len(cases)), list(first.values()))),
                            ("separate conflict", conflicts & separate)):
            print(subset, "n, repeat, copy", use.sum(), (y[use] == x[use, 0]).sum(),
                  (y[use] == cue[use]).sum(), dict(Counter(c.audit for c in np.array(cases)[use])))
        # Each column moves a recording's cue labels together around a circle.
        rng = np.random.default_rng(20261220)
        weights = np.zeros(len(cases))
        groups = defaultdict(list)
        for j in np.flatnonzero(mask):
            weights[j] = 1/(len(gain)*(dates == dates[j]).sum())
            groups[cases[j].day, cases[j].rec].append(j)
        gains = errors[:, 0]-(2*baseline/(1+baseline)-y)**2
        rotated = np.zeros(999)
        options = []
        fixed = movable = 0
        for indices in groups.values():
            f = cue[indices]
            effect = weights[indices]*gains[indices]
            if f.any() and not f.all():
                options.append([effect @ np.roll(f, k) for k in range(len(f))])
                movable += len(f)
            else:
                fixed += effect @ f
            shifts = rng.integers(len(f), size=999)
            labels = f[(np.arange(len(f))[:, None]-shifts) % len(f)]
            rotated += effect @ labels
        print("mixed records, cases, rotation tail", len(options), movable,
              (1+sum(rotated >= gain.mean()-1e-12))/1000)
        exact = [fixed+sum(draw) for draw in product(*options)]
        print("exact tail", sum(v >= gain.mean()-1e-12 for v in exact), "/", len(exact))


def waveforms(root, cases):
    """Post hoc. Reuse the T-108 peak and lag conventions on each triple."""
    import soundfile as sf
    from scipy import ndimage, signal

    sos = signal.butter(4, [3000, 20000], fs=60000, btype="bandpass", output="sos")

    def pulse(stream, time):
        k = round(time*60000/S)
        if k < 1800 or k+1800 > len(stream):
            return None
        stream.seek(k-1800)
        wave = signal.sosfiltfilt(sos, stream.read(3600))
        power = ndimage.uniform_filter1d(wave**2, 15)
        i = 1680+np.argmax(power[1680:1921])
        if power[i] <= 0 or power[i] < 16*np.median(power):
            return None
        return wave[i-42:i+42]

    def match(a, b):
        x = a[12:-12]
        y = np.lib.stride_tricks.sliding_window_view(b, 60)
        norm = np.linalg.norm(x)*np.linalg.norm(y, axis=1)
        return np.max(abs(y @ x)/np.maximum(norm, 1e-18))

    print("audio file cue within A-prior A-next prior-next supported")
    for c in cases:
        if not c.day.startswith("2018"):
            continue
        with sf.SoundFile(checked(root, f"S04/{c.rec}.flac")) as stream:
            assert stream.channels == 1 and stream.samplerate == 60000
            triples = [[pulse(stream, t) for t in call.t[:2]]
                       for call in (c.prior, c.cue, c.target)]
        if any(len(w) != 2 or any(x is None for x in w) for w in triples):
            print("audio", c.rec, c.cue.row, "weak")
            continue
        within = min(match(*w) for w in triples)
        p, a, b = triples
        ap, ab, pb = [max(match(x, y) for x, y in product(left, right))
                      for left, right in [(a, p), (a, b), (p, b)]]
        print("audio", c.rec, c.cue.row, *(f"{v:.4f}" for v in (within, ap, ab, pb)),
              "yes" if within >= .65 and max(ap, ab) < .55 and pb >= .65 else "no")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audio", action="store_true", help="include transfer and May audio audit")
    args = parser.parse_args()
    regions(args.root)
    cases = list(opportunities(args.root, args.transfer or args.audio))
    evaluate(cases, "primary", args.details)
    covered = [c for c in cases if c.motion and c.target.t[-1] < (RELEASE[c.rec[2:6]]-30)*S]
    for c in cases:
        if c.day in DAYS.values() and c not in covered:
            print("outside motion screen", c.rec, c.cue.row, c.cue.t[0]/S)
    evaluate(covered+[c for c in cases if c.day not in DAYS.values()], "covered")
    evaluate(covered, "motion")
    largest = Counter(c.day for c in cases if c.day in DAYS.values()).most_common(1)[0][0]
    evaluate([c for c in cases if c.day != largest], f"without {largest}")
    if args.audio:
        waveforms(args.root, cases)


if __name__ == "__main__":
    main()
