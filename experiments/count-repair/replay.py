"""Run original and repaired counts in temporary trees with the same parent tests."""

from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DATA, REPAIR = map(Path, sys.argv[1:])
RAW = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
variants = [
    ("original", [], RAW, 991, 547, "-.0172"),
    (
        "clicks",
        ["--clicks"],
        "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071",
        991,
        548,
        "-.0167",
    ),
    (
        "full",
        ["--s01", DATA / "dialogues.csv"],
        "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f",
        1002,
        550,
        "-.0160",
    ),
    (
        "clock",
        [],
        "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4",
        1002,
        550,
        "-.0160",
    ),
]


def verify(file, digest):
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {file.name}")


def replace(file, old, new):
    text = file.read_text()
    if text.count(old) != 1:
        raise ValueError(f"Check parent code in {file.name}")
    file.write_text(text.replace(old, new))


def run(script, *args):
    return subprocess.check_output([sys.executable, "-I", script, *args], text=True)


verify(
    REPAIR / "mend.py",
    "ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17",
)
verify(
    REPAIR / "rows.csv",
    "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
)
verify(DATA / "retag.csv", RAW)
verify(
    DATA / "dialogues.csv",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
verify(
    DATA / "pairs.csv",
    "35412c58c9c43d9fd2d93aa51c34b2687f21fbbf893a04aaf59c83aa04f78128",
)
for name, options, digest, total, cues, score in variants:
    print("==", name, "==", flush=True)
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        table = root / "retag.csv"
        for file in ("pairs.csv", "dialogues.csv"):
            shutil.copy(DATA / file, root)
        if name == "original":
            shutil.copy(DATA / "retag.csv", table)
        else:
            run(REPAIR / "mend.py", DATA / "retag.csv", table, *options)
        verify(table, digest)
        (root / "tools").mkdir()
        verify(ROOT / "tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
        shutil.copy(ROOT / "tools/coda-pairs.csv", root / "tools/coda-pairs.csv")
        exp = root / "experiments"
        sixth = exp / "sixth-after-six"
        entry = exp / "count-at-entry"
        parent = exp / "count-roles/audit.py"
        for folder in (sixth, entry, parent.parent):
            folder.mkdir(parents=True)
            for file in (ROOT / "experiments" / folder.name).glob("*.py"):
                shutil.copy(file, folder)
        for file in (sixth / "conditional.py", entry / "check.py", parent):
            replace(file, RAW, digest)
        for file in (entry / "weight.py", entry / "context.py"):
            replace(file, "== 991", f"== {total}")
            replace(file, "== 547", f"== {cues}")
        replace(entry / "weight.py", "== -.0172", "== " + score)
        if name == "clock":
            # Keep calculated onsets, use the unique nearby S01 time only for section lookup.
            replace(
                entry / "check.py",
                "(rec,) = sections[start]",
                '(rec,) = [v for u in sections if abs(u-start)<Decimal(".0001") for v in sections[u]]',
            )
            replace(
                parent,
                'section, = names[Decimal(r["TsTo"])]',
                'section, = [v for u in names if abs(u-Decimal(r["TsTo"]))<Decimal(".0001") for v in names[u]]',
            )
        for script in ("conditional", "rhythm", "opening"):
            print(run(sixth / (script + ".py"), table, "--rows"))
        for script in ("weight", "weight_check", "context"):
            result = run(entry / (script + ".py"), root, "--rows")
            if script == "context":
                rows = [
                    line.split()
                    for line in result.splitlines()
                    if line.startswith("case ")
                ]
                assert len(rows) == cues
                print("visible matches", sum(row[5] == row[6] for row in rows))
            print(result)
