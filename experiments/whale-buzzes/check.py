"""Counts the table, the readers and the two neighbours of ../../tools/whale-buzzes.md again: python3 check.py

From buzzes.csv, readers.csv and controls.csv, and for the hours of the neighbours from ../whale-minutes. What a buzz loses when it is fainter is counted elsewhere, the page has the link"""

import collections
import csv
import datetime as dt
import gzip
import math
import pathlib
import random

HERE = pathlib.Path(__file__).resolve().parent
LOTS = {"gulf": "Gulf of Maine", "south": "South, with a neighbour", "rest": "All others", "faint": "Blake Escarpment, faint whales"}


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def sounds(rows):
    """Which sound each row is: one can stand in two beams or more"""
    up = {r["buzz"]: r["buzz"] for r in buzzes}

    def root(x):
        while up[x] != x:
            x = up[x]
        return x
    for r in buzzes:
        for q in r["same_sound"].split():
            up[root(q)] = root(r["buzz"])
    return {root(r["buzz"]) for r in rows}


def followed(recorder):
    """recording -> the whales in ../whale-minutes. None if this recorder is not there"""
    path = HERE.parent / "whale-minutes" / "whales" / f"{recorder}.csv.gz"
    if not path.exists():
        return None
    out = collections.defaultdict(list)
    with gzip.open(path, "rt") as f:
        for w in csv.DictReader(f):
            out[w["recording"]].append(w)
    return out


def number(r, whales):
    """The number of its whale in ../whale-minutes: of the one on that side, or if this is only an echo or a second track, of the one it belongs to"""
    if not r["whale"] or whales is None:
        return ""
    side, second = float(r["same_whale_as"] or r["whale"]), float(r["second_in_recording"])
    if r["recorder"] == "AE22023-705":  # two hydrophones have changed places there. Here that is put right, there not
        side = 90 - side
    k = [w for w in whales[r["buzz"].split("_")[1]] if abs((float(w["bearing"]) - side + 180) % 360 - 180) < .15]
    if len(k) > 1:
        k = [w for w in k if float(w["first"]) - 30 <= second <= float(w["last"]) + 30]
    return k[0]["whale"] if len(k) == 1 else ""


buzzes, answers = table("buzzes.csv"), table("readers.csv")
both = lambda r: r["reader_one"] + r["reader_two"] == "BB"
yes = [r for r in buzzes if r["both_say_buzz"] == "yes"]
assert all(both(r) == (r["both_say_buzz"] == "yes") for r in buzzes)
assert all((r["firm"] == "yes") == (both(r) and bool(r["whale"]) and r["usual_clicks_stop"] == "yes") for r in buzzes)
day = lambda r: (r["recorder"], r["start_utc"][:10])
print(f"{len(buzzes)} rows in {len({r['recording'] for r in buzzes})} recordings of {len({r['recorder'] for r in buzzes})} recorders, {min(r['start_utc'] for r in buzzes)[:10]} to {max(r['start_utc'] for r in buzzes)[:10]}")
print(f"A buzz for both readers: {len(yes)} rows, {len(sounds(yes))} sounds, {len({r['start_utc'][:10] for r in yes})} dates, {len({r['recorder'] for r in yes})} recorders. Firm: {sum(r['firm'] == 'yes' for r in yes)}. "
      f"With a whale {sum(bool(r['whale']) for r in yes)}, with its distance and depth {sum(bool(r['whale_distance_m']) for r in yes)}, by its number in ../whale-minutes {sum(bool(r['whale_number']) for r in yes)}")
WHALES = {recorder: followed(recorder) for recorder in {r["recorder"] for r in buzzes}}
assert all(r["whale_number"] == number(r, WHALES[r["recorder"]]) for r in buzzes)
rest = [r for r in buzzes if not both(r)]
said = collections.Counter("".join(sorted(r["reader_one"] + r["reader_two"])) for r in rest)
print(f"The other {len(rest)} rows: none for both {said['NN']}, perhaps for one or both {said['PP'] + said['BP'] + said['NP']}, a buzz for one and none for the other {said['BN']}. "
      f"The same sound as one of the {len(sounds(yes))}, in another beam: {sum(bool(sounds([r]) & sounds(yes)) for r in rest)}")
print("Place: rows, a buzz for both, firm, dates with one for both")
places = collections.defaultdict(list)
for r in buzzes:
    places[r["place"]].append(r)
