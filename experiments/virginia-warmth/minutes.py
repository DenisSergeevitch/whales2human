"""At which minute do the echosounders of the ADEON landers begin?    python3 minutes.py > results/minutes.txt

Draws 25 files of every deployment in the NOAA archive and reads the time of the first ping from the first 124 bytes of each. Needs only Python."""
import collections
import random
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ARCHIVE, FOLDER = "https://noaa-wcsd-pds.s3.amazonaws.com/", "data/raw/Stationary_Recorder/ADEON/"


def listing(**query):
    return urllib.request.urlopen(ARCHIVE + "?list-type=2&" + urllib.parse.urlencode(query), timeout=60).read().decode()


def files(deployment):
    out, token = [], {}
    while True:
        page = listing(prefix=f"{FOLDER}{deployment}/AZFP/", **token)
        out += re.findall(r"<Key>([^<]+\.\d\d[A-Z])</Key>", page)
        more = re.search(r"<NextContinuationToken>([^<]+)<", page)
        if not more:
            return out
        token = {"continuation-token": more.group(1)}


def minute(key):
    head = urllib.request.urlopen(urllib.request.Request(ARCHIVE + urllib.parse.quote(key), headers={"Range": "bytes=0-123"}), timeout=60).read()
    return int.from_bytes(head[20:22], "big")


if __name__ == "__main__":
    random.seed(7)
    with ThreadPoolExecutor(8) as pool:
        for d in re.findall(rf"<Prefix>{FOLDER}([^<]+)/</Prefix>", listing(prefix=FOLDER, delimiter="/")):
            keys = files(d)
            if keys:
                drawn = random.sample(keys, 25)
                count = collections.Counter(pool.map(minute, drawn)).most_common()
                print(f"{d}: {len(keys)} files, of 25 drawn", ", ".join(f"{n} begin at minute {m}" for m, n in count))
