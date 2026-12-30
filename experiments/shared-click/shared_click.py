"""Which published results depend on what we do with one mark of S19A that stands in the rows of two whales?

  python3 shared_click.py make INPUTS OUT [seed]       OUT/whole, three changed versions (first, second, drop) and two controls (clicks, rows)
  python3 shared_click.py find OUT WORK all [part] [min]   run published commands on whole and, if they print what is published, on the others
  python3 shared_click.py draws SEEDS WORK part        one program on more draws, SEEDS/n made by `make INPUTS SEEDS/n n controls`, `... n apart`, `... n one` or `... n nudge`
  python3 verdicts.py WORK                             the verdicts of the flagged studies by their own plans, for every version and draw
  python3 shared_click.py lists OUT/drop               in a THROWAWAY checkout: rewrite the lists of line numbers of this repository for the version without the rows
  python3 shared_click.py refit OUT WORK drop [part]   there: the programs that read such a list, once more. The same two for OUT/rows in another checkout
  python3 shared_click.py table WORK                   sort the runs into WORK/results.csv, one row for each program in scope

Start it in the root of a checkout. INPUTS is the folder that ../tag-off/late_codas.py (#4389) describes: S19A is needed, the other files are
linked if they are there. The runner, its sandbox and its CAUTION are those of that program: `find` starts programs of this repository by many
authors. The sandbox closes the network and lets them write only to a folder made for this run. IT DOES NOT STOP THEM FROM READING. Run it only
in an isolated environment without credentials and private files. macOS, Python 3.12, numpy, scipy, pandas, openpyxl, scikit-learn, matplotlib.
What each version does, and what counts as changed, is in plan.md, which was written before any comparison. None of them restores the truth:
first, second and drop can take away a real click, and in `apart` and `one` the distance of the two clicks is drawn.
"""
import bisect
import csv
import hashlib
import io
import json
import os
import queue
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "tag-off"), str(HERE.parents[1] / "tools")]
import late_codas as lc  # noqa: E402
from shared_clicks import GAPS, marks, read, shared  # noqa: E402
audit = lc.audit

lc.LIMIT = float(os.environ.get("SHARED_LIMIT", 120))              # s for one run of one command
SEED = 2524
APART = 8.0                                                        # ms: marks of two whales nearer than this are too rare, see whose_click.py
MISSING = [74, 38, 48, 36, 12, 23, 4, 13, 9, 4]                    # how many are missing at 0 to 2 ms, 2 to 4 ms ... 18 to 20 ms, see there too
VERSIONS, CONTROLS = ("first", "second", "drop"), ("clicks", "rows")
S19A, S01, DOM = lc.S19A, lc.S01, "S01/DominicaCodas.csv"
TABLES = {S19A: "S19A", S01: "dialogues", DOM: "DominicaCodas"}    # their names in tools/coda-pairs.csv
NAMES = lc.NAMES | {S19A: (*lc.NAMES[S19A], "S19A/retagged.csv", "S19A/retag.csv", "S19A/S19A.csv", "S14/dswp-2014-2016-retagged-maor-2025.csv")}


# ---- the tables

def without(head, row, gone):
    """The row without the clicks in `gone` (from 0). Start, duration, count, gaps and pulse intervals follow, the coda types stay."""
    at, row, t = {k: n for n, k in enumerate(head)}, list(row), marks(head, row)
    keep = [k for k in range(len(t)) if k not in gone]
    new = [t[k] for k in keep]
    for k, name in enumerate(x for x in GAPS if x in at):
        same = k + 1 < len(keep) and keep[k + 1] == keep[k] + 1
        value = float(row[at[f"ICI{keep[k] + 1}"]]) if same else new[k + 1] - new[k] if k + 1 < len(new) else 0
        row[at[name]] = value
    row[at["nClicks"]] = str(int(float(row[at["nClicks"]])) - len(gone))
    if "TsTo" in at:
        row[at["TsTo"]] = repr(round(new[0], 4))
    row[at["Duration"]] = repr(round(new[-1] - new[0], 7))
    pulses = [f"IPI{k}" for k in range(1, 41) if f"IPI{k}" in at]
    left = [row[at[p]] for k, p in enumerate(pulses) if k not in gone]
    for p, x in zip(pulses, left + ["0.0"] * len(gone)):
        row[at[p]] = x
    for name in (x for x in GAPS if x in at):
        v = row[at[name]]
        row[at[name]] = v if isinstance(v, str) else repr(round(v, 7)) if v else "0.0" if pulses else "0"       # each table's own zero
    return row


def apart(head, rows, found, seed, one=False):
    """{row: {click: s to move it}} for the scenario that both whales clicked, a little apart. The marks of a shared click get one distance between
    0 and APART, drawn at random, half of it to each side of their middle, and a random order. The draw hangs on the seed and on the gaps of the two
    codas, so S19A and S01 get the same one, but for 8 of 419 rows whose gaps round differently in the two tables.
    With one=True, as the second tag shows it (a reviewer's version): one of the two codas, drawn at random, keeps its marks, and the marks of the
    other move by the whole distance to one side. The distance is drawn like the missing near marks, 0 to 20 ms"""
    at = {k: n for n, k in enumerate(head)}
    name = lambda n: " ".join(f"{float(rows[n][at[k]]):.4f}" for k in GAPS[:4])
    groups = []
    for m, j, n, k, _ in found:                                    # marks that hang together: a gap of 0 can put two of one row on one of the other
        near = [g for g in groups if g & {(m, j), (n, k)}]
        groups = [g for g in groups if g not in near] + [set().union({(m, j), (n, k)}, *near)]
    out, time = defaultdict(dict), {}
    for g in groups:
        first, *others = sorted({n for n, _ in g}, key=lambda n: (marks(head, rows[n])[0], n))
        where = {(n, k): time.setdefault(n, marks(head, rows[n]))[k] for n, k in g}
        middle = (min(where.values()) + max(where.values())) / 2
        rng = random.Random(f"{seed} {rows[first][at['Tag']] if 'Tag' in at else rows[first][at['REC']][:6]} {name(first)} {name(others[0])} {min(k for n, k in g if n == first)}")
        if one:
            k = rng.choices(range(len(MISSING)), MISSING)[0]
            far, side, moves = rng.uniform(2 * k, 2 * k + 2) / 1000, rng.choice((-1, 1)), rng.random() < .5
        else:
            half, side = rng.uniform(0, APART) / 2000, rng.choice((-1, 1))
        for (n, k), t in where.items():
            own = [x for (q, _), x in where.items() if q == n]     # marks of one row keep their distance to each other
            shift = (side * far if (n == first) == moves else 0) if one else (side if n == first else -side) * half
            out[n][k] = middle + shift + t - sum(own) / len(own) - t
    return out


