"""T-785. Cross-recording verification from two photo-ID studies. Units are microseconds."""
import argparse
import hashlib
import re
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from math import ceil, comb, factorial, lcm
from pathlib import Path
from random import Random
from statistics import fmean

import numpy as np
import pdfplumber

LIMIT = 200
HASH = {
    "bottcher2018.pdf": "c739f64d1f1c908c90166eb569dc09192ec901ec35cdbe89acab3332e67c808b",
    "miller2010.pdf": "e46fc879b7ada5218bbc9f8af4084707c1e12df963960ce07e486b9fc9bda020",
}


def checked(root, name, pages):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASH[name]:
            raise ValueError(f"Unexpected edition of {name}")
    return pdfplumber.open(path, pages=pages)


def micro(x):
    return round(float(x)*1000)


def annual(page):
    # Fig. 4. The PDF uses filled polygons for lines. Read their center
    # at each vertex year. Do not use the single-recording dots.
    frame = next(r for r in page.rects if r["top"] > 550 and r["width"] > 285 and r["height"] > 168)
    swatches = sorted((r["top"], r["non_stroking_color"]) for r in page.rects
                      if 79 < r["x0"] < 80 and 670 < r["top"] < 720)
    output = {}
    for who, (_, color) in zip("234679", swatches, strict=True):
        line, = [c for c in page.curves if c["top"] > 555 and c["x0"] > 90
                 and c["width"] > 44 and c["non_stroking_color"] == color]
        vertices = defaultdict(list)
        for x, y in line["pts"]:
            year = 2004 + 12*(x-frame["x0"])/frame["width"]
            assert abs(year-round(year)) < .01
            vertices[round(year)].append(y)
        values = {}
        for yr, ys in sorted(vertices.items()):
            center = (max(ys)+min(ys))/2
            values[yr] = micro(2 + 1.5*(frame["bottom"]-center)/frame["height"])
        assert len(values) >= 2 and set(values) <= {2005, 2008, 2010, 2015}
        output[who] = values
    return output


def methods(table):
    # Table II. Each method has a median, mode and IQR in that order.
    rows = re.findall(r"^(?:Towed |Tag )?#(\d) ((?:\d\.\d\d ){8}\d\.\d\d)", table.extract_text(), re.M)
    assert "".join(w for w, _ in rows) == "123456789"*2
    values = np.array([[micro(v) for v in row.split()] for _, row in rows]).reshape(2, 9, 9)
    off = ~np.eye(9, dtype=bool)
    for j in (0, 1, 3, 4, 6, 7):
        ref, query = values[:, :, j]
        distances = abs(np.subtract.outer(query, ref))
        hits = distances.diagonal() <= LIMIT
        rejected = distances > LIMIT
        proximity = abs(np.subtract.outer(ref, ref)).astype(float)
        np.fill_diagonal(proximity, np.inf)
        rivals = proximity == proximity.min(axis=1, keepdims=True)
        if j == 0:
            fixed = rivals

        def score(mask):
            return ((mask & rejected).sum(axis=1)/mask.sum(axis=1)).sum()

        cut = sorted(distances.diagonal())[6]
        print("Table II column", j+1, "same", hits.sum(), "different", rejected[off].sum(),
              "rivals own and fixed", score(rivals), score(fixed),
              "unique", (hits & (rejected | ~off).all(axis=1)).sum(),
              "max different at seven hits", (distances[off] > cut).sum())
    return {str(i+1): (int(a), int(b)) for i, (a, b) in enumerate(values[:, :, 0].T)}


