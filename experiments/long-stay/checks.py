"""Attempts to break the score of long_stay.py, all named in the plan except where it says otherwise. checks.py D
D also holds S06/ (24 files). Needs tools/s06.py on the path."""
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import long_stay as b

D = sys.argv[1]
H, true, G, near, heard, far = b.load(D)
S = near + heard

print("NAMED IN THE PLAN")
for long in (25, 30):
    b.LONG = long
    q = b.load(D)
    b.say(f"stays from {long} min", q[3] + q[4])
    b.say("   not near", q[5])
b.LONG = 20
for x in sorted({s[0] for s in S}):
    v = b.tell([s for s in S if s[0] != x])
    print(f"   without {x}: {v[3]:+.1f} ({v[4]:+.1f} to {v[5]:+.1f})")
on = {**{w: G[w][0, 0] for w in G}, **{t: b.CLOCK[t] / 60 for t in b.CLOCK}}
b.say("both tags on for three hours or more at the end", [s for s in S if s[4][0] - max(on[s[1]], on[s[2]]) >= 180])


def after(t, gone, window=None):
    k = np.searchsorted(gone, t, "right")
    return np.r_[gone, np.inf][k] - t <= (window or b.WINDOW)


keep, b.recent = b.recent, after
b.say("backwards: the companion left within 10 min AFTER the end", S)
b.say("   not near", far)
b.recent = keep
back = []
for s in S:
    v = (G if s[2] in G else H[s[2][:8]])[s[2]]
    back.append((*s[:5], v[:-1, 1]))
b.say("the companion's return (end of its hunt) in place of its departure", back)

print("CHOSEN AFTER THE SCORE")
for w in (2, 5, 10, 20):
    b.say("by clicks", heard, w)


def early(t, gone, window=None):
    """gone for more than one minute and at most WINDOW"""
    return keep(t, gone, window) & ~keep(t, gone, 1)


b.recent = early
b.say("a warning: companion gone 1 to 10 min before the end, all near companions", S)
b.say("   by clicks", heard)
b.say("   four near whales by depth", near)
b.say("   not near", far)
for follow in (0., .1, .2, .3):
    rng = np.random.default_rng(6)
    v = np.array([b.tell(b.slide(H, true, G, rng, follow))[3:6] for _ in range(60)])
    print(f"   made-up companions, {follow:.0%} follow within 10 min, judged by the warning: {v[:, 0].mean():+.1f}, range above 0 in {np.mean(v[:, 1] > 0):.0%}, upper end below the 6.5 found here in {np.mean(v[:, 2] < 6.5):.0%} of 60")
b.recent = keep

# Dominica by depth. Hours on the whale from T-1632, the record that skips 11 s and the one whose clock is lost from T-2899
ON = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642, "sw15_091b": 5373}
sys.path.insert(0, str(b.HERE.parents[1] / "tools"))
import s06  # noqa: E402

Z = defaultdict(dict)
for tag in b.CLOCK:
    for p in Path(D, "S06").glob(f"{tag}prh*.mat"):
        m = s06.loadmat(str(p), repair=("faults", "end"), variable_names=["p", "fs"])
        fs, z = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
        z = z[:int(16346 * fs)] if tag == "sw15_078c" else z
        x = np.flatnonzero(np.diff(np.r_[False, z >= 10, False].astype(int)))
        k = [(i / fs, j / fs) for i, j in zip(x[::2], x[1::2]) if i > 0 and j < len(z) and i / fs >= ON.get(tag, 0) and z[i:j].max() >= 200]
        Z[tag[:8]][tag] = np.array([[(q + (11.23 if tag == "sw15_091a" and q > 6432 else 0) + b.CLOCK[tag]) / 60 for q in d] for d in k])
deep = [s for d, w in sorted(Z.items()) for s in b.stays(w, {}, lambda e, d=d: d)]
b.say("Dominica 2014-15 by depth", deep)
b.recent = early
b.say("   a warning, 1 to 10 min before", deep)
b.recent = keep
print("   first clicks of two whales less than 5 s apart at the end of a long stay, and how far apart they had left 10 m (min):", end=" ")
for s in heard:
    k = s[5][s[5] < s[4][0]]
    if len(k) and s[4][0] - k.max() < 5 / 60:
        left = [Z[s[0]][w][np.searchsorted(Z[s[0]][w][:, 0], s[4][0], "right") - 1, 0] for w in s[1:3]]
        print(f"{s[0]} {left[0] - left[1]:+.2f}", end="; ")
print()
A = b.f.load(str(Path(D) / "GOC"))
first = min(G[w][0, 0] for w in b.NEAR)
low = {w: b.f.dives(*A[w], deep=100)[:, :2] / 60 for w in b.NEAR}
low = b.stays(low, {}, lambda e: f"{int((e - first) // 720)}")
b.say("four near whales, dives from 100 m on in place of 200", low)
b.say("   ALL near companions with that rule, the vote made again", low + heard)
b.recent = early
b.say("   the same from one minute on", low + heard)
b.recent = keep
T = defaultdict(list)
for line in (b.HERE.parent / "company-below/dives.csv").read_text().split()[1:]:
    w, *q = line.split(",")
    T[w].append([datetime.strptime(x, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc).timestamp() / 60 for x in q])
b.say("four near whales, the 252 dives of #1540, which second.py reads", b.stays({w: np.array(v) for w, v in T.items()}, {}, lambda e: f"{int((e - first) // 720)}"))
b.say("Dominica only", [s for s in heard if s[0][:4] in ("sw14", "sw15", "sw18")])
b.say("Azores and Gulf of Mexico", [s for s in heard if s[0][:4] not in ("sw14", "sw15", "sw18")])
end = [s for s in S if b.recent(s[4][:1], s[5])[0]]
print(f"   stays that ended within 10 min of a departure, minutes between: {sorted(round(float(s[4][0] - s[5][s[5] < s[4][0]].max()), 1) for s in end)}")
