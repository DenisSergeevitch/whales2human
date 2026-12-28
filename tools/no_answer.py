"""Write copies of the two tables of Dominica exchanges in which the calls of every whale but the tag wearer have been moved.

  python3 tools/no_answer.py OUT RETAG.csv [DIALOGUES.csv] [DOMINICA.csv] [--world family] [--tables 20] [--first 1]

RETAG.csv is S19A and DIALOGUES.csv is S01 (sperm-whale-dialogues.csv), both as published. OUT/family01/retag.csv,
OUT/family01/sperm-whale-dialogues.csv and so on hold the same codas. The calls of the tag wearer stay where they are. Those of every other
whale are moved, a whole voice at a time.

DOMINICA.csv is the other table of S01, DominicaCodas.csv. No call is moved in it. But many programs look up there, by its number, on which day
a call of S19A was heard. In OUT/family01/DominicaCodas.csv a moved call has the day, the unit and the clan of its new place. Give it whenever
your program reads that file.

  --world turned  the voice stays in its exchange and is turned round inside the time that it took. The two whales still share the
                  exchange, its types, pace and noise, but not the exact moment. Many calls stay within a minute of their old time
  --world family  the voice takes the place of one from another exchange of the same family. It starts there within 6 s of its start, and
                  its pauses are drawn out or pressed together by up to a half so that it lasts as long
  --world all     the same with the exchanges of all families
  --world none    nothing is moved: this gives the published tables again, byte for byte

Run your program on 20 of them before you look at its score. If it says yes on clearly more than one of twenty, its yes does not hang on
what was moved. That alone does not show that no whale answered. How much of an answer is left depends on what your test asks
(experiments/no-answer/left.csv, made by windows.py there):

  what a call was like (type, tempo, rhythm)   next to nothing in `family` and `all`. In `turned` about half of the type within 10 s or more,
                                               because a whale keeps its type for a while
  whether or when another whale called         more than a quarter from 3 s on and about two thirds or more from 10 s on, in every world,
                                               because a moved voice takes the place of another one
"""
import csv
import hashlib
import io
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DOMINICA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
NAMES = {RETAG: "retag.csv", DIALOGUES: "sperm-whale-dialogues.csv", DOMINICA: "DominicaCodas.csv"}
PAUSE = 15.0          # s from start to start: a longer one ends an exchange
JITTER = 6.0          # s either way
LEAST = 4.0           # s that a voice is turned by at least: from one coda of a whale to its next it is usually four
FIT = 0.15            # how strictly a voice takes the place of one that went on as long: 0.15 is a factor of 1.16
MOST = 1.5            # a voice is drawn out or pressed together by this factor at most, to last as long as the one whose place it takes
NEAR = 7.0            # s from start to start: the columns CI, CB, past_codas and codas_history of S19A look no further
LATE = {"sw133a": 7446.336}                                        # the clock of this tag in S01 runs so many seconds ahead of S19A
PAIR = {("1", True): "overlap_pair", ("1", False): "non_overlap_pair", ("0", True): "reverse_overlap_pair", ("0", False): "reverse_non_overlap_pair"}


class Coda:
    """One coda. `rows` holds its place in each table that has it."""
    def __init__(self, tag, rec, at, long, whale, focal, bout):
        self.tag, self.rec, self.at, self.long, self.whale, self.focal, self.bout = tag, rec, at, long, whale, focal, bout
        self.rows, self.new, self.place, self.name = {}, at, None, whale


def table(path, sha):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        sys.exit(f"{path} is not the published table (SHA-256 {sha[:12]}...)")
    end = "\r\n" if b"\r\n" in raw else "\n", raw.endswith(b"\n")
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline="")))
    return rows[0], rows[1:], end


def codas(retag, dialogues):
    """All codas of both tables. A coda that stands in both is taken once: starts within 0.06 s on one clock."""
    col = {n: k for k, n in enumerate(retag[0])}
    found, near = [], defaultdict(list)
    for n, r in enumerate(retag[1]):
        c = Coda(r[col["Tag"]], r[col["REC"]], float(r[col["TsTo"]]), float(r[col["Duration"]]), r[col["Whale"]], r[col["Focal"]][:1], r[col["Bout"]])
        c.rows["retag"], c.clicks = n, r[col["nClicks"]]
        found.append(c)
        near[c.tag].append(c)
    if dialogues:
        col, taken = {n: k for k, n in enumerate(dialogues[0])}, set()
        for n, r in enumerate(dialogues[1]):
            tag, at, whale, clicks = r[col["REC"]][:6], float(r[col["TsTo"]]), r[col["Whale"]], r[col["nClicks"]]
            at -= LATE.get(tag, 0)
            same = [c for c in near[tag] if abs(c.at - at) < .06 and id(c) not in taken]
            if same:
                c = min(same, key=lambda c: (c.whale != whale, c.clicks != clicks, abs(c.at - at)))
                taken.add(id(c))
            else:                                                  # 41 codas stand in S01 only
                c = Coda(tag, "", at, float(r[col["Duration"]]), whale, "", "")
                found.append(c)
            c.rows["dialogues"], c.file = n, r[col["REC"]]
    return found