def dominica(root):
    with checked(root, "bottcher2018.pdf", [4, 5, 6, 7]) as pdf:
        counts, table, sync, graph = pdf.pages
        rows = [l.split() for l in counts.extract_text().splitlines() if re.match(r"^#\d ", l)]
        assert len(rows) == 9
        print("Table I towed recordings, clicks, tag dives, clicks",
              *(sum(int(r[j]) for r in rows) for j in (1, 2, 4, 5)))
        pooled = methods(table)
        both = re.findall(r"^Whale#(\d) Soundtrap (\d\.\d\d) .*?\nTag (\d\.\d\d) ",
                          sync.crop((33, 620, 305, 754)).extract_text(), re.M)
        assert [w for w, a, b in both] == ["4", "5"]
        for w, a, b in both:
            other, = [micro(remote) for name, remote, _ in both if w != name]
            print("same clicks", w, rows[int(w)-1][-1], "difference", abs(micro(a)-micro(b)),
                  "other remote gap", abs(other-micro(b)))
        years = annual(graph)
    print("Fig. 4 annual observations", sum(map(len, years.values())))
    earlier, repeat = {}, {}
    for w, values in years.items():
        pre = max(y for y in values if y < 2014)
        print("Fig. 4", w, "years", *values, "to tag from", pre)
        earlier[w] = values[pre], pooled[w][1]
        repeat[w] = values[min(values)], values[max(values)]
    return earlier, pooled, repeat


def calendar(times):
    # Growcott Fig. 4.3. Manual x locators (zero-based pixels) for the
    # five marker histories I could follow. Never use the vertical
    # coordinate to choose a calendar date. See README for omissions.
    marks = {
        "HL160": [934, 967, 1134, 1362, 1444, 1532],
        "HL40": [990, 1364, 1446, 1509, 1554],
        "LSL20": [440, 505, 643, 740, 1000],
        "LSR60": [572, 636, 742, 989, 1135],
        "MLN40": [608, 939, 1133, 1396, 1464],
    }
    dates = {}
    for w, columns in marks.items():
        shifts = [1990+(x-313.5)*20/1315-t for x, t in zip(columns, times[w], strict=True)]
        lo, hi = max(shifts)-.25, min(shifts)+.25
        assert lo <= hi
        dates[w] = [(lo+t, hi+t) for t in times[w]]
        print("calendar", w, "origin", round(lo, 3), round(hi, 3),
              "both eras", dates[w][0][1] < 2003 and dates[w][-1][0] >= 2005)

    # Eligibility only. The union over possible shifts can overstate
    # support, since different pairs may require incompatible shifts.
    supported = set()
    for w, periods in dates.items():
        for i, (lo, hi) in enumerate(periods[:-1]):
            gap = times[w][i+1]-times[w][i]
            if gap > 1:
                continue
            rivals = []
            for other, visits in dates.items():
                if w == other:
                    continue
                for j, (start, end) in enumerate(visits):
                    if end-lo >= -.5 and start-hi <= .5 and start-hi < gap:
                        rivals.append((other, j+1))
            print("short return", w, i+2, "possible other references", rivals)
            if rivals:
                supported.add(w)
    print("calendar upper count", len(supported), "required", 4)


