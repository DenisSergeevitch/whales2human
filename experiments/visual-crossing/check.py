"""Reconnect paired S130 marks using only each stream's endpoint coordinates."""
import runpy
import sys
from collections import Counter
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

getcontext().prec = 60
LOADER = "6edaaa4309e453e1673a30d1a0c7fc921ec76bdd5153d74c28f636da1c2c8045"
FILES = {"081356": ("scene3", "scene4"), "085452": ("scene8", "scene9")}
CONTROLS = ("joint", "side", "exchange", "sham")


class Gap(NamedTuple):
    seconds: D
    head: str
    sound: str
    joint: str
    side: str
    exchange: str
    sham: str | None


def endpoints(marks):
    """Return first-row indices into a sorted scene. Pair first, screen second."""
    pairs = []
    i = 0
    while i + 1 < len(marks):
        if marks[i+1].time - marks[i].time <= D(".25"):
            pairs.append(i)
            i += 2
        else:
            i += 1
    retained = [i for i in pairs if marks[i].name != marks[i+1].name]
    return retained, len(pairs)


def match(a, b, radius):
    """0 keeps row order and 1 reverses it. Only coordinates enter."""
    def inside(p, q):
        return (p[0]-q[0])**2 + (p[1]-q[1])**2 <= radius**2

    direct = inside(a[0], b[0]) and inside(a[1], b[1])
    crossed = inside(a[0], b[1]) and inside(a[1], b[0])
    if direct == crossed:
        return "both" if direct else "none"
    return int(crossed)


def joint(head, sound):
    if isinstance(head, str) or isinstance(sound, str):
        if isinstance(head, str) and isinstance(sound, str):
            return "both_abstain"
        return "head_abstains" if isinstance(head, str) else "sound_abstains"
    return head if head == sound else "disagree"


def classify(a, b, next_pair, radius):
    ah, bh = [[p.head for p in pair] for pair in (a, b)]
    head = match(ah, bh, radius)
    sound = match([p.sound for p in a], [p.sound for p in b], radius)
    product = (ah[0][0]-ah[1][0]) * (bh[0][0]-bh[1][0])
    shifted = None
    if next_pair:
        shifted = joint(match(ah, [p.head for p in next_pair], radius), sound)

    def label(value):
        if isinstance(value, str) or value is None:
            return value
        return "keep" if a[0].name == b[value].name else "switch"

    return Gap(b[0].time-a[1].time, label(head), label(sound),
               label(joint(head, sound)), label(int(product < 0)) if product else "tie",
               label(int(product > 0)) if product else "tie", label(shifted))


def windows(marks, pairs, radius):
    for i, j in combinations(range(len(pairs)), 2):
        left, right = pairs[i], pairs[j]
        if right-left < 3:  # at least one eligible mark must be hidden
            continue
        future = pairs[j+1] if j+1 < len(pairs) else len(marks)
        yield classify(marks[left:left+2], marks[right:right+2],
                       marks[future:future+2], radius)


def counts(rows, key):
    return Counter(getattr(row, key) for row in rows)


def score(c):
    return c["keep"] - c["switch"]


def summary(rows, key):
    c = counts(rows, key)
    good = [r.seconds for r in rows if getattr(r, key) == "keep"]
    other = [r.seconds for r in rows if getattr(r, key) != "keep"]
    reasons = (("both_abstain", "head_abstains", "sound_abstains", "disagree")
               if key == "joint" else ("none", "both"))
    print(key, len(rows), c["keep"], c["switch"], max(good, default="NA"),
          min(other, default="NA"), *(f"{k}={c[k]}" for k in reasons))


def controls(rows):
    common = [r for r in rows if r.sham is not None]
    reverse = [r for r in common if r.side == "switch"]
    hits = counts(reverse, "joint")["keep"]
    print("common", len(common), "reversed", len(reverse), "joint_keeps", hits,
          "side_ties", counts(common, "side")["tie"])
    totals = []
    for key in CONTROLS:
        c = counts(common, key)
        totals.append(score(c))
        print(key, c["keep"], c["switch"], len(common)-c["keep"]-c["switch"], score(c))
    if not reverse:
        return "untestable"
    return "pass" if hits and totals[0] > max(totals[1:]) else "unsupported"


