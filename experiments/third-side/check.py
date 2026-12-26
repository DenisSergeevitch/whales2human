"""Separate replay via raw PDF operators, shifted template and Cartesian vectors."""
import hashlib
import math
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import measured_check  # noqa: E402


def sides(t, p, data):
    depths, ranges = data[60*t]
    if len(ranges) != 3:
        return None
    opposite, arms = None, []
    for key, slant in sorted(ranges.items()):
        dz = depths[key[0]] - depths[key[1]]
        if slant**2 - dz**2 < 10000:
            return None
        side = math.sqrt(slant**2 - dz**2)
        if p in key:
            arms.append(side)
        else:
            opposite = side
    a, b = arms
    if abs(a - b) < opposite < a + b:
        return a, b, opposite


def recount(root):
    for file, digest in (
        ("latte.pdf", "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"),
        ("swss.pdf", "d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3"),
    ):
        if hashlib.sha256((root / file).read_bytes()).hexdigest() != digest:
            raise ValueError(file)
    data = measured_check.raw(root / "latte.pdf")
    _, marks = measured_check.gulf(root / "swss.pdf")
    gains = []
    kinks = {"QR": [], "P": []}
    hits = 0
    for t in range(675, 931):
        for p in "ABC":
            if data[60*t][0].get(p, 0) < 300:
                continue
            old, now, end = [sides(k, p, data) for k in (t-2, t+2, t+7)]
            if None in (old, now, end):
                continue
            a, b, c = now
            # Put Q at zero, R at c, then solve for P above QR.
            x = (a*a - b*b + c*c)/(2*c)
            point = complex(x, math.sqrt(a*a - x*x))
            q = 30*point/a
            r = c + 30*(point-c)/b
            moved = (abs(point-q), abs(point-r), abs(q-r))
            hit = t in marks[p]
            hits += hit
            saved = []
            for past, current, future, new in zip(old, now, end, moved):
                predicted = current + (current-past)*300/480
                revised = predicted + hit*(new-current)
                change = predicted - revised
                group = "QR" if len(saved) == 2 else "P"
                if change > 0:
                    kinks[group].append(((predicted-future)/change, change))
                saved.append(abs(future-predicted) - abs(future-revised))
            gains.append((saved[2], mean(saved[:2])))
    for group, values in kinks.items():
        n = len(gains) * (2 if group == "P" else 1)
        slope = sum(delta if k <= 0 else -delta for k, delta in values)
        print(group, "derivative", round(slope/n, 5))
        w = gain = 0
        for knot, delta in sorted(values) + [(1, 0)]:
            if slope >= 0:
                break
            if knot > 0:
                gain -= slope*(min(knot, 1)-w)
                w = min(knot, 1)
                slope += 2*delta
                if w == 1:
                    break
        print(group, "best weight", round(w, 5), "gain", round(gain/n, 5))
    print("rows marked gain-QR gain-P", len(gains), hits,
          *(f"{mean(v):.5f}" for v in zip(*gains)))


if __name__ == "__main__":
    recount(Path(sys.argv[1]))
