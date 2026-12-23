"""Packet 53: does the tag wearer start into another whale's coda? Usage: calc.py DATA_FOLDER [ROTATIONS]"""
import csv, json, math, random, sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import numpy as np

SEC = 10**28
root = Path(sys.argv[1])
ROT = int(sys.argv[2]) if len(sys.argv) > 2 else 499
ICI = [f"ICI{k}" for k in range(1, 41)]


def units(text):
    v = Fraction(text) * SEC
    assert v.denominator == 1
    return v.numerator


def load():
    with open(root / "S01/DominicaCodas.csv", encoding="utf-8-sig") as f:
        date_of = {r["codaNUM2018"]: tuple(reversed(r["Date"].replace("/", "-").split("-"))) for r in csv.DictReader(f)}
    tags, votes = defaultdict(list), defaultdict(Counter)
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f)):
            n, icis = int(r["nClicks"]), [units(r[c]) for c in ICI]
            known = next((k for k, x in enumerate(icis) if x <= 0), 40)
            known = min(known, n - 1)
            start = units(r["TsTo"])
            row = dict(tag=r["Tag"], line=line, n=n, icis=icis, start=start, reach=start + sum(icis[:known]),
                       complete=n <= 40 and known == n - 1, flagged=False,
                       role={"1.0": "wearer", "0.0": "other", "": "unknown"}[r["Focal"]])
            tags[r["Tag"]].append(row)
            if r["codaNUM2018"] in date_of:
                votes[r["Tag"]][date_of[r["codaNUM2018"]]] += 1
    dates = {t: "-".join(votes[t].most_common(1)[0][0]) for t in tags}
    assert all(dates[t].startswith("2016") for t in ("sw115b", "sw133b", "sw134a"))
    for rows in tags.values():
        rows.sort(key=lambda r: (r["start"], r["line"]))
    return dict(sorted(tags.items())), dates


def flag_duplicates(tags, dates):
    tol = SEC // 500
    for t, rows in tags.items():
        for u in tags:
            if u == t or dates[u] != dates[t]:
                continue
            for a in rows:
                if a["role"] != "wearer":
                    continue
                for b in tags[u]:
                    if a["n"] == b["n"] and all(abs(x - y) <= tol for x, y in zip(a["icis"], b["icis"])):
                        a["flagged"] = b["flagged"] = True


def make_clusters(rows):
    out = []
    for r in rows:
        if out and r["start"] <= out[-1]["end"] + 30 * SEC:
            out[-1]["rows"].append(r)
            out[-1]["end"] = max(out[-1]["end"], r["reach"])
        else:
            out.append(dict(start=r["start"], end=r["reach"], rows=[r]))
        r["cluster"] = out[-1]
    return out


def make_intervals(rows, counts):
    wearer = [r for r in rows if r["role"] == "wearer"]
    flagged = [r for r in rows if r["flagged"]]
    blocked = [(r["reach"], r["reach"] + 7 * SEC) for r in rows if r["role"] == "other" and not r["complete"]]
    out = []
    for i, w in enumerate(wearer):
        E = w["reach"]
        nxt = wearer[i + 1] if i + 1 < len(wearer) else None
        if not w["complete"]:
            counts["unknown end"] += 1
            continue
        if w["flagged"] or any(f["start"] <= E and f["reach"] >= E - 60 * SEC for f in flagged):
            counts["duplicate flag"] += 1
            continue
        if nxt and nxt["start"] <= E:
            counts["own overlap"] += 1
            continue
        if any(a <= E <= b for a, b in blocked):
            counts["origin blocked"] += 1
            continue
        stops = []
        if nxt and nxt["cluster"] is w["cluster"] and nxt["start"] - E <= 60 * SEC:
            stops.append((nxt["start"], 0, "flagged next" if nxt["flagged"] else "event"))
        stops += [(E + 60 * SEC, 1, "60 s"), (w["cluster"]["end"], 2, "cluster end")]
        stops += [(a, 3, "blocked span") for a, _ in blocked if a > E]
        stops += [(f["start"], 4, "flagged start") for f in flagged if f["start"] > E]
        stop, _, why = min(stops)
        if stop <= E:
            counts["no follow-up"] += 1
            continue
        counts["retained"] += 1
        counts["stop: " + why] += 1
        out.append(dict(E=E, length=stop - E, event=why == "event"))
    return out


def in_window(xs, lo, hi):
    return bisect_right(xs, hi) - bisect_right(xs, lo)


def covariates(times, starts, ends, cue_from=0):
    """z_on, z_end, a, b at each absolute time; windows are (lo, hi]."""
    out = np.empty((len(times), 4))
    for k, t in enumerate(times):
        out[k] = (in_window(starts, t - SEC, t - cue_from) > 0, in_window(ends, t - 2 * SEC, t) > 0,
                  math.log1p(in_window(ends, t - 60 * SEC, t - 2 * SEC)),
                  math.log1p(in_window(starts, t - 60 * SEC, t - SEC)))
    return out


