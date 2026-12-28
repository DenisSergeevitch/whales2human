"""Optional local sound review. The key and the audio must stay private."""

import csv
import secrets
import wave

import soundfile as sf

from score import T, pins


def select(groups, order, proof, size, rng):
    if size not in (51, 80):
        raise ValueError("choose 51 or 80 checks")
    core = {order[v] for v in proof["balanced"]}
    if len(core) != 51:
        raise ValueError("expected 51 core checks")
    chosen = sorted(core)
    if size == 80:
        for g in range(4):
            whole = {i for i, k in groups.items() if k == g}
            chosen.extend(rng.sample(sorted(whole - core), 20 - len(whole & core)))
    rng.shuffle(chosen)
    if len(chosen) != len(set(chosen)) or len(chosen) != size:
        raise ValueError("unexpected roster")
    return chosen, core


def prepare(data, out, clips, groups, order, proof, size):
    selected, core = select(groups, order, proof, size, secrets.SystemRandom())
    index = {row.index: (rec, row) for rec, rows in clips.items() for row in rows}
    folder = out / "review"
    folder.mkdir(mode=0o700)
    frames = 6 * 60000
    with (
        (out / "private" / "key.csv").open("x") as key,
        (folder / "review.csv").open("x") as form,
    ):
        answer = csv.writer(key)
        review = csv.writer(form)
        answer.writerow(["id", "clip", "role_index", "first_frame", "worksheet", "core"])
        review.writerow(["id", "click_frames_from_zero", "decision", "notes"])
        for j, v in enumerate(selected, 1):
            label = f"sample-{j:02d}"
            rec, row = index[v]
            with sf.SoundFile(data / "S04" / (rec + ".flac")) as f:
                if (f.channels, f.samplerate, f.subtype) != (
                    1,
                    60000,
                    "PCM_16",
                ) or f.frames < frames:
                    raise ValueError("unexpected audio")
                middle = (row.clicks[0] + row.clicks[-1]) * 30000 // T
                start = max(0, min(f.frames - frames, middle - frames // 2))
                f.seek(start)
                raw = f.read(frames, dtype="int16").astype("<i2").tobytes()
            marks = [(t * 60000 + T // 2) // T - start for t in row.clicks]
            if not (0 <= marks[0] <= marks[-1] < frames and len(raw) == 2 * frames):
                raise ValueError("incomplete excerpt")
            with wave.open(str(folder / (label + ".wav")), "wb") as dst:
                dst.setparams((1, 2, 60000, frames, "NONE", "not compressed"))
                dst.writeframes(raw)
            review.writerow([label, " ".join(map(str, marks)), "", ""])
            answer.writerow([label, rec, v, start, "W" if row.wearer else "C", int(v in core)])
    pins(data, "inputs.sha256")
