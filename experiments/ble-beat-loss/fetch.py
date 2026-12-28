"""Read just the overlapping part via the archive's FLAC seek points."""
import csv
import hashlib
import pathlib
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
FS = 16000
BASE = 'https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/'
HEADERS = HERE.parent / 'ble-label-coverage/headers.sha256'
CASES = HERE.parent / 'ble-missing-middle/cases.csv'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pairs():
    assert digest(CASES.read_bytes()) == 'dfd878c3e373af23e338fe56591aa994475a7f765d92cd00d5b518657af93a6e'
    seen = set()
    with CASES.open() as f:
        for r in csv.DictReader(f):
            if r['shift'] == '0' and r['day'] not in seen:
                seen.add(r['day'])
                yield r['day'], 'AMAR384.' + r['file384'], 'AMAR705.' + r['file705']


def get(url, start, end):
    return subprocess.check_output(['curl', '-fsSL', '--retry', '3', '--range',
                                    f'{start}-{end-1}', '--max-filesize',
                                    str(end-start), '--max-time', '100', url])


def extract(name, start, end):
    dev = name[4:7]
    url = f'{BASE}adeon_ble_amar{dev}.1-2-3-4.16/audio/{name}.flac'
    header = get(url, 0, 16384)
    assert digest(HEADERS.read_bytes()) == '4e973fc659503ee5ea9e6d55774fa5d0b822c5b2725e231558faacb258cd2554'
    assert f'{digest(header[:42])}  {name}.flac.head' in HEADERS.read_text().splitlines()
    assert header[:4] == b'fLaC' and int.from_bytes(header[18:21]) == 0x03e807
    i = 4
    while True:
        kind = header[i]
        j = i + 4 + int.from_bytes(header[i+1:i+4])
        if kind & 127 == 3:
            table = list(struct.iter_unpack('>QQH', header[i+4:j]))
        i = j
        if kind & 128:
            break
    lo, a, _ = max(t for t in table if t[0] <= start*FS)
    hi, b, _ = min(t for t in table if t[0] >= end*FS)
    frames = get(url, i+a, i+b)
    # Pass complete frames only. Restore their file origin from the seek table.
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-xerror', '-f', 'flac',
                                   '-i', '-', '-f', 's32le', '-'],
                                  input=header[:i]+frames)
    assert len(raw) == 16*(hi-lo), (len(raw), hi-lo)
    return raw[16*(start*FS-lo):16*(end*FS-lo)]


def main():
    directory = pathlib.Path(sys.argv[1])
    directory.mkdir(exist_ok=True, parents=True)
    for _, first, second in pairs():
        for name, start, end in [(first, 0, 180), (second, 325, 516)]:
            path = directory / (name + '.pcm')
            if not path.exists():
                path.write_bytes(extract(name, start, end))
            print(digest(path.read_bytes()), path.name, sep='  ', flush=True)


if __name__ == '__main__':
    main()