class Tag:
    def __init__(self, name, date, rows, clusters, intervals):
        self.name, self.date, self.clusters = name, date, clusters
        self.other = [(r["start"], r["reach"] if r["complete"] else None, r["cluster"]) for r in rows if r["role"] == "other"]
        own = sorted(r["reach"] for r in rows if r["role"] == "wearer" and r["complete"] and not r["flagged"])
        self.n_intervals = len(intervals)
        self.times, self.first, self.own_pos = [], [], []
        for i, iv in enumerate(intervals):
            if not iv["event"]:
                continue
            self.first.append(len(self.times))
            for j, other in enumerate(intervals):
                if other["length"] >= iv["length"]:
                    if j == i:
                        self.own_pos.append(len(self.times))
                    self.times.append(other["E"] + iv["length"])
        self.n_events = len(self.first)
        self.first, self.own_pos = np.array(self.first, int), np.array(self.own_pos, int)
        self.sizes = np.diff(np.append(self.first, len(self.times)))
        self.w = np.array([math.log1p(in_window(own, t - 60 * SEC, t)) for t in self.times])

    def design(self, offsets=None, cue_from=0):
        starts, ends = [], []
        for s, e, c in self.other:
            d = 0
            if offsets is not None and id(c) in offsets:
                d = offsets[id(c)]
                if s + d >= c["end"]:
                    d -= c["end"] - c["start"]
            starts.append(s + d)
            if e is not None:
                ends.append(e + d)
        return np.column_stack([covariates(self.times, sorted(starts), sorted(ends), cue_from), self.w])


def stack(tags, X):
    first, own, sizes, n = [], [], [], 0
    for t in tags:
        first.append(t.first + n); own.append(t.own_pos + n); sizes.append(t.sizes); n += len(t.times)
    return np.vstack([X[t.name] for t in tags]), np.concatenate(first), np.concatenate(own), np.concatenate(sizes)


def log_p(beta, data):
    X, first, own, sizes = data
    eta = X @ beta
    top = np.maximum.reduceat(eta, first)
    return eta[own] - top - np.log(np.add.reduceat(np.exp(eta - np.repeat(top, sizes)), first))


def fit(data, cols):
    X, first, own, sizes = data
    X = X[:, cols]
    beta = np.zeros(len(cols))
    for _ in range(100):
        eta = X @ beta
        w = np.exp(eta - np.repeat(np.maximum.reduceat(eta, first), sizes))
        w /= np.repeat(np.add.reduceat(w, first), sizes)
        mean = np.add.reduceat(X * w[:, None], first)
        grad = (X[own] - mean).sum(0) - beta
        hess = (X * w[:, None]).T @ X - mean.T @ mean + np.eye(len(cols))
        step = np.linalg.solve(hess, grad)
        beta = beta + step
        if np.abs(step).max() < 1e-10:
            return beta
    raise RuntimeError("Newton did not converge")


FULL, BASE = [0, 1, 2, 3, 4], [1, 2, 3, 4]


