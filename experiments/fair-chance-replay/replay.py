"""Replay six set-aside tests with their own scorers and finish the T-1467 sheet for them.

python3 -B replay.py INPUTS [--out replay.csv]

Each published command runs unchanged. The script checks the published headline, takes the one
value per date that the page leaves out, and passes it to mde.py and score.py of T-1467.
INPUTS holds S01/sperm-whale-dialogues.csv, Assayag/roles.csv (S19A), S04/*.xls, S06/*.mat and
S82R/Results.xlsx. The scorers check SHA-256.
"""
import argparse
import csv
import io
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from datetime import date
from itertools import combinations, product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(EXP / "fair-chance"), str(EXP), str(EXP.parent / "tools")]
import encounters  # noqa: E402
import mde  # noqa: E402
import rejected_rhythm as rr  # noqa: E402
import score  # noqa: E402

NUM = r"([-+]?\d*\.?\d+(?:e[-+]\d+)?)"


def run(script, *args):
    done = subprocess.run([sys.executable, "-I", "-B", str(EXP / script), *map(str, args)],
                          capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"{script} stopped:\n{done.stderr}")
    return done.stdout


def find(pattern, text):
    """All numbers of the first match. No match is an error, never a blank."""
    hit = re.search(pattern, text, re.M)
    if not hit:
        raise SystemExit(f"output has no line like: {pattern}")
    return [float(x) for x in hit.groups()]


with encounters.DEFAULT.open(newline="") as f:
    DAYS = {view.split(":")[1][:3]: row[0] for view, row in encounters.index(csv.DictReader(f)).items()
            if view.startswith(("S19A:", "S04:"))}


def by_encounter(gains, days=3):
    """[(date or tag, gain)] to one mean gain per encounter: dates at most `days` apart are joined."""
    dated = sorted((DAYS[k[:3]] if len(k) < 8 else date.fromisoformat(k), g) for k, g in gains)
    groups = []
    for day, gain in dated:
        if not groups or (day - groups[-1][-1][0]).days > days:
            groups.append([])
        groups[-1].append((day, gain))
    return [mean(g for _, g in v) for v in groups]


def outside(name, gains):
    """The checks outside the sheet, by date and by encounter."""
    print(f"\n{name}, outside the sheet")
    for unit, v in (("dates", [g for _, g in gains]), ("encounters", by_encounter(gains))):
        print("  {} {}: {:.4g} ({:.4g} to {:.4g}), found 80% {:.4g}".format(len(v), unit, *mde.from_units(v)))


def recipient_latency(d, tmp):
    out = run("recipient_latency.py", d / "S01/sperm-whale-dialogues.csv")
    rows = re.findall(rf"^(20\S+) \| \d+ \| \S+ \| \S+ \| {NUM} \| {NUM} \| ", out, re.M)
    seen = (find(rf"held-out gain: {NUM}", out) + find(rf"unique recipient starts: {NUM}", out)
            + find(rf"fast coefficient: {NUM}", out))
    return ["0.046205", "127", "-0.669878"], seen, [(k, float(a), float(b)) for k, a, b in rows], None


def reverse_pace(d, tmp):
    out = run("reverse_pace.py", d)
    primary = out.split("Primary:")[1].split("within-REC")[0]
    rows = re.findall(rf"^  (20\d+) +\d+ +{NUM} +{NUM} ", primary, re.M)
    seen = (find(rf"gain {NUM}; positive dates {NUM}/6", primary)
            + find(rf"{NUM}/1000 >= observed", out) + find(rf"following\): gain {NUM}", out))
    return ["0.000245", "2", "886", "0.017739"], seen, [(k, float(a), float(b)) for k, a, b in rows], None


def phase_forecast(d, tmp):
    out = run("phase-forecast.py", d / "Assayag/roles.csv", d / "S04")
    part = out.split("development")[1].split("\nlater")[0]
    rows = re.findall(rf"^(\d{{3}}) \d+ {NUM} {NUM} {NUM} ", part, re.M)
    every = re.findall(rf"^(\d{{3}}) \d+ {NUM} {NUM} {NUM} ", out, re.M)
    outside("phase-forecast", [(k, float(b) - float(c)) for k, _, b, c in every])
    seen = find(rf"'scored': {NUM}", part) + find(rf"lag \(ms\) \[{NUM}, {NUM}, {NUM},", part)
    return ["54", "437", "374", "513"], seen, [(k, float(b), float(c)) for k, a, b, c in rows], None


