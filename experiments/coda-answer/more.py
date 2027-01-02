#!/usr/bin/env python3
"""What gate of answer.py does not print: planted answers on the first list alone, after the first coda of a bout alone, if the rows of T-3213 were no calls, with the slowest answers alone, with 999 tries, at the moments alone that nobody had looked at, and a change of pace with every window of the other moments looked at again.
It writes changed copies of answer.py into WORK and runs their gate. Moved moments only. more.txt is the output.

  python3 -I more.py FOLDER WORK [NAME ...]     FOLDER: that of answer.py fetch. NAME: one of the runs, else all, over an hour
"""
import csv, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
silent = lambda *shares: [f'say("silent", "{s:.0%} of listeners fall silent for 4 to 30 s", clicks("silent", {s}))' for s in shares]
head = lambda *shares: [f'say("head", "{s:.0%} of listeners 10 dB louder or fainter", clicks("head", {s}, 10))' for s in shares]
WHO, NORMAL = 'fits & (self.bout | (kind != "pace"))', "rng.normal()"
BOUT, OLD = (WHO, "fits & self.bout"), (WHO, 'fits & np.array([x["source"] != "T-3213" for x in self.rows])')
SLOW = NORMAL, '__import__("scipy.stats").stats.norm.ppf(0.75 + 0.25 * rng.random())'
# a slower pace moves all later clicks of that whale: every window of the other moves is looked at again, not only those near an answer (T-3558, @raphaelorlev)
WHOLE = (("out, more = [], []; looks", "out, more, known = [], [], {}; looks"),
         ("(r.steady(q, early, c, spans) - r.steady(q, early, None, spans)).sum(0)", "(r.steady(q, early, c) - (known[q, early] if (q, early) in known else known.setdefault((q, early), r.steady(q, early)))).sum(0)"))
pace = lambda *sizes: [f'say("pace", "all listeners {abs(s):.0%} {"slower" if s > 0 else "faster"}", clicks("pace", 1, {s}))' for s in sizes]
# seconds from a moment that somebody had looked at, within which nothing is asked in the runs of these names
NEAR = {"never looked at": 1e-9, "apart": 140.0}
UNSEEN = silent(0.05, 0.10, 0.15) + head(0.10, 0.15) + [f'say("pace", "all listeners {s:.0%} slower", clicks("pace", 1, {s}))' for s in (0.08, 0.10)] + [f'say("course", "{s:.0%} of whales turn straight to the caller", straight({s}))' for s in (0.25, 0.40)]
# name: with the rows of T-3213 (a word: and nothing is asked so near), the changes in answer.py, tries, what is planted
RUNS = {"the first list alone": (False, None, 200, silent(0.05, 0.10, 0.15)),
        "first list, only the first coda of a bout": (False, BOUT, 200, silent(0.10)),
        "longer list, only the first coda of a bout": (True, BOUT, 200, silent(0.10)),
        "longer list, the new rows are no calls": (True, OLD, 200, silent(0.10)),
        "only the longest quarter of the delays": (True, SLOW, 500, silent(0.15, 0.20) + head(0.15, 0.20)),
        "more tries": (True, None, 999, silent(0.15) + head(0.15) + ['say("pace", "all listeners 10% slower", clicks("pace", 1, 0.10))', 'say("course", "40% of whales turn straight to the caller", straight(0.40))']),
        "only the moments never looked at before": ("never looked at", None, 200, UNSEEN),
        "only those 140 s or more from every moment that was": ("apart", None, 200, UNSEEN),
        "pace, every window looked at again": (True, WHOLE, 200, pace(0.04, 0.06, 0.08, 0.10, -0.06, -0.08, -0.10)),
        "pace, every window, more tries": (True, WHOLE, 999, pace(0.10)),
        "pace, every window, only the moments never looked at before": ("never looked at", WHOLE, 200, pace(0.08, 0.10)),
        "pace, every window, only those 140 s or more from every moment that was": ("apart", WHOLE, 200, pace(0.08, 0.10))}
TRIES = "MOVES, SEED, JOBS, TRIES = 999, 20261226, 6, 200"


def main():
    if "--help" in sys.argv or len(sys.argv) < 3: print(__doc__); return
    tables, work = map(pathlib.Path, sys.argv[1:3]); text = (HERE / "answer.py").read_text(encoding="utf-8"); rows = list(csv.DictReader(open(HERE / "rows.csv")))
    near = lambda r, s: any(x["seen"] and x["recorder"] == r["recorder"] and x["recording"] == r["recording"] and abs(float(x["first"]) - float(r["first"])) < s for x in rows)
    for name in sys.argv[3:] or RUNS:
        longer, change, tries, lines = RUNS[name]; s = text; folder = work / name.replace(" ", "-").replace(",", ""); folder.mkdir(parents=True, exist_ok=True)
        for a, b in (list(change) if change == WHOLE else [change] if change else []) + [(TRIES, TRIES[:-3] + str(tries))]:
            if s.count(a) != 1: raise SystemExit(f"answer.py has changed: {a}")
            s = s.replace(a, b)
        a, b, c, d = (s.index(x) for x in ('    for share in (0, 0.05, 0.10, 0.12, 0.15): say("silent"', "    def straight(share):", '    for share in (0, 0.10, 0.20, 0.25, 0.30, 0.40): say("course"', "def listing("))
        (folder / "answer.py").write_text(s[:a] + s[b:c] + "".join(f"    {x}\n" for x in lines) + "\n\n" + s[d:], encoding="utf-8"); keep = [dict(r, out=r["out"] or ("looked at" if near(r, NEAR.get(longer, 0)) else "")) for r in rows if longer or r["source"] != "T-3213"]
        with open(folder / "rows.csv", "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(keep)
        for x in ("inputs.csv", "seconds.csv"): (folder / x).write_bytes((HERE / x).read_bytes())
        r = subprocess.run([sys.executable, "-I", str(folder / "answer.py"), "gate", str(tables)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, env={"PATH": os.environ.get("PATH", "")})
        if r.returncode: raise SystemExit(r.stderr)
        print(f"{name} ({sum(not k['out'] for k in keep)} rows, {tries} tries)\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("  ") and "|" in l and "on average" not in l), flush=True)


if __name__ == "__main__": main()
