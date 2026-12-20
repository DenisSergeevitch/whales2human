"""T03. Rejoin neighboring calls, then score the unchanged W01 forecast again.

Usage: python3 -I experiments/moved_boundary.py S01.csv S05.csv [--details]
Standard library only. Times are in seconds. The plan is moved-boundary-plan.md.
"""
import argparse
import importlib.util
from bisect import bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

spec = importlib.util.spec_from_file_location("closing", Path(__file__).with_name("closing.py"))
closing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(closing)

PRIMARY = .600
EPS = 1e-9


class Call:
    def __init__(self, row, day, group, voice, start, gaps):
        self.row, self.day, self.group, self.voice = row, day, group, voice
        self.gaps = gaps
        self.clicks = [start + t for t in accumulate(gaps, initial=0)]


def load(source, path):
    list(zip(range(1), closing.source_rows(source, path)))  # checks the SHA-256
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(DictReader(stream), 2):
            if source == "dominica":
                tag = row["REC"][:6]
                if tag not in closing.DATES:
                    continue
                gaps = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
                yield Call(number, closing.DATES[tag], tag, (tag, row["Whale"]),
                           float(row["TsTo"]), gaps)
            else:
                gaps = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                yield Call(number, "2023-07-08", row["Recording"],
                           (row["Recording"], row["SegmentWhale"]), float(row["TfS"]), gaps)


def eligible(source, calls):
    """The launch selection, including its cross-tag duplicate rule."""
    seen, chosen = defaultdict(list), []
    for call in calls:
        gaps = call.gaps
        if len(gaps) < 8:
            continue
        if source == "dominica":
            previous = seen[call.day, len(gaps)]
            if any(call.group != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                   for other, old in previous):
                continue
            previous.append((call.group, gaps))
        if closing.opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        call.prefix = [round(g, 7) for g in gaps]
        call.pace = closing.opening(call.prefix)
        if call.pace is not None:
            chosen.append(call)
    return chosen


def match(chosen):
    """Each forecast is (call, k, peers). Only prefixes are used."""
    forecasts = []
    for call in chosen:
        g = call.prefix
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
        if k is None:
            continue
        peers = []
        for other in chosen:
            h = other.prefix
            if other.day != call.day or len(h) < k or max(h[7:k]) >= .100:
                continue
            dt, dp = abs(sum(h[:k]) - sum(g[:k])), abs(other.pace - call.pace)
            if dt <= .100 and dp <= .010:
                peers.append((dt + 4 * dp, other))
        forecasts.append((call, k, [p for _, p in sorted(peers, key=lambda x: x[0])[:3]]))
    return forecasts


class Tracks:
    def __init__(self, calls, key):
        self.key, self.calls = key, defaultdict(list)
        for call in calls:
            self.calls[key(call)].append(call)
        for track in self.calls.values():
            track.sort(key=lambda c: c.clicks[0])
        self.starts = {k: [c.clicks[0] for c in v] for k, v in self.calls.items()}

    def later(self, call, after):
        track = self.calls[self.key(call)]
        return (c for c in track[bisect_right(self.starts[self.key(call)], after):] if c is not call)

    def remaining(self, call, k, threshold):
        """Clicks after gap k once later calls within the threshold have joined."""
        count, last = len(call.gaps) - k, call.clicks[-1]
        if threshold > 0:
            for other in self.later(call, call.clicks[k]):
                if other.clicks[0] - last >= threshold - EPS:
                    break
                count += len(other.clicks)
                last = max(last, other.clicks[-1])
        return count

    def window(self, call, k, seconds=1.0):
        now = call.clicks[k]
        return sum(now + EPS < t <= now + seconds + EPS
                   for c in self.calls[self.key(call)] for t in c.clicks)

    def followed(self, call):
        return any(True for _ in self.later(call, call.clicks[-1]))


