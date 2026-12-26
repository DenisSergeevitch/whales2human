"""Who wore each tag, and when did its record begin? A second program.

Written from the words of plan.md alone, without sight of the first program or its output.

    python -I second.py PHOTOGRAPHS DIVES DEPLOYMENTS S19A

Two cameras. One reads LAG seconds behind the other, so a photograph it stamps t was taken when the
other camera read t + LAG. Every clock here is on the camera that reads ahead. As the table does not
name the camera, a photograph stamped t was taken at t or at t + LAG on that clock. If all tail
photographs fit on one camera, the other camera fits as well, LAG away. Then the whale's photographs at
the surface decide: the clock that puts fewer of them inside a dive.
"""
import collections
import csv
import sys

import openpyxl

LAG = {(2015, 61): 149, (2015, 78): 155, (2015, 85): 155}
DAYS = {(2014, d) for d in (106, 114, 119)} | {(2016, 133), (2016, 134)} | {
    (2015, d) for d in (61, 78, 85, 90, 91, 97, 100)}
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF", "NNF FCF", "NNFFCF", "F/D"}
NEW = ("sw15_061a", "sw15_061c", "sw15_090c")
NEAR, SAME_DIVE, LIMIT = 5, 20, 3        # the rule: seconds, seconds, score
BOUT, INSIDE, DEEP = 60, 60, 100         # check A: seconds, seconds, metres
SAME_CLOCK = 10                          # clocks of one whale this close are one clock
EARLY, LATE = 4 * 3600, 17.5 * 3600      # a record begins between these

Tag = collections.namedtuple("Tag", "name day dives on off")
Fit = collections.namedtuple("Fit", "score hits seen met whale clock")


def day_of(tag):
    return 2000 + int(tag[2:4]), int(tag[5:8])


def hms(s):
    s = round(s)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}"


def read(photographs, dives, deployments, s19a):
    rows = openpyxl.load_workbook(photographs, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True)
    head = next(rows)
    photos = collections.defaultdict(lambda: collections.defaultdict(list))   # day, whale: (second, is a dive)
    for r in rows:
        r = dict(zip(head, r))
        t, whale = r["DateTime"], r["IDN"]
        if whale not in (None, 0, "0"):
            code = str(r["Part"] or "").strip().upper()
            photos[t.year, t.timetuple().tm_yday][str(whale)].append(
                (t.hour * 3600 + t.minute * 60 + t.second, code in DIVE))
    table = collections.defaultdict(list)
    for r in csv.DictReader(open(dives)):
        table[r["tag"]].append((float(r["start_s"]), float(r["end_s"]), float(r["max_depth_m"])))
    tags = [Tag(r["tag"], day_of(r["tag"]), tuple(table[r["tag"]]), float(r["on_whale_s"]), float(r["off_whale_s"]))
            for r in csv.DictReader(open(deployments)) if day_of(r["tag"]) in DAYS]
    votes = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(s19a)):
        if float(r["Focal"] or 0):
            votes[r["Tag"][2:]][str(int(float(r["IDN"])))] += 1
    return photos, tags, {t: v.most_common(1)[0][0] for t, v in votes.items()}


def groups(times, gap):
    out = []
    for t in sorted(times):
        if out and t - out[-1][-1] <= gap:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def tails(photos_of_day):
    """Second of the first photograph of each photographed dive, by whale."""
    return {w: [g[0] for g in groups([t for t, dive in p if dive], SAME_DIVE)] for w, p in photos_of_day.items()}


def score(times, clock, tag, starts, shifts):
    """Photographed dives that begin with a dive of the tag, less those that do not."""
    seen, offsets, met = 0, [], set()
    for t in times:
        at = [t + s - clock for s in shifts if tag.on <= t + s - clock <= tag.off]
        if at:
            seen += 1
            _, start, off = min((abs(x - q), q, x - q) for x in at for q in starts)
            if abs(off) <= NEAR:
                offsets.append(off)
                met.add(start)
    return seen, offsets, met


