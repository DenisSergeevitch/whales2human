"""Compare prefix projections of a fixed cross-recorder catalogue. Python 3.12."""
import csv
import hashlib
import itertools
import math
import statistics
import sys
from collections import Counter, defaultdict, namedtuple
from pathlib import Path

Event = namedtuple("Event", "end start line role")
Link = namedtuple("Link", "a b drop switch")


def read(path, digest=None, *, normalize=False):
    data = Path(path).read_bytes()
    if normalize:
        data = data.replace(b"\r\n", b"\n")
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def state(past, b, removed):
    prior = [e for e in past if e.line not in removed]
    other = [e.line for e in prior if e.role != b]
    counts = Counter(e.role for e in prior)
    own = counts.pop(b, 0)
    return other[-1:] or [], other[-10:], bool(own and max(counts.values(), default=0) >= 10)


def backward(events, at, omit):
    # No reliance on the forward prefix, ordering or role counter.
    recent, own, by_role = [], False, defaultdict(set)
    for x in sorted(events, key=lambda t: (-t.end, -t.start, -t.line)):
        if x.line in omit or not x.end < at.start:
            continue
        if x.role == at.role:
            own = True
        else:
            by_role[x.role].add(x.line)
            if len(recent) < 10:
                recent.append(x.line)
    return recent[:1], recent[::-1], own and any(len(ids) >= 10 for ids in by_role.values())


def partial_groups(links, partial):
    left = set(range(len(links)))
    while left:
        group = {left.pop()}
        lines = set(links[next(iter(group))][:2])
        while True:
            more = {j for j in left if lines.intersection(links[j][:2])}
            if not more:
                break
            for j in more:
                lines.update(links[j][:2])
            group.update(more)
            left -= more
        if group & partial:
            yield group


