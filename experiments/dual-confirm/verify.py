"""Check a relaxed necessary condition in A and enumerate B matches directly."""
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

core = run_path(str(Path(__file__).with_name("check.py")))


def unit(az, el):
    a, e = np.deg2rad(az.astype(float)), np.deg2rad(el.astype(float))
    return np.c_[np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)]


def relaxed(source):
    t, bearing, height, loud, echo, _ = source
    u = unit(bearing, height)
    cos = np.cos(np.deg2rad(6.01))
    nexts = []
    for i in range(len(t)):
        ids = np.arange(t.searchsorted(t[i]+.05), t.searchsorted(t[i]+.45, "right"))
        nexts.append(ids[(u[ids] @ u[i] >= cos) & (abs(loud[ids]-loud[i]) <= 8)])
    count = 0
    stack = [[i] for i in range(len(t)) if loud[i] >= 6]
    while stack:
        seq = stack.pop()
        n = len(seq)
        if n >= 5:
            gaps = np.diff(t[seq])
            body = gaps[:max(3, n-3)]
            median = np.median(body)
            if (.075 <= median <= .190 and body.std() <= .13*body.mean()
                    and gaps.max() == gaps[-1] and gaps[-1] >= 1.05*gaps[-2]
                    and 1.2 <= gaps[-1]/median <= 3.2
                    and np.median(loud[seq]) >= (14 if n >= 8 else 16 if n == 7 else 20)
                    and echo[seq].mean() < .35 and loud[seq].std() <= 4):
                count += 1
        if n >= 14:
            continue
        for j in nexts[seq[-1]]:
            dt = t[j]-t[seq[-1]]
            if n == 1 and not .06 <= dt <= .24:
                continue
            if n > 1 and not .75 <= dt/(t[seq[-1]]-t[seq[-2]]) <= 1.8:
                continue
            if min(u[seq] @ u[j]) >= cos:
                stack.append(seq+[j])
    return count


def scan(times, level, u, target, radius, plant):
    stack = [(s, d, v, False) for s, d, v in zip(times, u, level)
             if abs(s-target[0]) <= radius+1.]
    stack.extend((s, np.array([1., 0., 0.]), 20., True) for s in plant)
    ordered = sorted(stack, key=lambda x: x[0])
    wins = []
    for event in ordered:
        if abs(event[0]-target[0]) > radius:
            continue
        group = [event]
        for gap in target[1:]-target[0]:
            hit = min(ordered, key=lambda row: abs(row[0]-event[0]-gap))
            if abs(hit[0]-event[0]-gap) > .01 or hit[0] <= group[-1][0]:
                break
            group.append(hit)
        if len(group) != len(target):
            continue
        vector = sum(item[1] for item in group)
        if (abs(np.median([item[2] for item in group])-20) <= 8
                and min(item[1] @ vector for item in group) >= np.linalg.norm(vector)*core["ANGLE"]):
            wins.append(all(item[3] for item in group))
    return min(2, len(wins)), int(wins == [True])


def check(folder):
    pairs = core["schedule"](folder)
    count = sum(relaxed(s) for _, s in core["recordings"](folder, core["A"], pairs))
    print("A relaxed strings", count)
    centers = {b: (l+r)/2+off for _, (b, l, r, off) in pairs.items()}
    cases = 0
    for b, s in core["recordings"](folder, core["B"], centers):
        bg = core["background"](s, unit, False)
        c = centers[b]
        for n in (5, 8):
            for radius in (1, 8):
                q = c+np.arange(n)*.12
                q[-1] += .06
                f = q + .3 + np.resize([.003, -.003], n)
                rev = f.copy()
                rev[1:-1] += .06
                tests = [[], f, np.delete(f, n//2), rev]
                got = [scan(*bg[:3], q, radius, p) for p in tests]
                assert got == core["planted"](bg, c, n, radius)
                cases += len(tests)
    print("B scenes verified", cases)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    check(Path(sys.argv[1]))
