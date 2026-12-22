"""Forecast census · independent recount.

Written from experiments/forecast-census-plan.md without reusing forecast_census.py.
The table is split by scanning characters, pairs are found by walking outward from
each arrow, and every set and count is rebuilt with plain loops.

    python3 -I experiments/forecast_census_check.py LOG ROWS OUTPUT [--no-pages]

LOG is the pinned LOG.md, ROWS the coded table and OUTPUT the saved text of
`forecast_census.py score LOG ROWS --details`. Unless --no-pages is given, the script
also looks for both numbers of every scored pair on the page its row links to, read
with `git show` at the pinned revision. Standard library only.
"""
import subprocess
import sys
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal

PIN = "92cd675416ef0c8a0019a8d1f80a672cd70ede56"
DIGITS = "0123456789"
SIGNS = "+-−"


def split_row(line):
    """Cells of one table row. A pipe after a backslash does not split."""
    cells, cur, prev = [], [], ""
    for ch in line.rstrip("\n"):
        if ch == "|" and prev != "\\":
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        prev = ch
    return cells[1:]


def is_number(text):
    """digits with commas and an optional decimal part, or a dot followed by digits."""
    if not text:
        return False
    if text[0] == ".":
        return len(text) > 1 and all(c in DIGITS for c in text[1:])
    if text[0] not in DIGITS:
        return False
    head, dot, tail = text.partition(".")
    return all(c in DIGITS + "," for c in head) and all(c in DIGITS for c in tail)


def number_before(text, end):
    """The number that ends at `end`: its start, or None."""
    start = end
    while start > 0 and text[start - 1] in DIGITS + ",.":
        start -= 1
    for s in range(start, end):
        if is_number(text[s:end]):
            if s > 0 and text[s - 1] in SIGNS:
                s -= 1
            return s
    return None


def number_after(text, start):
    """The longest number that begins at `start`: its end, or None."""
    i = start
    if i < len(text) and text[i] in SIGNS:
        i += 1
    j = i
    if j < len(text) and text[j] in DIGITS:
        while j < len(text) and text[j] in DIGITS + ",":
            j += 1
        if j < len(text) and text[j] == ".":
            j += 1
            while j < len(text) and text[j] in DIGITS:
                j += 1
        return j
    if j + 1 < len(text) and text[j] == "." and text[j + 1] in DIGITS:
        j += 1
        while j < len(text) and text[j] in DIGITS:
            j += 1
        return j
    return None


def arrow_pairs(text):
    """[(start, end, left text, right text)] for every `number arrow number`, left to right."""
    out, i, floor = [], 0, 0
    while i < len(text):
        width = 1 if text[i] == "→" else 2 if text.startswith("->", i) else 0
        if not width:
            i += 1
            continue
        left_end = i
        while left_end > floor and text[left_end - 1].isspace():
            left_end -= 1
        right_start = i + width
        while right_start < len(text) and text[right_start].isspace():
            right_start += 1
        s = number_before(text, left_end) if left_end > floor else None
        e = number_after(text, right_start)
        if s is not None and s >= floor and e is not None:
            out.append((s, e, text[s:left_end], text[right_start:e]))
            floor = e
            i = e
        else:
            i += width
    return out


def to_value(text):
    return float(text.replace(",", "").replace("−", "-"))


def read_log(path):
    pairs = []
    rows = 0
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.startswith("| 2026-"):
                continue
            rows += 1
            cells = split_row(line)
            if len(cells) != 8:
                continue
            pr = ""
            at = cells[3].find("pull/")
            if at >= 0:
                k = at + 5
                while k < len(cells[3]) and cells[3][k] in DIGITS:
                    k += 1
                pr = cells[3][at + 5:k]
            for k, (s, e, left, right) in enumerate(arrow_pairs(cells[5]), 1):
                pairs.append({"id": f"L{number}.{k}", "line": number, "pr": pr, "k": k,
                              "left": left, "right": right, "cells": cells})
    return rows, pairs


def read_codes(path):
    with open(path, encoding="utf-8") as handle:
        lines = [l.rstrip("\n").rstrip("\r") for l in handle if l.strip()]
    head = lines[0].split(",")
    return {r.split(",")[0]: dict(zip(head, r.split(","))) for r in lines[1:]}