def score(forecasts, remaining):
    hits = issued = matched = observed = 0
    expected = 0.0
    for call, k, peers in forecasts:
        hit = remaining(call, k) <= 2
        issued += 1
        hits += hit
        if peers:
            matched += 1
            observed += hit
            expected += sum(remaining(p, k) <= 2 for p in peers) / len(peers)
    return hits, issued, observed, matched, expected, observed - expected


def show(label, result):
    hits, issued, observed, matched, expected, gain = result
    print(f"  {label:<34} {hits}/{issued}  matched {observed}/{matched} vs {expected:.2f}  gain {gain:+.2f}")


def planted(calls, chosen):
    """Cut each qualifying call one gap after its first 100 ms gap from click nine.

    The plan says to cut at that gap, which leaves W01 nothing to forecast.
    """
    chosen, out = set(chosen), []
    for call in calls:
        k = next((i + 1 for i in range(7, len(call.prefix)) if call.prefix[i] >= .100), None) \
            if call in chosen else None
        if k is None or k + 1 >= len(call.clicks):
            out.append(call)
            continue
        head = Call(call.row, call.day, call.group, call.voice, call.clicks[0], call.gaps[:k])
        tail = Call(call.row, call.day, call.group, call.voice, call.clicks[k + 1], call.gaps[k + 1:])
        head.prefix, head.pace = call.prefix[:k], call.pace
        out += [head, tail]
    return out


def overlap_labels(calls):
    """Count labels that timing alone rebuilds: one more than the highest active label."""
    rebuilt, active = 0, defaultdict(list)
    ns = lambda t: round(t * 1e9)
    for c in sorted(calls, key=lambda c: (c.group, ns(c.clicks[0]), c.row)):
        active[c.group] = [(end, n) for end, n in active[c.group] if end >= ns(c.clicks[0])]
        label = 1 + max((n for _, n in active[c.group]), default=0)
        active[c.group].append((ns(c.clicks[-1]), label))
        rebuilt += label == int(c.voice[1])
    return rebuilt