def main():
    c = covariates([10 * SEC], [9 * SEC], [8 * SEC])[0]
    assert c[0] == 0 and c[1] == 0 and covariates([10 * SEC], [10 * SEC], [10 * SEC])[0][:2].tolist() == [1, 1]
    assert covariates([10 * SEC], [10 * SEC + 1], [10 * SEC + 1])[0].tolist() == [0, 0, 0, 0]

    raw, dates = load()
    flag_duplicates(raw, dates)
    counts, clusters, tags, by_tag_counts = Counter(), {}, [], {}
    counts["wearer rows"] = sum(r["role"] == "wearer" for v in raw.values() for r in v)
    counts["other-voice rows"] = sum(r["role"] == "other" for v in raw.values() for r in v)
    counts["focal unknown rows"] = sum(r["role"] == "unknown" for v in raw.values() for r in v)
    counts["flagged rows"] = sum(r["flagged"] for v in raw.values() for r in v)
    counts["flagged wearer rows"] = sum(r["flagged"] and r["role"] == "wearer" for v in raw.values() for r in v)
    counts["incomplete rows"] = sum(not r["complete"] for v in raw.values() for r in v)
    for name, rows in raw.items():
        clusters[name] = make_clusters(rows)
        tags.append(Tag(name, dates[name], rows, clusters[name], make_intervals(rows, counts)))
    counts["clusters"] = sum(map(len, clusters.values()))
    reasons = ["unknown end", "duplicate flag", "own overlap", "origin blocked", "no follow-up", "retained"]
    assert sum(counts[r] for r in reasons) == counts["wearer rows"]

    live = [t for t in tags if t.n_events]
    X = {t.name: t.design() for t in live}
    data = stack(live, X)
    counts["events"] = sum(t.n_events for t in live)
    counts["risk-set rows"] = len(data[0])

    def cue_counts(ts, X):
        d = stack(ts, X)
        return int(d[0][d[2], 0].sum()), float((np.add.reduceat(d[0][:, 0], d[1]) / d[3]).sum())

    O, E_own = cue_counts(live, X)
    counts["cue events O"] = O
    print("per tag: date intervals events O E_own")
    for t in tags:
        print(" ", t.name, t.date, t.n_intervals, t.n_events, *(cue_counts([t], X) if t.n_events else (0, 0)))

    beta, base = fit(data, FULL), fit(data, BASE)
    all_dates = sorted({t.date for t in live})
    counts["dates with events"] = len(all_dates)
    gains, jack, n_ev = {}, {}, {}
    print("per date: events gain beta_without O E_own")
    for d in all_dates:
        train = stack([t for t in live if t.date != d], X)
        held_tags = [t for t in live if t.date == d]
        held = stack(held_tags, X)
        bf, bb = fit(train, FULL), fit(train, BASE)
        gains[d] = log_p(bf, held) - log_p(np.append(0, bb), held)
        jack[d], n_ev[d] = bf[0], len(gains[d])
        print(" ", d, n_ev[d], gains[d].mean(), bf[0], *cue_counts(held_tags, X))
    j = np.array(list(jack.values()))
    D = len(j)
    se = math.sqrt((D - 1) / D * ((j - j.mean()) ** 2).sum())
    scored = [d for d in all_dates if n_ev[d] >= 10]
    positive = sum(gains[d].mean() > 0 for d in scored)
    counts["scored dates"], counts["scored dates with gain > 0"] = len(scored), positive
    gain = float(np.concatenate(list(gains.values())).mean())
    dominant = max(all_dates, key=n_ev.get)

    rng, rot_beta, rot_O = random.Random(20261221), [], []
    for r in range(ROT):
        offsets = {}
        for name in raw:
            for c in clusters[name]:
                L = c["end"] - c["start"]
                if L > 0:
                    k = rng.randrange(1000000)
                    assert k * L % 1000000 == 0
                    offsets[id(c)] = k * L // 1000000
        XR = {t.name: t.design(offsets) for t in live}
        dr = stack(live, XR)
        rot_beta.append(fit(dr, FULL)[0]); rot_O.append(int(dr[0][dr[2], 0].sum()))
    rb = np.array(rot_beta)
    p_up = (1 + int((rb >= beta[0]).sum())) / (ROT + 1) if ROT else None
    p_lo = (1 + int((rb <= beta[0]).sum())) / (ROT + 1) if ROT else None
    E_rot = float(np.mean(rot_O)) if ROT else None

    X2 = {t.name: t.design(cue_from=SEC // 5) for t in live}
    sens_window = fit(stack(live, X2), FULL)[0]
    sens_tag = fit(stack([t for t in live if t.name != "sw061b"], X), FULL)[0]

    ci = [math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)]
    power = 0.5 * math.erfc(-(math.log(2) / se - 1.645) / math.sqrt(2))
    if counts["events"] < 100 or E_own < 15:
        verdict = "evidence gap"
    elif beta[0] > 0 and ROT and p_up <= .05 and gain > 0 and 2 * positive >= len(scored) and jack[dominant] > 0:
        verdict = "supported"
    elif (beta[0] <= 0 and ci[1] < 1.5) or (beta[0] < 0 and ROT and p_lo <= .05):
        verdict = "refuted"
    else:
        verdict = "inconclusive"

    scores = dict(beta_on=beta[0], HR_on=math.exp(beta[0]), HR_ci_low=ci[0], HR_ci_high=ci[1], jackknife_se=se,
                  beta_full=beta.tolist(), beta_base=base.tolist(),
                  loglik_full=float(log_p(beta, data).sum()), loglik_base=float(log_p(np.append(0, base), data).sum()),
                  heldout_gain=gain, heldout_gain_scored_dates_only=float(np.concatenate([gains[d] for d in scored]).mean()),
                  gain_by_date={d: float(gains[d].mean()) for d in all_dates}, events_by_date=n_ev,
                  dominant_date=dominant, beta_without_dominant_date=jack[dominant],
                  E_own=E_own, O_over_E_own=O / E_own, E_rot=E_rot, O_over_E_rot=O / E_rot if ROT else None,
                  rotations=ROT, p_upper=p_up, p_lower=p_lo, rotation_beta_mean=float(rb.mean()) if ROT else None,
                  power_at_HR2=power, sens_beta_cue_0p2_to_1=sens_window, sens_beta_without_sw061b=sens_tag)
    print(json.dumps(dict(counts=counts, scores=scores, plan_verdict=verdict), indent=1, default=float))


main()
