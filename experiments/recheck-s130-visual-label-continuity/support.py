"""Post-score bounds and majority baseline on the private case replay."""
import argparse
from collections import Counter
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    rows = json.loads(args.cases.read_text(encoding="utf-8"))["cases"]
    broad = [r for r in rows if "choices" in r]
    motion = [r for r in broad if "forward" in r["choices"]]
    correct = sum(r["choices"]["hold"] == r["label"] for r in motion)
    wrong = len(motion) - correct
    assert (len(motion), correct, wrong) == (234, 227, 7)
    splits = [(x, y) for x in range(wrong + 1) for y in range(correct + 1) if x + y >= 20]
    print("Possible forward-only / held-only splits at 20+ disagreements:", len(splits))
    print("Forward leads:", sum(x > y for x, y in splits))
    print("Best at 20:", max((x, y) for x, y in splits if x + y == 20))
    for scene in (4, 8, 9):
        subset = [r for r in motion if r["scene"] == scene]
        print("Scene", scene, "held correct / n:", sum(r["choices"]["hold"] == r["label"] for r in subset), len(subset))
    majority = max(Counter(r["label"] for r in broad).values())
    acoustic = sum(r["choices"]["acoustic"] == r["label"] for r in broad)
    print("Broad majority / acoustic / n:", majority, acoustic, len(broad))

if __name__ == "__main__":
    main()