def rejected_rhythm(d, tmp):
    text = io.StringIO()
    with redirect_stdout(text):
        rows = list(rr.read(d / "S82R/Results.xlsx"))
        gallery = [c for c in rows if c.day < "2010"]
        links = rr.compare("primary", [c for c in rows if c.day >= "2010" and c.rejected], gallery)
        rr.shuffle(links, gallery)
    out = text.getvalue()
    # The page's rival is its own shuffle: the lead expected once labels are shuffled in each block.
    blocks = defaultdict(list)
    for c in gallery:
        blocks[c.day, c.span // 10**6].append(c)
    rate = {k: mean(c.rejected for c in v) for k, v in blocks.items()}
    by, weight = defaultdict(list), Counter()
    size = Counter(t.day for t, _, _ in links)
    for t, a, b in links:
        lead = a.rejected - b.rejected
        by[t.day].append((lead, rate[a.day, a.span // 10**6] - rate[b.day, b.span // 10**6]))
        for c, sign in ((a, 1), (b, -1)):
            weight[c.key] += sign / size[t.day] / len(size)
    # Every placement the shuffle allows, to see the largest lead and the lead that gives p = .05.
    places = [list(map(sum, combinations([weight[c.key] for c in v], sum(c.rejected for c in v))))
              for v in blocks.values() if any(weight[c.key] for c in v)]
    leads = sorted(map(sum, product(*places)), reverse=True)
    pairs = [(k, mean(e for _, e in v), mean(o for o, _ in v)) for k, v in sorted(by.items())]
    seen = (find(rf"omit None cases dates shape span gap {NUM} {NUM} {NUM} {NUM} {NUM}", out)
            + find(rf"mean gap, exceed, p \S+ {NUM} {NUM}", out))
    expected = mean(e for _, e, _ in pairs)
    room = leads[0] - expected
    print(f"\nrejected-rhythm shuffle: {len(leads)} placements, expected lead {expected:.4f}, "
          f"p = .05 from {leads[len(leads) // 20 - 1] - expected:+.4f}, largest {room:+.4f}")
    # Here the value is a lead, so the gain is observed minus expected.
    return (["71", "20", "0.3463", "0.2065", "0.1398", "1618", "0.8095"], seen,
            [(k, -e, -o) for k, e, o in pairs], room)


def even_opening(d, tmp):
    first = run("response/dialogue.py", d, "--details", tmp)
    out = run("response/even.py", d, tmp).split("extra span")[0].split("dev position")[1]
    rows = re.findall(rf"^(\d{{3}}) \d+ {NUM} {NUM} {NUM} {NUM} ", out, re.M)
    seen = (find(rf"^position {NUM} moves", first)
            + find(rf"shared-gain \[{NUM}, {NUM}, {NUM}, {NUM},", out)
            + find(rf"same, shared moves {NUM} {NUM}", out)
            + find(rf"rotations >= {NUM}", first.split("\nposition")[1]))
    with open(tmp / "dev-position.csv", newline="") as f:
        by = defaultdict(list)
        for r in csv.DictReader(f):
            by[r["day"]].append(min(float(r["repeat"]), float(r["half"])))
    room = mean(float(r[4]) - mean(by[r[0]]) for r in rows)
    return (["256", ".003372", ".002541", ".002353", ".002300", "172", "83", "612"], seen,
            [(k, float(e), float(a)) for k, _, _, a, e in rows], room)


def coda_807(d, tmp):
    out = run("coda_807.py", d / "Assayag/roles.csv", d / "S06")
    rows = re.findall(rf"^day later main2 (\S+) \d+ {NUM} {NUM} {NUM} {NUM} ", out, re.M)
    seen = find(rf"^later main2 {NUM} {NUM} {NUM} {NUM} {NUM} {NUM} ", out)
    both = re.findall(rf"^day \w+ main2 (\S+) \d+ {NUM} {NUM} {NUM} {NUM} ", out, re.M)
    outside("coda-807", [(k, float(w) - float(o)) for k, w, _, _, o in both])
    # A rise, not an error: the gain is wearer minus other.
    return (["168", "5", "0.2146", "0.0000", "-0.1146", "0.2339"], seen,
            [(k, -float(o), -float(w)) for k, w, _, _, o in rows], None)


PAGES = {"recipient-latency": recipient_latency, "reverse-pace": reverse_pace,
         "phase-forecast": phase_forecast, "rejected-rhythm": rejected_rhythm,
         "even-opening": even_opening, "coda-807": coda_807}


def same(published, seen):
    if len(published) != len(seen):
        return False
    return all(abs(float(p) - s) <= .5000001 * 10 ** -len(p.partition(".")[2])
               for p, s in zip(published, seen))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    frozen, table = {**score.read(EXP / "fair-chance/first.csv"), **score.read(EXP / "fair-chance/corrected.csv")}, []
    for page, replay in PAGES.items():
        with tempfile.TemporaryDirectory() as tmp:
            published, seen, dates, room = replay(args.inputs, Path(tmp))
        old = frozen[page + ".md"]
        gains = [rival - own for _, rival, own in dates]
        effect, low, high, size = mde.from_units(gains)
        # Only cells the first reader had to leave empty, or took from rounded values, are filled.
        new = dict(old, effect=effect, low=low, high=high, mde=size, route="units")
        if not old["base"] and old["kind"] == "squared":
            new["base"] = mean(rival for _, rival, _ in dates)
        if len(gains) != int(old["units"]) or abs(effect - float(old["effect"])) > .02 * abs(size):
            raise SystemExit(f"{page}: the replay is not the comparison coded in T-1467")
        dropped = Counter()
        for i in range(len(gains)):
            _, l, h, s = mde.from_units(gains[:i] + gains[i + 1:])
            dropped[score.verdict(dict(new, low=l, high=h, mde=s))] += 1
        joined = by_encounter([(k, g) for (k, _, _), g in zip(dates, gains)])
        mid, l, h, s = mde.from_units(joined)
        left = [mde.from_units(joined[:i] + joined[i + 1:]) for i in range(len(joined))]
        apart = Counter(score.verdict(dict(new, low=b, high=c, mde=e)) for _, b, c, e in left)
        row = {"page": page, "headline": "same" if same(published, seen) else "DIFFERS",
               "published": " ".join(published), "replayed": " ".join(f"{x:.6g}" for x in seen),
               "dates": len(gains), "base": f"{float(new['base']):.6g}" if new["base"] else "",
               "effect": f"{effect:.6g}", "low": f"{low:.6g}", "high": f"{high:.6g}",
               "found_80": f"{size:.6g}", "plausible": f"{score.plausible(new):.6g}",
               "most_possible": f"{room:.6g}" if room is not None else "",
               "before": score.verdict(old), "verdict": score.verdict(new),
               "smaller_size": score.verdict(new, 0), "larger_size": score.verdict(new, 2),
               "drop_one_date": "; ".join(f"{v} {n}" for v, n in dropped.most_common()),
               "gain_per_date": " ".join(f"{k}:{g + 0.0:.6g}" for (k, _, _), g in zip(dates, gains)),
               "encounters": len(joined), "effect_by_encounter": f"{mid:.6g}", "low_by_encounter": f"{l:.6g}",
               "high_by_encounter": f"{h:.6g}", "found_80_by_encounter": f"{s:.6g}",
               "verdict_by_encounter": score.verdict(dict(new, low=l, high=h, mde=s)),
               "drop_one_encounter": "; ".join(f"{v} {n}" for v, n in apart.most_common())}
        table.append(row)
        frozen[page + ".md"] = {k: str(v) for k, v in new.items()}
        print(f"\n{page}")
        for k, v in list(row.items())[1:]:
            print(f"  {k:14s} {v}")
    print("\nT-1467 with these six rows, then also with its opened reports")
    for extra in ({}, score.read(EXP / "fair-chance/opened.csv")):
        codes = {**frozen, **{p: r for p, r in extra.items() if p[:-3] not in PAGES}}
        by, sizes = score.group(codes)
        print(" ", dict(Counter(v for x in by.values() for v in x)))
        least, most, word = score.reading(by, sizes)
        print("  no fair chance {:.1%} ({:.1%} to {:.1%}); with unclear {:.1%} ({:.1%} to {:.1%}); {}".format(
            *least, *most, word))
    if args.out:
        with args.out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, table[0], lineterminator="\n")
            w.writeheader()
            w.writerows(table)
    if any(r["headline"] != "same" for r in table):
        raise SystemExit("a headline differs")


if __name__ == "__main__":
    main()