def recent(page, rows):
    # Miller Fig. 2.3. IDs follow the panels from bottom left to top right.
    labels = "HL160 HL140 HL40 LNL160 LSL20 LSR60 MLN40 MLS100 NN20".split()
    table = {r[0]: (micro(r[3]), micro(r[4])) for r in rows if float(r[2]) >= 8}
    assert set(labels) == set(table)
    frames = page.rects[1::2]  # background then two identical rectangles per panel
    tests, parts, elapsed = {}, defaultdict(list), defaultdict(list)
    histories = {}
    for name, frame, curve in zip(labels, frames, page.curves, strict=True):
        # Axes cover 15 years and 6.0 to 7.6 ms.
        times = [15*(x-frame["x0"])/frame["width"] for x, _ in curve["pts"]]
        ipi = [micro(6+1.6*(frame["bottom"]-y)/frame["height"]) for _, y in curve["pts"]]
        assert 0 <= min(times) <= max(times) <= 15 and all(a < b for a, b in zip(times, times[1:]))
        assert max(abs(a-b) for a, b in zip(table[name], (ipi[0], ipi[-1]))) <= 2
        histories[name] = times
        for j in range(1, len(ipi)):
            part = "second" if j == 1 else "final" if j == len(ipi)-1 else "interior"
            delta = times[j]-times[j-1]
            gaps = abs(ipi[j]-ipi[j-1]), abs(ipi[j]-ipi[0])
            elapsed[1 if delta <= 1 else 3 if delta <= 3 else 15].append(gaps[0])
            parts[part].append(gaps)
            if part == "interior":
                tests.setdefault(name, []).append(gaps)
    for stage, pairs in parts.items():
        print(stage, len(pairs), "recent and first hits", *[sum(x <= LIMIT for x in s) for s in zip(*pairs)])
    for limit, ds in sorted(elapsed.items()):
        print("adjacent upper years", limit, "hits", sum(d <= LIMIT for d in ds), "/", len(ds))
    for e in (-20, 0, 20):
        # A positive e favors the recent match. Each gap may move by 2 x 10 us.
        by_id = {w: (fmean(a-e <= LIMIT for a, b in pairs), fmean(b+e <= LIMIT for a, b in pairs))
                 for w, pairs in tests.items()}
        gains = [x-y for x, y in by_id.values()]
        print("interior allowance", e, "IDs", len(gains), "rates", *map(fmean, zip(*by_id.values())),
              "omit ID gain", min(fmean(gains[:j]+gains[j+1:]) for j in range(len(gains))))
        if not e:
            print("interior decisions (recent, first) us", tests)
    calendar(histories)


def kaikoura(root):
    # Table 2.1 spans two pages. Select first and last IPI, not derived lengths.
    with checked(root, "miller2010.pdf", [40, 41, 42]) as pdf:
        rows = [l.split() for p in pdf.pages[:2] for l in p.extract_text().splitlines()
                if re.match(r"^[A-Z]+\d+ \d+ \d+\.\d\d \d\.\d{3} \d\.\d{3} ", l)]
        recent(pdf.pages[2], rows)
    assert len(rows) == len({r[0] for r in rows}) == 32 and all(int(r[1]) >= 2 for r in rows)
    for limit in (0, 1):
        sub = [r for r in rows if float(r[2]) >= limit]
        print("Kaikoura minimum years", limit, "recordings", sum(int(r[1]) for r in sub))
        yield {r[0]: (micro(r[3]), micro(r[4])) for r in sub}, [round(float(r[2])*100) for r in sub]


def tail(n, accepted, hits):
    # Across permutations the total number accepted stays fixed. Balanced
    # accuracy increases exactly with the number accepted on the diagonal.
    def hit(order):
        return sum((i, j) in accepted for i, j in enumerate(order)) >= hits

    if n <= 9:
        return sum(map(hit, permutations(range(n)))), factorial(n)
    rng = Random(785)
    return 1+sum(hit(rng.sample(range(n), n)) for _ in range(99999)), 100000


def exact_tail(ref, query):
    # Count partial matchings with k accepted edges. Process low to high
    # query IPI so references smaller than the next window can be forgotten.
    hits = sum(abs(a-b) <= LIMIT for a, b in zip(ref, query))
    n = len(ref)
    if not hits:
        return Fraction(1)
    state = {(0, 0): 1}
    for b in sorted(query):
        choices = [1 << j for j, a in enumerate(ref) if abs(a-b) <= LIMIT]
        visible = sum(choices)
        new = defaultdict(int)
        for (mask, k), count in state.items():
            kept = mask & visible
            new[kept, k] += count
            for bit in choices:
                if not kept & bit:
                    new[kept | bit, k+1] += count
        state = new
    # A permutation with m hits extends C(m,k) of the k-matchings.
    # Recover the number with exactly k hits in descending order.
    exact = {}
    for k in range(n, hits-1, -1):
        ways = sum(c for (_, size), c in state.items() if size == k)
        exact[k] = ways*factorial(n-k) - sum(comb(m, k)*c for m, c in exact.items())
        assert exact[k] >= 0
    return Fraction(sum(exact.values()), factorial(n))


