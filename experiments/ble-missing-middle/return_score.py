"""T-3326 field audit. Rebuild the selections, compare both stations and remeasure the sound."""

import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import return_wave as wave
from returns import (
    RELAX,
    alternatives,
    load_rays,
    match,
    pace,
    ratio,
    score,
    surface,
    trials,
)


def recording(folder, name, serial):
    pins = {}
    for file in ("audio.sha256", "echo.sha256"):
        for line in (HERE / file).read_text().splitlines():
            sha, flac = line.split()
            pins[flac] = sha
    flac = f"AMAR{serial}.{name}.flac"
    return wave.sound(folder / flac, pins[flac])


def disjoint(pairs):
    used = set()
    for pair in pairs:
        marks = {(z.files[i // 2], i // 2, t) for z in pair for i, times in enumerate(z.times()) for t in times}
        if len(marks) == 24 and not used & marks:
            used.update(marks)
            yield pair


def tally(pairs, test):
    return "/".join(str(sum(int(test(p[i])) for p in pairs)) for i in (0, 1))


def tempo(pairs, tol=16, v=15):
    def w(z):
        return pace(z.a, z.b, tol, v)

    def r(z):
        return pace(z.c, z.d, tol, v)

    return f"{tally(pairs, w)} {tally(pairs, r)} {tally(pairs, lambda z: w(z) and r(z))}"


def by_date(pairs):
    days = sorted({e.day for e, d in pairs})
    gains = [[], []]
    for day in days:
        s = [(e, d) for e, d in pairs if e.day == day]
        print(day, len(s), len({e.files for e, _ in s}), tempo(s))
        for i in range(2):
            a, b = map(int, tempo(s).split()[i].split("/"))
            gains[i].append(100 * (b - a) / len(s))
    for recorder, x in zip((384, 705), gains):
        deleted = [mean(x[:j] + x[j + 1 :]) for j in range(len(x))] if len(x) > 1 else [float("nan")]
        print(f"{recorder} equal dates, leave-one range {mean(x):.2f} {min(deleted):.2f} {max(deleted):.2f}")


def spacing(pairs, tol=16):
    return " ".join(tally(pairs, lambda z, k=k: surface(z, tol, k)) for k in (1.1, 1.3, 1.5, 2))


def unsteady(z, distance):
    a, b = z.gaps()
    return abs(a - b) > 2 * distance * 16000 / 1400 + 64


def panel(folder, pilot, flagged):
    data, flow = trials(folder, pilot, flagged, (868, 868) if flagged else (868, 900))
    print("pilot" if pilot else "other", "flagged" if flagged else "geometry", dict(flow))
    out = []
    for complete in (False, True):
        group = [z for z in data if not complete or (None not in z.b and None not in z.d)]
        p = list(match(group, 10))
        out.append(p)
        print(
            "flanks" if complete else "centres",
            "eligible",
            dict(sorted(Counter(z.kind for z in group).items())),
            "matched",
            len(p),
            "files",
            len({e.files for e, d in p}),
            "days",
            len({e.day for e, d in p}),
            "pace" if complete else "ratio",
            tempo(p) if complete else spacing(p),
        )
    return out


def challenge(folder, middle, full):
    views = [load_rays(folder, name, {e.files[j] for e, d in middle + full}) for j, name in enumerate(score.IDS)]
    for name, pairs in (("centres", middle), ("flanks", full)):
        for rule in RELAX:
            counts = Counter()
            for e, d in pairs:
                for z in (e, d):
                    ok, either = [], []
                    for j, (a, b) in enumerate(((z.a, z.b), (z.c, z.d))):
                        rays = views[j][z.files[j]]
                        ok.append(alternatives(rays, a, b, rule))
                        if z.kind == "D":
                            either.append(ok[-1] or alternatives(rays, b, a, rule))
                    for key, v in ((z.kind, ok), ("D either", either)):
                        if v:
                            for i, x in enumerate((*v, all(v))):
                                counts[key, i] += x
            print(
                name,
                rule,
                "alternate E, D, D either (384/705/both)",
                *("/".join(str(counts[key, i]) for i in range(3)) for key in ("E", "D", "D either")),
            )


def checks(middle, full):
    print("date n files    rejections E/D on 384, 705, both")
    by_date(full)
    print("non-increasing series E/D", tally(full, lambda z: any(not a[0] < a[1] < a[2] for a in z.times())))
    for tol in (8, 16, 32, 64):
        print(
            f"{tol / 16:g} ms per pick, pace",
            tempo(full, tol),
            "centres ratios 1.1 1.3 1.5 2",
            spacing(middle, tol),
            "flips D",
            sum(d.gaps()[1] < -2 * tol for e, d in middle),
        )
    print(
        "30 m/s",
        tempo(full, v=30),
        "span only 384",
        tally(full, lambda z: ratio(z.a[2] - z.a[0], z.b[2] - z.b[0], 16, 1415 / 1385)),
    )
    subset = list(disjoint(full))
    print("no mark reuse", len(subset), tempo(subset))
    for name, p in (("centres", middle), ("flanks", full)):
        print(name, "gap change beyond 89/280 m", *(tally(p, lambda z, b=b: unsteady(z, b)) for b in (89, 280)))
        other = [(e, d) for e, d in p if not unsteady(d, 280) and not unsteady(e, 280)]
        print(name, "both plausible at 280 m", len(other), tempo(other) if name == "flanks" else spacing(other))
        extra = [(e, d) for e, d in p if d.extra == 4]
        print(name, "four extra returns in D", len(extra), tempo(extra) if name == "flanks" else spacing(extra))
    for i, (e, d) in enumerate(full, 1):
        for z in (e, d):
            if pace(z.a, z.b) != (z.kind == "D") or pace(z.c, z.d) != (z.kind == "D"):
                print(
                    "pace exception",
                    i,
                    z.kind,
                    z.files,
                    "gaps in samples",
                    [b - a for a, b in zip(z.a, z.b)],
                    [d - c for c, d in zip(z.c, z.d)],
                )


def raw(z, signals, full):
    out = []
    for i, times in enumerate(z.times()):
        measured = wave.raw_times(signals[i // 2], times if full else times[1:2])
        out.append(measured if full or measured is None else (None, measured[0], None))
    return z._replace(a=out[0], b=out[1], c=out[2], d=out[3])


def at_station(views, j):
    supported = [all(t is not None for t in s.times()[j : j + 2]) for p, x in views for s in x]
    usable = [(p, x) for i, (p, x) in enumerate(views) if all(supported[2 * i : 2 * i + 2])]

    def metric(z, e=16):
        return pace(*z.times()[j : j + 2], e)

    print(
        "raw pace",
        384 if j == 0 else 705,
        "support E/D",
        sum(supported[::2]),
        sum(supported[1::2]),
        "common",
        len(usable),
        "table",
        tally([p for p, x in usable], metric),
        "raw 1/2ms",
        tally([x for p, x in usable], metric),
        tally([x for p, x in usable], lambda z: metric(z, 32)),
    )


def diagnostic(scores):
    def ranks(pairs, key):
        d = [key(e) - key(d) for e, d in pairs]
        return "/".join(
            str(sum(int(t) for t in mask)) for mask in ([x > 0 for x in d], [x == 0 for x in d], [x < 0 for x in d])
        )

    def attenuation(s):
        return round(s[2] - s[3], 3)

    print(
        "one channel, E/D by >=6 repeats, +50, +100 and >=6 dB",
        *(tally(scores, lambda x, i=i: x[i] >= 6) for i in (4, 5, 6)),
        tally(scores, lambda x: attenuation(x) >= 6),
    )
    print(
        "E wins/ties/losses: repeats, attenuation, fainter second",
        *(ranks(scores, key) for key in (lambda s: s[4], attenuation, lambda s: -s[3])),
    )
    for label, key in (("attenuation", attenuation), ("level", lambda s: s[3])):
        p = [(e, d) for e, d in scores if round(abs(key(e) - key(d)), 3) <= 3]
        print("within 3 dB", label, len(p), tally(p, lambda x: x[4] >= 6), ranks(p, lambda x: x[4]))


def replay(flac, pairs, complete, writer):
    scores, measured, matched, views, support = [], [], [], [], Counter()
    for i, p in enumerate(pairs, 1):
        signals = [recording(flac, f, s) for f, s in zip(p[0].files, (384, 705))]
        observed = [raw(z, signals, complete) for z in p]
        views.append((p, observed))
        values = [("",) * 7] * 2 if complete else [wave.recurrence(signals[0], z.a[1], z.b[1]) for z in p]
        if not complete:
            scores.append(values)
        for z, x, value in zip(p, observed, values):
            support[z.kind] += None not in x.times()
            writer.writerow(
                [
                    "flanks" if complete else "centres",
                    i,
                    z.kind,
                    z.day,
                    *z.files,
                    z.extra,
                    *(t for a in z.times() for t in a),
                    *(t for a in x.times() for t in (a or ("",) * 3)),
                    *value,
                ]
            )
        if all(None not in x.times() for x in observed):
            measured.append(observed)
            matched.append(p)
    if complete:
        at_station(views, 0)
        at_station(views, 2)
    print(
        "raw",
        "flanks" if complete else "centres",
        dict(support),
        "common",
        len(measured),
        "table",
        tempo(matched) if complete else spacing(matched),
        "1 ms",
        tempo(measured) if complete else spacing(measured),
        "2 ms",
        tempo(measured, 32) if complete else spacing(measured, 32),
    )
    if complete:
        by_date(measured)
    else:
        diagnostic(scores)


def main(folder, flac, output):
    print("All pairs of counts are E/D. Tempo columns 384 705 both. Ratio columns 1.1 1.3 1.5 2.")
    with output.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "set",
                "pair",
                "reference",
                "day",
                "file384",
                "file705",
                "returns_D",
                *(f"{source}_{track}_{t}" for source in ("table", "raw") for track in "abcd" for t in range(3)),
                "first",
                "second",
                "dB1",
                "dB2",
                "repeats",
                "plus50",
                "plus100",
            ]
        )
        for pilot in (True, False):
            panel(folder, pilot, True)
            middle, full = panel(folder, pilot, False)
            checks(middle, full)
            if not pilot:
                challenge(folder, middle, full)
            replay(flac, middle, False, writer)
            replay(flac, full, True, writer)


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
