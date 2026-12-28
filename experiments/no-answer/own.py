"""Does your own program still say yes when the partner's calls are moved? One command, before you believe its score.

  python3 experiments/no-answer/own.py [--world family] [--tables 20] [--first 29] [--jobs 4] D -- python3 -I experiments/mine/score.py D --more words

D is the folder with your inputs, S19A among them and S01 if you use it, under any name. The words after -- are your command as you type it. It runs
once on the published tables, on 20 tables of tools/no_answer.py in which the calls of all other whales were moved, and once more on the published
ones. Every word that is D or lies in D then means a folder of links to your inputs with the two tables changed, and with the day of each moved
call in DominicaCodas.csv. For each p and each range of a difference that the program prints or writes you see on how many of the tables it says
yes. A fair comparison at 5% does so on about one of 20.

  --world family  the default: two whales share the family and that both call, but not the exchange
  --world turned  the calls are turned round inside their exchange, and many stay within a minute of their old time. A yes that stays here does
                  not hang on the exact moment. It can still come from an answer that goes on for some calls
  --world all     they share only that both call in one exchange
  --first 29      the first table. The study itself has used 1 to 28

A yes on many tables can also come from a real answer, if your program asks whether or when another whale called: beyond a window of about two
seconds the moves do not break that link. left.csv says how much of it is left, by the length of the window (windows.py).

If the program writes into the checkout, the runs go one after the other, and the files of the first run are put back at the end.
Only the calls of S19A and S01 are moved. If your program also reads calls of other recordings (S04, S05, S62R), a value over both can say yes
because of these. Run it without them, or let it print a value for each source.
Asserts on a published number stop a program on a changed table. Leave them out for this, with python3 -O or a flag of your own.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sort  # noqa: E402
import values  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
KINDS = {"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "retag.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2": "sperm-whale-dialogues.csv",
         "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45": "DominicaCodas.csv"}
TEXT = {".txt", ".csv", ".tsv", ".json", ".md", ""}


def held(folder):
    """All files in a folder, and which of them is one of the two tables."""
    files, kinds = [], {}
    for d, dirs, names in os.walk(folder, followlinks=True):
        for f in names:
            path = Path(d, f)
            files.append(path.relative_to(folder))
            if path.is_file() and path.stat().st_size < 5e6:
                kind = KINDS.get(hashlib.sha256(path.read_bytes()).hexdigest())
                if kind:
                    kinds[path.relative_to(folder)] = kind
    return files, kinds


def stamps():
    out = {}
    for d, dirs, names in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in (".git", "__pycache__")]
        for f in names:
            s = os.lstat(os.path.join(d, f))
            out[os.path.join(d, f)] = s.st_mtime_ns, s.st_size
    return out


def main():
    words, option = sys.argv[1:], {"--world": "family", "--tables": "20", "--first": "29", "--jobs": "4"}
    if words == ["--help"]:
        return print(__doc__)
    cut = words.index("--") if "--" in words else len(words)
    mine, command = words[:cut], words[cut + 1:]
    for k in option:
        if k in mine[:-1]:
            i = mine.index(k)
            option[k], mine = mine[i + 1], mine[:i] + mine[i + 2:]
    if len(mine) != 1 or not command or not Path(mine[0]).is_dir():
        sys.exit(__doc__)
    folder, first, many = Path(mine[0]).resolve(), int(option["--first"]), int(option["--tables"])
    files, kinds = held(folder)
    if "retag.csv" not in kinds.values():
        sys.exit(f"{folder} does not hold S19A as published. It is needed for S01 too, because it names the families.")

    with tempfile.TemporaryDirectory() as tmp:
        given = {k: next((str(folder / f) for f, x in kinds.items() if x == k), None) for k in KINDS.values()}
        subprocess.run([sys.executable, str(ROOT / "tools/no_answer.py"), f"{tmp}/tables", *(x for x in given.values() if x),
                        "--world", option["--world"], "--tables", str(many), "--first", str(first)], check=True, stdout=subprocess.DEVNULL)
        names = sorted(p.name for p in Path(tmp, "tables").iterdir())
        for name in names:
            for f in files:
                to = Path(tmp, "in", name, f)
                to.parent.mkdir(parents=True, exist_ok=True)
                to.symlink_to(Path(tmp, "tables", name, kinds[f]) if f in kinds else folder / f)

        def word(w, base):
            head, eq, tail = w.rpartition("=") if w.startswith("-") else ("", "", w)
            if tail and Path(tail).exists():
                full = Path(os.path.abspath(tail))
                for p in full, full.parent.resolve() / full.name:   # as typed first, because a file in D can be a link to another place
                    for root in Path(os.path.abspath(mine[0])), folder:
                        if p == root or root in p.parents:
                            return f"{head}{eq}{base / p.relative_to(root)}"
            return w

        def go(name, wrote=()):
            base = folder if name in ("plain", "again") else Path(tmp, "in", name)
            r = subprocess.run([word(w, base) for w in command], capture_output=True, text=True, errors="replace")
            return dict(code=r.returncode, out=r.stdout, err=r.stderr, files={os.path.relpath(f, ROOT): Path(f).read_text(errors="replace") for f in wrote if Path(f).exists() and Path(f).suffix in TEXT})

        before = stamps()
        runs = {"plain": go("plain")}
        if runs["plain"]["code"]:
            sys.exit("Your command stops on the published tables:\n" + runs["plain"]["err"][-1500:])
        wrote = [f for f, s in stamps().items() if before.get(f) != s]
        kept = {f: Path(f).read_bytes() for f in wrote}
        runs["plain"]["files"] = {os.path.relpath(f, ROOT): b.decode(errors="replace") for f, b in kept.items() if Path(f).suffix in TEXT}
        try:
            with ThreadPoolExecutor(1 if wrote else int(option["--jobs"])) as pool:
                runs.update(zip([*names, "again"], pool.map(lambda n: go(n, wrote), [*names, "again"])))
        finally:
            for f, b in kept.items():
                Path(f).write_bytes(b)

    stopped = [n for n in names if runs[n]["code"]]
    if stopped:
        last = (runs[stopped[0]]["err"].strip().splitlines() or ["nothing"])[-1][:200]
        print(f"It stops on {len(stopped)} of {many} tables. The first says: {last}" + ("\nThat is an assert. Start your program with python3 -O, which leaves them out." if last.startswith("AssertionError") else ""))
    if len(stopped) == many:
        return
    got = {n: values.of({"": r["out"], **r["files"]}) for n, r in runs.items() if not r["code"]}
    found, often = got["plain"]
    tables = [n for n in names if n in got]
    twin = {t: values.twins(often, got[t][1]) for t in tables}
    lines, still, lost = [], 0, 0
    for key, value in found.items():
        name = {t: twin[t].get(key[:2], key[:2]) for t in tables}
        use = [got[t][0][(*n, *key[2:])] for t, n in name.items() if (*n, *key[2:]) in got[t][0] and got[t][1][n] == often[key[:2]]]
        if value[0] == "range" and not any(v[4] or v[1][0] < 0 for v in (value, *use)):
            continue                                               # never below zero and never with a sign: no difference
        if len(use) < .75 * many:
            lost += 1
        elif not sort.depends(value, got.get("again", ({},))[0].get(key), use):
            still += 1
        else:
            sides = [v[1][0] > 0 for v in use if values.yes("range", v[1])] if value[0] == "range" else []
            lines.append((sum(values.yes(value[0], v[1]) for v in use), len(use), values.yes(value[0], value[1]), value[1],
                          f" ({sum(sides)} above and {len(sides) - sum(sides)} below zero)" if sides else "", " ".join(value[2].split())))
    limit = sort.LEAST[20][1] if many >= 20 else sort.LEAST[10][1]
    print(f"World {option['--world']}: {len(lines)} values change with who answered whom. {still} stay the same" + (f", {lost} stand on fewer than three quarters of the tables" if lost else "") + ".")
    if not lines:
        print("Nothing here depends on the two tables. Does the program read them from another place, or from a file that it made before?")
    for yes, n, published, value, sides, line in sorted(lines, key=lambda x: (-x[0], not x[2])):
        print(f"{'TOO OFTEN' if yes >= limit * n / (20 if many >= 20 else 10) else '':10s}yes on {yes:2d} of {n}{sides}, published {'yes' if published else 'no '} {json.dumps(value)} | {line[:150]}")


if __name__ == "__main__":
    main()
