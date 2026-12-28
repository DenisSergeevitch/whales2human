"""check.py : the numbers posted under #2564 on 25 December 2026, worked out again from the tables of this folder.

    python3 experiments/crowd-pace/from-sound/check.py          about half a minute, 5 GB of memory. numpy, pandas, scipy; no sound, no network

1. Rebuilds from tables/ what our programs read, in a temporary folder that is deleted at the end.
2. Runs the programs of programs/ that made the posted numbers, unchanged, and compares all they print with output/.
3. Puts each posted number beside the one that comes out now. The posted ones are typed below as they were posted. Some stand in more than one line.
   A few numbers of plan.md that were not posted are treated the same way and marked "not posted".
4. Works out some things that no program here prints, and says which posted numbers cannot be worked out from tables.
Ends with 1 if a typed number does not come out again. A line that differs from output/ is reported and does not change that."""
import csv
import gzip
import os
import pickle
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import numpy as np
    import pandas as pd
    import scipy  # noqa: F401  used by programs/crowds_score2.py
except ImportError as e:
    sys.exit(f"check.py needs numpy, pandas and scipy: {e}")
HERE = Path(__file__).resolve().parent
PAGE = HERE.parent
RECORDERS = ("384", "705")


def table(name):
    with gzip.open(HERE / "tables" / name, "rt", newline="") as f:
        return list(csv.DictReader(f))


def number(s):
    return float(s) if s else float("nan")


