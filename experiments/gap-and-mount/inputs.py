"""Input provenance shared by the two analyses and their recounts."""
import csv
import hashlib
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
NOSE = EXP / "nose-axis/nose.csv"
WEAR = EXP / "behaviour-labels/deployments.csv"
LIST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS = ("sw14_106a sw14_106b sw14_114a sw14_114b sw14_119a sw14_119b "
        "sw15_061b sw15_078a sw15_078b sw15_078c sw15_085a sw15_090a sw15_090b "
        "sw15_091a sw15_091b sw15_097a sw15_100a sw15_100b sw16_103a "
        "sw16_115b sw16_133a").split()


def verified(path, digest):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {path}")
    return path


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def pins(name):
    for line in (EXP / name).read_text(encoding="utf-8").splitlines():
        bits = line.split()
        if len(bits) == 2 and len(bits[0]) == 64:
            yield bits[1], bits[0]


def cian(root):
    paths = {}
    for manifest in ("sparring-raw.sha256", "optical-times/inputs.sha256"):
        for name, digest in pins(manifest):
            if name.startswith("01_data/"):
                path = verified(root / name, digest)
                paths[path.name] = path
    if len(paths) != 7:
        raise ValueError("Expected three WAVs and four CSVs")
    return paths


def tags(root):
    verified(root / "clall.txt", LIST)
    verified(WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    verified(NOSE, "d9ef55537f1627bf3b33796d7bf33508b97d6d97260f9900ba46e90ffa2d387d")
    digest = dict(pins("inputs.sha256"))
    for tag in TAGS:
        name = f"S06/{tag}prh10.mat"
        verified(root / name, digest[name])
