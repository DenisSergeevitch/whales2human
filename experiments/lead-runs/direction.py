"""Retrodiction, prior leadership and opportunity-matched entry controls."""

import sys
from collections import Counter, defaultdict
from math import prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from before import diff, outcomes
from phase import integrate
from runs import S, prepare, read, selected, windows


def history(seq):
    ev = windows(seq, 4)
    by = {(w.key, w.i): w for w in ev}
    full = [w for w in ev if len(w.calls) == 8]
    fwd = {}
    rev = {}
    for w in full:
        c = w.calls
        fwd[w.key, w.i] = (w.early, w.switch and w.held())
        rev[w.key, w.i + 6] = (
            c[7].t - c[6].t <= S // 2,
            c[0].who == c[2].who == c[4].who != c[6].who,
        )
    assert len(fwd) == len(rev) == len(full)

    def report(key, val):
        hits = Counter(val)
        n = [
            hits[b, True] if s else hits[b, True] + hits[b, False]
            for b in [True, False]
            for s in [True, False]
        ]
        print(key, n, "difference", diff(n))

    shared = set(fwd) & set(rev)
    report("all forward", fwd.values())
    report("all backward", rev.values())
    for key, d in [("same centres forward", fwd), ("same centres backward", rev)]:
        report(key, [d[i] for i in shared])
    for i in sorted(shared):
        if fwd[i][1] or rev[i][1]:
            print(
                "bidirectional centre", by[i].loc, "past, future", rev[i][1], fwd[i][1]
            )
    for name, flag in [("A", False), ("B", True)]:
        for n in (1, 2, 3):

            def test(w, n=n, flag=flag):
                prior = [by.get((w.key, w.i - 2 * j)) for j in range(1, n + 1)]
                return all(
                    a and ((a.calls[0].who != w.calls[0].who) == flag) for a in prior
                )

            group = [w for w in full if test(w)]
            print("previous leader", name, "times", n, outcomes(group, "entry"))
    report(
        "no previous complete pair",
        [fwd[w.key, w.i] for w in full if (w.key, w.i - 2) not in by],
    )


def score(stream):
    # Doubled times. Start a new chain on any miss or excluded interpair time.
    i = 0
    last = None
    lead = []
    sizes = []
    count = [0, 0, 0, 0]
    while i < len(stream) - 1:
        (a, x), (b, y) = stream[i : i + 2]
        if x == y or not 0 < b - a <= 3 * S:
            i += 1
            last = None
            continue
        if last is None or a - last <= S or b - last > 16 * S:
            lead = []
            sizes = []
        lead.append(x)
        sizes.append(b - a)
        if len(lead) >= 4:
            j = 0 if sizes[-4] <= S else 2
            count[j + 1] += 1
            count[j] += int(lead[-4] != lead[-3] == lead[-2] == lead[-1])
        last = b
        i += 2
    return tuple(count)


def control(parts, mode, index):
    blocks = []
    obs = Counter()
    for k, v in parts.items():
        val = score([(2 * x.t, x.who) for x in v])
        assert list(val) == outcomes(
            [w for w in windows({k: v}, 4) if len(w.calls) == 8], "entry"
        )
        obs.update(dict(enumerate(val)))
        moving = sorted({c.who for c in v})[index]
        blocks.append((integrate(v, moving, mode, score), val))
    target = [obs[k] for k in range(4)]
    print("phase", mode, index, target, "gap", diff(target))
    for strict in (True, False):
        mass = []
        variable = 0
        p = {(0, 0, 0): 1.0}
        n = target[1] + target[3]
        for dist, (_, e, _, l) in blocks:
            conditional = Counter()
            for (x, i, y, j), w in dist.items():
                if i + j == e + l and (not strict or i == e):
                    conditional[x, i, y] += w
            z = sum(conditional.values())
            assert z > 0
            mass.append(z / sum(dist.values()))
            variable += len(conditional) > 1
            new = defaultdict(float)
            for (a, b, c), u in p.items():
                for (x, i, y), w in conditional.items():
                    new[a + x, b + i, c + y] += u * w / z
            p = new
        assert abs(sum(p.values()) - 1) < 1e-8
        support = tail = expected = tie = 0
        for (x, i, y), w in p.items():
            if 0 < i < n:
                gap = x / i - y / (n - i)
                expected += w * gap
                support += w
                if gap >= diff(target) - 1e-12:
                    tail += w
                if abs(gap - diff(target)) <= 1e-12:
                    tie += w
        print(
            " strict",
            strict,
            "joint mass",
            format(prod(mass), ".8g"),
            "varying",
            variable,
            "support",
            round(support, 6),
            "mean",
            round(expected / support, 6),
            "tail",
            round(tail / support, 6),
            "tie",
            round(tie / support, 6),
        )


def main(root):
    raw = read(root, "S19A")
    seq, _ = prepare(raw, selected(raw))
    history(seq)
    parts = {
        k: v
        for k, v in seq.items()
        if k[1] == 2
        and len(v) == len(raw[k[0]])
        and min(Counter(x.who for x in v).values()) >= 4
    }
    for mode, j in [("circle", 0), ("circle", 1), ("rigid", 0)]:
        control(parts, mode, j)


if __name__ == "__main__":
    main(sys.argv[1])
