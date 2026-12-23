"""Forecast census · when the log gives an error without and with a cue, which way did it move?

Reads one pinned revision of LOG.md. Plan: experiments/forecast-census-plan.md.

    python3 -I experiments/forecast_census.py sheet LOG             # masked rows for the two readers
    python3 -I experiments/forecast_census.py score LOG ROWS [--details]

LOG is the pinned file, for example the output of `git show PIN:LOG.md`.
ROWS is experiments/forecast-census-rows.csv with both readers' codes.
Standard library only.
"""
import csv
import re
import statistics
import sys

NUM = r"[−-]?(?:\d[\d,]*\.?\d*|\.\d+)"          # what the mask hides
SIGNED = r"[+−-]?(?:\d[\d,]*\.?\d*|\.\d+)"      # a number of a pair: plus or minus allowed
PAIR = re.compile(rf"({SIGNED})\s*(?:→|->)\s*({SIGNED})")
HIDE = ("rose|rises|rise|fell|falls|fall|raised|raises|lowered|lowers|improved|improves|improve|"
        "improvement|worsened|worsens|worse|better|best|gains|gained|gain|reduction|reduced|"
        "reduces|increase[ds]?|decrease[ds]?|higher|lower|saved|saves|lost|loses|lose|beat|beats|"
        "won|wins|win|helped|helps|hurt|hurts|missed|met|passed|passes|failed|fails|exceeded|"
        "exceeds|above|below|smaller|larger|dropped|drops|grew|shrank|reversed|positive|negative|"
        "supported|rejected|retired|retire|unchanged")
UP = re.compile(r"\b(rose|rises|raised|raises|worsened|worsens|increased|increases|grew)\b", re.I)
DOWN = re.compile(r"\b(fell|falls|lowered|lowers|improved|improves|reduced|reduces|decreased|"
                  r"decreases|dropped|drops|shrank)\b", re.I)
FIELDS = ["measure", "arrow", "data", "cue", "population"]
POPULATIONS = ["dominica", "norway", "gulf", "pacific", "other"]


def cells(line):
    parts = re.split(r"(?<!\\)\|", line.strip())
    return [p.strip() for p in parts[1:-1]]


def dated_rows(path):
    """[(line number, eight cells)] for the contributions rows of the log."""
    out = []
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if line.startswith("| 2026-"):
                out.append((number, cells(line)))
    return out


def value(text):
    return float(text.replace(",", "").replace("−", "-"))


def pull(cell):
    found = re.search(r"pull/(\d+)", cell)
    return found.group(1) if found else ""


def pairs(rows):
    """One record per arrow pair in the evidence cell: id, line, PR, k, the two values, the row."""
    out = []
    for number, c in rows:
        if len(c) != 8:
            continue
        for k, found in enumerate(PAIR.finditer(c[5]), 1):
            out.append({"id": f"L{number}.{k}", "line": number, "pr": pull(c[3]), "k": k,
                        "without": value(found.group(1)), "with": value(found.group(2)),
                        "span": found.span(), "row": c})
    return out


def masked(text, keep=None):
    """Numbers become #, direction words ▢ and link targets vanish. keep = span shown as ⟦A → B⟧."""
    if keep is not None:
        text = text[:keep[0]] + "\x00" + text[keep[1]:]
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(NUM, "#", text)
    text = re.sub(rf"\b({HIDE})\b", "▢", text, flags=re.I)
    return text.replace("\x00", "⟦A → B⟧")


def sheet(path):
    rows = dated_rows(path)
    found = pairs(rows)
    print(f"{len(rows)} dated rows, {len({p['line'] for p in found})} with an arrow pair in the "
          f"evidence cell, {len(found)} pairs, {len({p['pr'] for p in found})} pull requests")
    for p in found:
        c = p["row"]
        plain = re.sub(r"\([^)]*\)", "", c[7])
        sources = ", ".join(sorted(set(re.findall(r"\bS-?[A-Z0-9]+[A-Za-z0-9]*\b", plain)))) or "none"
        print(f"\n{p['id']} · PR {p['pr']}")
        print("question:", masked(c[4]))
        print("evidence:", masked(c[5], p["span"]))
        print("sources:", sources)


