"""Post hoc broadcast timing audit. Use original Zenodo 8247515 exports."""
import argparse
import hashlib
from pathlib import Path
import subprocess

import numpy as np
from scipy import signal

FS = 4000
FILES = [
    ("Twain_Align_Video_Hydro_A.MP4","783850bad36edba05c107595821da12e"),
    ("Twain_Video_Align_Hydro_B.MP4","017833bf876cbdfddad5bced58e88212"),
]


def locate(path,checksum):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'md5').hexdigest() != checksum:
            raise ValueError("Check Zenodo version and file integrity")
    audio = subprocess.check_output([
        'ffmpeg','-loglevel','error','-nostdin','-i',str(path.resolve()),'-vn',
        '-ac','1','-ar',str(FS),'-f','f32le','-'])
    filt = signal.butter(4, [100,1100], fs=FS, btype='bandpass', output='sos')
    x = signal.sosfilt(filt, np.frombuffer(audio,'<f'))
    # Two-second segment near the first broadcast, chosen after seeing energy.
    # The reference time is 0.75 s into the segment, not a physical onset.
    template = x[865000:873000]  # 216.25 to 218.25 seconds
    corr = signal.correlate(x,template,'valid',method='fft')
    p = np.cumsum(np.r_[0.,x*x])
    energy = p[len(template):]-p[:-len(template)]
    score = corr/np.sqrt(np.maximum(energy,1e-10)*np.sum(template**2))
    peaks = signal.find_peaks(score,distance=FS*3,height=0.19)[0]
    return peaks/FS+0.75, score[peaks]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    folder = parser.parse_args().directory
    a,b = [locate(folder / name,digest) for name,digest in FILES]
    for name,(seconds,rho) in zip('AB',(a,b),strict=True):
        print(name,len(seconds),'peaks including template, score range',
              round(min(rho),3),round(max(rho),3))
        print(' '.join(f'{t:.3f}' for t in seconds))
    if len(a[0]) != 38:
        raise ValueError("Recheck peak count before aligning in ordinal order")
    missing = [k for k,t in enumerate(a[0],1) if min(abs(b[0]-t)) > .1]
    print('A peak numbers without a B peak within 100 ms',missing)
    for k in (8,9,17,28):
        t = a[0][k-1]
        j = np.argmin(abs(b[0]-t))
        print(f'E{k} A {t:.3f} B',f'{b[0][j]:.3f}' if abs(b[0][j]-t)<=.1 else 'unmatched')


if __name__ == '__main__':
    main()