def families(retag):
    """The family (social unit) in whose company each tag was put on: {"sw061b": "A"}"""
    col = {n: k for k, n in enumerate(retag[0])}
    return {r[col["Tag"]]: r[col["Unit"]] for r in retag[1]}


def exchanges(found):
    """[(first start, seconds, {whale: its codas})], by tag. A pause of more than PAUSE between two starts begins a new one."""
    out, last, marked = defaultdict(list), None, {c.tag for c in found if c.focal}
    for c in sorted(found, key=lambda c: (c.tag, c.at)):
        if last is None or c.tag != last.tag or c.at - last.at > PAUSE or c.rec and last.rec and c.rec != last.rec:
            out[c.tag].append(dict(tag=c.tag, voices=defaultdict(list), rec="", bout="", file=""))
        x = out[c.tag][-1]
        x["voices"][c.whale].append(c)
        x["rec"], x["bout"], x["file"] = x["rec"] or c.rec, x["bout"] or c.bout, x["file"] or getattr(c, "file", "")
        last = c
    for tag in out:
        for x in out[tag]:
            all_ = [c for v in x["voices"].values() for c in v]
            x["start"] = min(c.at for c in all_)
            x["long"] = max(c.at + c.long for c in all_) - x["start"]
            for v in x["voices"].values():                         # a coda of S01 only, or one without a mark, belongs to the side of its whale
                side = next((c.focal for c in v if c.rows.get("retag") is not None), "0" if tag in marked else "")
                for c in v:
                    c.focal = c.focal or (side if c.rows.get("retag") is None else "")
    return out


def seconds(x, whale):
    v = x["voices"][whale]
    return max(c.at + c.long for c in v) - min(c.at for c in v)


def dealt(voices, allowed, rng):
    """For every voice (exchange, whale) the voice whose place it takes. Not in its own exchange, no two voices of one exchange together
    again, and rather in the place of a voice that went on about as long. Without a solution the second rule is dropped, then None."""
    n, size = len(voices), [math.log(4 + seconds(*v)) for v in voices]
    for strict in (True, False):
        def bad(i):
            x, y = voices[i][0], voices[order[i]][0]
            return not allowed(x, y) or strict and any(voices[j][0] is x and voices[order[j]][0] is y for j in mates[i])
        mates = [[j for j in range(n) if j != i and voices[j][0] is voices[i][0]] for i in range(n)]
        for _ in range(60 if n > 1 else 0):
            order = list(range(n))
            rng.shuffle(order)
            for _ in range(300):
                wrong = [i for i in range(n) if bad(i)]
                if not wrong:
                    break
                for i in wrong:
                    j = rng.randrange(n)
                    order[i], order[j] = order[j], order[i]
            if any(bad(i) for i in range(n)):
                continue
            for _ in range(60 * n):                                # change places: always if the lengths then fit better, sometimes if not
                i, j = rng.randrange(n), rng.randrange(n)
                worse = abs(size[i] - size[order[j]]) + abs(size[j] - size[order[i]]) - abs(size[i] - size[order[i]]) - abs(size[j] - size[order[j]])
                if i == j or rng.random() > math.exp(min(0, -worse / FIT)):
                    continue
                order[i], order[j] = order[j], order[i]
                if bad(i) or bad(j) or any(bad(k) for k in mates[i] + mates[j]):
                    order[i], order[j] = order[j], order[i]
            return order
    return None


def turn(v, rng):
    """The codas of one voice, turned round by lot inside the time that it took: the end comes first, then the beginning. By LEAST seconds or
    more either way, since less would leave an answer an answer. A voice too short for that is moved as a whole."""
    at = sorted(c.at for c in v)
    gaps = [b - a for a, b in zip(at, at[1:])]
    round_ = at[-1] - at[0] + (rng.choice(gaps) if gaps else 0)
    if round_ < 3 * LEAST:
        by = rng.uniform(LEAST, JITTER) * rng.choice((-1, 1))
        return [c.at + by for c in v]
    by = rng.uniform(LEAST, round_ - LEAST)
    return [at[0] + (c.at - at[0] + by) % round_ for c in v]


