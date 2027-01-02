"""Build a LOCAL blinded annotation set. Keep generated audio and key private.

One 36 s clip per distinct start with a candidate group in the prior screen.
The annotator gets only the randomly shuffled reviewer/ subtree. Keep the key
and the previously calculated results separate. This command never sends files.
"""

import argparse
from collections import defaultdict
from pathlib import Path
import random
import sys
import wave

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from inputs import verify, external, table, HERE, BUZZ
from inputs import save

FS = 16000
DURATION = 36
BEFORE = 31


def roster(data, run):
    eligible = {s["buzz"] for s in table(data / BUZZ) if s["both_say_buzz"] == "yes"}
    manifest = {line.split()[1] for line in (HERE / "inputs.sha256").read_text().splitlines()}
    blocked = {(s["recorder"], s["recording"]) for s in table(data / "protected.csv")}
    seen = defaultdict(list)
    for r in table(run / "windows.csv"):
        if r["enough"] != "1":
            continue
        assert r["event"] in eligible
        rec, file, sec, _ = r["event"].split("_")
        assert (rec, file) not in blocked and f"raw/sound/{rec}_{file}.flac" in manifest
        seen[rec, file, round(float(sec) * FS)].append((r["phase"], int(r["index"])))
    assert len(seen) == 102 and sum(map(len, seen.values())) == 152
    assert len({(r, s) for r, s, _ in seen}) == 55
    return seen


def layout(rec, stamp, devices, moved):
    values = dict(devices[rec])
    for r in moved:
        if r["recorder"] == rec and r["from"] <= stamp:
            values.update(r)
    assert values["corner"] == "3"
    return {k: values[k] for k in ["x_cm", "y_cm", "up_cm", "lean", "toward"]}


def released_samples(file, tick):
    import soundfile as sf

    with sf.SoundFile(file) as stream:
        assert stream.channels == 4 and stream.samplerate == FS and stream.subtype == "PCM_24"
        left = tick - BEFORE * FS
        assert left >= 0 and left + DURATION * FS <= stream.frames
        stream.seek(left)
        return stream.read(DURATION * FS, dtype="int32")


def save_clip(samples, path):
    # A plain 24-bit PCM RIFF has no original FLAC tags or timestamp metadata.
    a = samples.astype("<i4", copy=False)
    assert (a & 255 == 0).all()
    pcm = a.view("uint8").reshape(-1, 4)[:, 1:].tobytes()
    with wave.open(str(path), "wb") as f:
        f.setparams((4, 3, FS, 0, "NONE", "not compressed"))
        f.writeframes(pcm)


def verify_clip(path, samples):
    import numpy as np
    import soundfile as sf

    assert path.stat().st_size == 44 + 4 * 3 * DURATION * FS
    with path.open("rb") as f:
        header = f.read(44)
    assert header[:4] == b"RIFF" and header[8:16] == b"WAVEfmt " and header[36:40] == b"data"
    restored, sr = sf.read(path, dtype="int32")
    assert (
        sr == FS and restored.shape == (DURATION * FS, 4) and np.array_equal(samples, restored)
    )


def main(data, run, destination):
    if not __debug__:
        raise RuntimeError("Assertions are required")
    data = verify(data)
    destination = external(destination)
    run = external(run)
    if destination.exists() or destination.is_symlink():
        raise ValueError("new directory required")
    source = roster(data, run)
    raw = data / "raw"
    devices = {r["recorder"]: r for r in table(raw / "experiments/whale-minutes/recorders.csv")}
    moved = table(raw / "experiments/whale-minutes/moved.csv")
    items = sorted(source)
    random.SystemRandom().shuffle(items)
    destination.mkdir(mode=0o700)
    private = destination / "organizer"
    reviewer = destination / "reviewer"
    private.mkdir(mode=0o700)
    reviewer.mkdir(mode=0o700)
    hidden = []
    neutral = []
    for index, (rec, file, epoch) in enumerate(items, 1):
        code = f"P{index:03d}"
        clip = reviewer / (code + ".wav")
        values = released_samples(raw / "sound" / (rec + "_" + file + ".flac"), epoch)
        save_clip(values, clip)
        verify_clip(clip, values)
        for phase, k in source[rec, file, epoch]:
            hidden.append(
                dict(clip=code, phase=phase, index=k, rec=rec, recording=file, tick=epoch)
            )
        neutral.append(
            dict(
                clip=code,
                reference_s=BEFORE,
                **layout(rec, file, devices, moved),
                source_assessment="",
                other_direction="",
                earliest_s="",
                previous_direct_s="",
                previous_image_s="",
                quality="",
                notes="",
            )
        )
    save(reviewer / "observations.csv", neutral)
    save(private / "key.csv", hidden)
    assert len({z["clip"] for z in hidden}) == len(neutral) == 102
    assert all(z["source_assessment"] == "" for z in neutral)
    assert set(p.suffix for p in reviewer.iterdir()) == {".wav", ".csv"}
    assert len(list(reviewer.glob("P???.wav"))) == 102
    print("102 shuffled clips, 152 sector references, 55 files. All PCM samples match.")
    print("Keep organizer/key.csv separate. No ratings exist yet.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)

    p.add_argument("inputs", type=Path)
    p.add_argument("output_of_rebuild", type=Path)
    p.add_argument("new_directory", type=Path)
    args = p.parse_args()
    main(args.inputs, args.output_of_rebuild, args.new_directory)