def fits(tag, dives_seen, shifts, depth=0):
    """Every whale at every clock at which some tail photograph meets the start of a dive, best first."""
    starts = [a for a, _, m in tag.dives if m >= depth]
    clocks = {t + s - q for times in dives_seen.values() for t in times for s in shifts for q in starts}
    out = []
    for clock in sorted(c for c in clocks if EARLY <= c <= LATE):
        for whale, times in dives_seen.items():
            seen, off, met = score(times, clock, tag, starts, shifts)
            if off:
                fine = clock + sorted(off)[len(off) // 2]
                out.append((2 * len(off) - seen, len(off), -sum(map(abs, off)), whale, fine, seen, len(met)))
    out.sort(key=lambda r: (-r[0], -r[1], -r[2], r[4], r[3]))
    return [Fit(r[0], r[1], r[5], r[6], r[3], r[4]) for r in out]


def inside(t, clock, tag, margin):
    return any(m >= DEEP and a + margin < t - clock < b - margin for a, b, m in tag.dives)


def surface(tag, photos_of_whale, clock, shifts):
    """Photographs without a dive code while the tag was on, by any camera."""
    return [t for t, dive in photos_of_whale if not dive and any(tag.on <= t + s - clock <= tag.off for s in shifts)]


def choose(tag, found, photos_of_day, shifts):
    """Best fit, its twin on the other camera, best score of any other whale or clock."""
    best, twins, rest = found[0], [], []
    for f in found[1:]:
        apart = abs(f.clock - best.clock)
        if f.whale == best.whale and apart <= SAME_CLOCK:
            continue
        lag = len(shifts) > 1 and abs(apart - shifts[1]) <= SAME_CLOCK
        (twins if lag and f.whale == best.whale and f.score == best.score else rest).append(f)
    twin = twins[0] if twins else None
    if twin:                             # the camera on which fewer surface photographs fall in a dive
        def wrong(f):
            return sum(all(inside(t + s, f.clock, tag, 0) for s in shifts)
                       for t in surface(tag, photos_of_day[f.whale], f.clock, shifts))
        a, b = wrong(best), wrong(twin)
        if b < a:
            best, twin, a, b = twin, best, b, a
        twin = (twin.clock, a, b)
    return best, twin, max((f.score for f in rest), default=0), rest[0] if rest else None


def bouts(tag, photos_of_whale, clock, shifts):
    """Check A: bouts at the surface, and how many of them speak against the whale."""
    all_, against = 0, 0
    for g in groups(surface(tag, photos_of_whale, clock, shifts), BOUT):
        all_ += 1
        against += all(2 * sum(inside(t + s, clock, tag, INSIDE) for t in g) > len(g) for s in shifts)
    return all_, against


def share(pairs):
    n, bad = (sum(x) for x in zip(*pairs)) if pairs else (0, 0)
    return f"{bad} of {n}" + (f" ({100 * bad / n:.0f}%)" if n else "")


def names(title, photos, tags, wearer, two_cameras):
    print(title)
    print("tag        S19A  whale  fits  dives met  second 0  other  verdict")
    named, right = {}, 0
    for tag in tags:
        lag = LAG.get(tag.day) if two_cameras else None
        shifts = (0, lag) if lag else (0,)
        found = fits(tag, tails(photos[tag.day]), shifts)
        best, twin, other, rival = choose(tag, found, photos[tag.day], shifts)
        known = wearer.get(tag.name[5:], "-")
        ok = best.score >= LIMIT and best.score > other
        if ok:
            named[tag] = best, shifts
            right += best.whale == known
        note = f"; next {rival.whale} {rival.hits} of {rival.seen} at {hms(rival.clock)}" if rival else ""
        if lag:
            starts = [a for a, _, _ in tag.dives]
            by = [sum(any(abs(t + s - best.clock - q) <= NEAR for q in starts)
                      for t in tails(photos[tag.day])[best.whale]) for s in shifts]
            note += f"; tails by the camera ahead {by[0]}, behind {by[1]}"
        if twin:
            note += (f"; as good at {hms(twin[0])}, where {twin[2]} surface photographs fall in a dive, here {twin[1]}"
                     + (": clock not settled" if twin[1] == twin[2] else ""))
        print(f"{tag.name}  {known:>4}  {best.whale:>5}  {best.hits} of {best.seen}  {best.met:>6}   {hms(best.clock):>10}"
              f"  {other:>4}   {'named' if ok else 'open'}{note}")
    known = [t for t in named if t.name[5:] in wearer]
    print(f"Named with a wearer in S19A: {len(known)}, of which as in S19A: {right}\n")
    return named, known


def main(paths):
    photos, tags, wearer = read(*paths)
    names("1. The rule by its words alone, every photograph on one clock", photos, tags, wearer, False)
    named, known = names("2. The rule where a photograph may come from either camera", photos, tags, wearer, True)

    print("3. Check A, at the surface: bouts, and those that speak against the name")
    moves = [sign * 600 * k for k in range(1, 13) for sign in (-1, 1)]
    total = collections.defaultdict(list)
    for tag, (best, shifts) in named.items():
        group = "known" if tag in known else tag.name
        day = photos[tag.day]
        own = bouts(tag, day[best.whale], best.clock, shifts)
        moved = [bouts(tag, day[best.whale], best.clock + m, shifts) for m in moves]
        others = [bouts(tag, day[w], best.clock, shifts) for w in day if w != best.whale]
        for key, value in (("own", [own]), ("moved", moved), ("others", others)):
            total[group, key] += value
        print(f"{tag.name}  {best.whale}  {own[1]} of {own[0]}   clock moved {share(moved)}   other whales {share(others)}")
    for group, title in [("known", f"The {len(known)} known tags")] + [(t, t) for t in NEW]:
        if (group, "own") in total:
            print(f"{title}: {share(total[group, 'own'])}   clock moved {share(total[group, 'moved'])}"
                  f"   other whales {share(total[group, 'others'])}")
    three = [x for t in NEW for x in total[t, "own"]]
    print(f"The three new names together: {share(three)}")


if __name__ == "__main__":
    main(sys.argv[1:])
