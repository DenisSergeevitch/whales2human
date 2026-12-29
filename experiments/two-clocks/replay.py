"""Run the Blake comparison and controls in a fresh external directory."""

import argparse
from pathlib import Path
import sys
import subprocess
import json
import hashlib
import csv
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
URL = "https://raw.githubusercontent.com/"
CLICK = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
DAYS = "fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82"
MASK = "9f2bcd1cda5ecc5fb98e94f3ae2ab385b417268ff4cdf096a2ad5e0e2e80bb92"


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def metadata(root, fetch):
    from raw import PINS, RECS

    sources = {
        "days-old.csv": (
            URL + "DenisSergeevitch/whales2human/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/"
            "experiments/whale-minutes/days.csv",
            DAYS,
        ),
        "protected.csv": (
            URL + "sergey-nechaev/whales2human/a7ecc1e81d772ec81523d00e0d119ab014491470/"
            "experiments/coda-answer/rows.csv",
            MASK,
        ),
    }
    for d, code in RECS.items():
        sources[code + ".parquet"] = (CLICK + code + ".parquet", PINS[d])
    for key, (source, sha) in sources.items():
        p = root / key
        if p.is_symlink():
            raise ValueError("No redirects on input paths")
        if not p.is_file() and fetch:
            print("Obtain", key, flush=True)
            with tempfile.TemporaryFile() as tmp:
                subprocess.run(
                    [
                        "curl",
                        "--disable",
                        "-fsSL",
                        "--proto",
                        "=https",
                        "--proto-redir",
                        "=https",
                        "--max-time",
                        "240",
                        "--retry",
                        "2",
                        "--max-filesize",
                        "100000000",
                        source,
                    ],
                    stdout=tmp,
                    check=True,
                )
                tmp.seek(0)
                content = tmp.read()
            if key == "protected.csv":
                head, *rows = content.splitlines()
                if not head.startswith(b"recorder,recording,") or len(rows) != 802:
                    raise ValueError("Check source version")
                keys = {b",".join(t.split(b",", 2)[:2]) for t in rows}
                assert len(keys) == 335
                content = b"recorder,recording\n" + b"\n".join(sorted(keys)) + b"\n"
            if hashlib.sha256(content).hexdigest() != sha:
                raise ValueError("Changed source " + key)
            with p.open("xb") as file:
                file.write(content)
        if digest(p) != sha:
            raise ValueError("Input changed: " + key)

    def days(p):
        with p.open() as f:
            return sorted(
                (x["recorder"], x["day"], x["kind"])
                for x in csv.DictReader(f)
                if x["recorder"] in RECS.values() and "20191028" <= x["day"] < "20191117"
            )

    a = days(root / "days-old.csv")
    assert len(a) == 26 and a == days(HERE.parent / "whale-minutes/days.csv")
    print("Two day-table versions agree on all 26 relevant classifications")


def fixed():
    lines = (HERE / "tables.sha256").read_text().splitlines()
    assert len(lines) == 14
    for entry in lines:
        h, k = entry.split()
        x = (ROOT / k).resolve()
        assert x.is_relative_to(ROOT) and x.is_file()
        if digest(x) != h:
            raise ValueError("Changed table " + k)


def main(data, out, fetch):
    if (
        data.is_relative_to(ROOT)
        or out.is_relative_to(ROOT)
        or data.is_relative_to(out)
        or out.is_relative_to(data)
    ):
        raise ValueError("Choose disjoint external locations")
    fixed()
    sys.path.insert(0, str(HERE))
    data.mkdir(parents=True, exist_ok=True)
    out.mkdir()
    metadata(data, fetch)
    from raw import verified

    def run(name, *args):
        cmd = [sys.executable, "-IB", str(HERE / (name + ".py")), *map(str, args)]
        print("Running", name, flush=True)
        with (out / (name + ".log")).open("x") as log:
            subprocess.run(cmd, cwd=out, check=True, stdout=log)

    run("other", data, out / "slots.json")
    roster = json.loads((out / "slots.json").read_text())
    verified(data, fetch, roster)
    raw = out / "corrected.json"
    run("measure", data, raw)
    run("score", raw, out / "run2")
    run("twins", raw, out / "twins2.json")
    run("distance", raw, out / "bounded.json")
    run("align", data, data, data / "protected.csv", raw, out / "fits")
    (out / "fits/cal.json").rename(out / "cal.json")
    run(
        "challenge",
        data,
        data,
        data / "protected.csv",
        out / "fits/main.json",
        out / "extra",
        out / "cal.json",
    )
    run(
        "verify",
        raw,
        out / "fits/main.json",
        out / "twins2.json",
        out / "bounded.json",
        out / "extra/readings.json",
    )
    run(
        "extended",
        data,
        out / "slots.json",
        out / "cal.json",
        data / "protected.csv",
        out / "other-report.json",
    )
    run("layers", out)
    run("summarize", out)
    report = (out / "summary.json").read_text()
    print(report)
    if json.loads(report) != json.loads((HERE / "expected.json").read_text()):
        raise ValueError("Outcomes differ. Inspect diagnostic logs before interpreting them.")
    fixed()
    from quick import regenerate

    regenerate(out)
    for actual, expected in [("angles.csv", "angles.csv"), ("decisions.csv", "exclusions.csv")]:
        if (out / actual).read_bytes() != (HERE / expected).read_bytes():
            raise ValueError(expected + " drift")
    print("Summary, angle and decision tables matched.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    main(args.data.resolve(), args.out.resolve(), args.fetch)
