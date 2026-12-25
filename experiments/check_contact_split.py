"""Independent recount of T-550 from PDF operators and the supplementary workbook."""
import argparse
import hashlib
import re
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path
from statistics import mean

from openpyxl import load_workbook
from pypdf import PdfReader


def require(test, why):
    if not test:
        raise ValueError(why)


def points(stream, left, right):
    """Eight cubic curves in the translated frame, fill only (ignore outlines)."""
    for x, y in re.findall(rb"q 1 0 0 1 ([.\d]+) ([.\d]+) cm 0 0 m\n(?:[^\n]+ c\n){8}f\nQ",
                           stream):
        if left < float(x) < right:
            yield float(x), float(y)


def read_pdf(path):
    book = PdfReader(path)
    panel = book.pages[29]["/Contents"].get_data()
    # Bottom-up coordinates. Read the foreground time marks only.
    front = panel.split(b"479.146 575.084 cm 0 0 m")[-1]
    ticks = sorted(float(x) for x in re.findall(
        rb"q 1 0 0 1 ([.\d]+) [.\d]+ cm 0 0 m\n\.11[56] [^\n]+ l\n[^\n]+ c\n0 0 l\nf\nQ",
        front) if 479 <= float(x) < 519)
    clock = [1440 + 180*(x-480.562)/10.783 for x in ticks]
    require(len(clock) == 424, "S8D clock")

    # Fig 4E has different axes. Convert its zero and ten ticks by whale.
    page = book.pages[15]["/Contents"].get_data()
    axes = sorted(map(float, re.findall(rb"1 85.04 (\S+) cm 0 0 m\n-.317 0 l\nS", page)),
                  reverse=True)
    dist = defaultdict(list)
    for x, y in points(page, 93, 213):
        r = next(i for i, zero in enumerate(axes[1::2]) if y + .54 > zero)
        t = (x-94.232)*652.076/117.421 + clock[0]
        gap = (y + .536 - axes[2*r+1])*10/(axes[2*r] - axes[2*r+1])
        dist[r].append((t, gap))

    label = "Rounder Aurora Ariel Atwood Snow Soursop Accra YoY Fruit Allan Lady".split()
    video, gaps = defaultdict(dict), defaultdict(dict)
    for x, y in points(panel, 250, 334):
        r = round((711.54-y)/15.334)
        t = (x-254.778)*652.076/77.665 + clock[0]
        stamp = min(clock, key=lambda s: abs(t-s))
        w = label[r]
        require(abs(stamp-t) < .05 and w not in video[stamp], "S8B time or duplicate")
        video[stamp][w] = int(y + 15.334*r > 711.54)
        other, gap = min(dist[r], key=lambda pair: abs(pair[0]-stamp))
        require(abs(other-stamp) < .05, "S8B and 4E frames disagree")
        gaps[stamp][w] = gap
    require(sum(map(len, video.values())) == sum(map(len, dist.values())) == 3451, "marker count")
    for yes in (0, 1):
        values = [gaps[t][w] for t, frame in video.items() for w in frame if frame[w] == yes]
        print("status, n, min/max distance", yes, len(values), min(values), max(values))
    print("seconds, Allan, Soursop, Allan's gap in newborn lengths",
          [(round(t, 4), video[t]["Allan"], video[t].get("Soursop"), round(gaps[t]["Allan"], 4))
           for t in clock if 1729 < t < 1740])
    print("seconds, Rounder", [(round(t, 4), video[t]["Rounder"])
                               for t in clock if 1523 < t < 1528])
    return video


