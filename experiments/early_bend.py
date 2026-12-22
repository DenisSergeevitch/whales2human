"""Reproduce T-601. Read only pinned numeric arrays and CSVs."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite, log, log1p
from pathlib import Path
import numpy as np

MANIFEST = "d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d"


def checked(name, digest=None):
    path = args.root / "data" / name
    if sha256(path.read_bytes()).hexdigest() != (digest or pins["data/" + name]):
        raise ValueError(name)
    return path


def table(name, digest=None):
    with checked(name, digest).open(newline="") as f:
        yield from csv.DictReader(f)


def motion(events, when):
    """Pre-onset, recent and future slopes. Read one path at a time."""
    by_path = defaultdict(list)
    for r in events:
        by_path[r["trajectory_id"]].append(r)
    found = {}
    audits = {round: [], int: []}
    for m in table("dswp/trajectory_index.csv"):
        assert float(m["sampling_rate_hz"]) == 25
        with np.load(checked("dswp/" + m["file"]), allow_pickle=False) as archive:
            z = archive["xyz_m"][:, 2].astype(float)
        assert len(z) == int(m["n_samples"]) and np.isfinite(z).all()
        for r in by_path[m["trajectory_id"]]:
            assert all(m[k] == r[k] for k in ("individual_id", "deployment_id", "dive_id"))
            onset, end = float(r["buzz_start_s"]), float(r["buzz_end_s"])
            for f, rows in audits.items():
                indices = [f(t * 25) for t in (onset - 10, onset, end)]
                if min(indices) >= 0 and max(indices) + 250 <= len(z):
                    a, b, c = (slope(z[x:x+250]) for x in indices)
                    rows.append((a, b, c, float(r["pre_buzz_vertical_velocity_m_s"]),
                                 float(r["post_buzz_vertical_velocity_m_s"])))
            i, j = int(onset * 25), int(when(r) * 25)
            if i < 255 or j + 256 > len(z):
                continue
            a, b, c = (slope(w) for w in (z[i-255:i-5], z[j-55:j-5], z[j+6:j+256]))
            if min(abs(a), abs(c)) > 1e-10:
                found[r["event_id"]] = (a, b, int(a * c < 0))
    print("future windows", len(found), "unavailable", len(events) - len(found))
    for f, rows in audits.items():
        a, b, c, pre, post = np.asarray(rows).T
        print("anchor", f.__name__, len(a), "windows")
        for label, v, ref in (("before", a, pre), ("onset", b, post), ("end", c, post)):
            print(label, "same sign", sum(v*ref > 0), "MAE m/s", abs(v-ref).mean())
        print("disagree", sum(b*c < 0), "end matches", sum((b*c < 0) & (c*post > 0)))
    return found


def slope(depth):
    t = (np.arange(len(depth)) - (len(depth) - 1) / 2) / 25
    return t @ (depth - depth.mean()) / (t @ t)


@dataclass
class Case:
    unit: str
    tag: str
    dive: str
    order: int
    key: str
    y: int
    context: list
    cue: float
    extra: tuple


def fit(x, y, w, test, penalty):
    mu = w @ x
    scale = np.sqrt(w @ (x - mu)**2)
    z = (x - mu) / scale
    beta = np.linalg.solve((z.T * w) @ z + penalty * np.eye(z.shape[1]), (z.T * w) @ (y - w @ y))
    return w @ y + ((test - mu) / scale) @ beta, beta[-1] / scale[-1]


def forecast(rows, train=None, penalty=.01):
    """If no external training set, leave each individual out in turn."""
    source = rows if train is None else train
    x = np.array([r.context + [r.cue] for r in source])
    y = np.array([r.y for r in source])
    u = np.array([r.unit for r in source])
    test = np.array([r.context + [r.cue] for r in rows])
    out = np.empty((len(rows), 4))
    for key in sorted(set(u)) if train is None else [None]:
        keep = u != key if key is not None else np.ones(len(source), bool)
        take = ~keep if key is not None else np.ones(len(rows), bool)
        counts = Counter(u[keep])
        w = np.array([1 / (len(counts) * counts[k]) for k in u[keep]])
        out[take, 0] = w @ y[keep]
        out[take, 1], _ = fit(x[keep, :-1], y[keep], w, test[take, :-1], penalty)
        out[take, 2], out[take, 3] = fit(x[keep], y[keep], w, test[take], penalty)
    return out.T


def groups(rows, field):
    d = defaultdict(list)
    for i, row in enumerate(rows):
        d[field(row)].append(i)
    return {k: np.array(d[k]) for k in sorted(d)}


def score(name, rows, train=None, *, penalty=.01, primary=False, predictions=None):
    p = predictions if predictions is not None else forecast(rows, train, penalty)
    const, base, full = np.clip(p[:3], 0, 1)
    y = np.array([r.y for r in rows])
    by = groups(rows, lambda r: r.unit)
    dives = groups(rows, lambda r: (r.tag, r.dive))
    err = np.column_stack((y, (const-y)**2, (base-y)**2, (full-y)**2))
    unit = np.array([err[ix].mean(0) for ix in by.values()])
    gain = unit[:, 2] - unit[:, 3]
    print(name, "train", len(train) if train else "cross-fit", "test", len(rows),
          "changes", y.sum(), "units tags dives", len(by), len({r.tag for r in rows}), len(dives))
    print("persistence constant base full", unit.mean(0), "pooled", err.mean(0))
    print("gain %.10f relative %.8f" % (gain.mean(), gain.mean() / unit[:, 2].mean()),
          "raw slope range", p[3].min(), p[3].max())
    if writer:
        for i, r in enumerate(rows):
            writer.writerow([name, r.unit, r.tag, r.dive, r.order, r.key, r.y, r.cue,
                             const[i], base[i], full[i], *err[i, 2:]])
    if not primary:
        return p
    weights = np.empty(len(rows))
    for n, (k, ix) in enumerate(by.items()):
        weights[ix] = 1 / (len(ix) * len(by))
        print(k, len(ix), y[ix].sum(), "base full gain slope",
              *("%.9f" % v for v in (*unit[n, 2:], gain[n], p[3, ix[0]])))
    impact = weights * (err[:, 2] - err[:, 3])
    print("help hurt tie", *(int(sum(b)) for b in (impact > 0, impact < 0, impact == 0)))
    for i in (impact.argmax(), impact.argmin()):
        r = rows[i]
        print("case", r.key, r.tag, r.dive, r.order, r.y, base[i], full[i], impact[i])
    drop = (gain.sum() - gain) / (len(gain) - 1)
    boot = np.random.default_rng(590).choice(gain, (10000, len(gain))).mean(1)
    print("drop range", drop.min(), drop.max(), "bootstrap", np.quantile(boot, [.025, .975]))
    rng = np.random.default_rng(20261221)
    losses = np.zeros(9999)
    for ix in dives.values():
        ix = np.array(sorted(ix, key=lambda i: rows[i].order))
        choices = []
        for s in range(len(ix)):
            delta = shift(rows, ix, s)
            f = np.clip(p[2, ix] + p[3, ix] * delta, 0, 1)
            choices.append(weights[ix] @ (f - y[ix])**2)
        losses += np.array(choices)[rng.integers(len(ix), size=len(losses))]
    print("rotation tail", 1 + sum(losses <= unit[:, 3].mean() + 1e-12), "/ 10000")
    return p


def split_motion(rows, p):
    same = np.array([r.extra[1] for r in rows])
    for name, take in (("steady", same), ("other", ~same)):
        score(name, [r for i, r in enumerate(rows) if take[i]], predictions=p[:, take])


def shift(rows, ix, offset):
    h = np.array([rows[i].cue for i in ix])
    return np.abs(h) * np.roll(np.sign(h), offset) - h


def main():
    events = list(table("dswp/buzz_events.csv"))
    clicks = defaultdict(dict)
    for c in table("dswp/buzz_clicks.csv"):
        n = int(c["click_index"])
        if n <= 11:
            t = clicks[c["event_id"]]
            assert n not in t
            t[n] = float(c["click_time_from_buzz_start_s"])
    prefix = {}
    for key, t in clicks.items():
        if set(t) != set(range(1, 12)):
            continue
        gaps = np.diff([t[i] for i in range(1, 12)])
        if np.all(gaps > 0):
            a, b = np.median((1 / gaps).reshape(2, 5), axis=1)
            prefix[key] = (t[11], t[11] - t[1], a, b)
    print("events and prefixes", len(events), len(prefix))

    def cases(paths=None):
        for r in events:
            key = r["event_id"]
            if key not in prefix:
                continue
            _, span, a, b = prefix[key]
            k = int(r["buzz_order_in_dive"])
            if paths is None:
                s = float(r["vertical_direction_before"])
                after = float(r["vertical_direction_after"])
                v = float(r["pre_buzz_vertical_velocity_m_s"])
                if abs(s) != 1 or abs(after) != 1 or not isfinite(v):
                    continue
                y, recent, extra = int(s != after), [], ()
            else:
                if key not in paths:
                    continue
                v, u, y = paths[key]
                s, recent, extra = np.sign(v), [u, abs(u)], (span, u*v > 0)
            x = [s, v, abs(v), *recent, log1p(k), log(span), log(min(a, b)), log(max(a, b))]
            yield Case(r["individual_id"], r["deployment_id"], r["dive_id"], k,
                       key, y, x, log(b/a), extra)

    score("labels", list(cases()))
    if args.tables_only:
        return
    paths = motion([r for r in events if r["event_id"] in prefix],
                   lambda r: float(r["buzz_start_s"]) + prefix[r["event_id"]][0])
    rows = list(cases(paths))
    p = score("future", rows, primary=True)
    flipped = p.copy()
    flipped[2] -= 2 * p[3] * np.array([r.cue for r in rows])
    score("swapped", rows, predictions=flipped)
    split_motion(rows, p)
    span = np.array([r.extra[0] for r in rows])
    print("seconds to 11, min median max", np.quantile(span, [0, .5, 1]))
    mask = span <= 1
    score("short", [r for i, r in enumerate(rows) if mask[i]], predictions=p[:, mask])
    # Post-score influence audit. Keep the full result above.
    def shortest(r):
        t = clicks[r.key]
        return min(t[j + 1] - t[j] for j in range(1, 11))

    for name, keep in [
        ("omit_one", lambda r: r.key != "B03174"),
        ("no_sub_ms", lambda r: shortest(r) >= .001),
        ("omit_two", lambda r: r.key not in {"B03174", "B02707"}),
    ]:
        mask = np.array([keep(r) for r in rows])
        subset = [r for i, r in enumerate(rows) if mask[i]]
        print(name, "excluded", [r.key for r in rows if not keep(r)])
        if name == "omit_one":
            score("score_only", subset, predictions=p[:, mask])
        score(name, subset)
    # Same rows and weights. Remove all acoustic terms from the reference.
    for r in rows:
        r.context = r.context[:-3]
    movement = forecast(rows)[1]
    err = (np.clip(movement, 0, 1) - np.array([r.y for r in rows]))**2
    print("motion and order only", np.mean([err[ix].mean() for ix in groups(rows, lambda r: r.unit).values()]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing data/")
    parser.add_argument("--tables-only", action="store_true", help="omit trajectory checks")
    parser.add_argument("--details", type=Path, help="new local TSV for all forecasts")
    args = parser.parse_args()
    pins = {r["path"]: r["sha256"] for r in table("manifest.csv", MANIFEST)}
    np.set_printoptions(precision=10)
    writer = None
    if args.details:
        output = args.details.open("x", newline="")
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow("variant unit tag dive order key y cue constant base full base_loss full_loss".split())
    main()
    if writer:
        output.close()
