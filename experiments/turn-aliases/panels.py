"""Rebuild T-429 sets. Keep call and control locations fixed afterwards."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LOCAL = {
    "tools/s06.py": "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225",
    "experiments/nose-axis/stays.csv": "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82",
    "experiments/heard-call.sha256": "04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3",
    "experiments/heard_call.py": "66957ed5989a64a1634e6f896cb9807b5195ffb9b44ee955aba3b04e8d280c80",
    "experiments/stillness.py": "d7b54667808defb25649016fb7e04246e579f5880240de8f942400812cc403fa",
}
for name, digest in LOCAL.items():
    if sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise SystemExit(f"Use main bcb66bea4 for {name}")

sys.path[:0] = [str(ROOT / "experiments"), str(ROOT / "tools")]
import heard_call
import stillness
import s06

# Last five one-second turns and the two-second turn of interest.
OFFSETS = np.array([-50, -40, -30, -20, -10, 0, 20, 40])
CLOCKS = {"091a": [6432], "078c": [16346]}
MIRROR = {"106b", "114b", "119b"}


@dataclass
class Event:
    panel: int
    row: int
    at: np.ndarray
    published: float


@dataclass
class Record:
    label: str
    day: str
    linked: str
    events: list
    ticks: np.ndarray
    angles: np.ndarray


def read(root, blame):
    def repaired(file, **kwargs):
        m = s06.loadmat(file, repair=s06.ALL + ("posture",), blame=blame, **kwargs)
        print(Path(file).name, *s06.notes(m), file=sys.stderr)
        return m

    original = heard_call.loadmat
    try:
        if blame:
            heard_call.loadmat = repaired
        tags, spent, _ = stillness.read(root)
    finally:
        heard_call.loadmat = original
    earlier = stillness.select(tags, spent, "fresh")[0]
    later = stillness.select(tags, spent, "rest", done=stillness.times(tags, spent))[0]
    return tags, {1: earlier, 3: later}


def share(item):
    return stillness.share(item["after"][0, 1], item["after"][1:, 1])


def original(root):
    _, sets = read(root, None)
    for panel, expected in [(1, (302, "44.7")), (3, (297, "42.5"))]:
        kept = sets[panel]
        rate = f"{100 * np.mean([share(item) for item in kept]):.1f}"
        print(f"T-429 original P{panel} n={len(kept)} score={rate}%")
        assert (len(kept), rate) == expected


def records(root, blame):
    tags, sets = read(root, blame)
    groups = stillness.linked(tags)
    omitted = Counter()
    events = {label: [] for label in tags}
    for panel, kept in sets.items():
        for item in kept:
            label = item["tag"]
            if label == "115b":
                omitted[panel, "posture"] += 1
                continue
            unit = "sw" + item["date"][:2] + "_" + label
            breaks = s06.jumps(unit) + CLOCKS.get(label, [])
            if any(abs(t * 10 - k) <= 50 for t in breaks for k in item["at"]):
                omitted[panel, "jump"] += 1
                continue
            events[label].append(Event(panel, item["row"], item["at"], share(item)))
        print(f"{blame} P{panel} selected={len(kept)} lost_115b={omitted[panel, 'posture']}"
              f" lost_jump={omitted[panel, 'jump']}")

    out = []
    for label, group in events.items():
        if not group:
            continue
        group.sort(key=lambda e: e.at[0])
        assert np.all(np.diff([e.at[0] for e in group]) >= 40)
        used = np.unique(np.concatenate([e.at for e in group])[:, None] + OFFSETS)
        tag = tags[label]
        angles = tag.x[used, 1:4].copy()
        assert np.isfinite(angles).all()
        # The date omission groups both sides of midnight. Keep the original
        # transitive T-429 wearer grouping as a separate omission analysis.
        day = "15_090+091" if tag.date in ("15_090", "15_091") else tag.date
        out.append(Record(label, day, groups[tag.date], group, used, angles))
    return out
