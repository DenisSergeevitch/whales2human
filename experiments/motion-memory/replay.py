"""Rerun the T-2877 snapshot, starting at detected arrays. CPU only."""

import collections, csv, itertools, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import theilslopes
import torch
from torch import nn
from torch.nn.functional import normalize

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from network import fit, predict

cache = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
assert out.resolve() != here
torch.set_num_threads(1)
with (here / "files.csv").open() as stream:
    files = list(csv.DictReader(stream))


def unit(x):
    return x / max(1e-12, np.linalg.norm(x))


def logcurve(z):
    curve = np.log1p(abs(z.sum(0)) ** 2 / len(z))
    return unit(curve - curve.mean())


def regression(t, x):
    slope, offset = np.polyfit(t, x, 1)
    return np.array([slope, offset])


def association(pair, axis):
    # Hold the other delay out of the association score. Trains themselves were detected jointly.
    allfits = [regression(t, x) for t, x, _ in pair]
    delta = allfits[0] - allfits[1]
    div = delta[0, axis]
    crossing = -delta[1, axis] / div if abs(div) > 1e-8 else 1000
    start = max(t.min() for t, _, _ in pair)
    stop = min(t.max() for t, _, _ in pair)
    if stop - start < 14:
        return
    flip = start + 6 < crossing < stop - 6
    mid = crossing if flip else (start + stop) / 2
    seg = []
    for t, x, v in pair:
        before = (t < mid - 1) & (t >= mid - 24)
        after = (t > mid + 1) & (t <= mid + 24)
        if min(before.sum(), after.sum()) < 4:
            return
        if min(np.ptp(t[before]), np.ptp(t[after])) < 3:
            return
        seg.append((t, x, v, before, after))
    left = max(t[b].min() for t, _, _, b, _ in seg)
    right = min(t[a].max() for t, _, _, _, a in seg)
    if min(mid - left, right - mid) < 4:
        return
    obs = []
    other = []
    for t, x, v, b, a in seg:
        second = regression(t[a], x[a, axis])
        obs.append(np.polyval(second, right))
        other.append([np.median(x[b, 1 - axis]), np.median(x[a, 1 - axis])])
    guard = np.subtract(*other)
    if guard[0] * guard[1] <= 0 or min(abs(guard)) < 1.5:
        return
    sign0, sign1 = [delta[0, axis] * t + delta[1, axis] for t in (left, right)]
    if flip and (sign0 * sign1 >= 0 or min(abs(sign0), abs(sign1)) < 0.4):
        return
    if not flip and sign0 * sign1 <= 0:
        return
    if flip and (obs[0] - obs[1]) * sign0 >= 0:
        return
    raw_delta = [
        float(
            np.subtract(
                *[
                    np.median(x[mask, axis])
                    for t, x, v, b, a in seg
                    for mask in [b if earlier else a]
                ]
            )
        )
        for earlier in (True, False)
    ]
    if any(
        h not in v or len(v[h]) != len(t) for t, _, v in pair for h in (0, axis + 1)
    ):
        return
    return dict(
        observed_change=raw_delta[0] * raw_delta[1] < 0,
        axis=axis,
        flip=bool(flip),
        mid=float(mid),
    )


def stable(x):
    return x["site"] == "A" or x["date"] >= "2023-12-12"


def collect():
    counts = collections.Counter()
    for entry in files:
        f = entry["file"] + ".npz"
        counts["bottom"] += 1
        lf = cache / "geometry" / (entry["file"] + ".json")
        lags = json.loads(lf.read_text()) if int(entry["geometry"]) else []
        groups = defaultdict(list)
        with np.load(cache / "data" / f) as d:
            rows = json.loads(str(d["rows"]))
            for i, (epoch, site, w, meta) in enumerate(rows):
                z = {int(h) % 4: d[key].astype("f") for h, (key, _, _) in meta.items()}
                counts["series"] += 1
                r = [
                    (u, v)
                    for e, s, a, u, v in lags
                    if e == epoch and s == site and abs(w - a) < 0.005
                ]
                if len(r) != 1:
                    continue
                u, v = r[0]
                series[f, i] = (epoch, site, np.asarray(u), np.asarray(v), z)
                groups[epoch, site].append((i, np.asarray(u), np.asarray(v), z))
                counts["with_delays"] += 1
        for (time, site), g in groups.items():
            for a, b in itertools.combinations(g, 2):
                counts["pairs"] += 1
                for axis in (0, 1):
                    q = association([a[1:], b[1:]], axis)
                    if q is not None:
                        q.update(
                            date=f[:10], site=site, epoch=time, ids=[f, a[0], b[0]]
                        )
                        observe(q, [a[1:], b[1:]])
    return counts


