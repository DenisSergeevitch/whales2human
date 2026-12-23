"""Settlement for external-clock-plan.md, on prerecorded annotation streams."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from math import fsum, isclose, log, log1p
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def library():
    p = Path(__file__).with_name("external_clock.py")
    pin = "4c3bb23ac0563945b56c6561f967e76f977663d38cea92fb6f809ba1c26ab894"
    if (not __debug__ or p.is_symlink() or p.stat().st_size > 100_000
            or sha256(p.read_bytes()).hexdigest() != pin):
        raise ValueError("Check clock code and interpreter")
    return SimpleNamespace(**runpy.run_path(str(p)))


api = library()
MS = api.MS
cells = api.sweep.cells
STEP = api.sweep.STEP
Fit = api.model.Fit


def screens(streams):
    """Use complete retained rows only here. Do not select primary decisions."""
    flags = {s: {name: set() for name in streams} for s in ("credit", "near2", "near10")}
    references = defaultdict(list)
    for name, (_, rows) in streams.items():
        tag = name if len(name) == 4 else name[2:6]
        times = sorted((t, i) for i, (_, _, marks) in rows.items() for t in marks)
        for j, (t, i) in enumerate(times):
            k = j-1
            while k >= 0 and t-times[k][0] <= 10*MS:
                u, other = times[k]
                if i != other:
                    flags["near10"][name].update((i, other))
                    if t-u <= 2*MS:
                        flags["near2"][name].update((i, other))
                k -= 1
        for line, (_, role, marks) in rows.items():
            if len(marks) >= 2:
                gaps = tuple(b-a for a, b in pairwise(marks))
                references[tag[:3], len(marks)].append((tag, name, line, role, gaps))
    for group in references.values():
        for tag, name, line, role, gaps in group:
            if role and any(tag != other and all(abs(x-y) <= 2*MS for x, y in zip(gaps, alt))
                            for other, _, _, _, alt in group):
                flags["credit"][name].add(line)
    return flags


def train(streams, flags):
    fits = {label: Fit() for label in ("primary", "own", "continuations", "stale", *flags)}
    for name in api.EARLIER:
        stream = streams[name]
        for c in cells(stream, outcomes=True):
            fits["primary"].add(c.keys, c.weight, c.m, c.x, c.n, c.k)
            fits["own"].add(c.own, c.weight, 0, 0, c.n, c.k)
            fits["continuations"].add(c.keys, c.weight, c.m, c.x, c.nb, c.kb)
        for c in cells(stream, outcomes=True, shift=400):
            fits["stale"].add(c.keys, c.weight, c.m, c.x, c.n, c.k)
        end, rows = stream
        for label, rejected in flags.items():
            kept = {i: row for i, row in rows.items() if i not in rejected[name]}
            for c in cells((end, kept), outcomes=True):
                fits[label].add(c.keys, c.weight, c.m, c.x, c.n, c.k)
    for fit in fits.values():
        fit.freeze()
    return fits


def jointly(stream):
    """Joint partition for the stale check. Keep each forecast's own histories."""
    real = iter(cells(stream, outcomes=True))
    old = iter(cells(stream, outcomes=True, shift=400))
    a, b = next(real, None), next(old, None)
    while a is not None and b is not None:
        end = min(a.hi, b.hi)
        duration = end - max(a.lo, b.lo)
        assert duration > 0 and (a.n, a.k) == (b.n, b.k)
        yield a, b, Fraction(duration, STEP)
        if a.hi == end:
            a = next(real, None)
        if b.hi == end:
            b = next(old, None)
    assert a is b is None


def crossed(hist, pi, u):
    """Sum the same gains under the empirical product of X and K marginals."""
    x_mass, k_mass = Counter(), Counter()
    for (x, k), w in hist.items():
        x_mass[x] += w
        k_mass[k] += w
    exposure = x_mass.total()
    value = fsum(float(a*b/exposure) * log1p(.5*(float(x)-pi)*u[k])
                 for x, a in x_mass.items() for k, b in k_mass.items())
    mixed = len(x_mass) > 1 and len(k_mass) > 1
    return value, mixed