def move(found, world, seed, family):
    """Give every voice but the wearer's a new place and a new time."""
    rng, by_tag = random.Random(f"{world} {seed}"), exchanges(found)
    for x in (x for tag in by_tag for x in by_tag[tag]):
        for whale, v in x["voices"].items():
            for c in v:
                c.new, c.place, c.name = c.at, x, whale
    if world == "none":
        return
    others = {tag: [(x, w) for x in by_tag[tag] for w, v in x["voices"].items() if not all(c.focal == "1" for c in v)] for tag in by_tag}
    if world == "turned":
        for x, whale in (p for tag in by_tag for p in others[tag] if len(p[0]["voices"]) > 1):
            v = [c for c in x["voices"][whale] if c.focal != "1"]
            for c, new in zip(v, turn(v, rng)):
                c.new = max(0, new)
        return
    groups = defaultdict(list)
    for tag in by_tag:
        groups[family[tag] if world == "family" else "all"] += others[tag]
    for group in groups.values():                                  # two tags of one day can hold the same conversation
        order = dealt(group, lambda x, y: x is not y and (x["tag"] == y["tag"] or x["tag"][:5] != y["tag"][:5]), rng)
        for i, (x, whale) in enumerate(group):
            if order:
                y, name = group[order[i]]
                w = [c for c in y["voices"][name] if c.focal != "1"]
            else:                                                  # one lone voice in a family: beside another exchange of the wearer
                y = rng.choice([y for y in by_tag[x["tag"]] if y is not x])
                name, w = whale if whale not in y["voices"] else str(max(map(int, y["voices"])) + 1), [c for z in y["voices"].values() for c in z]
            v = [c for c in x["voices"][whale] if c.focal != "1"]
            first, start = min(c.at for c in v), max(0, min(c.at for c in w) + rng.uniform(-JITTER, JITTER))
            long, there = (max(c.at for c in z) - min(c.at for c in z) for z in (v, w))
            pull = min(MOST, max(1 / MOST, there / long)) if long and there else 1
            for c in v:
                c.new, c.place, c.name = start + (c.at - first) * pull, y, name


def derived(rows, col):
    """The columns of S19A that follow from the times of the codas."""
    at, end = [float(r[col["TsTo"]]) for r in rows], [float(r[col["TsTo"]]) + float(r[col["Duration"]]) for r in rows]
    tag, side, whale = ([r[col[k]] for r in rows] for k in ("Tag", "Focal", "Whale"))
    own, any_, following, n = {}, {}, {}, len(rows)
    for i in range(n - 1, -1, -1):
        r, mark = rows[i], side[i][:1]
        j, k = following.get((tag[i], whale[i])), i + 1 if i + 1 < n and tag[i + 1] == tag[i] else None
        following[tag[i], whale[i]] = i
        ci = at[j] - end[i] if mark and j is not None and at[j] - at[i] < NEAR else None
        cb = at[k] - end[i] if mark and k is not None and side[k][:1] and side[k][:1] != mark and at[k] - at[i] < NEAR else None
        put(r, col["CI"], ci)
        put(r, col["CB"], cb)
        kind = PAIR[mark, cb < 0] if cb is not None else ""
        for name in PAIR.values():
            r[col[name]] = f"{k}.0" if name == kind else ""
        r[col["pair_category"]] = kind
    for i, r in enumerate(rows):
        for store, key, name in ((any_, tag[i], "codas_history"), (own, (tag[i], side[i]), "past_codas")):
            before = store.get(key, [])
            before = before[:10] if before and at[i] - at[before[0]] < NEAR else []
            r[col[name]] = str(before if side[i] or name == "codas_history" else [])       # a voice without a mark has no past there
            store[key] = [i, *before]


def numbered(rows, old, col):
    """`Coda` counts the codas of one whale in one bout. It is counted anew where these are other codas now, or stand in another order."""
    def runs(table):
        out = defaultdict(list)
        for r in table:
            out[tuple(r[col[k]] for k in ("Tag", "Bout", "Whale"))].append(r)
        return out
    before = {k: [r[col["codaNUM2018"]] for r in v] for k, v in runs(old).items()}
    for k, v in runs(rows).items():
        if [r[col["codaNUM2018"]] for r in v] != before.get(k):
            for n, r in enumerate(v, 1):
                r[col["Coda"]] = str(n)


def put(row, k, value):
    """A number in its published digits if it has not changed."""
    old = row[k]
    if value is None:
        row[k] = ""
    elif not old or abs(float(old) - value) > 1e-6:
        row[k] = repr(round(value, 6))