events = []


def observe(q, pair):
    if not stable(q):
        return
    axis = q["axis"]
    phones = (0, axis + 1)
    seg = []
    for t, x, v in pair:
        u = t - q["mid"]
        b = (u >= -24) & (u < -1)
        a = (u > 1) & (u <= 24)
        fit = theilslopes(x[b, axis], u[b])[:2]
        waves = {}
        for h in phones:
            y = v[h]
            assert len(y) == len(u)
            z = y[:, 3:112] + 1j * y[:, 112:]
            bank = unit(
                np.mean(
                    [
                        logcurve(c)
                        for c in np.array_split(z[b], min(6, max(1, int(b.sum()) // 4)))
                    ],
                    0,
                )
            )
            waves[h] = (bank, z[a])
        seg.append(
            (
                fit,
                u[a],
                x[a, axis],
                waves,
                float(np.ptp(u[b])),
                float(u[a].min() - u[b].max()),
            )
        )
    times = [s[1] for s in seg]
    clocks = [
        max(np.sort(t)[n - 1] for t in times)
        for n in (4, 8, 12, 16)
        if min(map(len, times)) >= n
    ]
    deadline = min(24.0, 30.0 - q["mid"])
    assert deadline >= max(map(max, times)) - 1e-5
    steps = []
    schedule = set(clocks + [max(deadline, max(map(max, times)))])

    for now in sorted(schedule):
        right = min(t[t <= now].max() for t in times)
        pred = []
        obs = []
        counts = []
        spans = []
        for fit, t, x, _, _, _ in seg:
            m = t <= now
            counts.append(int(m.sum()))
            pred.append(np.polyval(fit, right))
            obs.append(np.polyval(theilslopes(x[m], t[m])[:2], right))
            spans.append(np.ptp(t[m]))
        direct = sum(abs(np.subtract(pred, obs)))
        swap = sum(abs(np.subtract(pred, obs[::-1])))
        motion = (swap - direct) / (1 + swap + direct)
        views = []
        for h, k in (phones, phones[::-1]):
            before = np.subtract(*[s[3][h][0] for s in seg])
            after = np.subtract(*[logcurve(s[3][k][1][s[1] <= now]) for s in seg])
            views.append(float(before @ after) / 2)
        curve = sum(views) / 2
        score = motion + curve
        features = [
            abs(score),
            abs(motion),
            np.log1p(direct + swap),
            min(counts),
            min(spans),
            min(s[4] for s in seg),
            max(s[5] for s in seg),
            abs(np.subtract(*pred)),
            abs(np.subtract(*obs)),
        ]
        if views:
            features.extend(
                [abs(curve), abs(views[0] - views[1]), float(motion * curve < 0)]
            )

        steps.append(
            dict(
                time=float(now),
                counts=counts,
                cost=[
                    direct / (1 + direct + swap) - curve / 2,
                    swap / (1 + direct + swap) + curve / 2,
                ],
                features=features,
                margin=score,
                error=float(score < -1e-8) + 0.5 * float(abs(score) <= 1e-8),
            )
        )
    events.append(
        dict(
            **{
                k: q[k]
                for k in (
                    "date",
                    "epoch",
                    "site",
                    "ids",
                    "axis",
                    "flip",
                    "observed_change",
                    "mid",
                )
            },
            steps=steps,
        )
    )


def train(rows, days):
    # Equal weight per event regardless of the number of looks.
    pool = [e for e in rows if e["date"] in days]
    samples = [(s, 1 / len(e["steps"])) for e in pool for s in e["steps"]]
    X = torch.tensor(np.array([s["features"] for s, _ in samples]), dtype=torch.float32)
    y = torch.tensor([s["error"] for s, _ in samples])
    w = torch.tensor([v for _, v in samples])
    mu = X.mean(0)
    sd = X.std(0).clamp_min(0.001)
    models = []
    for seed in range(3):
        torch.manual_seed(seed)
        model = nn.Sequential(nn.Linear(X.shape[1], 8), nn.Tanh(), nn.Linear(8, 1))
        optim = torch.optim.AdamW(model.parameters(), lr=0.035, weight_decay=0.03)
        for _ in range(75):
            loss = nn.functional.binary_cross_entropy_with_logits(
                model(((X - mu) / sd).clamp(-4, 4)).flatten(), y, weight=w
            )
            optim.zero_grad()
            loss.backward()
            optim.step()
        models.append(model)

    @torch.no_grad()
    def risk(steps):
        x = torch.tensor(np.array([s["features"] for s in steps]), dtype=torch.float32)
        z = ((x - mu) / sd).clamp(-4, 4)
        return (
            torch.stack([model(z).sigmoid() for model in models])
            .mean(0)
            .flatten()
            .numpy()
        )

    cutoff = float(np.quantile(risk([e["steps"][0] for e in pool]), 0.80))
    return risk, dict(
        mean=mu,
        sd=sd,
        models=[m.state_dict() for m in models],
        cutoff=cutoff,
        days=sorted(days),
    )


def fingerprint(v, m, phones):
    curves = []
    for h in phones:
        if h not in v or len(v[h]) != len(m):
            return None
        a = v[h][m]
        z = a[:, 3:112] + 1j * a[:, 112:]
        curves.append(
            unit(
                np.mean(
                    [
                        logcurve(c)
                        for c in np.array_split(z, min(6, max(1, len(z) // 4)))
                    ],
                    0,
                )
            )
        )
    return np.stack(curves)


def backward(e, series, by_time):
    f, i, j = e["ids"]
    axis = e["axis"]
    phones = (0, axis + 1)
    pre = []
    post = []
    lag = []
    end = []
    for idx in (i, j):
        epoch, site, t, x, v = series[f, idx]
        assert epoch == e["epoch"] and site == e["site"]
        u = t - e["mid"]
        b = (u >= -24) & (u < -1)
        a = (u > 1) & (u <= e["steps"][e["chosen"]]["time"]) & (u <= 24)
        assert a.sum() >= 4
        pre.append(fingerprint(v, b, phones))
        post.append(fingerprint(v, a, phones))
        lag.append(np.median(x[a, axis]))
        end.append(u[a].max())
    delta = np.subtract(*pre)
    windows = []
    for lo in (30, 60, 90):
        pool = []
        for offset in (0, 60, 120, 180):
            for key in by_time[e["epoch"] + offset, e["site"]]:
                epoch, _, t, x, v = series[key]
                u = t + (epoch - e["epoch"]) - e["mid"]
                m = (u >= lo) & (u < lo + 30)
                if m.sum() < 4:
                    continue
                z = fingerprint(v, m, phones)
                if z is None:
                    continue
                # One delay axis only. Cross-receiver similarities for each putative continuation.
                distance = abs(np.median(x[m, axis]) - np.array(lag))
                allowed = distance <= 3 + 0.10 * (u[m].min() - np.array(end))
                sim = (np.array(post) * z[::-1]).sum(2).mean(1)
                pool.append(
                    (
                        key,
                        z,
                        sim,
                        allowed,
                        float(u[m].min()),
                        float(u[m].max()),
                        int(m.sum()),
                    )
                )
        w = dict(start=lo, candidates=len(pool), links=[])
        windows.append(w)
        if not pool:
            continue
        sim = np.stack([r[2] for r in pool])
        valid = np.stack([r[3] for r in pool])
        for k in (0, 1):
            if not valid[:, k].any():
                continue
            n = np.where(valid[:, k], sim[:, k], -np.inf).argmax()
            if sim[n, k] <= max(0.0, sim[n, 1 - k]):
                continue
            key, z, _, _, first, last, count = pool[n]
            w["links"].append(
                dict(
                    branch=k,
                    key=key,
                    first=first,
                    last=last,
                    count=count,
                    similarity=sim[n].tolist(),
                    partial=float((1 - 2 * k) * (delta * z[::-1]).sum(1).mean() / 2),
                )
            )
        if len(w["links"]) == 2:
            keys = [tuple(link["key"]) for link in w["links"]]
            assert keys[0] != keys[1]
            z0, z1 = [next(r[1] for r in pool if r[0] == key) for key in keys]
            w["vote"] = float((delta * (z0 - z1)[::-1]).sum(1).mean() / 2)
            assert np.isclose(
                w["vote"], sum(link["partial"] for link in w["links"]), atol=1e-6
            )
    return windows


def replay(events, series):
    by_time = defaultdict(list)
    for k, (epoch, site, *_) in series.items():
        by_time[epoch, site].append(k)
    for e in events:
        e["windows"] = backward(e, series, by_time)
        e["late"] = []
        base = e["steps"][e["chosen"]]["margin"]
        votes = []
        partial = []
        for w in e["windows"]:
            if "vote" in w:
                votes.append(w["vote"])
            if w["links"]:
                partial.append(sum(link["partial"] for link in w["links"]))
            adjustment = float(np.mean(partial)) if partial and e["unresolved"] else 0.0
            shift = float(np.mean(votes)) if votes and e["unresolved"] else 0.0
            e["late"].append(
                dict(
                    until=w["start"] + 30,
                    support=len(votes),
                    margin=base + shift,
                    reverse_control=base - shift,
                    partial=base + adjustment,
                    partial_support=len(partial),
                )
            )


series = {}
counts = collect()
print(counts, len(events), flush=True)
days = set(e["date"] for e in events)
for day in sorted(days):
    risk, state = train(events, days - {day})
    for e in events:
        if e["date"] != day:
            continue
        steps = e["steps"]
        for step, p in zip(steps, risk(steps), strict=True):
            step["risk"] = float(p)
        chosen = next(
            (i for i, step in enumerate(steps) if step["risk"] < state["cutoff"]),
            len(steps) - 1,
        )
        e.update(chosen=chosen, unresolved=steps[chosen]["risk"] >= state["cutoff"])
replay(events, series)
print("Late evidence", sum(e["unresolved"] for e in events), flush=True)


def source(row, m, axis):
    _, site, t, x, v = row
    z = fingerprint(v, m, (0, axis + 1))
    if z is None or np.ptp(t[m]) < 0.001:
        return
    t = t[m]
    y = x[m, axis]
    slope, offset = np.polyfit(t - t.max(), y, 1)
    geom = [
        np.median(y) / 180,
        np.clip(slope * 10, -3, 3),
        min(3, np.std(y - offset - slope * (t - t.max()))),
        np.ptp(t) / 30,
    ]
    return np.array(
        [np.r_[a, axis, h, int(site == "B"), geom] for h, a in enumerate(z)]
    )


# Mutual nearest segment medians on both delays, without acoustic selection.
groups = defaultdict(list)
for key, (epoch, site, t, x, v) in series.items():
    if len(t) >= 4 and stable(dict(date=key[0][:10], site=site)):
        groups[epoch, site].append(key)
rows = []
links = []
for (epoch, site), keys in list(groups.items()):
    for step in (60, 120):
        other = groups.get((epoch + step, site), [])
        if not other:
            continue
        pos, late = [
            np.stack([np.median(series[k][3], axis=0) for k in g])
            for g in (keys, other)
        ]
        d = abs(pos[:, None] - late).max(2)
        for i, j in enumerate(d.argmin(1)):
            if d[:, j].argmin() != i or d[i, j] > 3 + 0.05 * step:
                continue
            if (d[i] <= d[i, j] + 1.5).sum() > 1 or (
                d[:, j] <= d[i, j] + 1.5
            ).sum() > 1:
                continue
            k, l = keys[i], other[j]
            if k[0][:10] != l[0][:10]:
                continue
            a, b = series[k], series[l]
            before = a[2] >= a[2].max() - 24
            if before.sum() < 4:
                continue
            dt = step + b[2] - a[2].max()
            for lo in (30, 60, 90):
                mask = (dt >= lo) & (dt < lo + 30)
                if mask.sum() < 4:
                    continue
                idx = len(links)
                for axis in (0, 1):
                    feat = source(a, before, axis)
                    target = fingerprint(b[4], mask, (0, axis + 1))
                    if feat is None or target is None:
                        continue
                    for x, y in zip(feat, target[::-1]):
                        rows.append((idx, np.r_[x, dt[mask].mean() / 120], y))
                if rows and rows[-1][0] == idx:
                    links.append(
                        dict(
                            day=k[0][:10],
                            a=k,
                            b=l,
                            lo=lo,
                            dt=float(dt[mask].mean()),
                            distance=float(d[i, j]),
                        )
                    )
print("links", len(links), "views", len(rows), flush=True)
ix = np.array([r[0] for r in rows])
X = torch.tensor(np.stack([r[1] for r in rows]), dtype=torch.float32)
Y = torch.tensor(np.stack([r[2] for r in rows]), dtype=torch.float32)
dates = np.array([links[i]["day"] for i in ix])


vectors = {}
training = []
updates = []


def vector(values):
    key = tuple(np.asarray(values, dtype=np.float32))
    assert len(key) == 109 and np.isfinite(key).all()
    return vectors.setdefault(key, len(vectors))


def descriptors(x):
    return [vector(x[:109]), *[format(v, ".9g") for v in x[109:]]]


for r, (idx, x, y) in enumerate(zip(ix, X.numpy(), Y.numpy(), strict=True)):
    training.append([r, idx, dates[r], *descriptors(x), vector(y)])


def score(e, models):
    f, i, j = e["ids"]
    axes = e["axis"]
    prior = []
    for k in (i, j):
        a = series[f, k]
        u = a[2] - e["mid"]
        z = source(a, (u >= -24) & (u < -1), axes)
        if z is None:
            return
        prior.append(z)
    votes = []
    for w in e["windows"]:
        evidence = []
        for link in w["links"]:
            epoch, _, t, _, v = series[tuple(link["key"])]
            dt = t + (epoch - e["epoch"]) - e["mid"]
            m = (dt >= w["start"]) & (dt < w["start"] + 30)
            assert m.sum() == link["count"]
            target = fingerprint(v, m, (0, axes + 1))[::-1]
            x = torch.tensor(
                np.column_stack((np.vstack(prior), np.full(4, dt[m].mean() / 120))),
                dtype=torch.float32,
            )
            if e["unresolved"]:
                pair = f"{Path(f).stem}:{i}:{j}"
                name, train_id = link["key"]
                updates.append(
                    [
                        pair,
                        axes,
                        w["start"],
                        link["branch"],
                        Path(name).stem,
                        train_id,
                        format(x[0, -1].item(), ".9g"),
                        *[
                            value
                            for view in x.numpy()
                            for value in descriptors(view)[:-1]
                        ],
                        vector(target[0]),
                        vector(target[1]),
                    ]
                )
            scores = []
            for pred in [x[:, :109]] + [
                predict(net, x, motion) for motion, net in enumerate(models)
            ]:
                delta = np.subtract(*pred.numpy().reshape(2, 2, 109))
                scores.append(
                    float((1 - 2 * link["branch"]) * (delta * target).sum(1).mean() / 2)
                )
            assert abs(scores[0] - link["partial"]) < 1e-5
            evidence.append(scores)
        if evidence:
            votes.append(np.sum(evidence, axis=0))
    margin = e["steps"][e["chosen"]]["margin"]
    result = margin + (
        np.mean(votes, axis=0) if votes and e["unresolved"] else np.zeros(3)
    )
    assert abs(result[0] - e["late"][-1]["partial"]) < 1e-5
    return dict(
        ids=e["ids"],
        date=e["date"],
        epoch=e["epoch"],
        axis=axes,
        projected=e["flip"],
        strict=e["flip"] and e["observed_change"],
        updated=bool(votes and e["unresolved"]),
        scores=[margin, *result.tolist()],
    )


days = sorted(set(dates) | {e["date"] for e in events})
quality = np.zeros((len(rows), 4))
tested = np.zeros(len(rows), int)
results = []
for day in days:
    mask = dates != day
    models = [fit(X, Y, mask, motion) for motion in (False, True)]
    held = X[~mask]
    tested[~mask] += 1
    reference = normalize(Y[mask].mean(0, keepdim=True))
    for j, p in enumerate(
        [reference, held[:, :109]]
        + [predict(net, held, h) for h, net in enumerate(models)]
    ):
        quality[~mask, j] = (p * Y[~mask]).sum(1).numpy()
    for e in events:
        if e["date"] == day:
            results.append(score(e, models))
assert np.all(tested == 1) and len(results) == len(events) and None not in results
totals = np.stack([np.bincount(ix, weights=c) for c in quality.T], 1)
for i, c in enumerate(totals / np.bincount(ix)[:, None]):
    links[i]["cosine"] = c.tolist()


def export(name, fields, rows):
    with (out / name).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def origin(key):
    file, index = key
    epoch, site, *_ = series[key]
    return [Path(file).stem, index, site, int(epoch)]


def segment(key, mask, phase, branch):
    epoch, site, t, x, _ = series[key]
    for h in np.flatnonzero(mask):
        samples.append(
            [
                pair,
                axis,
                phase,
                branch,
                *origin(key),
                h,
                f"{t[h]:.6f}",
                f"{x[h, 0]:.4f}",
                f"{x[h, 1]:.4f}",
            ]
        )


lookup = {(tuple(e["ids"]), e["axis"]): e for e in events}
margins = []
samples = []
windows = []
for r in results:
    f, i, j = r["ids"]
    axis = r["axis"]
    e = lookup[(tuple(r["ids"]), axis)]
    file = Path(f).stem
    pair = f"{file}:{i}:{j}"
    end = e["steps"][e["chosen"]]["time"]
    margins.append(
        [
            r["date"],
            int(r["projected"]),
            int(r["strict"]),
            int(r["updated"]),
            *[format(v, ".9g") for v in r["scores"]],
            pair,
            file,
            i,
            j,
            e["site"],
            axis,
            int(e["epoch"]),
            e["mid"],
            end,
            int(e["unresolved"]),
        ]
    )
    if not e["flip"]:
        continue
    for branch, k in enumerate((i, j)):
        segment((f, k), np.ones(len(series[f, k][2]), bool), "track", branch)
    for w in e["windows"]:
        windows.append(
            [
                pair,
                axis,
                w["start"],
                w["candidates"],
                len(w["links"]),
                int(r["updated"] and bool(w["links"])),
            ]
        )
        for link in w["links"]:
            key = tuple(link["key"])
            epoch, _, t, *_ = series[key]
            dt = t + (epoch - e["epoch"]) - e["mid"]
            segment(
                key,
                (dt >= w["start"]) & (dt < w["start"] + 30),
                w["start"],
                link["branch"],
            )
export(
    "margins.csv",
    "date fitted observed updated short static acoustic movement pair file i j array axis epoch mid_s decision_s unresolved",
    margins,
)
export(
    "curves.csv",
    "date start mean persistence acoustic movement file_a train_a array_a epoch_a file_b train_b array_b epoch_b dt_s",
    [
        [
            l["day"],
            l["lo"],
            *[format(v, ".9g") for v in l["cosine"]],
            *origin(l["a"]),
            *origin(l["b"]),
            l["dt"],
        ]
        for l in links
    ],
)
export(
    "crossings.csv",
    "pair axis phase branch file train array epoch click offset_s d0_ms d1_ms",
    samples,
)
export("windows.csv", "pair axis start_s candidates accepted applied", windows)

fields = "prior axis receiver site delay slope spread span"
export("training.csv", "view link date " + fields + " horizon target", training)
features = " ".join(
    f"{key}_{branch}_{receiver}"
    for branch in range(2)
    for receiver in range(2)
    for key in fields.split()
)
export(
    "updates.csv",
    "pair axis start_s branch late_file late_train horizon "
    + features
    + " target_0 target_1",
    updates,
)
assert len(training) == 4636 and len({tuple(row[:2]) for row in updates}) == 144
bank = list(vectors)
for start in range(0, len(bank), 560):
    export(
        f"bank-{start // 560:02}.csv",
        "id " + " ".join(f"v{j}" for j in range(109)),
        (
            [j, *(format(v, ".9g") for v in bank[j])]
            for j in range(start, min(start + 560, len(bank)))
        ),
    )
print("Curve bank", len(bank), "late links", len(updates))
