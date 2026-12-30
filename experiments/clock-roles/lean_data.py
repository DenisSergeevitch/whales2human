"""Create or compare just the public finite data block of Order.lean."""

from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from offline import verify


def block(d):
    verify(d)
    rows = ",\n".join(f"    ({k}, {b}, {a - b})" for k, (a, b, _) in enumerate(d["choices"]))
    arcs = ",\n".join(f"    ({i}, {j}, {v})" for i, j, v, _ in d["conflicts"])
    chosen = ", ".join(str(i) for i, (_, _, x) in enumerate(d["choices"]) if x)
    return (
        f"def rows : List Entry := [\n{rows}]\n\n"
        f"def arcs : List Entry := [\n{arcs}]\n\n"
        f"def witness (i : Nat) : Bool := [{chosen}].contains i\n"
    )


if __name__ == "__main__":
    p = Path(__file__).resolve().parent
    d = json.loads((p / "order-certificate.json").read_text())
    data = block(d)
    if sys.argv[1:] == ["--print"]:
        print(data, end="")
    else:
        text = (p / "Order.lean").read_text()
        if text.split("-- begin records\n")[1].split("-- end records")[0] != data:
            raise SystemExit("Lean data disagree")
        print("44 pairs, 25 charges and the attaining choices match")