def main(path):
    dates = {"sw"+k[5:]: r["date"] for r in read("tools/encounters.csv")
             for k in r["views"].split() if k.startswith("S19A:")}
    links, partial, panel = [], set(), set()
    reverse_drop = []
    changes, deleted = Counter(), set()
    for r in read("tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b", normalize=True):
        if r["table"] != "S19A":
            continue
        assert dates[r["tag"]] == dates[r["other_tag"]]
        panel.add(dates[r["tag"]])
        a, b = int(r["line"]), int(r["other_line"])
        part = int(r["part"])
        if part:
            partial.add(len(links))
        twice = int(r["click_twice"] or 0)
        assert twice in (0, a, b)
        reverse_drop.append(twice or min(a, b))
        links.append(Link(a, b, twice or max(a, b), bool(part or twice or r["clicks"] != r["other_clicks"])))
    rows = defaultdict(list)
    raw = invalid = outside = 0
    for i, r in enumerate(read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2):
        raw += 1
        tag, scene = r["Tag"], r["REC"]
        if dates.get(tag) not in panel:
            outside += 1
            continue
        try:
            role, start, d = map(float, (r["Whale"], r["TsTo"], r["Duration"]))
            if not tag or not scene or not role.is_integer() or role <= 0 or not math.isfinite(start+d) or d < 0:
                raise ValueError
        except ValueError:
            invalid += 1
            continue
        rows[dates[tag], tag, scene].append(Event(start+d, start, i, int(role)))
    on = {e.drop for e in links}
    off = {e.drop for e in links if not e.switch}
    first = {max(e.a, e.b) for e in links}
    reverse_on = set(reverse_drop)
    reverse_off = {drop for e, drop in zip(links, reverse_drop) if not e.switch}
    singles = [on-{k} for k, count in Counter(e.drop for e in links).items() if count == 1 and k not in off]
    exact = []
    for group in partial_groups(links, partial):
        fixed = {e.drop for j, e in enumerate(links) if j not in group or not e.switch}
        choices = [links[j].drop for j in sorted(group) if links[j].switch]
        settings = [fixed | {k for k, bit in zip(choices, bits) if bit}
                    for bits in itertools.product([0, 1], repeat=len(choices))]
        exact.append((set(choices), fixed, settings))
    print("rows outside invalid scenes", raw, outside, invalid, len(rows))
    print("links flagged fixed_drops all_drops singles", len(links), sum(e.switch for e in links),
          len(off), len(on), len(singles))
    print("partial component settings", [len(s) for _, _, s in exact])
    counts, example = defaultdict(Counter), None
    for (day, tag, scene), events in sorted(rows.items()):
        events.sort()
        c = counts[day]
        for at in events:
            past = [e for e in events if e.end < at.start]
            ids = {e.line for e in past}
            def f(mask):
                return state(past, at.role, mask)
            base, clean, loose, early = map(f, [set(), on, off, first])
            for mask, value in [(on, clean), (off, loose)]:
                assert backward(events, at, mask) == value
            c["starts"] += 1
            c["empty"] += not base[0]
            c["eligible"] += base[2]
            c["lost"] += base[2] and not clean[2]
            c["global_last"] += clean[0] != base[0]
            c["first_last"] += clean[0] != early[0]
            c["first_ten"] += clean[1] != early[1]
            c["first_gates"] += clean[2] != early[2]
            c["single"] += any(f(mask)[0] != clean[0] for mask in singles if (on-mask) & ids)
            diff = [x != y for x, y in zip(clean, loose)]
            for name, v in zip(["last", "ten", "gate"], diff):
                c[name] += v
            if "--audit" in sys.argv:
                if diff[0]:
                    deleted.add(loose[0][0])
                    changes["none"] += not clean[0]
                    changes["main_"+tag[-1]] += 1
                if f(reverse_on)[0] != f(reverse_off)[0]:
                    changes["reverse_"+tag[-1]] += 1
                def availability(mask):
                    counts = Counter(e.role for e in past if e.line not in mask)
                    own = counts.pop(at.role, 0)
                    return bool(own), max(counts.values(), default=0)
                x, y = availability(off), availability(on)
                changes["count"] += x[1] != y[1]
                changes["own"] += x[1] != y[1] and x[0]
                for limit in (8, 9, 10, 11):
                    changes[limit] += (x[0] and x[1] >= limit) != (y[0] and y[1] >= limit)
            if diff[0] and example is None:
                example = (day, at.line, loose[0], clean[0])
            for affected, fixed, settings in exact:
                if not affected & ids:
                    continue
                all_states = [f(mask) for mask in settings]
                changed = [any(v[j] != clean[j] for v in all_states) for j in range(3)]
                assert changed == [x != y for x, y in zip(clean, f(fixed))]
                c["component_checks"] += 1
    cols = "starts empty eligible lost global_last first_last first_ten first_gates single last ten gate component_checks".split()
    print("date", *cols)
    for day, c in sorted(counts.items()):
        print(day, *(c[k] for k in cols))
    total = sum(counts.values(), Counter())
    print("total", *(total[k] for k in cols))
    assert total["starts"] + invalid + outside == raw
    def group(day):
        return "090-091" if day in ("2015-03-31", "2015-04-01") else day
    rates = {d: c["last"]/c["starts"] for d, c in counts.items()}
    omit = [statistics.mean(v for d, v in rates.items() if group(d) != g) for g in set(map(group, rates))]
    print("pooled equal_date omit_min omit_max", *(f"{v:.6f}" for v in (
        total["last"]/total["starts"], statistics.mean(rates.values()), min(omit), max(omit))))
    print("example date target off on", example)
    if "--audit" in sys.argv:
        assert changes[10] == total["gate"]
        print("post hoc deleted lines, empty, max changed all and own present before", len(deleted), changes["none"], changes["count"], changes["own"])
        print("main a/b/c vs reversed fallback a/b/c", *(changes[k+d] for k in ["main_", "reverse_"] for d in "abc"))
        print("eligibility at 8,9,10,11", *(changes[i] for i in range(8, 12)))


if __name__ == "__main__":
    main(sys.argv[1])
