"""Spot-check the samples at the three nominal sighting times. Requires FFmpeg."""
from array import array
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys

URL = ('https://storage.googleapis.com/noaa-passive-bioacoustic/mbarc_calcofi/audio/swal_0907m2/audio/'
       'CC0907-SB05-090716-181000.flac?generation=1792076630610521')


def read(cache, start, size):
    path = cache / f'sb05-{start}-{size}'
    if not path.exists():
        data = subprocess.check_output(['curl', '-fsSL', '--range', f'{start}-{start+size-1}',
                                       '--max-filesize', str(size), URL])
        if len(data) != size:
            raise ValueError('bad range')
        path.write_bytes(data)
    return path.read_bytes()


def main(cache):
    cache.mkdir(exist_ok=True, parents=True)
    lead = read(cache, 0, 32768)
    assert lead[:4] == b'fLaC' and lead[42:46] == bytes.fromhex('03000438')
    pos = 4
    while True:
        last = lead[pos] & 128
        pos += 4 + int.from_bytes(lead[pos+1:pos+4], 'big')
        if last:
            break
    for seconds in (60, 180, 360):
        sample, offset, block = struct.unpack_from('>QQH', lead, 46 + 18*(seconds//10))
        skip = 44100*seconds - sample
        assert 0 <= skip < block == 4096
        # Three complete frames suffice. Bound by the largest encoded frame size.
        frames = read(cache, pos+offset, 3*15096)
        # End just before the fourth frame header in this pinned recording.
        end = frames.index(frames[:3], 3*14455)
        decoded = subprocess.check_output(
            ['ffmpeg', '-v', 'error', '-xerror', '-err_detect', 'crccheck+explode',
             '-f', 'flac', '-i', '-', '-frames:a', '3', '-f', 's16le', '-'], input=lead[:pos]+frames[:end])
        assert len(decoded) == 3*block*4
        pcm = decoded[4*skip:4*(skip+4410)]
        stereo = array('h', pcm)
        if sys.byteorder != 'little':
            stereo.byteswap()
        print(seconds, pos+offset, sha256(pcm).hexdigest(),
              [len(set(stereo[i::2])) for i in range(2)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