def use(code, who):
    if code[who + "_measure"] != "error":
        return "none"
    if code[who + "_arrow"] not in ("cue_added", "cue_removed"):
        return "none"
    cue = code[who + "_cue"]
    if cue not in ("other_animal", "same_animal"):
        return "none"
    data = code[who + "_data"]
    if data == "development":
        return "development"
    if data == "heldout":
        return "primary" if cue == "other_animal" else "self"
    return "unclear" if cue == "other_animal" else "unclear_self"


def consensus(pairs, codes, wanted):
    """[(pair, change, population)] both readers agree on, one per pull request and population."""
    out, seen = [], set()
    for p in pairs:
        c = codes[p["id"]]
        if use(c, "a") != wanted or use(c, "b") != wanted:
            continue
        if c["a_arrow"] != c["b_arrow"] or c["a_population"] != c["b_population"]:
            continue
        without, with_ = to_value(p["left"]), to_value(p["right"])
        if c["a_arrow"] == "cue_removed":
            without, with_ = with_, without
        if without <= 0 or with_ < 0:
            continue
        key = (p["pr"], c["a_population"])
        if key in seen:
            continue
        seen.add(key)
        out.append((p, (with_ - without) / without, c["a_population"]))
    return out


def middle(values):
    v = sorted(values)
    n = len(v)
    return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2) if n else float("nan")


def counts(items):
    d = [x[1] for x in items]
    return (len(d), sum(1 for v in d if v < 0), sum(1 for v in d if v <= -0.01),
            sum(1 for v in d if v >= 0.01), middle(d))


def reading(items, differ_rate):
    if differ_rate > 0.10:
        return "ABSTAIN (the readers differ"
    n, improved, gain, _, med = counts(items)
    by = {}
    for _, d, pop in items:
        by.setdefault(pop, []).append(d)
    big = [v for v in by.values() if len(v) >= 5]
    if n < 30 or len(big) < 2:
        return "ABSTAIN (too few"
    if improved / n >= 2 / 3 and med <= -0.01 and sum(1 for v in big if 2 * sum(1 for d in v if d < 0) > len(v)) >= 2:
        return "CUES HELPED"
    if improved / n <= 1 / 3:
        return "CUES HURT"
    if -0.01 < med < 0.01 and gain / n < 1 / 3:
        return "NO VISIBLE GAIN AT THE 1% SCALE"
    return "MIXED"


def same_line(label, tally):
    n, improved, gain, loss, med = tally
    if not n:
        return f"{label}: 0 comparisons"
    return (f"{label}: {n} comparisons, error fell in {improved}, by 1% or more in {gain}, "
            f"rose by 1% or more in {loss}, median change {100 * med:+.3f}%")


def forms(text):
    """Ways a number of the log may be written on its page."""
    t = text.replace("−", "-")
    out = {t, t.replace("-", "−"), t.lstrip("+")}
    bare = t.lstrip("+-")
    if bare.startswith("."):
        out |= {"0" + bare, bare}
    if bare.startswith("0."):
        out |= {bare[1:]}
    return {f for f in out if f}


def page_numbers(page):
    """Every plain decimal number written on a page, as text without sign or commas."""
    out, i = set(), 0
    while i < len(page):
        if page[i] in DIGITS or (page[i] == "." and i + 1 < len(page) and page[i + 1] in DIGITS):
            end = number_after(page, i)
            out.add(page[i:end].replace(",", "").rstrip("."))
            i = end
        else:
            i += 1
    return out


def on_page(text, page, numbers):
    """exact if the log's number stands on the page as written, rounded if a longer number
    on the page rounds to it, else empty."""
    if any(f in page for f in forms(text)):
        return "exact"
    bare = text.replace("−", "-").lstrip("+-").replace(",", "")
    places = len(bare.partition(".")[2])
    target = Decimal("0" + bare if bare.startswith(".") else bare)
    for n in numbers:
        if len(n.partition(".")[2]) <= places:
            continue
        value = Decimal("0" + n if n.startswith(".") else n)
        step = Decimal(1).scaleb(-places)
        if target in (value.quantize(step, ROUND_HALF_UP), value.quantize(step, ROUND_HALF_EVEN)):
            return "rounded"
    return ""