def read_codes(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return {row["pair_id"]: row for row in csv.DictReader(handle)}


ROLES = ("primary", "self", "development", "unclear", "unclear_self", "none")


def role(code, who):
    """One reader's use of one pair. primary: held-out error, cue from another animal.
    self: the same with a cue from the same animal. unclear: the data split is not stated."""
    m, a, d, c = (code[f"{who}_{f}"] for f in FIELDS[:4])
    if m != "error" or a not in ("cue_added", "cue_removed") or c not in ("other_animal", "same_animal"):
        return "none"
    if d == "development":
        return "development"
    if d != "heldout":
        return "unclear" if c == "other_animal" else "unclear_self"
    return "primary" if c == "other_animal" else "self"


def same_use(code):
    """True if the two readers put the pair to the same use with the same arrow and population."""
    return (role(code, "a") == role(code, "b") and code["a_arrow"] == code["b_arrow"]
            and code["a_population"] == code["b_population"])


def change(pair, code, who):
    """Relative change of the error when the cue is added. None if it cannot be formed."""
    without, with_ = pair["without"], pair["with"]
    if code[f"{who}_arrow"] == "cue_removed":
        without, with_ = with_, without
    if without <= 0 or with_ < 0:
        return None
    return (with_ - without) / without


def first_per(items, key):
    """Keep the first item in log order for each key."""
    seen, out = set(), []
    for item in items:
        k = key(item)
        if k not in seen:
            seen.add(k)
            out.append(item)
    return out


def quantile(values, q):
    v = sorted(values)
    if not v:
        return float("nan")
    pos = q * (len(v) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def summary(values):
    n = len(values)
    if not n:
        return dict(n=0, improved=0, gain=0, loss=0, median=float("nan"), q1=float("nan"), q3=float("nan"))
    return dict(n=n, improved=sum(v < 0 for v in values), gain=sum(v <= -0.01 for v in values),
                loss=sum(v >= 0.01 for v in values), median=statistics.median(values),
                q1=quantile(values, 0.25), q3=quantile(values, 0.75))


def line(label, s):
    if not s["n"]:
        return f"{label}: 0 comparisons"
    return (f"{label}: {s['n']} comparisons, error fell in {s['improved']}, by 1% or more in "
            f"{s['gain']}, rose by 1% or more in {s['loss']}, median change {100 * s['median']:+.3f}% "
            f"(quartiles {100 * s['q1']:+.3f}% and {100 * s['q3']:+.3f}%)")


def reading(s, by_population):
    """The frozen readings of the plan."""
    big = [p for p in by_population.values() if p["n"] >= 5]
    if s["n"] < 30 or len(big) < 2:
        return "ABSTAIN (too few comparisons or populations)"
    share = s["improved"] / s["n"]
    majority = sum(p["improved"] * 2 > p["n"] for p in big)
    if share >= 2 / 3 and s["median"] <= -0.01 and majority >= 2:
        return "CUES HELPED"
    if share <= 1 / 3:
        return "CUES HURT"
    if -0.01 < s["median"] < 0.01 and s["gain"] / s["n"] < 1 / 3:
        return "NO VISIBLE GAIN AT THE 1% SCALE"
    return "MIXED"


def collect(found, codes, readers, wanted, key=lambda t: (t[0]["pr"], t[2])):
    """(pair, change, population) where every reader in `readers` gives the wanted role and
    they agree on the direction of the arrow and on the population."""
    out = []
    for p in found:
        code = codes[p["id"]]
        if any(role(code, w) != wanted for w in readers):
            continue
        if len({code[f"{w}_arrow"] for w in readers}) != 1 or len({code[f"{w}_population"] for w in readers}) != 1:
            continue
        d = change(p, code, readers[0])
        if d is not None:
            out.append((p, d, code[f"{readers[0]}_population"]))
    return first_per(out, key) if key else out


MEASURES = (("Brier", r"brier"), ("log loss", r"log[- ]?loss|nats|deviance|cross-entropy"),
            ("squared or absolute error", r"squared|MSE|MAE|absolute|RMSE"))


def measure(pair):
    """The measure named last before the pair in its evidence cell, or '' if none of the three."""
    before = pair["row"][5][:pair["span"][0]]
    best = ("", -1)
    for name, pattern in MEASURES:
        for found in re.finditer(pattern, before, re.I):
            if found.start() > best[1]:
                best = (name, found.start())
    return best[0]


def report(label, items, details=False, split=True):
    s = summary([d for _, d, _ in items])
    print(line(label, s))
    by = {}
    for name in POPULATIONS:
        part = summary([d for _, d, pop in items if pop == name])
        if part["n"]:
            by[name] = part
            if split:
                print("  " + line(name, part))
    if details:
        for p, d, pop in items:
            print(f"  pair {p['id']} PR {p['pr']} {pop} {p['without']:g} -> {p['with']:g} change {100 * d:+.3f}%")
    return s, by


def score(log, rows_csv, details):
    rows = dated_rows(log)
    found = pairs(rows)
    codes = read_codes(rows_csv)
    ids = [p["id"] for p in found]
    if set(ids) != set(codes):
        missing = sorted(set(ids) - set(codes))[:5]
        extra = sorted(set(codes) - set(ids))[:5]
        raise SystemExit(f"the coded pairs do not match this log: not coded {missing}, not in log {extra}")
    print(f"{len(rows)} dated rows, {len({p['line'] for p in found})} with an arrow pair, "
          f"{len(found)} pairs, {len({p['pr'] for p in found})} pull requests")

    print("\n== how the two readers coded the pairs")
    for who in "ab":
        count = {}
        for p in found:
            r = role(codes[p["id"]], who)
            count[r] = count.get(r, 0) + 1
        print(f"reader {who.upper()}:", *[f"{k} {count.get(k, 0)}" for k in ROLES])
    differ = [p["id"] for p in found
              if {"primary", "self"} & {role(codes[p["id"]], "a"), role(codes[p["id"]], "b")}
              and not same_use(codes[p["id"]])]
    by_field = {f: sum(codes[i][f"a_{f}"] != codes[i][f"b_{f}"] for i in ids) for f in FIELDS}
    rate = len(differ) / len(found)
    used = sum(bool({"primary", "self"} & {role(codes[i], "a"), role(codes[i], "b")}) for i in ids)
    print(f"pairs where the readers differ on the primary or same-animal set: {len(differ)} of "
          f"{len(found)} ({100 * rate:.1f}%), or of the {used} pairs that either reader uses "
          f"({100 * len(differ) / max(used, 1):.1f}%)")
    print("fields coded differently:", *[f"{f} {n}" for f, n in by_field.items()])
    if details:
        print("differing pairs:", *differ)

    print("\n== primary: held-out error with a cue from another animal, both readers agree,")
    print("   first comparison per pull request and population")
    primary = collect(found, codes, "ab", "primary")
    s, by = report("all", primary, details)
    verdict = reading(s, by)

    print("\n== comparison: cues from the same animal, same rules")
    report("all", collect(found, codes, "ab", "self"), details)

    print("\n== comparison: development against held-out in the same row and population")
    dev = {(p["line"], p["k"], pop): d for p, d, pop in collect(found, codes, "ab", "development", key=None)}
    both = []
    for p, d, pop in sorted(collect(found, codes, "ab", "primary", key=None)
                            + collect(found, codes, "ab", "self", key=None), key=lambda t: (t[0]["line"], t[0]["k"])):
        for k in (p["k"] - 1, p["k"] + 1):            # the neighbouring pair of the same row
            if (p["line"], k, pop) in dev:
                both.append((p, dev[(p["line"], k, pop)], d))
                break
    both = first_per(both, lambda t: t[0]["line"])
    if both:
        dv, hv = [b[1] for b in both], [b[2] for b in both]
        print(f"{len(both)} rows give both: median change {100 * statistics.median(dv):+.3f}% in "
              f"development and {100 * statistics.median(hv):+.3f}% held out")
        print(f"error fell in development in {sum(v < 0 for v in dv)} and held out in "
              f"{sum(v < 0 for v in hv)}; the held-out change was the less favourable in "
              f"{sum(h > d for d, h in zip(dv, hv))}")
        if details:
            for p, d, h in both:
                print(f"  row {p['line']} PR {p['pr']} development {100 * d:+.3f}% held out {100 * h:+.3f}%")
    else:
        print("no row gives both")

    print("\n== check of the sign against the authors' own words")
    agree = checked = 0
    for p, d, _ in primary + collect(found, codes, "ab", "self"):
        cell = p["row"][5]
        before = cell[max(0, p["span"][0] - 60):p["span"][0]]
        before = re.split(r"[.;]", before)[-1]
        up, down = bool(UP.search(before)), bool(DOWN.search(before))
        if up != down and d != 0:
            checked += 1
            agree += int((d > 0) == up)
    print(f"a direction word stands before the pair in {checked} comparisons and agrees with the "
          f"computed sign in {agree}")

    print("\n== listed in advance, not used for the reading")
    for who in "ab":
        report(f"reader {who.upper()} alone", collect(found, codes, who, "primary"), split=False)
    last = collect(list(reversed(found)), codes, "ab", "primary")
    report("last comparison per pull request and population", last, split=False)
    report("every eligible pair, no thinning", collect(found, codes, "ab", "primary", key=None), split=False)
    report("data split not stated, cue from another animal", collect(found, codes, "ab", "unclear"), split=False)
    owners = {}
    for p, _, _ in primary:
        for name in re.findall(r"@[A-Za-z0-9_-]+", p["row"][2]):
            owners[name] = owners.get(name, 0) + 1
    top = sorted(owners, key=lambda k: (-owners[k], k))[:2]
    rest = [t for t in primary if not set(re.findall(r"@[A-Za-z0-9_-]+", t[0]["row"][2])) & set(top)]
    report(f"without the two owners with the most rows ({sum(owners[t] for t in top)} rows)", rest, split=False)
    mine = [t for t in primary if "@ildarshidullin-png" not in t[0]["row"][2]]
    report("without this owner's rows", mine, split=False)
    for name, _ in MEASURES + (("", ""),):
        part = [t for t in primary if measure(t[0]) == name]
        report(f"measure named {name}" if name else "another or unnamed measure", part, split=False)

    print("\n== added after scoring, descriptive")
    part = [t for t in primary if set(re.findall(r"@[A-Za-z0-9_-]+", t[0]["row"][2])) & set(top)]
    print(f"owners behind the primary set: {len(owners)}")
    report("the two owners with the most rows", part, split=False)
    report("data split not stated, cue from another animal, by population",
           collect(found, codes, "ab", "unclear"))
    outside = [c[5] for _, c in rows if len(c) == 8 and not PAIR.search(c[5])]
    named = [t for t in outside
             if re.search(r"brier|log[- ]?loss|MSE|MAE|squared error|absolute error|\berror\b", t, re.I)]
    worded = [t for t in named if re.search(rf"\d (?:to|vs\.?|versus|against) {NUM}", t, re.I)]
    print(f"rows without an arrow pair: {len(outside)}; naming an error measure: {len(named)}; "
          f"of those with 'to', 'vs', 'versus' or 'against' between two numbers: {len(worded)}")

    print("\n== reading by the frozen rule")
    if rate > 0.10:
        verdict = f"ABSTAIN (the readers differ on {100 * rate:.1f}% of pairs, above 10%)"
    print(verdict)
    return 0


def main():
    args = sys.argv[1:]
    details = "--details" in args
    args = [a for a in args if a != "--details"]
    if len(args) == 2 and args[0] == "sheet":
        return sheet(args[1])
    if len(args) == 3 and args[0] == "score":
        return score(args[1], args[2], details)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