def nudge(draws, seed):
    """The control for `apart`: the clicks that two draws of the control `clicks` take out, each moved by 0 to APART / 2 to one side"""
    rng, all_of = random.Random(f"nudge {seed}"), defaultdict(set)
    for clicks in draws:
        for n, gone in clicks.items():
            all_of[n] |= gone
    return {n: {k: rng.choice((-1, 1)) * rng.uniform(0, APART) / 2000 for k in sorted(gone)} for n, gone in sorted(all_of.items())}


def moved_marks(head, row, shift):
    """The row with some clicks moved. Start, duration, gaps follow, and a pulse interval stays with its click if two change places"""
    at, row, old = {k: n for n, k in enumerate(head)}, list(row), marks(head, row)
    new = sorted((t + shift.get(k, 0), k) for k, t in enumerate(old))
    for i, name in enumerate([x for x in GAPS if x in at][:len(new) - 1]):
        (a, j), (b, k) = new[i], new[i + 1]
        if k != j + 1 or j in shift or k in shift:
            row[at[name]] = repr(round(b - a, 7))
    if "TsTo" in at:
        row[at["TsTo"]] = repr(round(new[0][0], 4))
    row[at["Duration"]] = repr(round(new[-1][0] - new[0][0], 7))
    pulses = {i: row[at[f"IPI{k + 1}"]] for i, (_, k) in enumerate(new) if f"IPI{k + 1}" in at}
    for i, x in pulses.items():
        if f"IPI{i + 1}" in at:
            row[at[f"IPI{i + 1}"]] = x
    return row


def history(head, old, new, cut, gone):
    """The columns that point to other codas. Each keeps the partner that the authors gave it, with the new times: CI and CB are its start less
    the end of this coda, and a pair that no longer overlaps moves to the column of those that do not. Row numbers skip the dropped rows."""
    at = {k: n for n, k in enumerate(head)}
    if "CI" not in at:
        return
    kept = [n for n in range(len(old)) if n not in gone]
    place = {n: k for k, n in enumerate(kept)}
    t = [float(r[at["TsTo"]]) for r in old]
    end = [float(r[at["TsTo"]]) + float(r[at["Duration"]]) for r in old]
    start2 = {n: float(new[n][at["TsTo"]]) for n in kept}
    pairs = [k for k in at if k.endswith("overlap_pair")]
    for n in kept:
        r = new[n]
        for name in ("CI", "CB"):
            if old[n][at[name]]:
                s = end[n] + float(old[n][at[name]])
                partner = next((k for k in range(n + 1, min(n + 400, len(old))) if old[k][at["Tag"]] == old[n][at["Tag"]] and abs(t[k] - s) < 2e-4 and
                                (old[k][at["Whale"]] == old[n][at["Whale"]]) == (name == "CI")), None)
                if partner in gone:
                    r[at[name]] = ""
                elif partner is not None and (n in cut or partner in cut):
                    r[at[name]] = repr(start2[partner] - float(r[at["TsTo"]]) - float(r[at["Duration"]]))
        for name in pairs:
            if old[n][at[name]]:
                k = int(float(old[n][at[name]]))
                if not gone and not {n, k} & cut:
                    continue
                r[at[name]] = ""
                if k in gone:
                    r[at["pair_category"]] = ""
                    continue
                back = "reverse_" if name.startswith("reverse_") else ""
                over = start2[k] < float(r[at["TsTo"]]) + float(r[at["Duration"]])
                to = back + ("overlap_pair" if over else "non_overlap_pair")
                r[at[to]], r[at["pair_category"]] = f"{place[k]}.0", to
        if gone:
            for name in ("past_codas", "codas_history"):
                r[at[name]] = str([place[k] for k in json.loads(old[n][at[name]]) if k in place])


def write(lines, rows, new, gone):
    out = [lines[0]]
    for n, line in enumerate(lines[1:]):
        if n in gone:
            continue
        if new[n] != rows[n]:
            b = io.StringIO()
            csv.writer(b, lineterminator="\r\n" if line.endswith("\r\n") else "\n").writerow(new[n])
            line = b.getvalue()
        out.append(line)
    return "".join(out).encode("utf-8", "surrogateescape")


def remarked(head, rows, found):
    """{version: (clicks to take out of each row, rows to drop)} for a table with a clock"""
    at = {k: n for n, k in enumerate(head)}
    wears = lambda n: rows[n][at["Focal"]] == "1.0" if "Focal" in at else rows[n][at["Whale"]] == "1"
    first, second, wearer = defaultdict(set), defaultdict(set), defaultdict(set)
    for m, j, n, k, _ in found:
        first[n].add(k)                                            # the click stays with the coda that starts first
        second[m].add(j)
        (wearer[m].add(j) if wears(n) and not wears(m) else wearer[n].add(k))                       # chosen after the plan
    return dict(first=(first, set()), second=(second, set()), drop=({}, {x for f in found for x in (f[0], f[2])}), wearer=(wearer, set()))


def changes(head, rows, seed=SEED):
    """{version: (clicks to take out of each row, rows to drop)}"""
    found, pairs = shared(head, rows)
    at = {k: n for n, k in enumerate(head)}
    out = remarked(head, rows, found)
    first, second, touched = out["first"][0], out["second"][0], out["drop"][1]
    rng = random.Random(seed)
    over = sorted({x for p in pairs for x in p} - touched)
    clicks, taken = defaultdict(set), set()
    for m, n in sorted({(f[0], f[2]) for f in found}):             # a control for each pair: the same places in a coda that shares none
        row, gone = rng.choice([(m, second[m]), (n, first[n])])
        size = len(marks(head, rows[row]))
        fits = [x for x in over if x not in taken and rows[x][at["Tag"]] == rows[row][at["Tag"]] and len(marks(head, rows[x])) == size] or \
               [x for x in range(len(rows)) if x not in taken | touched and rows[x][at["Tag"]] == rows[row][at["Tag"]] and len(marks(head, rows[x])) == size] or \
               [x for x in range(len(rows)) if x not in taken | touched and len(marks(head, rows[x])) == size] or \
               [x for x in range(len(rows)) if x not in taken | touched and len(marks(head, rows[x])) > max(gone) + 2]
        x = rng.choice(fits)
        taken.add(x)
        clicks[x] = set(gone)
    lost = set()
    for tag, number in sorted(Counter(rows[x][at["Tag"]] for x in touched).items()):
        near = [x for x in over if rows[x][at["Tag"]] == tag]
        rest = [x for x in range(len(rows)) if rows[x][at["Tag"]] == tag and x not in touched and x not in set(near)]
        rng.shuffle(near), rng.shuffle(rest)
        lost |= set((near + rest)[:number])
    return dict(whole=({}, set()), **out, clicks=(clicks, set()), rows=({}, lost)), found, pairs


