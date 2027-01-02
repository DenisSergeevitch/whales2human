"""Sensitivity to suspected release on sw106a, keeping the original adjacency graph."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


if __name__ == "__main__":
    panel = score.roster.build(*sys.argv[1:])
    focal = {i: score.roster.number(r["TsTo"])
             for i, r in enumerate(score.roster.read(sys.argv[1], score.roster.S19A), 2)
             if r["Tag"].strip() == "sw106a" and r["Focal"] in ("1", "1.0")}
    for cutoff in (30625, 30598, None):
        mask = {i for i, t in focal.items() if cutoff is None or t >= cutoff}
        print("sw106a cutoff", cutoff, "excluded focal rows", len(mask), "of", len(focal))
        score.report("masked", panel, mask, primary=True)