def days(retag, dominica, found):
    """DominicaCodas.csv with the day, the unit and the clan of its new place for each coda of S19A that went to another recording."""
    head, rows, _ = dominica
    col, number = {n.lstrip("\ufeff"): k for k, n in enumerate(head)}, retag[0].index("codaNUM2018")
    rows, line, place = [list(r) for r in rows], {r[col["codaNUM2018"]]: n for n, r in enumerate(rows)}, {}
    for r in retag[1]:                                             # all numbered calls of one tag have the same four entries
        if r[number] in line:
            place.setdefault(r[retag[0].index("Tag")], dominica[1][line[r[number]]])
    for c in found:
        n = line.get(retag[1][c.rows["retag"]][number]) if "retag" in c.rows else None
        if n is not None and c.new != c.at and c.place["tag"] != c.tag:
            for name in ("Date", "Clan", "Unit", "UnitNum"):
                rows[n][col[name]] = place[c.place["tag"]][col[name]]
    return head, rows


def tables(retag, dialogues, found):
    """Both tables with the codas in their new places."""
    out = {}
    head, rows, _ = retag
    col, order = {n: k for k, n in enumerate(head)}, {}
    for r in rows:
        order.setdefault(r[col["Tag"]], len(order))
    first = {}                                                     # what a row says about its recording and not about the coda
    for c in found:
        if "retag" in c.rows:
            first.setdefault((c.tag, c.rec, c.bout), rows[c.rows["retag"]])
    new = []
    for c in found:
        if "retag" not in c.rows:
            continue
        r, y = list(rows[c.rows["retag"]]), c.place
        if c.new != c.at:
            host = first[y["tag"], y["rec"], y["bout"]]
            for name in ("Tag", "REC", "Bout", "Unit", "UnitNum", "Date", "TagOnTime", "Name"):
                r[col[name]] = host[col[name]]
            r[col["TsTo"]], r[col["Whale"]] = f"{c.new:.4f}", c.name
            r[col["Focal"]] = next((d.focal + ".0" for d in y["voices"].get(c.name, []) if d.focal), "0.0" if any(d.focal for v in y["voices"].values() for d in v) else "")
        new.append((order[r[col["Tag"]]], float(r[col["TsTo"]]), c.rows["retag"], r))
    new = [r for *_, r in sorted(new, key=lambda t: t[:3])]
    derived(new, col)
    numbered(new, retag[1], col)
    out["retag"] = head, new
    if dialogues:
        head, rows, _ = dialogues
        col, order, new = {n: k for k, n in enumerate(head)}, {}, []
        for r in rows:
            order.setdefault(r[col["REC"]], len(order))
        for c in found:
            if "dialogues" not in c.rows:
                continue
            r, y = list(rows[c.rows["dialogues"]]), c.place
            if c.new != c.at:
                r[col["REC"]], r[col["Whale"]] = y["file"] or y["rec"], c.name
                r[col["TsTo"]] = f"{c.new + LATE.get(y['tag'], 0):.4f}"
            new.append((order.get(r[col["REC"]], len(order)), r[col["REC"]], float(r[col["TsTo"]]), c.rows["dialogues"], r))
        out["dialogues"] = head, [r for *_, r in sorted(new, key=lambda t: t[:4])]
    return out


def write(path, head, rows, end):
    text = io.StringIO(newline="")
    w = csv.writer(text, lineterminator=end[0])
    w.writerow(head)
    w.writerows(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text.getvalue() if end[1] else text.getvalue().removesuffix(end[0])).encode("utf-8"))


def main():
    words, option = sys.argv[1:], {"--world": "family", "--tables": "20", "--first": "1"}
    if words == ["--help"]:
        return print(__doc__)
    for k in option:
        if k in words[:-1]:
            i = words.index(k)
            option[k], words = words[i + 1], words[:i] + words[i + 2:]
    if len(words) not in (2, 3, 4) or option["--world"] not in ("turned", "family", "all", "none"):
        sys.exit(__doc__)
    retag = table(words[1], RETAG)
    more = {hashlib.sha256(Path(w).read_bytes()).hexdigest(): w for w in words[2:]}
    if not more.keys() <= {DIALOGUES, DOMINICA}:
        sys.exit("Only the two published tables of S01 can follow S19A: sperm-whale-dialogues.csv and DominicaCodas.csv")
    dialogues, dominica = (table(more[sha], sha) if sha in more else None for sha in (DIALOGUES, DOMINICA))
    found, world = codas(retag, dialogues), option["--world"]
    for seed in range(int(option["--first"]), int(option["--first"]) + int(option["--tables"])):
        move(found, world, seed, families(retag))
        new = tables(retag, dialogues, found)
        if dominica:
            new["dominica"] = days(retag, dominica, found)
        for kind, (head, rows) in new.items():
            sha, old = dict(retag=(RETAG, retag), dialogues=(DIALOGUES, dialogues), dominica=(DOMINICA, dominica))[kind]
            write(Path(words[0], f"{world}{seed:02d}", NAMES[sha]), head, rows, old[2])


if __name__ == "__main__":
    main()