def page_of(cell):
    at = cell.find("](")
    if at < 0:
        return ""
    target = cell[at + 2:cell.find(")", at)]
    return target.split("#")[0]


def main():
    args = [a for a in sys.argv[1:] if a != "--no-pages"]
    pages = "--no-pages" not in sys.argv[1:]
    log, rows_csv, output = args
    rows, pairs = read_log(log)
    codes = read_codes(rows_csv)
    text = open(output, encoding="utf-8").read().splitlines()
    bad = 0

    first = f"{rows} dated rows, {len({p['line'] for p in pairs})} with an arrow pair, {len(pairs)} pairs, " \
            f"{len({p['pr'] for p in pairs})} pull requests"
    print(first)
    if text[0] != first:
        bad += 1
        print("the frame differs:", text[0])
    if {p["id"] for p in pairs} != set(codes):
        bad += 1
        print("the coded pairs do not match the pairs found here")

    differ = 0
    for p in pairs:
        c = codes[p["id"]]
        a, b = use(c, "a"), use(c, "b")
        if (a in ("primary", "self") or b in ("primary", "self")) and not (
                a == b and c["a_arrow"] == c["b_arrow"] and c["a_population"] == c["b_population"]):
            differ += 1
    rate = differ / len(pairs)
    want = f"pairs where the readers differ on the primary or same-animal set: {differ} of {len(pairs)} "
    print(want.strip())
    if not any(line.startswith(want) for line in text):
        bad += 1
        print("the count of differing pairs is not the scorer's")

    primary = consensus(pairs, codes, "primary")
    own = consensus(pairs, codes, "self")
    for marker, items in (("== primary", primary), ("== comparison: cues from the same animal", own)):
        at = next(i for i, line in enumerate(text) if line.startswith(marker))
        theirs = next(line for line in text[at + 1:] if line.startswith("all: "))
        mine = same_line("all", counts(items))
        print(marker[3:], "|", mine)
        if not theirs.startswith(mine):
            bad += 1
            print("  differs from the scorer:", theirs)
    populations = {}
    for item in primary:
        populations.setdefault(item[2], []).append(item)
    for name, items in populations.items():
        mine = "  " + same_line(name, counts(items))
        if not any(line.startswith(mine) for line in text):
            bad += 1
            print("population line differs:", mine)
    listed = {p["id"]: d for p, d, _ in primary + own}
    for line in text:
        if line.startswith("  pair L"):
            parts = line.split()
            if parts[1] in listed and abs(float(parts[-1].rstrip("%")) - 100 * listed[parts[1]]) > 6e-4:
                bad += 1
                print("change differs for", parts[1])
    verdict = reading(primary, rate)
    print("reading:", verdict)
    if not text[-1].startswith(verdict):
        bad += 1
        print("the reading differs:", text[-1])

    if pages:
        found = {"both as written": 0, "both, one or two rounded": 0, "one": 0, "neither": 0, "no page": 0}
        missing = []
        cache = {}
        for p, _, _ in primary + own:
            path = page_of(p["cells"][1])
            if path not in cache:
                got = subprocess.run(["git", "show", f"{PIN}:{path}"], capture_output=True, text=True) if path else None
                cache[path] = got.stdout if got and got.returncode == 0 else None
            page = cache[path]
            if page is None:
                found["no page"] += 1
                missing.append(p["id"])
                continue
            how = [on_page(side, page, page_numbers(page)) for side in (p["left"], p["right"])]
            if all(how):
                found["both as written" if how == ["exact", "exact"] else "both, one or two rounded"] += 1
            else:
                found["one" if any(how) else "neither"] += 1
                missing.append(p["id"])
        print("numbers of the scored pairs on the linked page:", *[f"{k} {v}" for k, v in found.items()])
        if missing:
            print("not both found, or no linked page, for:", *missing)

    print("OK: independent recount agrees on the frame, the sets, every count and the reading" if not bad
          else f"{bad} disagreements")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