def twins(head, rows, other, others):
    """{row of S19A: row of the other table} for the same coda, if all its gaps agree"""
    at, to = ({k: n for n, k in enumerate(h)} for h in (head, other))
    gaps = [k for k in GAPS if k in to]
    if "codaNUM2018" in to:
        place = {r[to["codaNUM2018"]].split(".")[0]: n for n, r in enumerate(others)}
        found = {n: place.get(r[at["codaNUM2018"]].split(".")[0]) for n, r in enumerate(rows)}
    else:
        place = defaultdict(list)
        for n, r in enumerate(others):
            place[r[to["REC"]][:6], *(round(float(r[to[k]]), 5) for k in gaps[:4])].append(n)
        found = {}
        for n, r in enumerate(rows):
            near = place.get((r[at["Tag"]], *(round(float(r[at[k]]), 5) for k in gaps[:4])), [])
            found[n] = min(near, key=lambda k: abs(float(others[k][to["TsTo"]]) - float(r[at["TsTo"]])), default=None)
    alike = lambda r, s: all(abs(float(r[at[k]] or 0) - float(s[to[k]] or 0)) < 2e-5 for k in gaps) and float(r[at["nClicks"]]) == float(s[to["nClicks"]])
    return {n: k for n, k in found.items() if k is not None and alike(rows[n], others[k]) and int(float(rows[n][at["nClicks"]])) <= len(gaps) + 1}


def make(inputs, out, seed=SEED, kinds=""):
    """With kinds="controls" only the two controls, for more draws of them. "wearer", "apart", "one" and "nudge" were added after the plan, see its notes"""
    inputs, out = Path(inputs).resolve(), Path(out).resolve()
    found = {f.name: f for f in sorted(inputs.rglob("*")) if f.is_file()}
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty: name a new folder")
    raw = {name: found[Path(name).name].read_bytes() for name in (S19A, S01, DOM) if Path(name).name in found}
    head, rows, lines = read(raw[S19A])
    versions, clicks, pairs = changes(head, rows, int(seed))
    print(len({(f[0], f[2]) for f in clicks}), "pairs share a click, beside", len(pairs), "pairs that overlap,", len(clicks), "clicks,",
          len({x for f in clicks for x in (f[0], f[2])}), "of", len(rows), "rows")
    others = {name: read(raw[name]) for name in raw if name != S19A}
    same = {name: twins(head, rows, t[0], t[1]) for name, t in others.items()}
    own = {name: remarked(t[0], t[1], shared(t[0], t[1])[0]) for name, t in others.items() if "TsTo" in t[0]}
    moves = dict(apart={S19A: apart(head, rows, clicks, seed)}, one={S19A: apart(head, rows, clicks, seed, True)},
                 nudge={S19A: nudge([changes(head, rows, int(seed) + k)[0]["clicks"][0] for k in (0, 100)], seed)})
    versions |= dict.fromkeys(moves, ({}, set()))
    for move in moves.values():
        move |= {name: {k: move[S19A][n] for n, k in same[name].items() if n in move[S19A]} for name in others}
    for kind in ("apart", "one"):
        moves[kind] |= {name: apart(t[0], t[1], shared(t[0], t[1])[0], seed, kind == "one") for name, t in others.items() if name in own}
    for kind, (gone, lost) in versions.items():
        if kind not in dict(controls=CONTROLS, wearer=["wearer"], apart=["apart"], one=["one"], nudge=["nudge"]).get(kinds, ("whole", *VERSIONS, *CONTROLS)):
            continue
        sums, away_from = {}, {}
        for name in raw:
            if kind == "whole":
                new = raw[name]
            elif kind in moves:
                move = moves[kind]
                h, r2, l2 = (head, rows, lines) if name == S19A else others[name]
                now = [moved_marks(h, r, move[name][n]) if n in move[name] else list(r) for n, r in enumerate(r2)]
                history(h, r2, now, set(move[name]), set())
                new = write(l2, r2, now, set())
                print(kind, name, sum(map(len, move[name].values())), "marks moved in", len(move[name]), "rows")
            elif name == S19A:
                changed = [without(head, r, gone[n]) if n in gone else list(r) for n, r in enumerate(rows)]
                history(head, rows, changed, set(gone), lost)
                new, count = write(lines, rows, changed, lost), sum(a != b for a, b in zip(changed, rows))
                away_from["S19A"] = sorted(n + 2 for n in lost)
                print(kind, name, sum(map(len, gone.values())), "clicks taken out of", len(gone), "rows,", len(lost), "rows dropped,", count, "rows differ")
            else:
                h, r2, l2 = others[name]
                here = {same[name][n]: g for n, g in gone.items() if n in same[name]}
                away = {same[name][n] for n in lost if n in same[name]}
                if name in own and kind in own[name]:              # S01 has a clock, so its own pairs count
                    here, away = own[name][kind]
                now = [without(h, r, here[n]) if n in here else r for n, r in enumerate(r2)]
                new = write(l2, r2, now, away)
                away_from[TABLES[name]] = sorted(n + 2 for n in away)
                print(kind, name, len(here), "rows changed,", len(away), "rows dropped")
            for to in (name, *NAMES[name]):                     # one file under all the names that programs use
                (out / kind / to).parent.mkdir(parents=True, exist_ok=True)
                if to == name:
                    (out / kind / to).write_bytes(new)
                elif not (out / kind / to).exists():
                    os.link(out / kind / name, out / kind / to)
            for h in ("sha256", "sha1", "md5"):
                sums[hashlib.new(h, new).hexdigest()] = hashlib.new(h, raw[name]).hexdigest()
        taken = {Path(x).name for name in raw for x in (name, *NAMES[name])}
        for f in found.values():
            if f.name not in taken:
                for to in (out / kind / f.relative_to(inputs), out / kind / f.name, *([out / kind / "S06" / f.name] if "prh" in f.name else [])):
                    to.parent.mkdir(parents=True, exist_ok=True)
                    if not to.exists():
                        to.symlink_to(f)
        if kind != "whole":
            (out / kind / "sums.json").write_text(json.dumps(sums))
            (out / kind / "lost.json").write_text(json.dumps(away_from))      # {table: lines that this version does not have}, for `lists`


