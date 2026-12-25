"""Last-gap prediction conditional on recorded pulse shape. No label fitting."""
import itertools
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

MS = 48
MIN, MAX, LEAD, STOP = 250*MS, 1200*MS, 40*MS, 1500*MS


def load(path):
    clips = {}
    for line in Path(path).read_text().splitlines():
        key, name, *v = line.split()
        if key == "clip":
            day, kind, size, _, _ = v
            if kind == "plain" and name != "30326683.wav":
                clips[name] = (day, int(size), [], [])
        elif name in clips:
            clips[name][2].append(int(v[0]))
            clips[name][3].append(int(v[1]))
    return clips


def trials(t, d, size, flow):
    """Report each decision as A1, A2, B1, B2, B3 with -1 for no match."""
    def last(i):
        for j in range(i-1, -1, -1):
            if t[i]-t[j] > MAX:
                break
            if abs(d[j]-d[i]) <= 6:
                return j
        return -1

    def separate(k):
        return all(abs(d[k]-d[j]) >= 18 and abs(t[k]-t[j]) >= LEAD
                   for j in (b, i))

    for i, now in enumerate(t):
        b = last(i)
        if now + STOP + LEAD >= size:
            flow["edge"] += 1
        elif b < 0:
            flow["alone"] += 1
        elif now - t[b] < MIN:
            flow["short"] += 1
        elif any(abs(d[j]-d[i]) < 12 for j in range(b+1, i)):
            flow["ambiguous"] += 1
        else:
            a = i-1
            prev = last(a) if b < a and separate(a) else -1
            cue = prev >= 0 and t[a]-t[prev] >= MIN and separate(prev)
            flow["cue" if cue else "ref"] += 1
            nxt = -1
            for j in range(i+1, len(t)):
                if t[j]-now > STOP:
                    break
                if abs(d[j]-d[i]) <= 6:
                    if t[j]-now <= LEAD:
                        flow["before"] += 1
                    else:
                        nxt = j
                        break
            yield prev if cue else -1, a if cue else -1, b, i, nxt


def report(label, rows):
    days = sorted({r[0] for r in rows})
    gains, bounds = [], []
    for day in days:
        group = [r for r in rows if r[0] == day]
        scored = [(b, p) for _, b, p, _ in group if b is not None]
        if scored:
            base = statistics.mean(b for b, p in scored)
            prop = statistics.mean(p for b, p in scored)
            gains.append(base-prop)
            print("day", label, day, len(group), len(scored),
                  sum(b > p for b, p in scored), round(base, 6), round(prop, 6))
        else:
            print("day", label, day, len(group), 0)
        bounds.append(statistics.mean(m for _, _, _, m in group))
    if gains:
        n = len(gains)
        tail = sum(sum(a*b for a, b in zip(signs, gains)) >= sum(gains)
                   for signs in itertools.product((-1, 1), repeat=n))
        print("mean", label, n, round(statistics.mean(gains), 6), tail, 2**n)
        if n > 1:
            print("omit", label, *[round((sum(gains)-x)/(n-1), 6) for x in gains])
    if bounds:
        print("ceiling", label, round(statistics.mean(bounds), 6))


def main(path):
    clips = load(path)
    groups = defaultdict(list)
    real = 0
    for name, (date, size, t, d) in clips.items():
        until = -1
        flow = Counter()
        for u, a, b, i, j in trials(t, d, size, flow):
            cue = u >= 0
            echo = cue and abs((t[a]-t[i])-(t[u]-t[b])) <= 5*MS
            clean = cue and min(t[u], t[b]) > until
            if clean:
                until = t[i]+STOP
            gap = t[i]-t[b]
            if j < 0:
                x = y = None
                bound = gap/(10*MS)
            else:
                nxt = t[j]-t[i]
                x, y = abs(nxt-gap)/MS, abs(10*nxt-11*gap)/(10*MS)
                bound = x-y
                real += int(cue)
            row = date, x, y, bound
            groups["cue" if cue else "ref"].append(row)
            if clean:
                groups["disjoint"].append(row)
            if cue and not echo:
                groups["unflagged"].append(row)
            print("issue", name, *(t[k] if k >= 0 else -1 for k in (u, a, b, i, j)),
                  int(echo), int(clean), x, y)
        print("flow", name, len(t), dict(flow))
    for label, rows in groups.items():
        report(label, rows)
    rng = random.Random(20261221)
    null = []
    for _ in range(999):
        count = 0
        for day, size, t, d in clips.values():
            lag = rng.sample(d, len(d))
            count += sum(u >= 0 and j >= 0 for u, a, b, i, j in trials(t, lag, size, Counter()))
        null.append(count)
    print("shuffle", real, statistics.median(null), sorted(null)[949],
          (1+sum(x >= real for x in null))/1000)


if __name__ == "__main__":
    main(sys.argv[1])