def offset(ref, query, rivals, possible, error):
    # A common offset plus tolerance accepts one interval of signed gaps.
    # It must cover k consecutive true values, allowing e at each end.
    n = len(ref)
    k = ceil(.75*n)
    signed = sorted(b-a for a, b in zip(ref, query))
    for e in (0, error):
        all_reject, hard_reject = [], []
        for lo, hi in zip(signed, signed[k-1:]):
            # A false gap can itself shift by e. Anything still inside
            # [lo+2e, hi-2e] must be accepted even in the best case.
            def outside(i, j):
                return not lo+2*e <= query[i]-ref[j] <= hi-2*e

            all_reject.append(sum(outside(i, j) for i in range(n) for j in range(n) if i != j))
            sets = possible if e else rivals
            best = any if e else fmean
            hard_reject.append(sum(best(outside(i, j) for j in js) for i, js in enumerate(sets)))
        print("allowance", e, "offset max rejections, all vs hard (separate)",
              max(all_reject), max(hard_reject))


def growth(ref, query, years100, rivals, rounding):
    # At rate g (microseconds per .01 year), pair i,j has residual
    # |q_i - r_j - t_i*g|. With >=k true hits, use the kth true residual
    # as the threshold. An incorrect pair can only cross it at equality
    # with some true residual. Solve both signs exactly.
    n = len(ref)
    k = ceil(.75*n)
    gaps = np.subtract.outer(query, ref)
    true = list(zip(gaps.diagonal().tolist(), years100))
    edges = {Fraction(0)}
    # With rounding, one residual may shift by e(g)=1+.5*g us.
    # Grant the true pair -e and each incorrect pair +e. Compare
    # |b-s*g| + 2*e(g) to |a-t*g|, allowing both signs on the right.
    for a, t in true:
        for row, s in zip(gaps.tolist(), years100):
            for b in row:
                for num, den in ((a-b, t-s), (a+b, t+s)):
                    if not rounding and num*den > 0:
                        edges.add(Fraction(num, den))
                    if rounding:
                        for sign in (-1, 1):
                            u, v = num-2*sign, den+sign
                            if u*v > 0:
                                edges.add(Fraction(u, v))
    # Rejection is strict, so an endpoint cannot reject more than both
    # adjacent intervals. Take a fraction between each pair, then one
    # beyond the last. Compare scaled integers to keep ties exact.
    points = sorted(edges)
    rates = [(a.numerator+b.numerator, a.denominator+b.denominator)
             for a, b in zip(points, points[1:])]
    rates.append((points[-1].numerator+1, points[-1].denominator))
    w = lcm(*map(len, rivals))
    weights = np.zeros((n, n), dtype=int)
    for i, js in enumerate(rivals):
        weights[i, js] = w//len(js)
    best = [-1, -1]
    examples = [None, None]
    for start in range(0, len(rates), 256):
        p, q = np.array(rates[start:start+256], dtype=np.int64).T
        d = abs(q[:, None, None]*gaps - (p[:, None]*years100)[:, :, None])
        cut = np.partition(d.diagonal(axis1=1, axis2=2), k-1, axis=1)[:, k-1]
        bound = cut-(2*q+p) if rounding else cut
        reject = (d > bound[:, None, None]) & ~np.eye(n, dtype=bool)
        for j, score in enumerate((reject.sum((1, 2)), (reject*weights).sum((1, 2)))):
            i = score.argmax()
            if score[i] > best[j]:
                best[j] = int(score[i])
                examples[j] = (round(float(100*p[i]/q[i]), 6), round(float(cut[i]/q[i]), 6))
    print("growth intervals", len(rates), "rounding", rounding, "at least", k, "hits, separate max rejections",
          best[0], "/", n*(n-1), "and", Fraction(best[1], w), "/", n,
          "examples (us/year, nominal kth residual us)", examples)


