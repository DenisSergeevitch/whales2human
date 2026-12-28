"""Use the published #55 anchors and path IDs, bypassing trials and scoring."""
from collections import Counter
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pacific_arrival as pa


def verify(root):
    name = "1706_20170716_034821_568.flac"
    manifest = Path(pa.__file__).with_name("pacific-arrival.sha256")
    digest = next(s.split()[0] for s in manifest.read_text().splitlines() if name in s)
    x = pa.filtered(root/name, digest)
    original = pa.detect(x, pa.DEV, Counter(), False)
    # Removing the entire waveform tests independence of the phone-2 replay.
    x[2] = 0
    ablated = pa.detect(x, pa.DEV, Counter(), False)
    for t, first, second in [(674119, 13, 1), (1068815, 1, 13),
                             (1135726, 1, 13), (1839502, 133, 132)]:
        expected = []
        targets = []
        for key in (first, second):
            history = [p.t for p in original if p.path == key and p.t <= t][-4:]
            expected.append(history[-1]+median(v-u for u, v in zip(history, history[1:])))
            ids = {p.path for p in ablated if p.t == history[-1]}
            past = [p.t for p in ablated if p.path in ids and p.t <= t][-4:]
            future = [p for p in ablated if p.path in ids and p.t > t]
            assert past == history
            targets.append(future[0] if future else None)
        print(t, expected[1]-expected[0], end=" ")
        if all(targets):
            a, b = targets
            print(b.t-t, a.t-t, b.t-a.t, (b.t+b.lag)-(a.t+a.lag))
        else:
            assert targets[0] is None and targets[1] is not None
            print(targets[1].t-t, "no A return")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
