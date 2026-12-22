"""Fetch only the two tables and fourteen tag files in the reversal plan."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"lead-runs"))
from fetch import manifest, obtain


def main(root):
    if root.is_relative_to(HERE.parent):
        raise ValueError("Choose a directory outside the checkout")
    for source, digest, name, url in manifest("inputs.tsv"):
        if source in ("S01", "S19A"):
            assert name in ("S01/sperm-whale-dialogues.csv", "S19A/sw103a.csv")
            assert url.startswith("https://raw.githubusercontent.com/")
            obtain((root/name, digest, url, None))
    wanted = set("106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a".split())
    for name, digest, size, start, end, url in manifest("../frame-qc/files.tsv"):
        if name[5:9] in wanted:
            assert re.fullmatch(r"sw1[456]_[0-9]{3}[ab]prh1[03]\.mat", name)
            assert url.startswith("https://data.mendeley.com/public-files/datasets/msvscjgtfp/")
            obtain((root/"S06"/name, digest, url, (size, start, end)))
            wanted.remove(name[5:9])
    if wanted:
        raise ValueError(f"Missing sensor manifest entries for {wanted}")
    print("Checked both tables and 14 sensors")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
