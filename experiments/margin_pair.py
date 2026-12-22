"""A stress test using predictions of both marked starts from the same issue."""
from collections import Counter, defaultdict
from math import fsum, log, log1p
from pathlib import Path
import json
import runpy
import sys

model = runpy.run_path(str(Path(__file__).with_name("margin_model.py")))
O, W, MIX = 1, 2, 3
END = 101


def result(seq, i):
    """First label, first tick, tick with both roles seen. Tick 101 means absent."""
    t = seq[i][0]
    if i+1 == len(seq):
        return 0, END, END
    u, winner = seq[i+1]
    if winner == MIX:
        return MIX, u-t, u-t
    for v, role in seq[i+2:]:
        if v-t >= END:
            break
        if role != winner:
            return winner, u-t, v-t
    return winner, u-t, END


def train_second(rows, age):
    risk, hits = Counter(), Counter()
    for _, seq in rows:
        for i, (_, current) in enumerate(seq):
            winner, first, second = result(seq, i)
            for t in range(first+1, min(second+1, END)):
                key = current, winner, age(t)
                risk[key] += 1
                hits[key] += int(t == second)
    return {(r, y): [(hits[r, y, age(t)] + .5)/(risk[r, y, age(t)] + 1)
                      for t in range(1, END)]
            for r in (O, W, MIX) for y in (O, W)}


def hazards(base, other, rates):
    """Return conditional hazards after a solo winner. Protect later capacity."""
    ceilings = []
    capacity = 0.
    for a, b in zip(base, other, strict=True):
        ceilings.append(capacity-abs(a-b))
        capacity += min(a, b)
    for j in range(len(ceilings)-2, -1, -1):
        ceilings[j] = min(ceilings[j], ceilings[j+1])
    assert abs(ceilings[0]) < 1e-12
    used = risk = 0.
    curves = [[], []]
    for j, (a, b, h) in enumerate(zip(base, other, rates, strict=True)):
        extra = h*(ceilings[j]-used)
        used += extra
        # The law with more wins at j needs more of the opposite role hidden
        # behind earlier wins. Risk is measured strictly before j.
        u = max(0., a-b)+extra
        v = max(0., b-a)+extra
        assert abs((risk+a-u)-(risk+b-v)) < 1e-12
        if j:
            assert 0 < u < risk and 0 < v < risk
        else:
            assert u == v == 0
        curves[0].append(u/risk if j else 0.)
        curves[1].append(v/risk if j else 0.)
        risk += a-u
    return curves, fsum(base)-risk


def score(curve, first, second):
    value = fsum(log1p(-h) for h in curve[first:second-1])
    return value + (log(curve[second-1]) if second < END else 0.)


def one(output, rates, current, outcome, forecast, delta, odds):
    winner, first, second = outcome
    c, ties, p, _ = forecast
    prob = fsum(ties)
    output["n"] += 1
    output["seen"] += int(second < END)
    output["ties"] += int(winner == MIX)
    for y in (O, W):
        base = p if y == O else [v-x for v, x in zip(c, p)]
        q = [x+(d if y == O else -d) for x, d in zip(base, delta)]
        unadjusted = [h*odds/(1-h+h*odds) for h in rates[current, y]]
        (a, b), added = hazards(base, q, unadjusted)
        prob += added
        if winner == y:
            g = log(q[first-1]/base[first-1])
            before = score(a, first, second)
            after = score(b, first, second)
            ref = score(unadjusted, first, second)
            output["first"] += g
            output["second"] += after-before
            output["pair"] += g+after-before
            output["base_cost"] += before-ref
            output["alt_cost"] += after-ref
    assert 0 < prob < 1
    output["expected"] += prob


def run(api, root):
    items = model["roster"](api, root, True)
    fits, rows = model["train"](api, items, 1, 0)
    rates = train_second(rows, api["roles"]["model"]["age"])
    for panel in ("later", "alt"):
        results = {odds: defaultdict(Counter) for odds in (.5, 1., 2.)}
        for day, marks, choices in items[panel]:
            for seq in api["src"]["episodes"](marks, choices[0], 1):
                for i, forecast in enumerate(model["forecasts"](api, fits, seq, 1)):
                    c, _, p, r = forecast
                    d, a, b = model["repair"](api, c, p, r)
                    delta = [v*min(a, b) for v in d]
                    outcome = result(seq, i)
                    for odds, days in results.items():
                        one(days[day], rates, seq[i][1], outcome, forecast, delta, odds)
        for odds, days in results.items():
            summary = {k: fsum(row[k]/row["n"] for row in days.values())/len(days)
                       for k in ("first", "second", "pair", "base_cost", "alt_cost", "seen", "expected")}
            print(json.dumps(dict(panel=panel, odds=odds, mean=summary, days=days), allow_nan=False))


def test():
    seq = [(1, O), (4, W), (5, W), (101, MIX), (102, W)]
    assert result(seq, 0) == (W, 3, 100)
    assert result(seq, 2) == (MIX, 96, 96)
    assert result(seq, 4) == (0, END, END)
    assert result([(1, O), (4, W), (102, O)], 0) == (W, 3, END)
    for second in (2, 100, END):
        assert abs(score([.5]*100, 1, second)-min(99, second-1)*log(.5)) < 1e-12
    (a, b), both = hazards([.2, .3, .2], [.2, .35, .15], [.5]*3)
    assert abs(a[1]-.375) < 1e-12 and abs(b[1]-.625) < 1e-12
    assert abs(both-(.2*a[1]+(.2*(1-a[1])+.3)*a[2])) < 1e-12
    print("Second start, intervening events and reserve checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        test()
    elif len(sys.argv) == 3:
        run(model["helpers"](Path(sys.argv[2])), Path(sys.argv[1]))
    else:
        raise SystemExit("Pass --test or data_root helper_folder")