def verify(label, sample, ref_error, query_error, details, years100=None, tag=False):
    names = list(sample)
    ref, query = zip(*sample.values())
    n = len(names)
    assert n >= 4
    ix = range(n)
    diagonal = sorted(abs(a-b) for a, b in zip(ref, query))
    negatives = []
    rivals, names_right = [], []
    hard_sets, expanded, upper, unique = [], [], [], 0
    error = ref_error+query_error
    min_cut = max(0, diagonal[ceil(.75*n)-1]-error)
    accepted = set()
    for i in ix:
        ds = [abs(query[i]-a) for a in ref]
        others = [j for j in ix if i != j]
        accepted.update((i, j) for j in ix if ds[j] <= LIMIT)
        negatives.extend(ds[j] for j in others)
        # Select the difficult alternatives with reference measurements only.
        nearest = min(abs(ref[i]-ref[j]) for j in others)
        hard = [j for j in others if abs(ref[i]-ref[j]) == nearest]
        hard_sets.append(hard)
        # Two reference distances can each move by twice the reading error.
        possible = [j for j in others if abs(ref[i]-ref[j]) <= nearest+4*ref_error]
        expanded.append(possible)
        upper.append(max(ds[j] for j in possible)+error > min_cut)
        unique += ds[i] <= LIMIT and all(ds[j] > LIMIT for j in others)
        rivals.append(fmean(ds[j] > LIMIT for j in hard))
        best = [j for j in ix if ds[j] == min(ds)]
        names_right.append((i in best)/len(best))
        if details:
            print("query", names[i], "own gap", ds[i], "other accepts",
                  sum(ds[j] <= LIMIT for j in others), "nearest name", [names[j] for j in best],
                  "rival gaps", {names[j]: ds[j] for j in hard})

    def balance(omit=None):
        m = n-int(omit is not None)
        hits = sum(i == j and i != omit for i, j in accepted)
        false = sum(i != j and omit not in (i, j) for i, j in accepted)
        return (hits/m+1-false/(m*(m-1)))/2

    hits = sum(d <= LIMIT for d in diagonal)
    correct = sum(d > LIMIT for d in negatives)
    deleted = [balance(i) for i in ix]
    print(label, "same", hits, "/", n, "different", correct, "/", len(negatives),
          "balanced", balance(), "nearest rival rejected", fmean(rivals),
          "name credit", sum(names_right), "uniquely correct", unique)
    print("optimistic hard rejections at 75% hits", sum(upper), "/", n)
    counted = tail(n, accepted, hits)
    exact = exact_tail(ref, query)
    if n <= 9:
        assert exact == Fraction(*counted)
    print("omit ID", min(deleted), max(deleted), "permutation tail", *counted)
    print("exact tail check", float(exact))

    # At least ceil(.75*n) hits requires a cutoff at or above this order
    # statistic. Raising the cutoff cannot increase specificity. Even let
    # every true gap shrink and every false gap grow independently.
    for e in (0, error):
        k = max(0, diagonal[ceil(.75*n)-1]-e)
        print("allowance", e, "optimistic fixed hits", sum(d-e <= LIMIT for d in diagonal),
              "rejections", sum(d+e > LIMIT for d in negatives),
              "min cutoff at 75% hits", k, "max rejections there", sum(d+e > k for d in negatives))
    if tag:
        offset(ref, query, hard_sets, expanded, error)
    if years100 is not None:
        for rounding in (False, True):
            growth(ref, query, years100, hard_sets, rounding)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    early, pooled, repeated = dominica(args.root)
    # Half the last digit per printed value, 10 us per plotted point.
    verify("pre-2014 to tag", early, 10, 5, args.details, tag=True)
    verify("pooled to tag", pooled, 5, 5, args.details, tag=True)
    verify("towed years", repeated, 10, 10, args.details)
    for label, (cohort, spans) in zip(("NZ all", "NZ >=1 year"), kaikoura(args.root), strict=True):
        verify(label, cohort, .5, .5, args.details, spans)
