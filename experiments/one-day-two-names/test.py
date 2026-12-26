"""Try the whole chain on made-up programs and a made-up table before the real one. python3 -I experiments/one-day-two-names/test.py"""
import csv
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spell  # noqa: E402

READ = "import csv,sys,collections\nR=list(csv.DictReader(open(sys.argv[1],encoding='utf-8')))  # retag.csv\nD=[r['Date'] for r in R]\nx=[float(r['v']) for r in R]\n"
CLEAN = READ + "D=[d.replace('מרץ','03').replace('מאי','05') for d in D]\n"
LEFT_OUT = ("e=[]\nfor d in sorted(set(D)):\n    m={}\n    for t in {r['Tag'][:-1] for r in R}:\n        y=[v for v,q,r in zip(x,D,R) if q!=d and r['Tag'][:-1]==t]\n"
            "        m[t]=sum(y)/len(y) if y else 0\n    e+=[abs(v-m[r['Tag'][:-1]]) for v,q,r in zip(x,D,R) if q==d]\n"
            "e=sum(e)/len(e)\nprint('error %.4f'%e, 'held' if e<10 else 'failed')\n")
PROGRAMS = {
    "count_days": (READ + "print('dates',len(set(D)))\n", "two names"),
    "left_out": (READ + LEFT_OUT, "two names"),                              # planted effect: held only because half the day stays in training
    "left_out_clean": (CLEAN + LEFT_OUT, "same"),                            # the same test with dates read right
    "rows": (READ + "print(len(R),sum(x))\n", "same"),
    "sized": ("import sys,os\n# retag.csv has a Date\nassert os.stat(sys.argv[1]).st_size==os.stat(sys.argv[1])[6]==SIZE and os.stat(sys.argv[1]).st_mtime>0\n" + READ + "print('dates',len(set(D)))\n", "two names"),   # refuses a file of another size
    "listing": (READ + "for d,v in zip(D,x): print(d,v)\n", "label only"),
    "first_name": (READ + "print('first value',x[D.index(sorted(set(D))[0])])\n", "same"),
    "drops_hebrew": (READ + "print('kept',sum(d.isascii() for d in D))\n", "spelling"),   # another fault: not two names
    "by_order": (READ + "import random\nrandom.seed(1)\nm=[sum(v for v,q in zip(x,D) if q==d) for d in sorted(set(D))]\nprint(sum(random.random()*y for y in m))\n", "spelling"),   # planted artefact
    "wants_name": (READ + "print(x[D.index('02-מרץ-2015')])\n", "same"),   # stops on `one`, `other` decides
    "wants_slash": (READ + "if all(d.isascii() for d in D): raise ValueError('time data')\nprint(len(set(D)))\n", "two names"),   # cannot read `one`: `other` decides
    "other_input": ("import sys\n# retag.csv has a Date\nprint(open(sys.argv[2]).read())\n", "no table"),
    "broken": (READ + "raise ValueError('always')\n", "not tested"),
}
r = random.Random(3)
DAYS = [("sw061b", "02-מרץ-2015", 9), ("sw061b", "02-03-2015", 5), ("sw078a", "19-03-2015", 4), ("sw078b", "19-מרץ-2015", 4), ("sw085a", "26-מרץ-2015", 8), ("sw090a", "31-מרץ-2015", 5),
        ("sw090b", "31-03-2015", 5), ("sw091a", "01-04-2015", 6), ("sw133a", "12-05-2016", 4), ("sw133b", "12-מאי-2016", 4)]
level = {}
TABLE = "Tag,v,Date,w\n" + "".join(f"{t},{level.setdefault(t[:-1], len(level) * 7 + 10) + r.random():.3f},{d},x-y\n" for t, d, n in DAYS for _ in range(n))

with tempfile.TemporaryDirectory() as t:
    t = Path(t).resolve()
    repo = t / "repo"
    (repo / "experiments").mkdir(parents=True)
    (repo / "tools").mkdir()
    (repo / "tools/rerun.py").write_bytes((HERE.parents[1] / "tools/rerun.py").read_bytes())
    for n, (s, _) in PROGRAMS.items():
        (repo / f"experiments/{n}.py").write_text(s.replace("SIZE", str(len(TABLE.encode()))))
    (repo / "page.md").write_text("```sh\n" + "".join(f'python3 experiments/{n}.py "$D/retag.csv" "$D/other.txt"\n' for n in PROGRAMS) + "```\n")
    for c in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "t"]):
        subprocess.run(["git", *c], cwd=repo, check=True)
    (t / "in").mkdir()
    (t / "in/retag.csv").write_text(TABLE)
    (t / "in/other.txt").write_text("other")
    made, ways = spell.copies(TABLE.encode())
    assert made["nothing"] == TABLE.encode() and len(ways) == 6 and sum(map(len, ways.values())) == 10
    for n, b in made.items():
        assert spell.number(b.decode()) == spell.number(TABLE), "only the spelling of dates may move"
        (t / n).mkdir()
        (t / n / "retag.csv").write_bytes(b)
    run = lambda *a: subprocess.run([sys.executable, "-I", *map(str, a)], cwd=repo, capture_output=True, text=True)
    p = run(HERE / "again.py", "run", t / "work", t / "in", *[f"{n}={t / n}" for n in made], "--jobs", "1", "--all")
    assert p.returncode == 0, p.stdout + p.stderr
    p = run(HERE / "sort.py", t / "work", t / "out.csv")
    assert p.returncode == 0, p.stdout + p.stderr
    print(p.stdout)
    bad = 0
    for row in csv.DictReader(open(t / "out.csv")):
        want = PROGRAMS[Path(row["program"]).stem][1]
        bad += row["class"] != want
        print("ok  " if row["class"] == want else "BAD ", Path(row["program"]).stem, "|", row["class"], "| one, other, swap, split, nothing:", *(row[k] or "-" for k in ("one", "other", "swap", "split", "nothing")))
    print(run(HERE / "sort.py", t / "work", "--show", "left_out.py").stdout)
    sys.exit(bool(bad))