for name, k in sorted(places.items(), key=lambda p: -sum(map(both, p[1]))):
    print(f"   {name}: {len(k)}, {sum(map(both, k))}, {sum(r['firm'] == 'yes' for r in k)}, {len({r['start_utc'][:10] for r in k if both(r)})}")
EXAMPLE = [r for r in yes if "20190208T062618Z" in r["buzz"]]
(m, a), (n, b) = {(float(r["whale_distance_m"]), float(r["whale"])) for r in EXAMPLE}
print(f"The recording to hear: buzzes at {', '.join(r['second_in_recording'] for r in EXAMPLE)} s, of two whales {math.sqrt(m * m + n * n - 2 * m * n * math.cos(math.radians(a - b))):.0f} m apart")
FIRST, SECOND = "BLE2018-384", "BLE2019-705"  # side by side at Blake Escarpment in autumn 2019
NEAR, EDGE = 3, 5  # s
seconds = lambda stamp: (dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") - dt.datetime(2018, 1, 1)).total_seconds()
with gzip.open(HERE.parent / "two-landers" / "table.csv.gz", "rt") as f:  # how much later a click is on the clock of the first, from the usual clicks that both heard: it drifts by 2 s
    later = collections.defaultdict(list)
    for r in csv.DictReader(f):
        later[seconds(r["recording_384"].split(".")[1])].append(float(r["later_at_384"]))
LATER = {t: sorted(v)[len(v) // 2] for t, v in later.items()}


def real(recorder, stamp):
    """When a recording began on the clock of the second, s. If no whale was heard by both, the clock of the nearest recording"""
    t = seconds(stamp)
    return t - LATER[min(LATER, key=lambda q: abs(q - t))] if recorder == FIRST else t


def spans(recorder):
    """The recordings in which whales are followed, all of them were read. From ../whale-minutes"""
    with gzip.open(HERE.parent / "whale-minutes" / "recordings" / f"{recorder}.csv.gz", "rt") as f:
        return [(t, t + float(r["seconds"])) for r in csv.DictReader(f) if int(r["whales"]) for t in [real(recorder, r["recording"])]]


joint = [(max(a, c), min(b, d)) for a, b in spans(FIRST) for c, d in spans(SECOND) if min(b, d) > max(a, c)]
heard, taken = {FIRST: [], SECOND: []}, set()
for r in yes:
    if r["recorder"] in heard and not set(r["same_sound"].split()) & taken:
        taken.add(r["buzz"])
        t = real(r["recorder"], r["buzz"].split("_")[1]) + float(r["buzz"].split("_")[2])
        if any(a + EDGE <= t <= b - EDGE for a, b in joint):
            heard[r["recorder"]].append((t, r["start_utc"][:10]))
one, two = heard.values()


covered = lambda t: any(a + EDGE <= t <= b - EDGE for a, b in joint)
moved = [s * o for o in range(10, 61, 10) for s in (-1, 1)]


def matched(off=0):
    """The same sound in both lists, one to one, the nearest first"""
    out, used = [], set()
    for d, i, j in sorted((abs(t - q - off), i, j) for i, (t, _) in enumerate(one) for j, (q, _) in enumerate(two) if abs(t - q - off) < NEAR):
        if ("one", i) not in used and ("two", j) not in used:
            used |= {("one", i), ("two", j)}
            out.append((one[i], two[j]))
    return out


def pairs(off=0):
    """(s between them, date)"""
    return [(abs(a[0] - b[0] - off), a[1]) for a, b in matched(off)]


print(f"The clock of the first is {min(LATER.values()):.1f} to {max(LATER.values()):.1f} s ahead")
print(f"Side by side at Blake Escarpment: {sum(b - a for a, b in joint) / 3600:.1f} hours in {len(joint)} pieces in which both recorded and whales are followed at both, {sum(max(b - a - 2 * EDGE, 0) for a, b in joint) / 3600:.1f} without {EDGE} s at each end. "
      f"There the first has {len(one)} buzzes for both readers, the second {len(two)}. The same, one to one: {len(pairs())} within {NEAR} s, {sum(d < 2 for d, _ in pairs())} within 2, {sum(d < 1 for d, _ in pairs())} within 1, "
      f"by dates {dict(sorted(collections.Counter(day for _, day in pairs()).items()))}. With the clocks shifted by 10, 20, 30, 40, 50 or 60 s more, either way, {sum(len(pairs(o)) for o in moved)} in all 12 together, "
      f"and at {sum(covered(t - o) for o in moved for t, _ in one) / len(moved) / len(one):.0%} of the shifted times both still recorded: {sum(len(pairs(o)) for o in moved) / (sum(covered(t - o) for o in moved for t, _ in one) / len(one)):.1f} on average")
residual = [a - b for a, b in sorted((t, q) for (t, _), (q, _) in matched())]
mean = sum(residual) / len(residual)
print(f"The first has the beginning {mean:+.2f} s later on average, standard deviation {(sum((x - mean) ** 2 for x in residual) / (len(residual) - 1)) ** .5:.2f}, at most {max(map(abs, residual)):.1f}")
# The neighbour as a judge: of the entries of both lists, by what the readers say, for how many has the other list a row as well, whatever its readers say. A sound that both have counts in both
where, kind_of = {FIRST: [], SECOND: []}, {}
for r in buzzes:
    if r["recorder"] in where:
        one_sound = min(sounds([r]))
        kind_of[one_sound] = max(kind_of.get(one_sound, 0), 2 if both(r) else int(r["reader_one"] + r["reader_two"] != "NN"))
        t = real(r["recorder"], r["buzz"].split("_")[1]) + float(r["buzz"].split("_")[2])
        if any(a + EDGE <= t <= b - EDGE for a, b in joint):
            where[r["recorder"]].append((one_sound, t))
shifts = [s * o for o in range(10, 61, 5) for s in (-1, 1)]
for kind, name in ((2, "a buzz for both"), (1, "perhaps for one or both, or not of one mind"), (0, "none for both")):
    there, by_chance, judged = 0, 0, set()
    for a, b in ((FIRST, SECOND), (SECOND, FIRST)):
        for one_sound, t in where[a]:
            if kind_of[one_sound] == kind and one_sound not in judged:
                judged.add(one_sound)
                there += any(abs(t - q) < NEAR for _, q in where[b])
                tries = [any(abs(t - q - off) < NEAR for _, q in where[b]) for off in shifts if covered(t - off)]
                by_chance += sum(tries) / max(len(tries), 1)
    print(f"   {name}: {len(judged)} entries in the two lists, for {there} the other list has any row within {NEAR} s, by chance {by_chance:.1f}")
print("What the readers call a buzz, both of them")
found = collections.Counter()
for lot, name in LOTS.items():
    k = [r for r in answers if r["lot"] == lot]
    assert sorted(int(r["picture"]) for r in k) == list(range(1, len(k) + 1))
    part = lambda f: (lambda v: f"{sum(map(both, v))} of {len(v)}")([r for r in k if f(r)])
    print(f"   {name}: rows of the rule {part(lambda r: r['kind'] == 'found')}, beams beside the whales {part(lambda r: r['kind'] == 'aside')}, empty moments of loud whales {part(lambda r: r['kind'] == 'none')}, of faint whales "
          f"{part(lambda r: r['kind'] == 'faint')}, read before, both certain then {part(lambda r: r['both_said_buzz_before'] == 'yes')}, neither certain then {part(lambda r: r['both_said_buzz_before'] == 'no')}")
    found[lot] = sum(r["kind"] == "found" for r in k)
place = lambda r: (r["recorder"], r["recording"], r["bearing"], r["second"])
again = collections.defaultdict(list)
for r in answers:
    if r["kind"] == "again":
        again[r["both_said_buzz_before"], place(r)].append(both(r))
print(f"Read again in two lots, the same {len(again)} rows: of {sum(w == 'yes' for w, _ in again)} certain for both before {sum(all(v) for (w, _), v in again.items() if w == 'yes')} are so both times, {sum(any(v) and not all(v) for (w, _), v in again.items() if w == 'yes')} once. "
      f"The empty moments are {len({place(r) for r in answers if r['kind'] in ('none', 'faint')})} different ones, the beams beside the whales {len({place(r) for r in answers if r['kind'] == 'aside'})}")
in_table = collections.Counter(r["lot"] for r in buzzes)
assert in_table == found, (in_table, found)
key = lambda r, second: (r["lot"], r["recorder"], r["recording"] if "/" not in r["recording"] else r["buzz"].split("_")[1], round(float(second), 1))
said = collections.defaultdict(list)
for r in answers:
    if r["kind"] == "found":
        said[key(r, r["second"])].append(r["reader_one"] + r["reader_two"])
missing = 0
for r in buzzes:
    near = [w for d in (0, -.1, .1) for w in said.get((*key(r, 0)[:3], round(float(r["second_in_recording"]) + d, 1)), [])]
    missing += r["reader_one"] + r["reader_two"] not in near
print(f"Rows whose two answers are not those in readers.csv: {missing}")
assert not missing
# The other witnesses. None of them makes a row a buzz. Each has rows that it can not judge, and rows that served to set it up and do not count for it. Each is held against moments on the tracks of the same rows
rng, controls = random.Random(1), table("controls.csv")
row_of = {r["buzz"]: r for r in buzzes}
assert all(r["astra_hears"] and r["gemini_hears"] for r in (*buzzes, *(r for r in controls if r["witness"] == "ears")))


def share(k, says, of="place"):
    """How many, and 95% from draws of whole dates of a place, for the echo of a recorder"""
    days = collections.defaultdict(lambda: [0, 0])
    for r in k:
        at = days[row_of[r["buzz"]][of], row_of[r["buzz"]]["start_utc"][:10]]
        at[0] += says(r)
        at[1] += 1
    days, n = list(days.values()), sum(map(says, k))
    drawn = sorted(sum(a for a, _ in q) / sum(m for _, m in q) for q in (rng.choices(days, k=len(days)) for _ in range(2000)))
    return f"{n} of {len(k)}, {n / len(k):.0%} ({drawn[49]:.0%} to {drawn[1949]:.0%})"


blake, words = (lambda r: r["place"] == "Blake Escarpment"), (lambda r: r["reader_one"] + r["reader_two"])
even, astra, gemini = (lambda r: float(r["more_even_than"]) >= .95), (lambda r: r["astra_hears"] == "buzz"), (lambda r: r["gemini_hears"] == "buzz")
GROUPS = {"flagged, Blake Escarpment": lambda r: both(r) and blake(r), "of these, without an even row": lambda r: both(r) and blake(r) and not even(r), "flagged, other places": lambda r: both(r) and not blake(r),
          "between": lambda r: not both(r) and words(r) != "NN", "both none": lambda r: words(r) == "NN"}
EMPTY, USUAL = "Moments on the same tracks without a row", "Usual clicks on the same tracks"
WITNESSES = [("An even row of clicks, by arithmetic", even, "ears", "more_even_than", ""), ("GPT-6.3 Astra hears a buzz there", astra, "ears", "astra_hears", EMPTY), ("Gemini 4 Neon hears a buzz there", gemini, "ears", "gemini_hears", EMPTY),
             ("Energy comes back at the delay of the followed whale's echo", lambda r: r["delay_match"] == "yes", "echo", "delay_match", USUAL),
             ("At the other recorder a longer common run of peaks than at the shifts", lambda r: r["other_recorder"] == "yes", "recorder", "other_recorder", USUAL)]
print("Other witnesses, for the rows that each can judge and that did not set it up. One row for each sound in the first three")
for name, says, what, column, against in WITNESSES:
    can = lambda r: r[column] and what not in r["set_up"].split() and (what != "ears" or r["counts"] == "yes")
    of = "recorder" if what == "echo" else "place"
    print(f"   {name}")
    held = [r for r in controls if against and r["witness"] == what and r[column] and not r["set_up"]]
    for group, inside in GROUPS.items():
        k = [r for r in buzzes if inside(r) and can(r)]
        if not k or says is even and "without an even" in group:
            continue
        own = [r for r in held if r["buzz"] in {q["buzz"] for q in k}]
        print(f"      {group}: {share(k, says, of)}" + (f". {against}: {share(own, says, of)}" if own else ""))
    if held:
        print(f"      {against}, all of them: {share(held, says, of)}")
print("How many of the first three speak for a sound: an even row, Astra, Gemini")
for group, inside in GROUPS.items():
    k = [r for r in buzzes if inside(r) and r["counts"] == "yes" and "ears" not in r["set_up"].split()]
    many = collections.Counter(even(r) + astra(r) + gemini(r) for r in k)
    print(f"   {group}, {len(k)}: all three {many[3]}, two {many[2]}, one {many[1]}, none {many[0]}")
