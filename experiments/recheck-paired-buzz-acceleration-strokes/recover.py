"""Recreate the #2964 missing-minute pointers from pinned local inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

support = runpy.run_path(str(Path(__file__).with_name("input_support.py")))
np = support["np"]


def recover(pdf, source, older):
    import pymupdf

    experiments = support["EXPERIMENTS"]
    path = experiments / "buzz-marks" / "plots.py"
    if path.is_file():
        original = runpy.run_path(str(path))
    else:
        content = subprocess.check_output(
            ["git", "show", f"{support['PIN']}:experiments/buzz-marks/plots.py"], cwd=experiments.parent,
        )
        original = {"__name__": "published_buzz_plot_audit"}
        exec(compile(content, str(path), "exec"), original)
    original["pinned"](pdf, "plots")
    table = original["tables"](source, older)
    points = {}
    with pymupdf.open(pdf) as document:
        pages = len(document)
    for index in range(1, pages + 1):
        parsed = original["page"]((pdf, index))
        if parsed is None:
            continue
        number, buzz, depth, info = parsed
        points.update({f"{number}_buzz": buzz, f"{number}_line": depth, f"{number}_info": info})
    with TemporaryDirectory(dir=pdf.parent) as directory:
        panels = Path(directory) / "panels.npz"
        np.savez_compressed(panels, **points)
        plots = original["Plots"](panels, table)
        frame = support["read_source"](source)
        rows = {}
        for tag in support["LOST"]:
            index = frame["tag"] == tag
            if not np.array_equal(table[tag][0], frame["datetime"][index]):
                raise ValueError(f"The independent table readers disagree on {tag}'s clock")
            rows[tag] = frame["row"][index][plots.lost(tag)].tolist()
    return {
        "plot_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
        "table_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("older", type=Path)
    parser.add_argument("repair", type=Path)
    args = parser.parse_args()
    repaired = recover(args.pdf, args.source, args.older)
    expected = {"sw19_244a": 140, "sw19_255b": 117}
    counts = {tag: len(rows) for tag, rows in repaired["rows"].items()}
    if counts != expected:
        raise ValueError(f"Lost-minute coverage differed from #2964: {counts}")
    args.repair.write_text(json.dumps(repaired, indent=2) + "\n", encoding="utf-8")
    print("Recovered missing minutes by tag:", counts)
