"""Is any of the 512 kHz WAV files of AEON silent from beginning to end? About two hours for 160,533 files, 240 MB.

Usage: python3 wav.py > wav.txt        or only for the folders that you name behind it
Needs nothing but Python. A silent WAV file is as large as any other, so scan.py cannot find it by its size.
This reads 500 samples of 24 bits in the middle of each file: in a silent one they are all the same.
"""

import concurrent.futures
import http.client
import sys
import threading
import time
import urllib.parse

from scan import BUCKET, listed

FOLDERS = ["aeon/audio/aeon1/aeon_aeon1_amar511.1.512000/", "aeon/audio/aeon4/aeon_aeon4_amar504.1.512000/",
           "aeon/audio/aeon5-wib/aeon_aeon5-wib_amar696.1.512000/", "aeon/audio/aeon5/aeon_aeon5_amar510.1.512000/"]
LONG = 1500  # bytes
line = threading.local()


def middle(file):
    name, size = file
    for wait in (1, 5, 20, 60, None):
        try:
            if not getattr(line, "open", None):
                line.open = http.client.HTTPSConnection("storage.googleapis.com", timeout=60)
            line.open.request("GET", f"/{BUCKET}/{urllib.parse.quote(name)}", headers={"Range": f"bytes={size // 2}-{size // 2 + LONG - 1}"})
            answer = line.open.getresponse()
            part = answer.read()
            if answer.status == 206 and len(part) == LONG:
                return part
            raise OSError(f"{name}: {answer.status}")
        except (OSError, http.client.HTTPException):
            line.open = None
            if wait is None:
                raise
            time.sleep(wait)


def flat(part):
    """The same three bytes again and again, wherever a sample begins"""
    return part[3:] == part[:-3]


if __name__ == "__main__":
    assert flat(b"\x00\xc0\x00" * 500) and not flat(b"\x00\xc0\x00" * 499 + b"\x00\xc1\x00")
    print("folder, WAV files, one value in the middle")
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for folder in sys.argv[1:] or FOLDERS:
            files = [f for f in listed(folder)[1] if f[0].endswith(".wav")]
            print(f"{folder}, {len(files)}, {sum(map(flat, pool.map(middle, files)))}", flush=True)
