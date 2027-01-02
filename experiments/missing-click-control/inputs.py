"""Input identities shared by two independent walks over the records."""
import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WEAR = ROOT / "experiments/behaviour-labels/deployments.csv"
DEPLOYMENTS = """sw14_106a sw14_106b sw14_114a sw14_114b sw14_119a sw14_119b
sw15_061b sw15_078a sw15_078b sw15_078c sw15_085a sw15_090a sw15_090b
sw15_091a sw15_091b sw15_097a sw15_100a sw15_100b sw16_103a sw16_115b sw16_133a""".split()


def verify(clicks, directory):
    manifest = ROOT / "experiments/inputs.sha256"
    files = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if "  S06/" in line:
            pin, name = line.split()
            files[name] = pin
    pins = {
        Path(clicks): "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
        WEAR: "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    }
    for tag in DEPLOYMENTS:
        name = tag + "prh10.mat"
        pins[Path(directory) / name] = files["S06/" + name]
    for path, want in pins.items():
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != want:
                raise ValueError(f"Unknown input version: {path.name}")
    print("Verified S429C, S1821W and", len(DEPLOYMENTS), "S06 files.", flush=True)


def bounds():
    with WEAR.open(encoding="utf-8", newline="") as src:
        return {r["tag"]: (int(r["on_whale_s"]) + 30, int(r["off_whale_s"]) - 30)
                for r in csv.DictReader(src) if r["tag"] in DEPLOYMENTS}