def fixed(stream, fit, phase):
    # Empty cells contribute exactly zero gain even on long clocks.
    end, _ = stream
    count = max(0, (end-(4600+phase)*MS)//STEP+1)
    terms = []
    for c in cells(stream, outcomes=True):
        first = c.lo + (phase*MS-c.lo) % STEP
        if c.m and c.n and first < c.hi:
            w = (c.hi-1-first)//STEP+1
            terms.append(w * fit.issue(c.keys, c.m, c.x)(c.n, c.k).gain)
    # Continuous cells end just before the last allowed issue. Include its atom.
    stop = end-STEP
    if stop >= 4400*MS and stop % STEP == phase*MS:
        a, b = [api.sweep._Marks(stream[1], i) for i in (0, 1)]
        last = api.sweep.Cell(Fraction(1), *api.sweep._state(a, b, stop, 0, True), stop, stop)
        terms.append(fit.issue(last.keys, last.m, last.x)(last.n, last.k).gain)
    return count, fsum(terms)


def date_score(date, names, streams, fits, flags):
    """Sum all terms before dividing. Only the two display grids use atom weights."""
    terms = defaultdict(list)
    widths, support, residual, row, rec = Counter(), Counter(), Counter(), Counter(), Counter()
    hist, margins, ids = defaultdict(Counter), {}, defaultdict(set)
    single_rows = set()
    grid = Counter()
    for name in names:
        stream = streams[name]
        for phase in (0, 100):
            w, g = fixed(stream, fits["primary"], phase)
            grid[phase, "W"] += w
            grid[phase, "D"] += g
        for a, b, weight in jointly(stream):
            # Neither the cell endpoint nor the observed total chooses a model.
            current = fits["primary"].issue(a.keys, a.m, a.x)
            past = fits["stale"].issue(b.keys, b.m, b.x)
            alone = fits["own"].issue(a.own, 0, 0)
            inside = fits["continuations"].issue(a.keys, a.m, a.x)
            p, old = current(a.n, a.k), past(b.n, b.k)
            own, cont = alone(a.n, a.k), inside(a.nb, a.kb)
            w = float(weight)
            widths[a.m, a.n] += weight
            for key, value in (("loss", -p.logp-p.logq-p.gain), ("base", -p.logp-p.logq),
                               ("primary", p.gain), ("slope", p.r), ("reverse", p.reverse),
                               ("own-p", p.logp-own.logp), ("own-q", p.logq+p.gain-own.logq),
                               ("own", p.logp+p.logq+p.gain-own.logp-own.logq),
                               ("continuations", cont.gain), ("stale", old.gain),
                               ("vs-stale", p.gain-old.gain)):
                terms[key].append(w*value)
            if a.m == a.n == 1:
                terms["single"].append(w*p.gain)
                single_rows.add((name, a.cue[0], a.target[0]))
                if b.m == 1:
                    terms["both-single"].append(w*(p.gain-old.gain))
                    terms["both-weight"].append(w)
            if not a.m:
                assert p.r == p.gain == 0
                continue
            for j, mass in enumerate(p.support):
                support[j, "sum"] += w*mass
                if not mass:
                    support[j, "zero"] += weight
            residual[a.n, "weight"] += w
            residual[a.n, "x"] += w*(float(a.x)-p.pi)
            residual[a.n, "u"] += w*p.u
            if not a.n:
                assert p.gain == 0
                continue
            key = a.keys[-1], a.n
            hist[key][a.x, a.k] += weight
            pi, ranks = margins.setdefault(key, (p.pi, {}))
            assert pi == p.pi and ranks.setdefault(a.k, p.u) == p.u
            ids[key].update((name, i, 0) for i in a.cue)
            ids[key].update((name, i, 1) for i in a.target)
            for i in a.involved:
                row[name, i] += w*p.gain
            for i in a.cue:
                rec[stream[1][i][0]] += w*p.gain/a.m
            for label, bad in flags.items():
                if a.involved.isdisjoint(bad[name]):
                    z = fits[label].issue(a.keys, a.m, a.x)(a.n, a.k)
                    terms[label].append(w*z.gain)
    totals = Counter({k: fsum(v) for k, v in terms.items()})
    varied = set()
    for key, counts in hist.items():
        value, mixed = crossed(counts, *margins[key])
        terms["crossed"].append(value)
        if mixed:
            totals["varied-weight"] += float(counts.total())
            varied.update(ids[key])
    totals["product"] = fsum(terms["crossed"])
    totals["association"] = totals["primary"] - totals["product"]
    for phase in (0, 100):
        totals[str(phase)] = grid[phase, "D"]
        totals["W"+str(phase)] = grid[phase, "W"]
    W = widths.total()
    E = sum(v for (m, _), v in widths.items() if m)
    assert W == sum(Fraction(max(0, streams[k][0]-4600*MS), STEP) for k in names)
    assert isclose(totals["primary"], rec.total(), abs_tol=1e-10)
    totals["W"], totals["E"] = float(W), float(E)
    for k, groups in (("row", row), ("recording", rec)):
        most = max([0.] + list(groups.values()))
        totals["max-"+k] = most
        print(date, k, "positive, negative, largest", sum(v > 0 for v in groups.values()),
              sum(v < 0 for v in groups.values()), groups.most_common(1))
    print(date, "W E (m,N)", float(W), float(E), api.histogram(widths))
    print(date, "single pairs, A and B rows", len(single_rows),
          len({(n, i) for n, i, _ in single_rows}), len({(n, j) for n, _, j in single_rows}))
    print(date, "varied weight, A and B rows", totals["varied-weight"],
          *(sum(role == r for _, _, role in varied) for r in (0, 1)))
    print(date, "additive recording gains", dict(sorted(rec.items())))
    if E:
        print(date, "mean support and weight without donors",
              [(support[j, "sum"]/float(E), float(support[j, "zero"])) for j in range(3)])
    for n in sorted({n for m, n in widths if m}):
        weight = residual[n, "weight"]
        print(date, "residuals by N", n, weight, residual[n, "x"]/weight, residual[n, "u"]/weight)
    print(date, "totals", dict(sorted(totals.items())))
    return totals


def report(label, tags, dates):
    data = [dates[t] for t in tags]

    def rate(d, key="primary"):
        denom = "W"+key if key in ("0", "100") else "W"
        return 18000*d[key]/d[denom]

    def mean(key):
        return fsum(rate(d, key) for d in data) / len(data)

    def total(key):
        return fsum(d[key] for d in data)

    gain = mean("primary")
    columns = ("primary", "slope", "reverse", "stale", "vs-stale", "own", "own-p", "own-q",
               "continuations", "single", "both-single", "0", "100", "credit", "near2", "near10",
               "product", "association")
    print(label, "W,E,D,per 1000 exposed", total("W"), total("E"), total("primary"),
          1000*total("primary")/total("E") if total("E") else None)
    for k in columns:
        print(label, "rate", k, "%.12g" % mean(k))
    print(label, "pooled losses masked, timing", total("base"), total("loss"))
    for source in ("row", "recording"):
        print(label, "worst neutralized", source,
              gain-max(rate(d, "max-"+source) for d in data)/len(data))
    pad = [(rate(d), 18000*d["primary"]/d["E"] if d["E"] else 0.) for d in data]
    print(label, "padding range", *(fsum(map(f, pad))/len(data) for f in (min, max)))
    if len(tags) > 1:
        print(label, "omit one", {t: (gain*len(data)-rate(d))/(len(data)-1)
                                   for t, d in zip(tags, data)})
    gates = {k: mean(k) > 0 for k in ("primary", "vs-stale", "own", "single", "0", "100",
                                      "credit", "near2", "association")}
    gates.update(bit=total("primary") >= log(2), exposed=total("primary") >= total("E")/1000,
                 reverse=mean("reverse") < gain,
                 row=gain > max(rate(d, "max-row") for d in data)/len(data))
    print(label, "failed panel criteria before date and view checks", [k for k in gates if not gates[k]])


def checks():
    api.synthetic()
    stream = api.sweep.latent()
    fit = Fit()
    for c in cells(stream, outcomes=True):
        fit.add(c.keys, c.weight, c.m, c.x, c.n, c.k)
    assert sum(w for _, _, w in jointly(stream)) == 127
    for phase in (0, 100):
        seq = list(cells(stream, outcomes=True, phase=phase))
        direct = fsum(fit.issue(c.keys, c.m, c.x)(c.n, c.k).gain for c in seq)
        W, gain = fixed(stream, fit, phase)
        assert W == len(seq) and gain > 0 and isclose(gain, direct)
    # Product-of-marginals is identical to the observed gain under independence.
    counts = Counter({(0, 0): 1, (0, 1): 3, (1, 0): 3, (1, 1): 9})
    prod, varied = crossed(counts, .5, {0: -.5, 1: .5})
    assert varied and isclose(prod, 10*log(1.125)+6*log(.875))
    print("Joint clock, phase grids and crossed margins passed")


def main(streams):
    flags = screens(streams)
    for s, bad in flags.items():
        print(s, "removed or neutralized rows", {k: len(v) for k, v in sorted(bad.items()) if v})
    fits = train(streams, flags)
    dates = {}
    for date, names in sorted(api.dates(streams).items()):
        if date not in api.EARLIER:
            dates[date] = date_score(date, names, streams, fits, flags)
            print(date, "gain and slope per hour", *(18000*dates[date][k]/dates[date]["W"]
                                                   for k in ("primary", "slope")))
    report("later", api.LATER, dates)
    report("May", api.MAY, dates)
    for a, b in (("b", "a"), ("a", "b"), ("b", "b")):
        report(a+b, ["091"+a, "097a", "100"+b, *api.LATER[3:]], dates)
    for alt in ("140a", "140b"):
        report("May-"+alt[-1], [alt, "143"], dates)


if __name__ == "__main__":
    checks()
    if len(sys.argv) > 1:
        main(api.reader.load(sys.argv[1]))
