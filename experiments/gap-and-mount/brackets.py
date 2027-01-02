"""Post-selection diagnostic. Can wider brackets recover lost opportunities?"""
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median, mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio
import sound


def report(events, optical, edges, receiver):
    errors, changes, scores = {}, {}, defaultdict(list)
    print("track losses bracketed matched comparisons faster")
    for (scene, track), (file, _, ts, xy) in audio.tracks(events, optical):
        all_times = [D(r["T_H0"]) for r in events[file]]
        loc = {i: xy[t] for i, t in enumerate(ts) if t in xy}
        lost = {i for i, t in enumerate(ts)
                if min(abs(k - sound.sample(t)) for k in edges[file][receiver]) > 256}
        base = [i for i in range(1, len(ts)-1)
                if all(D(".05") <= abs(ts[j]-ts[i]) <= D(".6") for j in (i-1, i+1))
                and sum(abs(t-ts[i]) <= D(".002") for t in all_times) == 1]

        def speed(l, r):
            return abs(loc[r]-loc[l])/float(ts[r]-ts[l])

        n = count = 0
        fractions = []
        for i in base:
            if i not in lost:
                continue
            left = max((x for x in loc if x < i), default=None)
            right = min((x for x in loc if x > i), default=None)
            if left is None or right is None or max(ts[i]-ts[left], ts[right]-ts[i]) > D(".6"):
                continue
            n += 1
            v, span = speed(left, right), ts[right]-ts[left]
            votes = []
            for j in base:
                l, r = left+j-i, right+j-i
                if j in lost or l not in loc or r not in loc or not (r < left or l > right):
                    continue
                if not all(D(".05") <= abs(ts[x]-ts[j]) <= D(".6") for x in (l, r)):
                    continue
                width = ts[r]-ts[l]
                if max(width, span)*4 > min(width, span)*5:
                    continue
                w = speed(l, r)
                votes.append(1 if v > w else .5 if v == w else 0)
                key = track, j, l, r
                if j in loc:
                    p = loc[l] + float((ts[j]-ts[l])/width)*(loc[r]-loc[l])
                    errors[key] = abs(p-loc[j]), abs(loc[l]-loc[j])
                    if j-1 in loc and j+1 in loc:
                        changes[key] = abs(w-speed(j-1, j+1))
            if votes:
                fractions.append(mean(votes))
                count += len(votes)
        if fractions:
            scores[scene].append(mean(fractions))
        print(track, len(lost), n, len(fractions), count,
              audio.fmt(mean(fractions) if fractions else None))
    print("scene means", *[f"{s}={mean(x):.6f}" for s, x in scores.items()])
    print("equal scenes", audio.fmt(mean(map(mean, scores.values())) if scores else None))
    if errors:
        ordered = tuple(errors.values())
        print("control centres/spans, median errors interpolation carry, improved", len(ordered),
              *(audio.fmt(median(x)) for x in zip(*ordered)),
              audio.fmt(mean(1 if x < y else .5 if x == y else 0 for x, y in ordered)))
    print("speed check n median", len(changes),
          audio.fmt(median(changes.values()) if changes else None))


if __name__ == "__main__":
    events, pictures, triggers, _ = sound.replay(Path(sys.argv[1]))
    for channel in ("main", "H1"):
        print(channel)
        report(events, pictures, triggers, channel)
