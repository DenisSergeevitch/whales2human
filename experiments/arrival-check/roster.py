"""Input verification shared by the two independent signal calculations."""
import csv
from dataclasses import dataclass
from hashlib import file_digest, sha256
from pathlib import Path

PINS = {
    "cases.csv": "818f4425ed29487f272d179ed2977331473e405c6ee00c574a7e9136a8e68f3d",
    "probes.csv": "f11c5555b35816ee2d47920b97b5ba0242d48f94924a0ac995ac92ce45ccc553",
    "audio.sha256": "6a90304587b784316968c991bde82848152361008d26f241594cceaa64f8451d",
    "objects.csv": "cd3b25377998cd7ebbb35dbb72fe00e6e31873beecea56b9dbab581882da8358",
}


@dataclass(frozen=True)
class Probe:
    index: int
    case: int
    day: str
    file: str
    kind: str
    panel: str
    listed: bool
    time: int
    bearing: float
    height: float


def verified(tables, audio):
    texts = {}
    for name, pin in PINS.items():
        raw = (tables/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != pin:
            raise ValueError("Unexpected input: " + name)
        texts[name] = raw.decode().splitlines()
    cases = {r["case"]: r for r in csv.DictReader(texts["cases.csv"])}
    lengths = {Path(r["name"]).name: int(r["bytes"])
               for r in csv.DictReader(texts["objects.csv"])}
    probes = {name: [] for name in lengths}
    for index, row in enumerate(csv.DictReader(texts["probes.csv"]), 1):
        c = cases[row["case"]]
        name = "AMAR705." + c["file705"] + ".flac"
        probes[name].append(Probe(index, int(row["case"]), c["day"], name,
                                  row["kind"], c["panel"], bool(int(row["listed"])),
                                  int(row["sample"]), float(c["bearing"]), float(c["height"])))
    names = set()
    for line in texts["audio.sha256"]:
        expected, name = line.split()
        path = audio/name
        with path.open("rb") as f:
            if path.stat().st_size != lengths[name] or file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("Unexpected recording: " + name)
        names.add(name)
    assert names == probes.keys() and len(names) == 35 and len(cases) == 40
    assert sum(map(len, probes.values())) == 372
    return probes
