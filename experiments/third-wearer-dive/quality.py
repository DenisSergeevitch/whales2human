"""Post-score cross-check against the pinned pressure fault and tag removal lists."""
import ast
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
inputs = root.parent / "inputs"


def read(name):
    with (inputs / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ref = (inputs / "s06.py.txt").read_bytes()
    assert hashlib.sha256(ref).hexdigest() == "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225"
    # No execution or import of external code.
    constants = {st.targets[0].id: ast.literal_eval(st.value)
                 for st in ast.parse(ref).body if isinstance(st, ast.Assign)
                 and isinstance(st.targets[0], ast.Name)
                 and st.targets[0].id in ("FAULTS", "END")}
    faults, ends = constants["FAULTS"], constants["END"]
    assert sum(map(len, faults.values())) == 33
    wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in read("deployments.csv")}
    assert all(hi <= ends.get(tag, hi) for tag, (_, hi) in wear.items())
    print("Wear ends beyond a listed removal bound", 0)
    dives = [(r["tag"], int(r["start_s"]), int(r["end_s"]))
             for r in read("dives.csv") if int(r["max_depth_m"]) >= 200]
    assert all(wear[t][0] <= i < j <= wear[t][1] for t, i, j in dives)
    touch = [(tag, i, j) for tag, i, j in dives
             if any(a-1 <= t <= b+1 for t in (i, j) for a, b in faults.get(tag, []))]
    print("Deep interval endpoints inside a fault padded by one second", touch)
    rows = json.loads((root / "recovery.json").read_text())["records"]
    pairs = {(r["tag"], r["start"]) for r in rows}
    pairs.update((r["tag"], r["start"]+r["length"]+r["gap"])
                 for r in rows if r["gap"] is not None)
    pairs.update((t,i) for t,i,j in dives if t.startswith("sw15_090"))
    flagged = [(t,i) for t,i,j in touch if (t,i) in pairs]
    print("Of these, in the three tags or the selected reference dives", flagged)
    assert not flagged
    assert {t for t,i,j in dives if t.startswith("sw15_090")} == {
        "sw15_090a","sw15_090b","sw15_090c"}
    s19 = [r["Tag"].strip() for r in read("S19A.csv")]
    print("S19A rows by tag", [(k,s19.count(k)) for k in ("sw090a","sw090b","sw090c")])
    assert "sw090c" not in s19
    print("No inference about sound coverage at C")


if __name__ == "__main__":
    main()
