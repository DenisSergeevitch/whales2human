"""Read the public notebook logs as text. Rebuild the candidate mapping by UTC key."""

import ast
import csv
import hashlib
import json
from pathlib import Path
import re
import sys


UTC_SHA = "e3569e72bcc68ceaad657ed4031d854a6d946a57879d1e6fe30fc65eaca17ffb"
HERE = Path(__file__).resolve().parent
HEADER = ("index", "utc_key", "excursion", "signal_if_zipped", "slot_for_utc_if_zipped", "status")
BUCKET = (145, 162, 179)


def digest(names):
    return hashlib.sha256(("\n".join(sorted(names)) + "\n").encode("ascii")).hexdigest()


def scan(path):
    seen, written, edits = [], [], []
    cells = json.loads(path.read_bytes())["cells"]
    for item in cells:
        if item["cell_type"] != "code":
            continue
        src = "".join(item["source"])
        log = "".join("".join(o.get("text", "")) for o in item["outputs"])
        if "read_speaker_signals" in src:
            t = re.findall(r"(?m)^20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d$", log)
            seen.extend(v.replace("T", "--").replace(":", "-") for v in t)
        if "write_emissions_to_emissions_file" in src:
            lines = log.split("writing depth")[0]
            written.extend(re.findall(r"(?m)^20\d\d-\d\d-\d\d--\d\d-\d\d-\d\d$", lines))
        if re.search(r"\bemission_(signals|tracks)\b", src):
            for n in ast.walk(ast.parse(src)):
                if not isinstance(n, ast.Attribute) or n.attr not in ("emission_tracks", "emission_signals"):
                    continue
                if isinstance(n.ctx, (ast.Store, ast.Del)):
                    edits.append(n.attr)
    return seen, written, edits


def build(folder, out):
    paths = sorted(folder.glob("202[34]-*.ipynb"))
    if len(paths) != 61:
        raise ValueError("Expected all 61 dated expedition notebooks for 2023 and 2024")
    keys, donor, inverse, logs = {}, {}, {}, []
    altered = {}
    for path in paths:
        raw, saved, edits = scan(path)
        logs.extend(raw)
        if raw != saved or edits:
            altered[path.stem] = (len(raw), len(saved), edits)
            if path.stem != "2023-11-27--21" or raw[2:] != saved:
                raise ValueError("Unexpected logged discrepancy")
        for key, signal_time in zip(saved, raw):
            assert key not in keys and signal_time not in inverse
            keys[key] = path.stem
            donor[key] = signal_time
            inverse[signal_time] = key
    assert altered == {"2023-11-27--21": (6, 4, ["emission_tracks"])}
    assert len(logs) == len(set(logs)) == 182 and len(keys) == 180 and digest(keys) == UTC_SHA
    slot = {key: i for i, key in enumerate(sorted(keys))}
    print(len(paths), "notebooks,", len(set(keys.values())), "with exported keys")
    print(len(logs), "logged signals,", len(keys), "keys,", len(set(keys) | set(logs)), "UTC times")
    print("list edits or changes of order", altered)
    print("before four retained starts", *sorted(set(logs) - set(keys)))
    with out.open("x", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADER)
        for key, i in slot.items():
            status = ("displaced" if key != donor[key] else
                      "after_grid" if i in BUCKET else "order_agrees")
            linked = slot[inverse[key]] if key in inverse else "no_slot"
            writer.writerow((i, key, keys[key], donor[key], linked, status))


def lookup(key):
    """Report a warning or historical pairing. Never translate keys silently."""
    with (HERE / "roster.tsv").open(encoding="ascii") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 180 and digest([r["utc_key"] for r in rows]) == UTC_SHA
    found = [r for r in rows if key in (r["utc_key"], r["index"])]
    if len(found) != 1:
        raise KeyError("Use the complete UTC group name or the zero-based UTC index")
    item = found[0]
    print(json.dumps(item, indent=2))
    if item["status"] == "displaced":
        print("Do not join the voltage under this key to its pressure by label.")
    elif item["status"] == "after_grid":
        print("The field team describes a bucket synchronization after the grid.")
    print("This is a reconstruction of the recorded export order, not a corrected archive.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    if sys.argv[1] == "build":
        build(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        lookup(sys.argv[1])