def read_book(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    starts, marks = defaultdict(list), defaultdict(list)
    for line, row in enumerate(wb.active.values):
        if line < 2 or row[0] not in ("CETI23-282", "CETI23-283"):
            continue
        start = (1185 if row[0].endswith("282") else 1618) + row[3]
        starts[row[0]].append(start)
        times = [start]
        for gap in row[4:43]:
            if not gap:
                break
            times.append(times[-1]+gap)
        marks[row[0]].append((line, times, row[4:8]))
    wb.close()
    return starts, marks


def check_clocks(frames, audio):
    """Sweep intervals in half-ns units to distinguish open and closed boundaries."""
    ns = 10**9
    starts, marks = audio

    def patterns(k):
        edits = defaultdict(list)

        def interval(t, low, high, status):
            low, high = max(low, -120*ns), min(high, 120*ns)
            if low <= high:
                edits[low].append((t, status))
                edits[high+1].append((t, -status))

        # A fifth click wins from just after the later click leaves until
        # this one leaves. The left edge of the forecast window is open.
        calls = sorted((round(xs[4]*ns), line, min(g[:2]) >= 1.5*max(g[2:]))
                       for line, xs, g in marks[k] if len(xs) >= 5)
        for t in frames:
            hi = (t-65)*ns
            lo = hi-5*ns
            start, stop = 2*(hi-round(max(starts[k])*ns)), 2*(lo-round(min(starts[k])*ns))
            interval(t, start, stop, 1)  # 1 covered, 2 other, 3 split
            later = hi+120*ns
            for x, _, split in reversed(calls):
                first = 2*max(lo-x, hi-later)+1
                interval(t, max(first, start), min(2*(hi-x), stop), 1+split)
                later = x
        state, out = defaultdict(int), defaultdict(set)
        for shift in sorted(edits):
            if shift > 120*ns:
                break
            for t, delta in edits[shift]:
                state[t] += delta
            covered = frozenset(t for t in frames if state[t])
            out[covered].add(tuple((t, state[t]-2) for t in frames if state[t] >= 2))
        return out

    scale = lcm(*(v.denominator for row in frames.values() for v in row))
    cost = {t: [int(v*scale) for v in row] for t, row in frames.items()}

    def partial(group, exclude):
        totals = set()
        for choices in group:
            vals = [cost[t][flag] for t, flag in choices if t not in exclude]
            totals.add((sum(vals), len(vals)))
        return totals

    left, right = map(patterns, sorted(starts))
    differences = []
    for a, b in product(left, right):
        for (x, n), (y, m) in product(partial(left[a], b), partial(right[b], a)):
            differences.append(Q(x+y, scale*(m+n)))
    limits = float(min(differences)), float(max(differences))
    print("independent patterns", sum(map(len, left.values())), sum(map(len, right.values())),
          "excess vs persistence", *limits)
    return limits


def excess_losses(a, b, y, group, targets):
    """Excess squared loss over firmer persistence, by split status."""
    def excess(w, flag):
        update = Q(-flag if w == "Allan" else flag, 10)
        last = Q(2*b[w]-1, 10)
        residual = (1 + a[w] + b[w]*2 + group)/6 - y[w]
        return (update-last)*(2*residual+update+last)

    return [(excess("Allan", i) + mean(excess(w, i) for w in targets-{"Allan"}))/2
            for i in (0, 1)]


def check(text, video, audio, delay):
    section = text.split(f"delay {delay} excluded")[1]
    report = section.split("times, rows, split")[0]
    reported = [line.split() for line in report.splitlines() if line.startswith(("case ", "whale "))]
    entries = {int(v[1]): v for v in reported if v[0] == "case"}
    whales = {(int(v[1]), v[2]): v for v in reported if v[0] == "whale"}
    require(len(entries)+len(whales) == len(reported), "duplicate entries")
    starts, marks = audio
    losses, grouped = [], defaultdict(list)
    frames = {}
    for t in range(1420, 2070, 5):
        stamps = [min(video, key=lambda v: abs(v-u)) for u in (t-8, t-3, t+5)]
        if any(abs(v-u) > 1 for v, u in zip(stamps, (t-8, t-3, t+5), strict=True)):
            continue
        a, b, y = (video[s] for s in stamps)
        prior = (a.keys() & b.keys()) - {"YoY", "Ariel"}
        targets = prior & y.keys()
        if "Allan" not in targets or len(targets) < 3:
            continue
        group = Q(sum(b[w] for w in prior), len(prior))
        if delay == 65:
            frames[t] = excess_losses(a, b, y, group, targets)
        high = t - delay
        files = [k for k, v in starts.items() if min(v) <= high-5 and max(v) >= high]
        if len(files) != 1:
            continue
        k, = files
        candidates = [(xs[4], i, xs, g) for i, xs, g in marks[k]
                      if len(xs) > 4 and high-5 < xs[4] <= high]
        if not candidates:
            continue
        fifth, line, xs, g = max(candidates)
        split = all(early/late >= 1.5 for early in g[:2] for late in g[2:])
        conflict = any(abs(s-r) <= .002 for j, other, _ in marks[k] if j != line
                       for r in other for s in xs[:5])
        v = entries.pop(t)
        require((int(v[2]), int(v[3]), int(v[5]), int(v[6])) ==
                (int(k[-3:]), line, split, conflict) and abs(float(v[4])-t+fifth)<1e-8
                and all(abs(float(u)-s) < .001 for u, s in zip(v[7:10], stamps, strict=True)),
                f"cue {t}")
        total = [Q(0)]*6
        for w in targets:
            weight = Q(1, 2 if w == "Allan" else 2*(len(targets)-1))
            p = (1 + a[w] + b[w]*2 + group)/6
            direction = Q(-1 if w == "Allan" else 1, 10)
            firm = p + Q(2*b[w]-1, 10)
            probs = (p, p+direction*split, p+Q(split, 10), firm,
                     max(0, min(1, firm+direction*split)), p+direction)
            loss = [(f-y[w])**2 for f in probs]
            got = list(map(float, whales.pop((t, w))[3:]))
            want = [a[w], b[w], y[w], group, p, probs[1], *loss[:2]]
            require(all(abs(m-n)<1e-9 for m,n in zip(want, got, strict=True)), f"whale {t} {w}")
            total = [s+q*weight for s, q in zip(total, loss, strict=True)]
        require(abs(total[0]-total[1]-float(v[-3])) < 5.1e-8, f"gain {t}")
        losses.append(total)
        grouped[k].append((int(split), total[0]-total[-1]))
    require(not entries and not whales, "extra entries")
    scores = list(map(mean, zip(*losses, strict=True)))
    fields = section.split("persist-split combined ")[1].splitlines()[0].split()
    require(all(abs(score-float(fields[j])) < 5.1e-8
                for score, j in zip(scores, (0, 1, 2, 6, 8, 3), strict=True)), "aggregate losses")
    print("delay, times, H, sex, all-up, persist, combined, always-sex", delay, len(losses),
          *(round(float(s), 9) for s in scores))
    null = []
    for group in grouped.values():
        n = len(group)
        null.append([sum(group[j][1] for j in range(n) if group[j-i][0]) for i in range(n)])
    shifts = list(product(*null))
    print("rotations", sum(sum(v) >= (scores[0]-scores[1])*len(losses) for v in shifts), len(shifts))
    if delay == 65:
        limits = check_clocks(frames, audio)
        bounds = text.split("fixed rule excess range ")[1].splitlines()[0].split()
        require(all(abs(v-float(s)) < 1e-12 for v, s in zip(limits, bounds, strict=True)),
                "independent clock range")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("paper", "workbook", "details"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    for path, digest in [
        (args.paper, "8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0"),
        (args.workbook, "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625"),
    ]:
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, "unexpected source")
    video, audio = read_pdf(args.paper), read_book(args.workbook)
    data = args.details.read_bytes()
    text = data.decode("utf-16" if data.startswith(b"\xff\xfe") else "utf-8-sig")
    for delay in (65, 5):
        check(text, video, audio, delay)


if __name__ == "__main__":
    main()
