"""Recount the #517 background check for both #485 timing candidates, without editing audio."""

import hashlib
import math
import subprocess
import sys
from array import array
from pathlib import Path


def measure(samples, center, neighbor):
    # A 241-sample peak window and the earlier 15 ms interval used in #517.
    wave = samples[center - 120 : center + 121]
    bg = samples[center - 1200 : center - 300]
    offset = neighbor - (center - 1200)
    assert len(wave) == 241 and len(bg) == 900 and 60 <= offset < 840
    # Integer centering keeps the energy share exact until the final division.
    base = sum(bg)
    energy = [(len(bg) * x - base) ** 2 for x in bg]
    peak = max(abs(x - sum(wave) / len(wave)) for x in wave)
    noise = math.sqrt(sum(energy) / len(bg) ** 3)
    portion = sum(energy[offset - 60 : offset + 61]) / sum(energy)
    return peak / noise, portion


def main(folder):
    source = folder / 'sw140b_Coda_19.flac'
    digest = '9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1'
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError('Expected the pinned S04 B19 recording')
    pcm = array(
        'h',
        subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(source), '-f', 's16le', '-']),
    )
    if sys.byteorder == 'big':
        pcm.byteswap()
    # Zero-based 60 kHz samples. Row 10 marks a neighbor of the earlier candidate.
    early, sheet = 8113520, 8114447
    row10 = round(135.2068333 * 60000)
    for center, neighbor, ratio, percent in (
        (early, row10, 2.358, 90.43),
        (sheet, early, 3.555, 74.47),
    ):
        result, share = measure(pcm, center, neighbor)
        assert round(result, 3) == ratio and round(100 * share, 2) == percent
        print(
            f'Center {center}  peak / background SD {result:.3f}  '
            f'neighbor {neighbor}  share {share:.2%}'
        )


if __name__ == '__main__':
    main(Path(sys.argv[1]))
