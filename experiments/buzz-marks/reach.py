"""Which programs of this repository reach a word, by themselves or through the programs they import or name?

    python3 -I reach.py WORD [commands.csv]

WORD is a column or a file, here BUZZ_pres (the marks of the 2019 table S160W).
A program reaches it if the word is in its text, or if it imports or names a
program that does, over any number of steps. The code is read with ast and not
run. A name can stand in an import, in import_module("folder.score") or in a
text that ends in .py. Where import_module gets its name from a variable, any
text of the program that is a program's name counts. If a name carries its
folder, only that program counts. Of several programs with one bare name the one
in the same folder counts, else all in folders that the program names somewhere.
With commands.csv it prints those that have no row there."""
import ast
import csv
import re
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]


def named(tree, ours):
    """Paths, without .py, of what a program imports or names, and whether only the whole path will do. `ours`: the
    folders and files of this repository."""
    loads = [n.args[0] for n in ast.walk(tree) if isinstance(n, ast.Call) and n.args
             and getattr(n.func, "attr", getattr(n.func, "id", "")) in ("import_module", "__import__")]
    open_ = any(not isinstance(a, ast.Constant) for a in loads)
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            yield from ((a.name.replace(".", "/"), False) for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            parts = (n.module or "").split(".")
            yield "/".join(parts), False
            if n.level or {parts[0], parts[-1]} & ours:         # "from math import floor" is no link to floor.py
                yield from (("/".join([*parts, a.name]).strip("/"), True) for a in n.names)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            if re.fullmatch(r"[\w./-]+\.py", n.value):
                yield str(PurePosixPath(n.value).with_suffix("")), False
            elif open_ and re.fullmatch(r"[\w.-]+", n.value) or any(n is a for a in loads):
                yield n.value.strip(".").replace(".", "/"), False


def pick(name, whole, me, by_name, words):
    """The programs that a name can mean in the program `me`."""
    parts = [p for p in PurePosixPath(name).parts if p not in (".", "..")]
    all_ = [x for x in by_name.get(parts[-1], []) if x != me] if parts else []
    full = [x for x in all_ if PurePosixPath(x).with_suffix("").parts[-len(parts):] == tuple(parts)]
    if len(parts) > 1 and (full or whole):
        return full
    near = [x for x in all_ if PurePosixPath(x).parent == PurePosixPath(me).parent]
    return near or (all_ if len(all_) == 1 else [x for x in all_ if PurePosixPath(x).parent.name in words])


def main(word, table=None):
    text = {}
    for folder in ("experiments", "tools"):
        for p in (ROOT / folder).rglob("*.py"):
            if p.resolve().parent != Path(__file__).resolve().parent:
                text[p.relative_to(ROOT).as_posix()] = p.read_text(errors="replace")
    by_name = {}
    for k in text:
        by_name.setdefault(PurePosixPath(k).stem, []).append(k)
    ours = set(by_name) | {q.name for k in text for q in PurePosixPath(k).parents}
    uses, broken = {}, 0
    for k, t in text.items():
        uses[k] = set()
        try:
            tree = ast.parse(t)
        except SyntaxError:
            broken += 1
            continue
        words = {w for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 for w in re.split(r"[/.\s]+", n.value)}
        for name, whole in named(tree, ours):
            uses[k] |= set(pick(name, whole, k, by_name, words))
    own = {k for k, t in text.items() if word in t}
    got = set(own)
    while True:
        more = {k for k in text if k not in got and uses[k] & got}
        if not more:
            break
        got |= more
    print(f"{len(text)} programs, {broken} not readable; {len(own)} name {word}, {len(got)} reach it")
    if table:
        rows = {r["program"] for r in csv.DictReader(open(table))}
        left = sorted(got - rows)
        print(f"{len(left)} of them have no row in {Path(table).name}")
        print("\n".join(left))
    else:
        print("\n".join(sorted(got)))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    main(*sys.argv[1:])
