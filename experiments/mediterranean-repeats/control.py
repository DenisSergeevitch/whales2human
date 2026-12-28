"""The control of plan.md: T-44's own program on the IDcall table with and without the second rows. Needs numpy and scipy.

  python3 control.py sperm-whale-dialogues.csv IDcallR_SpermWhaleCodas.csv

The first file is S01, the second S19, as published or as repeats.py has written it. Two checks of the program are answered here:
1. It compares its fit on S01 with a stored one to the last digit, and other versions of numpy differ there by 5e-14. experiments/README.md
   shows the way round, --training-lock with a fit made on this computer. That is done here.
2. It stops unless the table is the published one with 1,749 Balearic rows. Here it may have fewer, on the same 17 days in the same 14 groups.
"""
import contextlib
import io
import runpy
import sys
import tempfile
from pathlib import Path


def run(path, program, *words):
    said, sys.argv = io.StringIO(), [str(program), *map(str, words)]
    with contextlib.redirect_stdout(said):
        runpy.run_path(str(path), run_name="__main__")
    return said.getvalue()


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(sys.argv[1:] != ["--help"])
    s01, idcall = map(Path, sys.argv[1:])
    program = Path(__file__).resolve().parents[1] / "balearic/balearic.py"
    with tempfile.TemporaryDirectory() as t:
        copy, text = Path(t, "balearic.py"), program.read_text()
        for old, new in (("!= (1749, 17, 14, 14):", "!= (sum(counts.values()), 17, 14, 14):"), ("Path(__file__).resolve().parents[1]", f"Path({str(program)!r}).parents[1]")):
            assert old in text, f"balearic.py has changed: {old}"
            text = text.replace(old, new)
        copy.write_text(text)
        Path(t, "fit.json").write_text(run(copy, program, s01, "--train-only"))
        import within_coda                                         # it holds the check of the published file
        within_coda.verify = lambda *a: None
        print(run(copy, program, s01, idcall, "--training-lock", Path(t, "fit.json"), "--csv", Path(t, "rows.csv")), end="")


if __name__ == "__main__":
    main()