def rebuild(top):
    """tables/ to the files our programs read, in the places where they look for them"""
    crowd = top / "work" / "crowd"
    box = crowd / "box"
    box.mkdir(parents=True)
    os.symlink(PAGE.parents[1], top / "repo")
    for p in (HERE / "programs").glob("*.py"):
        shutil.copy(p, crowd)
    plain = top / "tables"
    plain.mkdir()
    for p in (HERE / "tables").glob("*.csv.gz"):
        shutil.copy(p, plain)
    (plain / "whales.csv").write_bytes(gzip.decompress((HERE / "tables" / "whales.csv.gz").read_bytes()))

    def dump(what, name):
        with open(box / name, "wb") as f:
            pickle.dump(what, f)

    recordings = {}
    for w in table("whales.csv.gz"):
        r = recordings.setdefault(w["recording"], dict(noise=float(w["noise"]), seconds=int(w["seconds"]), whales=[]))
        if w["interval"]:
            row = [None] * 13
            row[6], row[8], row[11] = float(w["bearing"]), w["steady"], float(w["snr"])
            r["whales"].append(dict(interval=float(w["interval"]), uneven=number(w["uneven"]), row=row))
    with open(HERE / "tables" / "recordings.csv", newline="") as f:
        repair = {r["name"].split("/")[-1][:-5] for r in csv.DictReader(f) if r["drawn_as"] == "one, added by the repair"}

    def tracks(name):
        out = {}
        for t in table(name):
            out.setdefault((t["recorder"], t["mix"]), []).append(dict(
                interval=float(t["interval"]), uneven=number(t["uneven"]), clicks=int(t["clicks"]), steady=int(t["steady"]),
                snr=float(t["snr"]), planted=float(t.get("share_planted", 0)), host=float(t["share_host"]), which=t["which"]))
        return out

    planned, empty = tracks("tracks.csv.gz"), tracks("empty-tracks.csv.gz")
    members, joined = {}, {}
    for t in table("crowd-tracks.csv.gz"):
        members.setdefault((t["recorder"], t["crowd"]), []).append(
            dict(interval=float(t["interval"]), uneven=number(t["uneven"]), member=int(t["member"])))
    for t in table("joined.csv.gz"):
        k = joined.setdefault((t["recorder"], t["mix"]), [])
        if t["interval"]:
            k.append(dict(interval=float(t["interval"]), none=t["unmatched"] == "1", of_host=float(t["share_from_host"])))
    dump([dict(mix=k, missing=False, tracks=v) for k, v in joined.items()], "after3.0.pkl")
    mixes, empties, crowds = table("mixes.csv.gz"), table("empty.csv.gz"), table("crowds.csv.gz")
    for r in RECORDERS:
        mine = {n: v for n, v in recordings.items() if n.startswith("AMAR" + r)}
        dump(dict(rec=mine), f"{r}-all.pkl")
        dump(dict(rec={n: v for n, v in mine.items() if n not in repair}), f"{r}.pkl")
        for rows, found, added, name in ((mixes, planned, "lone", f"mixes2-{r}.pkl"), (empties, empty, "added", f"empty-{r}.pkl")):
            dump([dict(mix=m["mix"], lone=m[added], host=m["host"], group=m["group"], noise=float(m["noise"]),
                       tracks=found.get((r, m["mix"]), [])) for m in rows if m["recorder"] == r], name)
        g = [c for c in crowds if c["recorder"] == r]
        dump([dict(crowd=int(c["crowd"]), tracks=members.get((r, c["crowd"]), [])) for c in g], f"crowds-{r}.0.pkl")
        with open(box / f"crowds-{r}.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow("crowd arm fold group whales members".split())
            w.writerows((c["crowd"], c["companions"], c["fold"], c["others"], len(c["members"].split()), c["members"]) for c in g)
    dump([(s["recording"][4:7], s["recording"], [int(s[f"times_{x}"]) for x in ("0.9", "1.0", "1.1", "1.2")])
          for s in table("stretched.csv.gz")], "slow.0.pkl")
    return crowd, box


# name of the output, program with what it is given, folder it runs in
RUNS = [
    ("score", "score3.py"), ("angle", "angle3.py"), ("after2", "after2.py"), ("after4", "after4.py"), ("after4-384", "after4.py 384"),
    ("after4-705", "after4.py 705"), ("repair_checks", "repair_checks.py"), ("after1", "after1.py"), ("after3", "after3.py read"),
    ("crowds", "crowds_score2.py"), ("crowds-first", "crowds_score.py"), ("empty", "empty.py read"), ("back", "back.py"),
    ("page_two", "page_two.py"), ("slow", "slow_read.py {repo}"), ("recount", "recount.py {tables}"),
    ("compare-384", "compare.py box/384.pkl AMAR384"), ("compare-705", "compare.py box/705.pkl AMAR705")]


def run_all(top, crowd, box):
    def run(item):
        name, words = item
        words = words.format(repo=top / "repo", tables=top / "tables").split()
        p = subprocess.run([sys.executable, str(crowd / words[0]), *words[1:]], cwd=crowd if words[0] == "compare.py" else box,
                           env={**os.environ, "PYTHONHASHSEED": "0"}, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"programs/{words[0]} stopped:\n{p.stderr}")
        return name, p.stdout
    with ThreadPoolExecutor(2) as pool:
        out = dict(pool.map(run, RUNS))
    # output/ keeps the three runs of after4.py and the two of compare.py in one file each. The lines with a verdict were taken out of the runs with one recorder
    one = [re.sub(r"(?m)^  (VERDICT|   by ).*\n", "", out[f"after4-{r}"]) for r in RECORDERS]
    joined = {**out, "after4": "".join([out["after4"], "\nAMAR384 ALONE\n", one[0], "\nAMAR705 ALONE\n", one[1]]),
              "compare": out["compare-384"] + out["compare-705"]}
    return out, {k: v for k, v in joined.items() if k[-4:] not in ("-384", "-705")}


NUMBER = re.compile(r"[-+]?\d+(?:,\d{3})*(?:\.\d+)?")
VERDICT = re.compile("explains|does not|undecided")
wrong, count = [], {True: 0, False: 0}


def numbers(text):
    return [x.replace(",", "") for x in NUMBER.findall(text)]


def show(what, posted, now, in_comment=True):
    """posted: as it was posted, or with in_comment=False as it stands in plan.md. now: a text or numbers. Equal if every number is the same to the decimals that were posted, and every verdict"""
    now = " ".join(now.split()) if isinstance(now, str) else ", ".join(f"{x:.6g}" for x in np.atleast_1d(now))
    p, n = numbers(posted), numbers(now)
    same = len(p) == len(n) and all(abs(float(a) - float(b)) <= 0.5000001 * 10 ** -len(a.partition(".")[2]) for a, b in zip(p, n))
    same = same and VERDICT.findall(posted) == VERDICT.findall(now)
    count[in_comment] += len(p)
    if not same:
        wrong.append(what)
    print(f"  {'same ' if same else 'OTHER'} {what}: {'posted' if in_comment else 'not posted, plan.md'} {posted} | now {now}")


def cut(text, start, end=None):
    text = text[text.index(start):]
    return text[:text.index(end)] if end else text


def line(text, label, nth=0):
    """what stands after the label, in the nth line that begins with it"""
    return [x.strip()[len(label):].strip() for x in text.splitlines() if x.strip().startswith(label)][nth]


def three(text, label, nth=0):
    """value and interval A, then the intervals B and C, without the names our programs give them"""
    return line(text, label, nth).replace("larger of two spreads ", "").replace("both at once ", "")


def verdicts(text, label):
    """the verdicts by A, B and C under a line, in the words of the comment"""
    x = [y.strip() for y in text.splitlines()]
    x = x[next(i for i, y in enumerate(x) if y.startswith(label)) + 1:][:3]
    return [("explains" if "explains" in y else "does not" if "does not" in y else "undecided", y.split("the page minus the bias ")[1]) for y in x]


def main():
    top = Path(tempfile.mkdtemp(prefix="crowd-pace-"))
    try:
        out, whole = run_all(top, *rebuild(top))
    finally:
        shutil.rmtree(top)
    print("PROGRAMS, unchanged, run on tables/. All that they print beside output/, line by line")
    for k, v in whole.items():
        a, b = v.splitlines(), (HERE / "output" / f"{k}.txt").read_text().splitlines()
        n = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
        print(f"  {k}.txt: " + ("the same" if not n else f"{n} of {len(b)} lines differ (the last decimals can, with another numpy)"))

    s = out["score"]
    a, e, o = cut(s, "ALL TRACKS", "EVEN TRACKS ONLY"), cut(s, "EVEN TRACKS ONLY", "By whales"), cut(s, "Other readings")
    print("\nTHE PLANNED NUMBER. By a fault of our plan it cannot decide the question: read README.md first")
    print("Change of the interval for each doubling of company, 98.33% intervals A (carries the verdict), B, C")
    main_, own, which, none, before, both, weigh = (
        "MAIN: bias for each doubling, others as the finder counts them", "a) intervals of planted whales that are found, against their own",
        "b) which planted whales are found, their known intervals", "b) tracks of no whale", "others as counted in the host before mixing",
        "tracks on the finder's count, known intervals on the count before mixing", "tracks of no whale weigh 1/(1 + whales of the host)")

    def row(what, posted, text, label, verdict="", nth=0):
        now = three(text, label, nth)
        if verdict:
            now += " " + ", ".join(v for v, _ in verdicts(text, label))
        show(what, f"{posted} {verdict}".strip(), now)

    x3 = "explains, explains, explains"
    row("Planned number", "-2.25% (-3.71 to -0.79) | (-3.06 to -1.45) | (-3.47 to -0.99)", a, main_, x3)
    show("  its two slopes", "-2.45%, -0.20%", line(a, "slope of the tracks found").split("%")[0] + "%, " + line(a, "slope of a perfect finder on the same mixes").split("%")[0] + "%")
    row("  part: added whales found, against their own interval", "+0.23% (-0.08 to +0.55) | (-0.06 to +0.53) | (-0.23 to +0.63)", a, own)
    row("  part: which added whales are found", "+0.38% (-0.53 to +1.29) | (-0.45 to +1.21) | (-0.55 to +1.41)", a, which)
    row("  part: unmatched tracks", "-2.85% (-4.53 to -1.17) | (-3.69 to -2.01) | (-4.05 to -1.71)", a, none)
    row("Only even tracks", "-1.96% (-3.41 to -0.50) | (-2.82 to -1.09) | (-3.19 to -0.67)", e, main_, x3)
    row("  part: added whales found, against their own interval", "+0.19% (-0.12 to +0.50) | (-0.11 to +0.49) | (-0.32 to +0.62)", e, own)
    row("  part: which added whales are found", "+0.51% (-0.48 to +1.51) | (-0.37 to +1.40) | (-0.52 to +1.61)", e, which)
    row("  part: unmatched tracks", "-2.64% (-4.24 to -1.04) | (-3.49 to -1.80) | (-3.86 to -1.42)", e, none)
    row("Others as counted before mixing", "-2.13% (-3.48 to -0.78) | (-2.90 to -1.36) | (-3.21 to -1.14)", a, before, x3)
    row("  even tracks", "-1.71% (-2.86 to -0.56) | (-2.48 to -0.94) | (-2.81 to -0.76)", e, before, x3)
    row("Tracks by the finder's count, intervals before mixing by the count before mixing", "-2.32% (-3.85 to -0.79) | (-3.18 to -1.46) | (-3.52 to -1.04)", a, both)
    row("  even tracks", "-2.01% (-3.54 to -0.48) | (-2.90 to -1.12) | (-3.34 to -0.58)", e, both)
    row("Unmatched tracks weigh 1/(1 + whales counted before mixing)", "-0.24% (-1.06 to +0.58) | (-0.95 to +0.47) | (-1.17 to +0.72)", a, weigh)
    row("  even tracks", "-0.20% (-1.11 to +0.72) | (-0.93 to +0.53) | (-1.20 to +0.81)", e, weigh)
    row("Groups weighted as in the page's table", "-2.15% (-3.59 to -0.72) | (-2.96 to -1.35) | (-3.37 to -0.92)", o, "main, groups weighted as in the page's table")
    row("AMAR384 alone", "-0.97% (-2.35 to +0.40) | (-1.91 to -0.04) | (-2.32 to +0.28)", o, "main, AMAR384 alone")
    row("AMAR705 alone", "-3.70% (-6.15 to -1.25) | (-5.07 to -2.33) | (-5.59 to -1.66)", o, "main, AMAR705 alone")
    row("Without the mixes of two recordings of one day", "318 mixes -2.28% (-3.77 to -0.79) | (-3.09 to -1.48) | (-3.47 to -1.05)", o, "main without the")
    row("Every track, the whales counted in the others too", "-3.11% (-5.50 to -0.73) | (-4.24 to -1.98) | (-4.60 to -1.56)", o, "every track of the mixes, the hosts' own whales too")
    row("  the same whales before mixing", "-2.74% (-4.96 to -0.52) | (-3.88 to -1.60) | (-4.13 to -1.30)", o, "the same whales as measured before mixing")
    row("  difference of the two", "-0.39% (-1.36 to +0.59) | (-1.18 to +0.41) | (-1.32 to +0.63)", o, "difference")
    d1, d2 = cut(out["angle"], "DIRECTIONS AS IN REAL RECORDINGS, planned", "DIRECTIONS AS IN REAL RECORDINGS, under"), cut(out["angle"], "DIRECTIONS AS IN REAL RECORDINGS, under", "By direction")
    row("Directions weighted as in real recordings", "-2.68% (-4.42 to -0.93) | (-3.70 to -1.65) | (-4.16 to -1.06)", d1, "main", x3)
    row("  even tracks", "-2.46% (-4.23 to -0.68) | (-3.60 to -1.31) | (-4.05 to -0.72)", d1, "even tracks", x3)
    row("Directions, under 6 degrees kept apart", "-2.56% (-4.32 to -0.80) | (-3.65 to -1.48) | (-4.13 to -0.93)", d2, "main", x3)
    row("  even tracks", "-2.43% (-4.22 to -0.63) | (-3.63 to -1.22) | (-4.12 to -0.65)", d2, "even tracks", x3)
    show("Page minus planned number, A, B, C", "-0.05% (-1.94 to +1.84), -0.05% (-1.49 to +1.40), -0.05% (-1.77 to +1.68)", ", ".join(x for _, x in verdicts(a, main_)))
    show("  even tracks", "-0.64% (-2.63 to +1.34), -0.64% (-2.25 to +0.96), -0.64% (-2.49 to +1.20)", ", ".join(x for _, x in verdicts(e, main_)))
    show("One added recording left out, one of the others", "-2.34 to -2.17%, -2.34 to -2.13%", ", ".join(re.findall(r"left out: ([-+\d.]+ to [-+\d.]+%)", line(o, "main with one lone whale"))))
    lo, hi = numbers(three(a, main_))[1:3]
    show("Interval to each side (0.45, later 0.35 was expected)", "1.46%", (float(hi) - float(lo)) / 2)
    p = out["page_two"]
    show("The page's slope on these two recorders, AMAR384, AMAR705", "-1.75% (-3.57 to -0.15), -1.36% (-3.83 to +0.79), -2.19% (-5.12 to +0.29)",
         ", ".join(line(p, f"all tracks   {k}").split("),")[0] + ")" for k in ("AMAR384 and AMAR705", "AMAR384  ", "AMAR705  ")))
    show("The page's share of uneven tracks there, with 0, 1, 2-3, 4-7 others", "12, 11, 17, 15%", ", ".join(re.findall(r"(\d+)% of", p)))

    print("\nEXPLORATORY, after the score")
    k, h = out["after4"], out["after2"]
    ka, ke = cut(k, "ALL TRACKS", "EVEN TRACKS"), cut(k, "EVEN TRACKS")
    label = "each measured against the counted whales of its host"
    row("Unmatched tracks against the whales counted in their recording", "+0.19% (-0.89 to +1.26) | (-0.57 to +0.94) | (-0.96 to +1.42)", ka, label, "undecided, does not, undecided")
    row("  even tracks", "+0.12% (-1.15 to +1.39) | (-0.77 to +1.01) | (-1.17 to +1.43)", ke, label, "undecided, undecided, undecided")
    show("  AMAR384 alone, AMAR705 alone", "+0.12% (-1.20 to +1.44), +0.28% (-1.45 to +2.01)", ", ".join(line(out[f"after4-{r}"], label).split(" |")[0] for r in RECORDERS))
    row("Unmatched tracks with the mean interval of the whales counted there", "-2.41% (-3.90 to -0.92) | (-3.23 to -1.58) | (-3.63 to -1.20)", ka, "each has the mean interval of the counted whales of its host")
    row("Without the unmatched tracks whose interval comes back (withdrawn)", "-0.03% (-0.84 to +0.78) | (-0.81 to +0.74) | (-0.98 to +0.97)", h, "without those that come back")
    row("Without any unmatched track", "+0.61% (-0.25 to +1.48) | (-0.17 to +1.40) | (-0.36 to +1.63)", h, "only planted whales")
    show("Unmatched tracks against the whales counted beside them: difference, tracks", "+0.1% (-2.6 to +3.4), 1,620 tracks", re.sub(r"95%, whole days drawn: | on.*", "", line(ka, "their interval against the counted whales of the same host:")))
    show("Unmatched tracks, of them left unchanged", "1,701, 81", ", ".join(numbers(ka.splitlines()[1])[:2]))
    show("Interval comes back with two other added whales; if two other tracks are enough", "1,249, 1,254", numbers(h.splitlines()[0])[1] + ", " + re.search(r"same host: (\d+)", out["after1"])[1])
    show("  by chance, against another recording of the group", "508 (341 to 643)", "{} ({} to {})".format(*re.search(r"(\d+) against another.*draws, (\d+) to (\d+)", out["after3"]).groups()), in_comment=False)
    print(f"        by chance, all tracks dealt out anew: posted about 500 to 970 for the two ways | now {re.search(r'by chance (\d+)', out['back'])[1]}, drawn by lot, so it moves by a few from run to run. Not counted as the same or another")
    show("Unmatched tracks that come back when click lists are joined without added noise", "206", re.search(r"within 3%\): (\d+)", out["after3"])[1])
    for name, f, posted in (("Only single recordings joined", "crowds", ("+0.25% (-0.03 to +0.53), +0.56% (+0.14 to +0.99), +0.06% (-0.31 to +0.43), +0.32% (-0.10 to +0.74) does not, does not", "+0.16% (-0.69 to +1.00), +0.64% (-0.52 to +1.79), -0.28% (-0.86 to +0.29), +0.15% (-0.57 to +0.87) undecided, does not")),
                            ("  the first, wrong count", "crowds-first", ("+0.20% (-0.10 to +0.51), +0.50% (+0.09 to +0.91) does not, does not", "+0.05% (-0.73 to +0.82), +0.51% (-0.53 to +1.56) undecided, does not"))):
        q = out[f]
        for x, y, z in zip(("by lot", "close directions"), (cut(q, "COMPANIONS BY LOT", "COMPANIONS FROM"), cut(q, "COMPANIONS FROM")), posted):
            v = [line(y, "bias for each doubling, whales as the finder counts them", i).split("  folds")[0] for i in (0, 1)]
            if f == "crowds":
                v += [line(y, "bias, by the true number of whales", i) for i in (0, 1)]
            show(f"{name}, {x}: all, even tracks" + ("; with the recordings joined as company: all, even" if f == "crowds" else ""), z,
                 ", ".join(v) + " " + ", ".join(line(y, "VERDICT by the rule of the plan:", i).split(";")[0] for i in (0, 1)))
    m = out["empty"]
    show("Empty recordings added: unmatched tracks for each mix, single ones, ratio, others", "0.251, 0.306, 0.82 (0.73 to 0.90), 179",
         "{}, {}, {} ({} to {}), {}".format(*re.search(r"([\d.]+) for each mix.*?(?:\d+ mixes, \d+, )([\d.]+),.*ratio ([\d.]+) \(95%: ([\d.]+) to ([\d.]+)", line(m, "all")).groups(), numbers(line(m, "all"))[0]))
    c = [[int(v) for v in re.search(r"added: (\d+) mixes, (\d+) tracks.*added: (\d+) mixes, (\d+),", line(m, g + " ")).groups()] for g in ("all", "1", "2-3", "4-8")]
    show("  counted by mix, tracks in mixes", "180 in 706, 1,063 in 4,174", f"{c[0][1]} in {c[0][0]}, {c[0][3]} in {c[0][2]}")
    show("  counted by mix, all, then with 1, 2-3 and 4-8 whales counted", "0.255, 0.255; 0.044, 0.077; 0.163, 0.202; 0.550, 0.540", "; ".join(f"{x[1] / x[0]:.4f}, {x[3] / x[2]:.4f}" for x in c))
    show("  ratio with 1 whale counted; tracks", "0.54 (0.00 to 0.80); 10", "{} ({} to {}); {}".format(*re.search(r"ratio ([\d.]+) \(95%: ([\d.]+) to ([\d.]+)", line(m, "1 ")).groups(), c[1][1]))
    show("  interval, noise added: empty, single", "0.541, 0.555 s; 3.5, 3.2 dB", "{0}, {2} s; {1}, {3} dB".format(*re.search(r"mean ([\d.]+) s, noise \+([\d.]+) dB.*, ([\d.]+) s, \+([\d.]+) dB", line(m, "all")).groups()))

    print("\nBY GROUP: 0, 1, 2-3, 4-8 whales counted in the recording added to")
    g = [line(cut(s, "By whales", "Other readings"), x + " ") for x in ("0", "1", "2-3", "4-8")]
    r = cut(out["repair_checks"], "1. INTERVAL", "2. GROUPS")
    r = [line(r, f"others {x} ") for x in ("0", "1", "2-3", "4-8")]

    def groups(what, posted, pattern, rows):
        show(what, posted, "; ".join(", ".join(re.search(pattern, x).groups()) for x in rows))

    groups("Mixes", "1,726; 2,108; 2,893; 2,267", r"planted found [\d.]+% of (\d+)", g)
    groups("Added whales found, %", "73.2; 73.3; 67.0; 52.6", r"planted found ([\d.]+)%", g)
    groups("  faster half, slower half", "71.1, 75.3; 71.3, 75.3; 64.5, 69.4; 48.5, 56.6", r"faster half ([\d.]+)%.*slower half ([\d.]+)%", g)
    groups("  of 0.8 s and over", "78.5; 78.2; 72.5; 58.2", r"0.8 s and over ([\d.]+)%", g)
    show("  missing", "27, 27, 33, 47%", [100 - float(re.search(r"planted found ([\d.]+)%", x)[1]) for x in g])
    groups("Tracks that match the added whale", "1,251; 1,582; 1,905; 1,215", r"^(\d+) tracks", r)
    groups("Their interval against the one before mixing, median %", "+0.91; +0.99; +1.12; +1.44", r"median ([-+\d.]+)%", r)
    groups("Over 2% off", "55.4; 55.7; 58.6; 62.1", r"percent: over 2% ([\d.]+)%", r)
    groups("Over 10% off, shorter, longer", "33, 76; 42, 86; 44, 115; 40, 92", r"over 10% [\d.]+%, (\d+) shorter (\d+) longer", r)
    groups("As first scored: logarithm over 0.02", "55.3; 55.3; 58.4; 61.8", r"off by over 2%: ([\d.]+)%", g)
    groups("  over 0.10, shorter, longer", "35, 75; 45, 80; 53, 103; 41, 83", r"over 10%: [\d.]+% \((\d+) shorter, (\d+) longer", g)
    groups("Uneven", "1.9; 3.2; 3.4; 5.6", r"uneven ([\d.]+)%", g)
    groups("Unmatched tracks", "58; 164; 417; 1,062", r"tracks of no whale (\d+)", g)
    groups("  share of the tracks scored, of all tracks", "4, 4; 9, 6; 18, 7; 47, 11", r"(\d+)% of the tracks scored, (\d+)% of all", [line(ke, f"others {x}:") for x in ("0", "1", "2-3", "4-8")])

    print("\nOTHER NUMBERS")
    x = [out[f"compare-{r}"] for r in RECORDERS]
    f = [[float(v) for v in re.search(r"^(\d+) recordings, whales published (\d+) mine (\d+) \| same number in (\d+) .*interval ([\d.]+)% ([\d.]+)% \| over 1%: (\d+) of (\d+)", y).groups()] for y in x]
    show("Unmixed: recordings; our whales for the page's", "765; 722 for 715, 657 for 660", "{:.0f}; {:.0f} for {:.0f}, {:.0f} for {:.0f}".format(f[0][0] + f[1][0], f[0][2], f[0][1], f[1][2], f[1][1]))
    show("  difference of the interval: medians, largest; whales over 1% off, of how many; recordings", "0.11, 0.25, 28%; 87 of 558, 112 of 500; 666", "{}, {}, {}%; {:.0f} of {:.0f}, {:.0f} of {:.0f}; {:.0f}".format(f[0][4], f[1][4], max(f[0][5], f[1][5]), f[0][6], f[0][7], f[1][6], f[1][7], f[0][3] + f[1][3]))
    y = out["repair_checks"]
    show("Groups weighted as in the page's table, the first way", "-2.10%", re.search(r"\(critic\): ([-+\d.]+)%", y)[1])
    show("Level above the noise, slower and faster half: AMAR384, AMAR705", "16.75, 15.7; 16.7, 15.7 dB", "; ".join(", ".join(re.search(r"both recorders [\d.]+ s: faster ([\d.]+), slower ([\d.]+)", line(y, f"AMAR{r},")).groups()[::-1]) for r in RECORDERS))
    show("Mixes that keep their weight in the reading by direction", "81 of 7,268", " of ".join(re.search(r"(\d+) of (\d+) mixes with", y).groups()))
    for arm, posted in (("lot", "232 of 2,196, 470 of 1,260, 539 of 660"), ("close", "387 of 2,196, 651 of 1,260, 602 of 660")):
        show(f"Joined with at least two recordings of one day, {arm}: 2, 3-4, 5-8 joined", posted, ", ".join(re.findall(r"\d+ of \d+", line(y, arm + ": others 0"))[1:]))
    for q, posted in (("2 whales", "31, 7, 24%"), ("3 to 4 whales", "38, 20, 46%"), ("5 to 8 whales", "43, 35, 65%")):
        show(f"A neighbour under 10 degrees away, {q}: real, lot, close", posted, ", ".join(re.findall(r"([\d.]+)%", line(y, q + ":"))))
    q = out["crowds"]
    q = [re.findall(r"of all tracks ([\d.]+)%", z) for z in (cut(q, "COMPANIONS BY LOT", "COMPANIONS FROM"), cut(q, "COMPANIONS FROM"))]
    show("Uneven share in joined recordings, lot and close: alone, 2, 3-4, 5-8", "0, 0; 2.2, 3.1; 4.9, 6.7; 10.0, 13.8", "; ".join(f"{i}, {j}" for i, j in zip(*q)))
    show("Fewer whales counted for each 1% slower; recordings", "0.54 (0.41 to 0.66); 665", "{1} ({2} to {3}); {0}".format(out["slow"].split()[0], *re.search(r"0.9 to 1.1: ([\d.]+)%.*95%: ([\d.]+) to ([\d.]+)", out["slow"]).groups()))
    show("  as a change for each doubling: these two recorders, all 22 (a model)", "-0.14, -0.17", ", ".join(re.findall(r"([-+\d.]+)% \(company, and slow", out["slow"])))
    show("  the first estimate", "-0.4", re.search(r"false slope ([-+\d.]+)%", out["slow"])[1])
    from_tables()
    print("""
POSTED, BUT NOT TO BE WORKED OUT FROM THESE TABLES
  Tests on made-up numbers before the score (a change of 2.3% put in comes out; A holds the truth in 95 to 99%): no output or only a part was kept (output/power.txt, noisy.txt).
  What was expected before the score (0.45%, 0.35%, 210 recordings, 11,000 mixes, a quarter missing): words of plan.md.
  Of the 201 candidates not added: 166 for the test with weaker clicks and 8 for too few others. Only their sum follows from the tables. Both stand in output/run384.txt and run705.txt.
  The intervals, the tracks and the shares themselves: they were measured in the sound.""")
    print(f"\n{count[True]} comparisons with posted numbers, {count[False]} with numbers of plan.md. " + ("All are the same." if not wrong else f"NOT the same in {len(wrong)} lines: " + "; ".join(x.strip() for x in wrong)))
    return bool(wrong)


def slope(x, y, w, r):
    """the page's slope (crowd.slope) with weights: log interval y on x, both centred within the recorder"""
    def centred(v):
        return v - (np.bincount(r, w * v) / np.bincount(r, w))[r]
    x, y = centred(x), centred(y)
    return 100 * np.expm1((w * x * y).sum() / (w * x * x).sum())


def from_tables():
    """written for this folder, straight from the tables"""
    print("\nWORKED OUT HERE, not by the programs above")
    m, t, w = (pd.read_csv(HERE / "tables" / f"{n}.csv.gz") for n in ("mixes", "tracks", "whales"))
    drawn = pd.read_csv(HERE / "tables" / "recordings.csv")
    drawn.index = drawn.name.str.split("/").str[-1].str[:-5]
    page = pd.read_csv(PAGE / "atlantic.csv.gz", dtype=dict(day=str))
    show("Mixes, single recordings, others", "8,994, 194, 399", [len(m), m.lone.nunique(), m.host.nunique()])
    show("Both added and added to", "23", len(set(m.lone) & set(m.host)))
    joined = pd.read_csv(HERE / "tables" / "crowds.csv.gz")
    alone = {x for x in joined.members if " " not in str(x)}
    show("Only single recordings joined: recordings, of them among the 194, joined groups of 2 to 8", "369, 194, 8,232", [len(alone), len(alone & set(m.lone)), (joined.others != "0").sum()])
    log = {n: np.log(v.interval.iloc[0]) for n, v in w[w.interval.notna()].groupby("recording")}
    counted = w[w.interval.notna()].groupby("recording").size().reindex(w.recording.unique(), fill_value=0)
    group = pd.cut(m.host.map(counted), [-1, 0, 1, 3, 99], labels=["0", "1", "2-3", "4-8"]).astype(str)
    show("Mixes in another column by our own count", "746", (group != m.group).sum())
    show("Unmatched tracks with under 5% of the added whale's clicks", "1,480", (t[t.which == "none"].share_planted < .05).sum())
    r = drawn[drawn.drawn_as != "development"].index
    ours, theirs = counted[counted.index.isin(r)], page[page.recording.isin(r)]
    r10 = drawn[drawn.drawn_as == "one, added by the repair"].index
    ours, theirs = ours[~ours.index.isin(r10)], theirs[~theirs.recording.isin(r10)]
    show("Unmixed without the 50 development recordings: ours for the page's", "674 for 665, 610 for 610", ", ".join(f"{ours[ours.index.str.startswith('AMAR' + k)].sum()} for {theirs.recording.str.startswith('AMAR' + k).sum()}" for k in RECORDERS))
    one = drawn[drawn.drawn_as.str.startswith("lone")].index
    even = w[w.interval.notna()].groupby("recording").uneven.max().reindex(one) < .1
    good = (counted[one] == 1) & even
    show("Candidates; not exactly one even whale in our run", "395, 27", [len(one), (~good).sum()])
    print(f"        not added for the other two reasons: posted 166 and 8, together 174 | now {good.sum() - m.lone.nunique()}, only the sum follows from the tables")
    show("Split of the faster and the slower half, s", "0.592", np.exp(np.median([log[n] for n in sorted(set(m.lone))])))
    e = pd.read_csv(HERE / "tables" / "empty.csv.gz")
    show("Single recordings, empty recordings added to each of the 179", "4 to 67, 2 to 4", "{} to {}, {} to {}".format(
        *(f(x.groupby("host").size()) for x in (m[m.host.isin(set(e.host))], e) for f in (min, max))))

    # the planned number by a second way, with the share of clicks that makes a track somebody's
    weight = 1 / m.groupby(["recorder", "lone", "group"]).mix.transform("size")
    at = pd.MultiIndex.from_frame(m[["recorder", "mix"]]).get_indexer(pd.MultiIndex.from_frame(t[["recorder", "mix"]]))
    rec = (m.recorder == 705).astype(int).values
    for share, posted in ((.5, "-2.25%"), (.3, "-1.95%"), (.7, "-2.71%")):
        planted = (t.share_planted >= share) & (t.share_planted >= t.share_host)
        none = ~planted & (t.share_host < share)
        k = (planted | none).values
        tracks = np.bincount(at, minlength=len(m))
        others = np.bincount(at, ~planted, len(m))
        found = slope(np.log2(tracks[at[k]]), np.log(t.interval.values[k]), weight.values[at[k]], rec[at[k]])
        perfect = slope(np.log2(1 + others), m.lone.map(log).values, weight.values, rec)
        show(f"A track is somebody's with {share:.0%} of its clicks: planned number", posted, 100 * ((1 + found / 100) / (1 + perfect / 100) - 1))

    print("""
THE LOSS BY THE WHALES OF THE RECORDING. Made for this folder on 25 December, after @abarsegov's count of the same loss was known. Not posted before
  Whales counted with the times stretched by 0.9, 1.0, 1.1; loss in % for each 1% slower, 95% by whole days. By the whales of the recording in the page's table""")
    s = pd.read_csv(HERE / "tables" / "stretched.csv.gz")
    page = page[page.recorder.isin(["bleAMAR384", "bleAMAR705"])].groupby("recording").size()

    def cls(n):
        return np.digitize(n, [1, 2, 3, 5])
    c, days = cls(s.recording.map(page).fillna(0)), np.unique(s.recording.str[4:16], return_inverse=True)[1]
    table_whales = np.bincount(cls(page), page, 5)
    by = np.stack([[np.bincount(days, s[k] * (c == j)) for j in range(5)] for k in ("times_0.9", "times_1.0", "times_1.1")])
    draws = np.random.default_rng(0).multinomial(by.shape[2], np.full(by.shape[2], 1 / by.shape[2]), 4000)
    x = np.concatenate([by.sum(2)[None], np.einsum("cgd,rd->rcg", by, draws)])

    def loss(a, b, first):
        return np.log(a / b) / np.log(1.1 / (.9, 1.)[first])

    def text(v):
        return f"{v[0]:.2f} ({np.percentile(v[1:], 2.5):.2f} to {np.percentile(v[1:], 97.5):.2f})"
    for j, name in ((1, "1 whale"), (2, "2 whales"), (3, "3 to 4"), (4, "5 or more")):
        print(f"  {name:9s} {(c == j).sum():3d} of our recordings, {(cls(page) == j).sum()} in the page's table; whales {', '.join(f'{v:.0f}' for v in x[0, :, j])}; loss 0.9 to 1.1: {text(loss(x[:, 0, j], x[:, 2, j], 0))}, 1.0 to 1.1: {text(loss(x[:, 1, j], x[:, 2, j], 1))}")
    z = table_whales[1:] * x[:, :, 1:] / x[:, 1:2, 1:]
    both = []
    for name, v in (("our recordings as they are", x), ("weighted to the whales of the page's table", z)):
        v = v.sum(2)
        both.append([loss(v[:, 0], v[:, 2], 0), loss(v[:, 1], v[:, 2], 1)])
        print(f"  {name}: loss 0.9 to 1.1: {text(loss(v[:, 0], v[:, 2], 0))}, 1.0 to 1.1: {text(loss(v[:, 1], v[:, 2], 1))}")
    long = s.recording.map(w.groupby("recording").seconds.first()).values >= 400
    v = np.stack([np.bincount(days, s[k] * long) for k in ("times_0.9", "times_1.0", "times_1.1")])
    v = np.concatenate([v.sum(1)[None], draws @ v.T])
    print(f"  without the {(~long).sum()} recordings of five minutes: loss 0.9 to 1.1: {text(loss(v[:, 0], v[:, 2], 0))}, 1.0 to 1.1: {text(loss(v[:, 1], v[:, 2], 1))}")
    print(f"  what the weighting changes: 0.9 to 1.1: {text(both[1][0] - both[0][0])}, 1.0 to 1.1: {text(both[1][1] - both[0][1])}")


if __name__ == "__main__":
    sys.exit(main())
