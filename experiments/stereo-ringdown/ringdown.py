"""Pinned WAV inventory, PCM grouping, and paired calibration arms."""

from collections import Counter
from contextlib import redirect_stdout
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import waveforms

ARMS = ("real", "short", "long", "plant_short", "plant_long")
DIGEST = "f5b5f3115fc07a30258fc2db369a1ea259a2339a428027b56fe818906e241348"
FULL_SCALE_LIMIT = 32735


@dataclass(frozen=True)
class Outcome:
    state: str
    center: int = -1
    flag: bool = False

    @property
    def early(self):
        return self.state in ("weak_late", "eligible")

    @property
    def recovered(self):
        return self.flag and abs(self.center - 540) <= 30


def rms(samples):
    return np.sqrt(np.mean(samples**2, axis=0))


def inventory(folder):
    files = {number: folder / f"{number}.wav" for number in range(1204, 1423)}
    digest = sha256()
    for path in files.values():
        digest.update(sha256(path.read_bytes()).digest())
    if digest.hexdigest() != DIGEST:
        raise ValueError("S07 WAV set differs from the pinned revision")

    with redirect_stdout(StringIO()) as output:
        waveforms.overlap(files, details=False, groups_only=True)
    groups = {}
    for line in output.getvalue().splitlines()[1:]:
        filename, component = line.split(",")
        groups[int(Path(filename).stem)] = int(component)
    return files, groups


def lead_lag(samples, anchor):
    left = samples[anchor - 30:anchor + 31, 0]
    left = left - left.mean()
    right = np.lib.stride_tricks.sliding_window_view(
        samples[anchor - 38:anchor + 39, 1], 61
    )
    right = right - right.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(right, axis=1) * np.linalg.norm(left)
    if min(norms) == 0:
        return None
    corr = right @ left / norms
    best = int(corr.argmax())
    if best in (0, 16) or corr[best] < 0.80 or np.count_nonzero(corr == corr[best]) != 1:
        return None
    if corr[best] - max(corr[abs(np.arange(17) - best) >= 3]) < 0.10:
        return None
    return best - 8


def anchors(files, groups, swapped, tally):
    seen = set()
    for number, path in files.items():
        rate, pcm = waveforms.read(path)
        if rate != 120000 or pcm.shape[1] != 2:
            raise ValueError(f"Unexpected format in {number}.wav")
        if swapped:
            pcm = pcm[:, ::-1]
        samples = pcm.astype(float)
        power = np.square(samples).sum(axis=1)
        for start in range(0, len(pcm) - 5999, 6000):
            tally["blocks"] += 1
            block = power[start:start + 6000]
            anchor = start + int(block.argmax())
            peak = power[anchor]
            if not peak > 0 or peak < 100 * np.median(block):
                tally["weak_anchor"] += 1
                continue
            if anchor < 2400 or anchor + 2400 >= len(pcm):
                tally["margin"] += 1
                continue
            lead = samples[anchor - 48:anchor + 49]
            if np.max(np.abs(lead)) >= FULL_SCALE_LIMIT:
                tally["clipped_lead"] += 1
                continue
            lag = lead_lag(samples, anchor)
            if lag is None:
                tally["unresolved_lead"] += 1
                continue
            key = pcm[anchor - 48:anchor + 49].tobytes()
            if key in seen:
                tally["duplicate"] += 1
                continue
            seen.add(key)
            background = samples[anchor - 2400:anchor - 1200]
            mean = background.mean(axis=0)
            background = background - mean
            noise = rms(background)
            if min(noise) == 0:
                tally["zero_background"] += 1
                continue
            real = samples[anchor:anchor + 977] - mean
            clipped = np.max(np.abs(samples[anchor - 48:anchor + 977])) >= FULL_SCALE_LIMIT
            template = samples[anchor - 24:anchor + 25]
            tally["retained"] += 1
            yield (number, anchor, groups[number]), lag, real, clipped, background, noise, template


def calibrations(lag, real, background, noise, raw_template):
    times = np.arange(1200)[:, None, None]
    offsets = np.array([0, lag])[None, :, None]
    freq = np.array([5000, 14000, 28000])
    phase = np.arange(3) * np.pi / 3
    oscillation = np.cos(2 * np.pi * freq * (times - offsets) / 120000 + phase)
    early = rms(real[20:84])
    template = raw_template - raw_template.mean(axis=0)
    template_rms = rms(template)
    controls = []
    planted = []
    for decay in ([48, 96, 192], [240, 360, 480]):
        ring = np.sum(oscillation * np.exp(-times / decay), axis=2)
        control = background + ring * early / rms(ring[20:84])
        before = control[516:565]
        plant_rms = np.maximum.reduce((8 * noise, 0.25 * early, 2 * rms(before)))
        pulse = template * np.divide(
            plant_rms, template_rms, out=np.zeros(2), where=template_rms > 0
        )
        plus = control.copy()
        plus[516:565] += pulse
        controls.append(control)
        planted.append(plus)
    return controls + planted


def evaluate(files, groups, score, swapped=False):
    tally = Counter()
    rows = {}
    for key, lag, real, clipped, background, noise, template in anchors(files, groups, swapped, tally):
        controls = calibrations(lag, real, background, noise, template)
        rows[key] = [score(real, noise, clipped)] + [
            score(x, noise, np.max(np.abs(x[:977])) >= FULL_SCALE_LIMIT) for x in controls
        ]
    return rows, tally
