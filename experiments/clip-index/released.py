"""Direct intersection with the authors' release discovered after the blind bounds."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import sys
import wave

d = Path(sys.argv[1])
labels = d / "dswp_labels.csv"
if hashlib.sha256(labels.read_bytes()).hexdigest() != "1dcb680869fe8f7caa34b22de78337b090275e6aec38b4a38637498f7934b849":
    raise ValueError("release checksum")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


data = read(labels)
scores = {(r["crosswalk"], r["clip"]): r for r in read(d / "pair-audit.csv")}
source = {r["codaNUM2018"]: r for r in read(d / "DominicaCodas.csv")}
assert len(data) == len({r["audio_file"] for r in data}) == 1501
clean = [r for r in data if int(r["is_noise"]) == 0]
counts = Counter(r["individual_id"] for r in clean)
individuals = [r for r in clean if r["individual_id"].isdigit() and
               int(r["individual_id"]) > 0 and counts[r["individual_id"]] > 1]
print("release, clean, individual, names", len(data), len(clean), len(individuals),
      len(set(r["individual_id"] for r in individuals)))
print("clean units", sorted(Counter(r["unit"] for r in clean).items()))
print("subset n flagged-format flagged-mapped stereo order-supported literal-supported "
      "literal-duration-within-one-sample rhythm-on-grid same-click-count same-unit same-date same-id")
for title, group in [("all", data), ("clean", clean), ("ID", individuals)]:
    totals = Counter()
    for r in group:
        i = r["coda_id"]
        assert r["audio_file"] == f"{i}.wav"
        literal, order = (scores[k, i] for k in ("literal", "order"))
        original = source[i]
        with wave.open(str(d/r["audio_file"]), "rb") as w:
            rate, frames, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        flagged = rate == 48000 or (rate == 44100 and ch == 2)
        assert int(order["flagged"]) == flagged
        n = int(r["n_clicks"])
        ici = [float(x) for x in r["ici_sequence"].split("|") if x.strip()]
        match = (len(ici) == n-1 and all(abs(x-float(original[f"ICI{j+1}"])) <= .000001
                                        for j, x in enumerate(ici)))
        totals.update(dict(flagged=int(flagged), mapped=int(flagged and bool(order["line"])),
                           stereo=int(ch == 2), order=int(order["status5"] == "supported"),
                           literal=int(literal["status5"] == "supported"),
                           duration=int(abs((1+float(r["duration_sec"]))*rate-frames) <= 1.0000001),
                           rhythm=int(match), n=int(n == int(original["nClicks"])),
                           unit=int(r["unit"] == original["Unit"]),
                           day=int(r["date"] == original["Date"]), id=int(r["individual_id"] == original["IDN"])))
    print(title, len(group), *totals.values())
    print("5 ms full literal target/control", sum(int(scores["literal", r["coda_id"]]["hit5"]) for r in group),
          sum(int(scores["literal", r["coda_id"]]["decoy5"]) for r in group))
