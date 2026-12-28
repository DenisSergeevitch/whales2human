"""Keep all speaker slots fixed, rotate the wearer's counts within short blocks."""
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trails import returns
import views
from roles import mean, compress


def blocks(data):
    seq, prev, wearer = [], None, None
    for r in sorted(data, key=lambda r: D(r["TsTo"])):
        n, t, rec, f = int(r["nClicks"]), D(r["TsTo"]), r["REC"], r["Focal"] == "1.0"
        assert t.is_finite() and r["Focal"] in ("0.0", "1.0")
        gaps = [D(r.get(f"ICI{i}") or 0) for i in range(1, n)]
        good = n >= 3 and all(g.is_finite() and g > 0 for g in gaps)
        if seq and (not good or rec != prev[1] or t-prev[0] > 10
                    or (f and wearer is not None and t-wearer > 10)):
            yield seq
            seq, wearer = [], None
        if good:
            seq.append((n, f))
            prev = t, rec
            if f:
                wearer = t
    if seq:
        yield seq


def rotations(seq, limit):
    choices = [x for x, flag in seq if flag]
    for i in range(max(len(choices), 1)):
        labels = iter(choices[i:] + choices[:i])
        raw = [next(labels) if flag else x for x, flag in seq]
        kept = views.collapse(raw, limit)
        yield returns(kept), max(0, len(kept)-2)


def summarize(name, scores):
    h = {(0, 0): 1}
    k = n = vary = 0
    for outcomes in scores:
        k += outcomes[0][0]
        n += outcomes[0][1]
        local = Counter(outcomes)
        vary += len(local) > 1
        joint = Counter()
        for (x, y), w in h.items():
            for (a, b), v in local.items():
                joint[x+a, y+b] += w*v
        h = joint
    print(f"{name:14} {vary:3}/{len(scores):3} {k:3}/{n:3}", end=" ")
    ratios = Counter()
    for (x, y), w in h.items():
        if y:
            ratios[F(x, y)] += w
    if not ratios:
        print("no triples in any placement")
        return
    expected = sum(x*w for (x, _), w in h.items())/sum(y*w for (_, y), w in h.items())
    total = sum(ratios.values())
    peak = max(ratios)
    tail = sum(w for r, w in ratios.items() if r*n >= k)/total if n else float("nan")
    print(f"{k/n if n else float('nan'):.5f} {expected:.5f} {tail:10.5g}"
          f" {float(peak):.5f} {ratios[peak]/total:10.5g}")


def benchmark(segments, limit):
    """Added after phase scoring. Put the role and phase controls on the same slots."""
    count = role = F(0)
    for seq in segments:
        pairs = compress(seq, limit, False)
        labels = [x[0] for x in pairs]
        count += mean(labels, lambda x: x)
        role += mean(pairs, lambda x: x[0])
    print(f"same blocks, E(K) at fixed count arrows {float(count):.4f}"
          f" and role-count arrows {float(role):.4f}")


def main(path):
    days = defaultdict(list)
    masks = [("repeat", 0, "061b 078a 085a 090a 100b 103a 106a 119a"),
             ("repeat common", 0, "061b 078a 085a"), ("strict", 1, "061b 078a 085a")]
    for r in views.rows(path, views.S19A):
        days[r["Tag"]].append(r)
    print("date/rule     vary/blocks   K/L   rate    E(K)/E(L) tail   max      min tail")
    for name, threshold, tags in masks:
        all_scores, others, segments = [], [], []
        for tag in tags.split():
            pieces = list(blocks(days["sw"+tag]))
            segments.extend(pieces)
            scores = [list(rotations(x, threshold)) for x in pieces]
            if name != "repeat common":
                summarize("sw"+tag, scores)
            all_scores.extend(scores)
            if tag != "061b":
                others.extend(scores)
        summarize(name, all_scores)
        summarize("omit 061b", others)
        benchmark(segments, threshold)


if __name__ == "__main__":
    main(sys.argv[1])
