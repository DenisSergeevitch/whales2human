"""Refit after the first recorded slow click. See after-plan.md for decisions."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import decisions as d
import numpy as np

TRIALS = 1000


def fit(x, y):
    """One path or a batch, degrees per minute, with the original error floor."""
    assert len(x) >= 4
    u = (x-x.mean())/60
    length = u@u
    slope = (y@u)/length
    resid = y-y.mean(axis=-1, keepdims=True)-slope[..., None]*u
    scale = np.maximum((resid**2).sum(axis=-1)/(len(x)-2), .05**2)
    error = np.sqrt(2*scale/length)
    return slope, error, np.clip(slope/error, -3, 3)


def coverage(cases, lengths):
    strict = [c.x > c.t for c in cases]
    whole = [(c.x-30 >= c.t+.005) & (c.x+30 <= lengths[c.name]) for c in cases]
    prior = [(c.x+30 <= c.t-.005) & (c.x-30 >= 0) for c in cases]
    g = np.array([v.sum() >= 4 for v in strict])
    h = np.array([v.sum() >= 4 for v in whole])
    assert np.all(g >= h)
    groups = dict(G=np.flatnonzero(g), H=np.flatnonzero(h))
    print("centres after t (0,1,2,3,4+):",
          *np.bincount([min(4, int(v.sum())) for v in strict], minlength=5))
    print("group season pairs tracks bouts files dates weeks")
    for key, ix in groups.items():
        for year in (2022, 2024, 0):
            rows = [cases[i] for i in ix if not year or cases[i].year == year]
            print(key, year or "all", len(rows), len({c.key for c in rows}),
                  len({(c.name, c.bout) for c in rows}), len({c.name for c in rows}),
                  len({c.day for c in rows}), len({c.week for c in rows}))
    ix = groups["G"]
    print("G straddling, past file, no earlier or equal centre:",
          sum(int(cases[i].x[strict[i]][0]-30 < cases[i].t) for i in ix),
          sum(int(cases[i].x[-1]+30 > lengths[cases[i].name]) for i in ix),
          sum(int(strict[i].all()) for i in ix))
    return groups, dict(G=strict, H=whole, prior=prior)


def donors(rows, z):
    """Other-day alternatives must also be fits on the selected later part."""
    clock = np.array([a.minute(c.name) for c in rows])
    angle = np.array([c.bearing for c in rows])
    pools = [np.flatnonzero((abs(clock-t) > 4320) & (abs(a.wrap(angle-b)) < 20))
             for t, b in zip(clock, angle)]
    sizes = np.array(list(map(len, pools)))
    print("other-day pool min / max / empty", sizes.min(), sizes.max(), sum(sizes == 0))
    if sizes.min() == 0:
        return None
    draw = a.rng(1).integers(0, sizes, size=(2000, len(rows)))
    return np.column_stack([z[v[draw[:, i]]] for i, v in enumerate(pools)])


def reference(sides, samples):
    with np.errstate(divide="ignore", invalid="ignore"):
        return (sides @ samples.T)/abs(samples).sum(axis=1)


def observed(name, rows, z, samples=None):
    side = np.array([c.side for c in rows])
    weeks = np.array([c.week for c in rows])
    assert len(set(weeks)) >= 2
    score, ci, ok = a.Weeks(weeks, 4000).evaluate(side, z)
    assert ok
    p = None
    if samples is not None:
        null = reference(side, samples)
        if np.isfinite(null).all():
            p = (1+np.count_nonzero(abs(null-null.mean()) >= abs(score-null.mean())))/2001
    oriented = side*z
    print(name, len(rows), len(set(weeks)), *(int(q.sum()) for q in
          (oriented > 0, oriented < 0, oriented == 0)), f"{score:+.6f} {ci[0]:+.6f} {ci[1]:+.6f}",
          "-" if p is None else f"{p:.6f}")
    return score, ci, p


def earlier(cases, indices, masks):
    selected = [i for i in indices if masks["prior"][i].sum() >= 2]
    rows = [cases[i] for i in selected]
    keys = [c.week for c in rows]
    print("H with earlier coverage, pairs tracks files dates weeks",
          len(rows), len({c.key for c in rows}), len({c.name for c in rows}),
          len({c.day for c in rows}), len(set(keys)))
    if len(set(keys)) < 2:
        print("Earlier slope unsupported")
        return False

    def slope(i, name):
        c = cases[i]
        s = masks[name][i]
        # With two centres only the raw slope is defined. No error is needed.
        u = (c.x[s]-c.x[s].mean())/60
        return (u @ c.y[s])/(u @ u)
    delta = np.array([cases[i].side*(slope(i, "H")-slope(i, "prior")) for i in selected])
    book = a.Weeks(keys, 4000)
    means = ((delta @ book.grp) @ book.freq)/(book.grp.sum(axis=0) @ book.freq)
    bounds = np.quantile(means, [.025, .975])
    print("Oriented later minus earlier, degrees/min:",
          *(f"{q:+.6f}" for q in [delta.mean(), *bounds]))
    return bounds[0] > 0


def histories(cases, groups, masks, z, sets):
    print("observed pairs weeks positive negative zero score low high other-day-p")
    supported = []
    for name, ix in groups.items():
        rows = [cases[i] for i in ix]
        _, ci, p = observed(name, rows, z[name], sets[name])
        supported.append(ci[0] > 0 and p is not None and p <= .05)
    ix = groups["G"]
    rows = [cases[i] for i in ix]
    observed("G-full", rows, np.array([c.z for c in rows]))
    weeks = np.array([c.week for c in rows])
    for year in (2022, 2024):
        use = [i for i, c in enumerate(rows) if c.year == year]
        value, _, _ = observed("G-"+str(year), [rows[i] for i in use], z["G"][use])
        supported.append(value > 0)
    omitted = []
    for key in sorted(set(weeks)):
        keep = weeks != key
        v = z["G"][keep]
        omitted.append(v @ np.array([c.side for c in rows])[keep]/abs(v).sum())
    print("G leave-one-week-out", f"{min(omitted):+.6f} {max(omitted):+.6f}")
    supported.append(min(omitted) > 0)
    counts = Counter(weeks)
    busiest = min(counts, key=lambda w:(-counts[w], w))
    first = {}
    for j in sorted(range(len(rows)), key=lambda j:(rows[j].t, rows[j].bout)):
        first.setdefault(rows[j].key, j)
    once = sorted(first.values())
    observed("G-first", [rows[i] for i in once], z["G"][once])
    supported.append(earlier(cases, groups["H"], masks))
    print("Recorded direction clears every planned guard:", all(supported))
    return {"minus-week": np.flatnonzero(weeks != busiest), "first": np.array(once)}


def design(rng, share, size):
    side = np.empty((TRIALS, size))
    noise = np.zeros_like(side)
    assigned = np.empty_like(side, dtype=bool)
    for i in range(TRIALS):
        side[i] = rng.choice([-1, 1], size)
        assigned[i] = rng.random(size) < share
        noise[i, assigned[i]] = rng.normal(size=assigned[i].sum())
    return side, assigned, noise


def imposed(z, side, assigned, noise):
    return np.where(assigned, np.clip(side*abs(z)+noise, -3, 3), z)


def angular(cases, ix, masks, side, assigned, noise):
    """Identical angular intervention for the two fits of each pair."""
    full = np.empty_like(side)
    post = np.empty_like(side)
    warnings = np.zeros_like(assigned)
    for j, i in enumerate(ix):
        c = cases[i]
        m, e, _ = fit(c.x, c.y)
        delta = np.where(assigned[:, j], side[:, j]*abs(m)-m + noise[:, j]*e, 0.)
        path = c.y + delta[:, None]*np.maximum(c.x-c.t, 0)/60
        full[:, j] = fit(c.x, path)[2]
        sel = masks[i]
        post[:, j] = fit(c.x[sel], path[:, sel])[2]
        gap = abs(a.wrap(c.caller-path.mean(axis=1)))
        bad = (abs(np.diff(path, axis=1)).max(axis=1) >= 3) | (gap < 15) | (gap > 165)
        warnings[:, j] = assigned[:, j] & bad
    return full, post, warnings


def simulations(cases, groups, masks, z, sets, subsets):
    weeks = np.array([c.week for c in cases])
    whole = np.array([fit(c.x, c.y)[2] for c in cases])
    published = np.array([c.z for c in cases])
    w = np.array([a.fraction(c.x, c.t) for c in cases])
    gen = a.rng(3626)
    print("share fit pairs hits invalid Wilson-low high (500 draws)")
    print("changes: later-only full-only hit-difference MC-low high")
    print("two gates: positive-interval towards away small open invalid towards-Wilson")
    for share in (0, .1, .2, .3):
        side, assigned, noise = design(gen, share, len(cases))
        target = imposed(published, side, assigned, noise)
        timed = published + w*(target-published)

        def report(label, ix, values):
            s, lo, hi, ok = d.intervals(a.Weeks(weeks[ix]), side[:, ix], values)
            stats, flags = a.aggregate(s, (lo, hi), ok)
            print(f"{share:.1f}", label, len(ix), stats["hits"], stats["invalid"],
                  *(f"{n:.4f}" for n in stats["wilson"]))
            return flags, stats["wilson"]

        def difference(label, full, post):
            diff = post.astype(float)-full
            half = 1.96*diff.std(ddof=1)/np.sqrt(TRIALS)
            gain = diff.mean()
            print("change", label, int((diff > 0).sum()), int((diff < 0).sum()),
                  f"{gain:+.4f} {gain-half:+.4f} {gain+half:+.4f}")
            return gain, gain-half

        report("original-timed", np.arange(len(cases)), timed)
        for name, ix in groups.items():
            sd, mark, eps = side[:, ix], assigned[:, ix], noise[:, ix]
            later = imposed(z[name], sd, mark, eps)
            if name == "G":
                old, _ = report("G-timed", ix, timed[:, ix])
            std, _ = report(name+"-own-scale", ix, later)
            if name == "G":
                difference("own-scale", old, std)
                if sets[name] is not None:
                    gated, _ = d.classify(a.Weeks(weeks[ix], 4000), sd, later,
                                         reference(sd, sets[name]))
                    print("two gates", *(gated[k] for k in
                          ("positive_intervals", "towards", "away", "no_strong", "open", "invalid")),
                          *(f"{q:.4f}" for q in gated["towards_wilson"]))
                else:
                    print("two gates unsupported", TRIALS)
            full, post, bad = angular(cases, ix, masks[name], sd, mark, eps)
            f, _ = report(name+"-angular-full", ix, full)
            p, limits = report(name+"-angular-later", ix, post)
            delta, low = difference(name, f, p)
            if name != "G":
                continue
            if share == 0:
                null_upper = limits[1]
            for key, keep in subsets.items():
                l, _ = report(key+"-full", ix[keep], full[:, keep])
                r, _ = report(key+"-later", ix[keep], post[:, keep])
                change, _ = difference(key, l, r)
                if share == .2 and key == "minus-week":
                    robust_gain = change
            if share == .2:
                print("G flagged changes / assigned:", int(bad.sum()), int(mark.sum()))
                lf, _ = report("restored-full", ix, np.where(bad, whole[ix], full))
                lp, _ = report("restored-later", ix, np.where(bad, z[name], post))
                difference("restored", lf, lp)
                print("Primary gain clears all checks:",
                      bool(delta >= .10 and low > 0 and robust_gain > 0 and null_upper < .10))
                print("Primary later lower Wilson limit at least .80:", bool(limits[0] >= .80))


def main(data):
    a.validate(data)
    cases, _, _, lengths, _ = a.assemble(data)
    groups, masks = coverage(cases, lengths)
    z, sets = {}, {}
    for name, ix in groups.items():
        rows = [cases[i] for i in ix]
        fits = [fit(cases[i].x[masks[name][i]], cases[i].y[masks[name][i]]) for i in ix]
        z[name] = np.array([f[2] for f in fits])
        sets[name] = donors(rows, z[name])
    subsets = histories(cases, groups, masks, z, sets)
    simulations(cases, groups, masks, z, sets, subsets)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[1]).resolve())