# ---- lists of line numbers. Without the rows, every later line has another number, so a list in this repository points at wrong rows

LINED = {"tools/coda-pairs.csv": ("line", "other_line", "click_twice"), "experiments/dive-events.csv": ("dialogue_row",),
         "experiments/paired-starts.csv": ("earlier", "later"),
         "experiments/galapagos-ocean/extensions/dominica/retag_context.csv": ("row",)}
TABLE_OF = {"experiments/dive-events.csv": "dialogues", "experiments/paired-starts.csv": "dialogues"}       # else the column `table` says it, or it is S19A
LISTED = {"experiments/" + x for x in (                            # programs that open one of them on the published table, found with an audit hook on `open`
    "arrival-order/check.py count-bursts/bursts.py count-bursts/returns.py foreign-history/score.py gap-order-motion/cohort.py glide-return/run.py ipi_roles.py "
    "issue-history/run.py pace-reset/check.py paired_stay_check.py posture-once/replay.py pulse-turn/replay.py reply-deadlines/score.py role_delta/compare.py "
    "roll-return/score.py shared-anchors/anchors.py shared-anchors/coverage.py stretch-change/score.py turns_long.py turns_long_check.py turns_onset_check.py "
    "w01-entry/run.py which-side/score.py").split()}
UNREAD = {"experiments/" + x for x in (                            # their published command prints numbers of the page but opens none of the tables, found alike
    "california_second_look.py pacific-fast-start/compare.py pitch_delay.py recent_source.py third-extension/test_bounds.py track-gap/limits_lp.py "
    "width-guard/check.py").split()}
CODE = {                                                           # line numbers that stand in a program itself and decide which calls it scores
    "experiments/stretch-change/score.py": ("FAULTS = {52, 129, *range(901, 905), *range(3785, 3789), 3800, 3801}",
                                            (52, 129, *range(901, 905), *range(3785, 3789), 3800, 3801), "FAULTS = {%s}"),
    "experiments/w01-entry/run.py": ("select(path, (52, 129))", (52, 129), "select(path, (%s))")}


def renumbered(text, columns, lost, table):
    """A list of line numbers for a table without the lines in lost = {table: sorted lines}. An entry goes if one of its lines is gone"""
    head, *rows = csv.reader(io.StringIO(text))
    at, kept = {k: n for n, k in enumerate(head)}, []
    for r in rows:
        gone = lost[r[at["table"]] if "table" in at else table]
        lines = {c: int(r[at[c]]) for c in columns if r[at[c]].isdigit()}
        if not set(lines.values()) & set(gone):
            for c, x in lines.items():
                r[at[c]] = str(x - bisect.bisect_left(gone, x))
            kept.append(r)
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows([head, *kept])
    return b.getvalue()


def lists(version):
    """Rewrite these lists in the checkout where it is started, so that they fit OUT/drop or OUT/rows. ONLY IN A THROWAWAY CHECKOUT (git worktree add).
    A program that checks the sum of a list gets that of the published one, as with the tables"""
    version = Path(version).resolve()
    lost, sums = (json.loads((version / f"{x}.json").read_text()) for x in ("lost", "sums"))
    committed = lambda f: subprocess.run(["git", "show", f"HEAD:{f}"], capture_output=True, check=True).stdout
    for f, columns in LINED.items():
        old = committed(f)
        new = renumbered(old.decode(), columns, lost, TABLE_OF.get(f, "S19A")).encode()
        Path(f).write_bytes(new)
        for h in ("sha256", "sha1", "md5"):
            sums[hashlib.new(h, new).hexdigest()] = hashlib.new(h, old).hexdigest()
        print(f, old.count(b"\n") - 1, "entries,", new.count(b"\n") - 1, "kept")
    for f, (text, numbers, form) in CODE.items():
        old = committed(f).decode()
        if old.count(text) != 1:
            sys.exit(f"{f} no longer holds {text}")
        new = [n - bisect.bisect_left(lost["S19A"], n) for n in numbers if n not in lost["S19A"]]
        Path(f).write_text(old.replace(text, form % "".join(f"{n}, " for n in new)))
        print(f, len(numbers), "lines,", len(new), "kept")
    (version / "sums.json").write_text(json.dumps(sums))
    (version / "fit.json").write_text(json.dumps(files_now()))


def files_now():
    return {f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in (*LINED, *CODE)}


def refit(out, work, kind, part=""):
    """The programs of LISTED once more on one version, in a checkout where `lists` was run for it. The runs go to WORK/fit, and `table` prefers them"""
    out, work = Path(out).resolve(), Path(work).resolve()
    if not (out / kind / "fit.json").exists() or json.loads((out / kind / "fit.json").read_text()) != files_now():
        sys.exit(f"the lists of this checkout do not fit {out / kind}: run `lists` for it first")
    (work / "fit").mkdir(exist_ok=True)
    w = Path(tempfile.mkdtemp(prefix="f-", dir=work))
    (w / "box/home").mkdir(parents=True)
    names, whole = {}, {}
    for found, k in ((names, kind), (whole, "whole")):
        for x in sorted((out / k).rglob("*")):
            found.setdefault(x.name, x)
    for program, page, line, steps, k in (job for job in commands(work, {}) if job[0] in LISTED and part in job[0]):
        to, printed = w / "box/OUT", ""
        shutil.rmtree(to, ignore_errors=True)
        to.mkdir()
        for s in chain(steps, k, whole):
            run, printed = lc.once(s, out / kind, names, to, w, printed)
        (work / "fit" / f"{kind}-{hashlib.sha1(program.encode()).hexdigest()[:12]}.json").write_text(json.dumps(dict(program=program, runs={kind: run})))
        print(kind, program, run["code"], last(run) if run["code"] else "", flush=True)


# ---- which programs

READS = re.compile(r"17b37605|retag|S19A|dswp-2014")
CLICKS = re.compile(r"ICI|Duration")
VOICES = re.compile(r"overlap|(?:other|another|second|different|two|both)[ _-](?:voice|whale|caller)|\brepl(?:y|ies)\b|\banswer|\bturns?\b|chorus|duet|\bpartner|"
                    r"interrupt|simultaneous|\bjoin(?:s|ed|ing)?[ _-](?:in|coda|call|the)", re.I)
GUARDS = re.compile(r"shared?[ _-](?:a[ _-])?(?:click|mark)|same[ _-](?:click|mark)\b|coda-shared-click|marks?[ _-]in[ _-]both", re.I)
LISTS = re.compile(r"coda[_-]pairs")                              # joins the table with a list of line numbers, see LINED


