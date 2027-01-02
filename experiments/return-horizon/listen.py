"""Optional local triage. Never commit the sound, row references, key or answers."""

import argparse
import csv
import json
import random
import secrets
import sys
import wave
from pathlib import Path

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import pins
from roster import MAY, ROOT, T, may_data


def build(data, private, dest, seed):
    if dest.exists() or any(d == dest or d in dest.parents for d in (data, ROOT)):
        raise ValueError("choose a new private directory outside the checkout and inputs")
    pins(data, "inputs.sha256")
    calls = {
        (c.rec, c.i % 100000 + 1): (day, c)
        for day, seq in may_data(data / "S04").items()
        for c in seq
    }
    with (private / "priority-private.csv").open() as f:
        rows = list(csv.DictReader(f))
    keys = [(r["clip"], int(r["sheet_row"])) for r in rows]
    if len(keys) != len(calls) or set(keys) != set(calls):
        raise ValueError("check the local assignment table")
    critical = {k for k, r in zip(keys, rows) if r["crosses_below"] == "1"}
    if len(critical) != 10:
        raise ValueError("expected the ten sensitive rows")
    rng = random.Random(seed)
    chosen = sorted(critical)
    for d in MAY:
        for v in (1, 2):
            group = {k for k, (day, c) in calls.items() if d == day and v == c.voice}
            chosen.extend(rng.sample(sorted(group - critical), 8 - len(group & critical)))
    rng.shuffle(chosen)
    if len(set(chosen)) != 32:
        raise ValueError("duplicated trial")
    dest.mkdir(mode=0o700)
    answer = dest / "panel"
    answer.mkdir(mode=0o700)
    key = []
    with (answer / "review.csv").open("w", newline="") as f:
        table = csv.writer(f)
        table.writerow(["id", "marked_samples_from_zero", "decision", "notes"])
        for i, k in enumerate(chosen, 1):
            day, r = calls[k]
            name = f"trial-{i:02}"
            with sf.SoundFile(data / "S04" / (r.rec + ".flac")) as src:
                if (src.samplerate, src.channels, src.subtype) != (
                    60000,
                    1,
                    "PCM_16",
                ) or src.frames < 360000:
                    raise ValueError("audio format")
                first = min(src.frames - 360000, max(0, (r.t + r.clicks[-1]) * 30000 // T - 180000))
                src.seek(first)
                pcm = src.read(360000, dtype="int16").astype("<i2").tobytes()
            times = [(t * 60000 + T // 2) // T - first for t in r.clicks]
            if times[0] < 0 or times[-1] >= 360000:
                raise ValueError("target outside excerpt")
            with wave.open(str(answer / (name + ".wav")), "wb") as wav:
                wav.setparams((1, 2, 60000, 360000, "NONE", "not compressed"))
                wav.writeframes(pcm)
            table.writerow([name, " ".join(map(str, times)), "", ""])
            key.append(
                dict(
                    trial=name,
                    clip=r.rec,
                    original_row=k[1],
                    first_frame=first,
                    day=day,
                    role="W" if r.voice == 1 else "C",
                    sensitive=k in critical,
                )
            )
    (dest / "key-private.json").write_text(
        json.dumps(dict(seed=str(seed), rows=key), indent=2) + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for field in ("data", "private", "out"):
        cli.add_argument("--" + field, type=Path, required=True)
    cli.add_argument("--seed", type=int)
    args = cli.parse_args()
    build(
        args.data.resolve(),
        args.private.resolve(),
        args.out.resolve(),
        secrets.randbits(128) if args.seed is None else args.seed,
    )
