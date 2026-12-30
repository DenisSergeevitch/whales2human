"""A second count of the two tables of the tags in plan.md. Written from the words of the plan in plain loops, it shares nothing with tags.py.

python3 second_tags.py CODAS.csv CLICKS.txt       codas of S19A, clicks of S429C. Counts only"""
import bisect, collections, csv, math, sys
if "--help" in sys.argv or len(sys.argv) != 3: print(__doc__); raise SystemExit

codas, clicks = collections.defaultdict(list), collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    if r["Focal"] != "": codas[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), float(r["Focal"]) == 1))
with open(sys.argv[2]) as f:
    next(f)
    for line in f:
        _, t, tag, _ = line.split()[:4]; tag = tag.strip('"')
        if tag[:4] in ("sw14", "sw15", "sw16") and tag != "sw16_134a": clicks["sw" + tag[5:].replace("134ad", "134a")].append(float(t))     # 134a is a whale off Norway, 134ad the one off Dominica


def steady(t, end):
    """The whole seconds from which on 15 s hold six or more regular intervals."""
    return [s for s in range(int(end) - 14) if hunting(t[bisect.bisect_left(t, s):bisect.bisect_left(t, s + 15)])]


def hunting(here):
    kept = [x for i, x in enumerate(here) if i == 0 or x - here[i - 1] > .12]; gaps = [b - a for a, b in zip(kept, kept[1:])]; good = 0
    for i, g in enumerate(gaps if len(gaps) >= 6 else ()):
        around = sorted(gaps[max(0, i - 5):i + 6]); n = len(around); m = (around[(n - 1) // 2] + around[n // 2]) / 2; good += .4 < m < 2 and abs(g / m - 1) < .25
    return good >= 6


def bouts(rows):
    out = []
    for a, z in sorted(rows):
        if out and a - out[-1][1] < 60: out[-1][1] = max(z, out[-1][1])
        else: out.append([a, z])
    return out


def forecasts(rows):
    made, back = [], []
    for a, z in sorted(rows, key=lambda r: r[1]):
        if not any(a - y < 30 for _, y in made): made.append((a, z))
    for a, z in sorted(rows, key=lambda r: -r[0]):
        if not any(x - z < 30 for x, _ in back): back.append((a, z))
    return made, back


def answer(tag, a, z, forth):
    """None if it does not come out of silence, else whether a hunt is beside it. Silence is judged with what is known 3 s after the call: the clicks before that moment, without those in codas that are over.
    With time running backwards: the clicks from 3 s before the call on, without those in codas that began in it or later."""
    a, z = round(a, 3), round(z, 3)
    if a < 45 or z + 45 > int(end[tag]): return None
    on, (at, all_) = hunts[tag], heard[tag]; first = lambda x: next(iter(on[bisect.bisect_left(on, x):][:1]), 1e9)                # the first steady second from x on
    here = all_[bisect.bisect_left(at, z - 60 if forth else a - 3):bisect.bisect_left(at, z + 3 if forth else a + 60)]
    known = [(t, over is not None) for t, over, begun in here if over is None or (over > z if forth else begun < a)]; odd = [t for t, in_coda in known if in_coda]; near = [t for t, _ in known]
    if any(not any(.12 < abs(s - t) <= .4 for s in near) for t in near if (z <= t < z + 3 if forth else a - 3 <= t < a)): return None                  # a slow click
    x, y = (a - 45, z - 12) if forth else (a - 3, z + 30)                                                                        # no window that begins between these is steady
    if odd:
        for s in range(math.ceil(x), math.floor(y) + 1):
            if (s + 15 > min(odd) if forth else s <= max(odd)) and hunting([t for t in near if s <= t < s + 15]): return None
        x, y = (x, min(y, min(odd) - 15)) if forth else (max(x, math.floor(max(odd)) + 1), y)
    if first(x) <= y: return None
    return first(z + 3) <= z + 30 if forth else first(a - 45) + 15 <= a - 3


hunts, heard, end, own, other = {}, {}, {}, {}, {}
for tag, rows in codas.items():
    t = sorted(clicks[tag]); t = [x if x < 6432 else x - 11.23 for x in t if x < 6432 or x > 6443.23] if tag == "sw091a" else t
    inside = [[(a, z) for a, z, _ in rows if a - .05 <= x <= z + .05] for x in t]; heard[tag] = t, [(x, min((z for _, z in k), default=None), max((a for a, _ in k), default=None)) for x, k in zip(t, inside)]
    free = [x for x, k in zip(t, inside) if not k]; end[tag] = max(free[-1], *(z for _, z, _ in rows)); hunts[tag] = steady(free, end[tag])
    own[tag], other[tag] = ([(a, z) for a, z, o in rows if o == who] for who in (True, False))


def show(name, forth, back):
    said = []
    for calls, way in ((forth, True), (back, False)):
        n = yes = usual = 0
        for tag, a, z in calls:
            if (true := answer(tag, a, z, way)) is None: continue
            far = [x for d in range(-600, 601) if abs(d) >= 60 and (x := answer(tag, a + d, z + d, way)) is not None]; n += 1; yes += true; usual += sum(far) / len(far) if far else true
        said.append(f"{yes:3d} of {n:3d}, usual {usual:4.1f}")
    print(f"{name:52s}{' | '.join(said)}", flush=True)


def lonely(calls, them, before, after): return [(g, a, z) for g, a, z in calls if not any(x < z + after and y > a - before for x, y in them[g])]


print(len(own), "tags. A hunt begins within 30 s after | a hunt had ended within 30 s before")
mine, theirs = ([(g, a, z) for g in who for a, z in bouts(who[g])] for who in (own, other))
show("1. calls of the wearer", mine, mine); show("   no coda of another whale within a minute", *[lonely(mine, other, 60, 60)] * 2); show("   calls of other whales", theirs, theirs); show("   no coda of the wearer within a minute", *[lonely(theirs, own, 60, 60)] * 2)
(mine, mine2), (theirs, theirs2) = ([[(g, a, z) for g in who for a, z in forecasts(who[g])[k]] for k in (0, 1)] for who in (own, other))
show("2. codas of the wearer with a forecast", mine, mine2); show("   no coda of another whale in the minute before", lonely(mine, other, 60, 3), lonely(mine2, other, 3, 60)); show("   codas of other whales with a forecast", theirs, theirs2); show("   no coda of the wearer in the minute before", lonely(theirs, own, 60, 3), lonely(theirs2, own, 3, 60))
