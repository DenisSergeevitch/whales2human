"""Exact population scores, conditional on issue. No sampled data."""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def score(ratio, selective):
    total = Counter()
    for m, h, shock in product((0, 1), (0, 1), (-1, 1)):
        r = F(2+m+h, 10)
        b = r + F(shock, 20)
        a = b*(1+9*ratio)/10
        x, y = a*(F(2, 5) if selective else F(3, 4)), 3*b/4
        # Observed departures x and y, missing stays u and v.
        u, v = (1-a)/20, (1-b)/20
        la, lb = a-x+u, b-y+v
        w = (1-la)*(1-lb)
        d = y/(1-lb)-x/(1-la)
        total.update(lossCue=la, lossControl=lb, complete=w)
        for key, delta, mass in [
            ("truth", b-a, 1), ("seen", d, w),
            ("low", y-x-la, 1), ("high", y+lb-x, 1),
            ("dropLow", d*w-(1-w), 1), ("dropHigh", d*w+(1-w), 1),
            ("halfWorst", y-x-la+max(0, la/2-(a-x))+max(0, lb/2-v), 1),
            ("cueOnly", y-a, 1), ("controlOnly", b-x-la, 1)
        ]:
            total[key+"D"] += mass*delta
            total[key+"G"] += mass*r*(delta-r/4)/4
            total[key+"Swap"] += mass*r*(-delta-r/4)/4
    return {k: v/(total["complete"] if k.startswith("seen") else 8) for k, v in total.items()}


def direct(ratio, selective):
    """Separate enumeration over true caller, outcomes, retention and completions."""
    sums = Counter()
    for m, h, plus, wrong, a, b, i, j in product(range(2), repeat=8):
        r = F(20+10*m+10*h, 100)
        risk = r + F(10*plus-5, 100)
        probs = (F(1, 10), risk if wrong else ratio*risk, risk,
                 F(95 if not a else 40 if selective else 75, 100),
                 F(75 if b else 95, 100))
        weight = F(1, 8)
        for event, p in zip((wrong, a, b, i, j), probs):
            weight *= p if event else 1-p
        both = i*j
        sums.update(complete=weight*both, lossCue=weight*(1-i), lossControl=weight*(1-j))
        for key, x, y in (("truth", a, b), ("seen", a, b),
                          ("low", a if i else 1, b if j else 0),
                          ("high", a if i else 0, b if j else 1),
                          ("dropLow", a if both else 1, b if both else 0),
                          ("dropHigh", a if both else 0, b if both else 1),
                          ("cueOnly", a, b*j), ("controlOnly", a if i else 1, b)):
            mass = weight*both if key == "seen" else weight
            sums[key+"D"] += mass*(y-x)
            base = (x-3*r/4)**2 + (y-3*r/4)**2
            for suffix, p, q in [("G", r/2, r), ("Swap", r, r/2)]:
                sums[key+suffix] += mass*(base-(x-p)**2-(y-q)**2)/2
    return {k: v/sums["complete"] if k.startswith("seen") else v for k, v in sums.items()}


def show(values):
    return " ".join(f"{float(x):+.8f}" for x in values)


if __name__ == "__main__":
    for percent, selective in [(50, False), (67, False), (100, False), (100, True)]:
        args = F(percent, 100), selective
        values = score(*args)
        check = direct(*args)
        assert all(values[key] == v for key, v in check.items())
        print("R%", percent, "selective", selective, "lossCue lossControl complete",
              show(values[k] for k in ("lossCue", "lossControl", "complete")))
        print("                 D           G        swapped")
        for key in ("truth", "seen", "low", "high", "dropLow", "dropHigh", "halfWorst",
                    "cueOnly", "controlOnly"):
            print(f"{key:12}", show(values[key+s] for s in ("D", "G", "Swap")))
        low = values["lowG"]
        for key in ("truth", "cueOnly", "controlOnly"):
            full = values[key+"G"]
            root = -low/(full-low)
            print("rescue", key, "lower G at half", show([(low+full)/2]),
                  "zero", root, show([root]) if 0 <= root <= 1 else "outside [0,1]")
    print("Direct path enumeration matched all original and full one-arm scores.")
