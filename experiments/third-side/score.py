"""Third side of the Gulf triangle. Run with DIR [--details] outside the data tree."""
import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import measured_companion as mc, trio_choice  # noqa: E402


def inputs(root):
    for name, digest in (("swss.pdf", mc.SWSS), ("latte.pdf", mc.LATTE)):
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected version of {name}")
    panels = trio_choice.gulf(root / "swss.pdf")
    flags = np.array([[panels[p][60*t][1] for t in range(675, 931)]
                      for p in ("low", "top", "mid")])
    return mc.plots(root / "latte.pdf"), flags


def triangle(column):
    """Horizontal AB, BC, AC in metres, or None for incomplete or invalid geometry."""
    if not np.isfinite(column).all():
        return None
    depth, slant = column[:3], column[3:]
    gap = abs(depth - np.roll(depth, -1))
    if (slant <= gap).any() or 2 * max(slant) > sum(slant) + 20:
        return None
    sides = np.sqrt(slant**2 - gap**2)
    if min(sides) < 100 or 2 * max(sides) >= sum(sides):
        return None
    return sides


def forecast(old, now, rate):
    """In caller-relative order PQ, PR, QR. No later dots or flags needed."""
    x, y, z = now
    cosine = (x*x + y*y - z*z) / (2*x*y)
    x, y = x - 30, y - 30
    change = z - np.sqrt(x*x + y*y - 2*x*y*cosine)
    baseline = rate * (old - now)
    return baseline, baseline + (30, 30, change)


def evaluate(arr, flags, shift=0, rate=5/8, verbose=True):
    counts, records = Counter(), []
    grid = (mc.CLOCK - 37732 - 2450) // 3 + 20*shift
    for p, order in enumerate(([0, 2, 1], [0, 1, 2], [2, 1, 0])):
        deep = arr[p, grid] >= 300
        # The shift comparison alone uses the full deep-minute flag count.
        turns = flags[p, deep].sum()
        for i, j in enumerate(grid):
            flag = flags[p, i]
            if not deep[i]:
                counts["depth", flag] += 1
                continue
            old = triangle(arr[:, j - 40])
            now = triangle(arr[:, j + 40])
            if old is None or now is None:
                counts["history" if old is None else "issue", flag] += 1
                continue
            base, extra = forecast(old[order], now[order], rate)
            later = triangle(arr[:, j + 140])
            if later is None:
                counts["future", flag] += 1
                continue
            counts["scored", flag] += 1
            actual = (now - later)[order]
            shifted = (turns - flag) / (deep.sum() - 1)
            err = abs(base - actual)
            delta = abs(extra - actual) - err
            errors = np.array([err, err + flag*delta, err + delta, err + shifted*delta])
            losses = np.stack((errors[:, 2], errors[:, :2].mean(axis=1)))
            records.append((675+i, p, flag, base, extra, actual, losses))
    if verbose:
        stages = ("depth", "history", "issue", "future", "scored")
        print("first disposition, unmarked/marked",
              *(f"{k}={counts[k,0]}/{counts[k,1]}" for k in stages))
    return records


def report(label, rows):
    if not rows:
        print(label, "empty")
        return
    mae = np.mean([r[-1] for r in rows], axis=0)
    print(label, len(rows), sum(r[2] for r in rows), len(set(r[0] for r in rows)),
          *(f"{x:.4f}" for a in mae for x in (*a, a[0]-a[1])))


def weights(rows):
    """Post-score sensitivity. Check both endpoints and every absolute-loss kink."""
    residual = np.array([base - actual for _, _, _, base, _, actual, _ in rows])
    update = np.array([flag*(cue - base) for _, _, flag, base, cue, _, _ in rows])
    for name, columns in (("QR", [2]), ("P", [0, 1])):
        r, u = (v[:, columns].ravel() for v in (residual, update))
        slope = np.mean(np.where(r >= 0, u, -u))
        knots = -r[u > 0] / u[u > 0]
        candidates = [0, 1, *knots[(knots > 0) & (knots < 1)]]
        loss, w = min((np.mean(abs(r + k*u)), k) for k in candidates)
        print(f"{name} derivative {slope:.5f} best weight {w:.5f} gain {np.mean(abs(r))-loss:.5f}")


def check_cutoff(arr, flags, rows):
    """Later marks can affect the shift control, never the issued forecast."""
    for minute in sorted({r[0] for r in rows}):
        altered = flags.copy()
        altered[:, minute-675+1:] ^= 1
        replay = evaluate(arr, altered, verbose=False)
        for before, after in zip(rows, replay, strict=True):
            if before[0] == minute:
                assert before[:3] == after[:3]
                np.testing.assert_array_equal(before[3:5], after[3:5])
                np.testing.assert_array_equal(before[-1][:, :2], after[-1][:, :2])
    print("later flag check", len(rows), "forecasts unchanged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cutoff", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    arr, flags = inputs(args.root)
    rows = evaluate(arr, flags)
    print("group rows marked minutes | QR then P sides: motion cue always shifted gain (m)")
    report("all", rows)
    for p, name in enumerate("ABC"):
        report(name, [r for r in rows if r[1] == p])
        report("omit-"+name, [r for r in rows if r[1] != p])
    report("early-A", [r for r in rows if r[0] <= 814 and r[1] == 0])
    report("early", [r for r in rows if r[0] <= 814])
    report("late", [r for r in rows if r[0] > 814])
    hours = Counter(r[0]//60 for r in rows)
    if hours:
        hour = min(hours, key=lambda h: (-hours[h], h))
        report(f"omit-{hour}h", [r for r in rows if r[0]//60 != hour])
    for flag in (0, 1):
        part = [r for r in rows if r[2] == flag]
        print("flag", flag, "QR already closing", sum(r[3][2] > 0 for r in part), "/", len(part))
        report(f"flag-{flag}", part)
    for shift in (-1, 1):
        report(f"clock{shift:+d}", evaluate(arr, flags, shift))
    report("stationary", evaluate(arr, flags, rate=0))
    if rows:
        weights(rows)
    if args.cutoff:
        check_cutoff(arr, flags, rows)
    if args.details:
        print("marked: minute P motion-QR cue-QR observed-QR gain-QR gain-P")
        for t, p, flag, pred, cue, actual, losses in rows:
            if flag:
                print(t, "ABC"[p], *(f"{x:.4f}" for x in
                                     (pred[2], cue[2], actual[2], *(losses[:, 0]-losses[:, 1]))))


if __name__ == "__main__":
    main()
