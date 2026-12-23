"""T02 #1413. Do predicted clashes lead to handoffs tied to the actual ending?"""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, combinations, product
import json
from pathlib import Path
from statistics import median, mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ongoing_rhythm as src  # #1209 pinned files, readers and competing credits

S = 20_000_000  # two units per 100 ns for half ticks in medians
H = 7 * S // 2
EARLY = set("sw106 sw114 sw119 sw061 sw078 sw085 sw090".split())
TRIM = {"sw140b_Coda_27", "sw143a_Coda_8"}


def stamp(t):
    return round(t * (S // 2)) * 2


def sources(root, other):
    (csv,) = src.check(
        root / "S01", ["inputs.sha256"], lambda p: p == "S01/sperm-whale-dialogues.csv"
    )
    (retag,) = src.check(
        root / "S19A", ["audience-identity.sha256"], lambda p: p.startswith("S19A/")
    )
    # #1390 timing labels. Retain the numbered roles, even when focal is unknown.
    files = [("S01", csv), ("S19A", retag)]
    if other:
        files.append(("S81A", root / "S81A/Shane_Annotations.xlsx"))
    data = {}
    lookup = []
    for name, file in files:
        groups = defaultdict(list)
        missing = set()
        for i, r in src.annotation_rows(file):
            rec, t = r["REC"], float(r["TsTo"])
            if name == "S01" and rec.startswith("sw061b"):
                lookup.append((t, rec[6:9]))
            if rec == "sw061b00":
                (key,) = {u for s, u in lookup if abs(t - s) <= 0.0001}
                rec += "-" + key
            gaps = tuple(
                float(r.get("ICI" + str(j)) or 0) for j in range(1, int(r["nClicks"]))
            )
            m = src.Mark(
                rec, i, str(int(r["Whale"])), t, t + float(r["Duration"]), gaps
            )
            groups[rec].append(m)
            if name != "S01" and r["Focal"] in ("", None):
                missing.add(m)
        data[name] = groups, {}, missing
    if other:
        files = src.check(
            root / "S04",
            ["inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"],
            lambda p: (
                Path(p).name.startswith(("sw140", "sw143"))
                and p.endswith((".xls", ".flac"))
            ),
        )
        groups, paths = src.sheets(files, True)
        assert len(paths) == 30
        data["S04"] = (
            groups,
            {k: stamp(src.sf.info(p).duration) for k, p in paths.items()},
            set(),
        )
    return data


def prepare(groups, ends, missing):
    allmarks = [m for g in groups.values() for m in g]
    weak = src.disputed(allmarks) | missing
    print(
        "inventory",
        len(groups),
        len(allmarks),
        "missing, weak, invalid",
        len(missing),
        len(weak),
        sum(not m.valid for m in allmarks),
    )
    sections = {}
    for rec, rows in sorted(groups.items()):
        g = sorted(rows, key=lambda m: m.start)
        t = [stamp(m.start) for m in g]
        clicks = [list(accumulate(map(stamp, m.gaps), initial=u)) for u, m in zip(t, g)]
        finish = [q[-1] for q in clicks]
        shared = [
            (i, j)
            for i, j in combinations(range(len(g)), 2)
            if t[j] <= finish[i] + S // 500
            and any(abs(a - b) <= S // 500 for a, b in product(clicks[i], clicks[j]))
        ]
        sections[rec] = (g, t, finish, ends.get(rec, max(finish)), weak, shared)
    return sections


def project(past, last):
    roles = Counter(w for t, w in past)
    if len(roles) != 2 or "?" in roles or min(roles.values()) < 2:
        return
    if len({u for u, w in past}) != len(past):
        return
    x = past[-1][1]
    (y,) = set(roles) - {x}
    due = []
    for role in (x, y):
        times = [u for u, w in past if w == role][-4:]
        gaps = [b - a for a, b in zip(times, times[1:])]
        due.append(times[-1] + (gaps[-1] if last else int(median(gaps))))
    return (x, y), due


def opportunities(sections, phase=0, low=0, high=S // 4, last=False):
    totals = Counter()
    out = []
    for rec, (g, t, finish, end, weak, shared) in sections.items():
        if rec in src.OMIT:
            totals["duplicate rows"] += len(g)
            continue
        seen = set()
        for tick in range(-((phase - t[0]) // S) * S + phase, end + 1, S):
            totals["ticks"] += 1
            lo, mid = bisect_left(t, tick - 15 * S), bisect_left(t, tick)
            projected = project([(t[i], g[i].role) for i in range(lo, mid)], last)
            if not projected:
                continue
            totals["histories"] += 1
            roles, due = projected
            if not tick + S // 4 <= min(due) < tick + 5 * S // 4:
                continue
            totals["due"] += 1
            if not low <= abs(due[0] - due[1]) <= high:
                continue
            if mid in seen:
                totals["repeated tick"] += 1
                continue
            seen.add(mid)
            totals["issued"] += 1
            if tick + H > end:
                totals["edge"] += 1
                continue
            hi = bisect_left(t, tick + H)
            if (
                any(not m.valid or m.role == "?" for m in g[lo:hi])
                or len(set(t[mid:hi])) < hi - mid
            ):
                totals["quality"] += 1
                continue
            if max(finish[lo:mid]) >= tick:
                totals["active"] += 1
                continue
            clean = not any(m in weak for m in g[lo:hi]) and not any(
                lo <= i and j < hi for i, j in shared
            )
            future = g[mid:hi][:2]
            status = "pair"
            if any(m.role not in roles for m in future):
                status = "other"
            elif len(future) < 2:
                status = "one" if future else "none"
            elif future[0].role == future[1].role:
                status = "repeat"
            totals[status] += 1
            tracks = []
            for w in roles:
                prev = [finish[j] - t[j] for j in range(lo, mid) if g[j].role == w]
                if status == "pair":
                    j = mid + int(g[mid].role != w)
                    tracks.append((t[j] - tick, finish[j] - t[j], prev))
            out.append(
                dict(
                    rec=rec,
                    t=tick,
                    roles=roles,
                    due=[u - tick for u in due],
                    lines=[m.line for m in future],
                    strict=clean,
                    status=status,
                    tracks=tracks,
                )
            )
    print("selection", dict(totals))
    return out


def classify(e, shift=0):
    """Shift the second prior label Y's observed new series only, keeping forecasts."""
    if e["status"] != "pair":
        return {}
    (x, dx, px), (y, dy, py) = e["tracks"]
    y += shift
    first = int(y < x)
    a, d, earlier = (y, dy, py) if first else (x, dx, px)
    b = max(x, y)
    due = e["due"][1 - first]

    def handoff(length):
        return (
            a + S // 20 <= due <= a + length
            and b >= due + S // 10
            and S // 20 <= b - a - length <= S
        )

    actual = handoff(d)
    replacements = [handoff(length) for length in earlier]
    return dict(
        first=first,
        gap=b - a - d,
        late=b - due,
        span=a + S // 20 <= due <= a + d,
        actual=actual,
        expected=Fraction(sum(replacements), len(earlier)),
        changed=any(val != actual for val in replacements),
        short=sum(
            r != actual and length < d for r, length in zip(replacements, earlier)
        ),
        long=sum(
            r != actual and length > d for r, length in zip(replacements, earlier)
        ),
    )


def re_pair(events):
    cells = defaultdict(list)
    for e in events:
        if e["status"] == "pair":
            cells[e["rec"], e["roles"]].append(e)
    expected = out = Fraction(0)
    movable = 0
    for g in cells.values():
        n = len(g)
        movable += n if n > 1 else 0
        # Each possible donor appears exactly once over all cyclic offsets.
        for e, f in product(g, repeat=2):
            x, dx, _ = e["tracks"][0]
            y, dy, _ = f["tracks"][1]
            y += e["due"][1] - f["due"][1]
            expected += Fraction(int(x <= y < x + dx or y < x < y + dy), n)
            out += Fraction(int(not 0 <= y < H), n)
    return movable, float(expected), float(out)


def evaluate(label, events, shift=0, detail=False):
    by = defaultdict(list)
    for e in events:
        by[e["rec"][:5]].append(e)
    if not by:
        print(label, "empty")
        return
    total = Counter()
    values = []
    for day, rows in sorted(by.items()):
        z = [r for e in rows if (r := classify(e, shift))]
        actual = sum(q["actual"] for q in z)
        expected = sum((q["expected"] for q in z), Fraction(0))
        changed = sum(q["changed"] for q in z)
        count = Counter(
            n=len(rows),
            pairs=len(z),
            overlap=sum(q["gap"] < 0 for q in z),
            span=sum(q["span"] for q in z),
            observed=actual,
            expected=expected,
            changed=changed,
            dates=int(changed > 0),
            short=sum(q["short"] for q in z),
            long=sum(q["long"] for q in z),
        )
        total.update(count)
        values.append((Fraction(actual, len(rows)), expected / len(rows)))
        if detail:
            print(
                label,
                day,
                len(rows),
                len(z),
                count["overlap"],
                count["span"],
                actual,
                float(expected),
                changed,
                "rotate",
                *re_pair(rows),
            )
    near, usual = map(mean, zip(*values))
    gains = [a - b for a, b in values]
    n = len(gains)
    # Zero days enter the mean but cancel in the sign enumeration.
    nonzero = [g for g in gains if g]
    count = sum(
        sum(x * y for x, y in zip(nonzero, s)) >= sum(nonzero)
        for s in product((-1, 1), repeat=len(nonzero))
    )
    lo = [(sum(gains) - g) / (n - 1) for g in gains] if n > 1 else [0]
    print(
        label,
        n,
        dict(total),
        "equal",
        *[round(float(x), 7) for x in (near, usual, near - usual, min(lo), max(lo))],
        "flips",
        count,
        2 ** len(nonzero),
    )
    if detail:
        print(
            label,
            "rotate movable, expected overlap, expected outside",
            *re_pair(events),
        )


def coverage(d):
    clips = src.check(
        d / "S07",
        ["lead-runs/clips.sha256", "lead-runs/more.sha256"],
        lambda p: p.startswith("S07/"),
    )
    remote = src.check(
        d / "Remote", ["paired-opening.sha256"], lambda p: p.startswith("Remote/")
    )
    groups, paths = src.sheets(remote, False)
    print(
        "unlabelled S07",
        len(clips),
        "longest",
        max(src.sf.info(p).duration for p in clips),
        "S62R",
        len(paths),
        sum(map(len, groups.values())),
    )


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--other", action="store_true")
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--coverage", action="store_true")
    args = parser.parse_args()
    for name, args0 in sources(args.data, args.other).items():
        if name != "S19A" and not args.other:
            continue
        print("input", name)
        sections = prepare(*args0)
        events = opportunities(sections)
        evaluate(name, events, detail=True)
        if name == "S04":
            evaluate("trim", [e for e in events if e["rec"] not in TRIM])
        if name != "S19A":
            continue
        if args.audit:
            with args.audit.open("x") as stream:
                for e in events:
                    print(json.dumps(e), file=stream)
        for flag, sign in [("early", True), ("late", False)]:
            evaluate(flag, [e for e in events if (e["rec"][:5] in EARLY) == sign])
        evaluate("strict", [e for e in events if e["strict"]])
        first = {}
        taken = set()
        distinct = []
        for e in events:
            first.setdefault(e["rec"][:5], e["rec"][:6])
            if not any(i in taken for i in e["lines"]):
                distinct.append(e)
                taken.update(e["lines"])
        evaluate("one-tag", [e for e in events if e["rec"][:6] == first[e["rec"][:5]]])
        evaluate("disjoint", distinct)
        for k in (-1, 1):
            evaluate(f"Y{k * 50:+}ms", events, k * S // 20)
        for key, options in [
            ("100ms", dict(high=S // 10)),
            ("500ms", dict(high=S // 2)),
            ("grid", dict(phase=S // 2)),
            ("last", dict(last=True)),
            ("apart", dict(low=S // 2, high=S)),
        ]:
            print("variant", key)
            evaluate(key, opportunities(sections, **options))
    if args.coverage:
        coverage(args.data)


if __name__ == "__main__":
    main()