def synthetic(mark):
    def point(t, name, x, y):
        xy = D(x), D(y)
        return mark(name, D(t), xy, xy)

    a = [point(0, "A", -1, 0), point(".25", "B", 1, 15)]
    b = [point(1, "B", -1, 15), point(2, "A", 1, 0)]
    assert endpoints(a)[0] == [0] and not endpoints(b)[0]
    gap = classify(a, b, [], 2)
    assert (gap.joint, gap.side, gap.exchange) == ("keep", "switch", "keep")
    assert classify(a, b, [], 1).head == "none"
    assert classify(a, b, [], 16).sound == "both"
    swapped = [b[0]._replace(name="A"), b[1]._replace(name="B")]
    assert classify(a, swapped, [], 2).joint == "switch"
    tied = [p._replace(head=(D(0), p.head[1])) for p in b]
    assert classify(a, tied, [], 2).side == "tie"


def audit(data):
    prepared = {}
    print("scene marks unpaired_marks same_name_pairs retained_pairs no_hidden_mark windows")
    for scene, group in sorted(data.items()):
        marks = sorted(group, key=lambda p: p.time)
        pairs, total = endpoints(marks)
        prepared[scene] = marks, pairs
        if "--audit" in sys.argv:
            def dx(i, attr):
                a, b = sorted(marks[i:i+2], key=lambda z: z.name)
                return getattr(b, attr)[0] - getattr(a, attr)[0]
            left = sum(dx(i, "head") > 0 for i in pairs)
            disagree = sum(dx(i, "head") * dx(i, "sound") < 0 for i in pairs)
            flips = [classify(marks[i:i+2], marks[j:j+2], [], 10)
                     for i, j in combinations(pairs, 2)
                     if j-i >= 3 and dx(i, "sound") * dx(j, "sound") < 0]
            print("post hoc", scene, "first name left, opposite directions, acoustic flips, joint keeps",
                  left, disagree, len(flips), counts(flips, "joint")["keep"])
        adjacent = sum(j == i+2 for i, j in zip(pairs, pairs[1:]))
        n = len(pairs)
        print(scene, len(marks), len(marks)-2*total, total-n, n,
              adjacent, n*(n-1)//2-adjacent)
    print("stream windows keeps switches longest_keep_s shortest_nonkeep_s abstentions")
    print("after each common line the columns are keeps switches abstentions score")
    for radius in (10, 5, 20):
        print("\ngate_deg", radius)
        all_rows = {}
        for scene, (marks, pairs) in prepared.items():
            rows = all_rows[scene] = list(windows(marks, pairs, radius))
            print(scene)
            for key in ("head", "sound", "joint"):
                summary(rows, key)
            print("reversed", end=" ")
            summary([r for r in rows if r.side == "switch"], "joint")
            controls(rows)
        if radius == 10:
            statuses = []
            for file, scenes in FILES.items():
                print("file", file)
                statuses.append(controls([r for s in scenes for r in all_rows[s]]))
                print("status", statuses[-1])
            verdict = next((v for v in ("untestable", "unsupported") if v in statuses), "pass")
            print("primary", verdict)
        print("pooled")
        pooled = sum(all_rows.values(), [])
        print("all windows side order", dict(counts(pooled, "side")))
        for key in ("head", "sound", "joint"):
            summary(pooled, key)
        print("reversed", end=" ")
        summary([r for r in pooled if r.side == "switch"], "joint")
        controls(pooled)


if __name__ == "__main__":
    loader = Path("experiments/two-heads-in-view/check.py")
    if sha256(loader.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != LOADER:
        raise ValueError("Expected the T-2948 loader at the registered base")
    parent = runpy.run_path(str(loader))
    synthetic(parent["Mark"])
    audit(parent["load"](Path(sys.argv[1])/"01_data"))