def analyse(source, path, details):
    calls = list(load(source, path))
    chosen = eligible(source, calls)
    forecasts = match(chosen)
    voice, anyone = Tracks(calls, lambda c: c.voice), Tracks(calls, lambda c: c.group)
    same = lambda t: lambda c, k: voice.remaining(c, k, t)
    loose = lambda t: lambda c, k: anyone.remaining(c, k, t)

    print(f"\n{source}: {len(chosen)} eligible, {len(forecasts)} forecasts")
    if source == "birth":
        print(f"  labels rebuilt from timing alone (post hoc): {overlap_labels(calls)}/{len(calls)}")
    launch = score(forecasts, same(0))
    want = {"dominica": (71, 74, 52, 54, 32.67), "birth": (79, 84, 72, 76, 42.17)}[source]
    if launch[:4] + (round(launch[4], 2),) != want:
        raise SystemExit(f"Launch score not reproduced: {launch}")
    primary, harsh = score(forecasts, same(PRIMARY)), score(forecasts, loose(PRIMARY))
    show("launch", launch)
    show("same label, 600 ms (primary)", primary)
    show("any voice, 600 ms", harsh)
    show("no boundaries, 1.0 s, same label", score(forecasts, voice.window))

    followed = [(c, k, [p for p in ps if anyone.followed(p)])
                for c, k, ps in forecasts if anyone.followed(c)]
    show("followed by a later mark, launch", score(followed, same(0)))
    show("followed by a later mark, 600 ms", score(followed, same(PRIMARY)))
    room = [f for f in forecasts if any(len(p.gaps) - f[1] > 2 for p in f[2])]
    show("a peer ran 3+, launch", score(room, same(0)))
    show("a peer ran 3+, 600 ms", score(room, same(PRIMARY)))
    long = [f for f in forecasts if len(f[0].clicks) >= 12]
    show("12+ clicks, launch (post hoc)", score(long, same(0)))
    show("12+ clicks, 600 ms (post hoc)", score(long, same(PRIMARY)))

    groups = sorted({c.day if source == "dominica" else c.group for c, _, ps in forecasts if ps})
    print("  leaving one group out, 600 ms gain / launch gain")
    for g in groups:
        kept = [f for f in forecasts if (f[0].day if source == "dominica" else f[0].group) != g]
        print(f"    {g}: {score(kept, same(PRIMARY))[5]:+.2f} / {score(kept, same(0))[5]:+.2f}")

    grid = [i / 20 for i in range(2, 101)]
    for name, rule in (("same label", same), ("any voice", loose)):
        gains = [(t, score(forecasts, rule(t))[5]) for t in grid]
        lost = next((t for t, g in gains if g <= launch[5] / 2), None)
        print(f"  sweep, {name}: half lost at {lost} s. " +
              " ".join(f"{t:g}:{g:+.1f}" for t, g in gains if t in (.1, .3, .6, 1, 1.5, 2, 3, 4, 5)))

    cut = planted(calls, chosen)
    cut_tracks = Tracks(cut, lambda c: c.voice)
    by_row = {}
    for c in cut:
        by_row.setdefault(c.row, c)
    cut_forecasts = [(by_row[c.row], k, [by_row[p.row] for p in ps]) for c, k, ps in forecasts]
    literal = sum(any(g >= .100 for g in c.prefix[7:k - 1]) for c, k, _ in forecasts)
    print(f"  planted cuts at the 100 ms gap, as planned: {literal}/{len(forecasts)} forecasts remain")
    show("cut one gap later, before joining", score(cut_forecasts, lambda c, k: cut_tracks.remaining(c, k, 0)))
    show("cut one gap later, 600 ms", score(cut_forecasts, lambda c, k: cut_tracks.remaining(c, k, PRIMARY)))

    slots = Counter(p for _, _, ps in forecasts for p in ps)
    kept_share = {}
    for drop in chosen:
        fewer = match([c for c in chosen if c is not drop])
        kept_share[drop] = score(fewer, same(PRIMARY))[5] / score(fewer, same(0))[5]
    worst = min(kept_share, key=kept_share.get)
    print(f"  reused peers (post hoc): {len(slots)} calls fill {slots.total()} places. Without row "
          f"{worst.row} ({slots[worst]} places) the gain kept is {kept_share[worst]:.1%}. "
          f"Below 80% in {sum(v < .8 - EPS for v in kept_share.values())} of {len(chosen)} deletions")

    pauses = []
    for c, k, _ in forecasts:
        nxt = next(voice.later(c, c.clicks[k]), None)
        if nxt:
            pauses.append(nxt.clicks[0] - c.clicks[-1])
    pauses.sort()
    print(f"  unmarked time after forecast calls, same label: n={len(pauses)} min={pauses[0]:.3f} "
          f"median={pauses[len(pauses)//2]:.3f} under 0.6={sum(s < .6 for s in pauses)}")
    for name, rule in (("same label", same), ("any voice", loose)):
        for c, k, ps in forecasts:
            before, after = same(0)(c, k), rule(PRIMARY)(c, k)
            if before <= 2 < after:
                print(f"  flipped, {name}: row {c.row} at click {k + 1}, {before} then {after} remaining, matched={bool(ps)}")
    if details:
        for c, k, ps in forecasts:
            print("  row", c.row, "click", k + 1, "remaining", same(0)(c, k), same(PRIMARY)(c, k),
                  loose(PRIMARY)(c, k), voice.window(c, k), "peers", [p.row for p in ps])
    return launch[5], primary[5], harsh[5], literal == len(forecasts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("birth", type=Path)
    parser.add_argument("--details", action="store_true")
    a = parser.parse_args()
    gains = [analyse(s, p, a.details) for s, p in (("dominica", a.dominica), ("birth", a.birth))]
    if any(p <= l / 2 for l, p, *_ in gains):
        verdict = "FAILS"
    elif all(p >= .8 * l and h > l / 2 for l, p, h, _ in gains):
        verdict = "SURVIVES"
    else:
        verdict = "QUALIFIED"
    print("\nScore rule alone:", verdict)
    print("Plan verdict:", verdict if all(g[3] for g in gains) else "NO VERDICT (planted-cut check not met)")