OURS = "experiments/tag-off/", "experiments/shared-click/", "tools/shared_clicks.py", "tools/test_shared_clicks.py"


def scope():
    """{program: (its own text or an import speaks of shared clicks, joins by line numbers)} for all that read S19A and its clicks and speak
    of more than one voice in their own text"""
    text = {f: Path(f).read_text(errors="replace") for f in audit.tracked("*.py") if not f.startswith(OURS)}
    named, uses = defaultdict(list), defaultdict(set)
    for f in text:
        named[Path(f).stem].append(f)
    for f, s in text.items():
        for m in re.finditer(r"^[ \t]*(?:from[ \t]+([\w.]+)[ \t]+import|import[ \t]+([\w., ]+))", s, re.M):
            for n in re.split(r"[, ]+", m[1] or m[2]):
                same = named.get(n.split(".")[-1], [])
                uses[f].update(g for g in same if len(same) == 1 or Path(g).parent == Path(f).parent)
    has = {f: [bool(x.search(s)) for x in (READS, CLICKS, GUARDS, LISTS)] for f, s in text.items()}
    out, count = {}, Counter()
    for f in text:
        whole, new = {f}, {f}
        while new := {g for x in new for g in uses[x]} - whole:
            whole |= new
        reads, clicks, guards, lists = (any(has[x][k] for x in whole) for k in range(4))
        voices = bool(VOICES.search(text[f]))
        count["read S19A"] += reads
        count["and its clicks"] += reads and clicks
        count["and speak of more than one voice"] += reads and clicks and voices
        if reads and clicks and voices:
            out[f] = guards, lists
    print("programs on main:", len(text), dict(count), "of these with a word on shared clicks:", sum(v[0] for v in out.values()))
    return out


def commands(work, wanted):
    """[(program, page, line, steps, number of the step)], the first published command of each program, kept in WORK/commands.json"""
    f = work / "commands.json"
    if not f.exists():
        todo, taken = [], set()
        for page, line, steps in audit.blocks(set(wanted), set(audit.tracked("*.py")))[0]:
            for k, s in enumerate(steps):
                if s["program"] in wanted and s["program"] not in taken and not {"--self-test", "--test", "--selftest"} & set(s["given"]):
                    taken.add(s["program"])
                    todo.append((s["program"], page, line, steps, k))
        f.write_text(json.dumps(todo))
    return json.loads(f.read_text())


# ---- running them

def chain(steps, k, names):
    """The step and those before it whose files it reads (from late_codas.py)"""
    need = [k]
    for i in range(k - 1, -1, -1):
        made = [(audit.tail(steps[j]) - set(names)) & audit.tail(steps[i]) for j in need]
        if any(made) or steps[need[-1]]["stdin"] == "|" and i == need[-1] - 1:
            need.append(i)
    return [steps[i] for i in reversed(need)]


def moved(runs, name):
    return any(runs["whole"][x] != runs[name][x] for x in ("out", "files", "code"))


