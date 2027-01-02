"""Replay the five #55 July minutes, including the full path reconstruction."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pacific_arrival as pa


def sign(x):
    return (x > 0) - (x < 0)


def score(r, paths, counts):
    history = tuple(tuple(p.t for p in paths[k] if p.t <= r.b_time)[-4:]
                    for k in (r.a, r.b))
    a, b = (next((p for p in paths[k] if p.t > r.b_time), None)
            for k in (r.a, r.b))
    counts["cases"] += 1
    if r.actual is not None:
        assert b.t-r.b_time == r.actual
        counts["B"] += 1
        for label, guess in (("median", r.gap), ("away", r.gap+1000*sign(r.phase)),
                             ("last", r.last)):
            counts[label] += abs(r.actual-guess)
    status = "missing"
    if a and b and max(a.t, b.t)-r.b_time <= 200000:
        status = "started"
        if min(a.t, b.t)-r.b_time > 2500:
            status = "close"
            delta = b.t-a.t
            if abs(delta) > 2500:
                status = "resolved"
                for label, guess in (("projected", r.phase),
                                     ("recent", r.phase+r.last-r.gap), ("Afirst", 1)):
                    counts[label] += int(sign(guess) == sign(delta))
                other = delta+b.lag-a.lag
                if abs(other) > 2500:
                    counts["both"] += 1
                    counts["bothRight"] += int(sign(other) == sign(delta) == sign(r.phase))
    counts[status] += 1
    if r.condition == "near":
        print("near", r.b_time, r.phase, r.gap, r.last, r.actual, status,
              *[(p.t, p.lag) if p else None for p in (a, b)])
    return history, b.t if b else None


def show(label, counts):
    n = counts["B"]
    scores = [round(counts[k]/(100*n), 4) for k in ("median", "away", "last")] if n else []
    print(label, *(counts[k] for k in ("cases", "missing", "started", "close",
          "resolved", "projected", "recent", "Afirst", "both", "bothRight", "B")), scores)


def replay(root):
    manifest = Path(pa.__file__).with_name("pacific-arrival.sha256")
    totals = defaultdict(Counter)
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if pa.DEV not in name:
            continue
        x = pa.filtered(root/name, digest)
        print(name)
        for witness in ("either", "two", "three"):
            info = Counter()
            pulses = pa.detect(x, pa.DEV, info, False, witness)
            paths = defaultdict(list)
            for p in pulses:
                paths[p.path].append(p)
            rows = list(pa.trials(name, pulses, info))
            print(witness, *(info[k] for k in ("peaks", "retained", "opportunities",
                                               "other phase")))
            matches = set()
            for band in ("near", "far"):
                counts = Counter()
                for r in rows:
                    if r.condition == band:
                        key = score(r, paths, counts)
                        if band == "near":
                            matches.add(key)
                totals[witness, band].update(counts)
                show(band, counts)
            if witness == "either":
                original = matches
            print("kept/lost/new", len(original & matches), len(original-matches),
                  len(matches-original), flush=True)
    for key, counts in totals.items():
        show(" ".join(key), counts)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
