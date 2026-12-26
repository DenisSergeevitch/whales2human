"""T02 #2884. Hold back one second of voice labels. See plan.md."""
import csv
import hashlib
import importlib.util
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
S, STEP = 1_000_000, 200_000
DEV = "106a 114b 119a 061b 078a 085a 090b".split()
TEST = "091a 097a 100a 103a 115b 133a 134a".split()
ALT = ["091b", "097a", "100b", *TEST[3:]]
BANDS = [(0, STEP), (STEP, 4*STEP), (4*STEP, S)]
PAIRS = ["BP", "CA", "BR"]


def pin(file, digest):
    if hashlib.sha256(file.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise ValueError(file.name)
    return file


# Reuse the original input checks, old clock, pressure and Newton fit.
path = pin(EXP / "marked_grid.py",
           "80df7c720d20346a0d151e8d830b03360f012e7754f4fdd1fbe07b7ac0e4a307")
spec = importlib.util.spec_from_file_location("marked_grid", path)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def metadata(root):
    dep = pin(EXP / "behaviour-labels" / "deployments.csv",
              "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    with dep.open() as f:
        bounds = {r["tag"][5:]: (old.us(r["on_whale_s"]), old.us(r["off_whale_s"]))
                  for r in csv.DictReader(f)}

    def pulse(x):
        return old.us(x) if x and 0 < float(x) < 20 else None

    with old.checked(root / old.MARKS, old.PIN).open(encoding="utf-8-sig") as f:
        ipi = {i: [pulse(r[f"IPI{j}"]) for j in range(1, 41)]
               for i, r in enumerate(csv.DictReader(f), 2)}
    return bounds, ipi


def flags(values, ref):
    v = [0, 0, 0]  # different, similar, unknown
    for x in values:
        if ref is None or x is None:
            v[2] = 1
        else:
            v[int(abs(x-ref) <= 100_000)] = 1
    return tuple(v)


OPTIONS = np.array(list(product([0, 1], repeat=3)))


def composition(clicks, ref, k):
    """Probability of each flag combination in a uniform k-subset."""
    m = len(clicks)
    labels = Counter(flags([v], ref) for _, v in clicks)
    sizes = [labels[key] for key in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    p = np.zeros(8)
    for i in range(min(sizes[0], k)+1):
        for j in range(min(sizes[1], k-i)+1):
            h = k-i-j
            if h <= sizes[2]:
                f = 4*(i > 0)+2*(j > 0)+(h > 0)
                p[f] += comb(sizes[0], i)*comb(sizes[1], j)*comb(sizes[2], h)
    assert p.sum() == comb(m, k)
    p /= p.sum()
    return p


def recent(t, starts, clicks, ref):
    """No recent labels, row IDs or grouping of clicks into series."""
    counts = tuple(min(5, sum(lo <= t-u < hi for u, _, _ in clicks)) for lo, hi in BANDS)
    openings = [v for u, v in starts if STEP <= t-u < 4*STEP]
    context = (*counts, int(counts[1] > 0), int(any(t-u < STEP for u, _ in starts)),
               int(any(t-u >= 4*STEP for u, _ in starts)))
    use = [v for u, v, _ in clicks if STEP <= t-u < 4*STEP and v is not None and ref is not None]
    b = (min(5, len(use)), min(5, sum(abs(v-ref) > 100_000 for v in use)), int(ref is not None))
    gaps = [v for u, v, g in clicks if STEP <= t-u < 4*STEP and g]
    band = [(u, v) for u, v, _ in clicks if STEP <= t-u < 4*STEP]
    p = composition(band, ref, len(openings))
    return dict(assignment=tuple(p), expected=tuple(p @ OPTIONS),
                any=flags([v for _, v in band], ref),
                first=flags([v for u, v in band if u == band[0][0]], ref),
                last=flags([v for u, v in band if u == band[-1][0]], ref),
                context=context, pulse=b, U=(int(bool(openings)),),
                V=flags(openings, ref), G=flags(gaps, ref), F=(int(bool(gaps)),))


def stream(name, calls, on, off, ipi, trace, offset, audit, flow):
    may = name.startswith("sw")
    day = name[2:5] if may else name
    a = sorted((r for r in calls if on <= r.t < off), key=lambda r: (r.t, r.row))
    flow["excluded starts"] += len(calls)-len(a)
    flow["kept starts"] += len(a)
    times = [r.t for r in a]
    w = [r for r in a if r.wearer]
    ws = [r.t for r in w]
    flow["wearer starts"] += len(ws)
    by_rec = defaultdict(list)
    flat = []
    for r in a:
        by_rec[r.rec].append(r.t)
        for j, u in enumerate(r.clicks):
            flat.append((u, None if may else ipi[r.row][j], r.wearer))
    flat.sort(key=lambda r: r[0])
    ct = [u for u, _, _ in flat]
    flat = [(u, v, j == 0 or u-ct[j-1] >= 608928, role)
            for j, (u, v, role) in enumerate(flat)]
    prior = []
    for i, anchor in enumerate(w):
        at = anchor.t
        if not may and ipi[anchor.row][0] is not None:
            prior.append(ipi[anchor.row][0])
        ref = median(prior) if len(prior) >= 3 else None
        gap = at-ws[i-1] if i else 10*S
        first = at + S
        for t in range(first+(offset-first) % STEP, at+8*S+1, STEP):
            cut = t-S
            if bisect_right(ws, cut) != i+1:
                flow["anchor superseded"] += 1
                continue
            if t+STEP > off:
                flow["edge"] += 1
                continue
            left, end = bisect_left(times, t-8*S), bisect_right(times, cut)
            n = i+1-bisect_left(ws, t-8*S)
            age = t-at
            h = (1, *(int(k == min(13, (age-S)//(S//2))) for k in range(14)),
                 min(gap, 10*S)/(10*S), int(i > 0 and abs(age-gap) <= S//2),
                 min(5, n), min(5, end-left-n))
            rows = a[end:bisect_right(times, t)]
            pts = flat[bisect_right(ct, cut):bisect_right(ct, t)]

            def blind(new_rows, new_pts):
                return recent(t, [(r.t, None if may else ipi[r.row][0]) for r in new_rows],
                              [(u, v, g) for u, v, g, _ in new_pts], ref)

            z = blind(rows, pts)
            if audit and (rows or pts):
                # Every start strictly after the cutoff may switch identities.
                # Recompute the anchor index on this edited prefix as well.
                changed = [old.Mark(r.rec, r.row, r.tag, not r.wearer, r.clicks) for r in rows]
                other_ws = ws[:i+1] + [r.t for r in changed if r.wearer]
                assert bisect_right(other_ws, cut) == i+1
                assert blind(changed, [(u, v, g, not b) for u, v, g, b in pts]) == z
                flow["flipped"] += 1
            # Everything below is privileged or for evaluation only.
            own = [int(any(lo <= t-r.t < hi and r.wearer for r in rows)) for lo, hi in BANDS]
            own_click = [min(5, sum(lo <= t-u < hi and b for u, _, _, b in pts))
                         for lo, hi in BANDS]
            other = int(any(STEP <= t-r.t < 4*STEP and not r.wearer for r in rows))
            y = int(bisect_right(ws, t+STEP) > bisect_right(ws, t))
            bracket = any(t+STEP <= u <= t+10*S for u in by_rec[anchor.rec])
            stale = int(bisect_right(times, t-6*STEP) > bisect_right(times, t-9*STEP))
            yield dict(z, H=h, WN=(own[1], other), Q=(*own, *own_click), stale=(stale,),
                       motion=old.motion(trace, t), y=y, day=day, time=t, row=anchor.row,
                       clip=name, kept=not any(own), bracket=bracket)


def data(source, tags, offset=0, bad=(), audit=False):
    (groups, limits, traces), (bounds, ipi) = source
    flow = Counter()
    rows = []
    for name, calls in sorted(groups.items()):
        may = name.startswith("sw")
        if (name[2:5] if may else name) not in tags:
            continue
        on, off = (0, limits[name]) if may else bounds[name]
        kept = [r for r in calls if r not in bad]
        flow["disputed"] += len(calls) - len(kept)
        rows.extend(stream(name, kept, on, off, ipi, traces.get(name), offset, audit, flow))
    print("flow", *tags, "offset", offset, sorted(flow.items()))
    d = {k: np.asarray([r[k] for r in rows]) for k in rows[0]}
    d["C"] = np.column_stack((d["H"], d["context"]))
    d["B"] = np.column_stack((d["C"], d["pulse"]))
    for label, base, extra in (("A", "C", "U"), ("P", "B", "V"), ("R", "B", "WN"),
                               ("L", "C", "WN"), ("O", "B", "U"), ("T", "C", "stale"),
                               ("J", "B", "G"), ("K", "B", "F")):
        d[label] = np.column_stack((d[base], d[extra]))
    return d


def fit(d, names="HCABPROLTJK", mask=slice(None), motion=False):
    return {k: old.fit(matrix(d, k, motion)[mask], d["y"][mask]) for k in names}


def matrix(d, k, motion):
    return np.column_stack((d[k], d["motion"])) if motion else d[k]


def losses(d, betas, motion=False):
    out = {}
    for k, b in betas.items():
        z = matrix(d, k, motion) @ b
        out[k] = np.logaddexp(0, z) - z*d["y"]
    return out


def daily(d, x, mask=None):
    days = d["day"]
    if mask is None:
        mask = np.ones(len(days), bool)
    return np.array([x[(days == k) & mask].mean()*1000 for k in sorted(set(days[mask]))])


def gains(d, l, pairs=PAIRS, mask=None):
    return np.array([daily(d, l[a]-l[b], mask) for a, b in pairs])


def fmt(x):
    return " ".join(f"{v:+.6f}" for v in x)


def panel(d, l, title, pairs=PAIRS):
    print(title, "gain per 1000", *pairs)
    y, u = d["y"], d["U"][:, 0]
    score = gains(d, l, pairs)
    support = 0
    print("date ticks positives cues hits eligible_before_delay added_positives gains")
    for i, k in enumerate(sorted(set(d["day"]))):
        m = d["day"] == k
        support += int(y[m].sum() >= 10 and u[m].sum() >= 10)
        print(k, m.sum(), y[m].sum(), u[m].sum(), y[m]@u[m],
              d["kept"][m].sum(), y[m & ~d["kept"]].sum(), fmt(score[:, i]))
    print("total", len(y), sum(y), u.sum(), y@u, "support", support, "mean", fmt(score.mean(1)))
    print("loss per 1000", *(f"{k}={daily(d,x).mean():.6f}" for k, x in l.items()))
    for k, a in zip("WNdsl", np.column_stack((d["WN"], d["V"])).T):
        print(k, "ticks, hits", a.sum(), a@y)
    for a, b in pairs:
        cost = l[b]-l[a]
        i = np.argmax(cost)
        print("largest loss", a+b, d["clip"][i], d["time"][i], "anchor line", d["row"][i],
              "label", y[i], "flags", *d["V"][i], f"cost {cost[i]:.6f}")


def uncertainty(test, l):
    score = gains(test, l)
    n = score.shape[1]
    p = np.array([sum(comb(n, k) for k in range(sum(a > 0), n+1))/2**n for a in score])
    order = p.argsort()
    adjusted = np.minimum(1, np.maximum.accumulate(p[order]*[3, 2, 1]))[order.argsort()]
    ids = np.random.default_rng(794).integers(0, n, (20_000, n))
    for k, a, raw, adj in zip(PAIRS, score, p, adjusted):
        boot = np.quantile(a[ids].mean(1), [.025, .975])
        print(k, "positive", sum(a > 0), f"sign {raw:.7f} Holm {adj:.7f} sd {a.std(ddof=1):.6f}",
              "date bootstrap", fmt(boot), "omit each", fmt((a.sum()-a)/(n-1)))


def diagnostic(d, l, betas):
    y, u = d["y"], d["U"][:, 0]
    print("pulse class to roles (ticks can overlap): ticks hits W-only N-only both")
    w, n = d["WN"].T
    for col in d["V"].T:
        print(col.sum(), col@y, col@(w*(1-n)), col@(n*(1-w)), col@(n*w))
    for k, z in [("recent wearer", ~d["kept"]), ("eligible originally", d["kept"]),
                 ("later REC", d["bracket"]), ("unbracketed", ~d["bracket"])]:
        print(k, z.sum(), y[z].sum(), len(set(d["day"][z])),
              "within", fmt(gains(d, l, mask=z).mean(1)),
              "contribution", fmt(gains(d, {k: x*z for k, x in l.items()}).mean(1)))
    for field, other in (("U", "F"), ("V", "G")):
        diff = (d[field] != d[other]).any(1)
        print(field, "gap disagreements, hits", sum(diff), y[diff].sum())
    # Every other row is used once over the nonzero cyclic shifts.
    groups = defaultdict(list)
    for i in np.flatnonzero(u):
        groups[d["day"][i], d["context"][i, 1]].append(i)
    altered = l["P"].copy()
    mobile = np.zeros(len(y), bool)
    for ix in groups.values():
        if len(ix) <= 1:
            continue
        v = d["V"][ix]
        if np.all(v == v[0]):
            continue
        mobile[ix] = True
        z = (d["B"][ix] @ betas["P"][:-3])[:, None] + (v @ betas["P"][-3:])[None, :]
        loss = np.logaddexp(0, z) - z*y[ix, None]
        np.fill_diagonal(loss, 0)
        altered[ix] = loss.sum(1)/(len(ix)-1)
    print("rotation mobile ticks and hits", mobile.sum(), mobile@y,
          "B to rotated P and cost vs P",
          fmt([daily(d, l["B"]-altered).mean(), daily(d, altered-l["P"]).mean()]))


def reproduce(raw):
    train, test = [old.clocks(raw, tags) for tags in (DEV, TEST)]
    y = np.array([r.y for r in train])
    yy = np.array([r.y for r in test])
    x, xx = old.design(train), old.design(test)
    loss = []
    for k in ["base", "full"]:
        z = xx[k] @ old.fit(x[k], y)
        loss.append(np.logaddexp(0, z)-yy*z)
    day = np.array([r.day for r in test])
    value = daily(dict(day=day), loss[0]-loss[1]).mean()
    print("#794", len(train), y.sum(), len(test), yy.sum(), sum(r.cue for r in test),
          f"{value:.6f}")
    assert (len(train), y.sum(), len(test), yy.sum(), round(value, 3)) == (16789, 675, 4235, 152, 1.131)


def main(root):
    raw = old.read(root)
    reproduce(raw)
    source = raw, metadata(root)
    train = data(source, DEV, audit=True)
    test = data(source, TEST, audit=True)
    may = data(source, old.MAY, audit=True)
    beta = fit(train)
    print("training restored, hits", sum(~train["kept"]), train["y"][~train["kept"]].sum())
    print("training ticks, labels, cues, hits", len(train["y"]), train["y"].sum(),
          train["U"].sum(), train["y"]@train["U"][:, 0])
    for k, count in zip("APR", (1, 3, 2)):
        print(k, "added slopes", fmt(beta[k][-count:]))
    l = losses(test, beta)
    panel(test, l, "held-out", PAIRS + ["OP", "CT", "JP", "KO", "CL"])
    uncertainty(test, l)
    diagnostic(test, l, beta)
    ml = losses(may, {k: beta[k] for k in "HCAL"})
    panel(may, ml, "May", ["CA", "CL"])
    for k in sorted(set(may["day"])):
        m = may["day"] == k
        vals = np.array([gains(may, ml, ["CA", "CL"], m & (may["clip"] != c)).mean(1)
                         for c in sorted(set(may["clip"][m]))])
        print("omit clip", k, "CA CL min", fmt(vals.min(0)), "max", fmt(vals.max(0)))
    selected = fit(train, "CA", train["kept"])
    for label, d in [("S19A", test), ("May", may)]:
        print("selection-only refit", label, "CA by day", fmt(gains(
            d, losses(d, selected), ["CA"], d["kept"])[0]))
    print("sensitivity BP CA BR")
    for label, args in [("offset", (TEST, 100_000)), ("alternate", (ALT,))]:
        v = data(source, *args)
        print(label, fmt(gains(v, losses(v, beta)).mean(1)))
    for k in DEV:
        b = fit(train, "BCAPR", train["day"] != k)
        print("omit train", k, fmt(gains(test, losses(test, b)).mean(1)))
    motion = fit(train, "BCAPR", motion=True)
    print("motion missing", *(int(d["motion"][:, -1].sum()) for d in (train, test)),
          fmt(gains(test, losses(test, motion, True)).mean(1)))
    bad = old.disputes({**raw[0], **old.extra_sheets(root, raw[0])})
    a, b = (data(source, tags, bad=bad) for tags in (DEV, TEST))
    print("disputed refit", len(b["y"]), b["y"].sum(),
          fmt(gains(b, losses(b, fit(a, "BCAPR"))).mean(1)))
    challenge(train, test, old.fit)
    print("post hoc")
    for d, tag in [(test, "test"), (may, "May"), (data(source, TEST, 100_000), "offset")]:
        for day in (old.MAY if tag == "May" else [None]):
            sub = d if day is None else {k: vals[d["day"] == day] for k, vals in d.items()}
            alternatives(sub, train, tag if day is None else day)
            if tag != "May":
                pooled(train, sub, beta)
            if tag == "offset":
                challenge(train, sub, old.fit, pulse_only=True)


def alternatives(d, train, tag):
    """Post-score diagnostic. Cross the training and issue policies."""
    m = d["kept"]
    y = d["y"]
    print(tag, "restored ticks, hits", sum(~m), sum(y[~m]))
    for i in np.flatnonzero(~m & (y == 1)):
        print("restored hit", d["clip"][i], d["time"][i], d["row"][i])
    for policy, select in [("restricted", train["kept"]), ("all", slice(None))]:
        b = fit(train, "CA", select)
        l = losses(d, b)
        x = l["C"] - l["A"]
        print("fit", policy, f"slope {b['A'][-1]:+.6f}", "gain restricted, all, restored",
              fmt([daily(d, x, sub).mean() for sub in (m, None, ~m)]))

    def side(a):
        w, n = a["WN"].T
        u = a["U"][:, 0]
        return dict(C=a["C"], A=a["A"], L=a["L"], y=a["y"],
                    W=np.column_stack((a["C"], w)), N=np.column_stack((a["C"], n)),
                    X=np.column_stack((a["C"], w, u)),
                    Z=np.column_stack((a["C"], ~a["kept"], u)))

    b = fit(side(train), "CALWNXZ")
    x = side(d)
    l = losses(x, b)
    l["I"] = losses({"I": x["X"], "y": y}, {"I": b["L"]})["I"]
    for a, c in ["CW", "CN", "WL", "NL", "XL", "IL", "XI", "AZ", "ZL"]:
        v = daily(d, l[a] - l[c])
        print(a+c, f"{v.mean():+.6f}", int(sum(v > 0)), fmt(v))


def pooled(train, test, beta):
    """All replacements keep the same regularization and the B design."""
    def side(d):
        q = np.column_stack((d["B"], d["any"], d["first"], d["last"], d["G"]))
        return dict(B=d["B"], P=d["P"], J=d["J"], y=d["y"], D=q,
                    E=np.column_stack((q, d["V"])),
                    X=np.column_stack((d["B"], d["any"])),
                    Y=np.column_stack((d["B"], d["first"])),
                    Z=np.column_stack((d["B"], d["last"])),
                    M=np.column_stack((d["B"], d["expected"])),
                    T=np.column_stack((d["B"], d["expected"], d["V"])))

    y = test["y"]
    x = side(test)
    l = losses(x, fit(side(train), "BPJDEXYZMT"))
    l["I"] = losses({"I": x["J"], "y": y}, {"I": beta["P"]})["I"]
    # Expected loss at the frozen P coefficients for all k-subsets.
    z = (test["B"] @ beta["P"][:-3])[:, None] + OPTIONS @ beta["P"][-3:]
    l["S"] = (test["assignment"]*(np.logaddexp(0, z)-z*y[:, None])).sum(1)
    for a, b in ["BX", "BY", "BZ", "XP", "YP", "ZP", "DE", "JP", "JI", "IP",
                 "BM", "MP", "MT", "SP"]:
        g = daily(test, l[a]-l[b])
        print(a+b, f"{g.mean():+.6f}", int(sum(g > 0)), fmt(g))
    mismatch = (test["V"] != test["G"]).any(1)
    mobile = (test["assignment"] > 0).sum(1) > 1
    print("mobile positives: tag time_us anchor_line V WN fixed_loss_cost")
    for i in np.flatnonzero(mobile & (y == 1)):
        print(test["clip"][i], test["time"][i], test["row"][i], *test["V"][i],
              *test["WN"][i], f"{l['S'][i]-l['P'][i]:+.6f}")
    print("ticks positives contributions BP JP SP")
    for name, mask in [("positive", y == 1), ("negative", y == 0), ("mobile", mobile),
                       ("locked", ~mobile), ("same", ~mismatch), ("different", mismatch)]:
        print(name, sum(mask), sum(y[mask]),
              fmt([daily(test, (l[k]-l["P"])*mask).mean() for k in "BJS"]))


def challenge(train, test, fit, pulse_only=False):
    """How much of the gain can a recent wearer start explain?

    B includes the intercept. W and N are the two privileged onset flags,
    U any onset, V the three pulse flags, Q the wearer's starts and clicks
    in the three recent bands. Never use W, N or Q as blind predictors.
    """
    def matrix(data, name):
        cols = dict(data, W=data["WN"][:, :1], N=data["WN"][:, 1:])
        return np.column_stack([cols[key] for key in name])

    for data in (train, test):
        for key in ("V", "WN"):
            assert np.array_equal(data[key].any(axis=1), data["U"].ravel())
    days, d = np.unique(test["day"], return_inverse=True)
    counts = np.bincount(d)

    def daily(x):
        return 1000 * np.bincount(d, weights=x) / counts

    def loss(name):
        beta = fit(matrix(train, name), train["y"])
        z = matrix(test, name) @ beta
        return np.logaddexp(0, z) - test["y"] * z

    models = "B BW BN BWN BU BV BUV BQ BQN BQU BQV BQUV"
    if pulse_only:
        # Reviewer sensitivity. Shift test ticks only, preserving training.
        models = "BQ BQV"
        print("Post hoc 100 ms test shift | nats saved per 1000 ticks")
    else:
        print("Recent wearer history | nats saved per 1000 ticks")
    losses = {name: loss(name) for name in models.split()}
    print("contrast mean positive_dates minimum_drop_one", *days)

    def report(label, x):
        by_day = daily(x)
        minimum = (by_day.sum() - by_day.max()) / (len(days) - 1)
        print(label, f"{by_day.mean():+.6f}", int(sum(by_day > 0)),
              f"{minimum:+.6f}", *(f"{v:+.6f}" for v in by_day))

    comparisons = ("B:BW B:BN BW:BWN BN:BWN B:BWN B:BV BU:BV BU:BUV "
                   "BQ:BQN BQ:BQV BQU:BQUV BQU:BQV")
    if pulse_only:
        report("BQ:BQV", losses["BQ"] - losses["BQV"])
        return
    for label in comparisons.split():
        base, full = label.split(":")
        report(label, losses[base] - losses[full])

    # Each flag enters first and last with equal weight. This divides
    # the fitted score difference, not the cause of a whale's behaviour.
    for flag, other in (("W", "N"), ("N", "W")):
        report("share-" + flag, (losses["B"] - losses["B" + flag]
               + losses["B" + other] - losses["BWN"]) / 2)

    print("W N ticks positives B:BV_contribution_full_denominator")
    w, n = test["WN"].T
    for i in (0, 1):
        for j in (0, 1):
            mask = (w == i) & (n == j)
            contribution = daily(mask * (losses["B"] - losses["BV"]))
            print(i, j, int(mask.sum()), int(test["y"][mask].sum()),
                  f"{contribution.mean():+.6f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
