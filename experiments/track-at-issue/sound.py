"""One post hoc check of the adjusted forecast on unrounded detections and on sound."""

from collections import Counter
from pathlib import Path
import sys

import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit

STAMP = "20181126T084618Z"
SHA = "53d4caa9b172ca6125539a669d5019e8ab31f226ef08bc94cdcf7894fe0d72b1"


def detect(x):
    lander = audit.listen.lander
    if lander.quiet(x)[0]:
        raise ValueError("Unexpected quiet file")
    d, _ = lander.detect(x)
    return lander.usable(d).astype("f4")


def main(path):
    audit.check(path, SHA)
    sound, rate = soundfile.read(path, dtype="float32", always_2d=True)
    if rate != 16000 or sound.shape[1] != 4:
        raise ValueError("Unexpected format")
    case, = [c for c in audit.opportunities() if c[0] == STAMP and c[4]]
    _, record, _, _, _, _, sig = case
    print("published", sig)
    a, i, j = sig[:3]
    cutoff = 60 * (a + 1)
    d = detect(sound.T)
    for label, obs, duration in (("full", d, int(record["seconds"])),
                                 ("detections", d[d[:, 0] < cutoff], cutoff),
                                 ("sound", detect(sound[:rate * cutoff].T), cutoff)):
        tracks, rows, clicks = audit.rebuild(obs, STAMP, duration, a, transformed=False)
        rows = audit.through(rows, a)
        choice = audit.score.extract(record, tracks, rows, True, Counter())
        audit.recount.verify(tracks, rows, a, int(record["seconds"]), True, choice)
        features = audit.signature(choice, tracks)
        print(label, len(obs), features, audit.milliseconds(choice) if choice else "no pair")
        if label == "full":
            if features != sig:
                print("full input mismatch")
                return
            reference = clicks
        elif choice:
            print("same pair", choice["a"] == a and
                  audit.matches(reference[i], clicks) == [choice["source"]] and
                  audit.matches(reference[j], clicks) == [choice["recipient"]])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