def find(out, work, which="all", part="", minutes="60"):
    """`whole`: only the published table. `all`: each program on the published table and, if it prints what is published, on the changed ones"""
    out, work, end = Path(out).resolve(), Path(work).resolve(), time.time() + 60 * float(minutes)
    (work / "runs").mkdir(parents=True, exist_ok=True)
    if not (work / "scope.json").exists():
        (work / "scope.json").write_text(json.dumps(scope()))
    todo = commands(work, json.loads((work / "scope.json").read_text()))
    result = pages(work, {job[0]: job[1] for job in todo})
    kinds = ("whole", *VERSIONS, *CONTROLS)
    names = {k: {} for k in kinds}
    for k, found in names.items():
        for f in sorted((out / k).rglob("*")):
            found.setdefault(f.name, f)
    at = lambda job: work / "runs" / f"{hashlib.sha1(job[0].encode()).hexdigest()[:12]}.json"
    before = {r["program"]: r["answer"] for r in csv.DictReader(open(HERE.parent / "tag-off/late-codas.csv"))}

    def rank(job):
        """Those that ran on the published table in under 30 s, the fastest first, then the new ones, first those that ran in T-4389 and last those without
        input there, then the slow ones"""
        x = before.get(job[0], "")[:3]
        sec = json.loads(at(job).read_text())["sec"]["whole"] if at(job).exists() else 30
        return sec, {"": 1, "too": 2, "inp": 3}.get(x, 0), next((n for n, d in enumerate(lc.PLACES) if result[job[0]].startswith(d)), 3)

    def done(job):
        if not at(job).exists():
            return False
        runs = json.loads(at(job).read_text())["runs"]
        return which == "whole" or "rows" in runs or bool(first_stage(job[0], result[job[0]], runs["whole"])[0])
    todo = sorted((job for job in todo if part in job[0] and not done(job)), key=rank)
    jobs, lock = queue.Queue(), threading.Lock()
    for job in todo:
        jobs.put(job)
    print(jobs.qsize(), "programs to run", flush=True)

    def one(w, program, page, line, steps, k):
        old = json.loads(at((program,)).read_text()) if at((program,)).exists() else dict(program=program, page=page, line=line, runs={}, sec={})
        runs, sec, to = old["runs"], old["sec"], w / "box/OUT"
        for name in (*kinds, "again"):
            if name in runs or name == "again" and not any(moved(runs, x) for x in kinds[1:]):
                continue
            if name == "first" and (which == "whole" or first_stage(program, result[program], runs["whole"])[0]):
                break
            if to.resolve() != to:
                raise RuntimeError(f"a program put a link in the place of {to}")
            shutil.rmtree(to, ignore_errors=True)                  # w is new, so this can only be the output of the version before
            to.mkdir()
            root, printed, start = out / ("whole" if name == "again" else name), "", time.time()
            for s in chain(steps, k, names["whole"]):
                try:
                    runs[name], printed = lc.once(s, root, names[root.name], to, w, printed)
                except (OSError, RuntimeError) as e:
                    runs[name] = dict(code="stdin", out="", err=repr(e), files={}, args="")
            sec[name] = round(time.time() - start, 1)
        (w / "done.json").write_text(json.dumps(old))
        os.replace(w / "done.json", at((program,)))                # whole or not at all, so that `table` can run beside this

    def worker(i):
        w = Path(tempfile.mkdtemp(prefix=f"w{i}-", dir=work))      # never a folder that was there before
        (w / "box/home").mkdir(parents=True)
        while time.time() < end and shutil.disk_usage(work).free > 5e9:
            try:
                with lock:
                    job = jobs.get_nowait()
            except queue.Empty:
                return
            try:
                one(w, *job)
            except Exception as e:                                 # one odd program must not stop the others
                print(job[0], repr(e), flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(int(os.environ.get("AUDIT_WORKERS", 3)))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(jobs.qsize(), "left")



def draws(seeds, work, part):
    """One program on the versions in SEEDS/1, SEEDS/2 ..., such as more draws of the controls. Keeps the runs in WORK/draws"""
    seeds, work = Path(seeds).resolve(), Path(work).resolve()
    (work / "draws").mkdir(exist_ok=True)
    w = Path(tempfile.mkdtemp(prefix="d-", dir=work))
    (w / "box/home").mkdir(parents=True)
    for program, page, line, steps, k in (job for job in commands(work, {}) if part in job[0]):
        f = work / "draws" / f"{hashlib.sha1(program.encode()).hexdigest()[:12]}.json"
        runs = json.loads(f.read_text())["runs"] if f.exists() else {}
        for n in sorted((int(x.name) for x in seeds.iterdir() if x.name.isdigit())):
            for kind in sorted(x.name for x in (seeds / str(n)).iterdir()):
                if f"{kind}{n}" in runs:
                    continue
                root, to, printed, names = seeds / str(n) / kind, w / "box/OUT", "", {}
                for x in sorted(root.rglob("*")):
                    names.setdefault(x.name, x)
                shutil.rmtree(to, ignore_errors=True)
                to.mkdir()
                for s in chain(steps, k, names):
                    run, printed = lc.once(s, root, names, to, w, printed)
                runs[f"{kind}{n}"] = run
        f.write_text(json.dumps(dict(program=program, runs=runs)))
        print(program, len(runs), "runs")


# ---- the main number

NUMBER = re.compile(r"(?<![\w.])[-+\u2212]?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)?(?:\.\d+)?(?![\w])%?")
NOISE = re.compile(r"\]\([^)]*\)|`[^`]*`|https?://\S+|\b[TW]-?\d+\b|#\d+|\bS\d+\w*|\bsw\d+\w*|@[\w-]+|\b\d{4}-\d\d-\d\d\b|\b\d\d:\d\d\b|\b20\d\d\b|"
                   r"\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* \d{1,2}\b|"
                   r"(?:Opus|Sonnet|Codex|GPT-?|Python|Fable|gpt-)\s*\d+(?:\.\d+)*\S*|\b9\d(?:\.\d)?% (?:range|interval|CI)|\b[0-9a-f]{7,64}\b", re.I)
LIMITS = {.05, .01, .95, .025, .975, .1, .2, .5, .001, .005, .02, .25, .8, .9, 1.0, 0.0, 2.0, 1.5, 5.0, 10.0, 95.0, 90.0, 50.0, 100.0}


def tokens(text):
    """[(as printed, size, decimals, digits that count, percent)] of the numbers in a text"""
    out = []
    for m in NUMBER.finditer(text):
        x = m[0]
        if not re.search(r"\d", x):
            continue
        body = x.replace(",", "").replace("\u2212", "-").lstrip("+-").rstrip("%")
        out.append((x, float(body), len(body.partition(".")[2]), len(body.replace(".", "").lstrip("0")), x.endswith("%")))
    return out


def flat(text):
    """Lines of an output. JSON becomes one line for each value, with its path."""
    try:
        j = json.loads(text) if text.lstrip()[:1] in "{[" else None
    except ValueError:
        j = None
    if j is None:
        return audit.lines(text)
    out = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{path}.{k}")
        elif isinstance(x, list):
            for k, v in enumerate(x):
                walk(v, f"{path}[{k}]")
        else:
            out.append(f"{path} = {float(f'{x:.9g}') if isinstance(x, float) else x}")
    walk(j, "")
    return out


def output(run):
    """{file: lines}, the printed text first. `table` keeps them in the run, since it needs them often"""
    return run.get("lines") or {"": flat(run["out"]), **{k: flat(v) for k, v in sorted(run["files"].items()) if not k.endswith((".py", ".svg", ".html"))}}


VALUE = re.compile(r"(?<![\w.])[-+\u2212]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
value = lambda x: float(x.replace("\u2212", "-"))
shape = lambda x: re.sub(r"\s+", " ", VALUE.sub("#", x))


def main_number(page, run):
    """(number on the page, file, line, number of the line among those of its shape, place in the line, value, where on the page) or None"""
    text = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1", "", Path(page).read_text(errors="replace"))
    text = re.sub(r"^# [^\n]*", lambda m: re.sub(r"^# \S+ [\u00b7.:]", "", m[0]), text)
    top = re.split(r"(?m)^##+ ", text)[0]
    parts = [" ; ".join(re.findall(r"\*\*(.+?)\*\*", top, re.S)), top, text]
    lines = {f: x for f, x in output(run).items() if len(x) < 20000}
    every = [(abs(value(m[0])), "." in m[0], f, n, k) for f, x in lines.items() for n, y in enumerate(x) if y and not re.search(r"[0-9a-f]{40}", y)
             for k, m in enumerate(VALUE.finditer(y)) if not (y[0] == "." and m.start() < y.find(" = "))]        # no numbers of a JSON path
    together = defaultdict(set)                                    # {(file, line): sizes of its numbers}
    for size, _, f, n, _ in every:
        together[f, n].add(size)
    clean = [NOISE.sub(" ", x) for x in parts]

    def take(x, hit, part):
        _, _, f, n, k = hit
        line = lines[f][n]
        return x, f, line, sum(shape(y) == shape(line) for y in lines[f][:n]), k, value(VALUE.findall(line)[k]), ("opening", "opening", "body")[part]
    for digits_wanted in (3, 2):
        for part, text in enumerate(clean):
            for x, size, places, digits, percent in tokens(text):
                if not places or min(digits, 3) != digits_wanted or size in LIMITS:
                    continue
                near = .5 * 10 ** -places + 1e-9
                hits = [e for e in every if e[1] and (abs(e[0] - size) <= near or percent and abs(e[0] * 100 - size) <= near)]
                if hits and (digits_wanted == 3 or len(hits) <= 6):
                    return take(x, hits[0], part)
    for part, text in enumerate(clean):
        for m in re.finditer(r"([\d,]+)(?: of (?:the |her |all )?| ?/ ?)([\d,]+)\b", text):
            i, j = (float(y.replace(",", "") or 0) for y in m.groups())
            if j >= 5 and (hits := [e for e in every if e[0] == i and j in together[e[2], e[3]]]):
                return take(m[0], hits[0], part)
    for part, text in enumerate(clean):
        for x, size, places, digits, percent in tokens(text):
            if not places and digits > 2 and (hits := [e for e in every if e[0] == size]):
                return take(x, hits[0], part)
    return None


def same_place(run, main, whole):
    """The number at the place of the main number in another run, or None if its line is not there"""
    f, line, nth, k = main[1:5]
    a, b = ([y for y in output(r).get(f, []) if shape(y) == shape(line)] for r in (whole, run))
    if len(a) != len(b):
        words = shape(line).split("#")[0].strip()
        if len(words) < 4:
            return None
        a, b = ([y for y in output(r).get(f, []) if shape(y).strip().startswith(words)] for r in (whole, run))
        nth = a.index(line) if line in a else nth
        if len(a) != len(b) or nth >= len(b):
            return None
    found = VALUE.findall(b[nth])
    return value(found[k]) if k < len(found) else None


def saved(program):
    """Tracked outputs beside a program: all of its folder, or in experiments/ itself those that carry its name"""
    f, plain = Path(program), lambda x: re.sub(r"[-_]", "", x)
    names = audit.tracked(f"{f.parent}/*")
    if str(f.parent) == "experiments":
        names = [x for x in names if x.count("/") == 1 and plain(Path(x).stem).startswith(plain(f.stem)[:14])]
    return [x for x in names if x.endswith((".txt", ".json", ".log", ".out", ".csv", ".md", ".tsv")) and Path(x).stat().st_size < 3e6]


def agreement(program, run):
    """(lines of the printed text that a saved file has too, lines whose words it has with these or other numbers)"""
    lines = [x for x in (re.sub(r"\s+", " ", y).strip() for y in flat(run["out"])) if VALUE.search(x) and len(x) > 12]
    exact, words = set(), set()
    for f in saved(program):
        for y in flat(Path(f).read_text(errors="replace")):
            y = re.sub(r"\s+", " ", y).strip()
            exact.add(y), words.add(shape(y))
    known = [x for x in lines if shape(x) in words]
    return sum(x in exact for x in known), len(known)



# ---- sorting them

PAGE = {"experiments/mismatch-risk/score.py": "theories/failed/mismatch-risk.md", "experiments/tilt-or-travel/rise.py": "theories/failed/rise-duration.md",
        "experiments/unanswered_turn.py": "theories/failed/unanswered-turn.md", "experiments/local_turn.py": "theories/failed/local-turn.md",
        "experiments/recheck-reciprocal-range/score.py": "experiments/recheck-reciprocal-range/README.md",
        "experiments/recipient_pace.py": "theories/failed/recipient-pace.md"}      # put right after a review: another page links them first


def pages(work, programs):
    """{program: its page}: the result page that links it, else one that links its folder, else a page of its name, the README of its folder or the page of its command"""
    f = work / "pages.json"
    if not f.exists():
        exact, folder = defaultdict(list), defaultdict(list)
        for page in (p for d in lc.PLACES[:3] for p in audit.tracked(f"{d}/*.md")):
            if Path(page).name != "README.md" and not page.endswith("-summary.md"):
                for x in set(re.findall(r"experiments/[\w./-]*\w", Path(page).read_text(errors="replace"))):
                    exact[x].append(page)
                    folder[str(Path(x).parent) if "." in Path(x).name else x].append(page)
        folder.pop("experiments", None)
        named = {Path(x).stem: x for d in reversed(lc.PLACES[:3]) for x in audit.tracked(f"{d}/*.md")}
        out = {}
        for p, where in programs.items():
            own = str(Path(p).parent / "README.md")
            stem = Path(p).stem.replace("_", "-")                  # wait_count_check.py belongs to wait-count.md, if no page links it
            stem = stem if stem in named else re.sub(r"-(?:checks?|recount|posthoc\d?|after|review\d?|audit|second|revise)$", "", stem)
            if where == "experiments/README.md" and str(Path(p).parent) == "experiments" and not exact[p] and stem in named and stem != "README":
                out[p] = named[stem]
                continue
            out[p] = (exact[p] or folder[str(Path(p).parent)] or [own if Path(own).exists() and own != "experiments/README.md" else where if where != "experiments/README.md" else ""])[0]
        f.write_text(json.dumps(out))
    out = json.loads(f.read_text())
    return out | {p: x for p, x in PAGE.items() if p in out}


def last(run):
    return (run["err"].strip().splitlines() or run["out"].strip().splitlines() or [""])[-1][:120]


def first_stage(program, page, run):
    """(reason not to go on or "", main number)"""
    if run["code"] == "time":
        return f"too slow, over {lc.LIMIT:.0f} s", None
    if lc.broken(run):
        what = re.sub(r"\$[DO]/\S*/|REPO/\S*/|/\S+/", "", last(run).replace(sys.executable, "python").replace(sys.prefix, "python"))
        return "input missing or error: " + what, None
    main = main_number(page, run) if page else None
    if main is None:
        return "prints no number of its page", None
    exact, known = agreement(program, run)
    if known >= 5 and exact < .9 * known:
        return f"prints other numbers than its saved output ({exact} of {known} lines alike)", main
    return "", main


def words(run):
    return Counter(re.sub(r"\s+", " ", audit.NUMBER.sub("#", x)) for t in (run["out"], *run["files"].values()) for x in t.splitlines() if lc.WORDS.search(x))


def crossed(a, b, c):
    """Numbers that change their sign, or cross .01, .025, .05 or .1 on a line that speaks of a p. Lines are paired as in late_codas.crossings."""
    n, texts = [], [output(r) for r in (a, b, c)]
    for f in set(texts[0]) & set(texts[1]):
        x, y, z = (defaultdict(list) for _ in texts)
        for t, found in zip(texts, (x, y, z)):
            for line in t.get(f, []):
                found[shape(line)].append(line)
        for w in x:
            if len(x[w]) == len(y[w]) == len(z[w]) and len(x[w]) < 2000:
                for p, q in ((p, q) for p, q, r in zip(x[w], y[w], z[w]) if p == r != q):
                    for i, j in zip(map(value, VALUE.findall(p)), map(value, VALUE.findall(q))):
                        limit = any((i - t) * (j - t) < 0 for t in (.01, .025, .05, .1)) and 0 <= min(i, j) <= max(i, j) <= 1
                        if i * j < 0 or limit and re.search(r"\bp\b|p=|p_|_p\b|sided|chance", p, re.I):
                            n.append((f, p, q))
    return n


def said(page):
    """The first word of verdict above the first heading of a page, else its folder"""
    text = re.split(r"(?m)^##+ ", Path(page).read_text(errors="replace"))[0] if page else ""
    text = re.sub(r"^#[^\n]*", "", text)
    m = re.search(r"\b(not[_ ]supported|unsupported|supported|inconclusive|undecided|undetermined|unresolved|refuted|retired?|withdrawn|reject(?:ed)?|failed|fails|not (?:shown|found|established)|"
                  r"did not (?:hold|help|improve|pass)|evidence gap|no verdict|no (?:reliable|support|evidence|gain|improvement|sign))\b", text, re.I) or re.search(r"\b(exploratory|descriptive)\b", text, re.I)
    return m[0].lower() if m else {"discoveries": "discovery", "theories/current": "current theory", "theories/failed": "failed theory"}.get(str(Path(page).parent), "")


def pr(page):
    """The first pull request that a page links"""
    m = re.search(r"/pull/(?!5019\b)(\d+)", Path(page).read_text(errors="replace")) if page else None
    return m[1] if m else ""


def far(old, new):
    """Does the main number change its sign, cross a limit, move by more than a tenth or lose its line?"""
    if new is None:
        return True
    return old * new < 0 or abs(new - old) > .1 * abs(old) + 1e-12 or any((old - t) * (new - t) < 0 for t in (.01, .025, .05, .1))


def table(work):
    work = Path(work).resolve()
    seen = {r["program"]: r for r in csv.DictReader(open(HERE / "read.csv"))} if (HERE / "read.csv").exists() else {}
    wanted, runs = json.loads((work / "scope.json").read_text()), {}
    where = {job[0]: job[1] for job in commands(work, wanted)}
    page = pages(work, where)
    for f in (work / "runs").glob("*.json"):
        try:
            j = json.loads(f.read_text())
        except ValueError:
            continue
        runs[j["program"]] = j
    fit = {(k, json.loads(f.read_text())["program"]): json.loads(f.read_text())["runs"][k] for k in ("drop", "rows") for f in (work / "fit").glob(f"{k}-*.json")}
    go, rows, more = 0, [], VERSIONS + CONTROLS
    for p in sorted(wanted):
        row = dict(program=p, page=page.get(p, ""), pr=pr(page.get(p, "")), speaks_of_shared_clicks=int(wanted[p][0]), row_numbers=int(p in LISTED or wanted[p][1]))
        rows.append(row)
        if p not in where:
            row.update(compared="no", reason="no published command")
        elif p not in runs:
            row.update(compared="no", reason="not reached")
        else:
            r = runs[p]["runs"]
            if p in LISTED and "rows" in r:                        # without a list that fits, such a run says nothing, even if the program ends
                missing = dict(code="list", out="", err="its list of line numbers does not fit", files={})
                r |= {k: fit.get((k, p), missing) for k in ("drop", "rows")}
            for x in r.values():
                x["lines"] = output(x)
            reason, main = first_stage(p, page[p], r["whole"])
            if main:
                row.update(main_number=main[0], found_in=main[6], line=re.sub(r"\s+", " ", main[2]).strip()[:140], whole=f"{main[5]:.6g}")
            if reason or p in UNREAD:
                row.update(compared="no", reason=reason or "its published command does not read the table")
                continue
            go += 1
            if "rows" not in r:
                row.update(compared="no", reason="not reached on the changed tables")
                continue
            again, stops, moves, talk, cross, look = r.get("again", r["whole"]), [], [], [], [], []
            if again["code"] != r["whole"]["code"]:                # the second run was cut off
                again = r["whole"]
            for k in more:
                if r[k]["code"] != r["whole"]["code"]:
                    stops.append(k)
                    row[k] = "slow" if r[k]["code"] == "time" else "stops"
                    continue
                if audit.moved(r["whole"], r[k], again):
                    moves.append(k)
                    if words(r[k]) != words(r["whole"]) == words(again):
                        talk.append(k)
                    if n := len(crossed(r["whole"], r[k], again)):
                        cross.append(f"{k}:{n}")
                new = same_place(r[k], main, r["whole"])
                row[k] = "?" if new is None else f"{new:.6g}"
                if k in VERSIONS and (k in talk or k in moves and far(main[5], new)):
                    look.append(k)
            done = [k for k in VERSIONS if k not in stops]
            row.update(compared="yes" if len(done) == 3 else "in part" if done else "no", reason="" if done else "stops on every changed table: " + last(r["first"])[:80],
                       moves=" ".join(moves) or "no", stops=" ".join(stops), verdict_words=" ".join(talk) or "same", crossings=" ".join(cross), verdict_before=said(page[p]))
            row["read"] = "by eye" if p in seen else "to read" if look or any(x.split(":")[0] in VERSIONS for x in cross) else ""
            row["verdict_after"] = seen[p]["verdict_after"] if p in seen else "" if row["read"] or not done else "same"
            row["note"] = seen[p]["note"] if p in seen else ""
            row["part"] = seen[p]["part"] if p in seen else ""
            row["verdict_before"] = p in seen and seen[p]["verdict_before"] or row["verdict_before"]
            row["tests"] = "side" if p in seen and seen[p]["tests"] == "side" else "main" if main[6] == "opening" or p in seen and seen[p]["tests"] == "main" else "side"
    names = ("program page pr speaks_of_shared_clicks row_numbers compared reason main_number found_in line whole first second drop clicks rows moves stops verdict_words crossings verdict_before verdict_after part tests read note").split()
    with open(work / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, names, lineterminator="\n")
        w.writeheader(), w.writerows(rows)
    print(len(rows), "programs in scope,", len(where), "with a command,", len(runs), "tried,", go, "print what is published")
    print("compared:", len(ran := [x for x in rows if x["compared"] in ("yes", "in part")]), "programs of", len({x["page"] for x in ran}), "pages,",
          sum(x["moves"] != "no" for x in ran), "move,", sum(x.get("read") == "to read" for x in ran), "still to read")
    print(dict(Counter(x["compared"] for x in rows)), dict(Counter(re.sub(r"[:(,].*", "", x.get("reason", "")) for x in rows if x.get("reason"))))


if __name__ == "__main__":
    what, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "make" and len(rest) in (2, 3, 4):
        make(*rest)
    elif what == "find" and len(rest) in (2, 3, 4, 5):
        find(*rest)
    elif what == "draws" and len(rest) == 3:
        draws(*rest)
    elif what == "lists" and len(rest) == 1:
        lists(*rest)
    elif what == "refit" and len(rest) in (3, 4):
        refit(*rest)
    elif what == "table" and len(rest) == 1:
        table(*rest)
    else:
        print(__doc__)
